"""Estimated KV cache and GPU memory in use for the Qwen runs, from vLLM's
own logged KV-cache usage.

Why not the token-count formula used for Llama (kv_memory_llama.py):
both Qwen3.6 models are hybrid (attention plus mamba-style layers; vLLM
logs mamba settings), so KV per token is not 2 x layers x heads x dim.
Instead, vLLM prints "GPU KV cache usage: X%" every ~10 s and the pool size
("Available KV cache memory: Y GiB" per GPU) at start-up:

    kv_in_use_gib(sample) = X / 100 * Y
    per request: peak over the samples taken while it was the only request
    estimated_in_use_node = nvidia_smi_used_node_max - Y + kv_in_use_peak

Limits (these are estimates): one sample per ~10 s, so a request's true peak can be
missed (its last tokens fall between samples) and requests shorter than the
interval may have no sample (reported as coverage). vLLM's log clock and the
stored timestamps can differ by a whole-hour offset (time zone); the offset
is 0 or +1 h (summer time), chosen as the one that puts the
most single-request log samples inside request windows; a log with under
90% of its samples matched belongs to another run and is not used.

Sanity check: within a request, usage should rise with the tokens held
(prompt + tokens streamed so far, from ttft and inter-token latencies);
a least-squares fit of usage on tokens held is reported (R^2, slope).

    python3 analysis/kv_memory_qwen.py --out outputs/qwen_memory
"""
from __future__ import annotations

import argparse
import json
import re
import statistics as st
from datetime import datetime, timedelta
from pathlib import Path

M = Path(".")
RUNS = [  # run dir, model key
    ("175452", "qwen3_6_27b_awq_quanttrio"),
    ("175452_oecr_src", "qwen3_6_27b_awq_quanttrio"),
    ("175575", "qwen3_6_35b_a3b_awq_quanttrio"),
    ("175592", "qwen3_6_35b_a3b_awq_quanttrio"),
    ("175620", "qwen3_6_35b_a3b_awq_quanttrio"),
]
USAGE = re.compile(r"INFO (\d\d-\d\d \d\d:\d\d:\d\d) \[loggers\.py:\d+\] Engine \d+: .*?Running: (\d+) reqs, Waiting: (\d+) reqs, GPU KV cache usage: ([\d.]+)%")
POOL = re.compile(r"Available KV cache memory: ([\d.]+) GiB")
POOL_TOKENS = re.compile(r"GPU KV cache size: ([\d,]+) tokens")
MIB, GIB = 1024**2, 1024**3


def windows_of(rows: list[dict]) -> list[dict]:
    out = []
    for r in rows:
        end = datetime.fromisoformat(r["timestamp"])
        start = end - timedelta(milliseconds=r["total_latency_ms"])
        t = start + timedelta(milliseconds=r.get("ttft_ms") or 0)
        times = [t]
        for itl in r.get("inter_token_latencies_ms") or []:
            t += timedelta(milliseconds=itl)
            times.append(t)
        out.append({"r": r, "start": start, "end": end, "times": times})
    return sorted(out, key=lambda w: w["start"])


def fit(xs: list[float], ys: list[float]) -> dict:
    n = len(xs)
    if n < 3:
        return {"n": n}
    mx, my = st.mean(xs), st.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx if sxx else 0.0
    icpt = my - slope * mx
    ss_res = sum((y - icpt - slope * x) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    return {"n": n, "slope_pct_per_1k_tokens": 1000 * slope, "intercept_pct": icpt, "r2": 1 - ss_res / ss_tot if ss_tot else None}


LOGS = {  # every vLLM log of each model; the raw files were written by several jobs (resumes)
    "qwen3_6_27b_awq_quanttrio": ["175452_oecr_src", "175452", "175621"],
    "qwen3_6_35b_a3b_awq_quanttrio": ["175482", "175575", "175588", "175592", "175620"],
}


def read_log(job: str, model: str, year: int) -> dict:
    log = M / f"logs/vllm/{job}/vllm_{model}_distributed.log"
    text = log.read_text(encoding="utf-8", errors="replace")
    samples = []
    for m in USAGE.finditer(text):
        stamp, running, waiting, pct = m.groups()
        if int(running) == 1 and int(waiting) == 0:
            samples.append((datetime.strptime(f"{year}-{stamp}", "%Y-%m-%d %H:%M:%S"), float(pct)))
    return {"job": job, "path": str(log), "pool_gib": float(POOL.search(text).group(1)),
            "pool_tokens": int(POOL_TOKENS.search(text).group(1).replace(",", "")), "samples": samples}


def match(samples: list, wins: list, offset_h: int) -> dict[int, list]:
    """request index -> [(time, pct)] for samples inside its window."""
    out: dict[int, list] = {}
    j = 0
    for t0, pct in samples:
        t = t0 - timedelta(hours=offset_h)
        while j < len(wins) and wins[j]["end"] < t - timedelta(seconds=1):
            j += 1
        k = j
        while k < len(wins) and wins[k]["start"] <= t:
            if wins[k]["end"] >= t - timedelta(seconds=1):
                out.setdefault(k, []).append((t, pct))
                break
            k += 1
    return out


def analyse(model: str) -> dict:
    rows_by_ds = {}
    for run, mk in RUNS:
        if mk != model:
            continue
        for raw in sorted((M / f"outputs/{run}/raw").glob(f"*/{model}.json")):
            for ds, rows in json.loads(raw.read_text()).items():
                rows_by_ds[(run, raw.parent.name, ds)] = rows
    wins = windows_of([r for rows in rows_by_ds.values() for r in rows])
    year = wins[0]["start"].year
    logs = [read_log(j, model, year) for j in LOGS[model]]
    hits_by_log = []
    for lg in logs:
        # Only the two real clock relations: same zone, or the log in
        # summer time (UTC+1) against UTC timestamps. A log whose
        # samples mostly fall outside every request window belongs to a run
        # not in these raw files, and is not used.
        lg["offset_h"] = max((0, 1), key=lambda h: sum(len(v) for v in match(lg["samples"], wins, h).values()))
        hits = match(lg["samples"], wins, lg["offset_h"])
        lg["samples_matched"] = sum(len(v) for v in hits.values())
        lg["used"] = lg["samples_matched"] >= 0.9 * len(lg["samples"])
        if not lg["used"]:
            hits = {}
        lg["requests_matched"] = len(hits)
        hits_by_log.append(hits)
    per_req, ambiguous = {}, 0
    xs, ys = [], []
    for j in range(len(wins)):
        sources = [(lg, h[j]) for lg, h in zip(logs, hits_by_log) if j in h]
        if len(sources) != 1:
            ambiguous += len(sources) > 1
            continue
        lg, ss = sources[0]
        per_req[j] = (max(p for _, p in ss), lg)
        w = wins[j]
        for t, pct in ss:
            xs.append(w["r"]["input_tokens"] + sum(1 for x in w["times"] if x <= t))
            ys.append(pct)
    index = {id(w["r"]): j for j, w in enumerate(wins)}
    datasets = {}
    for (run, task, ds), rows in rows_by_ds.items():
        kv, pct_pool, nodes, covered = [], [], {}, 0
        for r in rows:
            j = index[id(r)]
            if j not in per_req:
                continue
            covered += 1
            pct, lg = per_req[j]
            k = pct / 100 * lg["pool_gib"]
            kv.append(k)
            pct_pool.append(pct)
            for n in (r["backend_metrics"].get("system") or {}).get("node_results", []):
                used = n["gpu_memory_used_mb_max"] * MIB / GIB
                nd = nodes.setdefault(n["node"], {"smi": [], "est": []})
                nd["smi"].append(used)
                nd["est"].append(used - lg["pool_gib"] + k)
        datasets[f"{run}:{task}/{ds}"] = {
            "requests": len(rows), "requests_with_a_log_sample": covered,
            "kv_in_use_gib_peak_estimate": {"mean": st.mean(kv), "max": max(kv)} if kv else None,
            "kv_in_use_pct_of_pool_peak": {"mean": st.mean(pct_pool), "max": max(pct_pool)} if kv else None,
            "per_node": {n: {"nvidia_smi_used_gib_max": max(v["smi"]), "estimated_in_use_gib": {"mean": st.mean(v["est"]), "max": max(v["est"])}}
                         for n, v in sorted(nodes.items())},
        }
    return {"model": model,
            "logs": [{k: v for k, v in lg.items() if k != "samples"} | {"single_request_samples": len(lg["samples"])} for lg in logs],
            "requests": len(wins), "requests_with_a_log_sample": len(per_req), "requests_ambiguous": ambiguous,
            "usage_vs_tokens_held_fit": fit(xs, ys), "datasets": datasets,
            "note": "Estimates from vLLM's ~10 s logged KV usage; peaks can be missed between samples."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for model in LOGS:
        res = analyse(model)
        (args.out / f"{model}.json").write_text(json.dumps(res, indent=1) + "\n")
        f = res["usage_vs_tokens_held_fit"]
        print(f"{model}: {res['requests_with_a_log_sample']}/{res['requests']} requests covered, {res['requests_ambiguous']} ambiguous; "
              f"usage vs tokens held R2 {f.get('r2') and round(f['r2'], 3)}, slope {f.get('slope_pct_per_1k_tokens') and round(f['slope_pct_per_1k_tokens'], 3)} %/1k tokens")
        for lg in res["logs"]:
            print(f"   log {lg['job']}: pool {lg['pool_gib']} GiB/GPU ({lg['pool_tokens']} tokens), offset {lg['offset_h']} h, "
                  f"matched {lg['samples_matched']}/{lg['single_request_samples']} samples, {lg['requests_matched']} requests, used {lg['used']}")
        for ds, d in res["datasets"].items():
            k = d["kv_in_use_gib_peak_estimate"]
            nodes = "; ".join(f"{n} smi {v['nvidia_smi_used_gib_max']:.2f} est {v['estimated_in_use_gib']['mean']:.2f}/{v['estimated_in_use_gib']['max']:.2f}"
                              for n, v in d["per_node"].items())
            print(f"   {ds}: covered {d['requests_with_a_log_sample']}/{d['requests']}"
                  + (f", KV peak mean {k['mean']:.3f} max {k['max']:.3f} GiB ({d['kv_in_use_pct_of_pool_peak']['max']:.1f}% of pool) | {nodes}" if k else ""))


if __name__ == "__main__":
    main()
