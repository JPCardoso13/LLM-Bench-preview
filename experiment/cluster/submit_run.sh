#!/bin/bash
# Submits run_job.sh. Run with bash from the experiment directory.
# Partition, account and other site settings come from sbatch's own
# environment variables (e.g. SBATCH_PARTITION, SBATCH_ACCOUNT).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export FRAMEWORK_DIR="$(cd "$SCRIPT_DIR/../../framework" && pwd)"
export WORKDIR="${WORKDIR:-$PWD}"
export SIF="${SIF:?SIF is not set - path to the container image}"
export HF_OFFLINE="${HF_OFFLINE:-0}"
export HF_CACHE_MODE="${HF_CACHE_MODE:-ephemeral}"
export HF_EVICT_BETWEEN_MODELS="${HF_EVICT_BETWEEN_MODELS:-1}"
# Node-local directory for the ephemeral Hugging Face cache.
export SLURM_TMPDIR="${SLURM_TMPDIR:-/tmp/llm-bench-hf-$$}"

NODES="${NODES:-2}"
TIME_LIMIT="${TIME_LIMIT:-03:00:00}"
EXCLUDE_NODES="${EXCLUDE_NODES:-}"

exclude_args=()
if [[ -n "$EXCLUDE_NODES" ]]; then
    exclude_args=(--exclude="$EXCLUDE_NODES")
fi

mkdir -p "$WORKDIR/logs/orchestration/out" "$WORKDIR/logs/orchestration/err"

sbatch \
    --job-name=llm_bench \
    --chdir="$WORKDIR" \
    --nodes="$NODES" \
    --time="$TIME_LIMIT" \
    "${exclude_args[@]}" \
    --output="$WORKDIR/logs/orchestration/out/llm_bench_%j.out" \
    --error="$WORKDIR/logs/orchestration/err/llm_bench_%j.err" \
    "$SCRIPT_DIR/run_job.sh"
