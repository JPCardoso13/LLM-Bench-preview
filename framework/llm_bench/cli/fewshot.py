"""Generate the fixed few-shot assignment file for every few-shot dataset.

For each enabled dataset of a task with num_fewshot > 0, loads the dataset
(full eval list and few-shot pool, at the dataset config's pinned revision)
and writes the file named by the dataset's `fewshot_assignment` key in the
task config. Run once; the runner then reads the files.

    python -m llm_bench.cli.fewshot [--tasks <task> ...]

Without --tasks, every task config in --tasks-dir. Run from the directory
the configs' paths are relative to.
"""

import argparse
import json
import logging
from pathlib import Path

import yaml

from llm_bench.ingestion import YamlLoader
from llm_bench.runner.fewshot_assignment import GENERATOR, build_assignment, file_sha256


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tasks", nargs="+", help="task config stems (default: all)")
    parser.add_argument("--tasks-dir", default="configs/tasks")
    args = parser.parse_args()
    logging.disable(logging.WARNING)

    tasks = args.tasks or sorted(p.stem for p in Path(args.tasks_dir).glob("*.yaml") if p.stem != "template")
    for task in tasks:
        task_cfg = yaml.safe_load(Path(args.tasks_dir, f"{task}.yaml").read_text(encoding="utf-8"))
        execution = task_cfg.get("execution", {})
        k = int(execution.get("num_fewshot", 0))
        if k == 0:
            print(f"{task}: num_fewshot is 0, nothing to assign")
            continue
        seed = int(execution["fewshot_seed"])

        for ds in task_cfg.get("datasets", []):
            if not ds.get("enabled", True):
                continue
            out_path = ds.get("fewshot_assignment")
            if not out_path:
                raise ValueError(f"{task}/{ds['name']}: no fewshot_assignment path in the task config")

            dataset_cfg = yaml.safe_load(Path(ds["config"]).read_text(encoding="utf-8"))
            data = YamlLoader(ds["config"]).load()
            eval_ids = [s.id for s in data["eval"]]
            pool_ids = [s.id for s in data["fewshot"]]
            if len(set(eval_ids)) != len(eval_ids) or len(set(pool_ids)) != len(pool_ids):
                raise ValueError(f"{task}/{ds['name']}: duplicate sample IDs")

            payload = {
                "task": task,
                "dataset": ds["name"],
                "dataset_config": ds["config"],
                "dataset_revision": dataset_cfg.get("source", {}).get("revision"),
                "seed": seed,
                "k": k,
                "generator": GENERATOR,
                "eval_count": len(eval_ids),
                "pool_ids": pool_ids,
                "assignments": build_assignment(eval_ids, pool_ids, k, seed),
            }
            Path(out_path).parent.mkdir(parents=True, exist_ok=True)
            Path(out_path).write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
            print(f"{task}/{ds['name']}: {len(eval_ids)} eval, pool {len(pool_ids)}, k={k} -> {out_path} sha256={file_sha256(out_path)}")


if __name__ == "__main__":
    main()
