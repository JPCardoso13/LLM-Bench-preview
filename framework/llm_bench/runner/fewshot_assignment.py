"""Fixed few-shot assignments: which pool examples each eval sample gets.

The assignment is generated once per dataset, saved to a JSON file, and read
by the runner by sample ID. The runner never draws from an RNG, so restarts,
resumes (eval_offset), backend retries and rejected samples cannot change
which examples a sample is shown.

Generator: random.Random(seed), then one rng.sample(pool, k) draw per
position of the full eval list, in order.
"""

import hashlib
import json
import random
from pathlib import Path
from typing import Any, Dict, List, Sequence

GENERATOR = "random.Random(seed); one rng.sample(pool, min(k, len(pool))) per position of the full eval list, in order"


def build_assignment(eval_ids: Sequence[str], pool_ids: Sequence[str], k: int, seed: int) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    pool = list(pool_ids)
    return [
        {"index": i, "sample_id": sample_id, "fewshot_ids": rng.sample(pool, min(k, len(pool)))}
        for i, sample_id in enumerate(eval_ids)
    ]


def file_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_assignment(path: str | Path, eval_samples: Sequence[Any], pool_samples: Sequence[Any], k: int) -> Dict[str, List[Any]]:
    """Map each eval sample ID to its few-shot examples (pool sample objects).

    eval_samples is the dataset's full eval list (before eval_offset or
    eval_limit), which must match the file's IDs position by position, so a
    changed dataset fails loudly instead of silently shifting examples.
    """
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if int(data["k"]) != k:
        raise ValueError(f"{path}: assignment has k={data['k']}, task config has num_fewshot={k}")

    file_eval_ids = [entry["sample_id"] for entry in data["assignments"]]
    eval_ids = [s.id for s in eval_samples]
    if file_eval_ids != eval_ids:
        raise ValueError(
            f"{path}: eval IDs differ from the loaded dataset "
            f"({len(file_eval_ids)} in file, {len(eval_ids)} loaded) - rebuild the assignment or fix the dataset revision"
        )

    pool_by_id = {s.id: s for s in pool_samples}
    if list(pool_by_id) != list(data["pool_ids"]):
        raise ValueError(f"{path}: few-shot pool differs from the loaded dataset's pool")

    return {
        entry["sample_id"]: [pool_by_id[pid] for pid in entry["fewshot_ids"]]
        for entry in data["assignments"]
    }
