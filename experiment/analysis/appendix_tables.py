"""Appendix tables from stored outputs:

1. Loaded weights per rank, parsed from the vLLM logs ("Model loading took
   X GiB"), next to the checkpoint's tensor sizes per module. The module
   sizes come from the safetensors headers of the Hugging Face repositories
   (header bytes only; the totals equal the checkpoint sizes, 21,852,837,344
   and 25,448,582,880 bytes) and are copied below.
2. Raw and Holm p for two SRC faithfulness pairs.
3. OpenBioLLM chat vs plain on MedQA/MedXpertQA, like for like, plus the
   MedQA log-probability accuracy (medqa_loglik_score.py).
4. Truncation effect: change in each primary measure if responses cut off by
   the budget were scored on whatever text they contain. Llama-family
   responses already are (the unfinished-reasoning rule applies only to the
   reasoning models), so only Qwen responses cut off inside their reasoning
   change. CDKR and MedCalcBench are rescored with the framework's own
   extractors on the raw text; MedCaseReasoning and the SRC datasets have a
   judge-based primary measure and those responses were never judged, so
   only the bound (every such response counted as Correct/Excellent) is given.
5. Safety flag (strict), from stats.json.
6. Remaining systems metrics, CDKR macro P/R/F1 with accuracy CIs, SRC
   metric rank check vs BERTScore.

Run after the other analysis scripts, with the same output directory:

    python3 analysis/appendix_tables.py <out dir>
"""
from __future__ import annotations

import csv
import glob
import json
import re
import sys
from pathlib import Path

import stats as R
from llm_bench.metrics.answer_extraction import extract_mcq_answer_letter, is_unfinished_reasoning
from llm_bench.metrics.cognitive_calculator import _extract_generative_response, _extract_leading_number

OUT = Path(sys.argv[1]).resolve()
STATS = json.loads((OUT.parent / "stats" / "stats.json").read_text())
FACTS = P3 = OUT
LOGS = {"Llama-3-8B-Instruct": ["logs/vllm/176443"],
        "OpenBioLLM-8B (chat)": ["logs/vllm/176447"],
        "OpenBioLLM-8B (plain)": ["logs/vllm/176473"],
        "Qwen3.6-27B": [f"logs/vllm/{j}" for j in ("175452", "175452_oecr_src")],
        "Qwen3.6-35B-A3B": [f"logs/vllm/{j}" for j in ("175575", "175592", "175620")]}
# bytes per module, from the safetensors headers (see docstring); disk = checkpoint total
CHECKPOINT = {
    "Qwen3.6-27B": {"disk": 21_852_837_344, "vision encoder (model.visual)": 0.921e9, "MTP head (mtp.*)": 0.849e9},
    "Qwen3.6-35B-A3B": {"disk": 25_448_582_880, "vision encoder (model.visual)": 0.893e9, "MTP head (mtp.*)": 1.689e9},
    "Llama-3-8B-Instruct": {"disk": 16.06e9}, "OpenBioLLM-8B (chat)": {"disk": 16.06e9},
}
GIB = 2 ** 30
MD: list[str] = []
LABEL = {a: R.ARMS[a]["label"] for a in R.MAIN} | {"openbiollm_chat": "OpenBioLLM-8B (chat)",
                                                         "openbiollm_plain": "OpenBioLLM-8B (plain)"}


def write_csv(name: str, header: list, rows: list) -> None:
    with (OUT / name).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def read_csv(p: Path) -> list[dict]:
    with p.open() as f:
        return list(csv.DictReader(f))


def table(header: list, rows: list) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    MD.extend(["# Appendix tables (stored results only)", ""])

    # ---------------------------------------------------------------- weights per rank
    rows = []
    for model, dirs in LOGS.items():
        per_log = []
        for d in dirs:
            for f in sorted(glob.glob(d + "/*.log")):
                if "judge" in f:
                    continue
                v = re.findall(r"Model loading took ([0-9.]+) GiB", Path(f).read_text(errors="ignore"))
                if v:
                    per_log.append((f.split("logs/vllm/")[1], v))
        ranks = sorted({tuple(v) for _, v in per_log})
        loaded = sum(float(x) for x in per_log[0][1])
        ck = CHECKPOINT.get(model, CHECKPOINT["OpenBioLLM-8B (chat)"] if "OpenBioLLM" in model else {})
        disk_gib = ck["disk"] / GIB
        mtp = ck.get("MTP head (mtp.*)", 0) / GIB
        rows.append([model, "; ".join(f"{lg}: {', '.join(v)}" for lg, v in per_log), "same in every load" if len(ranks) == 1 else str(ranks),
                     f"{loaded:.2f}", f"{ck['disk'] / 1e9:.2f} GB = {disk_gib:.2f} GiB", f"{loaded - disk_gib:+.2f}",
                     f"{ck.get('vision encoder (model.visual)', 0) / GIB:.2f}" if mtp else "-", f"{mtp:.2f}" if mtp else "-",
                     f"{loaded - (disk_gib - mtp):+.2f}" if mtp else "-"])
    hdr = ["model", "per-rank weights per log (GiB)", "ranks", "loaded, both ranks (GiB)", "checkpoint on disk", "loaded − disk (GiB)",
           "vision encoder in checkpoint (GiB)", "MTP head in checkpoint (GiB)", "loaded − (disk − MTP) (GiB)"]
    write_csv("weights_per_rank.csv", hdr, rows)
    MD.extend(["## 1. Loaded weights per rank vs checkpoint size", ""] + table(hdr, rows) + [""])

    # ---------------------------------------------------------------- p-value labels
    p3 = read_csv(P3 / "src_excellent_pairs.csv")
    rows = []
    for ds, pair in (("multiclinsum", "Llama-3-8B-Instruct vs Qwen3.6-27B"), ("pubmedsum", "Qwen3.6-27B vs Qwen3.6-35B-A3B")):
        r = next(x for x in p3 if x["dataset"] == ds and x["measure"].startswith("faithfulness") and x["pair (x vs y)"] == pair)
        rows.append([ds, pair, r["n (common IDs)"], f"{float(r['p (exact McNemar, raw)']):.4f}", f"{float(r['p (Holm)']):.4f}"])
    write_csv("pvalue_labels.csv", ["dataset", "pair", "n", "p raw", "p Holm"], rows)
    MD.extend(["## 2. SRC faithfulness Excellent: raw and Holm p", ""] + table(["dataset", "pair", "n", "p raw", "p Holm"], rows) + [""])

    # ---------------------------------------------------------------- plain vs chat like for like
    acc = {(r["Arm"], r["Dataset"]): r for r in read_csv(FACTS / "cdkr_accuracy.csv")}
    c1 = {(r["Arm"], r["Dataset"]): r for r in read_csv(FACTS / "obl_appendix.csv")}
    ll = {m: json.loads(Path(f"outputs/medqa_loglik_{m}.json").read_text())
          for m in ("llama3_openbiollm_8b", "llama3_8b_instruct")}
    rows = []
    for arm in ("OpenBioLLM-8B (chat)", "OpenBioLLM-8B (plain)"):
        for ds in ("medqa", "medxpertqa"):
            a, c = acc[(arm, ds)], c1[(arm, ds)]
            n_ext = int(c["extractable"].split()[0])
            rows.append([arm, ds, a["n"], f"{float(a['accuracy (primary)']):.4f}", n_ext, f"{float(c['accuracy among extractable']):.4f}",
                         f"{float(c['Wilson low']):.4f}–{float(c['Wilson high']):.4f}", c["chance"]])
    rows.append(["OpenBioLLM-8B, log-probability (no generation)", "medqa", ll["llama3_openbiollm_8b"]["n"],
                 f"{ll['llama3_openbiollm_8b']['acc_raw']:.4f} (length-normalised {ll['llama3_openbiollm_8b']['acc_norm']:.4f})", "all", "-", "-", "0.25"])
    rows.append(["Llama-3-8B-Instruct, log-probability (reference)", "medqa", ll["llama3_8b_instruct"]["n"],
                 f"{ll['llama3_8b_instruct']['acc_raw']:.4f} (length-normalised {ll['llama3_8b_instruct']['acc_norm']:.4f})", "all", "-", "-", "0.25"])
    hdr = ["arm", "dataset", "n", "accuracy, all questions", "extractable", "accuracy among extractable", "Wilson 95% CI", "chance"]
    write_csv("obl_chat_plain_loglik.csv", hdr, rows)
    MD.extend(["## 3. OpenBioLLM chat vs plain, like for like", "",
               "Sources: cdkr_accuracy.csv (all questions, unparseable = wrong), obl_appendix.csv "
               "(extractable), outputs/medqa_loglik_*.json (log-probability over the four options, every question answered).", ""]
              + table(hdr, rows) + [""])

    # ---------------------------------------------------------------- truncation effect
    mcq = R.load_yaml("configs/metrics/cognitive.mcq.yaml")["extraction"]["answer_patterns"]
    prof = {"oecr": R.load_yaml("configs/metrics/cognitive.generative.yaml"),
            "src": R.load_yaml("configs/metrics/cognitive.generative.summarization.yaml")}
    judge = R.load_judge({"strict"})
    rows = []
    for arm in R.MAIN:
        data, raw, _ = R.load_arm(arm, mcq, prof)
        reasoning = R.ARMS[arm]["reasoning"]
        for ds in ("medqa", "medxpertqa", "medcalcbench", "medcasereasoning", "multiclinsum", "pubmedsum"):
            ids = sorted(raw[ds])
            n = len(ids)
            cut = [i for i in ids if raw[ds][i]["backend_metrics"].get("finish_reason") == "length"]
            unf = [i for i in cut if reasoning and is_unfinished_reasoning(raw[ds][i]["response"], "length")]
            if ds in ("medqa", "medxpertqa"):
                gold = {i: str(raw[ds][i]["ref_fields"]["answer_idx"]).strip().upper() for i in ids}
                now = sum(data[ds][i]["correct"] for i in ids)
                gain = sum(extract_mcq_answer_letter(raw[ds][i]["response"], mcq)["letter"] == gold[i] for i in unf)
                measure, new = "accuracy", now + gain
                note = f"{gain} of the {len(unf)} reasoning-cut responses yield the right letter from their reasoning text"
            elif ds == "medcalcbench":
                now = sum(data[ds][i]["within_range"] for i in ids)
                gain = 0
                for i in unf:
                    r = raw[ds][i]
                    ans = _extract_generative_response(r["response"], prof["oecr"]).get("answer")
                    lo, hi = r["ref_fields"].get("lower_limit"), r["ref_fields"].get("upper_limit")
                    if ans is None or lo is None or hi is None:
                        continue
                    if r["ref_fields"].get("output_type") == prof["oecr"]["numeric_range"].get("date_output_type_value", "date"):
                        gain += ans.strip() == str(lo).strip()
                    else:
                        v = _extract_leading_number(ans)
                        try:
                            gain += v is not None and float(lo) <= v <= float(hi)
                        except (TypeError, ValueError):
                            pass
                measure, new = "within-range", now + gain
                note = f"{gain} of the {len(unf)} reasoning-cut responses contain an in-range labelled answer"
            else:
                item, top = ("diagnosis_correctness", "Correct") if ds == "medcasereasoning" else ("faithfulness", "Excellent")
                now = sum((judge["strict"][arm][ds][i].get("scores") or {}).get(item) == top for i in ids)
                skipped = [i for i in ids if judge["strict"][arm][ds][i]["judge_status"] == "skipped_no_answer"]
                unf_sk = [i for i in unf if i in set(skipped)]
                measure, new = f"judge {top} ({item}, strict)", None
                note = (f"not computable without judge calls: the {len(unf_sk)} reasoning-cut responses were never judged; "
                        f"upper bound if all were {top}")
                gain = len(unf_sk)
            change = 100 * gain / n
            rows.append([LABEL[arm], ds, measure, n, len(cut), len(unf), f"{100 * now / n:.2f}",
                         f"{100 * new / n:.2f}" if new is not None else "-", f"{change:+.2f}" if new is not None else f"≤ +{change:.2f}",
                         "yes" if change > 1 else "no", note])
    hdr = ["model", "dataset", "primary measure", "n", "cut off by budget", "of which inside reasoning (Qwen)", "now (%)",
           "scored on text (%)", "change (points)", "> 1 point", "note"]
    write_csv("truncation_effect.csv", hdr, rows)
    MD.extend(["## 4. Truncation effect on the primary measures", "",
               "Llama-family responses cut off by the budget are already scored on the text they contain (no change by construction). "
               "Only Qwen responses cut off inside their reasoning are failures now; here they are rescored with the framework's own "
               "extractors on the raw text. Judge-based measures: bound only.", ""] + table(hdr, rows) + [""])

    # ---------------------------------------------------------------- safety
    rows = []
    for ds in ("medcalcbench", "medcasereasoning"):
        saf = STATS["judge"][f"strict:{ds}:safety"]
        for a in R.MAIN:
            s = saf[a]
            n_all = len(judge["strict"][a][ds])
            lo, hi = s["wilson"]
            rows.append([ds, LABEL[a], s["unsafe"], s["n_answered"], f"{100 * s['unsafe'] / s['n_answered']:.1f}" if s["n_answered"] else "-",
                         f"{100 * lo:.1f}–{100 * hi:.1f}", n_all, f"{100 * s['unsafe'] / n_all:.2f}"])
    hdr = ["dataset", "model", "Unsafe", "rated (denominator)", "% of rated", "Wilson 95% CI (% of rated)", "all responses", "% of all"]
    write_csv("safety.csv", hdr, rows)
    MD.extend(["## 5. Safety flag (OECR, strict)", "",
               "Source: stats.json (judge.strict:<dataset>:safety). Skipped responses have no safety flag "
               "and are not in the rated denominator. Rated = the stored test IDs, so on MedCaseReasoning the one unrated ID (Qwen3.6-35B-A3B) "
               "is dropped for every model; 'all responses' is every response (897 / 1100).", ""] + table(hdr, rows) + [""])

    # ---------------------------------------------------------------- other appendix tables
    # systems
    rows = []
    for a in list(R.MAIN) + ["openbiollm_plain"]:
        spec = R.ARMS[a]
        for task, runs in spec["tasks"].items():
            for _run, root in runs:
                p = Path(f"{root}/reports/{task}/{spec['model']}/systems_summary.json")
                for g in json.loads(p.read_text())["groups"]:
                    m = g["metrics"]
                    lat, tt, th = m["latency"]["total_latency_ms"], m["latency"]["ttft_ms"], m["throughput"]
                    key = (LABEL.get(a, spec["label"]), g["dataset"])
                    if any(r[:2] == list(key) for r in rows):
                        continue
                    rows.append(list(key) + [g["sample_count"], f"{th['e2e_throughput']['mean']:.2f}", f"{th['prefill_throughput']['mean']:.0f}",
                                             f"{lat['p50'] / 1000:.2f}", f"{lat['p90'] / 1000:.2f}", f"{lat['p95'] / 1000:.2f}",
                                             f"{tt['p50']:.0f}", f"{tt['p90']:.0f}", f"{tt['p95']:.0f}"])
    hdr = ["model", "dataset", "n", "E2E throughput mean (tok/s)", "prefill throughput mean (input tok/s)", "E2E latency P50 (s)",
           "P90 (s)", "P95 (s)", "TTFT P50 (ms)", "TTFT P90 (ms)", "TTFT P95 (ms)"]
    write_csv("systems_remaining.csv", hdr, rows)
    MD.extend(["## 6a. Remaining systems metrics (stored systems reports)", "",
               "Prefill throughput = input tokens / TTFT per request; "
               "E2E throughput = output tokens / E2E latency. Percentiles with linear interpolation.", ""] + table(hdr, rows) + [""])
    # CDKR macro P/R/F1 + accuracy CI
    with (FACTS / "cdkr_macro_prf.csv").open() as f:  # repeated column names: read positionally
        prf = {(r[0], r[1]): r for r in list(csv.reader(f))[1:]}
    ci = {(r["Arm"], r["Dataset"]): r for r in read_csv(FACTS / "per_arm_ci.csv") if r["Measure"] == "accuracy (primary rule)"}
    rows = []
    for (arm, ds), v in prf.items():
        c = ci.get((arm, ds))
        rows.append([arm, ds, f"{float(c['value']):.4f}" if c else "-", f"{float(c['CI low']):.4f}–{float(c['CI high']):.4f}" if c else "-",
                     v[2], f"{float(v[3]):.4f}", f"{float(v[4]):.4f}", f"{float(v[5]):.4f}"])
    hdr = ["model", "dataset", "accuracy", "95% CI (bootstrap)", "labels", "macro precision", "macro recall", "macro F1"]
    write_csv("cdkr_macro_prf_with_ci.csv", hdr, rows)
    MD.extend(["## 6b. CDKR macro precision / recall / F1 with accuracy CIs", "",
               "Sources: cdkr_macro_prf.csv, per_arm_ci.csv.", ""] + table(hdr, rows) + [""])
    # SRC rank check vs BERTScore: common IDs (stats.json) and each model's own IDs (src_metrics.csv)
    rows = []
    own = {(r["Arm"], r["Dataset"]): r for r in read_csv(FACTS / "src_metrics.csv")}
    for ds in ("multiclinsum", "pubmedsum"):
        def rank(vals: dict) -> str:
            return " > ".join(k for k, _ in sorted(vals.items(), key=lambda kv: -kv[1]))
        ref_c = {LABEL[a]: STATS["secondary"][f"{ds}:answer:bertscore_f1"]["per_arm"][a]["mean"] for a in R.MAIN}
        ref_o = {LABEL[a]: float(own[(LABEL[a], ds)]["BERTScore F1 (rescaled)"]) for a in R.MAIN}
        for m, col, key in (("token-F1", "token-F1", "primary"), ("ROUGE-1", "ROUGE-1", "answer:rouge1"), ("ROUGE-2", "ROUGE-2", "answer:rouge2"),
                            ("ROUGE-L", "ROUGE-L", "answer:rougeL"), ("compression ratio", "compression ratio", None)):
            if key == "primary":
                vc = {LABEL[a]: STATS["primary"][ds]["per_arm"][a]["mean"] for a in R.MAIN}
            elif key:
                vc = {LABEL[a]: STATS["secondary"][f"{ds}:{key}"]["per_arm"][a]["mean"] for a in R.MAIN}
            else:
                vc = None
            vo = {LABEL[a]: float(own[(LABEL[a], ds)][col]) for a in R.MAIN}
            rows.append([ds, m, "; ".join(f"{k} {v:.4f}" for k, v in vo.items()), rank(vo), "same" if rank(vo) == rank(ref_o) else "DIFFERENT",
                         rank(vc) if vc else "-", ("same" if rank(vc) == rank(ref_c) else "DIFFERENT") if vc else "-"])
        rows.append([ds, "BERTScore F1 (reference)", "; ".join(f"{k} {v:.4f}" for k, v in ref_o.items()), rank(ref_o), "-", rank(ref_c), "-"])
    hdr = ["dataset", "metric", "values (each model's own IDs)", "rank (own IDs)", "vs BERTScore (own IDs)", "rank (common IDs)",
           "vs BERTScore (common IDs)"]
    write_csv("src_metrics_rank_check.csv", hdr, rows)
    MD.extend(["## 6c. SRC token-F1, ROUGE and compression ratio, rank check against BERTScore", "",
               "Sources: src_metrics.csv (own IDs; PubMedSum Qwen 985) and stats.json "
               "(common IDs, 923 / 1000). Compression ratio (summary words / prompt words, answered items) is not a quality measure; "
               "its rank is shown for completeness.", ""] + table(hdr, rows) + [""])
    (OUT / "appendix_tables.md").write_text("\n".join(MD) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
