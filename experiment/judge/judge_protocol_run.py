"""LLM-judge pass under the judge protocol (llm_bench/judge/protocol.py).

Records go to <out>/records.jsonl, append-only, one line per
(arm, dataset, sample_id, variant), each with the config hash; a rerun skips
keys already recorded, so an interrupted pass resumes. <out>/manifest.json
holds the full judge config and its hash.

Judge call: the pinned gpt-oss-20b, temperature and reasoning effort from the
judge config, response_format = the rubric's JSON schema, concurrency 16.
finish_reason=length: one retry with double max_tokens. Unparseable
output: up to 2 retries. After that judge_status is unrated_length,
unrated_parse or unrated_error, never a default label. Every attempt keeps
the raw content, reasoning content, finish_reason, token counts and latency.

Modes:
  --dry-run  CPU only: builds every judge input, runs the few-shot leak
             assertion, writes counts per arm/dataset/variant/status.
  --pilot N  N sendable responses per dataset from each --arm (strict only,
             seed --seed), full prompts stored with each record.
Run from the experiment directory with the framework on PYTHONPATH, e.g.
  python3 judge/judge_protocol_run.py --dry-run --out outputs/judge_protocol/dry_run
  python3 judge/judge_protocol_run.py --pilot 20 --arm instruct_chat --arm qwen27b --out outputs/judge_protocol/pilot
"""

from __future__ import annotations

import argparse
import collections
import importlib.metadata
import json
import os
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import yaml

from llm_bench.judge import build_judge_response_format, parse_judge_response
from llm_bench.judge import protocol as P
from llm_bench.metrics.cognitive_calculator import _extract_generative_response
from scripts.orchestration.run_checks import framework_commit

PROFILES = {"oecr": "configs/metrics/cognitive.generative.yaml", "src": "configs/metrics/cognitive.generative.summarization.yaml"}
PROMPTS = {"oecr": "configs/prompts/judge/oecr_judge_protocol.yaml", "src": "configs/prompts/judge/src_judge_protocol.yaml"}
JUDGE_CONFIG = "configs/models/judges/gpt_oss_20b_judge_protocol.yaml"
FINAL_STATUSES = {"rated", "skipped_no_answer", "unrated_length", "unrated_parse", "unrated_error", "same_as_strict"}


def same_as_strict(item: dict) -> bool:
    """A lenient item whose judge input is the strict one: not sent again;
    its verdict is the strict record's."""
    return item["variant"] == "lenient" and item["input_reason"] != "lenient_whole_response"


def load_yaml(path: str) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def build_items(arms_cfg: dict, arm_filter: list[str], variants: list[str]) -> list[dict[str, Any]]:
    """Every (arm, task, dataset, sample, variant) with its judge input."""
    profiles = {t: load_yaml(p) for t, p in PROFILES.items()}
    prompts = {t: load_yaml(p) for t, p in PROMPTS.items()}
    items = []
    for arm, spec in arms_cfg["arms"].items():
        if arm_filter and arm not in arm_filter:
            continue
        for task, paths in spec["raw"].items():
            for path in paths:
                for dataset, rows in json.loads(Path(path).read_text(encoding="utf-8")).items():
                    for r in rows:
                        context = P.case_context(task, r["prompt"])
                        for variant in variants:
                            text, why = P.judge_response_text(
                                task, r["response"], r["backend_metrics"].get("finish_reason"), bool(spec["reasoning"]),
                                profiles[task], variant, _extract_generative_response,
                            )
                            item = {
                                "arm": arm, "model": spec["model"], "task": task, "dataset": dataset,
                                "sample_id": r["sample_id"], "variant": variant, "input_reason": why, "raw_file": path,
                            }
                            if text is not None:
                                messages = P.build_messages(prompts[task], context, text, r["ref_fields"])
                                P.assert_no_fewshot_leak(task, r["prompt"], messages, text)
                                P.assert_no_think_tags(text)
                                item["messages"] = messages
                            items.append(item)
    return items


def key(item: dict) -> tuple:
    return (item["arm"], item["dataset"], item["sample_id"], item["variant"])


def judge_config(judge_cfg: dict, max_tokens: int, rubrics: dict) -> dict:
    return {
        "protocol_version": P.PROTOCOL_VERSION,
        "judge_model_id": judge_cfg["model_id"],
        "judge_revision": judge_cfg["revision"],
        "vllm_version": importlib.metadata.version("vllm"),
        "temperature": float(judge_cfg.get("temperature", 0.0)),
        "reasoning_effort": judge_cfg.get("reasoning_effort"),
        "max_tokens": max_tokens,
        "length_retry_max_tokens": 2 * max_tokens,
        "parse_retries": 2,
        "concurrency": int(judge_cfg.get("concurrency", 16)),
        "prompt_sha256": {t: P.sha256_text(Path(p).read_text(encoding="utf-8")) for t, p in PROMPTS.items()},
        "profile_sha256": {t: P.sha256_text(Path(p).read_text(encoding="utf-8")) for t, p in PROFILES.items()},
        "response_format": {t: build_judge_response_format(t, r) for t, r in rubrics.items()},
    }


class Judge:
    def __init__(self, base_url: str, cfg: dict, rubrics: dict):
        from openai import OpenAI

        self._client = OpenAI(base_url=base_url, api_key=os.getenv("LLM_API_KEY", "EMPTY"), timeout=600)
        self._cfg = cfg
        self._rubrics = rubrics

    def _call(self, task: str, messages: list[dict], max_tokens: int) -> dict:
        t0 = time.perf_counter()
        kwargs = dict(
            model=self._cfg["judge_model_id"], messages=messages, temperature=self._cfg["temperature"],
            max_tokens=max_tokens, response_format=self._cfg["response_format"][task],
        )
        if self._cfg["reasoning_effort"]:
            kwargs["reasoning_effort"] = self._cfg["reasoning_effort"]
        try:
            completion = self._client.chat.completions.create(**kwargs)
        except Exception as exc:  # noqa: BLE001
            return {"max_tokens": max_tokens, "error": f"{type(exc).__name__}: {exc}", "latency_s": time.perf_counter() - t0}
        choice = completion.choices[0]
        message = choice.message.model_dump()
        content = message.get("content") or ""
        parsed = parse_judge_response(content, self._rubrics[task])
        usage = completion.usage
        return {
            "max_tokens": max_tokens,
            "content": content,
            "reasoning_content": message.get("reasoning_content") or message.get("reasoning"),
            "finish_reason": choice.finish_reason,
            "prompt_tokens": usage.prompt_tokens if usage else None,
            "completion_tokens": usage.completion_tokens if usage else None,
            "latency_s": time.perf_counter() - t0,
            "parsed": parsed,
        }

    def judge(self, item: dict) -> tuple[str, dict | None, list[dict]]:
        attempts: list[dict] = []
        max_tokens = self._cfg["max_tokens"]
        length_retried = False
        parse_failures = 0
        while True:
            a = self._call(item["task"], item["messages"], max_tokens)
            attempts.append(a)
            if "error" in a:
                if len(attempts) >= 3:
                    return "unrated_error", None, attempts
                continue
            if a["finish_reason"] == "length":
                if length_retried:
                    return "unrated_length", None, attempts
                length_retried = True
                max_tokens = self._cfg["length_retry_max_tokens"]
                continue
            if a["parsed"] is not None:
                return "rated", a["parsed"], attempts
            parse_failures += 1
            if parse_failures > self._cfg["parse_retries"]:
                return "unrated_parse", None, attempts


def summarize(records: list[dict]) -> dict:
    out: dict = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for r in records:
        out[f"{r['arm']}/{r['dataset']}"][r["variant"]][r["judge_status"]] += 1
    return {k: {v: dict(c) for v, c in d.items()} for k, d in out.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--arms", default="configs/judge/protocol_arms.yaml")
    parser.add_argument("--arm", action="append", default=[])
    parser.add_argument("--variant", choices=["strict", "lenient", "both"], default="both")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--items", type=Path, help="JSON list of [arm, dataset, sample_id, variant]: judge only these")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--max-tokens", type=int, help="override the judge config's max_tokens")
    parser.add_argument("--base-url", help="an already-running judge server; otherwise one is started")
    parser.add_argument("--serve-port", type=int, default=int(os.getenv("JUDGE_SERVE_PORT", "8010")))
    args = parser.parse_args()

    judge_cfg = load_yaml(JUDGE_CONFIG)
    rubrics = {t: load_yaml(p)["llm_judge"]["rubric"] for t, p in PROFILES.items()}
    variants = ["strict", "lenient"] if args.variant == "both" else [args.variant]
    if args.pilot:
        variants = ["strict"]
    items = build_items(load_yaml(args.arms), args.arm, variants)
    if args.pilot:
        rng = random.Random(args.seed)
        by_ds = collections.defaultdict(list)
        for it in items:
            if "messages" in it:
                by_ds[(it["arm"], it["dataset"])].append(it)
        items = [it for k in sorted(by_ds) for it in rng.sample(by_ds[k], min(args.pilot, len(by_ds[k])))]

    if args.items:
        wanted = {tuple(k) for k in json.loads(args.items.read_text())}
        items = [it for it in items if key(it) in wanted]
        if len(items) != len(wanted):
            raise SystemExit(f"--items: {len(wanted)} keys requested, {len(items)} found")
        variants = sorted({it["variant"] for it in items})
    cfg = judge_config(judge_cfg, args.max_tokens or int(judge_cfg["max_tokens"]), rubrics)
    chash = P.config_hash(cfg)
    args.out.mkdir(parents=True, exist_ok=True)

    if args.dry_run:
        counts: dict = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
        for it in items:
            status = "same_as_strict" if same_as_strict(it) else "to_send" if "messages" in it else "skipped_no_answer"
            counts[f"{it['arm']}/{it['dataset']}"][it["variant"]][f"{status}:{it['input_reason']}"] += 1
        result = {"config_hash": chash, "config": cfg, "items": len(items), "leak_assertion": "passed for every sent prompt",
                  "think_tag_assertion": "passed for every sent prompt",
                  "counts": {k: {v: dict(c) for v, c in d.items()} for k, d in counts.items()}}
        (args.out / "dry_run.json").write_text(json.dumps(result, indent=1) + "\n")
        for k, d in sorted(result["counts"].items()):
            print(k, json.dumps(d))
        print(f"{len(items)} items; few-shot leak assertion passed on every sent prompt; config hash {chash}")
        return

    records_path = args.out / "records.jsonl"
    done = set()
    if records_path.exists():
        for line in records_path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["judge_status"] in FINAL_STATUSES:
                done.add(key(r))
    todo = [it for it in items if key(it) not in done]
    manifest = {"config_hash": chash, "config": cfg, "arms_file": args.arms, "pilot": args.pilot, "seed": args.seed,
                "items_file": str(args.items) if args.items else None, "variants": variants,
                "judge_config_file": JUDGE_CONFIG, "framework": framework_commit(), "slurm_job_id": os.getenv("SLURM_JOB_ID"),
                "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(f"config hash {chash}; {len(items)} items, {len(done)} already recorded, {len(todo)} to do")

    lock = threading.Lock()
    out_f = open(records_path, "a", encoding="utf-8")

    def write(rec: dict) -> None:
        with lock:
            out_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            out_f.flush()

    for it in todo:
        if same_as_strict(it):
            write({**{k: it[k] for k in ("arm", "model", "task", "dataset", "sample_id", "variant", "input_reason")},
                   "config_hash": chash, "judge_status": "same_as_strict", "scores": None})
        elif "messages" not in it:
            write({**{k: it[k] for k in ("arm", "model", "task", "dataset", "sample_id", "variant", "input_reason")},
                   "config_hash": chash, "judge_status": "skipped_no_answer", "scores": P.SKIPPED_SCORES[it["task"]]})
    sendable = [it for it in todo if "messages" in it and not same_as_strict(it)]
    if not sendable:
        out_f.close()
        return

    handle = None
    base_url = args.base_url
    if not base_url:
        from scripts.vllm.vllm_manager import start_vllm

        handle = start_vllm(model_cfg=judge_cfg, model_name=Path(JUDGE_CONFIG).stem, port=args.serve_port,
                            logs_dir=Path("logs/vllm") / os.getenv("RUN_ID", "judge_protocol"),
                            timeout_s=int(judge_cfg.get("startup_timeout_s", 5400)))
        base_url = handle.base_url
    judge = Judge(base_url, cfg, rubrics)
    t_start = time.perf_counter()
    try:
        with ThreadPoolExecutor(max_workers=cfg["concurrency"]) as pool:
            futures = {pool.submit(judge.judge, it): it for it in sendable}
            for n, fut in enumerate(as_completed(futures), 1):
                it = futures[fut]
                status, scores, attempts = fut.result()
                rec = {**{k: it[k] for k in ("arm", "model", "task", "dataset", "sample_id", "variant", "input_reason")},
                       "config_hash": chash, "judge_status": status, "scores": scores, "attempts": attempts,
                       "messages_sha256": P.sha256_text(json.dumps(it["messages"], ensure_ascii=False))}
                if args.pilot or args.items:
                    rec["messages"] = it["messages"]
                write(rec)
                if n % 50 == 0 or n == len(sendable):
                    print(f"  {n}/{len(sendable)} judged, {time.perf_counter() - t_start:.0f}s", flush=True)
    finally:
        out_f.close()
        if handle is not None:
            from scripts.vllm.vllm_manager import stop_vllm

            stop_vllm(handle)
    wall = time.perf_counter() - t_start
    records = [json.loads(l) for l in records_path.read_text(encoding="utf-8").splitlines()]
    summary = {"config_hash": chash, "wall_s_this_pass": wall, "sent_this_pass": len(sendable), "status_counts": summarize(records)}
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
