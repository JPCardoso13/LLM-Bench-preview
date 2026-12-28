### Architecture (config.json)

| Model | hidden_size | num_hidden_layers | full_attention_layers | linear_attention_layers | num_experts | experts_per_token | shared_expert | allreduces_per_layer | collectives_per_decoded_token |
|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 4096 | 32 | 32 | 0 | 0 | 0 | False | 2 | 66 |
| OpenBioLLM-8B (chat) | 4096 | 32 | 32 | 0 | 0 | 0 | False | 2 | 66 |
| Qwen3.6-27B | 5120 | 64 | 16 | 48 | 0 | 0 | False | 2 | 130 |
| Qwen3.6-35B-A3B | 2048 | 40 | 10 | 30 | 256 | 8 | True | 2 | 82 |

### Measured latency (final raw rows)

| Model | Task | requests | median TTFT ms | median ITL ms (pooled gaps) | median of per-request median ITL ms | decode tokens/s (1000/median ITL) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | cdkr | 3723 | 1,306.6 | 34.7 | 34.7 | 28.9 |
| Llama-3-8B-Instruct | oecr | 1997 | 1,283.5 | 35.2 | 35.2 | 28.4 |
| Llama-3-8B-Instruct | src | 1923 | 861.8 | 35.0 | 34.9 | 28.6 |
| OpenBioLLM-8B (chat) | cdkr | 3723 | 1,327.8 | 35.7 | 35.6 | 28.0 |
| OpenBioLLM-8B (chat) | oecr | 1997 | 1,280.7 | 35.1 | 35.0 | 28.5 |
| OpenBioLLM-8B (chat) | src | 1923 | 862.6 | 35.1 | 34.9 | 28.5 |
| Qwen3.6-27B | cdkr | 3723 | 3,738.8 | 49.8 | 49.7 | 20.1 |
| Qwen3.6-27B | oecr | 1997 | 3,654.3 | 50.1 | 50.0 | 20.0 |
| Qwen3.6-27B | src | 1985 | 2,492.5 | 50.0 | 49.9 | 20.0 |
| Qwen3.6-35B-A3B | cdkr | 3723 | 913.4 | 18.7 | 18.7 | 53.5 |
| Qwen3.6-35B-A3B | oecr | 1997 | 843.4 | 18.7 | 18.7 | 53.4 |
| Qwen3.6-35B-A3B | src | 1985 | 593.4 | 19.5 | 19.5 | 51.2 |

### All-reduce latency between two nodes (NCCL 2.27.5, torch 2.10.0+cu128, bf16, 500 timed calls)

| hidden size (model) | tokens | message size | median ms | p10 ms | p90 ms |
|---|---|---|---|---|---|
| 2048 (qwen35b_moe) | 1 | 4 KiB | 0.0950 | 0.0926 | 0.0974 |
| 2048 (qwen35b_moe) | 512 | 2,048 KiB | 1.9222 | 1.9037 | 1.9438 |
| 2048 (qwen35b_moe) | 2048 | 8,192 KiB | 7.4601 | 7.2816 | 7.6327 |
| 4096 (llama8b) | 1 | 8 KiB | 0.1080 | 0.1036 | 0.1173 |
| 4096 (llama8b) | 512 | 4,096 KiB | 3.7685 | 3.6900 | 3.8508 |
| 4096 (llama8b) | 2048 | 16,384 KiB | 14.6 | 14.6 | 14.7 |
| 5120 (qwen27b) | 1 | 10 KiB | 0.1233 | 0.1213 | 0.1265 |
| 5120 (qwen27b) | 512 | 5,120 KiB | 4.6907 | 4.5932 | 4.7914 |
| 5120 (qwen27b) | 2048 | 20,480 KiB | 18.2 | 18.1 | 18.2 |

### Estimated communication time per decoded token

| Model | Task | collectives per token | hidden size | 1-token all-reduce median ms | comm ms per token | median ITL ms | share | remainder ms |
|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | cdkr | 66 | 4096 | 0.1080 | 7.1300 | 34.7 | 20.6% | 27.5 |
| Llama-3-8B-Instruct | oecr | 66 | 4096 | 0.1080 | 7.1300 | 35.1 | 20.3% | 28.0 |
| Llama-3-8B-Instruct | src | 66 | 4096 | 0.1080 | 7.1300 | 35.0 | 20.4% | 27.8 |
| OpenBioLLM-8B (chat) | cdkr | 66 | 4096 | 0.1080 | 7.1300 | 35.8 | 19.9% | 28.6 |
| OpenBioLLM-8B (chat) | oecr | 66 | 4096 | 0.1080 | 7.1300 | 35.1 | 20.3% | 28.0 |
| OpenBioLLM-8B (chat) | src | 66 | 4096 | 0.1080 | 7.1300 | 35.0 | 20.3% | 27.9 |
| Qwen3.6-27B | cdkr | 130 | 5120 | 0.1233 | 16.0 | 49.8 | 32.2% | 33.7 |
| Qwen3.6-27B | oecr | 130 | 5120 | 0.1233 | 16.0 | 50.1 | 32.0% | 34.1 |
| Qwen3.6-27B | src | 130 | 5120 | 0.1233 | 16.0 | 50.0 | 32.1% | 34.0 |
| Qwen3.6-35B-A3B | cdkr | 82 | 2048 | 0.0950 | 7.7900 | 18.7 | 41.6% | 10.9 |
| Qwen3.6-35B-A3B | oecr | 82 | 2048 | 0.0950 | 7.7900 | 18.7 | 41.6% | 10.9 |
| Qwen3.6-35B-A3B | src | 82 | 2048 | 0.0950 | 7.7900 | 19.6 | 39.9% | 11.8 |

### TP=1 vs TP=2, Qwen2.5-3B-Instruct bf16

| Config | Dataset | n | same prompts as TP=1 | median TTFT ms | median ITL ms (pooled) | median total latency ms | median output tokens | identical responses vs TP=1 |
|---|---|---|---|---|---|---|---|---|
| TP=1 (1 node) | medcasereasoning | 100 | - | 258.3 | 23.2 | 6,570.1 | 270.5 | - |
| TP=2 (2 nodes) | medcasereasoning | 100 | 100 | 573.0 | 19.1 | 5,832.1 | 274.5 | 6 |

