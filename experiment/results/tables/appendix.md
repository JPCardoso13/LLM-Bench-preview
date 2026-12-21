# Appendix tables

Same settings as results.md: 10,000 resamples, seed 20261105, percentile 95% CI, exact McNemar, Holm over the 6 model pairs.

## SRC rescaled BERTScore F1: all six pairs (paired bootstrap, Holm over 6)

CSV: `src_bertscore_pairs.csv`

| Dataset | Pair (x − y) | IDs | n | x | y | x − y | 95% CI low | 95% CI high | p (raw) | p (Holm) | adjustment |
|---|---|---|---|---|---|---|---|---|---|---|---|
| multiclinsum | Llama-3-8B-Instruct − OpenBioLLM-8B (chat) | common to all four | 1000 | 0.2200 | 0.2010 | 0.0190 | 0.0140 | 0.0241 | 0.0000 | 0.0000 | Holm over the 6 pairs |
| multiclinsum | Llama-3-8B-Instruct − Qwen3.6-27B | common to all four | 1000 | 0.2200 | 0.1642 | 0.0558 | 0.0504 | 0.0612 | 0.0000 | 0.0000 | Holm over the 6 pairs |
| multiclinsum | Llama-3-8B-Instruct − Qwen3.6-35B-A3B | common to all four | 1000 | 0.2200 | 0.1876 | 0.0324 | 0.0277 | 0.0371 | 0.0000 | 0.0000 | Holm over the 6 pairs |
| multiclinsum | OpenBioLLM-8B (chat) − Qwen3.6-27B | common to all four | 1000 | 0.2010 | 0.1642 | 0.0368 | 0.0304 | 0.0432 | 0.0000 | 0.0000 | Holm over the 6 pairs |
| multiclinsum | OpenBioLLM-8B (chat) − Qwen3.6-35B-A3B | common to all four | 1000 | 0.2010 | 0.1876 | 0.0134 | 0.0076 | 0.0191 | 0.0000 | 0.0000 | Holm over the 6 pairs |
| multiclinsum | Qwen3.6-27B − Qwen3.6-35B-A3B | common to all four | 1000 | 0.1642 | 0.1876 | -0.0234 | -0.0281 | -0.0190 | 0.0000 | 0.0000 | Holm over the 6 pairs |
| pubmedsum | Llama-3-8B-Instruct − OpenBioLLM-8B (chat) | common to all four | 923 | 0.0863 | 0.0191 | 0.0672 | 0.0584 | 0.0764 | 0.0000 | 0.0000 | Holm over the 6 pairs |
| pubmedsum | Llama-3-8B-Instruct − Qwen3.6-27B | common to all four | 923 | 0.0863 | 0.0529 | 0.0334 | 0.0287 | 0.0382 | 0.0000 | 0.0000 | Holm over the 6 pairs |
| pubmedsum | Llama-3-8B-Instruct − Qwen3.6-35B-A3B | common to all four | 923 | 0.0863 | 0.0556 | 0.0307 | 0.0260 | 0.0354 | 0.0000 | 0.0000 | Holm over the 6 pairs |
| pubmedsum | OpenBioLLM-8B (chat) − Qwen3.6-27B | common to all four | 923 | 0.0191 | 0.0529 | -0.0338 | -0.0435 | -0.0244 | 0.0000 | 0.0000 | Holm over the 6 pairs |
| pubmedsum | OpenBioLLM-8B (chat) − Qwen3.6-35B-A3B | common to all four | 923 | 0.0191 | 0.0556 | -0.0365 | -0.0458 | -0.0275 | 0.0000 | 0.0000 | Holm over the 6 pairs |
| pubmedsum | Qwen3.6-27B − Qwen3.6-35B-A3B | common to all four | 923 | 0.0529 | 0.0556 | -0.0027 | -0.0057 | 0.0002 | 0.0720 | 0.0720 | Holm over the 6 pairs |
| pubmedsum | Qwen3.6-27B − Qwen3.6-35B-A3B | all shared by the pair | 985 | 0.0521 | 0.0545 | -0.0024 | -0.0052 | 0.0005 | 0.0988 | 0.0988 | Holm over the 6 pairs, this pair's p substituted |

_The pre-specified primary metric for SRC is token-F1; BERTScore was secondary and unadjusted, so Holm here is post hoc. Raw values equal stats.json._

## PubMedSum: cut-off vs complete summaries, with BERTScore

CSV: `pubmedsum_cutoff_bertscore.csv`

| Arm | group | n | share | token-F1 | CI low | CI high | BERTScore F1 | CI low | CI high | faithfulness Excellent | CI low | CI high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OpenBioLLM-8B (chat) | cut off (budget reached) | 125 | 0.1354 | 0.3649 | 0.3478 | 0.3817 | -0.0550 | -0.0794 | -0.0335 | 0.4000 | 0.3200 | 0.4880 |
| OpenBioLLM-8B (chat) | complete | 798 | 0.8646 | 0.3598 | 0.3512 | 0.3683 | 0.0307 | 0.0200 | 0.0413 | 0.5351 | 0.5000 | 0.5702 |
| Llama-3-8B-Instruct | cut off (budget reached) | 6 | 0.0065 | 0.2170 | 0.1207 | 0.3026 | -0.1758 | -0.3208 | -0.0529 | 0.6667 | 0.3333 | 1.0000 |
| Llama-3-8B-Instruct | complete | 917 | 0.9935 | 0.4297 | 0.4228 | 0.4367 | 0.0880 | 0.0813 | 0.0945 | 0.5758 | 0.5442 | 0.6074 |
| OpenBioLLM-8B (plain) | cut off (budget reached) | 32 | 0.0347 | 0.3511 | 0.3109 | 0.3924 | -0.0503 | -0.0880 | -0.0103 | 0.5000 | 0.3125 | 0.6875 |
| OpenBioLLM-8B (plain) | complete | 891 | 0.9653 | 0.3853 | 0.3793 | 0.3913 | 0.0816 | 0.0745 | 0.0888 | 0.5522 | 0.5185 | 0.5847 |

_Token-F1 and faithfulness columns are the same numbers as pubmedsum_cutoff.csv._

## Rank order by BERTScore and token-F1

CSV: `src_rank_order.csv`

| Dataset | IDs | measure | 1st | 2nd | 3rd | 4th | same order as BERTScore |
|---|---|---|---|---|---|---|---|
| multiclinsum | each arm's full set | BERTScore | Llama-3-8B-Instruct (0.2200) | OpenBioLLM-8B (chat) (0.2010) | Qwen3.6-35B-A3B (0.1876) | Qwen3.6-27B (0.1642) |  |
| multiclinsum | each arm's full set | token-F1 | Llama-3-8B-Instruct (0.4030) | OpenBioLLM-8B (chat) (0.3863) | Qwen3.6-35B-A3B (0.3649) | Qwen3.6-27B (0.3314) | True |
| multiclinsum | IDs common to all four | BERTScore | Llama-3-8B-Instruct (0.2200) | OpenBioLLM-8B (chat) (0.2010) | Qwen3.6-35B-A3B (0.1876) | Qwen3.6-27B (0.1642) |  |
| multiclinsum | IDs common to all four | token-F1 | Llama-3-8B-Instruct (0.4030) | OpenBioLLM-8B (chat) (0.3863) | Qwen3.6-35B-A3B (0.3649) | Qwen3.6-27B (0.3314) | True |
| pubmedsum | each arm's full set | BERTScore | Llama-3-8B-Instruct (0.0863) | Qwen3.6-35B-A3B (0.0545) | Qwen3.6-27B (0.0521) | OpenBioLLM-8B (chat) (0.0191) |  |
| pubmedsum | each arm's full set | token-F1 | Llama-3-8B-Instruct (0.4283) | Qwen3.6-35B-A3B (0.3814) | Qwen3.6-27B (0.3712) | OpenBioLLM-8B (chat) (0.3605) | True |
| pubmedsum | IDs common to all four | BERTScore | Llama-3-8B-Instruct (0.0863) | Qwen3.6-35B-A3B (0.0556) | Qwen3.6-27B (0.0529) | OpenBioLLM-8B (chat) (0.0191) |  |
| pubmedsum | IDs common to all four | token-F1 | Llama-3-8B-Instruct (0.4283) | Qwen3.6-35B-A3B (0.3805) | Qwen3.6-27B (0.3706) | OpenBioLLM-8B (chat) (0.3605) | True |

## GPU memory per model load (per GPU; TP=2, one GPU per node)

CSV: `memory_per_load.csv`

| Arm | job (model load) | dataset | weights GiB | KV pool GiB | KV pool tokens | bytes per KV token | CUDA graphs GiB | CUDA graphs | est. in use GiB (mean) | reserved GiB (nvidia-smi max) | KV in use GiB (mean) | coverage and source of the in-use value |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 176443 | medqa | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.2210 | 14.6 | 0.0553 | 1273/1273 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| Llama-3-8B-Instruct | 176444 | medxpertqa | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.3780 | 14.6 | 0.1408 | 2450/2450 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| Llama-3-8B-Instruct | 176449 | medcasereasoning | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.3080 | 14.6 | 0.1104 | 897/897 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| Llama-3-8B-Instruct | 176453 | medcalcbench | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.4270 | 14.6 | 0.1908 | 1100/1100 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| Llama-3-8B-Instruct | 176456 | multiclinsum | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.2850 | 14.6 | 0.0693 | 1000/1000 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| Llama-3-8B-Instruct | 176457 | pubmedsum | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.4560 | 14.6 | 0.2190 | 923/923 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| OpenBioLLM-8B (chat) | 176447 | medqa | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.2240 | 14.6 | 0.0580 | 1273/1273 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| OpenBioLLM-8B (chat) | 176452 | medxpertqa | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.4030 | 14.6 | 0.1662 | 2450/2450 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| OpenBioLLM-8B (chat) | 176458 | medcasereasoning | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.3090 | 14.6 | 0.1116 | 897/897 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| OpenBioLLM-8B (chat) | 176460 | medcalcbench | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.4310 | 14.6 | 0.1945 | 1100/1100 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| OpenBioLLM-8B (chat) | 176461 | multiclinsum | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.2840 | 14.6 | 0.0681 | 1000/1000 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| OpenBioLLM-8B (chat) | 176465 | pubmedsum | 7.4800 | 6.3800 | 104528 | 65536 | 0.1500 | on (FULL_AND_PIECEWISE) | 8.4550 | 14.6 | 0.2176 | 923/923 requests; reconstructed after the run from token counts, validated against vLLM's logged KV usage |
| Qwen3.6-27B | 175452 | medqa | 9.9100 | 2.6100 | 21168 | 132392 | 0.3000 | on (FULL_AND_PIECEWISE) | 11.1 | 13.5 | 0.1405 | 1273/1273 requests; ESTIMATED from vLLM's logged KV usage (~10 s samples, per-request peak) |
| Qwen3.6-27B | 175452 | medxpertqa | 9.9100 | 2.6100 | 21168 | 132392 | 0.3000 | on (FULL_AND_PIECEWISE) | – | – | – | 0/2450 requests; log overwritten by a later job reusing the run ID |
| Qwen3.6-27B | 175452_oecr_src | medcalcbench | 9.9100 | 2.6100 | 21168 | 132392 | 0.3000 | on (FULL_AND_PIECEWISE) | – | – | – | 0/1100 requests; log overwritten by a later job reusing the run ID |
| Qwen3.6-27B | 175452_oecr_src | medcasereasoning | 9.9100 | 2.6100 | 21168 | 132392 | 0.3000 | on (FULL_AND_PIECEWISE) | 11.3 | 13.6 | 0.2579 | 167/897 requests; ESTIMATED from vLLM's logged KV usage (~10 s samples, per-request peak) |
| Qwen3.6-27B | 175452_oecr_src | pubmedsum | 9.9100 | 2.6100 | 21168 | 132392 | 0.3000 | on (FULL_AND_PIECEWISE) | – | – | – | 0/985 requests; log overwritten by a later job reusing the run ID |
| Qwen3.6-27B | 175452_oecr_src | multiclinsum | 9.9100 | 2.6100 | 21168 | 132392 | 0.3000 | on (FULL_AND_PIECEWISE) | 11.2 | 13.6 | 0.1913 | 260/1000 requests; ESTIMATED from vLLM's logged KV usage (~10 s samples, per-request peak) |
| Qwen3.6-35B-A3B | 175575 | medqa | 11.2 | 1.3300 | 33792 | 42261 | 0.3200 | on (FULL_AND_PIECEWISE) | 10.8 | 13.7 | 0.0509 | 262/1273 requests; ESTIMATED from vLLM's logged KV usage (~10 s samples, per-request peak) |
| Qwen3.6-35B-A3B | 175575 | medxpertqa | 11.2 | 1.3300 | 33792 | 42261 | 0.3200 | on (FULL_AND_PIECEWISE) | 12.4 | 13.7 | 0.0704 | 2447/2450 requests; ESTIMATED from vLLM's logged KV usage (~10 s samples, per-request peak) |
| Qwen3.6-35B-A3B | 175592 | medcalcbench | 11.2 | 1.3300 | 33792 | 42261 | 0.3200 | on (FULL_AND_PIECEWISE) | 12.5 | 13.8 | 0.0919 | 1100/1100 requests; ESTIMATED from vLLM's logged KV usage (~10 s samples, per-request peak) |
| Qwen3.6-35B-A3B | 175592 | medcasereasoning | 11.2 | 1.3300 | 33792 | 42261 | 0.3200 | on (FULL_AND_PIECEWISE) | 12.5 | 13.8 | 0.0811 | 897/897 requests; ESTIMATED from vLLM's logged KV usage (~10 s samples, per-request peak) |
| Qwen3.6-35B-A3B | 175620 | pubmedsum | 11.2 | 1.3300 | 33792 | 42261 | 0.3200 | on (FULL_AND_PIECEWISE) | 12.6 | 13.8 | 0.0905 | 985/985 requests; ESTIMATED from vLLM's logged KV usage (~10 s samples, per-request peak) |
| Qwen3.6-35B-A3B | 175620 | multiclinsum | 11.2 | 1.3300 | 33792 | 42261 | 0.3200 | on (FULL_AND_PIECEWISE) | 12.5 | 13.8 | 0.0613 | 1000/1000 requests; ESTIMATED from vLLM's logged KV usage (~10 s samples, per-request peak) |

_Qwen bytes per KV token = pool bytes / logged token capacity; for these hybrid models the capacity also accounts for the linear-attention state, so it is not comparable with Llama's 65,536 (2 × 32 layers × 4 KV heads × 128 × 2 bytes). Qwen 27B MedXpertQA, MedCalcBench and PubMedSum have no in-use estimate: their jobs' logs were overwritten by later jobs reusing the run ID. Reserved is measured (telemetry collector, nvidia-smi) for every arm; in use is never measured live for these arms (the live collector came later and was used only for the plain-arm runs). Qwen job = the run directory of the final raw file; resume jobs used the same config, so the startup split is the same._

## OpenBioLLM chat and plain: extractable answers, unparseable types, accuracy among extractable

CSV: `obl_appendix.csv`

| Arm | Dataset | n | extractable | letter + text | copies the test question | writes a new question | other | ambiguous | accuracy among extractable | Wilson low | Wilson high | chance |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OpenBioLLM-8B (chat) | medqa | 1273 | 984 extractable letter | 27 | 12 | 29 | 212 | 9 | 0.3537 | 0.3244 | 0.3840 | 0.2500 |
| OpenBioLLM-8B (chat) | medxpertqa | 2450 | 1617 extractable letter | 4 | 218 | 389 | 218 | 4 | 0.1224 | 0.1074 | 0.1393 | 0.1000 |
| OpenBioLLM-8B (chat) | medcasereasoning | 897 | 29 with a 'Final answer' label (3 of them copies of the system prompt) |  |  |  |  |  |  |  |  |  |
| OpenBioLLM-8B (chat) | medcalcbench | 1100 | 158 with a 'Final answer' label (58 of them copies of the system prompt) |  |  |  |  |  |  |  |  |  |
| OpenBioLLM-8B (chat) | multiclinsum | 1000 | 1000 with a scorable summary (no label required) |  |  |  |  |  |  |  |  |  |
| OpenBioLLM-8B (chat) | pubmedsum | 923 | 923 with a scorable summary (no label required) |  |  |  |  |  |  |  |  |  |
| OpenBioLLM-8B (plain) | medqa | 1273 | 993 extractable letter | 228 | 50 | 0 | 2 | 0 | 0.5448 | 0.5137 | 0.5756 | 0.2500 |
| OpenBioLLM-8B (plain) | medxpertqa | 2450 | 2385 extractable letter | 32 | 9 | 0 | 24 | 0 | 0.1329 | 0.1199 | 0.1471 | 0.1000 |
| OpenBioLLM-8B (plain) | medcasereasoning | 897 | 9 with a 'Final answer' label (0 of them copies of the system prompt) |  |  |  |  |  |  |  |  |  |
| OpenBioLLM-8B (plain) | medcalcbench | 1100 | 53 with a 'Final answer' label (0 of them copies of the system prompt) |  |  |  |  |  |  |  |  |  |
| OpenBioLLM-8B (plain) | multiclinsum | 1000 | 1000 with a scorable summary (no label required) |  |  |  |  |  |  |  |  |  |
| OpenBioLLM-8B (plain) | pubmedsum | 923 | 923 with a scorable summary (no label required) |  |  |  |  |  |  |  |  |  |

_Extractable letter = the primary rule found exactly one letter. Chance = 1 / number of options._

