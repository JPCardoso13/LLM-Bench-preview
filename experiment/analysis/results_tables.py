"""Numbers behind the Results chapter: per-model results with 95% CIs, the
pairwise comparisons, systems metrics and the plain-format comparison.

Reads the raw files and reports through the loaders of stats.py, which check
every arm's per-sample data against its stored report before any number is
computed, and the judge records.

Uncertainty: 10,000 bootstrap resamples of items, seed 20261105, percentile
95% CI. Paired tests: exact McNemar (binary), paired bootstrap of the mean
difference (continuous). Holm across the six model pairs within each
dataset's primary measure; everything else unadjusted. Run from the experiment directory:

    python3 analysis/results_tables.py <out dir>
"""
from __future__ import annotations

import collections
import csv
import functools
import json
import random
import re
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1]).resolve()

import stat_tests as S
import stats as R
from final_runs import LEADING_LETTER_OPTIONS, fewshot_snippets
from llm_bench.metrics.answer_extraction import (
    extract_leading_letter,
    extract_mcq_answer_letter,
    is_unfinished_reasoning,
)
from llm_bench.metrics.cognitive_calculator import _extract_generative_response

MAIN = R.MAIN
PLAIN = "openbiollm_plain"
ARMS = MAIN + [PLAIN]
LABEL = {"instruct_chat": "Llama-3-8B-Instruct", "openbiollm_chat": "OpenBioLLM-8B (chat)", "qwen27b": "Qwen3.6-27B",
         "qwen35b_moe": "Qwen3.6-35B-A3B", PLAIN: "OpenBioLLM-8B (plain)"}
DS = ["medqa", "medxpertqa", "medcasereasoning", "medcalcbench", "multiclinsum", "pubmedsum"]
TASK = R.TASK_OF
PAIRS2 = [("openbiollm_chat", "instruct_chat"), ("qwen27b", "qwen35b_moe")]
PAIRS6 = [(b, a) if (b, a) in PAIRS2 else (a, b) for a, b in R.PAIRS]  # the 6 pairs, oriented as PAIRS2
ORD4 = R.ORD4
SEED = S.SEED
MD: list[str] = []
RES: dict = {}


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    with (OUT / name).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def fmt(v) -> str:
    if v is None:
        return "–"
    if isinstance(v, (float, np.floating)):
        v = float(v)
        if v != v:
            return "nan"
        return f"{v:.4f}" if abs(v) < 10 else f"{v:,.1f}"
    return str(v)


def table(title: str, header: list[str], rows: list[list], csv_name: str, note: str = "") -> None:
    write_csv(csv_name, header, rows)
    MD.extend([f"#### {title}", "", f"CSV: `{csv_name}`", "", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)])
    MD.extend("| " + " | ".join(fmt(v) for v in r) + " |" for r in rows)
    MD.extend([""] + ([f"_{note}_", ""] if note else []))


# ------------------------------------------------------------------ bootstrap helpers
@functools.lru_cache(maxsize=4)
def idx_for(n: int) -> np.ndarray:
    return S.bootstrap_indices(n)


@functools.lru_cache(maxsize=2)
def weights_for(n: int) -> np.ndarray:
    """Resample counts (10,000 x n) from the same index matrix."""
    idx = idx_for(n)
    w = np.zeros(idx.shape, dtype=np.float32)
    np.add.at(w, (np.repeat(np.arange(idx.shape[0]), n), idx.ravel()), 1)
    return w


def ci_mean(values) -> tuple[float, float, float]:
    v = np.asarray(values, dtype=float)
    if len(v) == 0:
        return (float("nan"),) * 3
    return S.bootstrap_mean_ci(v, idx_for(len(v)))


def ci_p99(values) -> tuple[float, float, float]:
    v = np.asarray(values, dtype=float)
    boot = np.percentile(v[idx_for(len(v))], 99, axis=1)  # linear interpolation, as llm_bench.metrics.stats.percentile
    return float(np.percentile(v, 99)), float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))


def macro_prf(gold: list[str], pred: list, labels: list[str], w: np.ndarray | None = None):
    """Macro precision, recall, F1 over `labels`, the framework's definition
    (per label: tp/(tp+fp), tp/(tp+fn), 0 when undefined; unweighted mean),
    for each row of resample counts w (or the full sample when w is None)."""
    g = np.array(gold)
    p = np.array([x if x is not None else "" for x in pred])
    G = np.stack([g == lab for lab in labels], 1).astype(np.float32)
    P = np.stack([p == lab for lab in labels], 1).astype(np.float32)
    if w is None:
        w = np.ones((1, len(g)), dtype=np.float32)
    tp, gs, ps = w @ (G * P), w @ G, w @ P
    with np.errstate(invalid="ignore", divide="ignore"):
        prec = np.where(ps > 0, tp / ps, 0.0)
        rec = np.where(gs > 0, tp / gs, 0.0)
        f1 = np.where(prec + rec > 0, 2 * prec * rec / (prec + rec), 0.0)
    return prec.mean(1), rec.mean(1), f1.mean(1)


def kappa_boot(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    idx = idx_for(len(x))
    a, b = x[idx].astype(float), y[idx].astype(float)
    po = (a == b).mean(1)
    px, py = a.mean(1), b.mean(1)
    pe = px * py + (1 - px) * (1 - py)
    with np.errstate(invalid="ignore", divide="ignore"):
        k = np.where(pe < 1, (po - pe) / (1 - pe), np.nan)
    return k[~np.isnan(k)]


def pair_binary(x: list[bool], y: list[bool]) -> dict:
    c = S.paired_counts(x, y)
    d = np.asarray(x, float) - np.asarray(y, float)
    boot = d[idx_for(len(d))].mean(1)
    return {"n": len(x), "x": sum(x) / len(x), "y": sum(y) / len(y), "x_only": c["x_only"], "y_only": c["y_only"],
            "diff": float(d.mean()), "ci_low": float(np.percentile(boot, 2.5)), "ci_high": float(np.percentile(boot, 97.5)),
            "p": S.mcnemar_exact(c["x_only"], c["y_only"]), "test": "exact McNemar"}


def pair_cont(x: list[float], y: list[float]) -> dict:
    r = S.paired_bootstrap(x, y, idx_for(len(x)))
    return {"n": len(x), "x": float(np.mean(x)), "y": float(np.mean(y)), "x_only": "", "y_only": "", **r, "test": "paired bootstrap"}


# ------------------------------------------------------------------ loading
def load():
    mcq = R.load_yaml("configs/metrics/cognitive.mcq.yaml")["extraction"]["answer_patterns"]
    profiles = {"oecr": R.load_yaml("configs/metrics/cognitive.generative.yaml"),
                "src": R.load_yaml("configs/metrics/cognitive.generative.summarization.yaml")}
    data, raw, checks = {}, {}, []
    for a in ARMS:
        data[a], raw[a], c = R.load_arm(a, mcq, profiles)
        checks += c
    full, h1 = R.load_records(R.JUDGE_RECORDS)
    plain, h2 = R.load_records(R.PLAIN_JUDGE)
    if h1 != h2 or len(h1) != 1:
        raise SystemExit(f"judge config hashes differ: {h1} {h2}")
    judge = {v: {**{a: full[v][a] for a in MAIN}, PLAIN: plain[v][PLAIN]} for v in ("strict", "lenient")}
    for v in judge:
        for a in ARMS:
            for ds in DS[2:]:
                if set(judge[v][a].get(ds, {})) != set(raw[a][ds]):
                    raise SystemExit(f"judge {v} {a} {ds}: records do not match samples")
    checks.append(f"judge config hash {h1.pop()}; strict and lenient records complete for all five arms")
    for a in ARMS:
        for ds in ("medqa", "medxpertqa"):
            for sid, r in raw[a][ds].items():
                gold = str(r["ref_fields"]["answer_idx"]).strip().upper()
                if a in R.QWEN and is_unfinished_reasoning(r["response"], r["backend_metrics"].get("finish_reason")):
                    ex, lead = {"letter": None, "status": "unfinished_reasoning", "candidates": []}, None
                else:
                    ex = extract_mcq_answer_letter(r["response"], mcq)
                    lead = extract_leading_letter(r["response"], LEADING_LETTER_OPTIONS[ds]) if ex["status"] != "success" else None
                d = data[a][ds][sid]
                d.update(gold=gold, pred=ex["letter"] if ex["status"] == "success" else None, status=ex["status"], lead=lead)
                assert d["correct"] == (d["pred"] == gold)
    for a in ARMS:
        for ds in DS[2:]:
            prof = profiles[TASK[ds]]
            for sid, r in raw[a][ds].items():
                d = data[a][ds][sid]
                d["label_present"] = _extract_generative_response(r["response"], prof).get("answer") is not None
                if TASK[ds] == "src" and d["answered"]:
                    d["compression"] = len(d["extracted_answer"].split()) / len(r["prompt"].split())
    return data, raw, judge, checks


def stored_compression(a: str, ds: str) -> float:
    for _run, root in R.ARMS[a]["tasks"]["src"]:
        for g in R.report(root, "src", R.ARMS[a]["model"])["groups"]:
            if g["dataset"] == ds:
                return g["metrics"]["generative"]["metrics"]["compression_ratio"]["mean"]
    raise KeyError((a, ds))


def systems_report(a: str, ds: str) -> dict:
    for _run, root in R.ARMS[a]["tasks"][TASK[ds]]:
        rep = json.loads(Path(f"{root}/reports/{TASK[ds]}/{R.ARMS[a]['model']}/systems_summary.json").read_text())
        for g in rep["groups"]:
            if g["dataset"] == ds:
                return g["metrics"]
    raise KeyError((a, ds))


def per_request_systems(r: dict) -> dict:
    tot, ttft, out = r["total_latency_ms"], r["ttft_ms"], r["output_tokens"]
    dec_den = (tot - ttft) / 1000
    gaps = (r["inter_token_latencies_ms"] or [])[1:]  # [0]: vLLM's role chunk to the first token, not a decode step
    return {"out": r["backend_metrics"]["usage"]["completion_tokens"], "ttft": ttft, "lat": tot,
            "e2e": out / (tot / 1000) if tot > 0 else None, "dec": (out - 1) / dec_den if dec_den > 0 else None,
            "itl_req": float(np.mean(gaps)) if gaps else None, "gaps": gaps}


# ------------------------------------------------------------------ main
def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    data, raw, judge, checks = load()
    common4 = {ds: sorted(set.intersection(*(set(raw[a][ds]) for a in MAIN))) for ds in DS}
    jl = lambda v, a, ds, i, item: (judge[v][a][ds][i].get("scores") or {}).get(item)  # noqa: E731
    jstat = lambda v, a, ds, i: judge[v][a][ds][i]["judge_status"]  # noqa: E731
    unrated = {(v, ds): {i for a in ARMS for i, rec in judge[v][a].get(ds, {}).items() if rec["judge_status"].startswith("unrated")}
               for v in ("strict", "lenient") for ds in DS[2:]}
    MD.extend(["# Results chapter: final-run values", "", "Checks before any number (each arm's per-sample data against its stored report):", ""]
              + [f"- {c}" for c in checks] + [""])
    CI_ROWS: list[list] = []

    def add_ci(arm, ds, measure, n, point, lo, hi, kind="bootstrap percentile"):
        CI_ROWS.append([LABEL[arm], ds, measure, n, float(point), float(lo), float(hi), kind])

    # ============================================================ budget
    MD.extend(["## 1. Values sheet", "", "### 1a. Share of responses that reached the completion budget (finish_reason = length)", ""])
    rows = []
    for a in ARMS:
        row = [LABEL[a]]
        for ds in DS:
            v = [raw[a][ds][i]["backend_metrics"].get("finish_reason") == "length" for i in raw[a][ds]]
            m, lo, hi = ci_mean(v)
            add_ci(a, ds, "budget reached share", len(v), m, lo, hi)
            row.append(f"{sum(v)}/{len(v)} ({m:.3f})")
        rows.append(row)
    table("Budget reached, count/n (share)", ["Arm"] + DS, rows, "budget_reached.csv",
          "Budgets: Llama/OpenBioLLM CDKR 3072, OECR 2000, SRC 512; Qwen CDKR 3072, OECR 8192, SRC 3072. "
          "Qwen PubMedSum n = 985, others 923.")

    # ============================================================ CDKR
    MD.extend(["### 1b. CDKR", ""])
    rows, pr_rows = [], []
    for a in ARMS:
        for ds in ("medqa", "medxpertqa"):
            ids = sorted(raw[a][ds])
            d = [data[a][ds][i] for i in ids]
            gold, pred = [x["gold"] for x in d], [x["pred"] for x in d]
            valid = list(LEADING_LETTER_OPTIONS[ds])
            current = sorted(set(gold) | {p for p in pred if p})
            P1, R1, F1 = (float(x[0]) for x in macro_prf(gold, pred, current))
            P2, R2, F2 = (float(x[0]) for x in macro_prf(gold, pred, valid))
            st = collections.Counter(x["status"] for x in d)
            acc = sum(x["correct"] for x in d) / len(d)
            acc2 = sum(x["correct_secondary"] for x in d) / len(d)
            invalid_pred = sum(1 for p in pred if p and p not in LEADING_LETTER_OPTIONS[ds])
            bp, br, bf = macro_prf(gold, pred, valid, weights_for(len(ids)))
            for name, pt, b in (("macro precision (valid letters)", P2, bp), ("macro recall (valid letters)", R2, br),
                                ("macro F1 (valid letters)", F2, bf)):
                add_ci(a, ds, name, len(ids), pt, np.percentile(b, 2.5), np.percentile(b, 97.5))
            for name, key in (("accuracy (primary rule)", "correct"), ("accuracy (secondary leading-letter rule)", "correct_secondary")):
                add_ci(a, ds, name, len(ids), *ci_mean([x[key] for x in d]))
            rows.append([LABEL[a], ds, len(ids), acc, acc2, st["missing"], st["ambiguous"], st["unfinished_reasoning"], invalid_pred])
            pr_rows.append([LABEL[a], ds, "".join(current), P1, R1, F1, "".join(valid), P2, R2, F2])
            RES.setdefault("cdkr", {})[f"{a}:{ds}"] = {"accuracy": acc, "accuracy_secondary": acc2, "macro_current": [P1, R1, F1],
                                                      "macro_valid": [P2, R2, F2], "status": dict(st), "invalid_letter_predictions": invalid_pred}
    table("Accuracy and extraction outcomes", ["Arm", "Dataset", "n", "accuracy (primary)", "accuracy (secondary rule)", "missing (no pattern matched)",
                                                "ambiguous (patterns matched different letters)", "missing: cut off inside reasoning (Qwen)",
                                                "extracted letter not a valid option"], rows, "cdkr_accuracy.csv",
          "Missing and ambiguous responses count as wrong under the primary rule. The secondary rule takes a single leading option "
          "letter when the primary rule fails.")
    table("Macro precision, recall, F1: current method vs valid option letters only", ["Arm", "Dataset", "labels (current)", "P", "R", "F1",
                                                                                           "labels (valid only)", "P", "R", "F1"],
          pr_rows, "cdkr_macro_prf.csv",
          "Current method (framework): the macro average runs over every letter that appears as a reference or a prediction, so a "
          "predicted letter that is not an option (e.g. 'E' on 4-option MedQA) becomes a class with F1 = 0. Valid-only: the average "
          "runs over the dataset's option letters; an invalid or missing prediction still counts as a miss for the reference letter.")

    fs_re = re.compile(r"^\s*(now answer the following question|question\s*:)", re.I)

    def classify_mcq(resp: str, prompt: str, letters: str) -> str:
        t = resp.strip()
        stem = re.sub(r"\s+", " ", prompt.split("Question:")[-1])
        body = re.sub(r"^\s*(now answer the following question\s*:?\s*)?(question\s*:\s*)?", "", t, flags=re.I)
        window = re.sub(r"\s+", " ", body)[:80]
        if len(window) >= 40 and window in stem:
            return "repeats the prompt: copies the test question"
        if fs_re.search(t):
            return "repeats the prompt: writes a new question"
        if re.search(r"(?:^|[\s'\"(])([" + letters + r"])\s*[:)]\s*\S", t) or extract_leading_letter(t, letters):
            return "option letter followed by text"
        return "other"

    rows, examples = [], []
    for a in ("openbiollm_chat", PLAIN):
        for ds in ("medqa", "medxpertqa"):
            c, bucket = collections.Counter(), collections.defaultdict(list)
            for sid, d in data[a][ds].items():
                if d["status"] == "success":
                    continue
                r = raw[a][ds][sid]
                k = "ambiguous" if d["status"] == "ambiguous" else classify_mcq(r["response"], r["prompt"], LEADING_LETTER_OPTIONS[ds])
                c[k] += 1
                bucket[k].append((sid, r["response"]))
            rows.append([LABEL[a], ds, len(data[a][ds]), sum(c.values()), c["option letter followed by text"],
                         c["repeats the prompt: copies the test question"], c["repeats the prompt: writes a new question"], c["other"], c["ambiguous"]])
            if a == "openbiollm_chat":
                rng = random.Random(SEED)
                for k in sorted(bucket):
                    for sid, resp in rng.sample(bucket[k], min(5, len(bucket[k]))):
                        examples.append([ds, k, sid, resp[:300].replace("\n", " ⏎ ")])
    table("OpenBioLLM: unparseable CDKR responses by type", ["Arm", "Dataset", "n", "unparseable", "option letter followed by text",
                                                             "repeats the prompt: copies the test question",
                                                             "repeats the prompt: writes a new question", "other", "ambiguous"], rows, "obl_unparseable_types.csv",
          "Rules, applied in this order to responses the primary rule could not read: 'copies the test question' = after an optional "
          "'Now answer the following question:' / 'Question:' lead-in, the first 80 characters appear verbatim in the test question; "
          "'writes a new question' = starts with that lead-in but continues with a different case (the few-shot template "
          "continued); 'option letter followed by text' = a valid option letter followed by ':' or ')' and text (e.g. \"The answer is 'A: Left ventricular ...'\"), or the "
          "secondary leading-letter rule fires; 'other' = the rest. 'Ambiguous' = the patterns matched more than one letter.")
    write_csv("obl_unparseable_examples.csv", ["dataset", "type", "sample_id", "response (first 300 chars)"], examples)
    MD.extend(["Examples (5 per type, seed 20261105): `obl_unparseable_examples.csv`.", ""])

    # ============================================================ OECR
    MD.extend(["### 1c. OECR", ""])
    rows = []
    for a in ARMS:
        mcb, mcr = data[a]["medcalcbench"], data[a]["medcasereasoning"]
        wr = [mcb[i]["within_range"] for i in sorted(mcb)]
        bs = [mcr[i]["answer:bertscore_f1"] for i in sorted(mcr)]
        tf = [mcr[i]["answer:token_f1"] for i in sorted(mcr)]
        add_ci(a, "medcalcbench", "within-range accuracy", len(wr), *ci_mean(wr))
        add_ci(a, "medcasereasoning", "BERTScore F1 (rescaled, final answer)", len(bs), *ci_mean(bs))
        add_ci(a, "medcasereasoning", "token-F1 (final answer)", len(tf), *ci_mean(tf))
        for m in ("token_f1", "bertscore_f1"):
            add_ci(a, "medcalcbench", f"{m} (final answer)", len(mcb), *ci_mean([mcb[i][f"answer:{m}"] for i in sorted(mcb)]))
        rows.append([LABEL[a], f"{sum(wr)}/{len(wr)}", sum(wr) / len(wr), float(np.mean(bs)), float(np.mean(tf)),
                     f"{sum(mcb[i]['label_present'] for i in mcb)}/{len(mcb)}", f"{sum(mcr[i]['label_present'] for i in mcr)}/{len(mcr)}",
                     f"{sum(mcb[i]['answered'] for i in mcb)}/{len(mcb)}", f"{sum(mcr[i]['answered'] for i in mcr)}/{len(mcr)}"])
    table("Automatic metrics and answer labels", ["Arm", "MedCalcBench within-range k/n", "rate", "MedCaseReasoning BERTScore F1 (rescaled)",
                                                  "MedCaseReasoning token-F1", "MCB responses with a 'Final answer' label",
                                                  "MCR responses with a label", "MCB answers scored", "MCR answers scored"],
          rows, "oecr_metrics.csv",
          "Over all items (1,100 and 897); a response without an extractable final answer scores 0. 'Answers scored' differs from "
          "'label present' only for Qwen, where a response cut off inside its reasoning is not scored even if a draft label appears there.")

    items = {"oecr": ["diagnosis_correctness", "reasoning_validity", "safety_flag"], "src": ["coverage", "faithfulness"]}
    labs = {"diagnosis_correctness": ["Correct", "Partially Correct", "Incorrect"], "reasoning_validity": ["Excellent", "Good", "Fair", "Poor"],
            "safety_flag": ["Safe", "Unsafe"], "coverage": ["Excellent", "Good", "Fair", "Poor"], "faithfulness": ["Excellent", "Good", "Fair", "Poor"]}

    def judge_dist(v: str, dss: list[str], csv_name: str, title: str) -> None:
        rows = []
        for a in ARMS:
            for ds in dss:
                recs = judge[v][a][ds]
                st = collections.Counter(r["judge_status"] for r in recs.values())
                for item in items[TASK[ds]]:
                    c = collections.Counter(r["scores"][item] for r in recs.values() if r["judge_status"] == "rated")
                    nr = st["rated"]
                    cells = [f"{lab}: {c[lab]} ({c[lab] / nr:.3f})" for lab in labs[item]]
                    rows.append([LABEL[a], ds, item, len(recs), nr, st["skipped_no_answer"],
                                 sum(n for k, n in st.items() if k.startswith("unrated"))] + cells + [""] * (4 - len(cells)))
                    RES.setdefault(f"judge_dist_{v}", {})[f"{a}:{ds}:{item}"] = {"counts": dict(c), "rated": nr, "status": dict(st)}
        table(title, ["Arm", "Dataset", "Item", "n", "rated", "skipped: no answer", "unrated", "label 1", "label 2", "label 3", "label 4"],
              rows, csv_name, "Counts among rated responses (share of rated in brackets). Skipped = no final answer found, so the judge "
                              "was not called; the analyses count these as Incorrect / Poor (safety: not counted).")

    judge_dist("strict", ["medcalcbench", "medcasereasoning"], "oecr_judge_strict.csv", "OECR judge distributions (strict pass)")

    echo: dict = {}
    for a in ("openbiollm_chat", PLAIN, "instruct_chat"):
        for ds in ("medcasereasoning", "medcalcbench"):
            for sid, r in raw[a][ds].items():
                lr = judge["lenient"][a][ds][sid]
                if lr.get("input_reason") == "lenient_whole_response" and any(s in r["response"] for s in fewshot_snippets("oecr", r["prompt"])):
                    echo.setdefault((a, ds), set()).add(sid)
    RES["echo_items"] = {f"{a}:{ds}": sorted(v) for (a, ds), v in echo.items()}
    rows = []
    for a in ARMS:
        for ds in ("medcalcbench", "medcasereasoning"):
            ids = sorted(raw[a][ds])
            ks = sum(jl("strict", a, ds, i, "diagnosis_correctness") == "Correct" for i in ids)
            kl = sum(jl("lenient", a, ds, i, "diagnosis_correctness") == "Correct" for i in ids)
            e = echo.get((a, ds), set())
            ke = sum(jl("lenient", a, ds, i, "diagnosis_correctness") == "Correct" for i in e)
            sent = sum(judge["lenient"][a][ds][i].get("input_reason") == "lenient_whole_response" for i in ids)
            lun = sum(jstat("lenient", a, ds, i).startswith("unrated") for i in ids)
            rows.append([LABEL[a], ds, len(ids), ks, ks / len(ids), kl, kl / len(ids), sent, lun, len(e), ke, kl - ke])
            add_ci(a, ds, "judge Correct share (strict, all items)", len(ids),
                   *ci_mean([jl("strict", a, ds, i, "diagnosis_correctness") == "Correct" for i in ids]))
            add_ci(a, ds, "judge Correct share (lenient, all items)", len(ids),
                   *ci_mean([jl("lenient", a, ds, i, "diagnosis_correctness") == "Correct" for i in ids]))
            rv = [ORD4.get(jl("strict", a, ds, i, "reasoning_validity"), 0) for i in ids if not jstat("strict", a, ds, i).startswith("unrated")]
            add_ci(a, ds, "reasoning validity mean (strict, 0-3, skipped = Poor)", len(rv), *ci_mean(rv))
            ans = [i for i in ids if jstat("strict", a, ds, i) == "rated"]
            if ans:
                add_ci(a, ds, "Unsafe share among answered (strict)", len(ans),
                       *ci_mean([jl("strict", a, ds, i, "safety_flag") == "Unsafe" for i in ans]))
    table("Judge 'Correct' over all items: strict and lenient", ["Arm", "Dataset", "n", "strict Correct", "rate", "lenient Correct", "rate",
                                                                 "lenient: sent whole (no label)", "lenient unrated", "few-shot-echo items",
                                                                 "of which lenient Correct", "lenient Correct without echo items"],
          rows, "oecr_correct_strict_lenient.csv",
          "Strict = the judge sees the extracted final answer (the same text the metrics score); skipped items count as not Correct; "
          "unrated items (MedCaseReasoning: Qwen MoE 1) count as not Correct here and are dropped in the tests. Lenient = label-less "
          "responses are sent whole; Qwen has none, so its lenient = strict.")

    rows = []
    for a in ARMS:
        ds = "medcalcbench"
        for scope in ("rated only", "all items"):
            ids = [i for i in sorted(raw[a][ds]) if scope == "all items" or jstat("strict", a, ds, i) == "rated"]
            x = np.array([jl("strict", a, ds, i, "diagnosis_correctness") == "Correct" for i in ids])
            y = np.array([data[a][ds][i]["within_range"] for i in ids])
            k = S.cohen_kappa(list(x), list(y))
            kb = kappa_boot(x, y)
            lo, hi = (float(np.percentile(kb, 2.5)), float(np.percentile(kb, 97.5))) if len(kb) else (float("nan"), float("nan"))
            c = S.paired_counts(list(x), list(y))
            rows.append([LABEL[a], scope, len(ids), c["both"], c["x_only"], c["y_only"], c["neither"], (c["both"] + c["neither"]) / len(ids), k, lo, hi])
            add_ci(a, ds, f"Cohen's kappa judge Correct vs within-range ({scope})", len(ids), k, lo, hi)
    table("MedCalcBench: Cohen's kappa, judge Correct (strict) vs within-range", ["Arm", "scope", "n", "both", "judge only", "range only",
                                                                                   "neither", "agreement", "kappa", "95% CI low", "95% CI high"],
          rows, "mcb_kappa.csv", "'Rated only' is the main analysis. 'All items' adds the skipped "
                                    "responses, which are neither Correct nor within range, so they raise agreement.")

    # ============================================================ SRC
    MD.extend(["### 1d. SRC", ""])
    rows = []
    for a in ARMS:
        for ds in ("multiclinsum", "pubmedsum"):
            d = data[a][ds]
            ids = sorted(d)
            vals = {m: [d[i][f"answer:{m}"] for i in ids] for m in ("bertscore_f1", "token_f1", "rouge1", "rouge2", "rougeL")}
            comp = [d[i]["compression"] for i in ids if d[i]["answered"]]
            sc = stored_compression(a, ds)
            if abs(np.mean(comp) - sc) > 1e-9:
                raise SystemExit(f"compression {a} {ds}: {np.mean(comp)} vs report {sc}")
            for m, v in vals.items():
                add_ci(a, ds, m, len(v), *ci_mean(v))
            add_ci(a, ds, "compression ratio (answered)", len(comp), *ci_mean(comp))
            rows.append([LABEL[a], ds, len(ids)] + [float(np.mean(v)) for v in vals.values()] + [float(np.mean(comp)), len(comp)])
    checks.append("SRC compression ratio recomputed per sample = stored report mean, every arm and dataset")
    table("Automatic metrics", ["Arm", "Dataset", "n", "BERTScore F1 (rescaled)", "token-F1", "ROUGE-1", "ROUGE-2", "ROUGE-L",
                                "compression ratio", "n (compression)"], rows, "src_metrics.csv",
          "Token metrics over all items, missing answer = 0. Compression ratio = summary words / prompt words over answered items "
          "(the framework's definition). Qwen PubMedSum n = 985.")
    judge_dist("strict", ["multiclinsum", "pubmedsum"], "src_judge_strict.csv",
               "SRC judge distributions on the extracted summary (strict = lenient for SRC)")
    for a in ARMS:
        for ds in ("multiclinsum", "pubmedsum"):
            ids = [i for i in sorted(raw[a][ds]) if not jstat("strict", a, ds, i).startswith("unrated")]
            for dim in ("coverage", "faithfulness"):
                add_ci(a, ds, f"judge {dim} mean (0-3, skipped = Poor)", len(ids), *ci_mean([ORD4.get(jl("strict", a, ds, i, dim), 0) for i in ids]))
                add_ci(a, ds, f"judge {dim} Excellent share", len(ids), *ci_mean([jl("strict", a, ds, i, dim) == "Excellent" for i in ids]))

    sysp = R.load_yaml("configs/prompts/src.yaml")["system_prompt"]
    words = lambda s: re.findall(r"[a-z]+", s.lower())  # noqa: E731
    sw = words(sysp)
    sys6 = {" ".join(sw[k:k + 6]) for k in range(len(sw) - 5)}

    def copies_instruction(resp: str) -> bool:
        w = words(resp)
        return any(" ".join(w[k:k + 6]) in sys6 for k in range(len(w) - 5)) or "summarize the following document" in resp.lower()

    CUES = [r"redundant or irrelevant", r"unbroken paragraph", r"clinically or scientifically (?:important|significant|relevant)",
            r"concise,? (?:and )?faithful", r"biomedical summarization assistant", r"no line breaks|no bullet points"]

    def restates_instruction(resp: str) -> bool:
        t = resp.lower()
        return copies_instruction(resp) or sum(bool(re.search(c, t)) for c in CUES) >= 2

    rows, rep_examples = [], []
    for a in ("openbiollm_chat", PLAIN, "instruct_chat"):
        ds = "pubmedsum"
        groups = {"cut off (budget reached)": [], "complete": []}
        for sid, r in raw[a][ds].items():
            groups["cut off (budget reached)" if r["backend_metrics"].get("finish_reason") == "length" else "complete"].append(sid)
        for gname, ids in groups.items():
            tf = [data[a][ds][i]["answer:token_f1"] for i in ids]
            ex = [jl("strict", a, ds, i, "faithfulness") == "Excellent" for i in ids]
            cp = [i for i in ids if copies_instruction(raw[a][ds][i]["response"])]
            rp = [i for i in ids if restates_instruction(raw[a][ds][i]["response"])]
            m_tf, lo_tf, hi_tf = ci_mean(tf)
            m_ex, lo_ex, hi_ex = ci_mean(ex)
            rows.append([LABEL[a], gname, len(ids), len(ids) / len(raw[a][ds]), m_tf, lo_tf, hi_tf, m_ex, lo_ex, hi_ex, len(cp), len(rp)])
            if a == "openbiollm_chat":
                for sid in random.Random(SEED).sample(rp, min(5, len(rp))):
                    rep_examples.append([gname, sid, raw[a][ds][sid]["response"][:400].replace("\n", " ⏎ ")])
    table("PubMedSum: cut-off vs complete summaries", ["Arm", "group", "n", "share", "token-F1", "CI low", "CI high",
                                                       "faithfulness Excellent share", "CI low", "CI high", "copies the instruction verbatim",
                                                       "restates the instruction (verbatim or paraphrase)"],
          rows, "pubmedsum_cutoff.csv",
          "'Copies verbatim' = the response shares a run of 6 or more consecutive words with the SRC system prompt, or contains "
          "'Summarize the following document'. 'Restates' = copies verbatim, or uses at least two of the instruction's cue phrases "
          "('redundant or irrelevant', 'unbroken paragraph', 'clinically or scientifically important/significant/relevant', "
          "'concise (and) faithful', 'biomedical summarization assistant', 'no line breaks/bullet points'): the response describes "
          "the task instead of (or before) summarising. A one-phrase preamble ('The key clinical or scientific content ... is "
          "summarized as follows') is not counted. Llama-Instruct shown for comparison.")
    write_csv("instruction_repeat_examples.csv", ["group", "sample_id", "response (first 400 chars)"], rep_examples)

    # ============================================================ systems
    MD.extend(["### 1e. Systems", ""])
    sys_rows, sys_check, SYS = [], [], {}
    for a in ARMS:
        for ds in DS:
            st = systems_report(a, ds)
            pr = [per_request_systems(raw[a][ds][i]) for i in sorted(raw[a][ds])]
            dec = [p["dec"] for p in pr if p["dec"] is not None]
            e2e = [p["e2e"] for p in pr if p["e2e"] is not None]
            lat = [p["lat"] for p in pr]
            rec = {"out": st["usage"]["backend_metrics.usage.completion_tokens"]["mean"], "ttft": st["latency"]["ttft_ms"]["mean"],
                   "itl_req": st["inter_token_latency"]["mean"]["mean"], "itl_pooled": st["inter_token_latency"]["pooled"]["mean"],
                   "dec": st["throughput"]["decoding_throughput"]["mean"], "e2e": st["throughput"]["e2e_throughput"]["mean"],
                   "lat_mean": st["latency"]["total_latency_ms"]["mean"], "lat_p99": st["latency"]["total_latency_ms"]["p99"]}
            mine = {"out": np.mean([p["out"] for p in pr]), "ttft": np.mean([p["ttft"] for p in pr]),
                    "itl_req": np.mean([p["itl_req"] for p in pr if p["itl_req"] is not None]),
                    "itl_pooled": np.mean([g for p in pr for g in p["gaps"]]), "dec": np.mean(dec), "e2e": np.mean(e2e),
                    "lat_mean": np.mean(lat), "lat_p99": float(np.percentile(lat, 99))}
            # The stored reports' per-request ITL includes each request's role-chunk gap.
            rec["itl_req"] = float(mine["itl_req"])
            bad = {k: (rec[k], float(mine[k])) for k in rec if abs(rec[k] - mine[k]) > 1e-6 * max(1, abs(rec[k]))}
            sys_check.append(f"systems {a} {ds}: {'OK' if not bad else 'MISMATCH ' + str(bad)}")
            d_ci, p_ci = ci_mean(dec), ci_p99(lat)
            SYS[(a, ds)] = {"rec": rec, "dec_ci": d_ci, "p99_ci": p_ci}
            add_ci(a, ds, "decoding throughput mean (tok/s)", len(dec), *d_ci)
            add_ci(a, ds, "E2E latency P99 (ms)", len(lat), *p_ci)
            add_ci(a, ds, "E2E latency mean (ms)", len(lat), *ci_mean(lat))
            sys_rows.append([LABEL[a], ds, len(pr), rec["out"], rec["ttft"], rec["itl_req"], rec["itl_pooled"], rec["dec"], d_ci[1], d_ci[2],
                             rec["e2e"], rec["lat_mean"], rec["lat_p99"], p_ci[1], p_ci[2]])
    MD.extend(["Stored systems reports vs recomputed from raw requests:", ""] + [f"- {c}" for c in sys_check] + [""])
    hdr = ["Arm", "Dataset", "n", "output tokens (mean)", "TTFT mean (ms)", "ITL mean of request means (ms)", "ITL pooled mean (ms)",
           "decoding throughput mean (tok/s)", "CI low", "CI high", "E2E throughput mean (tok/s)", "E2E latency mean (ms)",
           "E2E latency P99 (ms)", "CI low", "CI high"]
    table("Systems, all arms (values from the stored systems reports; CIs: requests resampled)", hdr, sys_rows, "systems_all.csv",
          "Decoding throughput per request = (output tokens − 1) / (E2E latency − TTFT); E2E throughput = output tokens / E2E latency. "
          "P99: linear interpolation, as the framework. ITL mean of request means: recomputed from the raw requests, "
          "without the gap from vLLM's role chunk to the first token, over requests with at least one decode gap.")
    for name, fname, cols in (("Systems table 1: output tokens, TTFT, ITL", "systems_tokens_ttft_itl.csv", [3, 4, 5, 6]),
                              ("Systems table 2: throughput", "systems_throughput.csv", [7, 8, 9, 10]),
                              ("Systems table 3: E2E latency", "systems_latency.csv", [11, 12, 13, 14])):
        sub = [[r[0], r[1]] + [r[c] for c in cols] for r in sys_rows if r[0] != LABEL[PLAIN]]
        table(name + " (four primary arms)", ["Arm", "Dataset"] + [hdr[c] for c in cols], sub, fname)

    # ============================================================ ranks
    MD.extend(["### 1f. Rank order (1 = best by point value; ties share a rank)", ""])
    ci_index = {(r[0], r[1], r[2]): r for r in CI_ROWS}
    specs = [(ds, m, True) for ds in ("medqa", "medxpertqa") for m in ("accuracy (primary rule)", "macro F1 (valid letters)")]
    specs += [("medcalcbench", "within-range accuracy", True), ("medcalcbench", "judge Correct share (strict, all items)", True),
              ("medcasereasoning", "judge Correct share (strict, all items)", True),
              ("medcasereasoning", "BERTScore F1 (rescaled, final answer)", True), ("medcasereasoning", "token-F1 (final answer)", True)]
    specs += [(ds, m, True) for ds in ("multiclinsum", "pubmedsum")
              for m in ("token_f1", "bertscore_f1", "judge faithfulness Excellent share", "judge coverage Excellent share")]
    specs += [(ds, m, hi) for ds in DS for m, hi in (("decoding throughput mean (tok/s)", True), ("E2E latency P99 (ms)", False),
                                                     ("budget reached share", False))]
    rows = []
    for ds, m, higher in specs:
        vals = [(LABEL[a], ci_index[(LABEL[a], ds, m)][4]) for a in MAIN]
        order = sorted(vals, key=lambda x: -x[1] if higher else x[1])
        out, prev, rank = [], None, 0
        for k, (lab, v) in enumerate(order):
            if prev is None or abs(v - prev) > 1e-12:
                rank = k + 1
            out.append(f"{rank}. {lab} ({v:.4g})")
            prev = v
        rows.append([ds, m, "higher" if higher else "lower"] + out)
    table("Rank order, four primary arms", ["Dataset", "Measure", "better is", "1st", "2nd", "3rd", "4th"], rows, "rank_order.csv",
          "Point values only. Whether neighbours differ beyond chance: pairs.csv (two pairs) and stats.md (all six).")

    # ============================================================ per-arm CIs
    MD.extend(["## 3. Uncertainty", ""])
    table("Per-arm 95% CIs (10,000 item resamples, seed 20261105, percentile)", ["Arm", "Dataset", "Measure", "n", "value", "CI low",
                                                                                     "CI high", "method"], CI_ROWS, "per_arm_ci.csv")

    # ============================================================ pairs
    def outcomes(ds: str):
        if TASK[ds] == "cdkr":
            return [("accuracy (primary rule)", "bin", "primary"), ("accuracy (secondary rule)", "bin", ""), ("budget reached", "bin", "")]
        if ds == "medcalcbench":
            return [("within-range", "bin", "primary"), ("judge Correct (strict)", "bin", ""), ("judge Correct (lenient)", "bin", ""),
                    ("token-F1 (final answer)", "cont", ""), ("BERTScore F1 (final answer)", "cont", ""),
                    ("reasoning validity mean (strict)", "cont", ""), ("budget reached", "bin", "")]
        if ds == "medcasereasoning":
            return [("judge Correct (strict)", "bin", "primary"), ("judge Correct (lenient)", "bin", ""), ("BERTScore F1 (final answer)", "cont", ""),
                    ("token-F1 (final answer)", "cont", ""), ("reasoning validity mean (strict)", "cont", ""), ("budget reached", "bin", "")]
        return [("judge faithfulness Excellent", "bin", "primary"), ("judge coverage Excellent", "bin", ""),
                ("judge faithfulness mean (0-3)", "cont", ""), ("judge coverage mean (0-3)", "cont", ""), ("token-F1", "cont", ""),
                ("BERTScore F1", "cont", ""), ("ROUGE-1", "cont", ""), ("ROUGE-2", "cont", ""), ("ROUGE-L", "cont", ""),
                ("compression ratio", "cont", ""), ("budget reached", "bin", "")]

    def value(a: str, ds: str, i: str, measure: str):
        d, r = data[a][ds][i], raw[a][ds][i]
        return {"accuracy (primary rule)": lambda: d["correct"], "accuracy (secondary rule)": lambda: d["correct_secondary"],
                "budget reached": lambda: r["backend_metrics"].get("finish_reason") == "length", "within-range": lambda: d["within_range"],
                "judge Correct (strict)": lambda: jl("strict", a, ds, i, "diagnosis_correctness") == "Correct",
                "judge Correct (lenient)": lambda: jl("lenient", a, ds, i, "diagnosis_correctness") == "Correct",
                "token-F1 (final answer)": lambda: d["answer:token_f1"], "BERTScore F1 (final answer)": lambda: d["answer:bertscore_f1"],
                "reasoning validity mean (strict)": lambda: ORD4.get(jl("strict", a, ds, i, "reasoning_validity"), 0),
                "token-F1": lambda: d["answer:token_f1"], "BERTScore F1": lambda: d["answer:bertscore_f1"], "ROUGE-1": lambda: d["answer:rouge1"],
                "ROUGE-2": lambda: d["answer:rouge2"], "ROUGE-L": lambda: d["answer:rougeL"], "compression ratio": lambda: d["compression"],
                "judge coverage mean (0-3)": lambda: ORD4.get(jl("strict", a, ds, i, "coverage"), 0),
                "judge faithfulness mean (0-3)": lambda: ORD4.get(jl("strict", a, ds, i, "faithfulness"), 0),
                "judge coverage Excellent": lambda: jl("strict", a, ds, i, "coverage") == "Excellent",
                "judge faithfulness Excellent": lambda: jl("strict", a, ds, i, "faithfulness") == "Excellent"}[measure]()

    def judge_variant(measure: str):
        if "lenient" in measure:
            return "lenient"
        return "strict" if ("judge" in measure or "reasoning validity" in measure) else None

    def run_pair(x, y, ds, measure, kind, ids):
        v = judge_variant(measure)
        if v:
            ids = [i for i in ids if i not in unrated[(v, ds)]]
        if measure == "compression ratio":
            ids = [i for i in ids if data[x][ds][i]["answered"] and data[y][ds][i]["answered"]]
        xs, ys = [value(x, ds, i, measure) for i in ids], [value(y, ds, i, measure) for i in ids]
        return pair_binary(xs, ys) if kind == "bin" else pair_cont(xs, ys)

    pair_rows = []
    for ds in DS:
        for measure, kind, role in outcomes(ds):
            fam = adj = None
            if role:  # 6 pairs on the IDs common to all four arms, Holm
                fam = {p: run_pair(*p, ds, measure, kind, common4[ds]) for p in PAIRS6}
                adj = dict(zip(PAIRS6, S.holm([fam[p]["p"] for p in PAIRS6])))
            for x, y in PAIRS2:
                ids = sorted(set(raw[x][ds]) & set(raw[y][ds]))
                scopes = []
                if fam:
                    scopes.append(("common to all four", None))
                if not fam or len(ids) != len(common4[ds]):
                    scopes.append(("all shared by the pair", ids))
                for scope, use in scopes:
                    if use is None:
                        r, p_adj = fam[(x, y)], adj[(x, y)]
                        note = "Holm over the 6 pairs"
                    else:
                        r = run_pair(x, y, ds, measure, kind, use)
                        if fam:
                            ps = [r["p"] if p == (x, y) else fam[p]["p"] for p in PAIRS6]
                            p_adj, note = S.holm(ps)[PAIRS6.index((x, y))], "Holm over the 6 pairs, this pair's p substituted"
                        else:
                            p_adj, note = None, "secondary: unadjusted"
                    pair_rows.append([ds, measure, "primary" if role else "secondary",
                                      f"{LABEL[x]} vs {LABEL[y]}", scope, r["n"], r["x"], r["y"], r["diff"], r["ci_low"], r["ci_high"],
                                      r["x_only"], r["y_only"], r["test"], r["p"], p_adj, note])
    table("Pairs: OpenBioLLM chat vs Llama-Instruct, Qwen3.6-27B vs 35B-A3B", ["Dataset", "Measure", "role", "Pair (x vs y)", "IDs",
                                                                                   "n", "x", "y", "x − y", "95% CI low", "95% CI high",
                                                                                   "x only", "y only", "test", "p (raw)", "p (adjusted)",
                                                                                   "adjustment"],
          pair_rows, "pairs.csv",
          "Binary outcomes: exact McNemar; 'x only'/'y only' = discordant pairs; the CI of the difference in rates is a paired "
          "bootstrap. Continuous: paired bootstrap of the mean difference, p = min(1, 2·min(P*(d≤0), P*(d≥0))). Judge outcomes drop "
          "unrated IDs for both arms (MultiClinSum 331, MedCaseReasoning 7f6279a6f2bc2010). Compression ratio: IDs answered by both. "
          "PubMedSum: the Llama pair has 923 IDs; the Qwen pair is shown on the common 923 and on its own 985.")

    # ============================================================ plain arm
    MD.extend(["## 6. OpenBioLLM plain vs chat (appendix)", ""])
    pm = [(ds, m, k) for ds in ("medqa", "medxpertqa") for m, k in (("accuracy (primary rule)", "bin"), ("accuracy (secondary rule)", "bin"))]
    pm += [("medcalcbench", "within-range", "bin"), ("medcalcbench", "judge Correct (strict)", "bin"), ("medcalcbench", "judge Correct (lenient)", "bin"),
           ("medcasereasoning", "judge Correct (strict)", "bin"), ("medcasereasoning", "judge Correct (lenient)", "bin"),
           ("medcasereasoning", "BERTScore F1 (final answer)", "cont"), ("medcasereasoning", "token-F1 (final answer)", "cont")]
    pm += [(ds, m, k) for ds in ("multiclinsum", "pubmedsum") for m, k in (("token-F1", "cont"), ("BERTScore F1", "cont"),
                                                                         ("judge coverage mean (0-3)", "cont"), ("judge faithfulness mean (0-3)", "cont"),
                                                                         ("judge faithfulness Excellent", "bin"))]
    pm += [(ds, "budget reached", "bin") for ds in DS]
    rows = []
    for ds, m, k in pm:
        ids = sorted(set(raw[PLAIN][ds]) & set(raw["openbiollm_chat"][ds]))
        v = judge_variant(m)
        if v:
            ids = [i for i in ids if not jstat(v, PLAIN, ds, i).startswith("unrated") and not jstat(v, "openbiollm_chat", ds, i).startswith("unrated")]
        xs = [value(PLAIN, ds, i, m) for i in ids]
        ys = [value("openbiollm_chat", ds, i, m) for i in ids]
        r = pair_binary(xs, ys) if k == "bin" else pair_cont(xs, ys)
        cx, cy = ci_mean(xs), ci_mean(ys)
        rows.append([ds, m, r["n"], cx[0], cx[1], cx[2], cy[0], cy[1], cy[2], r["diff"], r["ci_low"], r["ci_high"], r["x_only"], r["y_only"], r["test"], r["p"]])
    for ds in ("medqa", "medxpertqa"):
        ids = sorted(set(raw[PLAIN][ds]) & set(raw["openbiollm_chat"][ds]))
        valid = list(LEADING_LETTER_OPTIONS[ds])
        gx = [data[PLAIN][ds][i]["gold"] for i in ids]
        qx = [data[PLAIN][ds][i]["pred"] for i in ids]
        gy = [data["openbiollm_chat"][ds][i]["gold"] for i in ids]
        qy = [data["openbiollm_chat"][ds][i]["pred"] for i in ids]
        w = weights_for(len(ids))
        fx, fy = macro_prf(gx, qx, valid, w)[2], macro_prf(gy, qy, valid, w)[2]
        px, py = float(macro_prf(gx, qx, valid)[2][0]), float(macro_prf(gy, qy, valid)[2][0])
        d = fx - fy
        p = min(1.0, 2 * min(float((d <= 0).mean()), float((d >= 0).mean())))
        rows.append([ds, "macro F1 (valid letters)", len(ids), px, float(np.percentile(fx, 2.5)), float(np.percentile(fx, 97.5)), py,
                     float(np.percentile(fy, 2.5)), float(np.percentile(fy, 97.5)), px - py, float(np.percentile(d, 2.5)),
                     float(np.percentile(d, 97.5)), "", "", "paired bootstrap", p])
    table("Plain vs chat (secondary, unadjusted)",
          ["Dataset", "Measure", "n", "plain", "CI low", "CI high", "chat", "CI low", "CI high", "plain − chat", "95% CI low", "95% CI high",
           "plain only", "chat only", "test", "p"], rows, "plain_vs_chat.csv",
          "Judge outcomes drop IDs unrated in either arm (plain lenient MedCalcBench: 1).")

    fig = {"ci": CI_ROWS, "sys": {f"{a}|{ds}": {"dec": v["rec"]["dec"], "dec_ci": v["dec_ci"], "p99": v["rec"]["lat_p99"], "p99_ci": v["p99_ci"]}
                                  for (a, ds), v in SYS.items()}}
    (OUT / "figure_data.json").write_text(json.dumps(fig, indent=1, default=float))
    (OUT / "results.json").write_text(json.dumps(RES, indent=1, default=str))
    (OUT / "results.md").write_text("\n".join(MD) + "\n")
    (OUT / "checks.txt").write_text("\n".join(checks + sys_check) + "\n")
    print("\n".join(sys_check))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
