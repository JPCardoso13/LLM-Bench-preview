"""Serving checks and the run manifest.

Startup assertions against the vLLM log and server (revision, prefix caching,
end-of-turn token in the stop set), the prefix-cache counter check, and the
pieces of outputs/<RUN_ID>/manifest.json.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import re
import subprocess
import urllib.request
from pathlib import Path
from typing import Any

# Startup log lines recorded in the manifest (vLLM 0.17.0 wording).
STARTUP_LINE_PATTERNS = {
    "model_loading": r"Model loading took .*",
    "available_kv_cache_memory": r"Available KV cache memory: .*",
    "gpu_kv_cache_size": r"GPU KV cache size: .*",
    "maximum_concurrency": r"Maximum concurrency for .*",
    "graph_capturing": r"Graph capturing finished in .*",
    "init_engine": r"init engine \(profile, create kv cache, warmup model\) took .*",
}


def sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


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


def package_versions() -> dict[str, Any]:
    versions: dict[str, Any] = {}
    for pkg in ("vllm", "torch", "openai", "transformers", "datasets", "bert-score"):
        try:
            versions[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            versions[pkg] = None
    try:
        import torch

        versions["cuda"] = torch.version.cuda
    except Exception:
        versions["cuda"] = None
    return versions


def framework_commit() -> dict[str, Any]:
    def git(*args: str) -> str:
        # rstrip only: porcelain lines start with a status column that may be a space.
        return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.rstrip()

    try:
        # sha256 of every modified or untracked file, so a run made on
        # uncommitted code still identifies the exact code it used.
        root = Path(git("rev-parse", "--show-toplevel"))
        changed = {}
        for line in git("status", "--porcelain", "--untracked-files=all").splitlines():
            path = line[3:].split(" -> ")[-1]
            changed[path] = sha256_file(root / path) if (root / path).is_file() else "deleted"
        return {"commit": git("rev-parse", "HEAD"), "uncommitted_files": changed}
    except Exception as exc:
        return {"commit": None, "error": str(exc)}


def host_info(run_dir: Path) -> dict[str, Any]:
    """Hostnames, GPU ids and driver, as run_pipeline.sh recorded them per node."""
    path = run_dir / "host_gpus.txt"
    return {
        "slurm_job_id": os.getenv("SLURM_JOB_ID"),
        "slurm_nodelist": os.getenv("SLURM_JOB_NODELIST"),
        "cuda_visible_devices": os.getenv("CUDA_VISIBLE_DEVICES"),
        "per_node_gpus": path.read_text(encoding="utf-8").splitlines() if path.exists() else None,
    }


def dataset_revisions(dataset_config_paths: list[str]) -> dict[str, Any]:
    import yaml

    out = {}
    for path in dataset_config_paths:
        cfg = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        source = cfg.get("source", {})
        entry: dict[str, Any] = {"config": path, "config_sha256": sha256_file(path)}
        if source.get("hub_path"):
            entry.update(hub_path=source["hub_path"], revision=source.get("revision"))
        files = source.get("data_files")
        if isinstance(files, dict):
            entry["data_files"] = {k: {"path": v, "sha256": sha256_file(v)} for k, v in files.items()}
        out[source.get("name", path)] = entry
    return out


def write_manifest(path: Path, manifest: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2, default=str) + "\n", encoding="utf-8")
