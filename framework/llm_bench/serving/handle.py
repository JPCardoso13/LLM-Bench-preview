from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class ServerHandle:
    """A model server the run talks to. `kind` is "vllm" for a server this
    framework launched, "external" for one given by base_url."""

    base_url: str
    mode: str
    kind: str
    process: subprocess.Popen[Any] | None = None
    log_path: Path | None = None
