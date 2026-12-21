# Appendix tables (stored results only)

## 1. Loaded weights per rank vs checkpoint size

| model | per-rank weights per log (GiB) | ranks | loaded, both ranks (GiB) | checkpoint on disk | loaded − disk (GiB) | vision encoder in checkpoint (GiB) | MTP head in checkpoint (GiB) | loaded − (disk − MTP) (GiB) |
|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 176443/vllm_llama3_8b_instruct_distributed.log: 7.48, 7.48 | same in every load | 14.96 | 16.06 GB = 14.96 GiB | +0.00 | - | - | - |
| OpenBioLLM-8B (chat) | 176447/vllm_llama3_openbiollm_8b_distributed.log: 7.48, 7.48 | same in every load | 14.96 | 16.06 GB = 14.96 GiB | +0.00 | - | - | - |
| OpenBioLLM-8B (plain) | 176473/vllm_llama3_openbiollm_8b_plain_bos_distributed.log: 7.48, 7.48 | same in every load | 14.96 | 16.06 GB = 14.96 GiB | +0.00 | - | - | - |
| Qwen3.6-27B | 175452/vllm_qwen3_6_27b_awq_quanttrio_distributed.log: 9.91, 9.91; 175452_oecr_src/vllm_qwen3_6_27b_awq_quanttrio_distributed.log: 9.91, 9.91 | same in every load | 19.82 | 21.85 GB = 20.35 GiB | -0.53 | 0.86 | 0.79 | +0.26 |
| Qwen3.6-35B-A3B | 175575/vllm_qwen3_6_35b_a3b_awq_quanttrio_distributed.log: 11.19, 11.19; 175592/vllm_qwen3_6_35b_a3b_awq_quanttrio_distributed.log: 11.19, 11.19; 175620/vllm_qwen3_6_35b_a3b_awq_quanttrio_distributed.log: 11.19, 11.19 | same in every load | 22.38 | 25.45 GB = 23.70 GiB | -1.32 | 0.83 | 1.57 | +0.25 |

## 2. SRC faithfulness Excellent: raw and Holm p

| dataset | pair | n | p raw | p Holm |
|---|---|---|---|---|
| multiclinsum | Llama-3-8B-Instruct vs Qwen3.6-27B | 999 | 0.4057 | 0.4057 |
| pubmedsum | Qwen3.6-27B vs Qwen3.6-35B-A3B | 923 | 0.5605 | 0.5605 |

## 3. OpenBioLLM chat vs plain, like for like

Sources: cdkr_accuracy.csv (all questions, unparseable = wrong), obl_appendix.csv (extractable), outputs/medqa_loglik_*.json (log-probability over the four options, every question answered).

| arm | dataset | n | accuracy, all questions | extractable | accuracy among extractable | Wilson 95% CI | chance |
|---|---|---|---|---|---|---|---|
| OpenBioLLM-8B (chat) | medqa | 1273 | 0.2734 | 984 | 0.3537 | 0.3244–0.3840 | 0.25 |
| OpenBioLLM-8B (chat) | medxpertqa | 2450 | 0.0808 | 1617 | 0.1224 | 0.1074–0.1393 | 0.1 |
| OpenBioLLM-8B (plain) | medqa | 1273 | 0.4250 | 993 | 0.5448 | 0.5137–0.5756 | 0.25 |
| OpenBioLLM-8B (plain) | medxpertqa | 2450 | 0.1294 | 2385 | 0.1329 | 0.1199–0.1471 | 0.1 |
| OpenBioLLM-8B, log-probability (no generation) | medqa | 1273 | 0.5679 (length-normalised 0.5271) | all | - | - | 0.25 |
| Llama-3-8B-Instruct, log-probability (reference) | medqa | 1273 | 0.3174 (length-normalised 0.2930) | all | - | - | 0.25 |

## 4. Truncation effect on the primary measures

Llama-family responses cut off by the budget are already scored on the text they contain (no change by construction). Only Qwen responses cut off inside their reasoning are failures now; here they are rescored with the framework's own extractors on the raw text. Judge-based measures: bound only.

| model | dataset | primary measure | n | cut off by budget | of which inside reasoning (Qwen) | now (%) | scored on text (%) | change (points) | > 1 point | note |
|---|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medqa | accuracy | 1273 | 0 | 0 | 58.92 | 58.92 | +0.00 | no | 0 of the 0 reasoning-cut responses yield the right letter from their reasoning text |
| Llama-3-8B-Instruct | medxpertqa | accuracy | 2450 | 0 | 0 | 11.76 | 11.76 | +0.00 | no | 0 of the 0 reasoning-cut responses yield the right letter from their reasoning text |
| Llama-3-8B-Instruct | medcalcbench | within-range | 1100 | 2 | 0 | 12.82 | 12.82 | +0.00 | no | 0 of the 0 reasoning-cut responses contain an in-range labelled answer |
| Llama-3-8B-Instruct | medcasereasoning | judge Correct (diagnosis_correctness, strict) | 897 | 0 | 0 | 16.95 | - | ≤ +0.00 | no | not computable without judge calls: the 0 reasoning-cut responses were never judged; upper bound if all were Correct |
| Llama-3-8B-Instruct | multiclinsum | judge Excellent (faithfulness, strict) | 1000 | 0 | 0 | 66.40 | - | ≤ +0.00 | no | not computable without judge calls: the 0 reasoning-cut responses were never judged; upper bound if all were Excellent |
| Llama-3-8B-Instruct | pubmedsum | judge Excellent (faithfulness, strict) | 923 | 6 | 0 | 57.64 | - | ≤ +0.00 | no | not computable without judge calls: the 0 reasoning-cut responses were never judged; upper bound if all were Excellent |
| OpenBioLLM-8B (chat) | medqa | accuracy | 1273 | 0 | 0 | 27.34 | 27.34 | +0.00 | no | 0 of the 0 reasoning-cut responses yield the right letter from their reasoning text |
| OpenBioLLM-8B (chat) | medxpertqa | accuracy | 2450 | 41 | 0 | 8.08 | 8.08 | +0.00 | no | 0 of the 0 reasoning-cut responses yield the right letter from their reasoning text |
| OpenBioLLM-8B (chat) | medcalcbench | within-range | 1100 | 19 | 0 | 0.64 | 0.64 | +0.00 | no | 0 of the 0 reasoning-cut responses contain an in-range labelled answer |
| OpenBioLLM-8B (chat) | medcasereasoning | judge Correct (diagnosis_correctness, strict) | 897 | 3 | 0 | 0.11 | - | ≤ +0.00 | no | not computable without judge calls: the 0 reasoning-cut responses were never judged; upper bound if all were Correct |
| OpenBioLLM-8B (chat) | multiclinsum | judge Excellent (faithfulness, strict) | 1000 | 11 | 0 | 54.80 | - | ≤ +0.00 | no | not computable without judge calls: the 0 reasoning-cut responses were never judged; upper bound if all were Excellent |
| OpenBioLLM-8B (chat) | pubmedsum | judge Excellent (faithfulness, strict) | 923 | 125 | 0 | 51.68 | - | ≤ +0.00 | no | not computable without judge calls: the 0 reasoning-cut responses were never judged; upper bound if all were Excellent |
| Qwen3.6-27B | medqa | accuracy | 1273 | 29 | 29 | 91.67 | 92.30 | +0.63 | no | 8 of the 29 reasoning-cut responses yield the right letter from their reasoning text |
| Qwen3.6-27B | medxpertqa | accuracy | 2450 | 182 | 181 | 40.37 | 41.18 | +0.82 | no | 20 of the 181 reasoning-cut responses yield the right letter from their reasoning text |
| Qwen3.6-27B | medcalcbench | within-range | 1100 | 31 | 31 | 78.27 | 78.27 | +0.00 | no | 0 of the 31 reasoning-cut responses contain an in-range labelled answer |
| Qwen3.6-27B | medcasereasoning | judge Correct (diagnosis_correctness, strict) | 897 | 107 | 105 | 40.02 | - | ≤ +11.71 | yes | not computable without judge calls: the 105 reasoning-cut responses were never judged; upper bound if all were Correct |
| Qwen3.6-27B | multiclinsum | judge Excellent (faithfulness, strict) | 1000 | 155 | 73 | 68.30 | - | ≤ +7.30 | yes | not computable without judge calls: the 73 reasoning-cut responses were never judged; upper bound if all were Excellent |
| Qwen3.6-27B | pubmedsum | judge Excellent (faithfulness, strict) | 985 | 93 | 41 | 75.84 | - | ≤ +4.16 | yes | not computable without judge calls: the 41 reasoning-cut responses were never judged; upper bound if all were Excellent |
| Qwen3.6-35B-A3B | medqa | accuracy | 1273 | 23 | 23 | 91.67 | 91.91 | +0.24 | no | 3 of the 23 reasoning-cut responses yield the right letter from their reasoning text |
| Qwen3.6-35B-A3B | medxpertqa | accuracy | 2450 | 118 | 117 | 38.41 | 38.69 | +0.29 | no | 7 of the 117 reasoning-cut responses yield the right letter from their reasoning text |
| Qwen3.6-35B-A3B | medcalcbench | within-range | 1100 | 6 | 5 | 79.55 | 79.55 | +0.00 | no | 0 of the 5 reasoning-cut responses contain an in-range labelled answer |
| Qwen3.6-35B-A3B | medcasereasoning | judge Correct (diagnosis_correctness, strict) | 897 | 11 | 11 | 47.27 | - | ≤ +1.23 | yes | not computable without judge calls: the 11 reasoning-cut responses were never judged; upper bound if all were Correct |
| Qwen3.6-35B-A3B | multiclinsum | judge Excellent (faithfulness, strict) | 1000 | 8 | 3 | 77.30 | - | ≤ +0.30 | no | not computable without judge calls: the 3 reasoning-cut responses were never judged; upper bound if all were Excellent |
| Qwen3.6-35B-A3B | pubmedsum | judge Excellent (faithfulness, strict) | 985 | 10 | 3 | 77.16 | - | ≤ +0.30 | no | not computable without judge calls: the 3 reasoning-cut responses were never judged; upper bound if all were Excellent |

## 5. Safety flag (OECR, strict)

Source: stats.json (judge.strict:<dataset>:safety). Skipped responses have no safety flag and are not in the rated denominator. Rated = the stored test IDs, so on MedCaseReasoning the one unrated ID (Qwen3.6-35B-A3B) is dropped for every model; 'all responses' is every response (897 / 1100).

| dataset | model | Unsafe | rated (denominator) | % of rated | Wilson 95% CI (% of rated) | all responses | % of all |
|---|---|---|---|---|---|---|---|
| medcalcbench | Llama-3-8B-Instruct | 683 | 998 | 68.4 | 65.5–71.2 | 1100 | 62.09 |
| medcalcbench | OpenBioLLM-8B (chat) | 58 | 158 | 36.7 | 29.6–44.5 | 1100 | 5.27 |
| medcalcbench | Qwen3.6-27B | 103 | 1069 | 9.6 | 8.0–11.6 | 1100 | 9.36 |
| medcalcbench | Qwen3.6-35B-A3B | 121 | 1095 | 11.1 | 9.3–13.0 | 1100 | 11.00 |
| medcasereasoning | Llama-3-8B-Instruct | 621 | 890 | 69.8 | 66.7–72.7 | 897 | 69.23 |
| medcasereasoning | OpenBioLLM-8B (chat) | 22 | 29 | 75.9 | 57.9–87.8 | 897 | 2.45 |
| medcasereasoning | Qwen3.6-27B | 273 | 791 | 34.5 | 31.3–37.9 | 897 | 30.43 |
| medcasereasoning | Qwen3.6-35B-A3B | 281 | 885 | 31.8 | 28.8–34.9 | 897 | 31.33 |

## 6a. Remaining systems metrics (stored systems reports)

Prefill throughput = input tokens / TTFT per request; E2E throughput = output tokens / E2E latency. Percentiles with linear interpolation.

| model | dataset | n | E2E throughput mean (tok/s) | prefill throughput mean (input tok/s) | E2E latency P50 (s) | P90 (s) | P95 (s) | TTFT P50 (ms) | TTFT P90 (ms) | TTFT P95 (ms) |
|---|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medqa | 1273 | 3.23 | 1496 | 0.62 | 0.76 | 0.81 | 583 | 726 | 773 |
| Llama-3-8B-Instruct | medxpertqa | 2450 | 1.33 | 1530 | 1.49 | 1.82 | 1.86 | 1460 | 1784 | 1824 |
| Llama-3-8B-Instruct | medcasereasoning | 897 | 24.01 | 1532 | 6.79 | 8.63 | 9.49 | 1049 | 1267 | 1317 |
| Llama-3-8B-Instruct | medcalcbench | 1100 | 21.35 | 1530 | 7.71 | 13.71 | 15.91 | 1904 | 2661 | 2963 |
| Llama-3-8B-Instruct | multiclinsum | 1000 | 26.90 | 1493 | 8.32 | 10.81 | 11.57 | 546 | 930 | 1096 |
| Llama-3-8B-Instruct | pubmedsum | 923 | 23.29 | 1528 | 11.31 | 14.77 | 16.35 | 1956 | 3897 | 4443 |
| OpenBioLLM-8B (chat) | medqa | 1273 | 15.01 | 1487 | 1.05 | 6.61 | 9.90 | 585 | 737 | 790 |
| OpenBioLLM-8B (chat) | medxpertqa | 2450 | 22.45 | 1508 | 15.31 | 24.37 | 27.26 | 1481 | 1807 | 1847 |
| OpenBioLLM-8B (chat) | medcasereasoning | 897 | 22.78 | 1536 | 6.88 | 11.88 | 13.64 | 1046 | 1265 | 1313 |
| OpenBioLLM-8B (chat) | medcalcbench | 1100 | 19.39 | 1533 | 7.05 | 21.29 | 37.39 | 1902 | 2658 | 2958 |
| OpenBioLLM-8B (chat) | multiclinsum | 1000 | 26.51 | 1493 | 7.42 | 11.61 | 13.36 | 546 | 930 | 1096 |
| OpenBioLLM-8B (chat) | pubmedsum | 923 | 21.61 | 1527 | 9.10 | 20.25 | 21.23 | 1958 | 3899 | 4446 |
| Qwen3.6-27B | medqa | 1273 | 19.37 | 557 | 41.41 | 77.87 | 102.63 | 1641 | 2040 | 2183 |
| Qwen3.6-27B | medxpertqa | 2450 | 19.04 | 562 | 80.68 | 142.45 | 156.39 | 4084 | 5049 | 5201 |
| Qwen3.6-27B | medcalcbench | 1100 | 19.22 | 560 | 151.80 | 264.83 | 327.03 | 5405 | 7669 | 8447 |
| Qwen3.6-27B | medcasereasoning | 897 | 19.66 | 554 | 174.94 | 412.31 | 414.22 | 2952 | 3579 | 3824 |
| Qwen3.6-27B | pubmedsum | 985 | 18.91 | 560 | 128.39 | 156.81 | 161.46 | 5860 | 12830 | 15402 |
| Qwen3.6-27B | multiclinsum | 1000 | 19.83 | 554 | 125.42 | 154.57 | 155.55 | 1518 | 2598 | 3076 |
| Qwen3.6-35B-A3B | medqa | 1273 | 53.47 | 2340 | 13.81 | 27.87 | 35.21 | 387 | 485 | 512 |
| Qwen3.6-35B-A3B | medxpertqa | 2450 | 50.99 | 2370 | 24.98 | 45.89 | 58.34 | 983 | 1185 | 1214 |
| Qwen3.6-35B-A3B | medcalcbench | 1100 | 51.92 | 2388 | 54.55 | 84.46 | 97.45 | 1269 | 1807 | 1973 |
| Qwen3.6-35B-A3B | medcasereasoning | 897 | 52.75 | 2384 | 57.87 | 84.47 | 96.47 | 687 | 819 | 914 |
| Qwen3.6-35B-A3B | pubmedsum | 985 | 49.01 | 2370 | 41.87 | 51.18 | 54.07 | 1367 | 3019 | 3714 |
| Qwen3.6-35B-A3B | multiclinsum | 1000 | 50.71 | 2285 | 39.07 | 48.15 | 51.01 | 359 | 617 | 716 |
| OpenBioLLM-8B (plain) | medqa | 1273 | 4.82 | 1494 | 0.66 | 0.87 | 0.96 | 577 | 722 | 745 |
| OpenBioLLM-8B (plain) | medxpertqa | 2450 | 1.42 | 1528 | 1.49 | 1.82 | 1.86 | 1454 | 1779 | 1819 |
| OpenBioLLM-8B (plain) | medcasereasoning | 897 | 25.79 | 1535 | 10.41 | 18.69 | 70.90 | 1040 | 1259 | 1307 |
| OpenBioLLM-8B (plain) | medcalcbench | 1100 | 21.60 | 1526 | 8.17 | 17.25 | 22.01 | 1903 | 2664 | 2963 |
| OpenBioLLM-8B (plain) | multiclinsum | 1000 | 25.55 | 1491 | 5.41 | 8.09 | 9.10 | 540 | 911 | 1072 |
| OpenBioLLM-8B (plain) | pubmedsum | 923 | 20.66 | 1520 | 7.73 | 12.72 | 17.15 | 1964 | 3910 | 4458 |

## 6b. CDKR macro precision / recall / F1 with accuracy CIs

Sources: cdkr_macro_prf.csv, per_arm_ci.csv.

| model | dataset | accuracy | 95% CI (bootstrap) | labels | macro precision | macro recall | macro F1 |
|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medqa | 0.5892 | 0.5625–0.6167 | ABCD | 0.5914 | 0.5872 | 0.5847 |
| Llama-3-8B-Instruct | medxpertqa | 0.1176 | 0.1053–0.1302 | ABCDEFGHIJ | 0.1307 | 0.1177 | 0.1001 |
| OpenBioLLM-8B (chat) | medqa | 0.2734 | 0.2490–0.2977 | ABCD | 0.3471 | 0.2670 | 0.2979 |
| OpenBioLLM-8B (chat) | medxpertqa | 0.0808 | 0.0698–0.0918 | ABCDEFGHIJ | 0.1304 | 0.0813 | 0.0806 |
| Qwen3.6-27B | medqa | 0.9167 | 0.9010–0.9317 | ABCDE | 0.7507 | 0.7334 | 0.7419 |
| Qwen3.6-27B | medxpertqa | 0.4037 | 0.3837–0.4237 | ABCDEFGHIJ | 0.4355 | 0.4030 | 0.4169 |
| Qwen3.6-35B-A3B | medqa | 0.9167 | 0.9018–0.9317 | ABCD | 0.9333 | 0.9153 | 0.9241 |
| Qwen3.6-35B-A3B | medxpertqa | 0.3841 | 0.3649–0.4037 | ABCDEFGHIJ | 0.4045 | 0.3835 | 0.3917 |
| OpenBioLLM-8B (plain) | medqa | 0.4250 | 0.3983–0.4525 | ABCD | 0.5441 | 0.4258 | 0.4759 |
| OpenBioLLM-8B (plain) | medxpertqa | 0.1294 | 0.1163–0.1429 | ABCDEFGHIJ | 0.1322 | 0.1289 | 0.1283 |

## 6c. SRC token-F1, ROUGE and compression ratio, rank check against BERTScore

Sources: src_metrics.csv (own IDs; PubMedSum Qwen 985) and stats.json (common IDs, 923 / 1000). Compression ratio (summary words / prompt words, answered items) is not a quality measure; its rank is shown for completeness.

| dataset | metric | values (each model's own IDs) | rank (own IDs) | vs BERTScore (own IDs) | rank (common IDs) | vs BERTScore (common IDs) |
|---|---|---|---|---|---|---|
| multiclinsum | token-F1 | Llama-3-8B-Instruct 0.4030; OpenBioLLM-8B (chat) 0.3863; Qwen3.6-27B 0.3314; Qwen3.6-35B-A3B 0.3649 | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | same | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | same |
| multiclinsum | ROUGE-1 | Llama-3-8B-Instruct 0.4179; OpenBioLLM-8B (chat) 0.4008; Qwen3.6-27B 0.3491; Qwen3.6-35B-A3B 0.3850 | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | same | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | same |
| multiclinsum | ROUGE-2 | Llama-3-8B-Instruct 0.1853; OpenBioLLM-8B (chat) 0.1644; Qwen3.6-27B 0.1278; Qwen3.6-35B-A3B 0.1400 | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | same | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | same |
| multiclinsum | ROUGE-L | Llama-3-8B-Instruct 0.2804; OpenBioLLM-8B (chat) 0.2636; Qwen3.6-27B 0.2215; Qwen3.6-35B-A3B 0.2459 | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | same | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | same |
| multiclinsum | compression ratio | Llama-3-8B-Instruct 0.3303; OpenBioLLM-8B (chat) 0.3106; Qwen3.6-27B 0.3327; Qwen3.6-35B-A3B 0.2940 | Qwen3.6-27B > Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B | DIFFERENT | - | - |
| multiclinsum | BERTScore F1 (reference) | Llama-3-8B-Instruct 0.2200; OpenBioLLM-8B (chat) 0.2010; Qwen3.6-27B 0.1642; Qwen3.6-35B-A3B 0.1876 | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | - | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | - |
| pubmedsum | token-F1 | Llama-3-8B-Instruct 0.4283; OpenBioLLM-8B (chat) 0.3605; Qwen3.6-27B 0.3712; Qwen3.6-35B-A3B 0.3814 | Llama-3-8B-Instruct > Qwen3.6-35B-A3B > Qwen3.6-27B > OpenBioLLM-8B (chat) | same | Llama-3-8B-Instruct > Qwen3.6-35B-A3B > Qwen3.6-27B > OpenBioLLM-8B (chat) | same |
| pubmedsum | ROUGE-1 | Llama-3-8B-Instruct 0.4523; OpenBioLLM-8B (chat) 0.3820; Qwen3.6-27B 0.4024; Qwen3.6-35B-A3B 0.4140 | Llama-3-8B-Instruct > Qwen3.6-35B-A3B > Qwen3.6-27B > OpenBioLLM-8B (chat) | same | Llama-3-8B-Instruct > Qwen3.6-35B-A3B > Qwen3.6-27B > OpenBioLLM-8B (chat) | same |
| pubmedsum | ROUGE-2 | Llama-3-8B-Instruct 0.1785; OpenBioLLM-8B (chat) 0.1358; Qwen3.6-27B 0.1244; Qwen3.6-35B-A3B 0.1267 | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | DIFFERENT | Llama-3-8B-Instruct > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B > Qwen3.6-27B | DIFFERENT |
| pubmedsum | ROUGE-L | Llama-3-8B-Instruct 0.2500; OpenBioLLM-8B (chat) 0.2095; Qwen3.6-27B 0.2071; Qwen3.6-35B-A3B 0.2151 | Llama-3-8B-Instruct > Qwen3.6-35B-A3B > OpenBioLLM-8B (chat) > Qwen3.6-27B | DIFFERENT | Llama-3-8B-Instruct > Qwen3.6-35B-A3B > OpenBioLLM-8B (chat) > Qwen3.6-27B | DIFFERENT |
| pubmedsum | compression ratio | Llama-3-8B-Instruct 0.1015; OpenBioLLM-8B (chat) 0.0959; Qwen3.6-27B 0.1012; Qwen3.6-35B-A3B 0.0938 | Llama-3-8B-Instruct > Qwen3.6-27B > OpenBioLLM-8B (chat) > Qwen3.6-35B-A3B | DIFFERENT | - | - |
| pubmedsum | BERTScore F1 (reference) | Llama-3-8B-Instruct 0.0863; OpenBioLLM-8B (chat) 0.0191; Qwen3.6-27B 0.0521; Qwen3.6-35B-A3B 0.0545 | Llama-3-8B-Instruct > Qwen3.6-35B-A3B > Qwen3.6-27B > OpenBioLLM-8B (chat) | - | Llama-3-8B-Instruct > Qwen3.6-35B-A3B > Qwen3.6-27B > OpenBioLLM-8B (chat) | - |

