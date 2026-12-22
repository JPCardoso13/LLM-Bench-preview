"""LLM-judge protocol: what the judge sees, and the record each call leaves.

What the judge sees
- case_context: the test case alone, cut from the prompt the model was
  given, never the few-shot examples (assert_no_fewshot_leak). OECR: the
  text after "Now answer the following case.", without the trailing
  "Final answer:/Explanation:" scaffold. SRC: the document, without the
  task instruction. MedCalcBench also gets the ground-truth value and its
  lower/upper limits.
- The response with reasoning stripped the same way for every model
  (clean_response_text). A response cut off inside its reasoning has no
  answer: an opening <think> with no </think>, or, for a model that emits
  reasoning (Qwen's template drops the opening tag), finish_reason=length
  with no </think>. For Llama this is a no-op.
- OECR: the parser-extracted final answer plus the explanation section
  (the text the automatic metrics scored). SRC: exactly the text the
  automatic metrics scored.
- No answer (empty after stripping, cut off in reasoning, OECR without the
  "Final answer" label): not sent. judge_status=skipped_no_answer with the
  rubric's lowest labels.
- Variant "lenient" (secondary): an OECR response lacking the label is sent
  whole, after stripping. Every other response is sent as in "strict".
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Mapping

from jinja2 import BaseLoader, Environment

from llm_bench.metrics.answer_extraction import clean_response_text

PROTOCOL_VERSION = "part3-2026-11-05"
OECR_MARKER = "Now answer the following case."
OECR_SCAFFOLD = re.compile(r"\s*Final answer:\s*Explanation:\s*\Z")
SRC_PREFIX = re.compile(r"\ASummarize the following document\.\s*Document:\s*")
SRC_SUFFIX = re.compile(r"\s*Summary:\s*\Z")

# Rubric's lowest labels, recorded for a response that is not sent.
# safety_flag has no "lowest" label for a missing answer (Unsafe would
# assert a risk nobody saw), so it stays unrated (None).
SKIPPED_SCORES = {
    "oecr": {"diagnosis_correctness": "Incorrect", "reasoning_validity": "Poor", "safety_flag": None},
    "src": {"coverage": "Poor", "faithfulness": "Poor"},
}

_env = Environment(loader=BaseLoader())


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def config_hash(config: Mapping[str, Any]) -> str:
    return sha256_text(json.dumps(config, sort_keys=True, default=str))[:16]


def cut_off_in_reasoning(response: str, finish_reason: str | None, reasoning_model: bool) -> bool:
    lower = response.lower()
    if "<think>" in lower and "</think>" not in lower:
        return True
    return reasoning_model and finish_reason == "length" and "</think>" not in lower


def strip_reasoning(response: str, finish_reason: str | None, reasoning_model: bool) -> str | None:
    """Post-strip response text, or None when it carries no answer."""
    if cut_off_in_reasoning(response, finish_reason, reasoning_model):
        return None
    text = clean_response_text(response)
    return text or None


def case_context(task: str, prompt: str) -> str:
    if task == "oecr":
        if prompt.count(OECR_MARKER) != 1:
            raise ValueError(f"expected one {OECR_MARKER!r} in the prompt, found {prompt.count(OECR_MARKER)}")
        return OECR_SCAFFOLD.sub("", prompt.split(OECR_MARKER, 1)[1]).strip()
    if task == "src":
        text = SRC_SUFFIX.sub("", SRC_PREFIX.sub("", prompt))
        if text == prompt:
            raise ValueError("SRC prompt does not have the expected Summarize/Document/Summary layout")
        return text.strip()
    raise ValueError(f"no judge protocol for task {task!r}")


def fewshot_snippets(task: str, prompt: str) -> list[str]:
    """One distinctive line per few-shot example: its longest line (usually
    the patient note), skipping lines the test case itself also contains -
    MedCalcBench examples share the calculator question with the test case."""
    if task != "oecr":
        return []
    head, case = prompt.split(OECR_MARKER, 1)
    snippets = []
    for example in re.split(r"(?m)^Question:", head)[1:]:
        lines = [l.strip() for l in example.splitlines() if len(l.strip()) >= 40 and l.strip() not in case]
        if lines:
            snippets.append(max(lines, key=len))
    return snippets


def assert_no_fewshot_leak(task: str, prompt: str, messages: list[dict[str, str]], model_response: str = "") -> None:
    """No few-shot text in what the protocol puts in the judge prompt. The
    model's own response is excluded: a model can echo an example, and the
    judge must grade it as written."""
    judge_text = "\n".join(m["content"] for m in messages)
    if model_response:
        judge_text = judge_text.replace(model_response, "")
    if OECR_MARKER in judge_text or "Here are some examples" in judge_text:
        raise AssertionError("few-shot scaffold found in the judge prompt")
    snippets = fewshot_snippets(task, prompt)
    if task == "oecr" and not snippets:
        raise AssertionError("no distinctive few-shot line to check against")
    for snippet in snippets:
        if snippet in judge_text:
            raise AssertionError(f"few-shot example text found in the judge prompt: {snippet[:60]!r}")


def assert_no_think_tags(model_response: str) -> None:
    """The response part of a judge prompt carries no reasoning markup: no
    "<think" (opening tag, any form) and no "</think>". Checked on every
    prompt that is sent."""
    lower = model_response.lower()
    if "<think" in lower or "</think>" in lower:
        raise AssertionError("think tag found in the response sent to the judge")


def judge_response_text(task: str, response: str, finish_reason: str | None, reasoning_model: bool,
                        profile: Mapping[str, Any], variant: str, extract) -> tuple[str | None, str]:
    """(text to send, why) - text None means skipped_no_answer.

    `extract` is cognitive_calculator._extract_generative_response, passed in
    so this module does not import the metrics package."""
    stripped = strip_reasoning(response, finish_reason, reasoning_model)
    if stripped is None:
        return None, "cut_off_in_reasoning" if cut_off_in_reasoning(response, finish_reason, reasoning_model) else "empty"
    extracted = extract(response, profile)
    answer = extracted.get("answer")
    if task == "src":
        return (answer, "extracted") if answer else (None, "empty")
    if answer:
        explanation = extracted.get("ref_reasoning")
        text = f"Final answer: {answer}"
        if explanation:
            text += f"\n\nExplanation: {explanation}"
        return text, "extracted"
    if variant == "lenient":
        return stripped, "lenient_whole_response"
    return None, "no_final_answer_label"


def build_messages(prompt_cfg: Mapping[str, Any], context: str, model_response: str, ref_fields: Mapping[str, Any]) -> list[dict[str, str]]:
    user = _env.from_string(prompt_cfg["user_turn_template"]).render(
        case_context=context,
        model_response=model_response,
        reference_answer=ref_fields.get("answer", ""),
        reference_reasoning=ref_fields.get("ref_reasoning", ""),
        lower_limit=ref_fields.get("lower_limit"),
        upper_limit=ref_fields.get("upper_limit"),
    )
    return [{"role": "system", "content": prompt_cfg["system_prompt"]}, {"role": "user", "content": user}]
