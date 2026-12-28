# LLM-Bench

LLM-Bench runs language models on benchmark tasks and measures two things
for every request:

- **answer quality**: accuracy for multiple-choice questions; token F1,
  BERTScore and an optional LLM judge for free-text answers.
- **serving performance**: time to first token, latency between tokens,
  throughput, token counts and GPU memory.

It talks to any OpenAI-compatible server. If you don't give it a server, it
starts vLLM itself.

The repository has two parts:

| Folder | What it is |
|---|---|
| [`framework/`](framework/) | The tool: the `llm_bench` Python package. Nothing in it is tied to a model, a task or a cluster. |
| [`experiment/`](experiment/) | The study we ran with it: four models on three medical tasks, on a SLURM cluster. Its configs are also a complete working example. See [experiment/README.md](experiment/README.md). |

## Install

Python 3.10 or newer.

```bash
pip install -e "framework[viz]"          # the tool, plus the report figures
pip install -e "framework[viz,vllm]"     # also lets it start vLLM itself
```

Or put `framework/` on `PYTHONPATH`.

## How a run is described

Everything is YAML. Commands are run from the folder that holds `configs/`
(for the example, `experiment/`), and paths inside configs are relative to
that folder.

```
configs/
  runs/<run>.yaml        which tasks and which models to run
  models/<model>.yaml    one model: its Hub ID, or the server that already serves it
  tasks/<task>.yaml      one task: its datasets, its prompt, its metric profiles
  datasets/<name>.yaml   where a dataset comes from and how its fields map
  prompts/<task>.yaml    system prompt and Jinja templates for the question and the few-shot examples
  metrics/*.yaml         what to compute (systems metrics; MCQ or free-text quality; judge rubric)
  runtime/telemetry.yaml GPU sampling during the run
```

The run config names the tasks and models by file name:

```yaml
tasks: [cdkr]
models: [my_model]
eval_limit: 20        # samples per dataset; null = the whole split; default 5
```

A model config either points at a server that is already running:

```yaml
model_id: meta-llama/Meta-Llama-3-8B-Instruct
base_url: http://localhost:8000/v1
```

or leaves out `base_url`, and LLM-Bench starts vLLM with the settings in the
file: `revision`, `tensor_parallel_size`, `max_model_len`,
`gpu_memory_utilization`, `chat_template` and so on. See
`experiment/configs/models/` for examples. `max_tokens` can be one number or
one per task, and replaces the task's default budget.

There are two task types:

- `mcq` (multiple choice): the model answers with an option letter.
- `generative` (free text): the answer is scored against a reference.

Few-shot examples are fixed ahead of time, so every model sees the same
ones. `python -m llm_bench.cli.fewshot` writes one assignment file per
dataset, and the task config names that file.

## Running

```bash
cd experiment
RUN_CONFIG=configs/runs/<run>.yaml RUN_ID=my_run python -m llm_bench.cli.run
RUN_CONFIG=configs/runs/<run>.yaml RUN_ID=my_run python -m llm_bench.cli.judge --judge-model configs/models/<judge>.yaml
python -m llm_bench.cli.report --reports-dir outputs/my_run/reports --out-dir outputs/my_run/analysis
```

1. **`run`** serves each model once, sends every sample one request at a
   time, and then computes the metrics.
2. **`judge`** (optional) scores the saved free-text answers with a judge
   model, using the rubric in the task's metric profile.
3. **`report`** draws comparison figures and tables.

The run exits with a non-zero code if any task, model or dataset failed.

### Environment variables

| Variable | Use |
|---|---|
| `RUN_CONFIG` | The run config (required). |
| `RUN_ID` | Name of the output folder (default `manual`). |
| `RUN_MODELS`, `RUN_DATASETS` | Comma-separated names, to run part of a run config. |
| `EVAL_OFFSET` | Resume a single dataset from this sample. |
| `TELEMETRY_CONFIG` | Use this telemetry file instead of the task's. |
| `LLM_API_KEY` | API key for the server (default `EMPTY`). |
| `SERVE_PORT` | Port for a vLLM server that LLM-Bench starts (default 8000). |
| `VLLM_SERVER_CMD` | Command that replaces vLLM's server entry point, e.g. a wrapper script. |
| `RAY_ADDRESS` | Run vLLM across several nodes through this Ray cluster. |

A `.env` file in the working folder is read at start-up, e.g. for `HF_TOKEN`
(gated models) and `LLM_API_KEY`.

**Telemetry:** the default telemetry file samples the GPUs with `nvidia-smi`
on the machine running LLM-Bench, and reads vLLM's `/metrics`. If the model
runs elsewhere, or not on vLLM, point `TELEMETRY_CONFIG` at a file containing
`telemetry: {enabled: false}`. For GPUs on other machines, run
`python -m llm_bench.telemetry.gpu_agent` on each one and use the
`remote_http` collector.

## Outputs

Everything goes to `outputs/<RUN_ID>/`:

| Path | Content |
|---|---|
| `raw/<task>/<model>.json` | Every request: prompt, response, timings, token counts. |
| `reports/<task>/<model>/systems_summary.json` | Latency, throughput, tokens, memory, per dataset. |
| `reports/<task>/<model>/cognitive_summary.json` | Quality metrics per dataset and per subgroup, with judge results once judged. |
| `manifest.json` | What exactly ran: configs and their hashes, model and dataset revisions, package versions, hosts and GPUs. |
| `rejected/` | Samples whose request failed, with the error (e.g. a prompt too long for the context window). Five failures in a row stop the dataset. |
| `analysis/` | Figures and tables from `report`. |

A few definitions worth knowing:

- **Time to first token** is measured on the client: from sending the
  request to the first streamed chunk.
- **Inter-token latency** is the gap between consecutive streamed chunks.
  The first gap is left out. vLLM sends the message role as its own chunk,
  right before the first token, so that gap (about 0 ms) isn't a decoding
  step.
- **"Pooled" ITL** averages every gap of every request, so long answers
  weigh more. The per-request stats weigh each request equally.
