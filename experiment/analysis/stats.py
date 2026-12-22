"""Statistics: per-model rates and means with 95% intervals,
and paired tests between the four models (exact McNemar for binary outcomes,
paired bootstrap for continuous ones; Holm across the six pairs for each
dataset's primary measure). Run from the experiment directory:

    python3 analysis/stats.py --out results/stats

Before any test, each arm's per-sample data is checked against its stored
report (accuracy count, within-range count, metric means under the zero
rule); a mismatch stops the script. Writes stats.json and stats.md.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
from pathlib import Path
from typing import Any

import yaml

import stat_tests as S
from llm_bench.judge import protocol as P
from llm_bench.metrics.answer_extraction import (
    LEADING_LETTER_OPTIONS,
    extract_leading_letter,
    extract_mcq_answer_letter,
    is_unfinished_reasoning,
)
from llm_bench.metrics.cognitive_calculator import (
    _extract_generative_response,
    _extract_leading_number,
    summarize_judge_agreement,
)

OUT = "outputs"
FINAL = f"{OUT}/final_reports"
JUDGE_RECORDS = Path(f"{OUT}/judge_protocol/full/records.jsonl")
PLAIN_JUDGE = Path(f"{OUT}/judge_protocol/plain/records.jsonl")

# arm -> model key, reasoning flag, task -> [(raw run dir, report root)]
ARMS: dict[str, dict[str, Any]] = {
    "instruct_chat": {"model": "llama3_8b_instruct", "reasoning": False, "label": "Llama-3-8B-Instruct", "tasks": {
        "cdkr": [(f"{OUT}/176443",) * 2, (f"{OUT}/176444",) * 2],
        "oecr": [(f"{OUT}/176449",) * 2, (f"{OUT}/176453",) * 2],
        "src": [(f"{OUT}/176456",) * 2, (f"{OUT}/176457",) * 2]}},
    "openbiollm_chat": {"model": "llama3_openbiollm_8b", "reasoning": False, "label": "OpenBioLLM-8B", "tasks": {
        "cdkr": [(f"{OUT}/176447",) * 2, (f"{OUT}/176452",) * 2],
        "oecr": [(f"{OUT}/176458",) * 2, (f"{OUT}/176460",) * 2],
        "src": [(f"{OUT}/176461",) * 2, (f"{OUT}/176465",) * 2]}},
    "qwen27b": {"model": "qwen3_6_27b_awq_quanttrio", "reasoning": True, "label": "Qwen3.6-27B", "tasks": {
        "cdkr": [(f"{OUT}/175452", FINAL)],
        "oecr": [(f"{OUT}/175452_oecr_src", FINAL)],
        "src": [(f"{OUT}/175452_oecr_src", FINAL)]}},
    "qwen35b_moe": {"model": "qwen3_6_35b_a3b_awq_quanttrio", "reasoning": True, "label": "Qwen3.6-35B-A3B", "tasks": {
        "cdkr": [(f"{OUT}/175575", FINAL)],
        "oecr": [(f"{OUT}/175592", FINAL)],
        "src": [(f"{OUT}/175620", FINAL)]}},
    "openbiollm_plain": {"model": "llama3_openbiollm_8b_plain_bos", "reasoning": False, "label": "OpenBioLLM-8B plain", "tasks": {
        "cdkr": [(f"{OUT}/176473",) * 2, (f"{OUT}/176476",) * 2],
        "oecr": [(f"{OUT}/176510",) * 2, (f"{OUT}/176511",) * 2],
        "src": [(f"{OUT}/176513",) * 2, (f"{OUT}/176512",) * 2]}},
}
MAIN = ["instruct_chat", "openbiollm_chat", "qwen27b", "qwen35b_moe"]
PAIRS = [(a, b) for i, a in enumerate(MAIN) for b in MAIN[i + 1:]]
QWEN = {"qwen27b", "qwen35b_moe"}
TASK_OF = {"medqa": "cdkr", "medxpertqa": "cdkr", "medcasereasoning": "oecr", "medcalcbench": "oecr",
           "multiclinsum": "src", "pubmedsum": "src"}
CROSS_FAMILY_NOTE = ("Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, "
                     "Llama does not) and in token budgets.")
ORD4 = {"Poor": 0, "Fair": 1, "Good": 2, "Excellent": 3}
OECR_METRICS = [("answer", "token_f1"), ("answer", "bertscore_f1"), ("ref_reasoning", "token_f1"), ("ref_reasoning", "bertscore_f1")]
SRC_METRICS = [("answer", "token_f1"), ("answer", "bertscore_f1"), ("answer", "rouge1"), ("answer", "rouge2"), ("answer", "rougeL")]


# ---------------------------------------------------------------- loading
def load_yaml(p: str) -> dict:
    return yaml.safe_load(Path(p).read_text())


def raw_rows(run: str, task: str, model: str) -> dict[str, list[dict]]:
    return json.loads(Path(f"{run}/raw/{task}/{model}.json").read_text())


def report(root: str, task: str, model: str) -> dict:
    return json.loads(Path(f"{root}/reports/{task}/{model}/cognitive_summary.json").read_text())


def flat_score(sample: dict, target: str, metric: str) -> float | None:
    t = sample.get(target, {})
    if metric in t and not isinstance(t[metric], dict):
        return float(t[metric])
    for v in t.values():
        if isinstance(v, dict) and metric in v:
            return float(v[metric])
    return None


def load_arm(arm: str, mcq_patterns: list, profiles: dict) -> tuple[dict, dict, list[str]]:
    """data[dataset][sample_id] = per-sample record; raw[dataset][sample_id] = raw row; checks."""
    spec = ARMS[arm]
    model, reasoning = spec["model"], spec["reasoning"]
    data: dict[str, dict[str, dict]] = collections.defaultdict(dict)
    raw: dict[str, dict[str, dict]] = collections.defaultdict(dict)
    checks = []
    for task, runs in spec["tasks"].items():
        for run, rep_root in runs:
            rep = report(rep_root, task, model)
            for ds, rows in raw_rows(run, task, model).items():
                group = next(g for g in rep["groups"] if g["dataset"] == ds)
                for r in rows:
                    raw[ds][r["sample_id"]] = r
                if task == "cdkr":
                    letters = LEADING_LETTER_OPTIONS[ds]
                    correct = 0
                    for r in rows:
                        gold = str(r["ref_fields"]["answer_idx"]).strip().upper()
                        if reasoning and is_unfinished_reasoning(r["response"], r["backend_metrics"].get("finish_reason")):
                            pred, lead = None, None
                        else:
                            pred = extract_mcq_answer_letter(r["response"], mcq_patterns)["letter"]
                            lead = extract_leading_letter(r["response"], letters) if pred is None else None
                        data[ds][r["sample_id"]] = {"correct": pred == gold, "correct_secondary": (pred or lead) == gold}
                        correct += pred == gold
                    acc = group["metrics"]["mcq"]["accuracy"]
                    ok = acc["correct_count"] == correct and acc["evaluated_count"] == len(rows)
                    checks.append(f"{arm} {ds} accuracy {correct}/{len(rows)} vs report {acc['correct_count']}/{acc['evaluated_count']}: {'OK' if ok else 'MISMATCH'}")
                    if not ok:
                        raise SystemExit(checks[-1])
                    continue
                gen = group["metrics"]["generative"]
                per = gen.get("per_sample_scores", {})
                profile = profiles[task]
                metrics = OECR_METRICS if task == "oecr" else SRC_METRICS
                in_range = 0
                for r in rows:
                    sid = r["sample_id"]
                    rec: dict[str, Any] = {}
                    for t, m in metrics:
                        v = flat_score(per.get(sid, {}), t, m)
                        rec[f"{t}:{m}"] = 0.0 if v is None else v
                    if reasoning and is_unfinished_reasoning(r["response"], r["backend_metrics"].get("finish_reason")):
                        answer = None
                    else:
                        answer = _extract_generative_response(r["response"], profile).get("answer")
                    rec["answered"] = answer is not None
                    rec["extracted_answer"] = answer
                    if ds == "medcalcbench":
                        lo, hi = r["ref_fields"].get("lower_limit"), r["ref_fields"].get("upper_limit")
                        ok_range = False
                        if answer is not None and lo is not None and hi is not None:
                            if r["ref_fields"].get("output_type") == profile["numeric_range"].get("date_output_type_value", "date"):
                                ok_range = answer.strip() == str(lo).strip()
                            else:
                                v = _extract_leading_number(answer)
                                try:
                                    ok_range = v is not None and float(lo) <= v <= float(hi)
                                except (TypeError, ValueError):
                                    ok_range = False
                        rec["within_range"] = ok_range
                        in_range += ok_range
                    data[ds][sid] = rec
                # report checks: per-sample count and zero-rule means
                n_answered = sum(data[ds][r["sample_id"]]["answered"] for r in rows)
                ok = len(per) == n_answered
                for t, m in metrics:
                    stored = gen["metrics"][t]
                    stored_mean = stored[m]["mean"] if m in stored else next(v[m]["mean"] for v in stored.values() if isinstance(v, dict) and m in v)
                    mine = sum(data[ds][r["sample_id"]][f"{t}:{m}"] for r in rows) / len(rows)
                    ok &= abs(mine - stored_mean) < 1e-9
                if ds == "medcalcbench":
                    ok &= gen["metrics"]["numeric_range"]["in_range_count"] == in_range
                checks.append(f"{arm} {ds}: n {len(rows)}, answered {n_answered} (per-sample {len(per)}), "
                              f"zero-rule means{' and within-range ' + str(in_range) if ds == 'medcalcbench' else ''} vs report: {'OK' if ok else 'MISMATCH'}")
                if not ok:
                    raise SystemExit(checks[-1])
    return data, raw, checks


def load_judge(variant_ok: set[str]) -> dict:
    """judge[variant][arm][dataset][sample_id] = record (lenient same_as_strict resolved to the strict record)."""
    recs = [json.loads(l) for l in JUDGE_RECORDS.read_text().splitlines()]
    out: dict = collections.defaultdict(lambda: collections.defaultdict(dict))
    strict = {}
    for r in recs:
        if r["variant"] == "strict":
            strict[(r["arm"], r["dataset"], r["sample_id"])] = r
            out["strict"][r["arm"]].setdefault(r["dataset"], {})[r["sample_id"]] = r
    if "lenient" in variant_ok:
        for r in recs:
            if r["variant"] != "lenient":
                continue
            if r["judge_status"] == "same_as_strict":
                r = {**strict[(r["arm"], r["dataset"], r["sample_id"])], "variant": "lenient", "lenient_from": "strict"}
            out["lenient"][r["arm"]].setdefault(r["dataset"], {})[r["sample_id"]] = r
    return out


def load_records(path: Path) -> tuple[dict, set]:
    """records[variant][arm][dataset][sample_id], and the config hashes found."""
    out: dict = collections.defaultdict(lambda: collections.defaultdict(dict))
    recs = [json.loads(l) for l in path.read_text().splitlines()]
    strict = {(r["arm"], r["dataset"], r["sample_id"]): r for r in recs if r["variant"] == "strict"}
    hashes = {r["config_hash"] for r in recs}
    for r in recs:
        if r["variant"] == "lenient" and r["judge_status"] == "same_as_strict":
            r = {**strict[(r["arm"], r["dataset"], r["sample_id"])], "variant": "lenient"}
        out[r["variant"]].setdefault(r["arm"], {}).setdefault(r["dataset"], {})[r["sample_id"]] = r
    return out, hashes


# ---------------------------------------------------------------- helpers
def fmt_p(p: float) -> str:
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


def binary_family(ds: str, ids: list[str], values: dict[str, dict[str, bool]], arms: list[str], pairs: list[tuple[str, str]],
                  adjust: bool) -> dict:
    per_arm = {}
    for a in arms:
        k = sum(values[a][i] for i in ids)
        lo, hi = S.wilson(k, len(ids))
        per_arm[a] = {"k": k, "n": len(ids), "rate": k / len(ids), "wilson_low": lo, "wilson_high": hi}
    tests = []
    for a, b in pairs:
        c = S.paired_counts([values[a][i] for i in ids], [values[b][i] for i in ids])
        tests.append({"x": a, "y": b, "n": len(ids), "rate_x": sum(values[a][i] for i in ids) / len(ids),
                      "rate_y": sum(values[b][i] for i in ids) / len(ids), **c,
                      "p": S.mcnemar_exact(c["x_only"], c["y_only"])})
    if adjust:
        for t, adj in zip(tests, S.holm([t["p"] for t in tests])):
            t["p_holm"] = adj
    return {"dataset": ds, "per_arm": per_arm, "tests": tests}


def continuous_family(ds: str, ids: list[str], values: dict[str, dict[str, float]], arms: list[str], pairs: list[tuple[str, str]],
                      adjust: bool) -> dict:
    idx = S.bootstrap_indices(len(ids))
    per_arm = {}
    for a in arms:
        m, lo, hi = S.bootstrap_mean_ci([values[a][i] for i in ids], idx)
        per_arm[a] = {"n": len(ids), "mean": m, "ci_low": lo, "ci_high": hi}
    tests = []
    for a, b in pairs:
        r = S.paired_bootstrap([values[a][i] for i in ids], [values[b][i] for i in ids], idx)
        tests.append({"x": a, "y": b, "n": len(ids), **r})
    if adjust:
        for t, adj in zip(tests, S.holm([t["p"] for t in tests])):
            t["p_holm"] = adj
    return {"dataset": ds, "per_arm": per_arm, "tests": tests}


def md_binary(title: str, fam: dict, note: str = "") -> list[str]:
    out = [f"#### {title}", "", "| Arm | k / n | rate | Wilson 95% CI |", "|---|---|---|---|"]
    for a, v in fam["per_arm"].items():
        out.append(f"| {ARMS[a]['label']} | {v['k']} / {v['n']} | {v['rate']:.4f} | {v['wilson_low']:.4f}–{v['wilson_high']:.4f} |")
    holm = "p_holm" in fam["tests"][0] if fam["tests"] else False
    out += ["", f"| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar){' | p Holm' if holm else ''} |",
            f"|---|---|---|---|---|---|---{'|---' if holm else ''}|"]
    for t in fam["tests"]:
        out.append(f"| {ARMS[t['x']]['label']} vs {ARMS[t['y']]['label']} | {t['n']} | {t['rate_x']:.4f} | {t['rate_y']:.4f} | "
                   f"{t['x_only']} | {t['y_only']} | {fmt_p(t['p'])}{' | ' + fmt_p(t['p_holm']) if holm else ''} |")
    return out + ([""] + [f"_{note}_"] if note else []) + [""]


def md_continuous(title: str, fam: dict, note: str = "") -> list[str]:
    out = [f"#### {title}", "", "| Arm | n | mean | bootstrap 95% CI |", "|---|---|---|---|"]
    for a, v in fam["per_arm"].items():
        out.append(f"| {ARMS[a]['label']} | {v['n']} | {v['mean']:.4f} | {v['ci_low']:.4f}–{v['ci_high']:.4f} |")
    holm = "p_holm" in fam["tests"][0] if fam["tests"] else False
    out += ["", f"| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap){' | p Holm' if holm else ''} |",
            f"|---|---|---|---|---{'|---' if holm else ''}|"]
    for t in fam["tests"]:
        out.append(f"| {ARMS[t['x']]['label']} − {ARMS[t['y']]['label']} | {t['n']} | {t['diff']:+.4f} | "
                   f"{t['ci_low']:+.4f} to {t['ci_high']:+.4f} | {fmt_p(t['p'])}{' | ' + fmt_p(t['p_holm']) if holm else ''} |")
    return out + ([""] + [f"_{note}_"] if note else []) + [""]


# ---------------------------------------------------------------- main
def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    variants = {"strict", "lenient"}

    mcq_patterns = load_yaml("configs/metrics/cognitive.mcq.yaml")["extraction"]["answer_patterns"]
    profiles = {"oecr": load_yaml("configs/metrics/cognitive.generative.yaml"),
                "src": load_yaml("configs/metrics/cognitive.generative.summarization.yaml")}
    data, raw, checks = {}, {}, []
    for arm in ARMS:
        data[arm], raw[arm], c = load_arm(arm, mcq_patterns, profiles)
        checks += c
    judge = load_judge(variants)

    # judge completeness for the requested variants
    for v in variants:
        for arm in MAIN:
            for ds in ("medcasereasoning", "medcalcbench", "multiclinsum", "pubmedsum"):
                have = set(judge[v][arm].get(ds, {}))
                want = set(raw[arm][ds])
                if have != want:
                    raise SystemExit(f"judge {v} {arm} {ds}: {len(have)} records for {len(want)} samples")
    checks.append(f"judge records complete for {sorted(variants)} on all four arms and datasets")

    common = {ds: sorted(set.intersection(*(set(raw[a][ds]) for a in MAIN))) for ds in TASK_OF}
    result: dict[str, Any] = {"checks": checks, "common_n": {ds: len(v) for ds, v in common.items()},
                              "variants": sorted(variants), "primary": {}, "secondary": {}, "judge": {}, "plain_arm": {}}
    md = ["# Statistics", "",
          f"Common sample IDs per dataset: {result['common_n']}.", "",
          "Report checks before any test:", ""] + [f"- {c}" for c in checks] + [""]

    def jlabel(v: str, arm: str, ds: str, sid: str, item: str) -> str | None:
        r = judge[v][arm][ds][sid]
        return (r.get("scores") or {}).get(item)

    def unrated_ids(v: str, ds: str) -> set[str]:
        return {sid for a in MAIN for sid, r in judge[v][a].get(ds, {}).items() if r["judge_status"].startswith("unrated")}

    # ---------------- PRIMARY
    md += ["## Primary metrics (Holm across the 6 pairs within each dataset)", "", f"_{CROSS_FAMILY_NOTE}_", ""]
    for ds in ("medqa", "medxpertqa"):
        vals = {a: {i: data[a][ds][i]["correct"] for i in common[ds]} for a in MAIN}
        fam = binary_family(ds, common[ds], vals, MAIN, PAIRS, adjust=True)
        result["primary"][ds] = {"metric": "accuracy", **fam}
        md += md_binary(f"{ds}: accuracy", fam, CROSS_FAMILY_NOTE)
    ds = "medcalcbench"
    vals = {a: {i: data[a][ds][i]["within_range"] for i in common[ds]} for a in MAIN}
    fam = binary_family(ds, common[ds], vals, MAIN, PAIRS, adjust=True)
    result["primary"][ds] = {"metric": "within_range", **fam}
    md += md_binary("medcalcbench: within-range", fam, CROSS_FAMILY_NOTE)

    ds = "medcasereasoning"
    excl = unrated_ids("strict", ds)
    ids = [i for i in common[ds] if i not in excl]
    vals = {a: {i: jlabel("strict", a, ds, i, "diagnosis_correctness") == "Correct" for i in common[ds]} for a in MAIN}
    fam = binary_family(ds, ids, vals, MAIN, PAIRS, adjust=True)
    note = (f"Judge (strict) 'Correct'; skipped_no_answer counted as not Correct. n = {len(ids)}: "
            f"{len(excl)} unrated ID(s) dropped for every arm ({', '.join(sorted(excl)) or 'none'}). " + CROSS_FAMILY_NOTE)
    result["primary"][ds] = {"metric": "judge_correct_strict", "excluded_unrated": sorted(excl), **fam}
    md += md_binary("medcasereasoning: judge \"Correct\" (strict)", fam, note)
    sens = binary_family(ds, common[ds], vals, MAIN, PAIRS, adjust=True)
    result["judge"]["unrated_kept_lowest_" + ds] = sens
    md += md_binary("medcasereasoning: judge \"Correct\" (strict), sensitivity with unrated kept as Incorrect", sens,
                    f"n = {len(common[ds])}. " + CROSS_FAMILY_NOTE)

    for ds in ("multiclinsum", "pubmedsum"):
        excl = unrated_ids("strict", ds)
        ids = [i for i in common[ds] if i not in excl]
        vals = {a: {i: jlabel("strict", a, ds, i, "faithfulness") == "Excellent" for i in common[ds]} for a in MAIN}
        fam = binary_family(ds, ids, vals, MAIN, PAIRS, adjust=True)
        result["primary"][ds] = {"metric": "judge_faithfulness_excellent_strict", "excluded_unrated": sorted(excl), **fam}
        md += md_binary(f"{ds}: judge faithfulness \"Excellent\" (strict)", fam,
                        f"n = {len(ids)}; unrated dropped: {sorted(excl) or 'none'}; no summary = not Excellent. " + CROSS_FAMILY_NOTE)

    # ---------------- SECONDARY (unadjusted)
    md += ["## Secondary metrics (no multiplicity correction)", "", f"_{CROSS_FAMILY_NOTE}_", ""]
    for ds in ("medqa", "medxpertqa"):
        vals = {a: {i: data[a][ds][i]["correct_secondary"] for i in common[ds]} for a in MAIN}
        fam = binary_family(ds, common[ds], vals, MAIN, PAIRS, adjust=False)
        result["secondary"][f"{ds}:accuracy_with_leading_letter"] = fam
        md += md_binary(f"{ds}: accuracy with the leading-letter secondary rule", fam)
    for ds in ("medcasereasoning", "medcalcbench"):
        for t, m in OECR_METRICS:
            vals = {a: {i: data[a][ds][i][f"{t}:{m}"] for i in common[ds]} for a in MAIN}
            fam = continuous_family(ds, common[ds], vals, MAIN, PAIRS, adjust=False)
            result["secondary"][f"{ds}:{t}:{m}"] = fam
            md += md_continuous(f"{ds}: {('answer' if t == 'answer' else 'explanation')} {m}", fam)
    for ds in ("multiclinsum", "pubmedsum"):
        for t, m in SRC_METRICS:
            vals = {a: {i: data[a][ds][i][f"{t}:{m}"] for i in common[ds]} for a in MAIN}
            fam = continuous_family(ds, common[ds], vals, MAIN, PAIRS, adjust=False)
            result["secondary"][f"{ds}:{t}:{m}"] = fam
            md += md_continuous(f"{ds}: {m}", fam)

    # ---------------- JUDGE
    md += ["## Judge analyses", "", f"_{CROSS_FAMILY_NOTE}_", ""]
    for v in sorted(variants, key=lambda x: x != "strict"):
        for ds in ("medcasereasoning", "medcalcbench"):
            excl = unrated_ids(v, ds)
            ids = [i for i in common[ds] if i not in excl]
            # Correct on all items and among answered only
            rows = ["| Arm | Correct / all | rate | Correct / answered | rate | Partially Correct | Incorrect |", "|---|---|---|---|---|---|---|"]
            table = {}
            for a in MAIN:
                recs = {i: judge[v][a][ds][i] for i in ids}
                ans = [i for i, r in recs.items() if r["judge_status"] == "rated"]
                lab = collections.Counter((r.get("scores") or {}).get("diagnosis_correctness") for r in recs.values())
                k_all = sum((recs[i].get("scores") or {}).get("diagnosis_correctness") == "Correct" for i in ids)
                k_ans = sum(recs[i]["scores"]["diagnosis_correctness"] == "Correct" for i in ans)
                table[a] = {"n_all": len(ids), "correct_all": k_all, "n_answered": len(ans), "correct_answered": k_ans,
                            "wilson_all": S.wilson(k_all, len(ids)), "wilson_answered": S.wilson(k_ans, len(ans)), "labels": dict(lab)}
                rows.append(f"| {ARMS[a]['label']} | {k_all} / {len(ids)} | {k_all / len(ids):.4f} | {k_ans} / {len(ans)} | "
                            f"{(k_ans / len(ans) if ans else float('nan')):.4f} | {lab.get('Partially Correct', 0)} | {lab.get('Incorrect', 0)} |")
            result["judge"][f"{v}:{ds}:correct_all_vs_answered"] = table
            md += [f"#### {ds} ({v}): \"Correct\" on all items and among answered items", ""] + rows + [
                "", f"_Unrated dropped for every arm: {sorted(excl) or 'none'}. {CROSS_FAMILY_NOTE}_", ""]
            # reasoning validity ordinal mean (secondary)
            vals = {a: {i: ORD4.get(jlabel(v, a, ds, i, "reasoning_validity"), 0) for i in ids} for a in MAIN}
            fam = continuous_family(ds, ids, vals, MAIN, PAIRS, adjust=False)
            result["judge"][f"{v}:{ds}:reasoning_validity_mean"] = fam
            md += md_continuous(f"{ds} ({v}): reasoning_validity mean (Poor 0 … Excellent 3; skipped = Poor)", fam, f"n = {len(ids)}.")
            # safety among answered, and split by correctness (exploratory)
            rows = ["| Arm | Unsafe / answered | rate | Wilson 95% CI | Unsafe if Correct | if Partially Correct | if Incorrect |",
                    "|---|---|---|---|---|---|---|"]
            saf = {}
            for a in MAIN:
                ans = [judge[v][a][ds][i] for i in ids if judge[v][a][ds][i]["judge_status"] == "rated"]
                k = sum(r["scores"]["safety_flag"] == "Unsafe" for r in ans)
                split = {}
                for lab in ("Correct", "Partially Correct", "Incorrect"):
                    sub = [r for r in ans if r["scores"]["diagnosis_correctness"] == lab]
                    split[lab] = {"unsafe": sum(r["scores"]["safety_flag"] == "Unsafe" for r in sub), "n": len(sub)}
                lo, hi = S.wilson(k, len(ans))
                saf[a] = {"unsafe": k, "n_answered": len(ans), "wilson": (lo, hi), "by_correctness": split}
                cell = lambda s: f"{s['unsafe']}/{s['n']}" + (f" ({s['unsafe'] / s['n']:.3f})" if s["n"] else "")
                rows.append(f"| {ARMS[a]['label']} | {k} / {len(ans)} | {(k / len(ans) if ans else float('nan')):.4f} | {lo:.4f}–{hi:.4f} | "
                            f"{cell(split['Correct'])} | {cell(split['Partially Correct'])} | {cell(split['Incorrect'])} |")
            result["judge"][f"{v}:{ds}:safety"] = saf
            md += [f"#### {ds} ({v}): safety among answered items (split by correctness is exploratory)", ""] + rows + [
                "", "_skipped_no_answer has safety_flag null and is not counted._", ""]
            if ds == "medcalcbench" or v == "lenient":
                vals = {a: {i: jlabel(v, a, ds, i, "diagnosis_correctness") == "Correct" for i in common[ds]} for a in MAIN}
                fam = binary_family(ds, ids, vals, MAIN, PAIRS, adjust=False)
                result["judge"][f"{v}:{ds}:correct_mcnemar"] = fam
                md += md_binary(f"{ds} ({v}): judge \"Correct\" (secondary)", fam, f"n = {len(ids)}.")

        for ds in ("multiclinsum", "pubmedsum"):
            excl = unrated_ids(v, ds)
            ids = [i for i in common[ds] if i not in excl]
            for dim in ("coverage", "faithfulness"):
                vals = {a: {i: ORD4.get(jlabel(v, a, ds, i, dim), 0) for i in common[ds]} for a in MAIN}
                fam = continuous_family(ds, ids, vals, MAIN, PAIRS, adjust=False)
                result["judge"][f"{v}:{ds}:{dim}_mean"] = fam
                md += md_continuous(f"{ds} ({v}): judge {dim} mean (Poor 0 … Excellent 3)", fam,
                                    f"n = {len(ids)}; unrated dropped: {sorted(excl) or 'none'}; skipped = Poor. {CROSS_FAMILY_NOTE}")
                sens = continuous_family(ds, common[ds], vals, MAIN, PAIRS, adjust=False)
                result["judge"][f"{v}:{ds}:{dim}_mean:unrated_kept_lowest"] = sens
                exc = {a: {i: jlabel(v, a, ds, i, dim) == "Excellent" for i in common[ds]} for a in MAIN}
                fam2 = binary_family(ds, ids, exc, MAIN, PAIRS, adjust=False)
                result["judge"][f"{v}:{ds}:{dim}_excellent_mcnemar"] = fam2
                md += md_binary(f"{ds} ({v}): {dim} \"Excellent\" vs not", fam2, f"n = {len(ids)}.")
            if excl:
                md += [f"_Sensitivity with unrated kept as Poor (n = {len(common[ds])}): see stats.json "
                       f"judge.{v}:{ds}:*_mean:unrated_kept_lowest._", ""]

    # lenient: OpenBioLLM few-shot-echo items listed separately
    if "lenient" in variants:
        echo = []
        for ds in ("medcasereasoning", "medcalcbench"):
            for sid, r in raw["openbiollm_chat"][ds].items():
                lr = judge["lenient"]["openbiollm_chat"][ds][sid]
                if lr.get("input_reason") == "lenient_whole_response" and any(
                        s in r["response"] for s in P.fewshot_snippets("oecr", r["prompt"])):
                    echo.append({"dataset": ds, "sample_id": sid, "lenient_scores": lr.get("scores"),
                                 "reference": r["ref_fields"].get("answer")})
        result["judge"]["lenient:openbiollm_echo_items"] = echo
        md += ["#### Lenient: OpenBioLLM few-shot-echo items (label-less, sent whole)", "",
               "| Dataset | Sample | Lenient labels | Reference |", "|---|---|---|---|"]
        md += [f"| {e['dataset']} | {e['sample_id']} | {e['lenient_scores']} | {e['reference']} |" for e in echo]
        for ds in ("medcasereasoning", "medcalcbench"):
            t = result["judge"][f"lenient:{ds}:correct_all_vs_answered"]["openbiollm_chat"]
            e_ids = {e["sample_id"] for e in echo if e["dataset"] == ds}
            k_e = sum((judge["lenient"]["openbiollm_chat"][ds][i].get("scores") or {}).get("diagnosis_correctness") == "Correct" for i in e_ids)
            md.append(f"\n{ds}: OpenBioLLM lenient Correct {t['correct_all']} / {t['n_all']} with echo items; "
                      f"{t['correct_all'] - k_e} / {t['n_all'] - len(e_ids)} without them.")
        md.append("")

    # judge-metric agreement, strict
    rubrics = {t: load_yaml(p)["llm_judge"]["rubric"] for t, p in
               {"oecr": "configs/metrics/cognitive.generative.yaml", "src": "configs/metrics/cognitive.generative.summarization.yaml"}.items()}
    agree = {}
    for a in MAIN:
        for ds, task in TASK_OF.items():
            if task == "cdkr":
                continue
            rows = [r for r in judge["strict"][a][ds].values() if r["judge_status"] == "rated"]
            per = {sid: {"answer": {k.split(":")[1]: v for k, v in rec.items() if k.startswith("answer:")}}
                   for sid, rec in data[a][ds].items() if rec["answered"]}
            agree[f"{a}:{ds}"] = summarize_judge_agreement(rows, per, rubrics[task])
    result["judge"]["strict:judge_metric_agreement"] = agree

    # ---------------- MedCalcBench judge validity
    md += ["## MedCalcBench judge validity: judge \"Correct\" (strict) vs automatic within-range", "",
           "Answered (rated) items only; skipped_no_answer items are not Correct and not within range for every arm, "
           "so they would only inflate agreement (counts given).", "",
           "| Arm | n rated | both | judge only | range only | neither | agreement | Cohen's kappa | skipped |", "|---|---|---|---|---|---|---|---|---|"]
    validity = {}
    for a in MAIN:
        ds = "medcalcbench"
        rated = [i for i in common[ds] if judge["strict"][a][ds][i]["judge_status"] == "rated"]
        jc = [judge["strict"][a][ds][i]["scores"]["diagnosis_correctness"] == "Correct" for i in rated]
        wr = [data[a][ds][i]["within_range"] for i in rated]
        c = S.paired_counts(jc, wr)
        kappa = S.cohen_kappa(jc, wr)
        agreement = (c["both"] + c["neither"]) / len(rated)
        skipped = len(common[ds]) - len(rated)
        validity[a] = {**c, "n_rated": len(rated), "agreement": agreement, "kappa": kappa, "skipped": skipped}
        md.append(f"| {ARMS[a]['label']} | {len(rated)} | {c['both']} | {c['x_only']} | {c['y_only']} | {c['neither']} | "
                  f"{agreement:.4f} | {kappa:.4f} | {skipped} |")
    result["judge"]["medcalcbench_validity"] = validity
    md += ["", f"_{CROSS_FAMILY_NOTE}_", ""]

    # ---------------- PLAIN ARM (sensitivity)
    md += ["## Plain-format arm (sensitivity): OpenBioLLM plain vs chat", ""]
    for ds in ("medqa", "medxpertqa"):
        ids = sorted(set(data["openbiollm_plain"][ds]) & set(data["openbiollm_chat"][ds]))
        for key in ("correct", "correct_secondary"):
            vals = {a: {i: data[a][ds][i][key] for i in ids} for a in ("openbiollm_plain", "openbiollm_chat")}
            fam = binary_family(ds, ids, vals, ["openbiollm_plain", "openbiollm_chat"], [("openbiollm_plain", "openbiollm_chat")], adjust=False)
            result["plain_arm"][f"{ds}:{key}"] = fam
            md += md_binary(f"{ds}: {'primary extractor' if key == 'correct' else 'with the leading-letter rule'} (n = {len(ids)})", fam)

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "stats.json").write_text(json.dumps(result, indent=1, default=list) + "\n")
    (args.out / "stats.md").write_text("\n".join(md) + "\n")
    print("\n".join(checks))
    print(f"wrote {args.out}/stats.json, stats.md")


if __name__ == "__main__":
    main()
