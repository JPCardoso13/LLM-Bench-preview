# Experiment: medical LLMs on a two-node GPU cluster

This folder holds the study we ran with LLM-Bench: what we ran, how we ran
it, and the results. For how the tool itself works, see the
[main README](../README.md).

## What was compared

Four models (plus one variant), each on three tasks with two datasets each:

| Model | Config |
|---|---|
| Llama-3-8B-Instruct | `llama3_8b_instruct` |
| OpenBioLLM-8B (a biomedical fine-tune of Llama-3-8B) | `llama3_openbiollm_8b` |
| Qwen3.6-27B (AWQ, dense, reasoning) | `qwen3_6_27b_awq_quanttrio` |
| Qwen3.6-35B-A3B (AWQ, mixture of experts, reasoning) | `qwen3_6_35b_a3b_awq_quanttrio` |
| OpenBioLLM-8B with plain-text prompts instead of the chat template | `llama3_openbiollm_8b_plain_bos` |

| Task | Type | Datasets (eval samples) | Few-shot examples |
|---|---|---|---|
| CDKR: closed-domain knowledge retrieval | multiple choice | MedQA (1,273), MedXpertQA (2,450) | 3 |
| OECR: open-ended clinical reasoning | free text | MedCaseReasoning (897), MedCalcBench (1,100) | 2 |
| SRC: summarization and reading comprehension | free text | MultiClinSum (1,000), PubMedSum (1,000) | 0 |

All model weights and datasets are pinned to a Hub commit in their configs.

## Setup

The cluster has two nodes, each with one 16 GB GPU (RTX 4060 Ti). No model
fits on one GPU, so every model runs tensor-parallel across both nodes
(TP=2), with vLLM using a Ray cluster spanning the two. Jobs run under
SLURM inside a Singularity container.

1. **Container.** From the repository root, run
   `docker build -f experiment/cluster/Dockerfile -t llm-bench .`, then
   convert the image to Singularity. Set `SIF` to the image path.
2. **Secrets.** Copy `.env.example` to `.env` and fill in `HF_TOKEN`. The
   Llama models are gated on the Hub.
3. **MultiClinSum** isn't on the Hub. Download `multiclinsum_test_en.zip`
   from [Zenodo record 17341582](https://zenodo.org/records/17341582)
   (CC-BY-4.0) and unzip it into `data/raw/multiclinsum_test_en/`, so that
   the text files end up in
   `data/raw/multiclinsum_test_en/multiclinsum_test_en/{fulltext,summaries}/`.
   Then run
   `python datasets/multiclinsum/create_dataset.py`, which writes the first
   10 documents as the few-shot pool and the next 1,000 as the eval set.
4. **MedCaseReasoning** is used as an open question, so its reference
   diagnoses were rewritten as short answers by Qwen3-32B
   (`datasets/medcasereasoning/format_diagnoses.py`). The result is
   included here (`formatted_diagnoses_*.jsonl`), because a rerun wouldn't
   reproduce it exactly.
5. *(Optional)* Pre-download the models and datasets:
   `bash cluster/download_hf_assets.sh`.

## Running

Everything runs from this folder.

```bash
# Generation and metrics: one SLURM job.
RUN_CONFIG=configs/runs/main.yaml SKIP_JUDGE=1 bash cluster/submit_run.sh

# We ran one job per model and dataset:
RUN_CONFIG=configs/runs/main.yaml RUN_MODELS=llama3_8b_instruct RUN_DATASETS=medqa SKIP_JUDGE=1 bash cluster/submit_run.sh

# LLM judge for the free-text tasks (gpt-oss-20b, also TP=2).
bash cluster/submit_python.sh judge/judge_protocol_run.py --out outputs/judge_protocol/full

# Rebuild results/ from the stored outputs (no model calls).
bash analysis/run_all.sh
```

- **Partition and account:** set them with `SBATCH_PARTITION` and
  `SBATCH_ACCOUNT`.
- **What `cluster/run_job.sh` does:** it starts Ray across the nodes and a
  GPU telemetry agent on each node. Then it runs generation, the judge (if
  enabled) and the report.
- **The vLLM launcher:** `cluster/vllm_launcher.py` wraps vLLM, because our
  container doesn't find the NVIDIA management library on its own.
- **Pointing scripts at new runs:** the judge and the analysis read the raw
  files of specific runs, named by our SLURM job IDs in
  `configs/judge/protocol_arms.yaml` and `analysis/final_runs.py`. For a new
  run, change those to your own.

## Things worth knowing

**The judge.** The published judge results come from
`judge/judge_protocol_run.py`, not the generic `llm_bench.cli.judge`. The
protocol (`judge/protocol.py`) fixes exactly what the judge sees:

- the test case only, never the few-shot examples (this is asserted);
- the response with the model's reasoning removed;
- for OECR, the final answer and explanation.

Responses with no answer aren't sent; they get the rubric's lowest labels.
Failed judge calls are marked unrated, never given a default label.

There are two variants:

- **strict:** the main one.
- **lenient:** also sends OECR responses that lack the "Final answer" label.

Every record carries a hash of the full judge configuration, and
`--dry-run` recomputes it without a GPU. Four files are part of that hash
and must not change: `configs/metrics/cognitive.generative*.yaml` and
`configs/prompts/judge/*_protocol.yaml`.

**Prompt formats.**

- **Llama models:** both use the same Llama-3 chat template file, so their
  prompts are byte-identical. OpenBioLLM ships without a template, and its
  model card says to use Llama-3 Instruct's.
- **OpenBioLLM's stop tokens:** its config lists only one end-of-text
  token, so all of Llama-3's end-of-turn tokens are sent as stop tokens
  with every request (see the comments in its model config).
- **The plain-text variant:** it measures how much the chat template
  affects OpenBioLLM.

**Budgets and context.**

- **Context windows:** 8,192 tokens for the Llama models, 16,384 for Qwen.
- **Completion budgets:** set per task in each model config. The Qwen
  models think in a `<think>` block first, so they get larger budgets.
- **Rejected prompts:** a prompt too long for the window is rejected and
  logged, not cut. On PubMedSum that removes 77 documents for the Llama
  models and 15 for Qwen.

**Timing.**

- **Llama runs:** prefix caching is off, so time to first token always
  includes the full prompt.
- **Inter-token latency:** leaves out vLLM's role chunk (see the main
  README).
- **Validation:** `validation/vllm_metrics_validation.py` checked the
  timings against vLLM's own metrics (`analysis/timing_validation.py`).
- **Memory in use:** vLLM reserves most of the GPU up front, so this is
  estimated from each request's KV cache (`analysis/kv_memory_*.py`).

**Side checks** (`checks/`):

- the all-reduce latency between the two nodes;
- OpenBioLLM served with HF Transformers instead of vLLM, to check whether
  the server causes its corrupted outputs;
- a zero-shot log-likelihood score on MedQA, for comparison with published
  accuracies.

## Results

`results/` is what `analysis/run_all.sh` produces:

| Folder | Content |
|---|---|
| `results/tables/` | Every reported table, as CSV, plus Markdown summaries (`results.md` is the main one). |
| `results/tables/figures/` | The figures. |
| `results/stats/` | Per-model intervals and the paired tests: exact McNemar or paired bootstrap, 10,000 resamples, Holm across the six model pairs. |
| `results/judge_verdicts/` | Every judge verdict, by sample ID. |

Raw model outputs, and tables that quote cases or responses, aren't
published, because they would redistribute the datasets. Rebuilding
`results/` therefore needs your own `outputs/` from a full run.
