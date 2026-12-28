"""Generation and metrics for every model and task of a run config.

    RUN_CONFIG=configs/runs/<name>.yaml python -m llm_bench.cli.run

Each model is served once (see llm_bench.serving), runs every task, and its
metrics are computed after the server has stopped.
"""

from __future__ import annotations

import gc
import json
import os
import shutil
import sys
import time
from pathlib import Path
from typing import Any

import torch
import yaml

from llm_bench.backends import OpenAIBackend
from llm_bench.formatters import GenerativeFormatter, MCQFormatter
from llm_bench.ingestion import YamlLoader
from llm_bench.metrics import calculate_cognitive_metrics, calculate_system_metrics
from llm_bench.runner import SequentialRunner
from llm_bench.runner.fewshot_assignment import load_assignment
from llm_bench.runner import manifest
from llm_bench.schemas import BenchmarkResult
from llm_bench.serving import start_server, stop_server
from llm_bench.serving import vllm as vllm_server
from llm_bench.telemetry import (
    CompositeTelemetryCollector,
    NvidiaSmiTelemetryCollector,
    NullTelemetryCollector,
    RemoteHttpTelemetryCollector,
    VllmMetricsTelemetryCollector,
)


# A run config lives at <config root>/runs/<name>.yaml; its tasks and models
# are looked up by name under <config root>/tasks and <config root>/models.
_RUN_CONFIG_PATH = os.getenv("RUN_CONFIG")
CONFIG_ROOT = Path(_RUN_CONFIG_PATH).parent.parent if _RUN_CONFIG_PATH else Path("configs")
TASKS_DIR = CONFIG_ROOT / "tasks"
MODELS_DIR = CONFIG_ROOT / "models"
PER_DATASET_EVAL_LIMIT = 5

# Outputs and logs are namespaced per run.
RUN_ID = os.getenv("RUN_ID", "manual")
OUTPUTS_DIR = Path("outputs") / RUN_ID
RAW_RESULTS_DIR = OUTPUTS_DIR / "raw"
REPORTS_DIR = OUTPUTS_DIR / "reports"
TMP_RESULTS_DIR = OUTPUTS_DIR / "tmp"
REJECTED_DIR = OUTPUTS_DIR / "rejected"
MANIFEST_PATH = OUTPUTS_DIR / "manifest.json"
SERVE_LOG_DIR = Path("logs/vllm") / RUN_ID

# Narrowing of the run config, e.g. one job per (model, dataset):
# RUN_MODELS / RUN_DATASETS are comma-separated config stems / dataset
# names. EVAL_OFFSET resumes the single selected dataset at that position of
# its full eval list.
RUN_MODELS = [m for m in os.getenv("RUN_MODELS", "").split(",") if m]
RUN_DATASETS = [d for d in os.getenv("RUN_DATASETS", "").split(",") if d]
EVAL_OFFSET = os.getenv("EVAL_OFFSET")

# Filled in as the run goes and rewritten to MANIFEST_PATH after every step.
MANIFEST: dict[str, Any] = {"run_id": RUN_ID, "models": {}}


def maybe_evict_hf_cache_between_models() -> None:
    if os.getenv("HF_EVICT_BETWEEN_MODELS", "0") != "1":
        return

    hf_home_raw = os.getenv("HF_HOME")
    if not hf_home_raw:
        return

    hf_home = Path(hf_home_raw)
    if not hf_home.exists() or not hf_home.is_dir():
        return

    removed_entries = 0
    for child in hf_home.iterdir():
        try:
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink(missing_ok=True)
            removed_entries += 1
        except Exception as exc:
            print(f"  Warning: failed to remove cache entry {child}: {exc}")

    hf_home.mkdir(parents=True, exist_ok=True)
    print(f"  Cleared Hugging Face cache entries: {removed_entries}")


def load_yaml(path: str | Path) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_dotenv(path: str | Path = ".env") -> None:
    dotenv_path = Path(path)
    if not dotenv_path.exists():
        return

    for line in dotenv_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue

        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def resolve_runtime_config_path(task_cfg: dict[str, Any]) -> Path:
    # TELEMETRY_CONFIG lets a launcher pass a config written for its job.
    return Path(os.getenv("TELEMETRY_CONFIG") or task_cfg["runtime"]["telemetry_config"])


def build_telemetry_collector(
    runtime_config: dict[str, Any],
    base_url: str | None = None,
    kv_memory: dict[str, Any] | None = None,
):
    node_collector = _build_node_collector(runtime_config)
    vllm_cfg = runtime_config.get("telemetry", {}).get("vllm_metrics", {})
    if base_url and vllm_cfg.get("enabled", False):
        return CompositeTelemetryCollector(
            node_collector,
            VllmMetricsTelemetryCollector(
                base_url,
                poll_interval_s=float(vllm_cfg.get("poll_interval_s", 0.1)),
                timeout_s=float(vllm_cfg.get("timeout_s", 1.0)),
            ),
            kv_memory=kv_memory,
        )
    return node_collector


def _build_node_collector(runtime_config: dict[str, Any]):
    telemetry_cfg = runtime_config.get("telemetry", {})
    if not telemetry_cfg.get("enabled", False):
        return NullTelemetryCollector()

    collector_name = telemetry_cfg.get("collector", "remote_http")

    if collector_name == "nvidia_smi":
        return NvidiaSmiTelemetryCollector(
            gpu_indices=telemetry_cfg.get("gpu_indices"),
            poll_interval_s=telemetry_cfg.get("poll_interval_s", 0.5),
        )

    if collector_name == "remote_http":
        endpoints = telemetry_cfg.get("endpoints", [])
        if not endpoints:
            raise ValueError("remote_http telemetry requires a non-empty endpoints list")
        return RemoteHttpTelemetryCollector(
            endpoints=endpoints,
            window_path=telemetry_cfg.get("window_path", "/window"),
            timeout_s=telemetry_cfg.get("timeout_s", 1.5),
            window_padding_s=telemetry_cfg.get("window_padding_s", 0.5),
        )

    raise ValueError(f"Unsupported telemetry collector: {collector_name}")


def model_max_tokens(model_cfg: dict[str, Any], task_cfg: dict[str, Any], task_id: str) -> int:
    """The model config's max_tokens (one number, or {task_id: number}),
    else the task's execution.max_tokens."""
    task_default = task_cfg.get("execution", {}).get("max_tokens", 1024)
    value = model_cfg.get("max_tokens", task_default)
    if isinstance(value, dict):
        value = value.get(task_id, task_default)
    return int(value)


def build_backend(
    model_cfg: dict[str, Any],
    base_url: str,
    max_tokens: int = 1024,
    diagnostics: dict[str, Any] | None = None,
    vllm_api: bool = False,
) -> OpenAIBackend:
    model_id = str(model_cfg["model_id"])

    api_key = os.getenv("LLM_API_KEY", "EMPTY")
    temperature = float(model_cfg.get("temperature", 0.0))
    diagnostics = diagnostics or {}

    return OpenAIBackend(
        model_id=model_id,
        base_url=base_url,
        api_key=api_key,
        temperature=temperature,
        max_tokens=max_tokens,
        stop_token_ids=model_cfg.get("stop_token_ids"),
        top_logprobs=int(diagnostics.get("top_logprobs", 0)),
        store_prompt_token_ids=bool(diagnostics.get("store_prompt_token_ids", False)),
        vllm_api=vllm_api,
    )


def build_formatter(task_cfg: dict[str, Any]):
    prompt_cfg = load_yaml(task_cfg["prompt"]["config"])
    task_type = task_cfg.get("task_type", "mcq")

    if task_type == "mcq":
        return MCQFormatter(
            system_prompt=prompt_cfg["system_prompt"],
            user_turn_template=prompt_cfg["user_turn_template"],
            fewshot_template=prompt_cfg.get("fewshot_template"),
            fewshot_header=prompt_cfg.get("fewshot_header"),
            fewshot_delimiter=prompt_cfg.get("fewshot_delimiter", "\n\n"),
        )

    if task_type == "generative":
        return GenerativeFormatter(
            system_prompt=prompt_cfg["system_prompt"],
            user_turn_template=prompt_cfg["user_turn_template"],
            fewshot_template=prompt_cfg.get("fewshot_template"),
            fewshot_delimiter=prompt_cfg.get("fewshot_delimiter", "\n\n"),
        )

    raise ValueError(f"Unsupported task_type: {task_type}")


def load_run_config() -> dict[str, Any]:
    """Load the run config named by $RUN_CONFIG.

    A run config names the tasks and models a run covers, by config file
    stem ({"tasks": [...], "models": [...]}). It is required, so that a run
    never falls back to every model in configs/models/.
    """
    run_config_path = os.getenv("RUN_CONFIG")
    if not run_config_path:
        raise RuntimeError(
            "RUN_CONFIG is not set. Set it to a configs/runs/*.yaml file."
        )
    return load_yaml(run_config_path)


def _filter_by_selection(configs: list[Path], selected_names: list[str] | None, kind: str) -> list[Path]:
    if not selected_names:
        return configs

    by_stem = {c.stem: c for c in configs}
    missing = [name for name in selected_names if name not in by_stem]
    if missing:
        raise ValueError(
            f"Run config selects unknown {kind}(s) not found in the catalog: {missing}. "
            f"Available: {sorted(by_stem)}"
        )

    return [by_stem[name] for name in selected_names]


def discover_task_configs(run_config: dict[str, Any] | None = None) -> list[Path]:
    """Discover task configs from configs/tasks/*.yaml, sorted by name.

    Narrowed to run_config["tasks"] (matched by file stem) when a run config
    with that key is provided; otherwise every non-template config is used.
    """
    configs = list(TASKS_DIR.glob("*.yaml"))
    configs = [c for c in configs if c.stem != "template"]
    configs = _filter_by_selection(configs, run_config.get("tasks") if run_config else None, "task")
    return sorted(configs)


def discover_model_configs(run_config: dict[str, Any] | None = None) -> list[Path]:
    """Discover model configs from configs/models/*.yaml, sorted by name.

    Narrowed to run_config["models"] (matched by file stem) when a run config
    with that key is provided; otherwise every config in the catalog is used.
    Non-recursive, so judge configs in configs/models/judges/ are not included.
    """
    configs = sorted(MODELS_DIR.glob("*.yaml"))
    configs = _filter_by_selection(configs, run_config.get("models") if run_config else None, "model")
    if RUN_MODELS:
        configs = _filter_by_selection(configs, RUN_MODELS, "model")
    return configs


def run_benchmark_for_model(
    model_cfg: dict[str, Any],
    model_name: str,
    task_cfg: dict[str, Any],
    runtime_cfg: dict[str, Any],
    base_url: str,
    task_id: str,
    run_config: dict[str, Any],
    server_state: dict[str, Any],
) -> tuple[Path, dict[str, Any]]:
    default_max_tokens = model_max_tokens(model_cfg, task_cfg, task_id)
    formatter = build_formatter(task_cfg)
    telemetry_collector = build_telemetry_collector(runtime_cfg, base_url, server_state.get("kv_memory"))

    num_fewshot = int(task_cfg.get("execution", {}).get("num_fewshot", 0))
    flush_every = int(task_cfg.get("execution", {}).get("flush_every", 10))
    max_consecutive_failures = int(task_cfg.get("execution", {}).get("max_consecutive_failures", 5))
    task_name = task_cfg.get("task_id", "task")

    enabled_datasets = selected_datasets(task_cfg)
    grouped_results: dict[str, list[dict]] = {}
    dataset_status: dict[str, Any] = {}

    RAW_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = RAW_RESULTS_DIR / task_id / f"{model_name}.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)

    for ds in enabled_datasets:
        dataset_name = ds["name"]
        try:
            dataset_config_path = ds["config"]

            loader = YamlLoader(dataset_config_path)
            data = loader.load()

            # No eval_limit key: the small PER_DATASET_EVAL_LIMIT default.
            # eval_limit: null: the whole eval split.
            if "eval_limit" in run_config:
                eval_limit = run_config["eval_limit"]
            elif "eval_limit" in ds:
                eval_limit = ds["eval_limit"]
            else:
                eval_limit = PER_DATASET_EVAL_LIMIT

            # Resumes a partial run: the eval list is processed in order, so
            # the first eval_offset samples are the ones already done.
            eval_offset = int(EVAL_OFFSET if EVAL_OFFSET is not None else (ds.get("eval_offset", 0) or 0))

            full_eval = data.get("eval", [])
            eval_samples = full_eval[eval_offset:]
            if eval_limit is not None:
                eval_samples = eval_samples[: int(eval_limit)]

            # Few-shot examples come from the dataset's fixed assignment file,
            # matched against the full eval list, so eval_offset cannot shift them.
            fewshot_assignment = None
            if num_fewshot > 0:
                fewshot_assignment = load_assignment(
                    ds["fewshot_assignment"], full_eval, data.get("fewshot", []), num_fewshot
                )

            # Per-dataset generation budget, falling back to the task's.
            max_tokens = int(ds.get("max_tokens", default_max_tokens))
            backend = build_backend(
                model_cfg, base_url, max_tokens=max_tokens, diagnostics=run_config.get("diagnostics"),
                vllm_api=server_state["vllm_api"],
            )

            tmp_output_path = TMP_RESULTS_DIR / task_id / model_name / f"{dataset_name}.json"
            tmp_output_path.parent.mkdir(parents=True, exist_ok=True)

            runner = SequentialRunner(
                backend=backend,
                formatter=formatter,
                task_name=task_name,
                dataset_name=dataset_name,
                output_path=tmp_output_path,
                num_fewshot=num_fewshot,
                fewshot_assignment=fewshot_assignment,
                flush_every=flush_every,
                telemetry_collector=telemetry_collector,
                max_consecutive_failures=max_consecutive_failures,
                index_offset=eval_offset,
                server_state=server_state,
                rejected_path=REJECTED_DIR / task_id / model_name / f"{dataset_name}.jsonl",
            )

            results = runner.run(eval_samples)
            grouped_results[dataset_name] = [r.model_dump(mode="json") for r in results]
            prefix_queries = vllm_server.prefix_cache_queries(base_url) if server_state["server_checks"] else None
            dataset_status[dataset_name] = {
                "attempted": len(eval_samples),
                "succeeded": len(results),
                "rejected": len(runner.rejected),
                "eval_offset": eval_offset,
                "max_tokens": max_tokens,
                "prefix_cache_queries_after": prefix_queries,
                "error": None,
            }
            print(
                f"  Dataset {dataset_name}: {len(results)}/{len(eval_samples)} results, "
                f"{len(runner.rejected)} rejected, prefix-cache queries so far: {prefix_queries}"
            )
            if model_cfg.get("enable_prefix_caching") is False and prefix_queries:
                raise RuntimeError(f"prefix caching is disabled but the server counted {prefix_queries} prefix-cache queries")
        except Exception as exc:
            # A failed dataset does not stop the others.
            print(f"  ERROR dataset {dataset_name}: {exc}")
            dataset_status[dataset_name] = {"attempted": None, "succeeded": 0, "error": str(exc)}

        # Written after every dataset, so a later failure keeps earlier results.
        raw_path.write_text(json.dumps(grouped_results, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"  Raw results: {raw_path}")
    return raw_path, dataset_status


def selected_datasets(task_cfg: dict[str, Any]) -> list[dict[str, Any]]:
    enabled = [d for d in task_cfg.get("datasets", []) if d.get("enabled", True)]
    if RUN_DATASETS:
        enabled = [d for d in enabled if d["name"] in RUN_DATASETS]
    return enabled


def load_model_config(model_name: str) -> dict[str, Any]:
    return load_yaml(MODELS_DIR / f"{model_name}.yaml")


def compute_and_save_metrics(
    model_name: str,
    raw_path: Path,
    task_id: str,
    systems_profile: dict[str, Any],
    cognitive_profile: dict[str, Any],
    reasoning_model: bool = False,
    serving_memory: dict[str, Any] | None = None,
) -> tuple[Path, Path | None]:
    with open(raw_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    # Expect grouped-by-dataset raw format: a dict mapping dataset -> list[results]
    if not isinstance(raw_data, dict):
        raise ValueError(f"Expected grouped raw results (dict) in {raw_path}, got {type(raw_data)}")

    flattened: list[dict] = []
    for ds_name, items in raw_data.items():
        if isinstance(items, list):
            flattened.extend(items)

    all_results = [BenchmarkResult(**r) for r in flattened]

    overall_summary = calculate_system_metrics(all_results, systems_profile)
    if serving_memory:
        # Per-GPU split of vLLM's reservation, from the startup log and
        # /metrics, next to the per-request telemetry it explains.
        overall_summary["serving_memory"] = serving_memory

    # Write summaries into per-model directory under task
    task_model_dir = REPORTS_DIR / task_id / model_name
    task_model_dir.mkdir(parents=True, exist_ok=True)

    systems_summary_path = task_model_dir / "systems_summary.json"
    systems_summary_path.write_text(json.dumps(overall_summary, indent=2), encoding="utf-8")

    cognitive_summary_path = None
    if cognitive_profile.get("enabled", True):
        cognitive_overall_summary = calculate_cognitive_metrics(all_results, cognitive_profile, reasoning_model=reasoning_model)

        cognitive_summary_path = task_model_dir / "cognitive_summary.json"
        cognitive_summary_path.write_text(json.dumps(cognitive_overall_summary, indent=2), encoding="utf-8")

    return systems_summary_path, cognitive_summary_path


def load_task_bundle(task_cfg_path: Path) -> dict[str, Any]:
    """Preload a task's static pieces (profiles, runtime config, id) once.

    None of it depends on the model, so it is loaded once per task.
    """
    task_cfg = load_yaml(task_cfg_path)
    task_id = task_cfg.get("task_id")
    if not task_id:
        raise ValueError(f"Task config {task_cfg_path} missing 'task_id' field")

    systems_profile = load_yaml(task_cfg["metrics"]["systems_profile"])
    cognitive_profile_path = task_cfg.get("metrics", {}).get("cognitive_profile")
    cognitive_profile = load_yaml(cognitive_profile_path) if cognitive_profile_path else {"enabled": False}
    runtime_cfg = load_yaml(resolve_runtime_config_path(task_cfg))

    return {
        "task_id": task_id,
        "task_cfg": task_cfg,
        "systems_profile": systems_profile,
        "cognitive_profile": cognitive_profile,
        "runtime_cfg": runtime_cfg,
    }


def model_manifest_entry(model_cfg: dict[str, Any], task_bundles: list[dict[str, Any]], serve_port: int) -> dict[str, Any]:
    chat_template = model_cfg.get("chat_template")
    return {
        "model_id": model_cfg.get("model_id"),
        "revision": model_cfg.get("revision"),
        "max_model_len": model_cfg.get("max_model_len"),
        "gpu_memory_utilization": model_cfg.get("gpu_memory_utilization"),
        "tensor_parallel_size": model_cfg.get("tensor_parallel_size"),
        "enable_prefix_caching": model_cfg.get("enable_prefix_caching"),
        "chat_template": chat_template,
        "chat_template_sha256": manifest.sha256_file(chat_template) if chat_template else None,
        "stop_token_ids": model_cfg.get("stop_token_ids"),
        "temperature": float(model_cfg.get("temperature", 0.0)),
        "max_tokens": {b["task_id"]: model_max_tokens(model_cfg, b["task_cfg"], b["task_id"]) for b in task_bundles},
        "base_url": model_cfg.get("base_url"),
        # The launch arguments minus the distributed-executor flag, which
        # depends on the allocation (see serve_mode).
        "vllm_args": None if model_cfg.get("base_url") else vllm_server.build_args(model_cfg, serve_port, distributed=False),
    }


def run_single_model(
    model_config_path: Path,
    task_bundles: list[dict[str, Any]],
    serve_port: int,
    startup_timeout_s: int,
    run_config: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """Serve one model once, generate across every task, then compute
    metrics for every task after the server has stopped, so GPU metrics
    (BERTScore) have the GPU to themselves.
    """
    model_name = model_config_path.stem
    model_cfg = load_yaml(model_config_path)

    print(f"\n== Model: {model_name} ==")
    manifest_entry = model_manifest_entry(model_cfg, task_bundles, serve_port)
    MANIFEST["models"][model_name] = manifest_entry
    manifest.write_manifest(MANIFEST_PATH, MANIFEST)

    # Pass 1: generation, while the server is up. A task that failed here is
    # skipped in pass 2.
    raw_results: dict[str, tuple[Path, Any] | Exception] = {}
    handle = None
    try:
        model_startup_timeout_s = int(model_cfg.get("startup_timeout_s", startup_timeout_s))
        handle = start_server(
            model_cfg=model_cfg,
            model_name=model_name,
            port=serve_port,
            logs_dir=SERVE_LOG_DIR,
            timeout_s=model_startup_timeout_s,
        )
        print(f"  Serving at {handle.base_url} (mode={handle.mode})")
        os.environ["LLM_BASE_URL"] = handle.base_url

        manifest_entry["serve_mode"] = handle.mode
        server_checks = handle.kind == "vllm"
        if server_checks:
            # Startup assertions: any failure aborts this model before a request is sent.
            manifest_entry["vllm_log"] = str(handle.log_path)
            manifest_entry["startup"] = vllm_server.startup_log_checks(handle.log_path, model_cfg)
            manifest_entry["end_of_turn"] = vllm_server.end_of_turn_check(handle.base_url, model_cfg)
            manifest_entry["prefix_cache_queries_at_start"] = vllm_server.prefix_cache_queries(handle.base_url)
            manifest_entry["kv_memory"] = vllm_server.kv_cache_memory(handle.base_url, model_cfg, manifest_entry["startup"])
            manifest.write_manifest(MANIFEST_PATH, MANIFEST)
            print(f"  Startup checks passed: {json.dumps({k: v for k, v in manifest_entry['startup'].items() if k != 'startup_lines'})}")

        # One per server start, shared by every dataset's runner, so only the
        # very first request sent to this server is flagged is_first_request.
        server_state: dict[str, Any] = {
            "requests_sent": 0,
            "kv_memory": manifest_entry.get("kv_memory"),
            "server_checks": server_checks,
            "vllm_api": bool(model_cfg.get("vllm_api", server_checks)),
        }

        for bundle in task_bundles:
            task_id = bundle["task_id"]
            print(f"\n  -- Task: {task_id} --")
            try:
                raw_results[task_id] = run_benchmark_for_model(
                    model_cfg, model_name, bundle["task_cfg"], bundle["runtime_cfg"], handle.base_url, task_id,
                    run_config, server_state,
                )
                manifest_entry.setdefault("datasets", {}).update(
                    {f"{task_id}/{name}": status for name, status in raw_results[task_id][1].items()}
                )
                manifest.write_manifest(MANIFEST_PATH, MANIFEST)
            except Exception as exc:
                print(f"  ERROR generating {model_name} on task {task_id}: {exc}")
                raw_results[task_id] = exc
    except Exception as exc:
        print(f"ERROR starting {model_name}: {exc}")
        for bundle in task_bundles:
            raw_results[bundle["task_id"]] = exc
    finally:
        serve_mode = handle.mode if handle is not None else "unknown"
        stop_server(handle)
        if handle is not None and handle.kind == "vllm":
            time.sleep(8)
        maybe_evict_hf_cache_between_models()

    # Pass 2: metrics computation, now that the GPU is free.
    entries_by_task: dict[str, dict[str, Any]] = {}
    for bundle in task_bundles:
        task_id = bundle["task_id"]
        result = raw_results.get(task_id)
        if isinstance(result, Exception):
            entries_by_task[task_id] = {"model_name": model_name, "error": str(result)}
            continue

        raw_path, dataset_status = result
        try:
            systems_path, cognitive_path = compute_and_save_metrics(
                model_name,
                raw_path,
                task_id,
                bundle["systems_profile"],
                bundle["cognitive_profile"],
                reasoning_model=bool(model_cfg.get("reasoning", False)),
                serving_memory=manifest_entry.get("kv_memory"),
            )
            print(f"    Systems summary: {systems_path}")
            if cognitive_path:
                print(f"    Cognitive summary: {cognitive_path}")
            entries_by_task[task_id] = {
                "model_name": model_name,
                "raw_results": str(raw_path),
                "systems_summary": str(systems_path),
                "cognitive_summary": str(cognitive_path) if cognitive_path else None,
                "serve_mode": serve_mode,
                "datasets": dataset_status,
            }
        except Exception as exc:
            print(f"  ERROR computing metrics for {model_name} on task {task_id}: {exc}")
            entries_by_task[task_id] = {"model_name": model_name, "error": str(exc)}

    # Free the metrics pass's GPU memory (BERTScore) before the next model starts.
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    return entries_by_task


def run_manifest(run_config: dict[str, Any], task_bundles: list[dict[str, Any]]) -> dict[str, Any]:
    datasets = [ds for b in task_bundles for ds in selected_datasets(b["task_cfg"])]
    fewshot = {}
    for b in task_bundles:
        for ds in selected_datasets(b["task_cfg"]):
            if int(b["task_cfg"].get("execution", {}).get("num_fewshot", 0)) > 0:
                fewshot[f"{b['task_id']}/{ds['name']}"] = {
                    "path": ds["fewshot_assignment"],
                    "sha256": manifest.sha256_file(ds["fewshot_assignment"]),
                }
    local_files = {}
    for path in run_config.get("local_data_files", []):
        if not Path(path).exists():
            raise RuntimeError(f"local data file {path} (run config local_data_files) does not exist")
        local_files[path] = manifest.sha256_file(path)
    bertscore = [
        {k: v for k, v in m.items() if k != "enabled"}
        for b in task_bundles
        for m in (b["cognitive_profile"].get("similarity") or {}).get("metrics", [])
        if isinstance(m, dict) and m.get("name") == "bertscore"
    ]
    return {
        "run_config": os.environ.get("RUN_CONFIG"),
        "run_config_contents": run_config,
        "selection": {"RUN_MODELS": RUN_MODELS, "RUN_DATASETS": RUN_DATASETS, "EVAL_OFFSET": EVAL_OFFSET},
        "framework": manifest.framework_commit(),
        "versions": manifest.package_versions(),
        "hosts": manifest.host_info(OUTPUTS_DIR),
        "datasets": manifest.dataset_revisions([ds["config"] for ds in datasets]),
        "fewshot_assignments": fewshot,
        "local_data_files": local_files,
        "bertscore": bertscore,
    }


def main() -> None:
    load_dotenv()

    run_config = load_run_config()
    print(f"Using run config: {os.environ['RUN_CONFIG']}")

    task_configs = discover_task_configs(run_config)
    if not task_configs:
        print(f"No task configs found in {TASKS_DIR}/ (excluding template.yaml)")
        return

    model_configs = discover_model_configs(run_config)
    if not model_configs:
        print(f"No model configs found in {MODELS_DIR}/")
        return

    serve_port = int(os.getenv("SERVE_PORT", "8000"))
    startup_timeout_s = int(os.getenv("VLLM_STARTUP_TIMEOUT_S", "1800"))

    task_bundles: list[dict[str, Any]] = []
    broken_tasks: list[dict[str, Any]] = []
    for task_cfg_path in task_configs:
        try:
            task_bundles.append(load_task_bundle(task_cfg_path))
        except Exception as exc:
            print(f"ERROR processing task {task_cfg_path.stem}: {exc}")
            broken_tasks.append({"task_id": task_cfg_path.stem, "error": str(exc)})

    # Only tasks with a dataset left after RUN_DATASETS.
    task_bundles = [b for b in task_bundles if selected_datasets(b["task_cfg"])]
    if EVAL_OFFSET is not None and sum(len(selected_datasets(b["task_cfg"])) for b in task_bundles) != 1:
        raise RuntimeError("EVAL_OFFSET resumes one dataset: select exactly one with RUN_DATASETS")

    task_models: dict[str, list[dict[str, Any]]] = {b["task_id"]: [] for b in task_bundles}

    MANIFEST.update(run_manifest(run_config, task_bundles))
    manifest.write_manifest(MANIFEST_PATH, MANIFEST)

    for model_config_path in model_configs:
        entries_by_task = run_single_model(model_config_path, task_bundles, serve_port, startup_timeout_s, run_config)
        for task_id, entry in entries_by_task.items():
            task_models[task_id].append(entry)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    all_summaries = {"tasks": []}
    for bundle in task_bundles:
        task_id = bundle["task_id"]
        task_summary = {"task_id": task_id, "models": task_models[task_id]}
        task_report_dir = REPORTS_DIR / task_id
        task_report_dir.mkdir(parents=True, exist_ok=True)
        summary_path = task_report_dir / "summary.json"
        summary_path.write_text(json.dumps(task_summary, indent=2), encoding="utf-8")
        print(f"\nTask report written to: {summary_path}")
        all_summaries["tasks"].append(task_summary)
    all_summaries["tasks"].extend(broken_tasks)

    # Write overall multi-task summary
    overall_summary_path = REPORTS_DIR / "run_summary.json"
    overall_summary_path.write_text(json.dumps(all_summaries, indent=2), encoding="utf-8")
    print(f"\n{'='*80}")
    print(f"Overall multi-task summary written to: {overall_summary_path}")
    print(f"{'='*80}")

    # Failures at every level: a task config, a model on a task, a dataset
    # (an error, or no sample answered).
    failures = [t["task_id"] for t in all_summaries["tasks"] if "error" in t]
    for task in all_summaries["tasks"]:
        for entry in task.get("models", []):
            if "error" in entry:
                failures.append(f"{task['task_id']}/{entry['model_name']}")
            failures += [
                f"{task['task_id']}/{entry['model_name']}/{name}"
                for name, status in entry.get("datasets", {}).items()
                if status.get("error") or (status.get("attempted") and not status.get("succeeded"))
            ]
    print("\nRun complete" + (f", with failures: {', '.join(failures)}" if failures else ""))
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
