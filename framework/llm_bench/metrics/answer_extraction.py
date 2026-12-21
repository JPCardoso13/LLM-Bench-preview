from __future__ import annotations

import re
from typing import Any


_THINK_BLOCK_PATTERN = re.compile(r"<think>.*?</think>", re.IGNORECASE | re.DOTALL)
_THINK_TAIL_PATTERN = re.compile(r"<think>.*$", re.IGNORECASE | re.DOTALL)
# Some chat templates emit only the closing "</think>". After the paired
# patterns above, everything up to the first dangling "</think>" is reasoning.
_THINK_DANGLING_CLOSE_PATTERN = re.compile(r"^.*?</think>", re.IGNORECASE | re.DOTALL)


def is_unfinished_reasoning(response: str, finish_reason: str | None) -> bool:
    """True when a reasoning model's response hit the token limit before its
    reasoning block closed. Such a response never reached an answer, and any
    answer-shaped text inside it is a draft from the reasoning, not output.
    Only meaningful for reasoning models; callers check that themselves.
    """
    return finish_reason == "length" and "</think>" not in response


def clean_response_text(text: str) -> str:
    """Remove think blocks and normalize whitespace for extraction."""
    cleaned = _THINK_BLOCK_PATTERN.sub(" ", text)
    cleaned = _THINK_TAIL_PATTERN.sub(" ", cleaned)
    cleaned = _THINK_DANGLING_CLOSE_PATTERN.sub(" ", cleaned)
    return cleaned.strip()


def extract_mcq_answer_letter(text: str, patterns: list[str]) -> dict[str, Any]:
    """Extract MCQ answer letter from model output using caller-supplied patterns.

    Args:
        text: raw model response.
        patterns: ordered regex patterns, each capturing the answer letter in
            group 1 (or matching the bare letter via group 0). Tried in order;
            every match across every pattern contributes a candidate. An empty
            list means no extraction is attempted - there is no built-in
            fallback pattern set.

    Returns a dictionary with:
    - letter: extracted answer letter or None
    - status: one of success | ambiguous | missing
    - candidates: ordered unique candidate letters found
    """
    cleaned = clean_response_text(text)

    candidates: list[str] = []
    seen: set[str] = set()

    for pattern in patterns:
        for match in re.findall(pattern, cleaned, re.IGNORECASE | re.MULTILINE):
            letter = str(match).upper()
            if letter not in seen:
                seen.add(letter)
                candidates.append(letter)

    if not candidates:
        return {
            "letter": None,
            "status": "missing",
            "candidates": [],
        }

    if len(candidates) == 1:
        return {
            "letter": candidates[0],
            "status": "success",
            "candidates": candidates,
        }

    return {
        "letter": None,
        "status": "ambiguous",
        "candidates": candidates,
    }


# Valid option letters per CDKR dataset, for the leading-letter rule below:
# MedQA-USMLE-4-options has A-D, MedXpertQA A-J.
LEADING_LETTER_OPTIONS = {"medqa": "ABCD", "medxpertqa": "ABCDEFGHIJ"}


def extract_leading_letter(text: str, valid_letters: str) -> str | None:
    """Secondary MCQ score, used only where the primary extractor
    (extract_mcq_answer_letter) returns no letter.

    Rule, on the response after think-stripping (clean_response_text) and
    whitespace stripping: optionally "(", then one of `valid_letters`
    (uppercase only), then ".", ")", ":", a newline, or end of text. A
    space after the letter does not count, so "A patient ..." is no answer.
    """
    pattern = r"\(?([" + re.escape(valid_letters) + r"])(?:[.):\n]|$)"
    m = re.match(pattern, clean_response_text(text))
    return m.group(1) if m else None
