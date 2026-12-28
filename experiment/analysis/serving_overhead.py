"""Cost of tensor parallelism across two nodes.

1. Architecture per checkpoint (config.json in analysis/model_configs) and
   the collectives per decoded token: in vLLM's model code each decoder
   layer has one all-reduce after the attention (or linear-attention) output
   projection and one after the MLP or MoE block, plus one for the
   vocab-parallel embedding and one logits gather per step. Custom
   all-reduce is disabled across nodes, so all of them go through NCCL over
   TCP sockets.
2. Measured TTFT and inter-token latency per model and task (final raw rows;
   ITL pooled over every gap of every request).
3. Estimated communication time per decoded token: collectives x the
   measured one-token all-reduce latency for the model's hidden size
   (checks/allreduce_bench.py), as a share of the median ITL.
4. TP=1 (one node) vs TP=2 (two nodes) with Qwen2.5-3B-Instruct on the same
   100 MedCaseReasoning prompts (configs/runs/tp_check.yaml).

    python3 analysis/serving_overhead.py <out dir>
"""
from __future__ import annotations

import collections
import glob
import json
import statistics
import sys
from pathlib import Path

from final_runs import DATASETS, LABEL, MAIN, TASK_OF, md_table, rows, write_csv

CONFIGS = Path(__file__).parent / "model_configs"
REPOS = {"instruct_chat": "meta-llama__Meta-Llama-3-8B-Instruct", "openbiollm_chat": "aaditya__Llama3-OpenBioLLM-8B",
         "qwen27b": "QuantTrio__Qwen3.6-27B-AWQ", "qwen35b_moe": "QuantTrio__Qwen3.6-35B-A3B-AWQ"}
TP_RUNS = {"TP=1 (1 node)": ("176533", "tp_check_qwen2_5_3b_tp1"), "TP=2 (2 nodes)": ("176536", "tp_check_qwen2_5_3b_tp2")}
TP_TASK = {"medcasereasoning": "oecr"}


def arch(cfg: dict) -> dict:
    t = cfg.get("text_config", cfg)
    lt = collections.Counter(t.get("layer_types") or ["full_attention"] * t["num_hidden_layers"])
    return {
        "hidden_size": t["hidden_size"], "num_hidden_layers": t["num_hidden_layers"],
        "full_attention_layers": lt.get("full_attention", 0), "linear_attention_layers": lt.get("linear_attention", 0),
        "num_experts": t.get("num_experts") or 0, "experts_per_token": t.get("num_experts_per_tok") or 0,
        "shared_expert": bool(t.get("shared_expert_intermediate_size")),
        "allreduces_per_layer": 2, "collectives_per_decoded_token": 2 * t["num_hidden_layers"] + 2,
    }


def decode_gaps(r: dict) -> list[float]:
    """Token-to-token gaps of one request; [0] is vLLM's role chunk to the first token, not a decode step."""
    return (r["inter_token_latencies_ms"] or [])[1:]


def main() -> None:
    out = Path(sys.argv[1])
    A = {a: arch(json.loads((CONFIGS / r / "config.json").read_text())) for a, r in REPOS.items()}
    hdr_a = ["Model"] + list(next(iter(A.values())))
    tab_a = [[LABEL[a]] + list(v.values()) for a, v in A.items()]

    hdr_b = ["Model", "Task", "requests", "median TTFT ms", "median ITL ms (pooled gaps)", "median of per-request median ITL ms",
             "decode tokens/s (1000/median ITL)"]
    tab_b, itl_med = [], {}
    for a in MAIN:
        for task in ("cdkr", "oecr", "src"):
            rs = [r for ds in DATASETS if TASK_OF[ds] == task for r in rows(a, ds)]
            gaps = [g for r in rs for g in decode_gaps(r)]
            per_req = [statistics.median(decode_gaps(r)) for r in rs if decode_gaps(r)]
            m = statistics.median(gaps)
            itl_med[(a, task)] = m
            tab_b.append([LABEL[a], task, len(rs), statistics.median(r["ttft_ms"] for r in rs), m, statistics.median(per_req), 1000 / m])

    bench = json.loads(Path(sorted(glob.glob("outputs/allreduce_bench_*.json"))[-1]).read_text())
    one_token = {r["hidden_size"]: r["median_ms"] for r in bench["results"] if r["tokens"] == 1}
    hdr_ar = ["hidden size (model)", "tokens", "message size", "median ms", "p10 ms", "p90 ms"]
    tab_ar = [[f"{r['hidden_size']} ({r['model']})", r["tokens"], f"{r['bytes'] / 1024:,.0f} KiB", r["median_ms"], r["p10_ms"], r["p90_ms"]]
              for r in bench["results"]]

    hdr_c = ["Model", "Task", "collectives per token", "hidden size", "1-token all-reduce median ms", "comm ms per token",
             "median ITL ms", "share", "remainder ms"]
    tab_c = []
    for a in MAIN:
        for task in ("cdkr", "oecr", "src"):
            n, h = A[a]["collectives_per_decoded_token"], A[a]["hidden_size"]
            lat, itl = one_token[h], itl_med[(a, task)]
            tab_c.append([LABEL[a], task, n, h, round(lat, 4), round(n * lat, 2), round(itl, 2), f"{n * lat / itl:.1%}",
                          round(itl - n * lat, 2)])

    hdr_d = ["Config", "Dataset", "n", "same prompts as TP=1", "median TTFT ms", "median ITL ms (pooled)", "median total latency ms",
             "median output tokens", "identical responses vs TP=1"]
    tab_d, base = [], {}
    for name, (job, model) in TP_RUNS.items():
        for ds, task in TP_TASK.items():
            rs = json.loads(Path(f"outputs/{job}/raw/{task}/{model}.json").read_text())[ds]
            by = {r["sample_id"]: r for r in rs}
            gaps = [g for r in rs for g in decode_gaps(r)]
            same_p = same_r = "-"
            if ds in base:
                b = base[ds]
                same_p = sum(by[i]["prompt"] == b[i]["prompt"] for i in by if i in b)
                same_r = sum(by[i]["response"] == b[i]["response"] for i in by if i in b)
            else:
                base[ds] = by
            tab_d.append([name, ds, len(rs), same_p, statistics.median(r["ttft_ms"] for r in rs),
                          statistics.median(gaps) if gaps else "-", statistics.median(r["total_latency_ms"] for r in rs),
                          statistics.median(r["output_tokens"] for r in rs), same_r])

    write_csv(out / "architecture.csv", hdr_a, tab_a)
    write_csv(out / "latency_by_task.csv", hdr_b, tab_b)
    write_csv(out / "allreduce_latency.csv", hdr_ar, tab_ar)
    write_csv(out / "comm_overhead.csv", hdr_c, tab_c)
    write_csv(out / "tp_check.csv", hdr_d, tab_d)
    md = ["### Architecture (config.json)", "", md_table(hdr_a, tab_a), "",
          "### Measured latency (final raw rows)", "", md_table(hdr_b, tab_b), "",
          f"### All-reduce latency between two nodes (NCCL {bench['nccl_version']}, torch {bench['torch']}, bf16, 500 timed calls)", "",
          md_table(hdr_ar, tab_ar), "",
          "### Estimated communication time per decoded token", "", md_table(hdr_c, tab_c), "",
          "### TP=1 vs TP=2, Qwen2.5-3B-Instruct bf16", "", md_table(hdr_d, tab_d), ""]
    (out / "serving_overhead.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
