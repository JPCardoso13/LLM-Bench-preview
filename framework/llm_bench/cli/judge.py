"""LLM-as-judge pass over a run's saved raw results.

    RUN_CONFIG=configs/runs/<name>.yaml python -m llm_bench.cli.judge --judge-model <judge model config>

Each task's cognitive profile names the rubric and judge prompt
(llm_judge block); the verdicts are merged into the run's cognitive summaries.
"""

from __future__ import annotations

import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Mapping

from tqdm import tqdm

from llm_bench.cli.run import (
    RAW_RESULTS_DIR,
    REPORTS_DIR,
    RUN_ID,
    SERVE_LOG_DIR,
    discover_task_configs,
    load_dotenv,
    load_model_config,
    load_run_config,
    load_yaml,
)

from llm_bench.judge import JudgeClient, build_judge_messages, build_judge_response_format, parse_judge_response
from llm_bench.metrics import summarize_judge_group, summarize_judge_agreement
from llm_bench.metrics.answer_extraction import clean_response_text, is_unfinished_reasoning
from llm_bench.schemas import BenchmarkResult
from llm_bench.serving import start_server, stop_server

JUDGED_RESULTS_DIR = Path("outputs") / RUN_ID / "judged"
DEFAULT_CONCURRENCY = 16


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Offline LLM-as-judge scoring pass over saved raw results.")
    parser.add_argument(
        "--judge-model",
        help="Path to a judge model config. Defaults to the run config's judge_model.",
    )
    parser.add_argument("--serve-port", type=int, default=int(os.getenv("JUDGE_SERVE_PORT", "8010")))
    parser.add_argument(
        "--startup-timeout-s",
        type=int,
        default=int(os.getenv("VLLM_STARTUP_TIMEOUT_S", "1800")),
    )
    return parser.parse_args()


def judge_input(result: BenchmarkResult, response_input: str) -> BenchmarkResult:
    """The response as the judge should see it.

    "full": the response as generated, reasoning block included.
    "without_reasoning": the response with the <think>...</think> block removed.
    """
    if response_input == "full":
        return result
    if response_input == "without_reasoning":
        return result.model_copy(update={"response": clean_response_text(result.response)})
    raise ValueError(f"llm_judge.response_input must be 'full' or 'without_reasoning', got {response_input!r}")


def judge_dataset(
    judge_client: JudgeClient,
    items: list[dict[str, Any]],
    already_judged: Mapping[str, dict[str, Any]],
    judge_cfg_block: Mapping[str, Any],
    prompt_cfg: Mapping[str, Any],
    response_format: dict,
    reasoning_model: bool,
    concurrency: int,
    desc: str,
) -> list[dict[str, Any]]:
    rubric = judge_cfg_block.get("rubric", {})
    response_input = str(judge_cfg_block.get("response_input", "full"))
    unfinished_verdict = judge_cfg_block.get("unfinished_reasoning_verdict")

    rows: dict[str, dict[str, Any]] = {}
    to_judge: list[BenchmarkResult] = []
    for item in items:
        result = BenchmarkResult(**item)
        if result.sample_id in already_judged:
            rows[result.sample_id] = already_judged[result.sample_id]
        elif (
            unfinished_verdict
            and reasoning_model
            and is_unfinished_reasoning(result.response, result.backend_metrics.get("finish_reason"))
        ):
            # Never reached an answer, so there is nothing to judge.
            rows[result.sample_id] = {
                "sample_id": result.sample_id,
                "scores": dict(unfinished_verdict),
                "parse_ok": True,
                "forced": True,
            }
        else:
            to_judge.append(judge_input(result, response_input))

    def judge_one(result: BenchmarkResult) -> dict[str, Any]:
        messages = build_judge_messages(result, prompt_cfg)
        try:
            raw_text = judge_client.complete(messages, response_format)
        except Exception as exc:  # noqa: BLE001
            # One failed request must not end the pass; it counts as a parse failure.
            print(f"  WARNING judge call failed sample_id={result.sample_id}: {exc}")
            raw_text = ""
        parsed = parse_judge_response(raw_text, rubric)
        return {"sample_id": result.sample_id, "scores": parsed or {}, "parse_ok": parsed is not None}

    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [pool.submit(judge_one, result) for result in to_judge]
        for future in tqdm(as_completed(futures), total=len(futures), desc=desc):
            row = future.result()
            rows[row["sample_id"]] = row

    # Keep the raw file's sample order.
    return [rows[item["sample_id"]] for item in items]


def run_task(judge_client: JudgeClient, task_cfg_path: Path, concurrency: int) -> None:
    task_cfg = load_yaml(task_cfg_path)
    task_id = task_cfg["task_id"]

    cognitive_profile_path = task_cfg.get("metrics", {}).get("cognitive_profile")
    if not cognitive_profile_path:
        return
    cognitive_profile = load_yaml(cognitive_profile_path)

    judge_cfg_block = cognitive_profile.get("llm_judge", {})
    if not judge_cfg_block.get("enabled", False):
        return

    prompt_cfg = load_yaml(judge_cfg_block["judge_prompt_config"])
    rubric = judge_cfg_block.get("rubric", {})
    response_format = build_judge_response_format(task_id, rubric)

    raw_task_dir = RAW_RESULTS_DIR / task_id
    if not raw_task_dir.exists():
        print(f"  No raw results for task {task_id} at {raw_task_dir}, skipping.")
        return

    for raw_path in sorted(raw_task_dir.glob("*.json")):
        model_name = raw_path.stem
        reasoning_model = bool(load_model_config(model_name).get("reasoning", False))
        print(f"\n== Judging {task_id}/{model_name} ==")

        with open(raw_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        judged_path = JUDGED_RESULTS_DIR / task_id / f"{model_name}.json"
        judged_path.parent.mkdir(parents=True, exist_ok=True)
        summary_path = REPORTS_DIR / task_id / model_name / "cognitive_summary.json"

        # Resume: samples judged by an earlier, interrupted pass are kept.
        previous: dict[str, list[dict[str, Any]]] = {}
        if judged_path.exists():
            previous = json.loads(judged_path.read_text(encoding="utf-8"))

        judged_by_dataset: dict[str, list[dict[str, Any]]] = {}
        for dataset_name, items in raw_data.items():
            already_judged = {row["sample_id"]: row for row in previous.get(dataset_name, [])}
            judged_by_dataset[dataset_name] = judge_dataset(
                judge_client,
                items,
                already_judged,
                judge_cfg_block,
                prompt_cfg,
                response_format,
                reasoning_model,
                concurrency,
                desc=f"{task_id}/{model_name}/{dataset_name}",
            )
            # Written after every dataset so a later failure keeps earlier work.
            judged_path.write_text(json.dumps({**previous, **judged_by_dataset}, indent=2), encoding="utf-8")
            print(f"  Judged results (through {dataset_name}): {judged_path}")

        if not summary_path.exists():
            print(f"  WARNING: no cognitive_summary.json at {summary_path}, skipping merge.")
            continue

        with open(summary_path, "r", encoding="utf-8") as f:
            summary = json.load(f)

        for group in summary.get("groups", []):
            rows = judged_by_dataset.get(group["dataset"], [])
            group.setdefault("metrics", {})["llm_judge"] = summarize_judge_group(rows, rubric)

            per_sample_scores = group["metrics"].get("generative", {}).get("per_sample_scores")
            if per_sample_scores:
                group["metrics"]["llm_judge"]["agreement"] = summarize_judge_agreement(rows, per_sample_scores, rubric)

        summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(f"  Cognitive summary updated: {summary_path}")


def main() -> None:
    load_dotenv()
    args = parse_args()
    run_config = load_run_config()

    judge_model_path = args.judge_model or run_config.get("judge_model")
    if not judge_model_path:
        raise SystemExit("No judge model: pass --judge-model or set judge_model in the run config.")

    judge_cfg = load_yaml(judge_model_path)
    judge_model_name = Path(judge_model_path).stem
    startup_timeout_s = int(judge_cfg.get("startup_timeout_s", args.startup_timeout_s))
    concurrency = int(judge_cfg.get("concurrency", DEFAULT_CONCURRENCY))

    handle = start_server(
        model_cfg=judge_cfg,
        model_name=judge_model_name,
        port=args.serve_port,
        logs_dir=SERVE_LOG_DIR,
        timeout_s=startup_timeout_s,
    )
    print(f"Judge serving at {handle.base_url} (mode={handle.mode}, concurrency={concurrency})")

    try:
        judge_client = JudgeClient(
            base_url=handle.base_url,
            model_id=str(judge_cfg["model_id"]),
            api_key=os.getenv("LLM_API_KEY", "EMPTY"),
            temperature=float(judge_cfg.get("temperature", 0.0)),
            max_tokens=int(judge_cfg.get("max_tokens", 512)),
        )

        for task_cfg_path in discover_task_configs(run_config):
            print(f"\n{'='*80}\nTASK: {task_cfg_path.stem}\n{'='*80}")
            run_task(judge_client, task_cfg_path, concurrency)
    finally:
        stop_server(handle)


if __name__ == "__main__":
    main()
