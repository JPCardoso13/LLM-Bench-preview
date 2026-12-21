"""Qwen responses that hit the completion budget (finish_reason=length).

a) Per model and dataset: cut off inside the reasoning (no </think>) or
   after it.
b) Repetition loops in the reasoning-truncated responses, two detectors on
   the tail of the response:
   - period cycle: some period p in 1..200 characters for which the last
     1,000 characters equal themselves shifted by p in >= 95% of positions
     and the cycle repeats >= 5 times;
   - zlib ratio: compressed/raw size of the last 2,000 characters < 0.20.
     Ordinary English reasoning compresses to about 0.35-0.5; text built
     from a repeated block compresses far below that. The ratio of the
     non-truncated responses' tails is given as the reference.
   Up to 10 IDs with and 10 without a loop, with the last 300 characters.
c) Overlap of truncated IDs between the two Qwen models; MCQ accuracy on
   truncated vs non-truncated items.
d) Completion tokens of non-truncated responses against the budget.

    python3 analysis/truncation.py <out dir>
"""
from __future__ import annotations

import random
import statistics
import sys
import zlib
from pathlib import Path

import yaml

from final_runs import DATASETS, FINAL, LABEL, md_table, rows, write_csv
from llm_bench.metrics.answer_extraction import extract_mcq_answer_letter

MCQ = yaml.safe_load(Path("configs/metrics/cognitive.mcq.yaml").read_text())["extraction"]["answer_patterns"]
Q = ["qwen27b", "qwen35b_moe"]


def cycle(tail: str) -> int | None:
    t = tail[-1000:]
    n = len(t)
    for p in range(1, 201):
        if n // p < 5:
            break
        same = sum(t[i] == t[i - p] for i in range(p, n))
        if same >= 0.95 * (n - p):
            return p
    return None


def zratio(s: str) -> float:
    b = s[-2000:].encode()
    return len(zlib.compress(b, 9)) / max(len(b), 1)


def pct(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))]


def main() -> None:
    out = Path(sys.argv[1])
    hdr_a = ["Model", "Dataset", "Run", "n", "budget", "truncated", "inside reasoning", "after </think>"]
    hdr_b = ["Model", "Dataset", "reasoning-truncated", "loop (cycle)", "loop (zlib<0.20)", "loop (either)", "no loop",
             "zlib ratio of non-truncated tails: median (p5)"]
    hdr_d = ["Model", "Dataset", "budget", "non-truncated n", "completion tokens median", "p90", "p99", "max", "p99 / budget"]
    ta, tb, td, tc, ex = [], [], [], [], []
    trunc = {}
    for arm in Q:
        for ds in DATASETS:
            rs = rows(arm, ds)
            budget = rs[0]["backend_metrics"]["max_tokens_configured"]
            tr = [r for r in rs if r["backend_metrics"].get("finish_reason") == "length"]
            inside = [r for r in tr if "</think>" not in r["response"]]
            trunc[(arm, ds)] = {r["sample_id"] for r in tr}
            ta.append([LABEL[arm], ds, FINAL[(arm, ds)], len(rs), budget, len(tr), len(inside), len(tr) - len(inside)])
            loops, noloops = [], []
            nc = nz = 0
            for r in inside:
                c, z = cycle(r["response"]), zratio(r["response"])
                nc += c is not None
                nz += z < 0.20
                (loops if (c is not None or z < 0.20) else noloops).append((r["sample_id"], c, round(z, 3), r["response"][-300:]))
            ref = [zratio(r["response"]) for r in rs if r["backend_metrics"].get("finish_reason") == "stop" and len(r["response"]) >= 2000]
            tb.append([LABEL[arm], ds, len(inside), nc, nz, len(loops), len(noloops),
                       f"{statistics.median(ref):.3f} ({pct(ref, .05):.3f})" if ref else "-"])
            rng = random.Random(20261118)
            for grp, lst in (("loop", loops), ("no loop", noloops)):
                for sid, c, z, tail in rng.sample(lst, min(10, len(lst))):
                    ex.append([LABEL[arm], ds, grp, sid, c, z, tail.replace("\n", "\\n")])
            ok = [r["output_tokens"] for r in rs if r["backend_metrics"].get("finish_reason") == "stop"]
            td.append([LABEL[arm], ds, budget, len(ok), statistics.median(ok), pct(ok, .9), pct(ok, .99), max(ok), pct(ok, .99) / budget])
    # c) overlap and accuracy
    hdr_c = ["Dataset", "27B truncated", "35B truncated", "both", "Jaccard",
             "27B acc on its non-truncated items", "27B acc overall", "35B acc on 27B-truncated items", "35B acc overall"]
    for ds in DATASETS:
        a, b = trunc[("qwen27b", ds)], trunc[("qwen35b_moe", ds)]
        row = [ds, len(a), len(b), len(a & b), len(a & b) / max(len(a | b), 1)]
        if ds in ("medqa", "medxpertqa"):
            def correct(arm):
                out = {}
                for r in rows(arm, ds):
                    cut = r["backend_metrics"].get("finish_reason") == "length" and "</think>" not in r["response"]
                    pred = None if cut else extract_mcq_answer_letter(r["response"], MCQ)["letter"]
                    out[r["sample_id"]] = pred == str(r["ref_fields"]["answer_idx"]).strip().upper()
                return out
            c27, c35 = correct("qwen27b"), correct("qwen35b_moe")
            non = [i for i in c27 if i not in a]
            row += [sum(c27[i] for i in non) / len(non), sum(c27.values()) / len(c27),
                    sum(c35[i] for i in a) / max(len(a), 1), sum(c35.values()) / len(c35)]
        else:
            row += ["-"] * 4
        tc.append(row)
    write_csv(out / "truncated_responses.csv", hdr_a, ta)
    write_csv(out / "truncation_loops.csv", hdr_b, tb)
    write_csv(out / "truncation_loop_examples.csv", ["Model", "Dataset", "group", "sample_id", "cycle period", "zlib ratio", "last 300 chars"], ex)
    write_csv(out / "truncation_overlap.csv", hdr_c, tc)
    write_csv(out / "completion_lengths.csv", hdr_d, td)
    md = ["### a. Truncated responses (finish_reason=length)", "", md_table(hdr_a, ta), "",
          "### b. Repetition loops in reasoning-truncated responses", "", md_table(hdr_b, tb), "",
          "Examples (10 per group where available, last 300 characters): truncation_loop_examples.csv", "",
          "### c. Overlap between the two Qwen models; accuracy", "", md_table(hdr_c, tc), "",
          "### d. Completion tokens of non-truncated responses (reasoning + answer)", "", md_table(hdr_d, td), ""]
    (out / "truncation.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
