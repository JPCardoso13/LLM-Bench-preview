"""Launching a vLLM server per model, and checks against the server it
started: startup-log assertions (revision, prefix caching), the end-of-turn
token in the stop set, the prefix-cache counter and the KV-cache pool size.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict

from .handle import ServerHandle


def _terminate_process_tree(process: subprocess.Popen[Any], timeout_s: int = 20) -> None:
    if process.poll() is not None:
        return

    try:
        pgid = os.getpgid(process.pid)
        os.killpg(pgid, signal.SIGTERM)
        process.wait(timeout=timeout_s)
        return
    except Exception:
        pass

    try:
        process.terminate()
        process.wait(timeout=5)
        return
    except Exception:
        pass

    try:
        pgid = os.getpgid(process.pid)
        os.killpg(pgid, signal.SIGKILL)
    except Exception:
        try:
            process.kill()
        except Exception:
            return

    try:
        process.wait(timeout=5)
    except Exception:
        pass


def build_args(model_cfg: Dict[str, Any], port: int, distributed: bool) -> list[str]:
    """vLLM server arguments for a model config."""
    model_id = str(model_cfg.get("model_id"))
    tp = int(model_cfg.get("tensor_parallel_size", 1))
    max_model_len = int(model_cfg.get("max_model_len", 8192))
    gpu_mem_util = float(model_cfg.get("gpu_memory_utilization", 0.8))
    # CPU swap per TP rank; vLLM's 4GiB default can exceed node RAM at high TP.
    # Override per model with swap_space_gb.
    swap_space_gb = float(model_cfg.get("swap_space_gb", 2))
    # vLLM's warm-up batch is sized by max_num_seqs and can run out of memory at
    # the default 256; generation sends one request at a time.
    max_num_seqs = int(model_cfg.get("max_num_seqs", 8))

    args = [
        "--model",
        model_id,
        "--served-model-name",
        model_id,
        "--host",
        "0.0.0.0",
        "--port",
        str(port),
        "--tensor-parallel-size",
        str(max(1, tp)),
        "--max-model-len",
        str(max_model_len),
        "--gpu-memory-utilization",
        str(gpu_mem_util),
        "--swap-space",
        str(swap_space_gb),
        "--max-num-seqs",
        str(max_num_seqs),
    ]

    # Pins the Hub commit; vLLM loads the tokenizer at the same commit
    # (tokenizer_revision defaults to revision).
    revision = model_cfg.get("revision")
    if revision:
        args.extend(["--revision", str(revision)])

    # Unset keeps vLLM's default (on wherever the model supports it).
    enable_prefix_caching = model_cfg.get("enable_prefix_caching")
    if enable_prefix_caching is not None:
        args.append("--enable-prefix-caching" if enable_prefix_caching else "--no-enable-prefix-caching")

    chat_template = model_cfg.get("chat_template")
    if chat_template:
        # A file path relative to the working directory, or a template string.
        args.extend(["--chat-template", chat_template])

    if model_cfg.get("enforce_eager", True):
        args.append("--enforce-eager")

    if model_cfg.get("trust_remote_code", False):
        args.append("--trust-remote-code")

    if distributed:
        args.extend(["--distributed-executor-backend", "ray"])
    elif tp > 1:
        args.extend(["--distributed-executor-backend", "mp"])

    return args


def server_command() -> list[str]:
    """The command that starts the server, before build_args. VLLM_SERVER_CMD
    replaces vLLM's own OpenAI-compatible server, e.g. with a wrapper script
    that prepares the environment and then runs it."""
    custom = os.getenv("VLLM_SERVER_CMD")
    return shlex.split(custom) if custom else [sys.executable, "-m", "vllm.entrypoints.openai.api_server"]


def _wait_for_ready(base_url: str, process: subprocess.Popen[Any], timeout_s: int = 240) -> bool:
    deadline = time.time() + timeout_s
    probe = f"{base_url}/models"
    while time.time() < deadline:
        if process.poll() is not None:
            return False
        try:
            with urllib.request.urlopen(probe, timeout=3) as r:
                if r.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(1)
    return False


def start_vllm(model_cfg: Dict[str, Any], model_name: str, port: int = 8000, logs_dir: str | Path = "logs/vllm", timeout_s: int = 240) -> ServerHandle:
    logs_dir = Path(logs_dir)
    logs_dir.mkdir(parents=True, exist_ok=True)

    # Ray's executor (tensor parallel across nodes) when a Ray cluster is
    # given through RAY_ADDRESS; otherwise vLLM's single-node executor.
    tp = int(model_cfg.get("tensor_parallel_size", 1))
    distributed = bool(os.getenv("RAY_ADDRESS")) and tp > 1
    mode = "distributed" if distributed else ("multi_gpu" if tp > 1 else "single")

    cmd = server_command() + build_args(model_cfg, port, distributed)
    log_path = logs_dir / f"vllm_{model_name}_{mode}.log"

    env = os.environ.copy()

    with open(log_path, "w", encoding="utf-8") as lf:
        process = subprocess.Popen(
            cmd,
            stdout=lf,
            stderr=subprocess.STDOUT,
            env=env,
            start_new_session=True,
        )

    host = os.getenv("VLLM_HOST_IP") or "127.0.0.1"
    base_url = f"http://{host}:{port}/v1"

    if not _wait_for_ready(base_url, process, timeout_s):
        _terminate_process_tree(process)
        raise RuntimeError(f"vLLM failed to become ready, see {log_path}")

    return ServerHandle(base_url=base_url, mode=mode, kind="vllm", process=process, log_path=log_path)


def stop_vllm(handle: ServerHandle | None) -> None:
    if handle is None or handle.process is None:
        return
    proc = handle.process
    if proc.poll() is not None:
        return
    _terminate_process_tree(proc)


# Startup log lines recorded in the manifest (vLLM 0.17.0 wording).
STARTUP_LINE_PATTERNS = {
    "model_loading": r"Model loading took .*",
    "available_kv_cache_memory": r"Available KV cache memory: .*",
    "gpu_kv_cache_size": r"GPU KV cache size: .*",
    "maximum_concurrency": r"Maximum concurrency for .*",
    "graph_capturing": r"Graph capturing finished in .*",
    "init_engine": r"init engine \(profile, create kv cache, warmup model\) took .*",
}


def _server_root(base_url: str) -> str:
    return base_url[: -len("/v1")] if base_url.endswith("/v1") else base_url


def _post_json(url: str, payload: dict[str, Any]) -> dict[str, Any]:
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def startup_log_checks(log_path: str | Path, model_cfg: dict[str, Any]) -> dict[str, Any]:
    """Assert the engine config in the startup log matches the model config,
    and collect the memory/startup lines. Raises on a mismatch."""
    text = Path(log_path).read_text(encoding="utf-8", errors="replace")
    engine_lines = [line for line in text.splitlines() if "Initializing a V1 LLM engine" in line]
    if len(engine_lines) != 1:
        raise RuntimeError(f"{log_path}: expected 1 engine start, found {len(engine_lines)}")
    engine_line = engine_lines[0]

    def field(name: str) -> str | None:
        m = re.search(rf"\b{name}=([^,]+)", engine_line)
        return m.group(1).strip("'") if m else None

    checks: dict[str, Any] = {
        "vllm_engine_version": (re.search(r"engine \((v[^)]+)\)", engine_line) or [None, None])[1],
        "revision": field("revision"),
        "tokenizer_revision": field("tokenizer_revision"),
        "dtype": field("dtype"),
        "max_seq_len": field("max_seq_len"),
        "enable_prefix_caching": field("enable_prefix_caching"),
    }

    want_revision = model_cfg.get("revision")
    if want_revision and (checks["revision"] != want_revision or checks["tokenizer_revision"] != want_revision):
        raise RuntimeError(f"startup log shows revision={checks['revision']} tokenizer_revision={checks['tokenizer_revision']}, config pins {want_revision}")

    want_prefix = model_cfg.get("enable_prefix_caching")
    if want_prefix is not None and checks["enable_prefix_caching"] != str(bool(want_prefix)):
        raise RuntimeError(f"startup log shows enable_prefix_caching={checks['enable_prefix_caching']}, config sets {want_prefix}")

    lines = {}
    for key, pattern in STARTUP_LINE_PATTERNS.items():
        found = re.findall(r"\[[^\]]+\] (" + pattern + ")", text)
        lines[key] = found
    checks["startup_lines"] = lines
    return checks


def end_of_turn_check(base_url: str, model_cfg: dict[str, Any]) -> dict[str, Any]:
    """Tokenize the model's end-of-turn token with the served tokenizer and
    assert it is in the stop set, and that the chat template uses it."""
    token = model_cfg.get("end_of_turn_token")
    stop_ids = list(model_cfg.get("stop_token_ids") or [])
    if not token:
        return {"end_of_turn_token": None, "stop_token_ids": stop_ids}

    template = model_cfg.get("chat_template")
    if template and token not in Path(template).read_text(encoding="utf-8"):
        raise RuntimeError(f"end_of_turn_token {token!r} does not occur in {template}")

    resp = _post_json(
        f"{_server_root(base_url)}/tokenize",
        {"model": model_cfg["model_id"], "prompt": token, "add_special_tokens": False},
    )
    ids = resp.get("tokens", [])
    if len(ids) != 1:
        raise RuntimeError(f"end_of_turn_token {token!r} tokenizes to {ids}, expected one special token")
    if ids[0] not in stop_ids:
        raise RuntimeError(f"end_of_turn_token {token!r} (id {ids[0]}) is not in stop_token_ids {stop_ids}")
    return {"end_of_turn_token": token, "end_of_turn_token_id": ids[0], "stop_token_ids": stop_ids}


def prefix_cache_queries(base_url: str) -> float | None:
    """Sum of vllm:prefix_cache_queries_total on the server's /metrics, or
    None when the counter is not exported."""
    with urllib.request.urlopen(f"{_server_root(base_url)}/metrics", timeout=30) as r:
        text = r.read().decode()
    values = [
        float(line.rsplit(" ", 1)[1])
        for line in text.splitlines()
        if line.startswith("vllm:prefix_cache_queries_total")
    ]
    return sum(values) if values else None


def _gib(line: str | None) -> float | None:
    m = re.search(r"([\d.]+) GiB", line or "")
    return float(m.group(1)) if m else None


def cache_config_info(base_url: str) -> dict[str, str]:
    """Labels of vllm:cache_config_info on /metrics (block_size, num_gpu_blocks, cache_dtype, ...)."""
    with urllib.request.urlopen(f"{_server_root(base_url)}/metrics", timeout=30) as r:
        text = r.read().decode()
    line = next((l for l in text.splitlines() if l.startswith("vllm:cache_config_info{")), None)
    return dict(re.findall(r'(\w+)="([^"]*)"', line)) if line else {}


def kv_cache_memory(base_url: str, model_cfg: dict[str, Any], startup: dict[str, Any]) -> dict[str, Any]:
    """Per-GPU memory split of the served model: weights, CUDA graphs, and
    the KV-cache pool with its bytes per token, so telemetry can turn KV
    usage into MiB. Never raises: a missing piece is recorded as an error."""
    out: dict[str, Any] = {}
    try:
        from huggingface_hub import hf_hub_download

        cfg = json.loads(Path(hf_hub_download(model_cfg["model_id"], "config.json", revision=model_cfg.get("revision"))).read_text())
        tp = int(model_cfg.get("tensor_parallel_size", 1))
        head_dim = cfg.get("head_dim") or cfg["hidden_size"] // cfg["num_attention_heads"]
        dtype_bytes = {"torch.bfloat16": 2, "torch.float16": 2, "torch.float32": 4}[startup["dtype"]]
        info = cache_config_info(base_url)
        if info.get("cache_dtype", "auto") != "auto":
            raise RuntimeError(f"cache_dtype {info['cache_dtype']} is not handled")
        per_token = 2 * cfg["num_hidden_layers"] * (cfg["num_key_value_heads"] // tp) * head_dim * dtype_bytes
        block_size = int(info.get("block_size") or 16)
        lines = startup.get("startup_lines", {})
        capacity = int(re.search(r"([\d,]+) tokens", lines["gpu_kv_cache_size"][0]).group(1).replace(",", ""))
        blocks = int(info["num_gpu_blocks"]) if info.get("num_gpu_blocks") not in (None, "", "None") else capacity // block_size
        out = {
            "kv_bytes_per_token_per_gpu": per_token,
            "block_size": block_size,
            "num_gpu_blocks": blocks,
            "kv_pool_tokens": blocks * block_size,
            "kv_pool_bytes_per_gpu": blocks * block_size * per_token,
            "kv_pool_gib_per_gpu": blocks * block_size * per_token / 1024**3,
            "kv_cache_memory_gib_logged": _gib((lines.get("available_kv_cache_memory") or [None])[0]),
            "weights_gib_per_rank": [_gib(l) for l in lines.get("model_loading", [])],
            "cuda_graphs_gib": _gib((lines.get("graph_capturing") or [None])[0]),
            "gpu_memory_utilization": model_cfg.get("gpu_memory_utilization"),
            "cache_config_info": info,
            "note": "Per GPU. vLLM reserves weights + CUDA graphs + KV pool (+ activation workspace) at startup; "
            "nvidia-smi shows that reservation. In-use memory per request is in backend_metrics.system "
            "(estimated_* fields, see their memory_note).",
        }
    except Exception as exc:  # noqa: BLE001
        out["error"] = f"{type(exc).__name__}: {exc}"
    return out
