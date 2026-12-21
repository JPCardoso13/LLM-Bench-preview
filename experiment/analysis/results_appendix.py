"""Appendix numbers: SRC BERTScore pairs, PubMedSum cut-off vs complete
summaries, SRC rank order, GPU memory per model load, and the OpenBioLLM
answer-format table. Same settings as results_tables.py; run after it, with
the same output directory:

    python3 analysis/results_appendix.py <out dir>
"""
import collections
import csv
import json
import re
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1]).resolve()
import results_tables as RC

S, R = RC.S, RC.R
MD = ["# Appendix tables", "", "Same settings as results.md: 10,000 resamples, seed 20261105, percentile 95% CI, "
      "exact McNemar, Holm over the 6 model pairs.", ""]


def table(title, header, rows, name, note=""):
    with (OUT / name).open("w", newline="") as f:
        csv.writer(f).writerows([header] + rows)
    MD.extend([f"## {title}", "", f"CSV: `{name}`", "", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)])
    MD.extend("| " + " | ".join(RC.fmt(v) for v in r) + " |" for r in rows)
    MD.extend([""] + ([f"_{note}_", ""] if note else []))


data, raw, judge, checks = RC.load()
MAIN, L = RC.MAIN, RC.LABEL
common4 = {ds: sorted(set.intersection(*(set(raw[a][ds]) for a in MAIN))) for ds in ("multiclinsum", "pubmedsum")}
bs = lambda a, ds, i: data[a][ds][i]["answer:bertscore_f1"]  # noqa: E731
tf = lambda a, ds, i: data[a][ds][i]["answer:token_f1"]  # noqa: E731

# ---------------- BERTScore, six pairs, Holm
pairs6 = R.PAIRS
rows, crosscheck = [], []
stored = json.loads((OUT.parent / "stats" / "stats.json").read_text())["secondary"]
for ds in ("multiclinsum", "pubmedsum"):
    ids = common4[ds]
    fam = {p: RC.pair_cont([bs(p[0], ds, i) for i in ids], [bs(p[1], ds, i) for i in ids]) for p in pairs6}
    adj = dict(zip(pairs6, S.holm([fam[p]["p"] for p in pairs6])))
    st = {(t["x"], t["y"]): t for t in stored[f"{ds}:answer:bertscore_f1"]["tests"]}
    for p in pairs6:
        r = fam[p]
        crosscheck.append(abs(r["diff"] - st[p]["diff"]) < 1e-12 and abs(r["p"] - st[p]["p"]) < 1e-12)
        rows.append([ds, f"{L[p[0]]} − {L[p[1]]}", "common to all four", r["n"], r["x"], r["y"], r["diff"], r["ci_low"], r["ci_high"], r["p"], adj[p],
                     "Holm over the 6 pairs"])
    if ds == "pubmedsum":
        p = ("qwen27b", "qwen35b_moe")
        own = sorted(set(raw[p[0]][ds]) & set(raw[p[1]][ds]))
        r = RC.pair_cont([bs(p[0], ds, i) for i in own], [bs(p[1], ds, i) for i in own])
        ps = [r["p"] if q == p else fam[q]["p"] for q in pairs6]
        rows.append([ds, f"{L[p[0]]} − {L[p[1]]}", "all shared by the pair", r["n"], r["x"], r["y"], r["diff"], r["ci_low"], r["ci_high"], r["p"],
                     S.holm(ps)[pairs6.index(p)], "Holm over the 6 pairs, this pair's p substituted"])
checks.append(f"SRC BERTScore pairs: raw differences and p-values equal the stored unadjusted stats.json values: {all(crosscheck)} ({len(crosscheck)} pairs)")
table("SRC rescaled BERTScore F1: all six pairs (paired bootstrap, Holm over 6)",
      ["Dataset", "Pair (x − y)", "IDs", "n", "x", "y", "x − y", "95% CI low", "95% CI high", "p (raw)", "p (Holm)", "adjustment"], rows,
      "src_bertscore_pairs.csv",
      "The pre-specified primary metric for SRC is token-F1; BERTScore was secondary and unadjusted, so Holm here is post hoc. "
      "Raw values equal stats.json.")

# ---------------- cut-off vs complete with BERTScore
rows = []
for a in ("openbiollm_chat", "instruct_chat", "openbiollm_plain"):
    ds = "pubmedsum"
    grp = {"cut off (budget reached)": [], "complete": []}
    for sid, r in raw[a][ds].items():
        grp["cut off (budget reached)" if r["backend_metrics"].get("finish_reason") == "length" else "complete"].append(sid)
    for g, ids in grp.items():
        t, b = RC.ci_mean([tf(a, ds, i) for i in ids]), RC.ci_mean([bs(a, ds, i) for i in ids])
        ex = RC.ci_mean([(judge["strict"][a][ds][i].get("scores") or {}).get("faithfulness") == "Excellent" for i in ids])
        rows.append([L[a], g, len(ids), len(ids) / len(raw[a][ds]), *t, *b, *ex])
table("PubMedSum: cut-off vs complete summaries, with BERTScore",
      ["Arm", "group", "n", "share", "token-F1", "CI low", "CI high", "BERTScore F1", "CI low", "CI high", "faithfulness Excellent", "CI low", "CI high"],
      rows, "pubmedsum_cutoff_bertscore.csv", "Token-F1 and faithfulness columns are the same numbers as pubmedsum_cutoff.csv.")

# ---------------- ranks
rows = []
for ds in ("multiclinsum", "pubmedsum"):
    for scope, idsf in (("each arm's full set", lambda a: sorted(raw[a][ds])), ("IDs common to all four", lambda a: common4[ds])):
        order = {}
        for m, f in (("BERTScore", bs), ("token-F1", tf)):
            vals = {a: float(np.mean([f(a, ds, i) for i in idsf(a)])) for a in MAIN}
            order[m] = sorted(MAIN, key=lambda a: -vals[a])
            rows.append([ds, scope, m] + [f"{L[a]} ({vals[a]:.4f})" for a in order[m]])
        rows[-1].append(order["BERTScore"] == order["token-F1"])
        rows[-2].append("")
table("Rank order by BERTScore and token-F1", ["Dataset", "IDs", "measure", "1st", "2nd", "3rd", "4th", "same order as BERTScore"], rows,
      "src_rank_order.csv")

# ---------------- memory per model load
def startup(log):
    t = open(log, errors="ignore").read()
    g = lambda pat: re.search(pat, t)  # noqa: E731
    return {"weights": float(g(r"Model loading took ([0-9.]+) GiB").group(1)), "kv_gib": float(g(r"Available KV cache memory: ([0-9.]+) GiB").group(1)),
            "kv_tokens": int(g(r"GPU KV cache size: ([0-9,]+) tokens").group(1).replace(",", "")),
            "graphs": float(g(r"Graph capturing finished in \d+ secs, took ([0-9.]+) GiB").group(1)),
            "graph_mode": "on (FULL_AND_PIECEWISE)" if "enforce_eager=False" in t else "off (eager)"}


rows = []
for a in ("instruct_chat", "openbiollm_chat"):
    for ds in RC.DS:
        job = {d: j for d, j in zip(RC.DS, {"instruct_chat": "176443 176444 176449 176453 176456 176457",
                                           "openbiollm_chat": "176447 176452 176458 176460 176461 176465"}[a].split())}[ds]
        log = next(Path(f"logs/vllm/{job}").glob("*.log"))
        s = startup(log)
        mem = json.loads(Path(f"outputs/llama_memory/{job}.json").read_text())["models"][RC.R.ARMS[a]["model"]]
        d = mem["datasets"][ds]
        nodes = d["per_node"]
        inuse = np.mean([n["estimated_in_use_gib"]["mean"] for n in nodes.values()])
        res = max(n["nvidia_smi_used_gib"]["max"] for n in nodes.values())
        rows.append([L[a], job, ds, s["weights"], s["kv_gib"], s["kv_tokens"], mem["kv_bytes_per_token_per_gpu"], s["graphs"], s["graph_mode"],
                     round(float(inuse), 3), round(res, 3), round(d["kv_in_use_gib"]["mean"], 4),
                     f"{d['requests']}/{d['requests']} requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage"])
for a, f in (("qwen27b", "qwen3_6_27b_awq_quanttrio"), ("qwen35b_moe", "qwen3_6_35b_a3b_awq_quanttrio")):
    q = json.loads(Path(f"outputs/qwen_memory/{f}.json").read_text())
    logs = [Path("logs/vllm") / Path(lg["path"]).parent.name / Path(lg["path"]).name for lg in q["logs"] if lg["used"]]
    s = startup(logs[0])  # same config for every load; checked equal below
    assert len({json.dumps(startup(lg)) for lg in logs}) == 1
    for key, d in q["datasets"].items():
        if "resume" in key:  # resume-job part of a merged raw file; its coverage is already in the main key
            continue
        run, ds = key.split(":")[0], key.split("/")[-1]
        have = bool(d.get("kv_in_use_gib_peak_estimate"))
        inuse = np.mean([n["estimated_in_use_gib"]["mean"] for n in d["per_node"].values()]) if have else None
        res = max(n["nvidia_smi_used_gib_max"] for n in d["per_node"].values()) if have else None
        rows.append([L[a], run, ds, s["weights"], s["kv_gib"], s["kv_tokens"], round(s["kv_gib"] * 2**30 / s["kv_tokens"]), s["graphs"],
                     s["graph_mode"], round(float(inuse), 3) if have else "–", round(res, 3) if have else "–",
                     round(d["kv_in_use_gib_peak_estimate"]["mean"], 4) if have else "–",
                     f"{d['requests_with_a_log_sample']}/{d['requests']} requests; " + ("ESTIMATED from vLLM's logged KV usage (~10 s samples, per-request peak)"
                                                                                        if have else "log overwritten by a later job reusing the run ID")])
table("GPU memory per model load (per GPU; TP=2, one GPU per node)",
      ["Arm", "job (model load)", "dataset", "weights GiB", "KV pool GiB", "KV pool tokens", "bytes per KV token", "CUDA graphs GiB", "CUDA graphs",
       "est. in use GiB (mean)", "reserved GiB (nvidia-smi max)", "KV in use GiB (mean)", "coverage and source of the in-use value"], rows, "memory_per_load.csv",
      "Qwen bytes per KV token = pool bytes / logged token capacity; for these hybrid models the capacity also accounts for the "
      "linear-attention state, so it is not comparable with Llama's 65,536 (2 × 32 layers × 4 KV heads × 128 × 2 bytes). "
      "Qwen 27B MedXpertQA, MedCalcBench and PubMedSum have no in-use estimate: their jobs' logs were overwritten by later jobs "
      "reusing the run ID. Reserved is measured (telemetry collector, nvidia-smi) for every arm; in use is never measured live for "
      "these arms (the live collector came later and was used only for the plain-arm runs). Qwen job = the run directory of the final "
      "raw file; resume jobs used the same config, so the startup split is the same.")

# ---------------- OpenBioLLM appendix
rows = []
types = {(r[0], r[1]): r for r in csv.reader(open(OUT / "obl_unparseable_types.csv"))}
chance = {"medqa": 0.25, "medxpertqa": 0.10}
for a in ("openbiollm_chat", "openbiollm_plain"):
    for ds in RC.DS:
        d = data[a][ds]
        n = len(d)
        if ds in chance:
            ok = [x for x in d.values() if x["status"] == "success"]
            k = sum(x["correct"] for x in ok)
            lo, hi = S.wilson(k, len(ok))
            t = types[(L[a], ds)]
            rows.append([L[a], ds, n, f"{len(ok)} extractable letter", t[4], t[5], t[6], t[7], t[8], k / len(ok), lo, hi, chance[ds]])
        elif RC.TASK[ds] == "oecr":
            lab = sum(x["label_present"] for x in d.values())
            cop = sum("you are a medical reasoning assistant" in raw[a][ds][i]["response"].lower() for i in d)
            rows.append([L[a], ds, n, f"{lab} with a 'Final answer' label ({cop} of them copies of the system prompt)"] + [""] * 9)
        else:
            rows.append([L[a], ds, n, f"{sum(x['answered'] for x in d.values())} with a scorable summary (no label required)"] + [""] * 9)
table("OpenBioLLM chat and plain: extractable answers, unparseable types, accuracy among extractable",
      ["Arm", "Dataset", "n", "extractable", "letter + text", "copies the test question", "writes a new question", "other", "ambiguous",
       "accuracy among extractable", "Wilson low", "Wilson high", "chance"], rows, "obl_appendix.csv",
      "Extractable letter = the primary rule found exactly one letter. Chance = 1 / number of options.")

(OUT / "appendix.md").write_text("\n".join(MD) + "\n")
(OUT / "appendix_checks.txt").write_text("\n".join(checks) + "\n")
print(checks[-1])
