"""Framework timing vs vLLM's own Prometheus histograms.

Reads the two validation runs written by validation/vllm_metrics_validation.py
and compares mean E2E latency, TTFT and inter-token latency (framework: pooled
over all tokens; vLLM: time per output token).

    python3 analysis/timing_validation.py <out dir>
"""

import csv
import json
import sys
from pathlib import Path

ROOT = Path("outputs/vllm_metrics_validation")
RUNS = {"cdkr": "validation_cdkr_good", "oecr": "validation_oecr"}
METRICS = (("E2E latency (ms)", ("latency", "total_latency_ms", "mean"), "vllm:e2e_request_latency_seconds"),
           ("TTFT (ms)", ("latency", "ttft_ms", "mean"), "vllm:time_to_first_token_seconds"),
           ("ITL (ms)", ("inter_token_latency", "pooled", "mean"), "vllm:request_time_per_output_token_seconds"))


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for task, run in RUNS.items():
        summary = json.loads((ROOT / run / "framework_summaries.json").read_text())[task]
        deltas = json.loads((ROOT / run / "vllm_metric_deltas.json").read_text())
        for group in summary["groups"]:
            for name, path, hist in METRICS:
                fw = group["metrics"]
                for key in path:
                    fw = fw[key]
                vl = deltas[hist]["mean_ms"]
                rows.append([task, group["dataset"], group["sample_count"], name, round(fw, 2), round(vl, 2),
                             round(fw - vl, 2), round(100 * (fw - vl) / vl, 2)])
    with open(out / "timing_validation.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["task", "dataset", "n", "metric", "framework", "vllm", "difference", "difference (%)"])
        w.writerows(rows)
    for r in rows:
        print(*r, sep="\t")


if __name__ == "__main__":
    main()
