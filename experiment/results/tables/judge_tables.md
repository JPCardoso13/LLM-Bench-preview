# Judge-based tables (stored verdicts only)

Exact McNemar; Wilson 95% CI; bootstrap 10,000 item resamples, seed 20261105, percentile 95% CI; Holm over the six model pairs within a dataset.

## 1. SRC: judge faithfulness (primary) and coverage (secondary), strict pass

### 1a. Share rated Excellent, per model (all of the model's responses)

Responses without a summary were not sent to the judge and count as not Excellent. The one unrated response (Llama-3-8B-Instruct MultiClinSum, judge output hit the length limit twice) is left out of that model's n. Wilson 95% CI; the bootstrap percentile CI used in the figures is in the CSV.

| Dataset | Dimension | Model | n | no summary | Excellent | share | Wilson 95% CI |
|---|---|---|---|---|---|---|---|
| pubmedsum | faithfulness | Llama-3-8B-Instruct | 923 | 0 | 532 | 57.6% | 54.4% – 60.8% |
| pubmedsum | faithfulness | OpenBioLLM-8B (chat) | 923 | 0 | 477 | 51.7% | 48.5% – 54.9% |
| pubmedsum | faithfulness | Qwen3.6-27B | 985 | 42 | 747 | 75.8% | 73.1% – 78.4% |
| pubmedsum | faithfulness | Qwen3.6-35B-A3B | 985 | 3 | 760 | 77.2% | 74.4% – 79.7% |
| pubmedsum | coverage | Llama-3-8B-Instruct | 923 | 0 | 243 | 26.3% | 23.6% – 29.3% |
| pubmedsum | coverage | OpenBioLLM-8B (chat) | 923 | 0 | 149 | 16.1% | 13.9% – 18.7% |
| pubmedsum | coverage | Qwen3.6-27B | 985 | 42 | 685 | 69.5% | 66.6% – 72.3% |
| pubmedsum | coverage | Qwen3.6-35B-A3B | 985 | 3 | 666 | 67.6% | 64.6% – 70.5% |
| multiclinsum | faithfulness | Llama-3-8B-Instruct | 999 | 0 | 664 | 66.5% | 63.5% – 69.3% |
| multiclinsum | faithfulness | OpenBioLLM-8B (chat) | 1000 | 0 | 548 | 54.8% | 51.7% – 57.9% |
| multiclinsum | faithfulness | Qwen3.6-27B | 1000 | 73 | 683 | 68.3% | 65.4% – 71.1% |
| multiclinsum | faithfulness | Qwen3.6-35B-A3B | 1000 | 3 | 773 | 77.3% | 74.6% – 79.8% |
| multiclinsum | coverage | Llama-3-8B-Instruct | 999 | 0 | 403 | 40.3% | 37.3% – 43.4% |
| multiclinsum | coverage | OpenBioLLM-8B (chat) | 1000 | 0 | 309 | 30.9% | 28.1% – 33.8% |
| multiclinsum | coverage | Qwen3.6-27B | 1000 | 73 | 638 | 63.8% | 60.8% – 66.7% |
| multiclinsum | coverage | Qwen3.6-35B-A3B | 1000 | 3 | 655 | 65.5% | 62.5% – 68.4% |

### 1b. pubmedsum: faithfulness Excellent vs not, six pairs (primary; Holm over the six pairs), n = 923

_Common IDs to all four models (923); unrated dropped for every model: none._

| Pair (x vs y) | n | x | y | x − y (points) | x only | y only | p raw | p Holm |
|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B (chat) | 923 | 57.6% | 51.7% | +6.0 | 235 | 180 | 0.0080 | 0.0159 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 923 | 57.6% | 75.7% | -18.1 | 101 | 268 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 923 | 57.6% | 76.9% | -19.3 | 113 | 291 | <0.0001 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-27B | 923 | 51.7% | 75.7% | -24.1 | 105 | 327 | <0.0001 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-35B-A3B | 923 | 51.7% | 76.9% | -25.2 | 97 | 330 | <0.0001 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 923 | 75.7% | 76.9% | -1.2 | 142 | 153 | 0.5605 | 0.5605 |

### 1c. pubmedsum: coverage Excellent vs not, six pairs (secondary; unadjusted), n = 923

_Common IDs to all four models (923); unrated dropped for every model: none._

| Pair (x vs y) | n | x | y | x − y (points) | x only | y only | p raw |
|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B (chat) | 923 | 26.3% | 16.1% | +10.2 | 167 | 73 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 923 | 26.3% | 70.1% | -43.8 | 35 | 439 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 923 | 26.3% | 67.2% | -40.8 | 28 | 405 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-27B | 923 | 16.1% | 70.1% | -54.0 | 18 | 516 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-35B-A3B | 923 | 16.1% | 67.2% | -51.0 | 20 | 491 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 923 | 70.1% | 67.2% | +2.9 | 127 | 100 | 0.0842 |

### 1b. multiclinsum: faithfulness Excellent vs not, six pairs (primary; Holm over the six pairs), n = 999

_Common IDs to all four models (1000); unrated dropped for every model: ['multiclinsum:331']._

| Pair (x vs y) | n | x | y | x − y (points) | x only | y only | p raw | p Holm |
|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B (chat) | 999 | 66.5% | 54.8% | +11.7 | 277 | 160 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 999 | 66.5% | 68.3% | -1.8 | 200 | 218 | 0.4057 | 0.4057 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 999 | 66.5% | 77.3% | -10.8 | 145 | 253 | <0.0001 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-27B | 999 | 54.8% | 68.3% | -13.5 | 169 | 304 | <0.0001 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-35B-A3B | 999 | 54.8% | 77.3% | -22.5 | 116 | 341 | <0.0001 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 999 | 68.3% | 77.3% | -9.0 | 129 | 219 | <0.0001 | <0.0001 |

### 1c. multiclinsum: coverage Excellent vs not, six pairs (secondary; unadjusted), n = 999

_Common IDs to all four models (1000); unrated dropped for every model: ['multiclinsum:331']._

| Pair (x vs y) | n | x | y | x − y (points) | x only | y only | p raw |
|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B (chat) | 999 | 40.3% | 30.9% | +9.4 | 182 | 88 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 999 | 40.3% | 63.8% | -23.4 | 62 | 296 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 999 | 40.3% | 65.5% | -25.1 | 32 | 283 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-27B | 999 | 30.9% | 63.8% | -32.8 | 48 | 376 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-35B-A3B | 999 | 30.9% | 65.5% | -34.5 | 35 | 380 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 999 | 63.8% | 65.5% | -1.7 | 106 | 123 | 0.2904 |

## 2. OECR lenient pass: judge Correct, six pairs, Holm within the lenient pass

### medcalcbench, n = 1100 (unrated dropped for every model: none)

| Pair (x vs y) | n | x | y | x − y (points) | x only | y only | p raw | p Holm |
|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B (chat) | 1100 | 6.8% | 8.5% | -1.6 | 63 | 81 | 0.1563 | 0.3127 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 1100 | 6.8% | 78.9% | -72.1 | 11 | 804 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 1100 | 6.8% | 80.5% | -73.7 | 12 | 823 | <0.0001 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-27B | 1100 | 8.5% | 78.9% | -70.5 | 9 | 784 | <0.0001 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-35B-A3B | 1100 | 8.5% | 80.5% | -72.1 | 12 | 805 | <0.0001 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 1100 | 78.9% | 80.5% | -1.6 | 68 | 86 | 0.1705 | 0.3127 |

### medcasereasoning, n = 896 (unrated dropped for every model: ['medcasereasoning:7f6279a6f2bc2010'])

| Pair (x vs y) | n | x | y | x − y (points) | x only | y only | p raw | p Holm |
|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B (chat) | 896 | 17.0% | 15.1% | +1.9 | 78 | 61 | 0.1745 | 0.1745 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 896 | 17.0% | 40.1% | -23.1 | 58 | 265 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 896 | 17.0% | 47.3% | -30.4 | 28 | 300 | <0.0001 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-27B | 896 | 15.1% | 40.1% | -25.0 | 49 | 273 | <0.0001 | <0.0001 |
| OpenBioLLM-8B (chat) vs Qwen3.6-35B-A3B | 896 | 15.1% | 47.3% | -32.3 | 24 | 313 | <0.0001 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 896 | 40.1% | 47.3% | -7.3 | 71 | 136 | <0.0001 | <0.0001 |

### 2b. Strict and lenient Correct shares

| Dataset | Model | Pass | Correct / all | share | Correct / test IDs | share |
|---|---|---|---|---|---|---|
| medcalcbench | Llama-3-8B-Instruct | strict | 75 / 1100 | 6.8% | 75 / 1100 | 6.8% |
| medcalcbench | Llama-3-8B-Instruct | lenient | 75 / 1100 | 6.8% | 75 / 1100 | 6.8% |
| medcalcbench | OpenBioLLM-8B (chat) | strict | 20 / 1100 | 1.8% | 20 / 1100 | 1.8% |
| medcalcbench | OpenBioLLM-8B (chat) | lenient | 93 / 1100 | 8.5% | 93 / 1100 | 8.5% |
| medcalcbench | Qwen3.6-27B | strict | 868 / 1100 | 78.9% | 868 / 1100 | 78.9% |
| medcalcbench | Qwen3.6-27B | lenient | 868 / 1100 | 78.9% | 868 / 1100 | 78.9% |
| medcalcbench | Qwen3.6-35B-A3B | strict | 886 / 1100 | 80.5% | 886 / 1100 | 80.5% |
| medcalcbench | Qwen3.6-35B-A3B | lenient | 886 / 1100 | 80.5% | 886 / 1100 | 80.5% |
| medcasereasoning | Llama-3-8B-Instruct | strict | 152 / 897 | 16.9% | 152 / 896 | 17.0% |
| medcasereasoning | Llama-3-8B-Instruct | lenient | 152 / 897 | 16.9% | 152 / 896 | 17.0% |
| medcasereasoning | OpenBioLLM-8B (chat) | strict | 1 / 897 | 0.1% | 1 / 896 | 0.1% |
| medcasereasoning | OpenBioLLM-8B (chat) | lenient | 135 / 897 | 15.1% | 135 / 896 | 15.1% |
| medcasereasoning | Qwen3.6-27B | strict | 359 / 897 | 40.0% | 359 / 896 | 40.1% |
| medcasereasoning | Qwen3.6-27B | lenient | 359 / 897 | 40.0% | 359 / 896 | 40.1% |
| medcasereasoning | Qwen3.6-35B-A3B | strict | 424 / 897 | 47.3% | 424 / 896 | 47.3% |
| medcasereasoning | Qwen3.6-35B-A3B | lenient | 424 / 897 | 47.3% | 424 / 896 | 47.3% |

## 3. Qwen3.6-35B-A3B (MoE) vs Qwen3.6-27B (dense), other judge measures, strict, unadjusted

Binary outcome: the top rating vs the rest (reasoning validity: Excellent vs Good/Fair/Poor; correctness: Correct vs Partially Correct/Incorrect). Skipped responses count as not top. The stored pre-specified test for reasoning validity (paired bootstrap of the 0-3 mean) is shown for reference.

| Dataset | Measure | n | MoE | dense | MoE − dense (points) | MoE only | dense only | p (exact McNemar) | stored: mean-score bootstrap p |
|---|---|---|---|---|---|---|---|---|---|
| medcasereasoning | reasoning_validity Excellent vs rest | 896 | 37.4% | 32.0% | +5.4 | 129 | 81 | 0.0011 | <0.0001 (dense − MoE mean -0.257) |
| medcalcbench | reasoning_validity Excellent vs rest | 1100 | 71.7% | 68.8% | +2.9 | 129 | 97 | 0.0390 | 0.0700 (dense − MoE mean -0.055) |
| medcalcbench | diagnosis_correctness Correct vs rest | 1100 | 80.5% | 78.9% | +1.6 | 86 | 68 | 0.1705 | (same test stored in stats.json) |

## 4. Numbers quoted in the text vs the stored results

| Claim | Value found | Match | Source |
|---|---|---|---|
| Kappa Qwen 27B 0.91 | 0.9123 (all items 0.9217) | yes | mcb_kappa.csv (rated only) |
| Kappa MoE 0.92 | 0.9217 | yes | mcb_kappa.csv (rated only) |
| Kappa Llama 0.66 | 0.6612 | yes | mcb_kappa.csv (rated only) |
| Kappa OBL 0.25 | 0.2469 | yes | mcb_kappa.csv (rated only) |
| Kappa OBL 0.71 without the system-prompt copies | 0.7126 (n = 100) | yes | recomputed (not stored before): rated responses minus the copies |
| Qwen models: judge and range check disagree on fewer than 3% of responses | Qwen3.6-27B 2.7%, Qwen3.6-35B-A3B 2.5% (rated responses) | yes | mcb_kappa.csv (rated only) |
| Range check accepts 66 Llama answers the judge does not rate Correct; judge accepts none the range check rejects | range only 66, judge only 0 | yes | mcb_kappa.csv (rated only) |
| OBL: 58 of 158 labelled MedCalcBench responses copy the system prompt | 58 of 158 | yes | recomputed: response contains the system prompt's opening words |
| OBL: 3 of 29 on MedCaseReasoning | 3 of 29 | yes | recomputed, same rule |
| Strict judge rated 16 of the copies Correct (none in range) | 16 Correct, 0 within range | yes | recomputed |
| Strict Correct 20 -> 4 without the copies | 20 -> 4 | yes | recomputed |
| Lenient Correct 93 -> 76 without those 16 and one few-shot echo | 93 -> 76 (echo items rated Correct: ['medcalcbench:8eb30075fb3bfda9']) | yes | recomputed; echo items from results.json |
| PubMedSum documents 923 common / 985 Qwen | 923 common; Qwen 985 | yes | judge records / stats.json common_n |
| No summary: Qwen3.6-27B pubmedsum 42 | 42 | yes | src_judge_strict.csv |
| No summary: Qwen3.6-27B multiclinsum 73 | 73 | yes | src_judge_strict.csv |
| No summary: Qwen3.6-35B-A3B pubmedsum 3 | 3 | yes | src_judge_strict.csv |
| No summary: Qwen3.6-35B-A3B multiclinsum 3 | 3 | yes | src_judge_strict.csv |
| OBL PubMedSum 13.5% cut off at the 512-token budget | 125 of 923 = 13.5% | yes | pubmedsum_cutoff.csv |
| Mean BERTScore cut-off -0.055 vs complete 0.031 (scale: raw rescaled F1, not x100) | -0.0550 vs 0.0307; raw scale | yes | pubmedsum_cutoff_bertscore.csv |
| 57 of 923 restate the instruction (27 verbatim) | 57 restate, 27 verbatim | yes | pubmedsum_cutoff.csv |
| Qwen pair PubMedSum BERTScore p = 0.07 (common IDs) | p raw 0.0720, Holm 0.0720 | yes | src_bertscore_pairs.csv |
| MedXpertQA MoE vs dense: 2.0 points, Holm p = 0.039 | dense 0.4037 vs MoE 0.3841 = 2.0 points (dense higher); p Holm 0.0388 | yes | stats.json primary.medxpertqa |
| MedCaseReasoning judge Correct (strict) MoE vs dense, Holm p < 0.001 | dense 0.4007 vs MoE 0.4732; p Holm 7.35e-06 | yes | stats.json primary.medcasereasoning |
| OBL MedCalcBench Correct 1.8% (strict) -> 8.5% (lenient) | 1.8% -> 8.5% (of 1100) | yes | recomputed from verdicts |
| OBL MedCaseReasoning Correct 0.1% -> 15.1% | 0.1% -> 15.1% (of 897; 15.07% of the 896 test IDs) | yes | recomputed from verdicts |
| Llama 6.8% (MedCalcBench) and 16.9% (MedCaseReasoning), unchanged by the lenient pass | 6.8%/6.8%; 16.9%/16.9% | yes | recomputed from verdicts |
| Lenient OBL vs Llama medcalcbench: unadjusted p = 0.16 | p raw 0.1563, Holm 0.3127 (n 1100) | yes | section 2 (matches stored stats.json lenient correct_mcnemar) |
| Lenient OBL vs Llama medcasereasoning: unadjusted p = 0.17 | p raw 0.1745, Holm 0.1745 (n 896) | yes | section 2 (matches stored stats.json lenient correct_mcnemar) |

## 5c. Strict skipped_no_answer records: stored labels

| Dataset | stored labels | records |
|---|---|---|
| medcalcbench | {'diagnosis_correctness': 'Incorrect', 'reasoning_validity': 'Poor'} | 1080 |
| medcasereasoning | {'diagnosis_correctness': 'Incorrect', 'reasoning_validity': 'Poor'} | 990 |
| multiclinsum | {'coverage': 'Poor', 'faithfulness': 'Poor'} | 76 |
| pubmedsum | {'coverage': 'Poor', 'faithfulness': 'Poor'} | 45 |

## 6a. MedCalcBench: range check vs judge Correct (strict), 2x2 per model

Source: mcb_kappa.csv. 'All items' counts skipped responses as out of range and not Correct.

| Model | scope | n | in range, Correct | in range, not Correct | out of range, Correct | out of range, not Correct |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | all items | 1100 | 75 | 66 | 0 | 959 |
| Llama-3-8B-Instruct | rated only | 998 | 75 | 66 | 0 | 857 |
| OpenBioLLM-8B (chat) | all items | 1100 | 4 | 3 | 16 | 1077 |
| OpenBioLLM-8B (chat) | rated only | 158 | 4 | 3 | 16 | 135 |
| Qwen3.6-27B | all items | 1100 | 850 | 11 | 18 | 221 |
| Qwen3.6-27B | rated only | 1069 | 850 | 11 | 18 | 190 |
| Qwen3.6-35B-A3B | all items | 1100 | 867 | 8 | 19 | 206 |
| Qwen3.6-35B-A3B | rated only | 1095 | 867 | 8 | 19 | 201 |

## 6b. OpenBioLLM-8B (chat), PubMedSum: faithfulness Excellent, cut-off vs complete summaries

Source: pubmedsum_cutoff.csv (CI = bootstrap percentile).

| Group | n | Excellent | share | 95% CI | recomputed |
|---|---|---|---|---|---|
| cut off (budget reached) | 125 | 50 | 40.0% | 32.0% – 48.8% | 50 |
| complete | 798 | 427 | 53.5% | 50.0% – 57.0% | 427 |

