"""Compare the framework's own timing metrics (TTFT, end-to-end latency,
pooled ITL) with vLLM's /metrics endpoint for the same requests.

The tasks given run in one vLLM session between a single before/after
/metrics scrape, so vLLM's numbers are summed over every task; run one task
at a time for per-task numbers (analysis/timing_validation.py reads one run
per task):

    python3 validation/vllm_metrics_validation.py cdkr
    python3 validation/vllm_metrics_validation.py oecr

Outputs go to outputs/vllm_metrics_validation/validation_<tasks>/.
"""
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

RUN_ID = os.environ.setdefault("RUN_ID", "vllm_metrics_validation")

from llm_bench.cli.run import (
    RAW_RESULTS_DIR,
    load_task_bundle,
    load_yaml,
    run_benchmark_for_model,
    compute_and_save_metrics,
)
from llm_bench.serving import start_vllm, stop_vllm

MODEL_CONFIG_PATH = Path("configs/models/llama3_8b_instruct.yaml")
TASKS = sys.argv[1:] or ["cdkr", "oecr"]
TASK_CONFIG_PATHS = [Path(f"configs/tasks/validation/{task}.yaml") for task in TASKS]

VALIDATION_OUT_DIR = Path("outputs") / RUN_ID / f"validation_{'_'.join(TASKS)}"
VALIDATION_OUT_DIR.mkdir(parents=True, exist_ok=True)


def scrape_metrics(base_url: str) -> str:
    # /metrics is at the server root, not under /v1.
    root = base_url.rstrip("/")
    if root.endswith("/v1"):
        root = root[: -len("/v1")]
    url = root + "/metrics"
    with urllib.request.urlopen(url, timeout=30) as resp:
        return resp.read().decode("utf-8")


def parse_histogram_sum_count(metrics_text: str, metric_name: str) -> tuple[float | None, float | None]:
    """Sum across all label combinations for one histogram's _sum and _count series."""
    sum_pattern = re.compile(rf'^{re.escape(metric_name)}_sum(\{{[^}}]*\}})?\s+([0-9eE+\-.]+)', re.MULTILINE)
    count_pattern = re.compile(rf'^{re.escape(metric_name)}_count(\{{[^}}]*\}})?\s+([0-9eE+\-.]+)', re.MULTILINE)
    total_sum = sum(float(m.group(2)) for m in sum_pattern.finditer(metrics_text))
    total_count = sum(float(m.group(2)) for m in count_pattern.finditer(metrics_text))
    return (total_sum if sum_pattern.search(metrics_text) else None,
            total_count if count_pattern.search(metrics_text) else None)


def discover_histogram_names(metrics_text: str, keywords: list[str]) -> list[str]:
    names = set()
    for line in metrics_text.splitlines():
        if line.startswith("# TYPE") and "histogram" in line:
            parts = line.split()
            if len(parts) >= 3:
                name = parts[2]
                if any(kw in name for kw in keywords):
                    names.add(name)
    return sorted(names)


def main():
    model_cfg = load_yaml(MODEL_CONFIG_PATH)
    model_name = MODEL_CONFIG_PATH.stem

    task_bundles = [load_task_bundle(p) for p in TASK_CONFIG_PATHS]

    print(f"Starting vLLM for {model_name} with production flags...")
    handle = start_vllm(
        model_cfg=model_cfg,
        model_name=model_name,
        port=8000,
        logs_dir="logs/vllm",
        timeout_s=int(model_cfg.get("startup_timeout_s", 1800)),
    )
    print(f"Serving at {handle.base_url} (mode={handle.mode})")

    try:
        # Let the server settle briefly before the "before" snapshot.
        time.sleep(3)
        before_text = scrape_metrics(handle.base_url)
        (VALIDATION_OUT_DIR / "metrics_before.txt").write_text(before_text)

        histogram_names = discover_histogram_names(
            before_text, ["time_to_first_token", "time_per_output_token", "e2e_request_latency", "request_latency"]
        )
        print("Discovered relevant histogram metric names:", histogram_names)
        (VALIDATION_OUT_DIR / "discovered_histogram_names.json").write_text(json.dumps(histogram_names, indent=2))

        raw_results = {}
        server_state = {"requests_sent": 0, "kv_memory": None, "server_checks": True, "vllm_api": True}
        for bundle in task_bundles:
            task_id = bundle["task_id"]
            print(f"\n-- Running task {task_id} --")
            raw_results[task_id] = run_benchmark_for_model(
                model_cfg, model_name, bundle["task_cfg"], bundle["runtime_cfg"], handle.base_url, task_id,
                {}, server_state,
            )

        after_text = scrape_metrics(handle.base_url)
        (VALIDATION_OUT_DIR / "metrics_after.txt").write_text(after_text)

    finally:
        stop_vllm(handle)
        time.sleep(5)

    framework_summaries = {}
    for bundle in task_bundles:
        task_id = bundle["task_id"]
        raw_path = RAW_RESULTS_DIR / task_id / f"{model_name}.json"
        systems_path, _ = compute_and_save_metrics(
            model_name=model_name,
            raw_path=raw_path,
            task_id=task_id,
            systems_profile=bundle["systems_profile"],
            cognitive_profile=bundle["cognitive_profile"],
        )
        framework_summaries[task_id] = json.loads(systems_path.read_text())

    vllm_deltas = {}
    for name in histogram_names:
        before_sum, before_count = parse_histogram_sum_count(before_text, name)
        after_sum, after_count = parse_histogram_sum_count(after_text, name)
        if before_sum is None or after_sum is None:
            continue
        delta_sum = after_sum - before_sum
        delta_count = after_count - before_count
        mean_s = (delta_sum / delta_count) if delta_count else None
        vllm_deltas[name] = {
            "delta_sum": delta_sum,
            "delta_count": delta_count,
            "mean_seconds": mean_s,
            "mean_ms": mean_s * 1000 if mean_s is not None else None,
        }

    (VALIDATION_OUT_DIR / "vllm_metric_deltas.json").write_text(json.dumps(vllm_deltas, indent=2))
    (VALIDATION_OUT_DIR / "framework_summaries.json").write_text(json.dumps(framework_summaries, indent=2))

    print("\n=== vLLM-reported histogram means (ms) ===")
    for name, d in vllm_deltas.items():
        print(f"  {name}: mean={d['mean_ms']:.4f} ms over {d['delta_count']:.0f} samples")

    print("\nDone. Validation outputs written to:", VALIDATION_OUT_DIR)


if __name__ == "__main__":
    main()
