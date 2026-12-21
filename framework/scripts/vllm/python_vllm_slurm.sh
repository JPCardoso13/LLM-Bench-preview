#!/bin/bash
# Submits python_vllm_pipeline.sh. Run with bash from the experiment directory:
#   bash <framework>/scripts/vllm/python_vllm_slurm.sh <python_script> [args...]
# Partition, account and other site settings come from sbatch's own
# environment variables (e.g. SBATCH_PARTITION, SBATCH_ACCOUNT).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export FRAMEWORK_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
export WORKDIR="${WORKDIR:-$PWD}"
export SIF="${SIF:?SIF is not set - path to the container image}"
export HF_OFFLINE="${HF_OFFLINE:-0}"

NODES="${NODES:-2}"
TIME_LIMIT="${TIME_LIMIT:-02:00:00}"

mkdir -p "$WORKDIR/logs/python_vllm/out" "$WORKDIR/logs/python_vllm/err"

sbatch \
    --job-name=python_vllm \
    --chdir="$WORKDIR" \
    --nodes="$NODES" \
    --time="$TIME_LIMIT" \
    --output="$WORKDIR/logs/python_vllm/out/python_vllm_%j.out" \
    --error="$WORKDIR/logs/python_vllm/err/python_vllm_%j.err" \
    "$SCRIPT_DIR/python_vllm_pipeline.sh" "$@"
