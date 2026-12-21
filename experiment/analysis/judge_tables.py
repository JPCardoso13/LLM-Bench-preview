"""Judge-based appendix tables, from the stored judge verdicts:

1. SRC: share rated Excellent for faithfulness (the primary measure; it
   replaced the pre-specified token-F1) and coverage, with six-pair tests,
   Holm for faithfulness.
2. OECR lenient pass: judge Correct, six pairs, Holm within the pass.
3. Qwen MoE vs dense on the other judge measures, unadjusted.
4. Numbers quoted in the text checked against the stored outputs.
5. Labels stored on strict skipped_no_answer records.
6. MedCalcBench range check vs judge 2x2; OpenBioLLM PubMedSum faithfulness,
   cut-off vs complete summaries.

Exact McNemar, Wilson 95% CI, bootstrap 10,000 item resamples with seed
20261105, Holm over the six model pairs within a dataset. Tests run on the
sample IDs common to all four models; an ID unrated for any model is dropped
for every model. Every recomputed unadjusted p-value is checked against
stats.json; a mismatch stops the script. Run after stats.py,
results_tables.py and results_appendix.py:

    python3 analysis/judge_tables.py <out dir>
"""
from __future__ import annotations

import collections
import csv
import json
import sys
from pathlib import Path

import stat_tests as S
import stats as R

OUT = Path(sys.argv[1]).resolve()
STATS = json.loads((OUT.parent / "stats" / "stats.json").read_text())
FACTS = OUT
MAIN, PAIRS, LABEL = R.MAIN, R.PAIRS, {a: R.ARMS[a]["label"] for a in R.MAIN}
LABEL["openbiollm_chat"] = "OpenBioLLM-8B (chat)"
SYSTEM_PROMPT_OPENING = "you are a medical reasoning assistant"  # first words of the OECR system prompt
MD: list[str] = []
RES: dict = {}


def p_fmt(p: float) -> str:
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


def write_csv(name: str, header: list, rows: list) -> None:
    with (OUT / name).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def read_csv(path: Path) -> list[dict]:
    with path.open() as f:
        return list(csv.DictReader(f))


def stored_tests(key: str) -> dict:
    return {(t["x"], t["y"]): t for t in STATS["judge"][key]["tests"]}


def check_against_stored(fam: dict, key: str) -> None:
    st = stored_tests(key)
    for t in fam["tests"]:
        s = st[(t["x"], t["y"])]
        if (t["n"], t["x_only"], t["y_only"]) != (s["n"], s["x_only"], s["y_only"]) or abs(t["p"] - s["p"]) > 1e-12:
            raise SystemExit(f"mismatch with stored stats.json {key} {t['x']} vs {t['y']}: {t} vs {s}")


def pair_rows(ds: str, measure: str, fam: dict, holm: bool) -> list[list]:
    return [[ds, measure, f"{LABEL[t['x']]} vs {LABEL[t['y']]}", t["n"], t["rate_x"], t["rate_y"], t["rate_x"] - t["rate_y"],
             t["x_only"], t["y_only"], t["p"], t.get("p_holm", "") if holm else ""] for t in fam["tests"]]


PAIR_HDR = ["dataset", "measure", "pair (x vs y)", "n (common IDs)", "share x", "share y", "x − y", "x only", "y only",
            "p (exact McNemar, raw)", "p (Holm)"]


def md_pairs(rows: list[list], holm: bool) -> list[str]:
    out = ["| Pair (x vs y) | n | x | y | x − y (points) | x only | y only | p raw |" + (" p Holm |" if holm else ""),
           "|---|---|---|---|---|---|---|---|" + ("---|" if holm else "")]
    for r in rows:
        out.append(f"| {r[2]} | {r[3]} | {r[4]:.1%} | {r[5]:.1%} | {100 * r[6]:+.1f} | {r[7]} | {r[8]} | {p_fmt(r[9])} |"
                   + (f" {p_fmt(r[10])} |" if holm else ""))
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    judge = R.load_judge({"strict", "lenient"})
    lab = lambda v, a, ds, i, item: (judge[v][a][ds][i].get("scores") or {}).get(item)  # noqa: E731
    status = lambda v, a, ds, i: judge[v][a][ds][i]["judge_status"]  # noqa: E731
    common = {ds: sorted(set.intersection(*(set(judge["strict"][a][ds]) for a in MAIN)))
              for ds in ("medcalcbench", "medcasereasoning", "multiclinsum", "pubmedsum")}
    for ds, ids in common.items():
        if len(ids) != STATS["common_n"][ds]:
            raise SystemExit(f"common IDs {ds}: {len(ids)} vs stored {STATS['common_n'][ds]}")

    def unrated(v: str, ds: str) -> set:
        return {i for a in MAIN for i in judge[v][a][ds] if status(v, a, ds, i).startswith("unrated")}

    MD.extend(["# Judge-based tables (stored verdicts only)", "",
               "Exact McNemar; Wilson 95% CI; bootstrap 10,000 item resamples, seed 20261105, percentile 95% CI; "
               "Holm over the six model pairs within a dataset.", ""])

    # ================================================================ 1. SRC primary: faithfulness Excellent
    MD.extend(["## 1. SRC: judge faithfulness (primary) and coverage (secondary), strict pass", ""])
    share_rows, pair_csv = [], []
    for ds in ("pubmedsum", "multiclinsum"):
        for dim in ("faithfulness", "coverage"):
            # 1a: per model, all of that model's responses (Qwen PubMedSum 985); skipped = not Excellent; unrated left out
            for a in MAIN:
                ids_a = sorted(judge["strict"][a][ds])
                rated_or_skipped = [i for i in ids_a if not status("strict", a, ds, i).startswith("unrated")]
                x = [lab("strict", a, ds, i, dim) == "Excellent" for i in rated_or_skipped]
                k, n = sum(x), len(x)
                wl, wh = S.wilson(k, n)
                _, bl, bh = S.bootstrap_mean_ci([float(v) for v in x], S.bootstrap_indices(n))
                skipped = sum(status("strict", a, ds, i) == "skipped_no_answer" for i in ids_a)
                share_rows.append([ds, dim, LABEL[a], len(ids_a), skipped, len(ids_a) - n, n, k, k / n, wl, wh, bl, bh])
            # 1b / 1c: six pairs on the common IDs
            excl = unrated("strict", ds)
            ids = [i for i in common[ds] if i not in excl]
            vals = {a: {i: lab("strict", a, ds, i, dim) == "Excellent" for i in common[ds]} for a in MAIN}
            fam = R.binary_family(ds, ids, vals, MAIN, PAIRS, adjust=(dim == "faithfulness"))
            check_against_stored(fam, f"strict:{ds}:{dim}_excellent_mcnemar")
            RES[f"src:{ds}:{dim}_excellent"] = {**fam, "excluded_unrated": sorted(excl)}
            pair_csv += pair_rows(ds, f"{dim} Excellent ({'primary, Holm' if dim == 'faithfulness' else 'secondary, unadjusted'})",
                                  fam, dim == "faithfulness")
    write_csv("src_excellent_share.csv", ["dataset", "dimension", "model", "responses", "no summary (skipped, counted not Excellent)",
                                             "unrated (left out)", "n", "Excellent", "share", "Wilson low", "Wilson high",
                                             "bootstrap low", "bootstrap high"], share_rows)
    write_csv("src_excellent_pairs.csv", PAIR_HDR, pair_csv)
    MD.extend(["### 1a. Share rated Excellent, per model (all of the model's responses)", "",
               "Responses without a summary were not sent to the judge and count as not Excellent. The one unrated response "
               "(Llama-3-8B-Instruct MultiClinSum, judge output hit the length limit twice) is left out of that model's n. "
               "Wilson 95% CI; the bootstrap percentile CI used in the figures is in the CSV.", "",
               "| Dataset | Dimension | Model | n | no summary | Excellent | share | Wilson 95% CI |", "|---|---|---|---|---|---|---|---|"])
    MD.extend(f"| {r[0]} | {r[1]} | {r[2]} | {r[6]} | {r[4]} | {r[7]} | {r[8]:.1%} | {r[9]:.1%} – {r[10]:.1%} |" for r in share_rows)
    for ds in ("pubmedsum", "multiclinsum"):
        for dim in ("faithfulness", "coverage"):
            fam = RES[f"src:{ds}:{dim}_excellent"]
            n = fam["tests"][0]["n"]
            MD.extend(["", f"### 1{'b' if dim == 'faithfulness' else 'c'}. {ds}: {dim} Excellent vs not, six pairs "
                           f"({'primary; Holm over the six pairs' if dim == 'faithfulness' else 'secondary; unadjusted'}), n = {n}", "",
                       f"_Common IDs to all four models ({len(common[ds])}); unrated dropped for every model: "
                       f"{fam['excluded_unrated'] or 'none'}._", ""])
            MD.extend(md_pairs([r for r in pair_csv if r[0] == ds and r[1].startswith(dim)], dim == "faithfulness"))
    MD.append("")

    # ================================================================ 2. Lenient Correct
    MD.extend(["## 2. OECR lenient pass: judge Correct, six pairs, Holm within the lenient pass", ""])
    len_csv, rate_rows = [], []
    for ds in ("medcalcbench", "medcasereasoning"):
        excl = unrated("lenient", ds)
        ids = [i for i in common[ds] if i not in excl]
        vals = {a: {i: lab("lenient", a, ds, i, "diagnosis_correctness") == "Correct" for i in common[ds]} for a in MAIN}
        fam = R.binary_family(ds, ids, vals, MAIN, PAIRS, adjust=True)
        check_against_stored(fam, f"lenient:{ds}:correct_mcnemar")
        RES[f"lenient:{ds}:correct"] = {**fam, "excluded_unrated": sorted(excl)}
        rows = pair_rows(ds, "judge Correct (lenient)", fam, True)
        len_csv += rows
        MD.extend([f"### {ds}, n = {len(ids)} (unrated dropped for every model: {sorted(excl) or 'none'})", ""] + md_pairs(rows, True) + [""])
        for a in MAIN:
            for v in ("strict", "lenient"):
                k_all = sum(lab(v, a, ds, i, "diagnosis_correctness") == "Correct" for i in judge[v][a][ds])
                k_ids = sum(vals[a][i] for i in ids) if v == "lenient" else sum(lab(v, a, ds, i, "diagnosis_correctness") == "Correct" for i in ids)
                rate_rows.append([ds, LABEL[a], v, k_all, len(judge[v][a][ds]), k_all / len(judge[v][a][ds]), k_ids, len(ids), k_ids / len(ids)])
    write_csv("lenient_correct_pairs.csv", PAIR_HDR, len_csv)
    write_csv("correct_strict_lenient_rates.csv", ["dataset", "model", "pass", "Correct (all responses)", "n (all)", "share (all)",
                                                      "Correct (test IDs)", "n (test IDs)", "share (test IDs)"], rate_rows)
    MD.extend(["### 2b. Strict and lenient Correct shares", "", "| Dataset | Model | Pass | Correct / all | share | Correct / test IDs | share |",
               "|---|---|---|---|---|---|---|"])
    MD.extend(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} / {r[4]} | {r[5]:.1%} | {r[6]} / {r[7]} | {r[8]:.1%} |" for r in rate_rows)
    MD.append("")

    # ================================================================ 3. MoE vs dense, unadjusted
    MD.extend(["## 3. Qwen3.6-35B-A3B (MoE) vs Qwen3.6-27B (dense), other judge measures, strict, unadjusted", "",
               "Binary outcome: the top rating vs the rest (reasoning validity: Excellent vs Good/Fair/Poor; correctness: Correct vs "
               "Partially Correct/Incorrect). Skipped responses count as not top. The stored pre-specified test for reasoning validity "
               "(paired bootstrap of the 0-3 mean) is shown for reference.", "",
               "| Dataset | Measure | n | MoE | dense | MoE − dense (points) | MoE only | dense only | p (exact McNemar) | stored: mean-score bootstrap p |",
               "|---|---|---|---|---|---|---|---|---|---|"])
    moe_rows = []
    for ds, item, top in (("medcasereasoning", "reasoning_validity", "Excellent"), ("medcalcbench", "reasoning_validity", "Excellent"),
                          ("medcalcbench", "diagnosis_correctness", "Correct")):
        excl = unrated("strict", ds)
        ids = [i for i in common[ds] if i not in excl]
        vals = {a: {i: lab("strict", a, ds, i, item) == top for i in ids} for a in ("qwen35b_moe", "qwen27b")}
        fam = R.binary_family(ds, ids, vals, ["qwen35b_moe", "qwen27b"], [("qwen35b_moe", "qwen27b")], adjust=False)
        t = fam["tests"][0]
        if item == "diagnosis_correctness":
            s = stored_tests(f"strict:{ds}:correct_mcnemar")[("qwen27b", "qwen35b_moe")]
            if (s["x_only"], s["y_only"]) != (t["y_only"], t["x_only"]) or abs(s["p"] - t["p"]) > 1e-12:
                raise SystemExit("MoE vs dense correctness: mismatch with stored stats.json")
            ref = "(same test stored in stats.json)"
        else:
            s = stored_tests(f"strict:{ds}:reasoning_validity_mean")[("qwen27b", "qwen35b_moe")]
            ref = f"{p_fmt(s['p'])} (dense − MoE mean {s['diff']:+.3f})"
        moe_rows.append([ds, f"{item} {top} vs rest", t["n"], t["rate_x"], t["rate_y"], t["rate_x"] - t["rate_y"], t["x_only"], t["y_only"], t["p"], ref])
        MD.append(f"| {ds} | {item} {top} vs rest | {t['n']} | {t['rate_x']:.1%} | {t['rate_y']:.1%} | {100 * (t['rate_x'] - t['rate_y']):+.1f} | "
                  f"{t['x_only']} | {t['y_only']} | {p_fmt(t['p'])} | {ref} |")
    write_csv("moe_vs_dense_unadjusted.csv", ["dataset", "measure", "n", "MoE share", "dense share", "MoE − dense", "MoE only",
                                                "dense only", "p (exact McNemar)", "stored reference"], moe_rows)
    RES["moe_vs_dense"] = moe_rows
    MD.append("")

    # ================================================================ 4. checks of quoted numbers
    data, raw, _ = R.load_arm("openbiollm_chat", R.load_yaml("configs/metrics/cognitive.mcq.yaml")["extraction"]["answer_patterns"],
                              {"oecr": R.load_yaml("configs/metrics/cognitive.generative.yaml"),
                               "src": R.load_yaml("configs/metrics/cognitive.generative.summarization.yaml")})
    kap = {(r["Arm"], r["scope"]): r for r in read_csv(FACTS / "mcb_kappa.csv")}
    j1d = {(r["Arm"], r["Dataset"], r["Item"]): r for r in read_csv(FACTS / "src_judge_strict.csv")}
    cut = {(r["Arm"], r["group"]): r for r in read_csv(FACTS / "pubmedsum_cutoff.csv")}
    a2 = {(r["Arm"], r["group"]): r for r in read_csv(FACTS / "pubmedsum_cutoff_bertscore.csv")}
    a1 = {(r["Dataset"], r["Pair (x − y)"], r["IDs"]): r for r in read_csv(FACTS / "src_bertscore_pairs.csv")}
    echo = set(json.loads((FACTS / "results.json").read_text())["echo_items"]["openbiollm_chat:medcalcbench"])
    checks: list[list] = []

    def chk(claim: str, found: str, ok: bool, source: str) -> None:
        checks.append([claim, found, "yes" if ok else "NO", source])

    kf = lambda arm, sc="rated only": float(kap[(arm, sc)]["kappa"])  # noqa: E731
    src_k = "mcb_kappa.csv (rated only)"
    chk("Kappa Qwen 27B 0.91", f"{kf('Qwen3.6-27B'):.4f} (all items {kf('Qwen3.6-27B', 'all items'):.4f})", round(kf("Qwen3.6-27B"), 2) == 0.91, src_k)
    chk("Kappa MoE 0.92", f"{kf('Qwen3.6-35B-A3B'):.4f}", round(kf("Qwen3.6-35B-A3B"), 2) == 0.92, src_k)
    chk("Kappa Llama 0.66", f"{kf('Llama-3-8B-Instruct'):.4f}", round(kf("Llama-3-8B-Instruct"), 2) == 0.66, src_k)
    chk("Kappa OBL 0.25", f"{kf('OpenBioLLM-8B (chat)'):.4f}", round(kf("OpenBioLLM-8B (chat)"), 2) == 0.25, src_k)
    ds = "medcalcbench"
    rated = [i for i in sorted(raw[ds]) if status("strict", "openbiollm_chat", ds, i) == "rated"]
    copies = {ds2: {i for i in raw[ds2] if SYSTEM_PROMPT_OPENING in raw[ds2][i]["response"].lower()} for ds2 in ("medcalcbench", "medcasereasoning")}
    keep = [i for i in rated if i not in copies[ds]]
    xj = [lab("strict", "openbiollm_chat", ds, i, "diagnosis_correctness") == "Correct" for i in keep]
    yr = [bool(data[ds][i]["within_range"]) for i in keep]
    k_wo = S.cohen_kappa(xj, yr)
    chk("Kappa OBL 0.71 without the system-prompt copies", f"{k_wo:.4f} (n = {len(keep)})", round(k_wo, 2) == 0.71,
        "recomputed (not stored before): rated responses minus the copies")
    dis = {a: 1 - float(kap[(a, "rated only")]["agreement"]) for a in ("Qwen3.6-27B", "Qwen3.6-35B-A3B")}
    chk("Qwen models: judge and range check disagree on fewer than 3% of responses",
        ", ".join(f"{a} {v:.1%}" for a, v in dis.items()) + " (rated responses)", all(v < 0.03 for v in dis.values()), src_k)
    r = kap[("Llama-3-8B-Instruct", "rated only")]
    chk("Range check accepts 66 Llama answers the judge does not rate Correct; judge accepts none the range check rejects",
        f"range only {r['range only']}, judge only {r['judge only']}", r["range only"] == "66" and r["judge only"] == "0", src_k)
    n_lab = {ds2: sum(status("strict", "openbiollm_chat", ds2, i) == "rated" for i in raw[ds2]) for ds2 in copies}
    cp_lab = {ds2: sum(status("strict", "openbiollm_chat", ds2, i) == "rated" for i in copies[ds2]) for ds2 in copies}
    chk("OBL: 58 of 158 labelled MedCalcBench responses copy the system prompt", f"{cp_lab['medcalcbench']} of {n_lab['medcalcbench']}",
        (cp_lab["medcalcbench"], n_lab["medcalcbench"]) == (58, 158), "recomputed: response contains the system prompt's opening words")
    chk("OBL: 3 of 29 on MedCaseReasoning", f"{cp_lab['medcasereasoning']} of {n_lab['medcasereasoning']}",
        (cp_lab["medcasereasoning"], n_lab["medcasereasoning"]) == (3, 29), "recomputed, same rule")
    cc = [i for i in copies[ds] if lab("strict", "openbiollm_chat", ds, i, "diagnosis_correctness") == "Correct"]
    cc_in = sum(bool(data[ds][i]["within_range"]) for i in cc)
    chk("Strict judge rated 16 of the copies Correct (none in range)", f"{len(cc)} Correct, {cc_in} within range",
        (len(cc), cc_in) == (16, 0), "recomputed")
    sc_all = sum(lab("strict", "openbiollm_chat", ds, i, "diagnosis_correctness") == "Correct" for i in raw[ds])
    sc_wo = sum(lab("strict", "openbiollm_chat", ds, i, "diagnosis_correctness") == "Correct" for i in raw[ds] if i not in copies[ds])
    chk("Strict Correct 20 -> 4 without the copies", f"{sc_all} -> {sc_wo}", (sc_all, sc_wo) == (20, 4), "recomputed")
    lc = {i for i in raw[ds] if lab("lenient", "openbiollm_chat", ds, i, "diagnosis_correctness") == "Correct"}
    lc_wo = lc - set(cc) - echo
    chk("Lenient Correct 93 -> 76 without those 16 and one few-shot echo",
        f"{len(lc)} -> {len(lc_wo)} (echo items rated Correct: {sorted(lc & echo)})", (len(lc), len(lc_wo), len(lc & echo)) == (93, 76, 1),
        "recomputed; echo items from results.json")
    chk("PubMedSum documents 923 common / 985 Qwen", f"{len(common['pubmedsum'])} common; Qwen {len(judge['strict']['qwen27b']['pubmedsum'])}",
        len(common["pubmedsum"]) == 923 and len(judge["strict"]["qwen27b"]["pubmedsum"]) == 985, "judge records / stats.json common_n")
    for arm, d_, want in (("Qwen3.6-27B", "pubmedsum", 42), ("Qwen3.6-27B", "multiclinsum", 73), ("Qwen3.6-35B-A3B", "pubmedsum", 3),
                          ("Qwen3.6-35B-A3B", "multiclinsum", 3)):
        got = int(j1d[(arm, d_, "faithfulness")]["skipped: no answer"])
        chk(f"No summary: {arm} {d_} {want}", str(got), got == want, "src_judge_strict.csv")
    c = cut[("OpenBioLLM-8B (chat)", "cut off (budget reached)")]
    chk("OBL PubMedSum 13.5% cut off at the 512-token budget", f"{c['n']} of 923 = {float(c['share']):.1%}", round(float(c["share"]), 3) == 0.135,
        "pubmedsum_cutoff.csv")
    bc, bk = float(a2[("OpenBioLLM-8B (chat)", "cut off (budget reached)")]["BERTScore F1"]), float(a2[("OpenBioLLM-8B (chat)", "complete")]["BERTScore F1"])
    chk("Mean BERTScore cut-off -0.055 vs complete 0.031 (scale: raw rescaled F1, not x100)", f"{bc:.4f} vs {bk:.4f}; raw scale",
        (round(bc, 3), round(bk, 3)) == (-0.055, 0.031), "pubmedsum_cutoff_bertscore.csv")
    rs = sum(int(cut[("OpenBioLLM-8B (chat)", g)]["restates the instruction (verbatim or paraphrase)"]) for g in ("cut off (budget reached)", "complete"))
    vb = sum(int(cut[("OpenBioLLM-8B (chat)", g)]["copies the instruction verbatim"]) for g in ("cut off (budget reached)", "complete"))
    chk("57 of 923 restate the instruction (27 verbatim)", f"{rs} restate, {vb} verbatim", (rs, vb) == (57, 27), "pubmedsum_cutoff.csv")
    q = a1[("pubmedsum", "Qwen3.6-27B − Qwen3.6-35B-A3B", "common to all four")]
    chk("Qwen pair PubMedSum BERTScore p = 0.07 (common IDs)", f"p raw {float(q['p (raw)']):.4f}, Holm {float(q['p (Holm)']):.4f}",
        round(float(q["p (raw)"]), 2) == 0.07, "src_bertscore_pairs.csv")
    t = {(x["x"], x["y"]): x for x in STATS["primary"]["medxpertqa"]["tests"]}[("qwen27b", "qwen35b_moe")]
    chk("MedXpertQA MoE vs dense: 2.0 points, Holm p = 0.039",
        f"dense {t['rate_x']:.4f} vs MoE {t['rate_y']:.4f} = {100 * (t['rate_x'] - t['rate_y']):.1f} points (dense higher); p Holm {t['p_holm']:.4f}",
        round(100 * (t["rate_x"] - t["rate_y"]), 1) == 2.0 and round(t["p_holm"], 3) == 0.039, "stats.json primary.medxpertqa")
    t = {(x["x"], x["y"]): x for x in STATS["primary"]["medcasereasoning"]["tests"]}[("qwen27b", "qwen35b_moe")]
    chk("MedCaseReasoning judge Correct (strict) MoE vs dense, Holm p < 0.001",
        f"dense {t['rate_x']:.4f} vs MoE {t['rate_y']:.4f}; p Holm {t['p_holm']:.2e}", t["p_holm"] < 1e-3, "stats.json primary.medcasereasoning")
    # 2b claims
    rr = {(x[0], x[1], x[2]): x for x in rate_rows}
    o = lambda d_, v: rr[(d_, "OpenBioLLM-8B (chat)", v)]  # noqa: E731
    chk("OBL MedCalcBench Correct 1.8% (strict) -> 8.5% (lenient)", f"{o('medcalcbench', 'strict')[5]:.1%} -> {o('medcalcbench', 'lenient')[5]:.1%} (of 1100)",
        (round(o("medcalcbench", "strict")[5], 3), round(o("medcalcbench", "lenient")[5], 3)) == (0.018, 0.085), "recomputed from verdicts")
    chk("OBL MedCaseReasoning Correct 0.1% -> 15.1%", f"{o('medcasereasoning', 'strict')[5]:.1%} -> {o('medcasereasoning', 'lenient')[5]:.1%} (of 897; "
        f"{o('medcasereasoning', 'lenient')[8]:.2%} of the 896 test IDs)",
        (round(o("medcasereasoning", "strict")[5], 3), round(o("medcasereasoning", "lenient")[5], 3)) == (0.001, 0.151), "recomputed from verdicts")
    ll = lambda d_, v: rr[(d_, "Llama-3-8B-Instruct", v)][5]  # noqa: E731
    chk("Llama 6.8% (MedCalcBench) and 16.9% (MedCaseReasoning), unchanged by the lenient pass",
        f"{ll('medcalcbench', 'strict'):.1%}/{ll('medcalcbench', 'lenient'):.1%}; {ll('medcasereasoning', 'strict'):.1%}/{ll('medcasereasoning', 'lenient'):.1%}",
        ll("medcalcbench", "strict") == ll("medcalcbench", "lenient") and ll("medcasereasoning", "strict") == ll("medcasereasoning", "lenient")
        and (round(ll("medcalcbench", "strict"), 3), round(ll("medcasereasoning", "strict"), 3)) == (0.068, 0.169), "recomputed from verdicts")
    for d_, want in (("medcalcbench", 0.16), ("medcasereasoning", 0.17)):
        t = {(x["x"], x["y"]): x for x in RES[f"lenient:{d_}:correct"]["tests"]}[("instruct_chat", "openbiollm_chat")]
        chk(f"Lenient OBL vs Llama {d_}: unadjusted p = {want}", f"p raw {t['p']:.4f}, Holm {t['p_holm']:.4f} (n {t['n']})",
            round(t["p"], 2) == want, "section 2 (matches stored stats.json lenient correct_mcnemar)")
    write_csv("text_checks.csv", ["claim", "value found", "match", "source"], checks)
    MD.extend(["## 4. Numbers quoted in the text vs the stored results", "", "| Claim | Value found | Match | Source |", "|---|---|---|---|"])
    MD.extend(f"| {c[0]} | {c[1]} | {c[2]} | {c[3]} |" for c in checks)
    MD.append("")

    # ================================================================ 5c. skipped records
    sk = collections.Counter()
    for a in MAIN:
        for d_ in common:
            for i, rec in judge["strict"][a][d_].items():
                if rec["judge_status"] == "skipped_no_answer":
                    s_ = rec.get("scores") or {}
                    sk[(d_, tuple(sorted((k2, v2) for k2, v2 in s_.items() if v2 is not None)))] += 1
    MD.extend(["## 5c. Strict skipped_no_answer records: stored labels", "", "| Dataset | stored labels | records |", "|---|---|---|"])
    MD.extend(f"| {d_} | {dict(l_)} | {n_} |" for (d_, l_), n_ in sorted(sk.items()))
    RES["skipped_labels"] = {f"{d_}|{dict(l_)}": n_ for (d_, l_), n_ in sk.items()}
    MD.append("")

    # ================================================================ 6. appendix data
    rows6 = []
    for a in MAIN:
        r_ = kap[(LABEL[a], "all items")]
        rows6.append([LABEL[a], "all items", r_["n"], r_["both"], r_["range only"], r_["judge only"], r_["neither"]])
        r_ = kap[(LABEL[a], "rated only")]
        rows6.append([LABEL[a], "rated only", r_["n"], r_["both"], r_["range only"], r_["judge only"], r_["neither"]])
    write_csv("mcb_range_vs_judge.csv", ["model", "scope", "n", "in range & judge Correct", "in range & not Correct",
                                                "out of range & judge Correct", "out of range & not Correct"], rows6)
    MD.extend(["## 6a. MedCalcBench: range check vs judge Correct (strict), 2x2 per model", "",
               "Source: mcb_kappa.csv. 'All items' counts skipped responses as out of range and not Correct.", "",
               "| Model | scope | n | in range, Correct | in range, not Correct | out of range, Correct | out of range, not Correct |",
               "|---|---|---|---|---|---|---|"])
    MD.extend(f"| {' | '.join(map(str, r_))} |" for r_ in rows6)
    rows6b = [[g, cut[("OpenBioLLM-8B (chat)", g)]["n"], round(float(cut[("OpenBioLLM-8B (chat)", g)]["n"]) *
                                                                   float(cut[("OpenBioLLM-8B (chat)", g)]["faithfulness Excellent share"])),
               float(cut[("OpenBioLLM-8B (chat)", g)]["faithfulness Excellent share"]), float(cut[("OpenBioLLM-8B (chat)", g)]["CI low"]),
               float(cut[("OpenBioLLM-8B (chat)", g)]["CI high"])] for g in ("cut off (budget reached)", "complete")]
    # recompute the Excellent counts from the verdicts as a check
    for row in rows6b:
        k_ = sum(lab("strict", "openbiollm_chat", "pubmedsum", i, "faithfulness") == "Excellent"
                 for i in raw["pubmedsum"] if (raw["pubmedsum"][i]["backend_metrics"].get("finish_reason") == "length") == row[0].startswith("cut"))
        row.append(k_)
    write_csv("obl_pubmedsum_faithfulness_cutoff.csv", ["group", "n", "Excellent", "share", "bootstrap CI low", "bootstrap CI high",
                                                           "Excellent recomputed (finish_reason)"], rows6b)
    MD.extend(["", "## 6b. OpenBioLLM-8B (chat), PubMedSum: faithfulness Excellent, cut-off vs complete summaries", "",
               "Source: pubmedsum_cutoff.csv (CI = bootstrap percentile).", "",
               "| Group | n | Excellent | share | 95% CI | recomputed |", "|---|---|---|---|---|---|"])
    MD.extend(f"| {r_[0]} | {r_[1]} | {r_[2]} | {r_[3]:.1%} | {r_[4]:.1%} – {r_[5]:.1%} | {r_[6]} |" for r_ in rows6b)
    MD.append("")
    (OUT / "judge_tables.md").write_text("\n".join(MD) + "\n")
    (OUT / "judge_tables.json").write_text(json.dumps({"checks": checks, **RES}, indent=1, default=list) + "\n")
    print(f"wrote {OUT}; checks failing: {[c[0] for c in checks if c[2] != 'yes']}")


if __name__ == "__main__":
    main()
