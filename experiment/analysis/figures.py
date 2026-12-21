"""Result figures: bar charts and quality/speed scatter plots with 95% CIs,
and the judge label distributions, from the output of results_tables.py.
Okabe-Ito colours, one marker per model. Run after results_tables.py:

    python3 analysis/figures.py <out dir>
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

OUT = Path(sys.argv[1])
import llm_bench.reporting.charts as C

D = json.loads((OUT / "figure_data.json").read_text())
CI = {(r[0], r[1], r[2]): r for r in D["ci"]}
# Okabe-Ito, grouped by family: Llama family = blue (dark / sky), Qwen family = vermillion / orange.
# Second member of each family is hatched in bar plots so the pairs stay apart in greyscale print.
ARMS = [("instruct_chat", "Llama-3-8B-Instruct", "#0072B2", "o"), ("openbiollm_chat", "OpenBioLLM-8B (chat)", "#56B4E9", "^"),
        ("qwen27b", "Qwen3.6-27B", "#D55E00", "s"), ("qwen35b_moe", "Qwen3.6-35B-A3B", "#E69F00", "D")]
HATCH = {"instruct_chat": "", "openbiollm_chat": "///", "qwen27b": "", "qwen35b_moe": "xxx"}
INK, MUTED, GRID = "#222222", "#555555", "#e6e6e6"
NAME = {"medqa": "MedQA", "medxpertqa": "MedXpertQA", "medcalcbench": "MedCalcBench", "medcasereasoning": "MedCaseReasoning",
        "multiclinsum": "MultiClinSum", "pubmedsum": "PubMedSum"}
FIG = OUT / "figures"
FIG.mkdir(exist_ok=True)


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbbbbb")
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def q(label, ds, measure):
    r = CI[(label, ds, measure)]
    return r[4], r[5], r[6]


# Bar and scatter figures use the framework's chart styling. Text sizes,
# line widths and marker sizes scale with the canvas width (K) relative to a
# 15 cm canvas, so text keeps its size when the figure is printed 15 cm wide.

ORIG_W = 15 / 2.54  # reference canvas width (in)
BAR_SIZE, TRADE_SIZE = (8.4, 3.6), (9.0, 6.8)
KB, KT = BAR_SIZE[0] / ORIG_W, TRADE_SIZE[0] / ORIG_W  # about 1.42 and 1.52


def style_scaled(ax, k, grid=False):
    C._style_axes(ax, grid=grid)
    ax.tick_params(labelsize=9 * k, width=0.8 * k, length=3.5 * k)
    for sp in ax.spines.values():
        sp.set_linewidth(0.8 * k)
    if grid:
        ax.grid(True, color=C.GRIDLINE, linewidth=0.6 * k)


def legend(fig, kind):
    if kind == "bar":
        k = KB
        h = [plt.Rectangle((0, 0), 1, 1, facecolor=c, hatch=HATCH[a] or None, edgecolor=C.PRIMARY_INK if HATCH[a] else "none",
                           linewidth=0.5 * k if HATCH[a] else 0) for a, _, c, _ in ARMS]
        y = -0.02
    else:
        k = KT
        h = [Line2D([0], [0], marker=m, color="none", markerfacecolor=c, markeredgecolor=C.SCATTER_EDGE, markersize=6.5 * k)
             for _, _, c, m in ARMS]
        y = -0.005
    fig.legend(h, [lab for _, lab, _, _ in ARMS], loc="lower center", ncol=4, bbox_to_anchor=(0.5, y), frameon=False, fontsize=8 * k)


def bars(panels, fname):
    k = KB
    plt.rcParams["hatch.linewidth"] = 0.5 * k
    fig, axes = plt.subplots(1, len(panels), figsize=BAR_SIZE, squeeze=False)
    fig.patch.set_facecolor(C.SURFACE)
    same_label = len({p[2] for p in panels}) == 1  # same measure in both panels: y label on the first panel only
    for i, (ax, (ds, measure, ylab)) in enumerate(zip(axes[0], panels)):
        style_scaled(ax, k)
        vals = [q(lab, ds, measure) for _, lab, _, _ in ARMS]
        for n, ((arm, _, c, _), (v, lo, hi)) in enumerate(zip(ARMS, vals)):
            ax.bar(n, v, width=0.6, color=c, zorder=3, hatch=HATCH[arm] or None,
                   edgecolor=C.PRIMARY_INK if HATCH[arm] else "none", linewidth=0.5 * k)
            ax.errorbar(n, v, yerr=[[v - lo], [hi - v]], fmt="none", ecolor=C.PRIMARY_INK, elinewidth=0.8 * k, capsize=2.5 * k,
                        capthick=0.8 * k, zorder=4)
            neg = v < 0
            # no label box under a negative bar, where it would cover the axis line
            ax.annotate(f"{v:.3f}", xy=(n, lo if neg else hi), xytext=(0, -3 * k if neg else 3 * k), textcoords="offset points",
                        ha="center", va="top" if neg else "bottom", fontsize=8 * k, color=C.PRIMARY_INK,
                        bbox=None if neg else C._LABEL_BBOX, zorder=5)
        ax.set_xticks(range(len(ARMS)))
        ax.set_xticklabels([])
        ax.tick_params(axis="x", length=0)
        C._set_categorical_xlim(ax, len(ARMS))
        # padded over the CI ends too, so the CI bars and labels fit
        ax.set_ylim(*C._padded_range([x for t in vals for x in t]))
        if min(v for v, _, _ in vals) < 0:
            ax.axhline(0, color=C.PRIMARY_INK, linewidth=1.2 * k, zorder=4)
        if i == 0 or not same_label:
            ax.set_ylabel(ylab, color=C.PRIMARY_INK, fontsize=10 * k)
        ax.set_title(NAME[ds], color=C.PRIMARY_INK, fontsize=10 * k)
    legend(fig, "bar")
    fig.tight_layout(rect=(0.0, 0.08, 1.0, 1.0))
    fig.savefig(FIG / fname, dpi=200, facecolor=C.SURFACE, bbox_inches="tight")
    plt.close(fig)


def tradeoff(rows, fname):
    k = KT
    fig, axes = plt.subplots(len(rows), 2, figsize=TRADE_SIZE, squeeze=False)
    fig.patch.set_facecolor(C.SURFACE)
    for i, (ds, measure, ylab) in enumerate(rows):
        for j, xkey in enumerate(("dec", "p99")):
            ax = axes[i][j]
            style_scaled(ax, k, grid=True)
            xs, ys = [], []
            for arm, lab, c, m in ARMS:
                y, ylo, yhi = q(lab, ds, measure)
                s = D["sys"][f"{arm}|{ds}"]
                scale = 1000.0 if xkey == "p99" else 1.0  # latency in seconds
                x, (_, xlo, xhi) = s[xkey] / scale, [v / scale for v in s[f"{xkey}_ci"]]
                ax.errorbar(x, y, xerr=[[x - xlo], [xhi - x]], yerr=[[y - ylo], [yhi - y]], fmt="none", ecolor=c,
                            elinewidth=0.8 * k, capsize=2 * k, capthick=0.8 * k, zorder=2)
                # small enough markers for the CI bars to show
                ax.scatter(x, y, s=40 * k * k, color=c, zorder=3, edgecolors=C.SCATTER_EDGE, linewidths=0.8 * k, marker=m)
                xs += [x, xlo, xhi]
                ys += [y, ylo, yhi]
            ax.set_xlim(*C._padded_data_range(xs))
            ax.set_ylim(*C._padded_data_range(ys))
            if j == 0:
                ax.set_ylabel(f"{NAME[ds]}\n{ylab}", color=C.PRIMARY_INK, fontsize=9 * k)
            if i == len(rows) - 1:
                ax.set_xlabel("Decoding throughput (tok/s)" if xkey == "dec" else "P99 E2E latency (s)", color=C.PRIMARY_INK,
                              fontsize=9 * k)
    legend(fig, "scatter")
    fig.tight_layout(rect=(0.0, 0.06, 1.0, 1.0))
    fig.savefig(FIG / fname, dpi=200, facecolor=C.SURFACE, bbox_inches="tight")
    plt.close(fig)


bars([("medqa", "accuracy (primary rule)", "Accuracy"), ("medxpertqa", "accuracy (primary rule)", "Accuracy")], "CDKRQuality.png")
bars([("medcalcbench", "within-range accuracy", "Within-range accuracy"),
      ("medcasereasoning", "BERTScore F1 (rescaled, final answer)", "BERTScore (F1, rescaled)")], "OECRQuality.png")
bars([("pubmedsum", "bertscore_f1", "BERTScore (F1, rescaled)"), ("multiclinsum", "bertscore_f1", "BERTScore (F1, rescaled)")],
     "SRCQualityBERTScore.png")
tradeoff([("medqa", "accuracy (primary rule)", "Accuracy"), ("medxpertqa", "accuracy (primary rule)", "Accuracy")], "CDKRTradeoff.png")
tradeoff([("medcalcbench", "within-range accuracy", "Within-range accuracy"),
          ("medcasereasoning", "judge Correct share (strict, all items)", "Judge Correct (strict)")], "OECRTradeoff.png")
tradeoff([("pubmedsum", "judge faithfulness Excellent share", "Judge Excellent (faithfulness)"),
          ("multiclinsum", "judge faithfulness Excellent share", "Judge Excellent (faithfulness)")], "SRCTradeoff.png")
# ---------------- judge label distributions (strict pass)
# One Okabe-Ito hue (bluish green #009E73, not used by any model) as a light-to-dark ordinal ramp;
# responses with no final answer (skipped, never sent to the judge) get a separate grey segment.
import csv

GREEN = {3: ["#80CEB9", "#009E73", "#00392A"], 4: ["#80CEB9", "#009E73", "#006B4E", "#00392A"]}
SKIP_C = "#D9D9D9"
ITEM = {"diagnosis_correctness": "Correctness", "reasoning_validity": "Reasoning validity", "coverage": "Coverage",
        "faithfulness": "Faithfulness"}


def judge_rows(csv_name):
    out = {}
    with open(OUT / csv_name) as fh:
        for r in csv.DictReader(fh):
            labs = [c for c in list(r.values())[7:] if c]
            out[(r["Arm"], r["Dataset"], r["Item"])] = (int(r["n"]), int(r["skipped: no answer"]), int(r["unrated"]),
                                                       [(c.split(": ")[0], int(c.split(": ")[1].split(" ")[0])) for c in labs])
    return out


def judge_fig(csv_name, ds, items, fname):
    J = judge_rows(csv_name)
    fig, axes = plt.subplots(len(items), 1, figsize=(8.6, 2.55 * len(items)), squeeze=False)
    for ax, item in zip(axes[:, 0], items):
        names = [lab for _, lab, _, _ in ARMS]
        for y, lab in enumerate(names):
            n, skip, unr, labs = J[(lab, ds, item)]
            den = n - unr  # unrated (judge gave no usable verdict) left out of the denominator
            cols = GREEN[len(labs)]
            segs = [(l, k, cols[i]) for i, (l, k) in enumerate(labs)] + [("No final answer", skip, SKIP_C)]
            left = 0.0
            for l, k, c in segs:
                w = k / den
                ax.barh(y, w, left=left, height=0.72, color=c, edgecolor="white", linewidth=0.8)
                if w >= 0.07:
                    dark = c in ("#006B4E", "#00392A", "#009E73")
                    ax.text(left + w / 2, y, f"{w:.0%}", ha="center", va="center", fontsize=8.5, color="white" if dark else INK)
                left += w
        ax.set_yticks(range(len(names)), names)
        ax.invert_yaxis()
        ax.set_xlim(0, 1)
        ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
        ax.set_title(ITEM[item], fontsize=11, color=INK)
        style(ax)
        ax.grid(False)
        ax.tick_params(axis="y", length=0, labelsize=9, labelcolor=INK)
        h = [plt.Rectangle((0, 0), 1, 1, color=c) for c in GREEN[len(labs)] + [SKIP_C]]
        ax.legend(h, [l for l, _ in labs] + ["No final answer"], loc="upper center", bbox_to_anchor=(0.5, -0.16),
                  ncol=len(h), frameon=False, fontsize=9)
    fig.tight_layout(h_pad=1.2)
    fig.savefig(FIG / fname, dpi=200)
    plt.close(fig)


import matplotlib.ticker

judge_fig("oecr_judge_strict.csv", "medcalcbench", ["diagnosis_correctness", "reasoning_validity"], "OECRJudgeMedCalcBench.png")
judge_fig("oecr_judge_strict.csv", "medcasereasoning", ["diagnosis_correctness", "reasoning_validity"], "OECRJudgeMedCaseReasoning.png")
judge_fig("src_judge_strict.csv", "multiclinsum", ["coverage", "faithfulness"], "SRCJudgeMultiClinSum.png")
judge_fig("src_judge_strict.csv", "pubmedsum", ["coverage", "faithfulness"], "SRCJudgePubMedSum.png")
print(sorted(p.name for p in FIG.iterdir()))
