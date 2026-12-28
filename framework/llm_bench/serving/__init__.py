"""Model servers. A model config with base_url points at a server that is
already running (any OpenAI-compatible API); without it the framework
launches vLLM for the model."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .handle import ServerHandle
from .vllm import start_vllm, stop_vllm


def start_server(
    model_cfg: dict[str, Any], model_name: str, port: int, logs_dir: str | Path, timeout_s: int
) -> ServerHandle:
    if model_cfg.get("base_url"):
        return ServerHandle(base_url=str(model_cfg["base_url"]).rstrip("/"), mode="external", kind="external")
    return start_vllm(model_cfg=model_cfg, model_name=model_name, port=port, logs_dir=logs_dir, timeout_s=timeout_s)


def stop_server(handle: ServerHandle | None) -> None:
    stop_vllm(handle)


__all__ = ["ServerHandle", "start_server", "stop_server", "start_vllm", "stop_vllm"]
