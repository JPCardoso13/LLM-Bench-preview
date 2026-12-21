#!/bin/bash
# Rebuilds results/ from the stored outputs and logs (no model calls). Run
# from the experiment directory, inside the container, with the framework
# on PYTHONPATH:
#   bash analysis/run_all.sh
set -euo pipefail

python3 analysis/kv_memory_llama.py --out outputs/llama_memory \
    outputs/{176443,176444,176447,176449,176452,176453,176456,176457,176458,176460,176461,176465}
python3 analysis/kv_memory_qwen.py --out outputs/qwen_memory

python3 analysis/stats.py --out results/stats
python3 analysis/export_verdicts.py results/judge_verdicts
for script in results_tables results_appendix judge_tables appendix_tables mcb_lenient_check timing_validation \
              serving_overhead truncation obl_corruption hf_transformers_compare figures; do
    python3 "analysis/$script.py" results/tables
done
