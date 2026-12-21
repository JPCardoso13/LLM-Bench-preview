#!/bin/bash
# All-reduce latency between two nodes, one GPU each. Submit from the
# experiment directory with SIF set (partition/account via SBATCH_PARTITION,
# SBATCH_ACCOUNT):
#   sbatch checks/allreduce_bench.sbatch
#SBATCH --job-name=allreduce_bench
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=1
#SBATCH --time=00:20:00
#SBATCH --output=logs/allreduce_bench_%j.out
set -euo pipefail
SIF="${SIF:?SIF is not set - path to the container image}"
OUT="outputs/allreduce_bench_${SLURM_JOB_ID}.json"
MASTER=$(scontrol show hostnames "$SLURM_JOB_NODELIST" | head -1)
mkdir -p outputs
# Same transport as the vLLM runs: NCCL over TCP sockets, interface chosen by NCCL.
srun --export=ALL,NCCL_DEBUG=INFO singularity exec --nv -B "$PWD" "$SIF" \
  torchrun --nnodes=2 --nproc-per-node=1 --rdzv-backend=c10d --rdzv-endpoint="$MASTER:29511" \
  checks/allreduce_bench.py "$OUT"
srun bash -c 'for i in /sys/class/net/enp*; do echo "$(hostname) $(basename $i) $(cat $i/operstate) $(cat $i/speed 2>/dev/null) Mb/s"; done'
