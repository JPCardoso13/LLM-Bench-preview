#!/bin/bash
# Caches the models and datasets named in configs/ into HF_HOME, in the
# container. Run from the experiment directory; arguments go to download_hf_assets.py.
set -euo pipefail

FRAMEWORK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SIF="${SIF:?SIF is not set - path to the container image}"
HF_HOME="${HF_HOME:-$PWD/.cache/huggingface}"

mkdir -p "$HF_HOME/hub" "$HF_HOME/datasets"

export SINGULARITYENV_HF_HOME="$HF_HOME"
export SINGULARITYENV_HUGGINGFACE_HUB_CACHE="$HF_HOME/hub"
export SINGULARITYENV_HF_HUB_CACHE="$HF_HOME/hub"
export SINGULARITYENV_HF_DATASETS_CACHE="$HF_HOME/datasets"
export SINGULARITYENV_HF_HUB_ENABLE_HF_TRANSFER="${HF_HUB_ENABLE_HF_TRANSFER:-1}"

echo "Downloading Hugging Face assets into: $HF_HOME"

singularity exec -B "$FRAMEWORK_DIR" -B "$PWD" --env-file .env "$SIF" \
    python3 "$FRAMEWORK_DIR/scripts/asset_caching/download_hf_assets.py" "$@"
