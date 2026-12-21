"""Per-request KV cache and estimated GPU memory in use, Llama runs.

nvidia-smi shows vLLM's reservation (gpu_memory_utilization), not what is in
use, so the telemetry memory reading is flat. For runs that send one request
at a time with prefix caching off, the KV cache in use follows from the token
count:

    kv_bytes_per_token_per_gpu = 2 (K,V) * layers * (kv_heads / tp) * head_dim * dtype_bytes
    kv_in_use = ceil(tokens / block_size) * block_size * kv_bytes_per_token_per_gpu
    estimated_in_use_node = nvidia_smi_used_node - kv_pool + kv_in_use

Validation: vLLM logs its measured "GPU KV cache usage" every 10 s. For each
log line with exactly one running request, the tokens that request held at
that second (prompt + tokens streamed so far, from ttft and the inter-token
latencies) predict the logged percentage.

    python3 analysis/kv_memory_llama.py --out outputs/llama_memory outputs/<RUN_ID> [...]

The vLLM log path in each run's manifest is resolved against the working
directory.
"""

import argparse
import json
import math
import re
import statistics as st
from datetime import datetime, timedelta
from pathlib import Path

GIB = 1024**3
MIB = 1024**2
DTYPE_BYTES = {"torch.bfloat16": 2, "torch.float16": 2, "torch.float32": 4}
LOG_LINE = re.compile(
    r"INFO (\d\d-\d\d \d\d:\d\d:\d\d) \[loggers\.py:\d+\] Engine \d+: .*?Running: (\d+) reqs, Waiting: (\d+) reqs, GPU KV cache usage: ([\d.]+)%"
)


def hf_config(model_id: str, revision: str) -> dict:
    from huggingface_hub import hf_hub_download

    return json.loads(Path(hf_hub_download(model_id, "config.json", revision=revision)).read_text())


def parse_capacity(startup: dict) -> int:
    line = startup["startup_lines"]["gpu_kv_cache_size"][0]
    return int(re.search(r"([\d,]+) tokens", line).group(1).replace(",", ""))


def token_times(row: dict) -> tuple[datetime, list[datetime]]:
    """Request start and the arrival time of each streamed token."""
    end = datetime.fromisoformat(row["timestamp"])
    start = end - timedelta(milliseconds=row["total_latency_ms"])
    t = start + timedelta(milliseconds=row["ttft_ms"])
    times = [t]
    for itl in row["inter_token_latencies_ms"]:
        t += timedelta(milliseconds=itl)
        times.append(t)
    return start, times


def analyse_run(run_dir: Path, block_size: int) -> dict:
    manifest = json.loads((run_dir / "manifest.json").read_text())
    out = {"run_id": manifest["run_id"], "models": {}}
    for model_key, entry in manifest["models"].items():
        cfg = hf_config(entry["model_id"], entry["revision"])
        tp = int(entry["tensor_parallel_size"])
        head_dim = cfg.get("head_dim") or cfg["hidden_size"] // cfg["num_attention_heads"]
        dtype_bytes = DTYPE_BYTES[entry["startup"]["dtype"]]
        per_token = 2 * cfg["num_hidden_layers"] * (cfg["num_key_value_heads"] // tp) * head_dim * dtype_bytes
        capacity = parse_capacity(entry["startup"])
        total_blocks = capacity // block_size
        pool = capacity * per_token

        rows = []
        for raw in sorted((run_dir / "raw").glob(f"*/{model_key}.json")):
            for dataset, items in json.loads(raw.read_text()).items():
                rows += [(dataset, r) for r in items]

        per_dataset: dict[str, dict] = {}
        windows = []
        for dataset, r in rows:
            tokens = r["input_tokens"] + r["output_tokens"]
            blocks = math.ceil(tokens / block_size)
            kv = blocks * block_size * per_token
            nodes = {}
            for n in (r["backend_metrics"].get("system") or {}).get("node_results", []):
                used = n["gpu_memory_used_mb_max"] * MIB
                nodes[n["node"]] = {"nvidia_smi_used_gib": used / GIB, "estimated_in_use_gib": (used - pool + kv) / GIB}
            d = per_dataset.setdefault(dataset, {"kv_gib": [], "kv_pct": [], "nodes": {}})
            d["kv_gib"].append(kv / GIB)
            d["kv_pct"].append(100 * blocks / total_blocks)
            for node, v in nodes.items():
                nd = d["nodes"].setdefault(node, {"nvidia_smi_used_gib": [], "estimated_in_use_gib": []})
                for k in nd:
                    nd[k].append(v[k])
            windows.append((r["input_tokens"], *token_times(r)))

        summary = {}
        for dataset, d in per_dataset.items():
            summary[dataset] = {
                "requests": len(d["kv_gib"]),
                "kv_in_use_gib": {"mean": st.mean(d["kv_gib"]), "max": max(d["kv_gib"])},
                "kv_in_use_pct_of_pool": {"mean": st.mean(d["kv_pct"]), "max": max(d["kv_pct"])},
                "per_node": {
                    node: {
                        "nvidia_smi_used_gib": {"min": min(v["nvidia_smi_used_gib"]), "max": max(v["nvidia_smi_used_gib"])},
                        "estimated_in_use_gib": {
                            "mean": st.mean(v["estimated_in_use_gib"]),
                            "max": max(v["estimated_in_use_gib"]),
                        },
                    }
                    for node, v in sorted(d["nodes"].items())
                },
            }

        out["models"][model_key] = {
            "kv_bytes_per_token_per_gpu": per_token,
            "kv_pool_tokens": capacity,
            "kv_pool_gib_per_gpu": pool / GIB,
            "block_size": block_size,
            "model_loading": entry["startup"]["startup_lines"]["model_loading"],
            "datasets": summary,
            "validation": validate(Path(entry["vllm_log"]), windows, block_size, total_blocks),
        }
    return out


def validate(log_path: Path, windows: list, block_size: int, total_blocks: int) -> dict:
    """Compare vLLM's logged KV usage with the usage predicted from token counts."""
    if not log_path.exists():
        return {"error": f"{log_path} not found"}
    text = log_path.read_text(encoding="utf-8", errors="replace")
    chunk = re.search(r"Chunked prefill is enabled with max_num_batched_tokens=(\d+)", text)
    prefill_chunk = int(chunk.group(1)) if chunk else 10**9
    # vLLM's log stamps omit the year; the run's own timestamps supply it.
    windows.sort(key=lambda w: w[1])
    year = windows[0][1].year
    diffs: dict[str, list[float]] = {}
    for m in LOG_LINE.finditer(text):
        stamp, running, waiting, pct = m.groups()
        if int(running) != 1 or int(waiting) != 0:
            continue
        t = datetime.strptime(f"{year}-{stamp}", "%Y-%m-%d %H:%M:%S")
        # The log line is printed at a whole second, up to 1 s after the stats
        # it reports; accept any instant in [t-1, t].
        active = [w for w in windows if w[1] <= t and w[2][-1] >= t - timedelta(seconds=1)]
        if len(active) != 1:
            continue
        input_tokens, _, times = active[0]
        best, phase = None, None
        for instant in (t - timedelta(seconds=1), t - timedelta(seconds=0.5), t):
            streamed = sum(1 for x in times if x <= instant)
            if streamed:
                held_options = [input_tokens + streamed]
            else:
                # Prefill: chunked prefill allocates the prompt's blocks one
                # chunk (max_num_batched_tokens) at a time.
                held_options = [min(input_tokens, c * prefill_chunk) for c in range(1, math.ceil(input_tokens / prefill_chunk) + 1)]
            for held in held_options:
                pred = 100 * math.ceil(held / block_size) / total_blocks
                if best is None or abs(pred - float(pct)) < abs(best):
                    best, phase = pred - float(pct), "decode" if streamed else "prefill"
        diffs.setdefault(phase, []).append(abs(best))
    result = {"prefill_chunk_tokens": prefill_chunk}
    for phase, absd in diffs.items():
        absd.sort()
        result[phase] = {
            "matched_log_samples": len(absd),
            "abs_diff_pct_points": {"median": st.median(absd), "p95": absd[int(0.95 * (len(absd) - 1))], "max": absd[-1]},
            "within_0_1_pct_points": sum(d <= 0.1 for d in absd) / len(absd),
        }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dirs", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--block-size", type=int, default=16, help="vLLM KV block size (16 is the CUDA default)")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for run_dir in args.run_dirs:
        result = analyse_run(run_dir, args.block_size)
        (args.out / f"{result['run_id']}.json").write_text(json.dumps(result, indent=1) + "\n")
        for model, m in result["models"].items():
            v = m["validation"]
            print(f"{result['run_id']} {model}: pool {m['kv_pool_gib_per_gpu']:.2f} GiB/GPU, validation {json.dumps(v)}")
            for ds, s in m["datasets"].items():
                nodes = "; ".join(
                    f"{n} smi {x['nvidia_smi_used_gib']['max']:.2f} est {x['estimated_in_use_gib']['mean']:.2f}/{x['estimated_in_use_gib']['max']:.2f}"
                    for n, x in s["per_node"].items()
                )
                print(f"   {ds}: KV mean {s['kv_in_use_gib']['mean']:.3f} max {s['kv_in_use_gib']['max']:.3f} GiB ({s['kv_in_use_pct_of_pool']['max']:.1f}% max) | {nodes}")


if __name__ == "__main__":
    main()
