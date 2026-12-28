import math
import time
from datetime import datetime
from typing import Any, List, Dict, Optional

from openai import OpenAI
from llm_bench.schemas import BenchmarkResult
from .base_backend import BaseBackend


class OpenAIBackend(BaseBackend):

    def __init__(
        self,
        model_id: str,
        base_url: str,
        api_key: str = "EMPTY",
        temperature: float = 0.0,
        max_tokens: int = 1024,
        extra_params: Optional[Dict[str, Any]] = None,
        stop_token_ids: Optional[List[int]] = None,
        top_logprobs: int = 0,
        store_prompt_token_ids: bool = False,
        vllm_api: bool = False,
    ):
        self._model_id = model_id
        self._base_url = base_url
        self._temperature = temperature
        self._max_tokens = max_tokens
        self._extra_params = extra_params or {}
        # vLLM's request extensions: the generated token IDs and stop_token_ids
        # (which vLLM adds to the model's own EOS ids). Other servers may
        # reject unknown fields, so they are sent only with vllm_api.
        self._vllm_api = vllm_api
        self._stop_token_ids = list(stop_token_ids) if stop_token_ids else []
        if self._stop_token_ids and not vllm_api:
            raise ValueError("stop_token_ids is a vLLM request field; it needs vllm_api")
        # Diagnostics only: the top-k alternatives at the last generated
        # position, and the prompt's token IDs.
        self._top_logprobs = int(top_logprobs)
        self._store_prompt_token_ids = store_prompt_token_ids

        self._client = OpenAI(
            base_url=base_url,
            api_key=api_key,
        )

    @property
    def backend_name(self) -> str:
        return "openai_compatible"

    @property
    def model_id(self) -> str:
        return self._model_id

    def _create_stream(self, messages: List[Dict[str, str]], max_tokens: int):
        # return_token_ids streams the generated token IDs (and the prompt's,
        # in the first chunk).
        extra_body: Dict[str, Any] = {"return_token_ids": True} if self._vllm_api else {}
        if self._stop_token_ids:
            extra_body["stop_token_ids"] = self._stop_token_ids
        optional = {"top_logprobs": self._top_logprobs} if self._top_logprobs else {}
        return self._client.chat.completions.create(
            model=self._model_id,
            messages=messages,
            temperature=self._temperature,
            max_tokens=max_tokens,
            stream=True,
            stream_options={"include_usage": True},
            logprobs=True,
            extra_body=extra_body,
            **optional,
            **self._extra_params,
        )

    def generate(
        self,
        messages: List[Dict[str, str]],
        sample_id: str,
        dataset: str,
        ref_fields: dict,
        grouping: dict,
    ) -> BenchmarkResult:

        user_prompt = "\n".join(
            m.get("content", "") for m in messages if m.get("role") == "user"
        ).strip()

        ttft_ms = None
        inter_token_latencies_ms = []
        chunks = []
        token_logprobs: List[float] = []
        completion_token_ids: List[int] = []
        prompt_token_ids: Optional[List[int]] = None
        last_top_logprobs = None
        last_token_time = None
        backend_metrics = {}

        request_start = time.perf_counter()

        stream = self._create_stream(messages, self._max_tokens)

        backend_metrics["max_tokens_configured"] = self._max_tokens
        backend_metrics["stop_token_ids"] = self._stop_token_ids

        for chunk in stream:
            now = time.perf_counter()

            chunk_prompt_ids = getattr(chunk, "prompt_token_ids", None)
            if chunk_prompt_ids is not None:
                prompt_token_ids = list(chunk_prompt_ids)

            if chunk.usage is not None:
                backend_metrics["usage"] = {
                    "prompt_tokens": chunk.usage.prompt_tokens,
                    "completion_tokens": chunk.usage.completion_tokens,
                    "total_tokens": chunk.usage.total_tokens,
                }
                continue

            if not chunk.choices:
                continue

            choice = chunk.choices[0]
            finish_reason = choice.finish_reason
            if finish_reason is not None:
                backend_metrics["finish_reason"] = finish_reason
                # The stop token ID (or stop string) that ended generation;
                # None when it ended on the model's EOS or the budget.
                backend_metrics["stop_reason"] = getattr(choice, "stop_reason", None)

            chunk_token_ids = getattr(choice, "token_ids", None)
            if chunk_token_ids:
                completion_token_ids.extend(chunk_token_ids)

            logprobs = choice.logprobs
            if logprobs is not None and logprobs.content:
                token_logprobs.extend(entry.logprob for entry in logprobs.content)
                if self._top_logprobs:
                    last_top_logprobs = [
                        {"token": alt.token, "logprob": alt.logprob}
                        for alt in (logprobs.content[-1].top_logprobs or [])
                    ]

            delta = chunk.choices[0].delta.content
            if delta is None:
                continue

            if ttft_ms is None:
                ttft_ms = (now - request_start) * 1000

            if last_token_time is not None:
                inter_token_latencies_ms.append((now - last_token_time) * 1000)

            last_token_time = now
            chunks.append(delta)

        backend_metrics["completion_token_ids"] = completion_token_ids
        if self._store_prompt_token_ids:
            backend_metrics["prompt_token_ids"] = prompt_token_ids
        if self._top_logprobs:
            backend_metrics["last_position_top_logprobs"] = last_top_logprobs

        if token_logprobs:
            mean_logprob = sum(token_logprobs) / len(token_logprobs)
            backend_metrics["perplexity"] = math.exp(-mean_logprob)

        total_latency_ms = (time.perf_counter() - request_start) * 1000
        response = "".join(chunks)
        usage = backend_metrics.get("usage")
        if not usage:
            raise RuntimeError("Backend did not return token usage; this benchmark expects usage to be present.")

        input_tokens = int(usage["prompt_tokens"])
        output_tokens = int(usage["completion_tokens"])

        return BenchmarkResult(
            sample_id=sample_id,
            dataset=dataset,
            prompt=user_prompt,
            response=response,
            total_latency_ms=total_latency_ms,
            ttft_ms=ttft_ms if ttft_ms is not None else total_latency_ms,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            inter_token_latencies_ms=inter_token_latencies_ms,
            backend_metrics=backend_metrics,
            ref_fields=ref_fields,
            grouping=grouping,
            model_id=self._model_id,
            backend=self.backend_name,
            timestamp=datetime.utcnow(),
        )
