#!/bin/bash
# OpenBioLLM-8B with HF Transformers, tensor parallel over two nodes. Submit
# from the experiment directory with SIF set (partition/account via
# SBATCH_PARTITION, SBATCH_ACCOUNT):
#   sbatch checks/hf_transformers_check.sbatch
#SBATCH --job-name=hf_transformers_check
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=1
#SBATCH --time=06:00:00
#SBATCH --output=logs/hf_transformers_check_%j.out
set -euo pipefail
SIF="${SIF:?SIF is not set - path to the container image}"
head=$(scontrol show hostnames "$SLURM_JOB_NODELIST" | head -1)
head_ip=$(srun --nodes=1 --ntasks=1 -w "$head" hostname -I | awk '{print $1}')
export SINGULARITY_BIND="$PWD"
export SINGULARITYENV_HF_HOME="${HF_HOME:-$PWD/.cache/huggingface}" SINGULARITYENV_HF_HUB_DISABLE_XET=1
export SINGULARITYENV_PYTHONDONTWRITEBYTECODE=1
srun bash -c 'singularity exec --nv "'"$SIF"'" torchrun --nnodes=2 --nproc_per_node=1 \
  --node_rank=$SLURM_NODEID --master_addr='"$head_ip"' --master_port=29513 \
  checks/hf_transformers_check.py'
