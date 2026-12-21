"""OpenBioLLM-8B chat arm served with HF Transformers instead of vLLM.

First 200 MedQA and 100 MedXpertQA prompts of the final chat runs, rebuilt
from the stored prompt text with the same system prompt and chat template,
greedy decoding, max 3072 new tokens and the benchmark's stop set. Every
prompt's token count must equal the stored input_tokens. Writes
outputs/hf_transformers/<dataset>.jsonl (resumable); compared with vLLM by
analysis/hf_transformers_compare.py. Launched by hf_transformers_check.sbatch.
"""
import hashlib, json, os, time
from pathlib import Path
import torch, torch.distributed as dist, yaml
from transformers import AutoModelForCausalLM, AutoTokenizer

OUT = Path("outputs/hf_transformers")
MODEL, REV = "aaditya/Llama3-OpenBioLLM-8B", "70d6bb521cab6ca755b675ade38831eedf89d31c"
TEMPLATE_FILE, TEMPLATE_SHA = Path("configs/chat_templates/llama3_instruct.jinja"), "2df64a26a8ffa658ec7aeaca858149d7551ab3c3382b314389741e818bd83a65"
STOP = [128001, 128006, 128007, 128008, 128009]  # configs/models/llama3_openbiollm_8b.yaml
MAX_NEW = 3072
SETS = [("medqa", "176447", 200), ("medxpertqa", "176452", 100)]

def main():
    template = TEMPLATE_FILE.read_text()
    assert hashlib.sha256(template.encode()).hexdigest() == TEMPLATE_SHA, "chat template changed"
    system = yaml.safe_load(Path("configs/prompts/cdkr.yaml").read_text())["system_prompt"]
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REV)
    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=REV, dtype=torch.bfloat16, tp_plan="auto").eval()
    rank = dist.get_rank() if dist.is_initialized() else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for ds, run, n in SETS:
        rows = json.loads(Path(f"outputs/{run}/raw/cdkr/llama3_openbiollm_8b.json").read_text())[ds]
        rows = sorted(rows, key=lambda r: r["backend_metrics"]["sample_index"])[:n]
        path = OUT / f"{ds}.jsonl"
        done = {json.loads(l)["sample_id"] for l in path.open()} if path.exists() else set()
        for r in rows:
            if r["sample_id"] in done:
                continue
            msgs = [{"role": "system", "content": system}, {"role": "user", "content": r["prompt"]}]
            ids = tok.apply_chat_template(msgs, chat_template=template, add_generation_prompt=True, return_tensors="pt")
            assert ids.shape[1] == r["input_tokens"], (r["sample_id"], ids.shape[1], r["input_tokens"])
            ids = ids.to(model.device)
            t0 = time.time()
            with torch.no_grad():
                out = model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=MAX_NEW, do_sample=False,
                                     temperature=None, top_p=None, eos_token_id=STOP, pad_token_id=128001)
            new = out[0, ids.shape[1]:].tolist()
            v = r["backend_metrics"]["completion_token_ids"]
            rec = {"sample_id": r["sample_id"], "sample_index": r["backend_metrics"]["sample_index"],
                   "prompt_tokens": ids.shape[1], "hf_ids": new, "hf_text": tok.decode(new, skip_special_tokens=True),
                   "hf_last": new[-1] if new else None, "vllm_ids": v, "vllm_text": r["response"],
                   "identical_to_vllm": new == v,
                   "first_divergence": next((i for i, (a, b) in enumerate(zip(new, v)) if a != b), min(len(new), len(v))),
                   "seconds": round(time.time() - t0, 1)}
            if rank == 0:
                with path.open("a") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                print(ds, rec["sample_index"], len(new), rec["identical_to_vllm"], rec["seconds"], flush=True)
    if dist.is_initialized():
        dist.destroy_process_group()

if __name__ == "__main__":
    main()
