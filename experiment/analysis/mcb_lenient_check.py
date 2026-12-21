"""MedCalcBench lenient pass, OpenBioLLM-8B (chat). For every response the
lenient judge rated Correct, check by script whether any number in the
response lies within the item's lower and upper limits (dates: whether the
reference date appears in the response).

    python3 analysis/mcb_lenient_check.py <out dir>
"""
from __future__ import annotations

import csv
import json
import random
import re
import sys
from pathlib import Path

OUT = Path(sys.argv[1]).resolve()
import stats as R
from llm_bench.judge import protocol as JP

NUM = re.compile(r"-?\d+(?:\.\d+)?")
DATE = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b")
WEEKS = re.compile(r"(\d+)\s*weeks?\W{0,6}(\d+)\s*days?", re.I)  # gestational age, e.g. "('14 weeks', '1 days')"
ARM, DS, SEED = "openbiollm_chat", "medcalcbench", 20261105


def check(resp: str, ref: dict) -> dict:
    lo, hi = ref["lower_limit"], ref["upper_limit"]
    if ref["output_type"] == "date" and WEEKS.search(str(lo)):
        want = tuple(int(x) for x in WEEKS.search(str(lo)).groups())
        found = [m.group(0) for m in WEEKS.finditer(resp)]
        hits = [f for f in found if tuple(int(x) for x in WEEKS.search(f).groups()) == want]
    elif ref["output_type"] == "date":
        want = tuple(int(x) for x in DATE.match(str(lo).strip()).groups())
        found = [m.group(0) for m in DATE.finditer(resp)]
        hits = [f for f in found if tuple(int(x) for x in DATE.match(f).groups()) == want]
    else:
        found = NUM.findall(resp)
        hits = [f for f in found if float(lo) <= float(f) <= float(hi)]
    last = found[-1] if found else None
    last_ok = last in hits if last is not None else False
    return {"found": found, "match": hits[0] if hits else None, "ok": bool(hits), "last": last, "last_ok": last_ok}


def main() -> None:
    raw = R.raw_rows(f"{R.OUT}/176460", "oecr", R.ARMS[ARM]["model"])[DS]
    raw = {r["sample_id"]: r for r in raw}
    judge, _ = R.load_records(R.JUDGE_RECORDS)
    strict, lenient = judge["strict"][ARM][DS], judge["lenient"][ARM][DS]
    correct = sorted(i for i, r in lenient.items() if (r.get("scores") or {}).get("diagnosis_correctness") == "Correct")
    rows = []
    for sid in correct:
        r, lr = raw[sid], lenient[sid]
        c = check(r["response"], r["ref_fields"])
        echo = lr.get("input_reason") == "lenient_whole_response" and any(s in r["response"] for s in JP.fewshot_snippets("oecr", r["prompt"]))
        rows.append({"sample_id": sid, "output_type": r["ref_fields"]["output_type"], "reference": r["ref_fields"]["answer"],
                     "lower_limit": r["ref_fields"]["lower_limit"], "upper_limit": r["ref_fields"]["upper_limit"],
                     "judge_input": "whole response (no label)" if lr.get("input_reason") == "lenient_whole_response" else "extracted answer (as strict)",
                     "strict_label": (strict[sid].get("scores") or {}).get("diagnosis_correctness") if strict[sid]["judge_status"] == "rated" else "skipped_no_answer",
                     "numbers_found": " ".join(c["found"]), "matched_number": c["match"] or "", "match": c["ok"],
                     "last_number": c["last"] or "", "last_number_in_range": c["last_ok"], "fewshot_echo": echo,
                     "response": r["response"]})
    OUT.mkdir(parents=True, exist_ok=True)
    keys = [k for k in rows[0] if k != "response"]
    with (OUT / "mcb_lenient_number_check.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys + ["response"])
        w.writeheader()
        w.writerows(rows)
    n = len(rows)
    ok = sum(r["match"] for r in rows)
    sent = [r for r in rows if r["judge_input"].startswith("whole")]
    summary = {"lenient_correct": n, "number_within_limits": ok, "no_number_within_limits": n - ok,
               "sent_whole": len(sent), "sent_whole_ok": sum(r["match"] for r in sent),
               "last_number_in_range": sum(r["last_number_in_range"] for r in rows),
               "fewshot_echo_items_rated_correct": [r["sample_id"] for r in rows if r["fewshot_echo"]],
               "by_type": {t: [sum(r["match"] for r in rows if r["output_type"] == t), sum(r["output_type"] == t for r in rows)]
                           for t in ("decimal", "integer", "date")}}
    (OUT / "mcb_lenient_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))
    lines = [f"# {n} OpenBioLLM chat MedCalcBench responses rated Correct by the lenient judge", ""]
    sample = random.Random(SEED).sample(rows, min(20, n))
    lines += ["## Random sample of 20 rows (seed 20261105)", "", "| sample | type | reference | limits | numbers found | matched | match |",
              "|---|---|---|---|---|---|---|"]
    lines += [f"| {r['sample_id']} | {r['output_type']} | {r['reference']} | {r['lower_limit']} – {r['upper_limit']} | "
              f"{r['numbers_found'][:120]} | {r['matched_number']} | {r['match']} |" for r in sample]
    lines += ["", f"## Every response with no number within the limits ({n - ok})", ""]
    for r in rows:
        if not r["match"]:
            lines += [f"### {r['sample_id']} ({r['output_type']}; judge input: {r['judge_input']}; few-shot echo: {r['fewshot_echo']})", "",
                      f"Reference: **{r['reference']}** (limits {r['lower_limit']} – {r['upper_limit']}); numbers found: {r['numbers_found'] or 'none'}",
                      "", "```", r["response"].strip()[:3000], "```", ""]
    (OUT / "mcb_lenient_review.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
