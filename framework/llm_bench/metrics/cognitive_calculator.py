from __future__ import annotations

from collections import defaultdict
import re
import string
from typing import Any, Mapping

from rouge_score import rouge_scorer

from llm_bench.metrics.answer_extraction import clean_response_text, extract_mcq_answer_letter, is_unfinished_reasoning
from llm_bench.metrics.stats import aggregate_values, spearman_correlation
from llm_bench.schemas.benchmark_result import BenchmarkResult

_LEADING_NUMBER_PATTERN = re.compile(r"-?\d+\.?\d*")


def _extract_leading_number(text: str) -> float | None:
    match = _LEADING_NUMBER_PATTERN.search(text)
    if not match:
        return None
    try:
        return float(match.group())
    except ValueError:
        return None


def calculate_cognitive_metrics(
    results: list[BenchmarkResult],
    profile: Mapping[str, Any],
    reasoning_model: bool = False,
) -> dict[str, Any]:
    """Score one model's results on one task."""
    if not profile.get("enabled", True):
        return {
            "profile_id": profile.get("profile_id", "cognitive"),
            "scope": profile.get("scope", "cognitive"),
            "enabled": False,
            "sample_count": len(results),
            "groups": [],
        }

    groups: dict[str, list[BenchmarkResult]] = defaultdict(list)
    for result in results:
        groups[result.dataset].append(result)

    parse_failures: list[dict[str, Any]] = []
    ambiguous_extractions: list[dict[str, Any]] = []
    missing_ref_fields: list[dict[str, Any]] = []
    truncated: list[dict[str, Any]] = []
    shrunk_budget_truncated: list[dict[str, Any]] = []

    group_summaries = []
    for dataset, group_results in groups.items():
        group_summaries.append(
            _summarize_group(
                dataset=dataset,
                results=group_results,
                profile=profile,
                parse_failures=parse_failures,
                ambiguous_extractions=ambiguous_extractions,
                missing_ref_fields=missing_ref_fields,
                truncated=truncated,
                shrunk_budget_truncated=shrunk_budget_truncated,
                reasoning_model=reasoning_model,
            )
        )

    quality = _build_quality_summary(
        profile=profile,
        parse_failures=parse_failures,
        ambiguous_extractions=ambiguous_extractions,
        missing_ref_fields=missing_ref_fields,
        truncated=truncated,
        shrunk_budget_truncated=shrunk_budget_truncated,
    )

    fail_on_missing_ref_fields = bool(profile.get("quality_checks", {}).get("fail_on_missing_ref_fields", False))
    if fail_on_missing_ref_fields and quality["missing_ref_field_count"] > 0:
        raise ValueError(
            "Cognitive metrics failed: missing reference fields detected "
            f"({quality['missing_ref_field_count']} samples)."
        )

    return {
        "profile_id": profile.get("profile_id", "cognitive"),
        "scope": profile.get("scope", "cognitive"),
        "task_type": profile.get("task_type", "mcq"),
        "enabled": True,
        "sample_count": len(results),
        "groups": group_summaries,
        "quality": quality,
    }


def _summarize_group(
    dataset: str,
    results: list[BenchmarkResult],
    profile: Mapping[str, Any],
    parse_failures: list[dict[str, Any]],
    ambiguous_extractions: list[dict[str, Any]],
    missing_ref_fields: list[dict[str, Any]],
    truncated: list[dict[str, Any]],
    shrunk_budget_truncated: list[dict[str, Any]],
    reasoning_model: bool = False,
) -> dict[str, Any]:
    group_parse_failures: list[dict[str, Any]] = []
    group_ambiguous_extractions: list[dict[str, Any]] = []
    group_missing_ref_fields: list[dict[str, Any]] = []
    group_truncated: list[dict[str, Any]] = [
        {"sample_id": result.sample_id, "dataset": dataset}
        for result in results
        if result.backend_metrics.get("finish_reason") == "length"
    ]
    # Truncated with a max_tokens below the configured one.
    group_shrunk_budget_truncated: list[dict[str, Any]] = [
        {"sample_id": result.sample_id, "dataset": dataset}
        for result in results
        if result.backend_metrics.get("finish_reason") == "length"
        and result.backend_metrics.get("max_tokens_used") is not None
        and result.backend_metrics.get("max_tokens_configured") is not None
        and result.backend_metrics["max_tokens_used"] < result.backend_metrics["max_tokens_configured"]
    ]

    group_summary: dict[str, Any] = {
        "dataset": dataset,
        "sample_count": len(results),
        "metrics": {},
    }

    task_type = str(profile.get("task_type", "mcq")).lower()

    if task_type == "mcq":
        group_summary["metrics"]["mcq"] = _summarize_mcq_group(
            results=results,
            profile=profile,
            parse_failures=group_parse_failures,
            ambiguous_extractions=group_ambiguous_extractions,
            missing_ref_fields=group_missing_ref_fields,
            dataset=dataset,
            reasoning_model=reasoning_model,
        )
    elif task_type == "generative":
        group_summary["metrics"]["generative"] = _summarize_generative_group(
            results=results,
            profile=profile,
            parse_failures=group_parse_failures,
            missing_ref_fields=group_missing_ref_fields,
            dataset=dataset,
            reasoning_model=reasoning_model,
        )
    else:
        raise ValueError(f"Unsupported task_type: {task_type}")

    parse_failures.extend(group_parse_failures)
    ambiguous_extractions.extend(group_ambiguous_extractions)
    missing_ref_fields.extend(group_missing_ref_fields)
    truncated.extend(group_truncated)
    shrunk_budget_truncated.extend(group_shrunk_budget_truncated)

    group_summary["quality"] = {
        "parse_failure_count": len(group_parse_failures),
        "ambiguous_extraction_count": len(group_ambiguous_extractions),
        "missing_ref_field_count": len(group_missing_ref_fields),
        "truncated_count": len(group_truncated),
        "shrunk_budget_truncated_count": len(group_shrunk_budget_truncated),
    }

    if profile.get("enable_grouping", False):
        group_summary["group_by"] = _build_group_by_breakdown(
            results=results,
            profile=profile,
            task_type=task_type,
            dataset=dataset,
            reasoning_model=reasoning_model,
        )

    return group_summary


def _build_group_by_breakdown(
    results: list[BenchmarkResult],
    profile: Mapping[str, Any],
    task_type: str,
    dataset: str,
    reasoning_model: bool = False,
) -> dict[str, Any]:
    # Group-by fields come from each result's grouping dict (the dataset config's mapping.grouping).
    all_fields: set[str] = set()
    for result in results:
        all_fields.update(result.grouping.keys())

    breakdown: dict[str, Any] = {}
    for field in sorted(all_fields):
        buckets: dict[str, list[BenchmarkResult]] = defaultdict(list)
        for result in results:
            for value in result.grouping.get(field, []):
                buckets[value].append(result)

        values_summary: dict[str, Any] = {}
        for value, subset in buckets.items():
            if task_type == "mcq":
                values_summary[value] = _summarize_mcq_group(
                    results=subset,
                    profile=profile,
                    parse_failures=[],
                    ambiguous_extractions=[],
                    missing_ref_fields=[],
                    dataset=dataset,
                    include_diagnostics=False,
                    reasoning_model=reasoning_model,
                )
            elif task_type == "generative":
                values_summary[value] = _summarize_generative_group(
                    results=subset,
                    profile=profile,
                    parse_failures=[],
                    missing_ref_fields=[],
                    dataset=dataset,
                    include_diagnostics=False,
                    reasoning_model=reasoning_model,
                )

        breakdown[field] = values_summary

    return breakdown


def _build_similarity_scorer(metric_cfg: Mapping[str, Any]) -> tuple[Any, bool]:
    """Returns ((predicted, reference) -> score, is_multi_valued) for one similarity.metrics entry."""
    name = metric_cfg.get("name")
    if name == "exact_match":
        return (
            lambda predicted, reference: (
                1.0 if _normalize_text(predicted, metric_cfg) == _normalize_text(reference, metric_cfg) else 0.0
            ),
            False,
        )
    if name == "token_f1":
        return (
            lambda predicted, reference: _token_f1_score(
                _normalize_text(predicted, metric_cfg), _normalize_text(reference, metric_cfg)
            ),
            False,
        )
    if name == "rouge":
        variants = list(metric_cfg.get("variants", ["rouge1", "rouge2", "rougeL"]))
        scorer = rouge_scorer.RougeScorer(variants, use_stemmer=bool(metric_cfg.get("use_stemmer", True)))
        return (
            lambda predicted, reference: {
                variant: scorer.score(reference, predicted)[variant].fmeasure for variant in variants
            },
            True,
        )
    if name == "bertscore":
        return _build_bertscore_scorer(metric_cfg), True
    raise ValueError(f"Unsupported similarity metric: {name}")


def _build_bertscore_scorer(metric_cfg: Mapping[str, Any]):
    """BERTScore scorer. Model defaults to roberta-large; device auto-detects
    CUDA unless the config sets `device`.
    """
    from bert_score import BERTScorer

    model_type = str(metric_cfg.get("model_type", "roberta-large"))
    num_layers = metric_cfg.get("num_layers")
    # A pinned Hub commit is loaded from its local snapshot path. bert_score
    # looks the layer count and rescaling baseline up by model name, which a
    # path doesn't match, so both must then be given explicitly.
    if metric_cfg.get("model_revision"):
        from huggingface_hub import snapshot_download

        if num_layers is None or (metric_cfg.get("rescale_with_baseline") and not metric_cfg.get("baseline_path")):
            raise ValueError("bertscore with model_revision needs num_layers, and baseline_path when rescaling")
        model_type = snapshot_download(repo_id=model_type, revision=str(metric_cfg["model_revision"]))

    scorer = BERTScorer(
        model_type=model_type,
        num_layers=int(num_layers) if num_layers is not None else None,
        lang="en",
        device=metric_cfg.get("device"),
        rescale_with_baseline=bool(metric_cfg.get("rescale_with_baseline", False)),
        baseline_path=metric_cfg.get("baseline_path"),
    )

    def score(predicted: str, reference: str) -> dict[str, float]:
        precision, recall, f1 = scorer.score([predicted], [reference])
        return {
            "bertscore_precision": precision.item(),
            "bertscore_recall": recall.item(),
            "bertscore_f1": f1.item(),
        }

    return score


def _active_similarity_metrics(profile: Mapping[str, Any]) -> list[tuple[str, str, Any, bool]]:
    """(target, metric_name, scorer_fn, is_multi_valued) for every enabled
    entry in a profile's `similarity:` block.
    """
    similarity_cfg = profile.get("similarity", {})
    if not bool(similarity_cfg.get("enabled", True)):
        return []
    active_metrics: list[tuple[str, str, Any, bool]] = []
    for metric_cfg in similarity_cfg.get("metrics", []):
        if not bool(metric_cfg.get("enabled", True)):
            continue
        scorer_fn, is_multi_valued = _build_similarity_scorer(metric_cfg)
        active_metrics.append((metric_cfg["target"], metric_cfg["name"], scorer_fn, is_multi_valued))
    return active_metrics


def _missing_answer_policy(profile: Mapping[str, Any]) -> str:
    policy = str(profile.get("missing_answer_policy", "zero")).lower()
    if policy not in ("zero", "exclude"):
        raise ValueError(f"missing_answer_policy must be 'zero' or 'exclude', got {policy!r}")
    return policy


def _has_numeric_range_bounds(result: BenchmarkResult) -> bool:
    return result.ref_fields.get("lower_limit") is not None and result.ref_fields.get("upper_limit") is not None


def _aggregate_similarity_scores(
    scalar_scores: Mapping[tuple[str, str], list[float]],
    multi_valued_scores: Mapping[tuple[str, str], Mapping[str, list[float]]],
    missing_counts: Mapping[tuple[str, str], int] | None = None,
) -> dict[str, dict[str, Any]]:
    """Per-sample similarity scores -> {target: {metric_name: summary}}."""
    missing_counts = missing_counts or {}
    summary: dict[str, dict[str, Any]] = {}

    for (target, name), scores in scalar_scores.items():
        missing = missing_counts.get((target, name), 0)
        scores = list(scores) + [0.0] * missing
        summary_stats = aggregate_values(scores, ["mean", "min", "max"])
        summary_stats["evaluated_count"] = len(scores)
        summary_stats["missing_count"] = missing
        if name == "exact_match":
            summary_stats["correct_count"] = int(sum(scores))
            summary_stats["accuracy"] = (
                summary_stats["correct_count"] / summary_stats["evaluated_count"]
                if summary_stats["evaluated_count"] > 0
                else None
            )
        summary.setdefault(target, {})[name] = summary_stats

    for (target, name), variants in multi_valued_scores.items():
        missing = missing_counts.get((target, name), 0)
        variant_summaries: dict[str, Any] = {}
        for variant, scores in variants.items():
            scores = list(scores) + [0.0] * missing
            variant_summary = aggregate_values(scores, ["mean", "min", "max"])
            variant_summary["evaluated_count"] = len(scores)
            variant_summary["missing_count"] = missing
            variant_summaries[variant] = variant_summary
        summary.setdefault(target, {})[name] = variant_summaries

    return summary


def _summarize_generative_group(
    results: list[BenchmarkResult],
    profile: Mapping[str, Any],
    parse_failures: list[dict[str, Any]],
    missing_ref_fields: list[dict[str, Any]],
    dataset: str,
    include_diagnostics: bool = True,
    reasoning_model: bool = False,
) -> dict[str, Any]:
    active_metrics = _active_similarity_metrics(profile)

    include_parsing_summary = bool(profile.get("include_parsing_summary", True))
    # Word count of the extracted summary relative to the prompt; for summarization tasks.
    enable_compression = bool(profile.get("compression", False))
    reporting_cfg = profile.get("reporting", {})
    compression_ratios: list[float] = []

    numeric_range_cfg = profile.get("numeric_range", {})
    enable_numeric_range = bool(numeric_range_cfg.get("enabled", False))
    date_output_type_value = numeric_range_cfg.get("date_output_type_value", "date")
    numeric_range_evaluated = 0
    numeric_range_in_count = 0
    numeric_range_unparseable = 0
    numeric_range_no_bounds = 0

    # A reasoning model cut off before closing its <think> block has no
    # boundary for clean_response_text() to strip, so an answer-shaped line
    # inside its unfinished reasoning would otherwise be scored as output.
    # Such a response is treated as having no answer.
    unfinished_reasoning_as_missing = reasoning_model and bool(profile.get("unfinished_reasoning_as_missing", True))
    # "zero": a response with no extractable answer scores 0 on every
    # similarity metric and stays in the denominator, so means are over the
    # full dataset. "exclude": means are over answered responses only.
    zero_for_missing = _missing_answer_policy(profile) == "zero"
    missing_metric_counts: dict[tuple[str, str], int] = defaultdict(int)

    # (target, name) -> list of scores, for single-valued metrics (exact_match, token_f1).
    scalar_scores: dict[tuple[str, str], list[float]] = {
        (target, name): [] for target, name, _, is_multi_valued in active_metrics if not is_multi_valued
    }
    multi_valued_scores: dict[tuple[str, str], dict[str, list[float]]] = {
        (target, name): defaultdict(list) for target, name, _, is_multi_valued in active_metrics if is_multi_valued
    }

    evaluated_count = 0
    parsed_count = 0
    contaminated_count = 0
    per_sample_rows: list[dict[str, Any]] = []
    # sample_id -> target -> metric_name -> score, used to join with judge verdicts.
    all_sample_scores: dict[str, dict[str, Any]] = {}

    for result in results:
        ref_answer = str(result.ref_fields.get("answer", "")).strip()

        if not ref_answer:
            missing_ref_fields.append(
                {
                    "sample_id": result.sample_id,
                    "dataset": dataset,
                    "field": "ref_fields.answer",
                }
            )
            per_sample_rows.append(
                {
                    "sample_id": result.sample_id,
                    "dataset": dataset,
                    "status": "missing_ref_fields",
                    "missing_fields": ["ref_fields.answer"],
                }
            )
            continue

        if unfinished_reasoning_as_missing and is_unfinished_reasoning(
            result.response, result.backend_metrics.get("finish_reason")
        ):
            extracted = {"answer": None}
        else:
            extracted = _extract_generative_response(result.response, profile)
        predicted_answer = extracted.get("answer")
        answer_contaminated = bool(extracted.get("answer_contaminated", False))

        if predicted_answer is None:
            parse_failures.append(
                {
                    "sample_id": result.sample_id,
                    "dataset": dataset,
                    "status": "missing",
                    "missing_fields": ["answer"],
                }
            )
            per_sample_rows.append(
                {
                    "sample_id": result.sample_id,
                    "dataset": dataset,
                    "status": "parse_failure",
                    "missing_fields": ["answer"],
                }
            )
            if zero_for_missing:
                for target, name, _, _ in active_metrics:
                    if str(result.ref_fields.get(target, "")).strip():
                        missing_metric_counts[(target, name)] += 1
                if enable_numeric_range:
                    if _has_numeric_range_bounds(result):
                        numeric_range_evaluated += 1
                    else:
                        numeric_range_no_bounds += 1
            continue

        parsed_count += 1
        evaluated_count += 1
        if answer_contaminated:
            contaminated_count += 1

        compression_ratio = None
        if enable_compression:
            prompt_word_count = len(result.prompt.split())
            if prompt_word_count > 0:
                compression_ratio = len(predicted_answer.split()) / prompt_word_count
                compression_ratios.append(compression_ratio)

        numeric_in_range: bool | None = None
        if enable_numeric_range:
            lower_limit = result.ref_fields.get("lower_limit")
            upper_limit = result.ref_fields.get("upper_limit")
            if _has_numeric_range_bounds(result):
                output_type = result.ref_fields.get("output_type")
                if output_type == date_output_type_value:
                    numeric_in_range = predicted_answer.strip() == str(lower_limit).strip()
                else:
                    predicted_value = _extract_leading_number(predicted_answer)
                    try:
                        lower_value = float(lower_limit)
                        upper_value = float(upper_limit)
                    except (TypeError, ValueError):
                        lower_value = upper_value = None
                    if predicted_value is None or lower_value is None:
                        numeric_in_range = False
                        numeric_range_unparseable += 1
                    else:
                        numeric_in_range = lower_value <= predicted_value <= upper_value
                numeric_range_evaluated += 1
                if numeric_in_range:
                    numeric_range_in_count += 1
            elif zero_for_missing:
                numeric_range_no_bounds += 1

        sample_scores: dict[str, dict[str, Any]] = {}
        for target, name, scorer_fn, is_multi_valued in active_metrics:
            predicted = extracted.get(target)
            reference = str(result.ref_fields.get(target, "")).strip()
            if not reference:
                continue
            if not predicted:
                if zero_for_missing:
                    missing_metric_counts[(target, name)] += 1
                continue
            score = scorer_fn(predicted, reference)
            sample_scores.setdefault(target, {})[name] = score
            if is_multi_valued:
                for variant, value in score.items():
                    multi_valued_scores[(target, name)][variant].append(value)
            else:
                scalar_scores[(target, name)].append(score)

        if sample_scores:
            all_sample_scores[result.sample_id] = sample_scores

        # Composite score for worst/best examples: mean over the answer target's metrics.
        answer_scores = sample_scores.get("answer", {})
        per_metric_composites: list[float] = []
        for value in answer_scores.values():
            if isinstance(value, (int, float)):
                per_metric_composites.append(value)
            elif isinstance(value, dict) and value:
                numeric_values = [v for v in value.values() if isinstance(v, (int, float))]
                if numeric_values:
                    per_metric_composites.append(sum(numeric_values) / len(numeric_values))
        composite_score = sum(per_metric_composites) / len(per_metric_composites) if per_metric_composites else 0.0

        per_sample_rows.append(
            {
                "sample_id": result.sample_id,
                "dataset": dataset,
                "status": "ok",
                "scores": sample_scores,
                "format_ok": not answer_contaminated,
                "answer_contaminated": answer_contaminated,
                "composite_score": composite_score,
                "compression_ratio": compression_ratio,
                "numeric_in_range": numeric_in_range,
                "response_preview": _safe_preview(result.response, reporting_cfg),
                "reference_answer": _safe_preview(ref_answer, reporting_cfg),
                "extracted_preview": {
                    target: _safe_preview(value, reporting_cfg)
                    for target, value in extracted.items()
                    if target != "answer_contaminated" and isinstance(value, str)
                },
            }
        )

    format_summary: dict[str, Any] = {
        "parse_success_count": parsed_count,
        "parse_failure_count": len(parse_failures),
        "answer_contaminated_count": contaminated_count,
        "parse_success_rate": (parsed_count / len(results)) if results else None,
        "answer_clean_rate": (1.0 - (contaminated_count / parsed_count)) if parsed_count > 0 else None,
    }

    metrics_summary: dict[str, Any] = {}
    if include_parsing_summary:
        metrics_summary["format"] = format_summary

    for target, target_summary in _aggregate_similarity_scores(
        scalar_scores, multi_valued_scores, missing_metric_counts
    ).items():
        metrics_summary.setdefault(target, {}).update(target_summary)

    if enable_compression:
        compression_summary = aggregate_values(compression_ratios, ["mean", "min", "max"])
        compression_summary["evaluated_count"] = len(compression_ratios)
        metrics_summary["compression_ratio"] = compression_summary

    if enable_numeric_range and numeric_range_evaluated > 0:
        # Under the zero policy, a row in a bounded dataset that has no
        # bounds of its own can't be credited, so it counts as out of range.
        # A dataset with no bounds at all (evaluated_count 0) gets no block.
        if zero_for_missing:
            numeric_range_evaluated += numeric_range_no_bounds
        metrics_summary["numeric_range"] = {
            "evaluated_count": numeric_range_evaluated,
            "in_range_count": numeric_range_in_count,
            "pct_in_range": numeric_range_in_count / numeric_range_evaluated,
            "unparseable_count": numeric_range_unparseable,
            "no_bounds_count": numeric_range_no_bounds if zero_for_missing else 0,
        }

    summary = {
        "dataset": dataset,
        "sample_count": len(results),
        "metrics": metrics_summary,
    }

    # Per-sample detail only at the top-level group, not per group_by bucket.
    if include_diagnostics:
        summary["per_sample_scores"] = all_sample_scores
        diagnostics = _build_generative_diagnostics(per_sample_rows, reporting_cfg)
        if diagnostics:
            summary["diagnostics"] = diagnostics

    return summary


def _build_generative_diagnostics(rows: list[dict[str, Any]], cfg: Mapping[str, Any]) -> dict[str, Any]:
    if not cfg.get("enabled", False):
        return {}

    top_k_worst = int(cfg.get("top_k_worst", 20))
    top_k_best = int(cfg.get("top_k_best", 5))
    include_per_sample = bool(cfg.get("include_per_sample", False))
    per_sample_limit = int(cfg.get("per_sample_limit", 1000))

    ok_rows = [row for row in rows if row.get("status") == "ok"]
    sorted_ok = sorted(ok_rows, key=lambda row: float(row.get("composite_score", 0.0)))

    diagnostics: dict[str, Any] = {
        "configured": {
            "top_k_worst": top_k_worst,
            "top_k_best": top_k_best,
            "include_per_sample": include_per_sample,
            "per_sample_limit": per_sample_limit,
        },
        "worst_samples": sorted_ok[: max(0, top_k_worst)],
        "best_samples": list(reversed(sorted_ok[-max(0, top_k_best):])) if top_k_best > 0 else [],
    }

    if include_per_sample:
        diagnostics["per_sample"] = rows[: max(0, per_sample_limit)]

    return diagnostics


def _safe_preview(value: str | None, cfg: Mapping[str, Any]) -> str:
    if not cfg.get("include_text_preview", True):
        return ""

    text = str(value or "")
    max_chars = int(cfg.get("text_preview_chars", 220))
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "..."


def _extract_generative_response(response: str, profile: Mapping[str, Any]) -> dict[str, Any]:
    # A section name must match a similarity metric's target and a ref_fields key.
    cleaned = clean_response_text(response)
    extraction_cfg = profile.get("extraction", {})
    extracted: dict[str, Any] = {}
    for section_name, section_cfg in extraction_cfg.items():
        extracted[section_name] = _extract_section(cleaned, section_cfg)

    # Contamination and multiline handling apply to the answer section only.
    answer_cfg = extraction_cfg.get("answer", {})
    on_multiline = str(answer_cfg.get("on_multiline", "truncate_first_line"))
    contamination_markers = list(answer_cfg.get("contamination_markers", []))
    answer, answer_contaminated = _normalize_final_answer(extracted.get("answer"), on_multiline, contamination_markers)
    extracted["answer"] = answer
    extracted["answer_contaminated"] = answer_contaminated
    return extracted


def _extract_section(text: str, section_cfg: Mapping[str, Any]) -> str | None:
    # No pattern configured: no extraction is attempted.
    value = _extract_by_regex(text, section_cfg.get("pattern"))
    if value is None:
        return None
    if section_cfg.get("trim", True):
        value = value.strip()
    return value or None


def _normalize_final_answer(
    final_answer: str | None,
    on_multiline: str = "truncate_first_line",
    contamination_markers: list[str] | None = None,
) -> tuple[str | None, bool]:
    if final_answer is None:
        return None, False

    value = str(final_answer).strip()
    contaminated = False

    earliest_marker_match = None
    for marker in contamination_markers or []:
        marker_match = re.search(rf"(?is)\b{re.escape(marker)}\s*[:\-]", value)
        if marker_match and (earliest_marker_match is None or marker_match.start() < earliest_marker_match.start()):
            earliest_marker_match = marker_match

    if earliest_marker_match:
        contaminated = True
        value = value[: earliest_marker_match.start()].strip()

    if "\n" in value:
        contaminated = True
        if on_multiline == "join":
            # Long-form answers (e.g. summaries) span multiple lines legitimately;
            # join instead of discarding everything past the first line.
            value = " ".join(line.strip() for line in value.splitlines() if line.strip())
        elif on_multiline == "last_paragraph":
            paragraphs = [p.strip() for p in re.split(r"\n\s*\n", value) if p.strip()]
            value = paragraphs[-1] if paragraphs else value
        else:
            value = value.splitlines()[0].strip()

    value = value.strip().rstrip(". ")
    return (value or None), contaminated


def _extract_by_regex(text: str, pattern: str | None) -> str | None:
    if not pattern:
        return None
    match = re.search(pattern, text)
    if not match:
        return None
    if match.groups():
        candidate = match.group(1)
    else:
        candidate = match.group(0)
    return candidate


def _normalize_text(text: str | None, cfg: Mapping[str, Any]) -> str:
    value = str(text or "")
    if cfg.get("lowercase", False):
        value = value.lower()
    if cfg.get("strip_punctuation", False):
        value = value.translate(str.maketrans({char: " " for char in string.punctuation}))
    if cfg.get("normalize_whitespace", True):
        value = re.sub(r"\s+", " ", value).strip()
    return value


def _token_f1_score(prediction: str, reference: str) -> float:
    pred_tokens = prediction.split()
    ref_tokens = reference.split()
    if not pred_tokens and not ref_tokens:
        return 1.0
    if not pred_tokens or not ref_tokens:
        return 0.0

    pred_counts: dict[str, int] = defaultdict(int)
    for token in pred_tokens:
        pred_counts[token] += 1

    ref_counts: dict[str, int] = defaultdict(int)
    for token in ref_tokens:
        ref_counts[token] += 1

    overlap = 0
    for token, count in pred_counts.items():
        overlap += min(count, ref_counts.get(token, 0))

    precision = overlap / len(pred_tokens)
    recall = overlap / len(ref_tokens)
    if precision + recall == 0:
        return 0.0
    return 2.0 * precision * recall / (precision + recall)


def _summarize_mcq_group(
    results: list[BenchmarkResult],
    profile: Mapping[str, Any],
    parse_failures: list[dict[str, Any]],
    ambiguous_extractions: list[dict[str, Any]],
    missing_ref_fields: list[dict[str, Any]],
    dataset: str,
    include_diagnostics: bool = True,
    reasoning_model: bool = False,
) -> dict[str, Any]:
    mcq_cfg = profile.get("mcq", {})
    if not mcq_cfg.get("enabled", True):
        return {}

    enable_accuracy = bool(mcq_cfg.get("accuracy", True))
    enable_precision = bool(mcq_cfg.get("precision", True))
    enable_recall = bool(mcq_cfg.get("recall", True))
    enable_f1 = bool(mcq_cfg.get("f1", True))
    enable_label_bias = bool(mcq_cfg.get("label_bias", True))
    enable_parsing_summary = bool(profile.get("include_parsing_summary", True))
    reporting_cfg = profile.get("reporting", {})
    answer_patterns = list(profile.get("extraction", {}).get("answer_patterns", []))
    # Same handling as _summarize_generative_group. Accuracy, precision,
    # recall and F1 already count a missing answer as wrong over the full
    # dataset, so the missing-answer policy only affects similarity metrics.
    unfinished_reasoning_as_missing = reasoning_model and bool(profile.get("unfinished_reasoning_as_missing", True))
    zero_for_missing = _missing_answer_policy(profile) == "zero"
    missing_metric_counts: dict[tuple[str, str], int] = defaultdict(int)

    # Similarity metrics configured in an MCQ profile are scored on the extracted letter.
    active_metrics = _active_similarity_metrics(profile)
    scalar_scores: dict[tuple[str, str], list[float]] = {
        (target, name): [] for target, name, _, is_multi_valued in active_metrics if not is_multi_valued
    }
    multi_valued_scores: dict[tuple[str, str], dict[str, list[float]]] = {
        (target, name): defaultdict(list) for target, name, _, is_multi_valued in active_metrics if is_multi_valued
    }

    evaluated_count = 0
    correct_count = 0
    parsed_success_count = 0
    parse_failure_count = 0
    ambiguous_count = 0
    label_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0})
    # Predicted vs. reference letter distribution (positional or label bias).
    predicted_letter_counts: dict[str, int] = defaultdict(int)
    reference_letter_counts: dict[str, int] = defaultdict(int)
    per_sample_rows: list[dict[str, Any]] = []

    for result in results:
        ref_answer = str(result.ref_fields.get("answer_idx", "")).strip().upper()
        if not ref_answer:
            missing_ref_fields.append(
                {
                    "sample_id": result.sample_id,
                    "dataset": dataset,
                    "field": "ref_fields.answer_idx",
                }
            )
            per_sample_rows.append(
                {
                    "sample_id": result.sample_id,
                    "dataset": dataset,
                    "status": "missing_ref_fields",
                    "missing_fields": ["ref_fields.answer_idx"],
                }
            )
            continue

        if unfinished_reasoning_as_missing and is_unfinished_reasoning(
            result.response, result.backend_metrics.get("finish_reason")
        ):
            extraction = {"letter": None, "status": "missing", "candidates": []}
        else:
            extraction = extract_mcq_answer_letter(result.response, answer_patterns)
        status = extraction["status"]
        pred = extraction["letter"]

        for target, name, scorer_fn, is_multi_valued in active_metrics:
            if target != "answer":
                continue
            if pred is None:
                if zero_for_missing:
                    missing_metric_counts[(target, name)] += 1
                continue
            score = scorer_fn(pred, ref_answer)
            if is_multi_valued:
                for variant, value in score.items():
                    multi_valued_scores[(target, name)][variant].append(value)
            else:
                scalar_scores[(target, name)].append(score)

        label_stats.setdefault(ref_answer, {"tp": 0, "fp": 0, "fn": 0})

        if status == "success":
            parsed_success_count += 1
        elif status == "ambiguous":
            ambiguous_count += 1
            ambiguous_extractions.append(
                {
                    "sample_id": result.sample_id,
                    "dataset": dataset,
                    "candidates": extraction.get("candidates", []),
                }
            )
        else:
            parse_failure_count += 1
            parse_failures.append(
                {
                    "sample_id": result.sample_id,
                    "dataset": dataset,
                    "status": status,
                }
            )

        evaluated_count += 1
        reference_letter_counts[ref_answer] += 1
        if pred is not None:
            label_stats.setdefault(pred, {"tp": 0, "fp": 0, "fn": 0})
            predicted_letter_counts[pred] += 1

        is_correct = pred is not None and pred == ref_answer
        if is_correct:
            correct_count += 1
            label_stats[ref_answer]["tp"] += 1
        else:
            label_stats[ref_answer]["fn"] += 1
            if pred is not None:
                label_stats[pred]["fp"] += 1

        per_sample_rows.append(
            {
                "sample_id": result.sample_id,
                "dataset": dataset,
                "status": "ok",
                "correct": is_correct,
                "parse_status": status,
                "predicted_letter": pred,
                "reference_letter": ref_answer,
                "response_preview": _safe_preview(result.response, reporting_cfg),
            }
        )

    summary: dict[str, Any] = {}

    for target, target_summary in _aggregate_similarity_scores(
        scalar_scores, multi_valued_scores, missing_metric_counts
    ).items():
        summary[target] = target_summary

    if enable_accuracy:
        summary["accuracy"] = {
            "evaluated_count": evaluated_count,
            "correct_count": correct_count,
            "accuracy": (correct_count / evaluated_count) if evaluated_count > 0 else None,
        }

    if enable_precision or enable_recall or enable_f1:
        classification_summary = _build_mcq_classification_summary(label_stats)

        if enable_precision:
            summary["precision"] = classification_summary["precision"]

        if enable_recall:
            summary["recall"] = classification_summary["recall"]

        if enable_f1:
            summary["f1"] = classification_summary["f1"]

    if enable_label_bias:
        all_letters = sorted(set(predicted_letter_counts) | set(reference_letter_counts))
        predicted_total = sum(predicted_letter_counts.values())
        reference_total = sum(reference_letter_counts.values())
        summary["label_distribution"] = {
            "predicted": {letter: predicted_letter_counts.get(letter, 0) for letter in all_letters},
            "predicted_pct": {
                letter: (predicted_letter_counts.get(letter, 0) / predicted_total) if predicted_total > 0 else None
                for letter in all_letters
            },
            "reference": {letter: reference_letter_counts.get(letter, 0) for letter in all_letters},
            "reference_pct": {
                letter: (reference_letter_counts.get(letter, 0) / reference_total) if reference_total > 0 else None
                for letter in all_letters
            },
        }

    if enable_parsing_summary:
        summary["parsing"] = {
            "parsed_success_count": parsed_success_count,
            "parse_failure_count": parse_failure_count,
            "ambiguous_count": ambiguous_count,
            "parse_success_rate": (parsed_success_count / evaluated_count) if evaluated_count > 0 else None,
        }

    # Only at the top-level group.
    if include_diagnostics:
        diagnostics = _build_mcq_diagnostics(per_sample_rows, reporting_cfg)
        if diagnostics:
            summary["diagnostics"] = diagnostics

    return summary


def _build_mcq_diagnostics(rows: list[dict[str, Any]], cfg: Mapping[str, Any]) -> dict[str, Any]:
    if not cfg.get("enabled", False):
        return {}

    top_k_worst = int(cfg.get("top_k_worst", 20))
    top_k_best = int(cfg.get("top_k_best", 5))
    include_per_sample = bool(cfg.get("include_per_sample", False))
    per_sample_limit = int(cfg.get("per_sample_limit", 1000))

    ok_rows = [row for row in rows if row.get("status") == "ok"]
    # Incorrect (including unparseable) first.
    sorted_ok = sorted(ok_rows, key=lambda row: float(bool(row.get("correct"))))

    diagnostics: dict[str, Any] = {
        "configured": {
            "top_k_worst": top_k_worst,
            "top_k_best": top_k_best,
            "include_per_sample": include_per_sample,
            "per_sample_limit": per_sample_limit,
        },
        "worst_samples": sorted_ok[: max(0, top_k_worst)],
        "best_samples": list(reversed(sorted_ok[-max(0, top_k_best):])) if top_k_best > 0 else [],
    }

    if include_per_sample:
        diagnostics["per_sample"] = rows[: max(0, per_sample_limit)]

    return diagnostics


def _build_mcq_classification_summary(label_stats: Mapping[str, Mapping[str, int]]) -> dict[str, Any]:
    labels = sorted(label_stats.keys())

    per_label: dict[str, dict[str, Any]] = {}
    precision_values: list[float] = []
    recall_values: list[float] = []
    f1_values: list[float] = []

    for label in labels:
        stats = label_stats[label]
        tp = int(stats.get("tp", 0))
        fp = int(stats.get("fp", 0))
        fn = int(stats.get("fn", 0))

        precision_denominator = tp + fp
        recall_denominator = tp + fn
        precision = (tp / precision_denominator) if precision_denominator > 0 else 0.0
        recall = (tp / recall_denominator) if recall_denominator > 0 else 0.0
        f1_denominator = precision + recall
        f1 = (2.0 * precision * recall / f1_denominator) if f1_denominator > 0 else 0.0

        precision_values.append(precision)
        recall_values.append(recall)
        f1_values.append(f1)

        per_label[label] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            # Per-label precision, recall and F1.
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }

    return {
        "labels": labels,
        "average": "macro",
        "precision": {
            "value": (sum(precision_values) / len(precision_values)) if precision_values else None,
            "per_label": per_label,
        },
        "recall": {
            "value": (sum(recall_values) / len(recall_values)) if recall_values else None,
            "per_label": per_label,
        },
        "f1": {
            "value": (sum(f1_values) / len(f1_values)) if f1_values else None,
            "per_label": per_label,
        },
    }


def _get_field_value(result: BenchmarkResult, field_path: str) -> tuple[Any, bool]:
    current: Any = result
    for part in field_path.split("."):
        if isinstance(current, BenchmarkResult):
            if not hasattr(current, part):
                return None, False
            current = getattr(current, part)
        elif isinstance(current, Mapping):
            if part not in current:
                return None, False
            current = current[part]
        else:
            return None, False
    return current, True


def _build_quality_summary(
    profile: Mapping[str, Any],
    parse_failures: list[dict[str, Any]],
    ambiguous_extractions: list[dict[str, Any]],
    missing_ref_fields: list[dict[str, Any]],
    truncated: list[dict[str, Any]],
    shrunk_budget_truncated: list[dict[str, Any]],
) -> dict[str, Any]:
    quality_cfg = profile.get("quality_checks", {})
    return {
        "fail_on_missing_ref_fields": bool(quality_cfg.get("fail_on_missing_ref_fields", False)),
        "parse_failure_count": len(parse_failures),
        "ambiguous_extraction_count": len(ambiguous_extractions),
        "missing_ref_field_count": len(missing_ref_fields),
        "truncated_count": len(truncated),
        "shrunk_budget_truncated_count": len(shrunk_budget_truncated),
        "parse_failures": parse_failures[:200],
        "ambiguous_extractions": ambiguous_extractions[:200],
        "missing_ref_fields": missing_ref_fields[:200],
        "truncated": truncated[:200],
        "shrunk_budget_truncated": shrunk_budget_truncated[:200],
    }


def summarize_judge_group(judge_rows: list[Mapping[str, Any]], rubric: Mapping[str, Any]) -> dict[str, Any]:
    """Aggregate offline LLM-judge verdicts for one dataset group."""
    sample_count = len(judge_rows)
    parse_failure_count = sum(1 for row in judge_rows if not row.get("parse_ok", False))

    items: dict[str, Any] = {}
    for item_name, item_cfg in rubric.items():
        if not item_cfg.get("enabled", True):
            continue

        labels = list(item_cfg.get("labels", []))
        counts: dict[str, int] = {label: 0 for label in labels}
        scored_count = 0

        for row in judge_rows:
            label = row.get("scores", {}).get(item_name)
            if label is None:
                continue
            counts[label] = counts.get(label, 0) + 1
            scored_count += 1

        items[item_name] = {
            "labels": labels,
            "counts": counts,
            "percentages": {
                label: (count / scored_count) if scored_count > 0 else None
                for label, count in counts.items()
            },
            "scored_count": scored_count,
        }

    return {
        "sample_count": sample_count,
        "parse_failure_count": parse_failure_count,
        "parse_success_rate": ((sample_count - parse_failure_count) / sample_count) if sample_count > 0 else None,
        "items": items,
    }


def _flatten_target_scores(target_scores: Mapping[str, Any]) -> dict[str, float]:
    """{"token_f1": 0.6, "rouge": {"rouge1": 0.7, ...}} -> {"token_f1": 0.6,
    "rouge.rouge1": 0.7, ...}."""
    flat: dict[str, float] = {}
    for name, value in target_scores.items():
        if isinstance(value, dict):
            for variant, sub_value in value.items():
                if isinstance(sub_value, (int, float)):
                    flat[f"{name}.{variant}"] = sub_value
        elif isinstance(value, (int, float)):
            flat[name] = value
    return flat


def summarize_judge_agreement(
    judge_rows: list[Mapping[str, Any]],
    per_sample_scores: Mapping[str, Mapping[str, Any]],
    rubric: Mapping[str, Any],
    target: str = "answer",
) -> dict[str, Any]:
    """Spearman correlation between per-sample judge verdicts and automatic
    metric scores for the same target (default "answer").
    """
    judge_by_sample = {row["sample_id"]: row for row in judge_rows}

    agreement: dict[str, Any] = {}
    for item_name, item_cfg in rubric.items():
        if not item_cfg.get("enabled", True):
            continue
        labels = list(item_cfg.get("labels", []))
        label_rank = {label: i for i, label in enumerate(labels)}

        pairs_by_metric: dict[str, list[tuple[int, float]]] = defaultdict(list)
        for sample_id, target_scores in per_sample_scores.items():
            judge_row = judge_by_sample.get(sample_id)
            if judge_row is None:
                continue
            label = judge_row.get("scores", {}).get(item_name)
            if label is None or label not in label_rank:
                continue
            for metric_name, score in _flatten_target_scores(target_scores.get(target, {})).items():
                pairs_by_metric[metric_name].append((label_rank[label], score))

        if not pairs_by_metric:
            continue

        item_agreement: dict[str, Any] = {}
        for metric_name, pairs in pairs_by_metric.items():
            ordinals = [pair[0] for pair in pairs]
            scores = [pair[1] for pair in pairs]
            scores_by_label: dict[str, list[float]] = defaultdict(list)
            for ordinal, score in pairs:
                scores_by_label[labels[ordinal]].append(score)

            item_agreement[metric_name] = {
                "paired_count": len(pairs),
                "spearman": spearman_correlation(ordinals, scores),
                "mean_by_label": {
                    label: (sum(scores_by_label[label]) / len(scores_by_label[label])) if scores_by_label[label] else None
                    for label in labels
                },
            }
        agreement[item_name] = item_agreement

    return agreement
