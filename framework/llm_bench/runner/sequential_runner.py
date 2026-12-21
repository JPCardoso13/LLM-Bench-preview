import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from llm_bench.backends.base_backend import BaseBackend
from llm_bench.formatters.base_formatter import BaseFormatter
from llm_bench.schemas import BenchmarkResult, GenerativeSample, MCQSample
from llm_bench.telemetry.base_collector import TelemetryCollector
from llm_bench.telemetry.null_collector import NullTelemetryCollector
from llm_bench.utils.io import save_results

Sample = MCQSample | GenerativeSample


class SequentialRunner:

    def __init__(
        self,
        backend: BaseBackend,
        formatter: BaseFormatter,
        task_name: str,
        dataset_name: str,
        output_path: str | Path,
        num_fewshot: int = 0,
        fewshot_assignment: Optional[Dict[str, List[Sample]]] = None,
        flush_every: int = 10,
        telemetry_collector: Optional[TelemetryCollector] = None,
        max_consecutive_failures: int = 5,
        index_offset: int = 0,
        server_state: Optional[Dict[str, Any]] = None,
        rejected_path: Optional[str | Path] = None,
    ):
        self._backend = backend
        self._formatter = formatter
        self._task_name = task_name
        self._dataset_name = dataset_name
        self._output_path = Path(output_path)
        self._num_fewshot = num_fewshot
        # sample ID -> its few-shot examples, fixed ahead of time (see
        # fewshot_assignment.py); nothing is drawn here, so a resume, retry or
        # rejected sample cannot change another sample's examples.
        if num_fewshot > 0 and fewshot_assignment is None:
            raise ValueError("num_fewshot > 0 needs a fewshot_assignment")
        self._fewshot_assignment = fewshot_assignment or {}
        self._flush_every = flush_every
        self._telemetry_collector = telemetry_collector or NullTelemetryCollector()
        self._max_consecutive_failures = max_consecutive_failures
        # Position of samples[0] in the dataset's full eval list (eval_offset),
        # so sample_index stays the full-list position on a resumed run.
        self._index_offset = index_offset
        # Shared by every runner of one server start: counts the requests sent
        # to it, so the first one is flagged (is_first_request).
        self._server_state = server_state if server_state is not None else {}
        self._rejected_path = Path(rejected_path) if rejected_path else None
        self.rejected: List[Dict[str, Any]] = []

    def run(self, samples: List[Sample]) -> List[BenchmarkResult]:
        if self._output_path.exists():
            self._output_path.unlink()
        if self._rejected_path is not None and self._rejected_path.exists():
            self._rejected_path.unlink()
        self.rejected = []

        write_json_array = self._output_path.suffix.lower() == ".json"

        run_context = {
            "task_name": self._task_name,
            "dataset_name": self._dataset_name,
            "backend": self._backend.backend_name,
            "model_id": self._backend.model_id,
            "sample_count": len(samples),
        }
        self._telemetry_collector.start_run(run_context)

        results = []
        pending = []
        telemetry_warning_count = 0
        suppressed_warning_notice_printed = False
        consecutive_failures = 0
        failure_count = 0

        try:
            for local_i, sample in enumerate(samples):
                i = self._index_offset + local_i
                fewshot_examples = self._fewshot_for(sample)
                formatted_user_turn = self._formatter.format(sample, fewshot_examples)

                messages = [
                    {"role": "system", "content": self._formatter.system_prompt},
                    {"role": "user", "content": formatted_user_turn},
                ]

                ref_fields = self._extract_ref_fields(sample)
                grouping = self._extract_grouping(sample)

                request_context: Dict[str, Any] = {
                    "sample_id": sample.id,
                    "sample_index": i,
                    "dataset_name": self._dataset_name,
                    "task_name": self._task_name,
                    "sample_type": self._resolve_sample_type(sample),
                    "request_started_at_epoch_s": time.time(),
                    "request_started_at_perf_counter": time.perf_counter(),
                }
                self._telemetry_collector.before_request(request_context)

                is_first_request = self._server_state.get("requests_sent", 0) == 0
                self._server_state["requests_sent"] = self._server_state.get("requests_sent", 0) + 1

                try:
                    result = self._backend.generate(
                        messages=messages,
                        sample_id=sample.id,
                        dataset=self._dataset_name,
                        ref_fields=ref_fields,
                        grouping=grouping,
                    )
                except Exception as exc:
                    failure_count += 1
                    consecutive_failures += 1
                    self._record_rejected(sample.id, i, exc, is_first_request)
                    print(
                        f"WARNING generation failed sample_id={sample.id} "
                        f"dataset={self._dataset_name} "
                        f"({consecutive_failures} consecutive failures): {exc}"
                    )
                    if consecutive_failures >= self._max_consecutive_failures:
                        raise RuntimeError(
                            f"{consecutive_failures} consecutive generation failures "
                            f"on dataset={self._dataset_name} - this looks systemic "
                            "(backend unreachable or misconfigured), not per-sample "
                            f"bad data. Aborting rather than silently skipping the "
                            f"rest of the dataset. Last error: {exc}"
                        ) from exc
                    continue

                consecutive_failures = 0
                result.backend_metrics["is_first_request"] = is_first_request
                result.backend_metrics["sample_index"] = i

                request_context["request_finished_at_epoch_s"] = time.time()
                request_context["request_finished_at_perf_counter"] = time.perf_counter()
                request_context["request_duration_ms"] = (
                    request_context["request_finished_at_perf_counter"]
                    - request_context["request_started_at_perf_counter"]
                ) * 1000
                # Token counts let a collector size the KV cache this request held.
                request_context["input_tokens"] = result.input_tokens
                request_context["output_tokens"] = result.output_tokens
                request_context["total_tokens"] = (result.input_tokens or 0) + (result.output_tokens or 0)

                system_metrics = self._telemetry_collector.after_request(request_context)
                if system_metrics:
                    result.backend_metrics.setdefault("system", {}).update(system_metrics)

                if self._has_telemetry_issue(system_metrics):
                    telemetry_warning_count += 1
                    if telemetry_warning_count <= 3:
                        print(
                            "WARNING telemetry issue "
                            f"sample_id={sample.id}: {self._summarize_telemetry_issue(system_metrics)}"
                        )
                    elif not suppressed_warning_notice_printed:
                        print(
                            "WARNING additional telemetry issues detected; "
                            "further per-sample warnings are suppressed."
                        )
                        suppressed_warning_notice_printed = True

                results.append(result)
                pending.append(result)

                if len(pending) >= self._flush_every:
                    if write_json_array:
                        save_results(results, self._output_path)
                    else:
                        save_results(pending, self._output_path)
                    pending = []
                    print(f"Flushed results at sample {local_i + 1}/{len(samples)}")
        finally:
            run_summary = self._telemetry_collector.stop_run(run_context)
            if run_summary:
                print(f"Telemetry run summary: {run_summary}")

        if pending:
            if write_json_array:
                save_results(results, self._output_path)
            else:
                save_results(pending, self._output_path)

        print(
            f"Run complete. {len(results)}/{len(samples)} samples succeeded "
            f"({failure_count} generation failures), saved to {self._output_path}"
        )
        return results

    def _fewshot_for(self, sample: Sample) -> List[Sample]:
        if self._num_fewshot == 0:
            return []
        return self._fewshot_assignment[sample.id]

    def _record_rejected(self, sample_id: str, sample_index: int, exc: Exception, is_first_request: bool) -> None:
        record = {
            "sample_id": sample_id,
            "sample_index": sample_index,
            "dataset": self._dataset_name,
            "error_type": type(exc).__name__,
            "error": str(exc),
            "is_first_request": is_first_request,
            "timestamp_epoch_s": time.time(),
        }
        self.rejected.append(record)
        if self._rejected_path is not None:
            self._rejected_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self._rejected_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def _extract_ref_fields(self, sample: Sample) -> dict:
        if isinstance(sample, MCQSample):
            return {"answer_idx": sample.answer_idx}
        if isinstance(sample, GenerativeSample):
            fields = {"answer": sample.answer}
            if sample.ref_reasoning is not None:
                fields["ref_reasoning"] = sample.ref_reasoning
            # Numeric-range bounds (e.g. MedCalc-Bench's lower/upper limits)
            # are forwarded from metadata when present.
            for key in ("lower_limit", "upper_limit", "output_type"):
                if key in sample.metadata:
                    fields[key] = sample.metadata[key]
            return fields
        return {}

    def _resolve_sample_type(self, sample: Sample) -> str:
        if isinstance(sample, MCQSample):
            return "mcq"
        if isinstance(sample, GenerativeSample):
            return "generative"
        return "unknown"

    def _extract_grouping(self, sample: Sample) -> dict:
        grouping = getattr(sample, "grouping", {})
        return grouping if isinstance(grouping, dict) else {}

    def _has_telemetry_issue(self, system_metrics: Dict[str, Any]) -> bool:
        if not system_metrics:
            return False

        if system_metrics.get("node_errors"):
            return True

        if "sample_count" in system_metrics:
            return int(system_metrics.get("sample_count", 0)) == 0

        if "sample_count_total" in system_metrics:
            return int(system_metrics.get("sample_count_total", 0)) == 0

        return False

    def _summarize_telemetry_issue(self, system_metrics: Dict[str, Any]) -> str:
        node_errors = system_metrics.get("node_errors")
        if node_errors:
            first_error = node_errors[0]
            endpoint = first_error.get("endpoint", "unknown")
            message = first_error.get("error", "unknown error")
            return f"node_error endpoint={endpoint} error={message}"

        if "sample_count_total" in system_metrics:
            return "telemetry returned zero samples across nodes"

        if "sample_count" in system_metrics:
            return "telemetry returned zero samples"

        return "telemetry returned an unknown issue"