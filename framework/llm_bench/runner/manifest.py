"""The pieces of outputs/<RUN_ID>/manifest.json: code, package versions,
hosts and data revisions of a run."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import socket
import subprocess
from pathlib import Path
from typing import Any


def sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def package_versions() -> dict[str, Any]:
    versions: dict[str, Any] = {}
    for pkg in ("vllm", "torch", "openai", "transformers", "datasets", "bert-score"):
        try:
            versions[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            versions[pkg] = None
    try:
        import torch

        versions["cuda"] = torch.version.cuda
    except Exception:
        versions["cuda"] = None
    return versions


def framework_commit() -> dict[str, Any]:
    def git(*args: str) -> str:
        # rstrip only: porcelain lines start with a status column that may be a space.
        return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.rstrip()

    try:
        # sha256 of every modified or untracked file, so a run made on
        # uncommitted code still identifies the exact code it used.
        root = Path(git("rev-parse", "--show-toplevel"))
        changed = {}
        for line in git("status", "--porcelain", "--untracked-files=all").splitlines():
            path = line[3:].split(" -> ")[-1]
            changed[path] = sha256_file(root / path) if (root / path).is_file() else "deleted"
        return {"commit": git("rev-parse", "HEAD"), "uncommitted_files": changed}
    except Exception as exc:
        return {"commit": None, "error": str(exc)}


def host_info(run_dir: Path) -> dict[str, Any]:
    """Host, visible GPUs, and the per-node GPU list a launcher may write to
    <run_dir>/host_gpus.txt."""
    path = run_dir / "host_gpus.txt"
    return {
        "hostname": socket.gethostname(),
        "cuda_visible_devices": os.getenv("CUDA_VISIBLE_DEVICES"),
        "per_node_gpus": path.read_text(encoding="utf-8").splitlines() if path.exists() else None,
    }


def dataset_revisions(dataset_config_paths: list[str]) -> dict[str, Any]:
    import yaml

    out = {}
    for path in dataset_config_paths:
        cfg = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        source = cfg.get("source", {})
        entry: dict[str, Any] = {"config": path, "config_sha256": sha256_file(path)}
        if source.get("hub_path"):
            entry.update(hub_path=source["hub_path"], revision=source.get("revision"))
        files = source.get("data_files")
        if isinstance(files, dict):
            entry["data_files"] = {k: {"path": v, "sha256": sha256_file(v)} for k, v in files.items()}
        out[source.get("name", path)] = entry
    return out


def write_manifest(path: Path, manifest: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2, default=str) + "\n", encoding="utf-8")
