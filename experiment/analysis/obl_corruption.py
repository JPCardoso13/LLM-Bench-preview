"""OpenBioLLM-8B chat arm: responses with corrupted text (garbled or
foreign-script words, a role word fused to another word or on its own line,
a special token inside the response) and the stop set sent with every
request.

    python3 analysis/obl_corruption.py <out dir>
"""
import json
import re
import sys
from pathlib import Path

from final_runs import FINAL, raw_path, write_csv

ARM = "openbiollm_chat"
RUNS = [("cdkr", "medqa"), ("cdkr", "medxpertqa"), ("oecr", "medcasereasoning"), ("oecr", "medcalcbench"),
        ("src", "multiclinsum"), ("src", "pubmedsum")]
GLUED = re.compile(r"[A-Za-z]*(?:[A-Za-z](?:assistant|user|system)\b|\b(?:assistant|user|system)(?!ic|s\b|atic|atically|-)[A-Za-z])[A-Za-z]*", re.I)
ORDINARY = {"multisystem", "photosystem", "subsystem", "ecosystem", "hauser"}
ROLE_LINE = re.compile(r"(?im)^\s*(assistant|user|system)\s*:?\s*$")
GLYPH = re.compile(r"hoạch|(?<![A-Za-z])ifax|LookAndFeel|<\||�|[฀-๿一-鿿぀-ヿ가-힯Ѐ-ӿ؀-ۿ]")
SPECIAL = {128000, 128001, 128006, 128007, 128008, 128009}


def flags(text: str) -> tuple[bool, bool, bool]:
    return (bool(GLYPH.search(text)),
            any(m.group(0).lower() not in ORDINARY for m in GLUED.finditer(text)),
            bool(ROLE_LINE.search(text)))


def special_inside(ids: list[int]) -> bool:
    return any(i in SPECIAL for i in ids[:-1])


def main() -> None:
    out = []
    for task, ds in RUNS:
        rows = json.loads(raw_path(ARM, ds).read_text())[ds]
        stops = {tuple(r["backend_metrics"].get("stop_token_ids") or []) for r in rows}
        n_g = n_r = n_l = n_s = n_any = n_9 = 0
        for r in rows:
            ids = r["backend_metrics"].get("completion_token_ids") or []
            g, rw, rl = flags(r["response"])
            sp = special_inside(ids)
            n_g += g; n_r += rw; n_l += rl; n_s += sp; n_any += (g or rw or rl or sp); n_9 += 128009 in ids
        out.append({"dataset": ds, "run": FINAL[(ARM, ds)], "responses": len(rows),
                    "stop_token_ids": " ".join(map(str, sorted(stops)[0])) if len(stops) == 1 else str(stops),
                    "ended_or_contains_128009": n_9, "glyph_or_foreign_script": n_g,
                    "role_word_glued": n_r, "role_word_own_line": n_l, "special_token_inside": n_s,
                    "any_garbled_or_role": n_any, "any_pct": round(100 * n_any / len(rows), 2)})
    keys = ("responses", "ended_or_contains_128009", "glyph_or_foreign_script", "role_word_glued", "role_word_own_line",
            "special_token_inside", "any_garbled_or_role")
    tot = {k: sum(r[k] for r in out) for k in keys}
    out.append({"dataset": "ALL", "run": "", "stop_token_ids": "", **tot,
                "any_pct": round(100 * tot["any_garbled_or_role"] / tot["responses"], 2)})
    header = list(out[0])
    write_csv(Path(sys.argv[1]) / "obl_chat_corruption.csv", header, [[r[k] for k in header] for r in out])
    for r in out:
        print(r)


if __name__ == "__main__":
    main()
