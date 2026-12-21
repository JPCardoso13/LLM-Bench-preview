#!/bin/bash
# SLURM job body: vLLM serving, generation, judge pass and report. Submitted by
# slurm_orchestrator.sh, which passes the resource requests as sbatch flags and
# sets FRAMEWORK_DIR and WORKDIR (the experiment directory).

set -euo pipefail

SINGULARITY_BIN="${SINGULARITY_BIN:-$(command -v singularity || true)}"
if [[ -z "$SINGULARITY_BIN" ]]; then
    echo "Error: singularity is not available on PATH" >&2
    exit 127
fi

FRAMEWORK_DIR="${FRAMEWORK_DIR:?FRAMEWORK_DIR is not set - submit through slurm_orchestrator.sh}"
WORKDIR="${WORKDIR:?WORKDIR is not set - submit through slurm_orchestrator.sh}"
SIF="${SIF:?SIF is not set - path to the container image}"
cd "$WORKDIR"

# Namespaces outputs/ and logs/vllm/ per run. Set it to an earlier run's id to
# resume that run's judge pass with SKIP_GENERATION=1.
RUN_ID="${RUN_ID:-${SLURM_JOB_ID:-manual}}"
TELEMETRY_CONFIG="outputs/$RUN_ID/telemetry.yaml"

HF_CACHE_MODE="${HF_CACHE_MODE:-persistent}"
if [[ "$HF_CACHE_MODE" == "ephemeral" ]]; then
    job_tmp_root="${SLURM_TMPDIR:-$WORKDIR/tmp/slurm_${SLURM_JOB_ID:-manual}}"
    export HF_HOME="$job_tmp_root/huggingface"
else
    export HF_HOME="${HF_HOME:-$WORKDIR/.cache/huggingface}"
fi
mkdir -p "$HF_HOME"

HF_OFFLINE="${HF_OFFLINE:-0}"
if [[ "$HF_OFFLINE" == "1" ]]; then
    export HF_HUB_OFFLINE=1
    export TRANSFORMERS_OFFLINE=1
    export HF_DATASETS_OFFLINE=1
else
    export HF_HUB_OFFLINE=0
    export TRANSFORMERS_OFFLINE=0
    export HF_DATASETS_OFFLINE=0
fi

HF_EVICT_BETWEEN_MODELS="${HF_EVICT_BETWEEN_MODELS:-0}"

SERVE_PORT="${SERVE_PORT:-8000}"
RAY_PORT="${RAY_PORT:-6379}"
RUN_CONFIG="${RUN_CONFIG:-}"
GENERATION_SCRIPT="${GENERATION_SCRIPT:-$FRAMEWORK_DIR/scripts/orchestration/orchestrator.py}"
JUDGE_SCRIPT="${JUDGE_SCRIPT:-$FRAMEWORK_DIR/scripts/orchestration/llm_judge_run.py}"

extract_first_int() {
    local value="$1"
    local out
    out=$(echo "$value" | grep -oE '[0-9]+' | head -n1 || true)
    if [[ -z "$out" ]]; then
        echo "1"
    else
        echo "$out"
    fi
}

node_count=$(extract_first_int "${SLURM_NNODES:-${SLURM_JOB_NUM_NODES:-1}}")
gpus_per_node=$(extract_first_int "${SLURM_GPUS_ON_NODE:-${SLURM_GPUS_PER_NODE:-1}}")
multi_node=0
if [[ "$node_count" -gt 1 ]]; then
    multi_node=1
fi

mapfile -t nodes_array < <(scontrol show hostnames "$SLURM_JOB_NODELIST")

declare -a RAY_PIDS=()
declare -a TELEMETRY_PIDS=()

cleanup() {
    rc=$?
    if [[ "$HF_CACHE_MODE" == "ephemeral" ]]; then
        # The ephemeral cache is node-local, so every allocated node has its own copy.
        echo "Cleaning ephemeral Hugging Face cache on all ${#nodes_array[@]} allocated node(s): $HF_HOME"
        for node in "${nodes_array[@]}"; do
            timeout 120 srun --overlap --nodes=1 --ntasks=1 -w "$node" rm -rf "$HF_HOME" >/dev/null 2>&1 || true
        done
    fi
    if [[ ${#TELEMETRY_PIDS[@]} -gt 0 ]]; then
        echo "Stopping telemetry processes..."
        for pid in "${TELEMETRY_PIDS[@]}"; do
            kill "$pid" >/dev/null 2>&1 || true
        done
    fi
    if [[ ${#RAY_PIDS[@]} -gt 0 ]]; then
        echo "Stopping Ray processes..."
        for pid in "${RAY_PIDS[@]}"; do
            kill "$pid" >/dev/null 2>&1 || true
        done
    fi
    exit $rc
}
trap cleanup EXIT

# The container's environment, passed to every srun below.
# HF_HUB_DISABLE_XET: the hf-xet download client failed or hung on some repos.
singularity_exports="ALL,SINGULARITYENV_HF_HOME=$HF_HOME,SINGULARITYENV_HUGGINGFACE_HUB_CACHE=$HF_HOME/hub,SINGULARITYENV_HF_HUB_OFFLINE=$HF_HUB_OFFLINE,SINGULARITYENV_TRANSFORMERS_OFFLINE=$TRANSFORMERS_OFFLINE,SINGULARITYENV_HF_DATASETS_OFFLINE=$HF_DATASETS_OFFLINE,SINGULARITYENV_HF_OFFLINE=$HF_OFFLINE,SINGULARITYENV_HF_EVICT_BETWEEN_MODELS=$HF_EVICT_BETWEEN_MODELS,SINGULARITYENV_HF_HUB_DISABLE_XET=1,SINGULARITYENV_PYTORCH_ALLOC_CONF=expandable_segments:True,SINGULARITYENV_PYTHONPATH=$FRAMEWORK_DIR${PYTHONPATH:+:$PYTHONPATH},SINGULARITYENV_LLM_API_KEY=${LLM_API_KEY:-EMPTY},SINGULARITYENV_LLM_NODE_COUNT=$node_count,SINGULARITYENV_SERVE_PORT=$SERVE_PORT,SINGULARITYENV_RUN_CONFIG=$RUN_CONFIG,SINGULARITYENV_RUN_ID=$RUN_ID,SINGULARITYENV_RUN_MODELS=${RUN_MODELS:-},SINGULARITYENV_RUN_DATASETS=${RUN_DATASETS:-}${EVAL_OFFSET:+,SINGULARITYENV_EVAL_OFFSET=$EVAL_OFFSET},SINGULARITYENV_TELEMETRY_CONFIG=$TELEMETRY_CONFIG"
container=("$SINGULARITY_BIN" exec --nv -B "$FRAMEWORK_DIR" -B "$WORKDIR" --env-file .env "$SIF")

echo "Job $SLURM_JOB_ID on node $(hostname), nodes=${node_count}, gpus_per_node=${gpus_per_node}"

# Hostname, GPU and driver of every allocated node, for the run manifest.
mkdir -p "outputs/$RUN_ID"
for node in "${nodes_array[@]}"; do
    srun --overlap --nodes=1 --ntasks=1 -w "$node" bash -c \
        'echo "$(hostname) CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset} $(nvidia-smi --query-gpu=index,uuid,name,driver_version,memory.total --format=csv,noheader | tr "\n" ";")"' \
        >> "outputs/$RUN_ID/host_gpus.txt" 2>&1 || true
done

if [[ "$multi_node" -eq 1 ]]; then
    echo "Bootstrapping Ray cluster on allocated nodes..."
    head_node="${nodes_array[0]}"
    head_node_ip=$(srun --nodes=1 --ntasks=1 -w "$head_node" /bin/hostname --ip-address | awk '{print $1}')

    # VLLM_HOST_IP is set per node: Ray actors inherit the driver's
    # environment, and vLLM needs each node to report its own IP.
    srun --overlap --nodes=1 --ntasks=1 -w "$head_node" --export="${singularity_exports},SINGULARITYENV_CUDA_VISIBLE_DEVICES=0,SINGULARITYENV_VLLM_HOST_IP=$head_node_ip,SINGULARITYENV_LLM_BASE_URL=http://${head_node_ip}:${SERVE_PORT}/v1" \
        "${container[@]}" \
        ray start --head --node-ip-address="$head_node_ip" --port="$RAY_PORT" --num-gpus="$gpus_per_node" --block &
    RAY_PIDS+=("$!")
    sleep 8

    for ((i=1; i<${#nodes_array[@]}; i++)); do
        worker_node="${nodes_array[$i]}"
        worker_ip=$(srun --nodes=1 --ntasks=1 -w "$worker_node" /bin/hostname --ip-address | awk '{print $1}')

        srun --overlap --nodes=1 --ntasks=1 -w "$worker_node" --export="${singularity_exports},SINGULARITYENV_CUDA_VISIBLE_DEVICES=0,SINGULARITYENV_VLLM_HOST_IP=$worker_ip,SINGULARITYENV_LLM_BASE_URL=http://${head_node_ip}:${SERVE_PORT}/v1" \
            "${container[@]}" \
            ray start --address="${head_node_ip}:${RAY_PORT}" --node-ip-address="$worker_ip" --num-gpus="$gpus_per_node" --block &
        RAY_PIDS+=("$!")
        sleep 5
    done

    export RAY_ADDRESS="${head_node_ip}:${RAY_PORT}"
    export SINGULARITYENV_RAY_ADDRESS="$RAY_ADDRESS"
else
    echo "Single-node allocation detected; skipping Ray bootstrap."
fi

# Telemetry agents on every node.
telemetry_port=9101
declare -a TELEMETRY_ENDPOINTS=()
for node in "${nodes_array[@]}"; do
    node_ip=$(srun --nodes=1 --ntasks=1 -w "$node" /bin/hostname --ip-address | awk '{print $1}')
    TELEMETRY_ENDPOINTS+=("http://${node_ip}:${telemetry_port}")
    srun --overlap --nodes=1 --ntasks=1 -w "$node" --export="${singularity_exports}" \
        "${container[@]}" \
        python3 "$FRAMEWORK_DIR/scripts/telemetry/nvidia_smi_agent.py" --host 0.0.0.0 --port "$telemetry_port" --poll-interval-s 0.2 &
    TELEMETRY_PIDS+=("$!")
    sleep 2
done

{
    if [[ ${#TELEMETRY_ENDPOINTS[@]} -eq 0 ]]; then
        echo "telemetry:"
        echo "  enabled: false"
    else
        echo "telemetry:"
        echo "  enabled: true"
        echo "  collector: remote_http"
        echo "  timeout_s: 1.5"
        echo "  window_path: /window"
        echo "  endpoints:"
        for endpoint in "${TELEMETRY_ENDPOINTS[@]}"; do
            echo "    - ${endpoint}"
        done
        echo "  vllm_metrics:"
        echo "    enabled: true"
        echo "    poll_interval_s: 0.1"
    fi
} > "$TELEMETRY_CONFIG"

echo "Telemetry endpoints configured: ${#TELEMETRY_ENDPOINTS[@]} node(s)"
echo "Cache mode: ${HF_CACHE_MODE} | HF_HOME=${HF_HOME} | Offline=${HF_OFFLINE}"
echo "Run config: ${RUN_CONFIG}"

# SKIP_GENERATION=1 goes straight to the judge pass on outputs/<RUN_ID>/raw/.
# EXIT_CODE is set with `|| EXIT_CODE=$?` so that a failure does not end the
# script under `set -e`.
if [[ "${SKIP_GENERATION:-0}" == "1" ]]; then
    echo "SKIP_GENERATION=1: skipping generation, judging existing outputs/${RUN_ID}/raw/"
    EXIT_CODE=0
else
    if [[ -z "$RUN_CONFIG" && "$GENERATION_SCRIPT" == "$FRAMEWORK_DIR/scripts/orchestration/orchestrator.py" ]]; then
        echo "Error: RUN_CONFIG is not set" >&2
        exit 2
    fi
    echo "Running generation: $GENERATION_SCRIPT"
    EXIT_CODE=0
    srun --overlap --nodes=1 --ntasks=1 \
        --export="${singularity_exports}" \
        "${container[@]}" \
        python3 -u "$GENERATION_SCRIPT" || EXIT_CODE=$?
    echo "Generation exited with code: $EXIT_CODE"
fi
GENERATION_EXIT_CODE=$EXIT_CODE

if [[ "${SKIP_JUDGE:-0}" == "1" ]]; then
    echo "SKIP_JUDGE=1: skipping LLM-as-judge pass"
elif [[ "$EXIT_CODE" -eq 0 ]]; then
    JUDGE_ARGS="${JUDGE_ARGS:---judge-model ${JUDGE_MODEL_CONFIG:?Set JUDGE_MODEL_CONFIG, or JUDGE_ARGS for a custom JUDGE_SCRIPT}}"
    echo "Running LLM-as-judge pass: $JUDGE_SCRIPT $JUDGE_ARGS"
    JUDGE_EXIT_CODE=0
    srun --overlap --nodes=1 --ntasks=1 \
        --export="${singularity_exports}" \
        "${container[@]}" \
        python3 -u "$JUDGE_SCRIPT" ${JUDGE_ARGS} || JUDGE_EXIT_CODE=$?
    echo "Judge pass exited with code: $JUDGE_EXIT_CODE"
    EXIT_CODE=$JUDGE_EXIT_CODE
else
    echo "Skipping LLM-as-judge pass: generation did not exit cleanly"
fi

# Best-effort: a failed report does not change the exit code.
if [[ "$GENERATION_EXIT_CODE" -eq 0 ]]; then
    echo "Generating analysis report..."
    REPORT_EXIT_CODE=0
    srun --overlap --nodes=1 --ntasks=1 \
        --export="${singularity_exports}" \
        "${container[@]}" \
        python3 -u "$FRAMEWORK_DIR/scripts/analysis/generate_report.py" \
        --reports-dir "outputs/$RUN_ID/reports" --out-dir "outputs/$RUN_ID/analysis" || REPORT_EXIT_CODE=$?
    echo "Report generation exited with code: $REPORT_EXIT_CODE"
else
    echo "Skipping report generation: generation did not exit cleanly"
fi

exit $EXIT_CODE
