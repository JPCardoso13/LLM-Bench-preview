from __future__ import annotations

import re
import threading
import time
from collections import deque
from statistics import mean
from typing import Any, Deque, Dict, List, Optional, Tuple
from urllib import request

from llm_bench.telemetry.base_collector import TelemetryCollector

# Gauges vLLM (v1 engine) exports on the API server's /metrics.
_GAUGES = {
    "vllm:kv_cache_usage_perc": "kv_cache_usage",
    "vllm:num_requests_running": "num_requests_running",
    "vllm:num_requests_waiting": "num_requests_waiting",
}
_LINE = re.compile(r"^(vllm:[a-z_]+)(?:\{[^}]*\})? ([-+0-9.eE]+|NaN)$")


def parse_metrics(text: str) -> Dict[str, float]:
    """Sum each gauge of interest over its label sets (one per engine)."""
    values: Dict[str, float] = {}
    for line in text.splitlines():
        m = _LINE.match(line)
        if m and m.group(1) in _GAUGES and m.group(2) != "NaN":
            key = _GAUGES[m.group(1)]
            values[key] = values.get(key, 0.0) + float(m.group(2))
    return values


class VllmMetricsTelemetryCollector(TelemetryCollector):
    """Polls the vLLM server's /metrics in a background thread and reports,
    per request, the KV-cache usage and queue depth seen during it.

    nvidia-smi only shows the memory vLLM reserved at startup
    (gpu_memory_utilization); the KV-cache usage is the part of that
    reservation that requests actually hold. vLLM shards the cache evenly
    across tensor-parallel ranks, so one usage fraction applies to every GPU.
    """

    def __init__(self, base_url: str, poll_interval_s: float = 0.5, timeout_s: float = 1.0, max_history_s: float = 3600.0):
        root = base_url[: -len("/v1")] if base_url.endswith("/v1") else base_url
        self._url = root.rstrip("/") + "/metrics"
        self._poll_interval_s = poll_interval_s
        self._timeout_s = timeout_s
        self._max_history_s = max_history_s
        self._samples: Deque[Tuple[float, Dict[str, float]]] = deque()
        self._errors = 0
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def start_run(self, run_context: Dict[str, Any]) -> None:
        self._stop.clear()
        self._thread = threading.Thread(target=self._poll, name="vllm-metrics-poll", daemon=True)
        self._thread.start()

    def before_request(self, request_context: Dict[str, Any]) -> None:
        return

    def after_request(self, request_context: Dict[str, Any]) -> Dict[str, Any]:
        # One poll at the end, so even a request shorter than the poll
        # interval has a sample taken while its blocks may still be held.
        self._sample_once()
        start = request_context["request_started_at_epoch_s"]
        end = request_context["request_finished_at_epoch_s"]
        with self._lock:
            window = [v for t, v in self._samples if start <= t <= end + self._poll_interval_s]
        summary: Dict[str, Any] = {"collector": "vllm_metrics", "sample_count": len(window)}
        usage = [100.0 * v["kv_cache_usage"] for v in window if "kv_cache_usage" in v]
        if usage:
            summary["kv_cache_usage_pct_max"] = max(usage)
            summary["kv_cache_usage_pct_avg"] = mean(usage)
        for key in ("num_requests_running", "num_requests_waiting"):
            vals = [v[key] for v in window if key in v]
            if vals:
                summary[f"{key}_max"] = max(vals)
        return summary

    def stop_run(self, run_context: Dict[str, Any]) -> Dict[str, Any]:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=5)
        return {"collector": "vllm_metrics", "url": self._url, "poll_errors": self._errors}

    def _poll(self) -> None:
        while not self._stop.wait(self._poll_interval_s):
            self._sample_once()

    def _sample_once(self) -> None:
        try:
            with request.urlopen(self._url, timeout=self._timeout_s) as r:
                values = parse_metrics(r.read().decode("utf-8"))
        except Exception:  # noqa: BLE001
            with self._lock:
                self._errors += 1
            return
        now = time.time()
        with self._lock:
            self._samples.append((now, values))
            while self._samples and self._samples[0][0] < now - self._max_history_s:
                self._samples.popleft()


MEMORY_NOTE = (
    "estimated_* fields are ESTIMATES: KV in use from the request's token count (exact for one request at a "
    "time with prefix caching off), node in-use = nvidia-smi reading - KV pool left empty. "
    "kv_in_use_mb_per_gpu_polled_peak is vLLM's own kv_cache_usage, polled while the request was in flight; "
    "requests shorter than a few polls can be missed (reads ~0)."
)


class CompositeTelemetryCollector(TelemetryCollector):
    """The per-node collector's output, unchanged, plus the vLLM metrics
    under "vllm" and, when the KV pool is known, the memory in use:

        kv_in_use_peak   = ceil(tokens / block_size) * block_size * kv_bytes_per_token_per_gpu
        estimated_in_use = nvidia_smi_used - (kv_pool - kv_in_use_peak)

    i.e. each node's reading minus the reserved KV cache this request left
    empty. The peak comes from the request's own token count (prompt +
    output), exact when one request runs at a time with prefix caching off;
    the polled kv_cache_usage is the direct measurement it is checked
    against, and the source of the peak when requests overlap. Activation
    workspace inside the reservation is invisible to both and counts as in
    use.
    """

    def __init__(
        self,
        node_collector: TelemetryCollector,
        vllm_collector: VllmMetricsTelemetryCollector,
        kv_memory: Optional[Dict[str, Any]] = None,
    ):
        self._node = node_collector
        self._vllm = vllm_collector
        self._kv = kv_memory if kv_memory and kv_memory.get("kv_pool_bytes_per_gpu") else None

    def start_run(self, run_context: Dict[str, Any]) -> None:
        self._node.start_run(run_context)
        self._vllm.start_run(run_context)

    def before_request(self, request_context: Dict[str, Any]) -> None:
        self._node.before_request(request_context)
        self._vllm.before_request(request_context)

    def after_request(self, request_context: Dict[str, Any]) -> Dict[str, Any]:
        out = dict(self._node.after_request(request_context) or {})
        vllm = self._vllm.after_request(request_context)
        out["vllm"] = vllm
        if self._kv is None:
            return out
        mib = 1024**2
        pool_mib = self._kv["kv_pool_bytes_per_gpu"] / mib
        tokens = request_context.get("total_tokens")
        overlapping = (vllm.get("num_requests_running_max") or 0) > 1 or (vllm.get("num_requests_waiting_max") or 0) > 0
        if tokens is not None and not overlapping:
            block = self._kv["block_size"]
            in_use_mib = -(-int(tokens) // block) * block * self._kv["kv_bytes_per_token_per_gpu"] / mib
            out["estimated_kv_in_use_source"] = "token_count"
        elif vllm.get("kv_cache_usage_pct_max") is not None:
            in_use_mib = pool_mib * vllm["kv_cache_usage_pct_max"] / 100.0
            out["estimated_kv_in_use_source"] = "vllm_metrics"
        else:
            return out
        unused_mib = pool_mib - in_use_mib
        out["kv_pool_mb_per_gpu"] = pool_mib
        out["estimated_kv_in_use_mb_per_gpu_peak"] = in_use_mib
        if vllm.get("kv_cache_usage_pct_max") is not None:
            out["kv_in_use_mb_per_gpu_polled_peak"] = pool_mib * vllm["kv_cache_usage_pct_max"] / 100.0
        nodes: List[Dict[str, Any]] = out.get("node_results") or ([out] if "gpu_memory_used_mb_max" in out else [])
        estimates = []
        for node in nodes:
            if "gpu_memory_used_mb_max" in node:
                node["estimated_in_use_mb_peak"] = float(node["gpu_memory_used_mb_max"]) - unused_mib
                estimates.append(node["estimated_in_use_mb_peak"])
        if estimates:
            out["estimated_in_use_mb_peak_cluster"] = max(estimates)
        out["memory_note"] = MEMORY_NOTE
        return out

    def stop_run(self, run_context: Dict[str, Any]) -> Dict[str, Any]:
        return {"node": self._node.stop_run(run_context), "vllm": self._vllm.stop_run(run_context)}
