"""Compare the HF Transformers outputs (checks/hf_transformers_check.py) with
the vLLM chat-arm outputs on the same 300 prompts, using the corruption
check of obl_corruption.py.

    python3 analysis/hf_transformers_compare.py <out dir>
"""
import csv
import json
import sys
from pathlib import Path

from obl_corruption import flags, special_inside

H = Path("outputs/hf_transformers")


def main() -> None:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    out, examples = [], []
    for ds in ("medqa", "medxpertqa"):
        rows = [json.loads(line) for line in (H / f"{ds}.jsonl").open()]
        c = dict(dataset=ds, prompts=len(rows))
        for eng, tk, ik in (("hf", "hf_text", "hf_ids"), ("vllm", "vllm_text", "vllm_ids")):
            fl = [flags(r[tk]) + (special_inside(r[ik]),) for r in rows]
            c[f"{eng}_corrupted"] = sum(any(f) for f in fl)
            c[f"{eng}_glyph"] = sum(f[0] for f in fl)
            c[f"{eng}_role_glued"] = sum(f[1] for f in fl)
            c[f"{eng}_role_line"] = sum(f[2] for f in fl)
            c[f"{eng}_special_inside"] = sum(f[3] for f in fl)
            c[f"{eng}_eot_128009"] = sum(128009 in r[ik] for r in rows)
            c[f"{eng}_end_128001"] = sum(bool(r[ik]) and r[ik][-1] == 128001 for r in rows)
            c[f"{eng}_length"] = sum(len(r[ik]) >= 3072 for r in rows)
            c[f"_{eng}_set"] = {r["sample_id"] for r, f in zip(rows, fl) if any(f)}
        c["both_corrupted"] = len(c["_hf_set"] & c["_vllm_set"])
        c["token_identical"] = sum(r["identical_to_vllm"] for r in rows)
        c["identical_first_50_tokens"] = sum(r["first_divergence"] >= min(50, len(r["hf_ids"]), len(r["vllm_ids"])) for r in rows)
        for r in rows:
            if r["sample_id"] in c["_hf_set"] and len(examples) < 12:
                examples.append((ds, r["sample_id"], r["identical_to_vllm"], r["hf_text"][-160:].replace("\n", " "),
                                 r["vllm_text"][-160:].replace("\n", " ")))
        out.append(c)
    keys = [k for k in out[0] if not k.startswith("_")]
    tot = {k: sum(c[k] for c in out) for k in keys if k != "dataset"}
    tot["dataset"] = "ALL"
    out.append(tot)
    with (out_dir / "hf_transformers_summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(out)
    md = ["# OpenBioLLM-8B chat arm: HF Transformers vs vLLM on the same prompts", "",
          "First 200 MedQA and 100 MedXpertQA prompts of the final chat runs; greedy, max 3072 new tokens, stop set "
          "128001/128006-128009, bf16, tensor parallel over two GPUs. Corruption check = obl_corruption.py.", "",
          "| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
    md += ["| " + " | ".join(str(c[k]) for k in keys) + " |" for c in out]
    md += ["", "## Corrupted HF responses (last 160 chars): dataset, id, token-identical to vLLM, HF, vLLM", ""]
    md += [f"- {d} {i} identical={s}\n  - HF: `{h}`\n  - vLLM: `{v}`" for d, i, s, h, v in examples]
    (out_dir / "hf_transformers_summary.md").write_text("\n".join(md) + "\n")
    for c in out:
        print({k: c[k] for k in keys})


if __name__ == "__main__":
    main()
