"""Map of the final runs behind the reported results, and helpers shared by
the analyses that read the raw response files directly."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

LABEL = {
    "instruct_chat": "Llama-3-8B-Instruct",
    "openbiollm_chat": "OpenBioLLM-8B (chat)",
    "openbiollm_plain": "OpenBioLLM-8B (plain)",
    "qwen27b": "Qwen3.6-27B",
    "qwen35b_moe": "Qwen3.6-35B-A3B",
}
MODEL = {
    "instruct_chat": "llama3_8b_instruct",
    "openbiollm_chat": "llama3_openbiollm_8b",
    "openbiollm_plain": "llama3_openbiollm_8b_plain_bos",
    "qwen27b": "qwen3_6_27b_awq_quanttrio",
    "qwen35b_moe": "qwen3_6_35b_a3b_awq_quanttrio",
}
TASK_OF = {"medqa": "cdkr", "medxpertqa": "cdkr", "medcasereasoning": "oecr", "medcalcbench": "oecr",
           "multiclinsum": "src", "pubmedsum": "src"}
DATASETS = list(TASK_OF)
MAIN = ["instruct_chat", "openbiollm_chat", "qwen27b", "qwen35b_moe"]

# (arm, dataset) -> run directory under outputs/ holding the final raw file
FINAL: dict[tuple[str, str], str] = {
    ("instruct_chat", "medqa"): "176443",
    ("instruct_chat", "medxpertqa"): "176444",
    ("instruct_chat", "medcasereasoning"): "176449",
    ("instruct_chat", "medcalcbench"): "176453",
    ("instruct_chat", "multiclinsum"): "176456",
    ("instruct_chat", "pubmedsum"): "176457",
    ("openbiollm_chat", "medqa"): "176447",
    ("openbiollm_chat", "medxpertqa"): "176452",
    ("openbiollm_chat", "medcasereasoning"): "176458",
    ("openbiollm_chat", "medcalcbench"): "176460",
    ("openbiollm_chat", "multiclinsum"): "176461",
    ("openbiollm_chat", "pubmedsum"): "176465",
    ("openbiollm_plain", "medqa"): "176473",
    ("openbiollm_plain", "medxpertqa"): "176476",
    ("openbiollm_plain", "medcasereasoning"): "176510",
    ("openbiollm_plain", "medcalcbench"): "176511",
    ("openbiollm_plain", "multiclinsum"): "176513",
    ("openbiollm_plain", "pubmedsum"): "176512",
    ("qwen27b", "medqa"): "175452",
    ("qwen27b", "medxpertqa"): "175452",
    ("qwen27b", "medcasereasoning"): "175452_oecr_src",
    ("qwen27b", "medcalcbench"): "175452_oecr_src",
    ("qwen27b", "multiclinsum"): "175452_oecr_src",
    ("qwen27b", "pubmedsum"): "175452_oecr_src",
    ("qwen35b_moe", "medqa"): "175575",
    ("qwen35b_moe", "medxpertqa"): "175575",
    ("qwen35b_moe", "medcasereasoning"): "175592",
    ("qwen35b_moe", "medcalcbench"): "175592",
    ("qwen35b_moe", "multiclinsum"): "175620",
    ("qwen35b_moe", "pubmedsum"): "175620",
}

_cache: dict[Path, dict] = {}

# Valid option letters per CDKR dataset: MedQA-USMLE-4-options has A-D, MedXpertQA A-J.
LEADING_LETTER_OPTIONS = {"medqa": "ABCD", "medxpertqa": "ABCDEFGHIJ"}

OECR_MARKER = "Now answer the following case."


def fewshot_snippets(task: str, prompt: str) -> list[str]:
    """One distinctive line per few-shot example of an OECR prompt (the same
    rule as judge/protocol.py), to spot responses that repeat an example."""
    if task != "oecr":
        return []
    head, case = prompt.split(OECR_MARKER, 1)
    snippets = []
    for example in re.split(r"(?m)^Question:", head)[1:]:
        lines = [l.strip() for l in example.splitlines() if len(l.strip()) >= 40 and l.strip() not in case]
        if lines:
            snippets.append(max(lines, key=len))
    return snippets


def raw_path(arm: str, ds: str) -> Path:
    return Path("outputs") / FINAL[(arm, ds)] / "raw" / TASK_OF[ds] / f"{MODEL[arm]}.json"


def rows(arm: str, ds: str) -> list[dict]:
    p = raw_path(arm, ds)
    if p not in _cache:
        _cache[p] = json.loads(p.read_text())
    return _cache[p][ds]


def write_csv(path: Path, header: list[str], table: list[list]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(table)


def md_table(header: list[str], table: list[list]) -> str:
    def fmt(v):
        if isinstance(v, float):
            return f"{v:.4f}" if abs(v) < 10 else f"{v:,.1f}"
        return str(v)
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(fmt(v) for v in r) + " |" for r in table]
    return "\n".join(lines)
