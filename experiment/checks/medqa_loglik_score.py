"""Zero-shot log-likelihood accuracy on MedQA (4 options), for comparison
with the published accuracy of Llama-3-8B-Instruct and OpenBioLLM-8B.

Completions API with echo=True, max_tokens=1, logprobs=1: scores the
log-likelihood of each option's full text appended after "Answer:", as in
lm-evaluation-harness's medqa_4options task. Requests run concurrently,
since only accuracy is measured. Run from the experiment directory inside a
vLLM allocation:

    bash <framework>/scripts/vllm/python_vllm_slurm.sh checks/medqa_loglik_score.py llama3_8b_instruct
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

os.environ.setdefault("LLM_NODE_COUNT", os.environ.get("SLURM_NNODES", "1"))

import yaml
from openai import OpenAI
from transformers import AutoTokenizer

from scripts.vllm.vllm_manager import start_vllm, stop_vllm

MODEL_KEY = sys.argv[1]  # llama3_8b_instruct or llama3_openbiollm_8b
CFG_PATH = f"configs/models/{MODEL_KEY}.yaml"
OUT_PATH = f"outputs/medqa_loglik_{MODEL_KEY}.json"
PORT = 8010 if MODEL_KEY == "llama3_8b_instruct" else 8011
CONCURRENCY = 16


def build_prompt(q: dict) -> str:
    opts = q["options"]
    lines = [f"Question: {q['question']}"]
    for letter in ["A", "B", "C", "D"]:
        lines.append(f"{letter}. {opts[letter]}")
    lines.append("Answer:")
    return "\n".join(lines)


def main():
    t0 = time.monotonic()
    model_cfg = yaml.safe_load(Path(CFG_PATH).read_text())
    model_id = model_cfg["model_id"]
    print(f"[{MODEL_KEY}] starting vLLM for {model_id} (download begins now if not cached)", flush=True)

    handle = start_vllm(model_cfg, model_name=MODEL_KEY, port=PORT, logs_dir="logs/vllm", timeout_s=5400)
    t_ready = time.monotonic()
    print(f"[{MODEL_KEY}] server ready after {t_ready - t0:.1f}s (includes any download + load)", flush=True)

    try:
        tok = AutoTokenizer.from_pretrained(model_id)
        client = OpenAI(base_url=f"http://localhost:{PORT}/v1", api_key="EMPTY")

        os.environ["HF_HUB_OFFLINE"] = "1"
        from datasets import load_dataset
        ds = load_dataset(
            "GBaker/MedQA-USMLE-4-options", split="test",
            revision="0fb93dd23a7339b6dcd27e241cb9b5eca62d4d18",
        )
        print(f"[{MODEL_KEY}] loaded {len(ds)} MedQA test questions", flush=True)

        def score_option(prompt_ctx: str, option_text: str):
            continuation = " " + option_text
            full_text = prompt_ctx + continuation
            ctx_tokens = tok.encode(prompt_ctx, add_special_tokens=True)
            full_tokens = tok.encode(full_text, add_special_tokens=True)
            n_cont = len(full_tokens) - len(ctx_tokens)
            if n_cont <= 0:
                n_cont = 1
            resp = client.completions.create(
                model=model_id, prompt=full_text, max_tokens=1,
                echo=True, logprobs=1, temperature=0.0,
            )
            lp = resp.choices[0].logprobs.token_logprobs
            cont_lps = [x for x in lp[-(n_cont + 1):-1] if x is not None]
            if not cont_lps:
                cont_lps = [x for x in lp if x is not None][-n_cont:]
            total = sum(cont_lps)
            norm = total / max(1, len(cont_lps))
            return total, norm

        def score_question(idx, q):
            prompt_ctx = build_prompt(q)
            results = {}
            for letter in ["A", "B", "C", "D"]:
                total, norm = score_option(prompt_ctx, q["options"][letter])
                results[letter] = {"total": total, "norm": norm}
            pred_raw = max(results, key=lambda l: results[l]["total"])
            pred_norm = max(results, key=lambda l: results[l]["norm"])
            return idx, {
                "answer_idx": q["answer_idx"], "pred_raw": pred_raw, "pred_norm": pred_norm,
                "scores": results,
            }

        rows = {}
        t_score_start = time.monotonic()
        with ThreadPoolExecutor(max_workers=CONCURRENCY) as ex:
            futures = {ex.submit(score_question, i, ds[i]): i for i in range(len(ds))}
            n_done = 0
            for fut in as_completed(futures):
                idx, row = fut.result()
                rows[idx] = row
                n_done += 1
                if n_done % 100 == 0:
                    elapsed = time.monotonic() - t_score_start
                    print(f"[{MODEL_KEY}] {n_done}/{len(ds)} scored, {elapsed:.0f}s elapsed", flush=True)

        n_correct_raw = sum(1 for r in rows.values() if r["pred_raw"] == r["answer_idx"])
        n_correct_norm = sum(1 for r in rows.values() if r["pred_norm"] == r["answer_idx"])
        acc_raw = n_correct_raw / len(rows)
        acc_norm = n_correct_norm / len(rows)
        print(f"[{MODEL_KEY}] DONE n={len(rows)} acc(raw loglik)={acc_raw:.4f} acc_norm={acc_norm:.4f}", flush=True)

        Path(OUT_PATH).write_text(json.dumps({
            "model_id": model_id, "n": len(rows), "acc_raw": acc_raw, "acc_norm": acc_norm,
            "rows": rows,
        }, indent=2))
        print(f"[{MODEL_KEY}] wrote {OUT_PATH}", flush=True)
    finally:
        stop_vllm(handle)
        print(f"[{MODEL_KEY}] vLLM stopped, total wall-clock {time.monotonic()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
