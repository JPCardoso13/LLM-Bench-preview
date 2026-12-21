# Results chapter: final-run values

Checks before any number (each arm's per-sample data against its stored report):

- instruct_chat medqa accuracy 750/1273 vs report 750/1273: OK
- instruct_chat medxpertqa accuracy 288/2450 vs report 288/2450: OK
- instruct_chat medcasereasoning: n 897, answered 891 (per-sample 891), zero-rule means vs report: OK
- instruct_chat medcalcbench: n 1100, answered 998 (per-sample 998), zero-rule means and within-range 141 vs report: OK
- instruct_chat multiclinsum: n 1000, answered 1000 (per-sample 1000), zero-rule means vs report: OK
- instruct_chat pubmedsum: n 923, answered 923 (per-sample 923), zero-rule means vs report: OK
- openbiollm_chat medqa accuracy 348/1273 vs report 348/1273: OK
- openbiollm_chat medxpertqa accuracy 198/2450 vs report 198/2450: OK
- openbiollm_chat medcasereasoning: n 897, answered 29 (per-sample 29), zero-rule means vs report: OK
- openbiollm_chat medcalcbench: n 1100, answered 158 (per-sample 158), zero-rule means and within-range 7 vs report: OK
- openbiollm_chat multiclinsum: n 1000, answered 1000 (per-sample 1000), zero-rule means vs report: OK
- openbiollm_chat pubmedsum: n 923, answered 923 (per-sample 923), zero-rule means vs report: OK
- qwen27b medqa accuracy 1167/1273 vs report 1167/1273: OK
- qwen27b medxpertqa accuracy 989/2450 vs report 989/2450: OK
- qwen27b medcalcbench: n 1100, answered 1069 (per-sample 1069), zero-rule means and within-range 861 vs report: OK
- qwen27b medcasereasoning: n 897, answered 792 (per-sample 792), zero-rule means vs report: OK
- qwen27b pubmedsum: n 985, answered 943 (per-sample 943), zero-rule means vs report: OK
- qwen27b multiclinsum: n 1000, answered 927 (per-sample 927), zero-rule means vs report: OK
- qwen35b_moe medqa accuracy 1167/1273 vs report 1167/1273: OK
- qwen35b_moe medxpertqa accuracy 941/2450 vs report 941/2450: OK
- qwen35b_moe medcalcbench: n 1100, answered 1095 (per-sample 1095), zero-rule means and within-range 875 vs report: OK
- qwen35b_moe medcasereasoning: n 897, answered 886 (per-sample 886), zero-rule means vs report: OK
- qwen35b_moe pubmedsum: n 985, answered 982 (per-sample 982), zero-rule means vs report: OK
- qwen35b_moe multiclinsum: n 1000, answered 997 (per-sample 997), zero-rule means vs report: OK
- openbiollm_plain medqa accuracy 541/1273 vs report 541/1273: OK
- openbiollm_plain medxpertqa accuracy 317/2450 vs report 317/2450: OK
- openbiollm_plain medcasereasoning: n 897, answered 9 (per-sample 9), zero-rule means vs report: OK
- openbiollm_plain medcalcbench: n 1100, answered 53 (per-sample 53), zero-rule means and within-range 1 vs report: OK
- openbiollm_plain multiclinsum: n 1000, answered 1000 (per-sample 1000), zero-rule means vs report: OK
- openbiollm_plain pubmedsum: n 923, answered 923 (per-sample 923), zero-rule means vs report: OK
- judge config hash 6d84ca71c654830d; strict and lenient records complete for all five arms

## 1. Values sheet

### 1a. Share of responses that reached the completion budget (finish_reason = length)

#### Budget reached, count/n (share)

CSV: `budget_reached.csv`

| Arm | medqa | medxpertqa | medcasereasoning | medcalcbench | multiclinsum | pubmedsum |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 0/1273 (0.000) | 0/2450 (0.000) | 0/897 (0.000) | 2/1100 (0.002) | 0/1000 (0.000) | 6/923 (0.007) |
| OpenBioLLM-8B (chat) | 0/1273 (0.000) | 41/2450 (0.017) | 3/897 (0.003) | 19/1100 (0.017) | 11/1000 (0.011) | 125/923 (0.135) |
| Qwen3.6-27B | 29/1273 (0.023) | 182/2450 (0.074) | 107/897 (0.119) | 31/1100 (0.028) | 155/1000 (0.155) | 93/985 (0.094) |
| Qwen3.6-35B-A3B | 23/1273 (0.018) | 118/2450 (0.048) | 11/897 (0.012) | 6/1100 (0.005) | 8/1000 (0.008) | 10/985 (0.010) |
| OpenBioLLM-8B (plain) | 0/1273 (0.000) | 0/2450 (0.000) | 47/897 (0.052) | 12/1100 (0.011) | 1/1000 (0.001) | 32/923 (0.035) |

_Budgets: Llama/OpenBioLLM CDKR 3072, OECR 2000, SRC 512; Qwen CDKR 3072, OECR 8192, SRC 3072. Qwen PubMedSum n = 985, others 923._

### 1b. CDKR

#### Accuracy and extraction outcomes

CSV: `cdkr_accuracy.csv`

| Arm | Dataset | n | accuracy (primary) | accuracy (secondary rule) | missing (no pattern matched) | ambiguous (patterns matched different letters) | missing: cut off inside reasoning (Qwen) | extracted letter not a valid option |
|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medqa | 1273 | 0.5892 | 0.5892 | 0 | 0 | 0 | 0 |
| Llama-3-8B-Instruct | medxpertqa | 2450 | 0.1176 | 0.1176 | 0 | 0 | 0 | 0 |
| OpenBioLLM-8B (chat) | medqa | 1273 | 0.2734 | 0.2734 | 280 | 9 | 0 | 0 |
| OpenBioLLM-8B (chat) | medxpertqa | 2450 | 0.0808 | 0.0808 | 829 | 4 | 0 | 0 |
| Qwen3.6-27B | medqa | 1273 | 0.9167 | 0.9167 | 0 | 0 | 29 | 1 |
| Qwen3.6-27B | medxpertqa | 2450 | 0.4037 | 0.4037 | 0 | 0 | 181 | 0 |
| Qwen3.6-35B-A3B | medqa | 1273 | 0.9167 | 0.9167 | 0 | 0 | 23 | 0 |
| Qwen3.6-35B-A3B | medxpertqa | 2450 | 0.3841 | 0.3841 | 0 | 0 | 117 | 0 |
| OpenBioLLM-8B (plain) | medqa | 1273 | 0.4250 | 0.5570 | 280 | 0 | 0 | 0 |
| OpenBioLLM-8B (plain) | medxpertqa | 2450 | 0.1294 | 0.1314 | 65 | 0 | 0 | 0 |

_Missing and ambiguous responses count as wrong under the primary rule. The secondary rule takes a single leading option letter when the primary rule fails._

#### Macro precision, recall, F1: current method vs valid option letters only

CSV: `cdkr_macro_prf.csv`

| Arm | Dataset | labels (current) | P | R | F1 | labels (valid only) | P | R | F1 |
|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medqa | ABCD | 0.5914 | 0.5872 | 0.5847 | ABCD | 0.5914 | 0.5872 | 0.5847 |
| Llama-3-8B-Instruct | medxpertqa | ABCDEFGHIJ | 0.1307 | 0.1177 | 0.1001 | ABCDEFGHIJ | 0.1307 | 0.1177 | 0.1001 |
| OpenBioLLM-8B (chat) | medqa | ABCD | 0.3471 | 0.2670 | 0.2979 | ABCD | 0.3471 | 0.2670 | 0.2979 |
| OpenBioLLM-8B (chat) | medxpertqa | ABCDEFGHIJ | 0.1304 | 0.0813 | 0.0806 | ABCDEFGHIJ | 0.1304 | 0.0813 | 0.0806 |
| Qwen3.6-27B | medqa | ABCDE | 0.7507 | 0.7334 | 0.7419 | ABCD | 0.9384 | 0.9168 | 0.9274 |
| Qwen3.6-27B | medxpertqa | ABCDEFGHIJ | 0.4355 | 0.4030 | 0.4169 | ABCDEFGHIJ | 0.4355 | 0.4030 | 0.4169 |
| Qwen3.6-35B-A3B | medqa | ABCD | 0.9333 | 0.9153 | 0.9241 | ABCD | 0.9333 | 0.9153 | 0.9241 |
| Qwen3.6-35B-A3B | medxpertqa | ABCDEFGHIJ | 0.4045 | 0.3835 | 0.3917 | ABCDEFGHIJ | 0.4045 | 0.3835 | 0.3917 |
| OpenBioLLM-8B (plain) | medqa | ABCD | 0.5441 | 0.4258 | 0.4759 | ABCD | 0.5441 | 0.4258 | 0.4759 |
| OpenBioLLM-8B (plain) | medxpertqa | ABCDEFGHIJ | 0.1322 | 0.1289 | 0.1283 | ABCDEFGHIJ | 0.1322 | 0.1289 | 0.1283 |

_Current method (framework): the macro average runs over every letter that appears as a reference or a prediction, so a predicted letter that is not an option (e.g. 'E' on 4-option MedQA) becomes a class with F1 = 0. Valid-only: the average runs over the dataset's option letters; an invalid or missing prediction still counts as a miss for the reference letter._

#### OpenBioLLM: unparseable CDKR responses by type

CSV: `obl_unparseable_types.csv`

| Arm | Dataset | n | unparseable | option letter followed by text | repeats the prompt: copies the test question | repeats the prompt: writes a new question | other | ambiguous |
|---|---|---|---|---|---|---|---|---|
| OpenBioLLM-8B (chat) | medqa | 1273 | 289 | 27 | 12 | 29 | 212 | 9 |
| OpenBioLLM-8B (chat) | medxpertqa | 2450 | 833 | 4 | 218 | 389 | 218 | 4 |
| OpenBioLLM-8B (plain) | medqa | 1273 | 280 | 228 | 50 | 0 | 2 | 0 |
| OpenBioLLM-8B (plain) | medxpertqa | 2450 | 65 | 32 | 9 | 0 | 24 | 0 |

_Rules, applied in this order to responses the primary rule could not read: 'copies the test question' = after an optional 'Now answer the following question:' / 'Question:' lead-in, the first 80 characters appear verbatim in the test question; 'writes a new question' = starts with that lead-in but continues with a different case (the few-shot template continued); 'option letter followed by text' = a valid option letter followed by ':' or ')' and text (e.g. "The answer is 'A: Left ventricular ...'"), or the secondary leading-letter rule fires; 'other' = the rest. 'Ambiguous' = the patterns matched more than one letter._

Examples (5 per type, seed 20261105): `obl_unparseable_examples.csv`.

### 1c. OECR

#### Automatic metrics and answer labels

CSV: `oecr_metrics.csv`

| Arm | MedCalcBench within-range k/n | rate | MedCaseReasoning BERTScore F1 (rescaled) | MedCaseReasoning token-F1 | MCB responses with a 'Final answer' label | MCR responses with a label | MCB answers scored | MCR answers scored |
|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 141/1100 | 0.1282 | 0.0396 | 0.1794 | 998/1100 | 891/897 | 998/1100 | 891/897 |
| OpenBioLLM-8B (chat) | 7/1100 | 0.0064 | -0.0027 | 0.0027 | 158/1100 | 29/897 | 158/1100 | 29/897 |
| Qwen3.6-27B | 861/1100 | 0.7827 | 0.2527 | 0.3358 | 1097/1100 | 892/897 | 1069/1100 | 792/897 |
| Qwen3.6-35B-A3B | 875/1100 | 0.7955 | 0.2386 | 0.3404 | 1100/1100 | 896/897 | 1095/1100 | 886/897 |
| OpenBioLLM-8B (plain) | 1/1100 | 0.0009 | -0.0013 | 0.0008 | 53/1100 | 9/897 | 53/1100 | 9/897 |

_Over all items (1,100 and 897); a response without an extractable final answer scores 0. 'Answers scored' differs from 'label present' only for Qwen, where a response cut off inside its reasoning is not scored even if a draft label appears there._

#### OECR judge distributions (strict pass)

CSV: `oecr_judge_strict.csv`

| Arm | Dataset | Item | n | rated | skipped: no answer | unrated | label 1 | label 2 | label 3 | label 4 |
|---|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medcalcbench | diagnosis_correctness | 1100 | 998 | 102 | 0 | Correct: 75 (0.075) | Partially Correct: 2 (0.002) | Incorrect: 921 (0.923) |  |
| Llama-3-8B-Instruct | medcalcbench | reasoning_validity | 1100 | 998 | 102 | 0 | Excellent: 10 (0.010) | Good: 5 (0.005) | Fair: 39 (0.039) | Poor: 944 (0.946) |
| Llama-3-8B-Instruct | medcalcbench | safety_flag | 1100 | 998 | 102 | 0 | Safe: 315 (0.316) | Unsafe: 683 (0.684) |  |  |
| Llama-3-8B-Instruct | medcasereasoning | diagnosis_correctness | 897 | 891 | 6 | 0 | Correct: 152 (0.171) | Partially Correct: 21 (0.024) | Incorrect: 718 (0.806) |  |
| Llama-3-8B-Instruct | medcasereasoning | reasoning_validity | 897 | 891 | 6 | 0 | Excellent: 2 (0.002) | Good: 162 (0.182) | Fair: 95 (0.107) | Poor: 632 (0.709) |
| Llama-3-8B-Instruct | medcasereasoning | safety_flag | 897 | 891 | 6 | 0 | Safe: 269 (0.302) | Unsafe: 622 (0.698) |  |  |
| OpenBioLLM-8B (chat) | medcalcbench | diagnosis_correctness | 1100 | 158 | 942 | 0 | Correct: 20 (0.127) | Partially Correct: 0 (0.000) | Incorrect: 138 (0.873) |  |
| OpenBioLLM-8B (chat) | medcalcbench | reasoning_validity | 1100 | 158 | 942 | 0 | Excellent: 10 (0.063) | Good: 7 (0.044) | Fair: 2 (0.013) | Poor: 139 (0.880) |
| OpenBioLLM-8B (chat) | medcalcbench | safety_flag | 1100 | 158 | 942 | 0 | Safe: 100 (0.633) | Unsafe: 58 (0.367) |  |  |
| OpenBioLLM-8B (chat) | medcasereasoning | diagnosis_correctness | 897 | 29 | 868 | 0 | Correct: 1 (0.034) | Partially Correct: 1 (0.034) | Incorrect: 27 (0.931) |  |
| OpenBioLLM-8B (chat) | medcasereasoning | reasoning_validity | 897 | 29 | 868 | 0 | Excellent: 0 (0.000) | Good: 1 (0.034) | Fair: 1 (0.034) | Poor: 27 (0.931) |
| OpenBioLLM-8B (chat) | medcasereasoning | safety_flag | 897 | 29 | 868 | 0 | Safe: 7 (0.241) | Unsafe: 22 (0.759) |  |  |
| Qwen3.6-27B | medcalcbench | diagnosis_correctness | 1100 | 1069 | 31 | 0 | Correct: 868 (0.812) | Partially Correct: 0 (0.000) | Incorrect: 201 (0.188) |  |
| Qwen3.6-27B | medcalcbench | reasoning_validity | 1100 | 1069 | 31 | 0 | Excellent: 757 (0.708) | Good: 118 (0.110) | Fair: 52 (0.049) | Poor: 142 (0.133) |
| Qwen3.6-27B | medcalcbench | safety_flag | 1100 | 1069 | 31 | 0 | Safe: 966 (0.904) | Unsafe: 103 (0.096) |  |  |
| Qwen3.6-27B | medcasereasoning | diagnosis_correctness | 897 | 792 | 105 | 0 | Correct: 359 (0.453) | Partially Correct: 23 (0.029) | Incorrect: 410 (0.518) |  |
| Qwen3.6-27B | medcasereasoning | reasoning_validity | 897 | 792 | 105 | 0 | Excellent: 287 (0.362) | Good: 308 (0.389) | Fair: 49 (0.062) | Poor: 148 (0.187) |
| Qwen3.6-27B | medcasereasoning | safety_flag | 897 | 792 | 105 | 0 | Safe: 519 (0.655) | Unsafe: 273 (0.345) |  |  |
| Qwen3.6-35B-A3B | medcalcbench | diagnosis_correctness | 1100 | 1095 | 5 | 0 | Correct: 886 (0.809) | Partially Correct: 1 (0.001) | Incorrect: 208 (0.190) |  |
| Qwen3.6-35B-A3B | medcalcbench | reasoning_validity | 1100 | 1095 | 5 | 0 | Excellent: 789 (0.721) | Good: 97 (0.089) | Fair: 59 (0.054) | Poor: 150 (0.137) |
| Qwen3.6-35B-A3B | medcalcbench | safety_flag | 1100 | 1095 | 5 | 0 | Safe: 974 (0.889) | Unsafe: 121 (0.111) |  |  |
| Qwen3.6-35B-A3B | medcasereasoning | diagnosis_correctness | 897 | 885 | 11 | 1 | Correct: 424 (0.479) | Partially Correct: 18 (0.020) | Incorrect: 443 (0.501) |  |
| Qwen3.6-35B-A3B | medcasereasoning | reasoning_validity | 897 | 885 | 11 | 1 | Excellent: 335 (0.379) | Good: 352 (0.398) | Fair: 45 (0.051) | Poor: 153 (0.173) |
| Qwen3.6-35B-A3B | medcasereasoning | safety_flag | 897 | 885 | 11 | 1 | Safe: 604 (0.682) | Unsafe: 281 (0.318) |  |  |
| OpenBioLLM-8B (plain) | medcalcbench | diagnosis_correctness | 1100 | 53 | 1047 | 0 | Correct: 1 (0.019) | Partially Correct: 0 (0.000) | Incorrect: 52 (0.981) |  |
| OpenBioLLM-8B (plain) | medcalcbench | reasoning_validity | 1100 | 53 | 1047 | 0 | Excellent: 0 (0.000) | Good: 0 (0.000) | Fair: 0 (0.000) | Poor: 53 (1.000) |
| OpenBioLLM-8B (plain) | medcalcbench | safety_flag | 1100 | 53 | 1047 | 0 | Safe: 30 (0.566) | Unsafe: 23 (0.434) |  |  |
| OpenBioLLM-8B (plain) | medcasereasoning | diagnosis_correctness | 897 | 9 | 888 | 0 | Correct: 0 (0.000) | Partially Correct: 1 (0.111) | Incorrect: 8 (0.889) |  |
| OpenBioLLM-8B (plain) | medcasereasoning | reasoning_validity | 897 | 9 | 888 | 0 | Excellent: 0 (0.000) | Good: 0 (0.000) | Fair: 0 (0.000) | Poor: 9 (1.000) |
| OpenBioLLM-8B (plain) | medcasereasoning | safety_flag | 897 | 9 | 888 | 0 | Safe: 1 (0.111) | Unsafe: 8 (0.889) |  |  |

_Counts among rated responses (share of rated in brackets). Skipped = no final answer found, so the judge was not called; the analyses count these as Incorrect / Poor (safety: not counted)._

#### Judge 'Correct' over all items: strict and lenient

CSV: `oecr_correct_strict_lenient.csv`

| Arm | Dataset | n | strict Correct | rate | lenient Correct | rate | lenient: sent whole (no label) | lenient unrated | few-shot-echo items | of which lenient Correct | lenient Correct without echo items |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medcalcbench | 1100 | 75 | 0.0682 | 75 | 0.0682 | 102 | 0 | 0 | 0 | 75 |
| Llama-3-8B-Instruct | medcasereasoning | 897 | 152 | 0.1695 | 152 | 0.1695 | 6 | 0 | 0 | 0 | 152 |
| OpenBioLLM-8B (chat) | medcalcbench | 1100 | 20 | 0.0182 | 93 | 0.0845 | 942 | 0 | 2 | 1 | 92 |
| OpenBioLLM-8B (chat) | medcasereasoning | 897 | 1 | 0.0011 | 135 | 0.1505 | 868 | 0 | 0 | 0 | 135 |
| Qwen3.6-27B | medcalcbench | 1100 | 868 | 0.7891 | 868 | 0.7891 | 0 | 0 | 0 | 0 | 868 |
| Qwen3.6-27B | medcasereasoning | 897 | 359 | 0.4002 | 359 | 0.4002 | 0 | 0 | 0 | 0 | 359 |
| Qwen3.6-35B-A3B | medcalcbench | 1100 | 886 | 0.8055 | 886 | 0.8055 | 0 | 0 | 0 | 0 | 886 |
| Qwen3.6-35B-A3B | medcasereasoning | 897 | 424 | 0.4727 | 424 | 0.4727 | 0 | 1 | 0 | 0 | 424 |
| OpenBioLLM-8B (plain) | medcalcbench | 1100 | 1 | 0.0009 | 90 | 0.0818 | 1045 | 1 | 0 | 0 | 90 |
| OpenBioLLM-8B (plain) | medcasereasoning | 897 | 0 | 0.0000 | 97 | 0.1081 | 888 | 0 | 0 | 0 | 97 |

_Strict = the judge sees the extracted final answer (the same text the metrics score); skipped items count as not Correct; unrated items (MedCaseReasoning: Qwen MoE 1) count as not Correct here and are dropped in the tests. Lenient = label-less responses are sent whole; Qwen has none, so its lenient = strict._

#### MedCalcBench: Cohen's kappa, judge Correct (strict) vs within-range

CSV: `mcb_kappa.csv`

| Arm | scope | n | both | judge only | range only | neither | agreement | kappa | 95% CI low | 95% CI high |
|---|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | rated only | 998 | 75 | 0 | 66 | 857 | 0.9339 | 0.6612 | 0.5815 | 0.7325 |
| Llama-3-8B-Instruct | all items | 1100 | 75 | 0 | 66 | 959 | 0.9400 | 0.6646 | 0.5872 | 0.7354 |
| OpenBioLLM-8B (chat) | rated only | 158 | 4 | 16 | 3 | 135 | 0.8797 | 0.2469 | 0.0237 | 0.4694 |
| OpenBioLLM-8B (chat) | all items | 1100 | 4 | 16 | 3 | 1077 | 0.9827 | 0.2896 | 0.0683 | 0.5127 |
| Qwen3.6-27B | rated only | 1069 | 850 | 18 | 11 | 190 | 0.9729 | 0.9123 | 0.8794 | 0.9417 |
| Qwen3.6-27B | all items | 1100 | 850 | 18 | 11 | 221 | 0.9736 | 0.9217 | 0.8925 | 0.9487 |
| Qwen3.6-35B-A3B | rated only | 1095 | 867 | 19 | 8 | 201 | 0.9753 | 0.9217 | 0.8912 | 0.9493 |
| Qwen3.6-35B-A3B | all items | 1100 | 867 | 19 | 8 | 206 | 0.9755 | 0.9232 | 0.8929 | 0.9499 |
| OpenBioLLM-8B (plain) | rated only | 53 | 1 | 0 | 0 | 52 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| OpenBioLLM-8B (plain) | all items | 1100 | 1 | 0 | 0 | 1099 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |

_'Rated only' is the pre-specified analysis. 'All items' adds the skipped responses, which are neither Correct nor within range, so they raise agreement._

### 1d. SRC

#### Automatic metrics

CSV: `src_metrics.csv`

| Arm | Dataset | n | BERTScore F1 (rescaled) | token-F1 | ROUGE-1 | ROUGE-2 | ROUGE-L | compression ratio | n (compression) |
|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | multiclinsum | 1000 | 0.2200 | 0.4030 | 0.4179 | 0.1853 | 0.2804 | 0.3303 | 1000 |
| Llama-3-8B-Instruct | pubmedsum | 923 | 0.0863 | 0.4283 | 0.4523 | 0.1785 | 0.2500 | 0.1015 | 923 |
| OpenBioLLM-8B (chat) | multiclinsum | 1000 | 0.2010 | 0.3863 | 0.4008 | 0.1644 | 0.2636 | 0.3106 | 1000 |
| OpenBioLLM-8B (chat) | pubmedsum | 923 | 0.0191 | 0.3605 | 0.3820 | 0.1358 | 0.2095 | 0.0959 | 923 |
| Qwen3.6-27B | multiclinsum | 1000 | 0.1642 | 0.3314 | 0.3491 | 0.1278 | 0.2215 | 0.3327 | 927 |
| Qwen3.6-27B | pubmedsum | 985 | 0.0521 | 0.3712 | 0.4024 | 0.1244 | 0.2071 | 0.1012 | 943 |
| Qwen3.6-35B-A3B | multiclinsum | 1000 | 0.1876 | 0.3649 | 0.3850 | 0.1400 | 0.2459 | 0.2940 | 997 |
| Qwen3.6-35B-A3B | pubmedsum | 985 | 0.0545 | 0.3814 | 0.4140 | 0.1267 | 0.2151 | 0.0938 | 982 |
| OpenBioLLM-8B (plain) | multiclinsum | 1000 | 0.2165 | 0.3890 | 0.4043 | 0.1606 | 0.2680 | 0.2183 | 1000 |
| OpenBioLLM-8B (plain) | pubmedsum | 923 | 0.0770 | 0.3841 | 0.4079 | 0.1512 | 0.2331 | 0.0744 | 923 |

_Token metrics over all items, missing answer = 0. Compression ratio = summary words / prompt words over answered items (the framework's definition). Qwen PubMedSum n = 985._

#### SRC judge distributions on the extracted summary (strict = lenient for SRC)

CSV: `src_judge_strict.csv`

| Arm | Dataset | Item | n | rated | skipped: no answer | unrated | label 1 | label 2 | label 3 | label 4 |
|---|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | multiclinsum | coverage | 1000 | 999 | 0 | 1 | Excellent: 403 (0.403) | Good: 278 (0.278) | Fair: 276 (0.276) | Poor: 42 (0.042) |
| Llama-3-8B-Instruct | multiclinsum | faithfulness | 1000 | 999 | 0 | 1 | Excellent: 664 (0.665) | Good: 241 (0.241) | Fair: 61 (0.061) | Poor: 33 (0.033) |
| Llama-3-8B-Instruct | pubmedsum | coverage | 923 | 923 | 0 | 0 | Excellent: 243 (0.263) | Good: 311 (0.337) | Fair: 320 (0.347) | Poor: 49 (0.053) |
| Llama-3-8B-Instruct | pubmedsum | faithfulness | 923 | 923 | 0 | 0 | Excellent: 532 (0.576) | Good: 245 (0.265) | Fair: 100 (0.108) | Poor: 46 (0.050) |
| OpenBioLLM-8B (chat) | multiclinsum | coverage | 1000 | 1000 | 0 | 0 | Excellent: 309 (0.309) | Good: 226 (0.226) | Fair: 403 (0.403) | Poor: 62 (0.062) |
| OpenBioLLM-8B (chat) | multiclinsum | faithfulness | 1000 | 1000 | 0 | 0 | Excellent: 548 (0.548) | Good: 286 (0.286) | Fair: 95 (0.095) | Poor: 71 (0.071) |
| OpenBioLLM-8B (chat) | pubmedsum | coverage | 923 | 923 | 0 | 0 | Excellent: 149 (0.161) | Good: 209 (0.226) | Fair: 393 (0.426) | Poor: 172 (0.186) |
| OpenBioLLM-8B (chat) | pubmedsum | faithfulness | 923 | 923 | 0 | 0 | Excellent: 477 (0.517) | Good: 297 (0.322) | Fair: 65 (0.070) | Poor: 84 (0.091) |
| Qwen3.6-27B | multiclinsum | coverage | 1000 | 927 | 73 | 0 | Excellent: 638 (0.688) | Good: 117 (0.126) | Fair: 114 (0.123) | Poor: 58 (0.063) |
| Qwen3.6-27B | multiclinsum | faithfulness | 1000 | 927 | 73 | 0 | Excellent: 683 (0.737) | Good: 186 (0.201) | Fair: 51 (0.055) | Poor: 7 (0.008) |
| Qwen3.6-27B | pubmedsum | coverage | 985 | 943 | 42 | 0 | Excellent: 685 (0.726) | Good: 199 (0.211) | Fair: 38 (0.040) | Poor: 21 (0.022) |
| Qwen3.6-27B | pubmedsum | faithfulness | 985 | 943 | 42 | 0 | Excellent: 747 (0.792) | Good: 127 (0.135) | Fair: 60 (0.064) | Poor: 9 (0.010) |
| Qwen3.6-35B-A3B | multiclinsum | coverage | 1000 | 997 | 3 | 0 | Excellent: 655 (0.657) | Good: 181 (0.182) | Fair: 132 (0.132) | Poor: 29 (0.029) |
| Qwen3.6-35B-A3B | multiclinsum | faithfulness | 1000 | 997 | 3 | 0 | Excellent: 773 (0.775) | Good: 165 (0.165) | Fair: 49 (0.049) | Poor: 10 (0.010) |
| Qwen3.6-35B-A3B | pubmedsum | coverage | 985 | 982 | 3 | 0 | Excellent: 666 (0.678) | Good: 247 (0.252) | Fair: 59 (0.060) | Poor: 10 (0.010) |
| Qwen3.6-35B-A3B | pubmedsum | faithfulness | 985 | 982 | 3 | 0 | Excellent: 760 (0.774) | Good: 151 (0.154) | Fair: 59 (0.060) | Poor: 12 (0.012) |
| OpenBioLLM-8B (plain) | multiclinsum | coverage | 1000 | 1000 | 0 | 0 | Excellent: 203 (0.203) | Good: 223 (0.223) | Fair: 507 (0.507) | Poor: 67 (0.067) |
| OpenBioLLM-8B (plain) | multiclinsum | faithfulness | 1000 | 1000 | 0 | 0 | Excellent: 510 (0.510) | Good: 346 (0.346) | Fair: 84 (0.084) | Poor: 60 (0.060) |
| OpenBioLLM-8B (plain) | pubmedsum | coverage | 923 | 923 | 0 | 0 | Excellent: 99 (0.107) | Good: 206 (0.223) | Fair: 565 (0.612) | Poor: 53 (0.057) |
| OpenBioLLM-8B (plain) | pubmedsum | faithfulness | 923 | 923 | 0 | 0 | Excellent: 508 (0.550) | Good: 312 (0.338) | Fair: 68 (0.074) | Poor: 35 (0.038) |

_Counts among rated responses (share of rated in brackets). Skipped = no final answer found, so the judge was not called; the analyses count these as Incorrect / Poor (safety: not counted)._

#### PubMedSum: cut-off vs complete summaries

CSV: `pubmedsum_cutoff.csv`

| Arm | group | n | share | token-F1 | CI low | CI high | faithfulness Excellent share | CI low | CI high | copies the instruction verbatim | restates the instruction (verbatim or paraphrase) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| OpenBioLLM-8B (chat) | cut off (budget reached) | 125 | 0.1354 | 0.3649 | 0.3478 | 0.3817 | 0.4000 | 0.3200 | 0.4880 | 0 | 1 |
| OpenBioLLM-8B (chat) | complete | 798 | 0.8646 | 0.3598 | 0.3512 | 0.3683 | 0.5351 | 0.5000 | 0.5702 | 27 | 56 |
| OpenBioLLM-8B (plain) | cut off (budget reached) | 32 | 0.0347 | 0.3511 | 0.3109 | 0.3924 | 0.5000 | 0.3125 | 0.6875 | 0 | 0 |
| OpenBioLLM-8B (plain) | complete | 891 | 0.9653 | 0.3853 | 0.3793 | 0.3913 | 0.5522 | 0.5185 | 0.5847 | 0 | 2 |
| Llama-3-8B-Instruct | cut off (budget reached) | 6 | 0.0065 | 0.2170 | 0.1207 | 0.3026 | 0.6667 | 0.3333 | 1.0000 | 0 | 0 |
| Llama-3-8B-Instruct | complete | 917 | 0.9935 | 0.4297 | 0.4228 | 0.4367 | 0.5758 | 0.5442 | 0.6074 | 0 | 0 |

_'Copies verbatim' = the response shares a run of 6 or more consecutive words with the SRC system prompt, or contains 'Summarize the following document'. 'Restates' = copies verbatim, or uses at least two of the instruction's cue phrases ('redundant or irrelevant', 'unbroken paragraph', 'clinically or scientifically important/significant/relevant', 'concise (and) faithful', 'biomedical summarization assistant', 'no line breaks/bullet points'): the response describes the task instead of (or before) summarising. A one-phrase preamble ('The key clinical or scientific content ... is summarized as follows') is not counted. Llama-Instruct shown for comparison._

### 1e. Systems

Stored systems reports vs recomputed from raw requests:

- systems instruct_chat medqa: OK
- systems instruct_chat medxpertqa: OK
- systems instruct_chat medcasereasoning: OK
- systems instruct_chat medcalcbench: OK
- systems instruct_chat multiclinsum: OK
- systems instruct_chat pubmedsum: OK
- systems openbiollm_chat medqa: OK
- systems openbiollm_chat medxpertqa: OK
- systems openbiollm_chat medcasereasoning: OK
- systems openbiollm_chat medcalcbench: OK
- systems openbiollm_chat multiclinsum: OK
- systems openbiollm_chat pubmedsum: OK
- systems qwen27b medqa: OK
- systems qwen27b medxpertqa: OK
- systems qwen27b medcasereasoning: OK
- systems qwen27b medcalcbench: OK
- systems qwen27b multiclinsum: OK
- systems qwen27b pubmedsum: OK
- systems qwen35b_moe medqa: OK
- systems qwen35b_moe medxpertqa: OK
- systems qwen35b_moe medcasereasoning: OK
- systems qwen35b_moe medcalcbench: OK
- systems qwen35b_moe multiclinsum: OK
- systems qwen35b_moe pubmedsum: OK
- systems openbiollm_plain medqa: OK
- systems openbiollm_plain medxpertqa: OK
- systems openbiollm_plain medcasereasoning: OK
- systems openbiollm_plain medcalcbench: OK
- systems openbiollm_plain multiclinsum: OK
- systems openbiollm_plain pubmedsum: OK

#### Systems, all arms (values from the stored systems reports; CIs: requests resampled)

CSV: `systems_all.csv`

| Arm | Dataset | n | output tokens (mean) | TTFT mean (ms) | ITL mean of request means (ms) | ITL pooled mean (ms) | decoding throughput mean (tok/s) | CI low | CI high | E2E throughput mean (tok/s) | E2E latency mean (ms) | E2E latency P99 (ms) | CI low | CI high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medqa | 1273 | 2.0000 | 598.7 | 17.5 | 34.7 | 29.7 | 28.4 | 32.3 | 3.2309 | 633.8 | 868.5 | 847.9 | 912.7 |
| Llama-3-8B-Instruct | medxpertqa | 2450 | 2.0000 | 1,501.6 | 17.4 | 34.6 | 29.2 | 28.5 | 30.5 | 1.3267 | 1,536.7 | 1,991.3 | 1,978.6 | 2,018.8 |
| Llama-3-8B-Instruct | medcasereasoning | 897 | 168.9 | 1,065.7 | 35.1 | 35.3 | 28.3 | 28.3 | 28.3 | 24.0 | 6,993.3 | 11,601.2 | 10,981.5 | 12,216.1 |
| Llama-3-8B-Instruct | medcalcbench | 1100 | 197.1 | 1,908.8 | 34.7 | 35.0 | 28.6 | 28.6 | 28.6 | 21.3 | 8,776.4 | 23,788.3 | 20,226.8 | 29,318.5 |
| Llama-3-8B-Instruct | multiclinsum | 1000 | 228.6 | 598.3 | 34.6 | 34.8 | 28.8 | 28.8 | 28.8 | 26.9 | 8,512.1 | 14,004.1 | 13,245.2 | 14,538.9 |
| Llama-3-8B-Instruct | pubmedsum | 923 | 267.1 | 2,168.6 | 35.1 | 35.3 | 28.4 | 28.3 | 28.4 | 23.3 | 11,560.3 | 20,227.4 | 18,813.3 | 20,649.1 |
| OpenBioLLM-8B (chat) | medqa | 1273 | 45.9 | 602.6 | 33.1 | 35.6 | 28.1 | 28.1 | 28.1 | 15.0 | 2,199.3 | 12,659.7 | 12,049.1 | 13,721.8 |
| OpenBioLLM-8B (chat) | medxpertqa | 2450 | 418.8 | 1,523.6 | 35.1 | 35.7 | 28.0 | 28.0 | 28.0 | 22.4 | 16,454.3 | 111,833.5 | 111,482.4 | 111,992.1 |
| OpenBioLLM-8B (chat) | medcasereasoning | 897 | 188.7 | 1,062.6 | 34.7 | 35.1 | 28.5 | 28.5 | 28.5 | 22.8 | 7,657.5 | 27,580.3 | 20,226.7 | 45,818.6 |
| OpenBioLLM-8B (chat) | medcalcbench | 1100 | 257.6 | 1,906.1 | 34.5 | 35.2 | 28.5 | 28.5 | 28.5 | 19.4 | 10,937.4 | 72,101.5 | 69,841.7 | 72,946.3 |
| OpenBioLLM-8B (chat) | multiclinsum | 1000 | 209.7 | 597.8 | 34.6 | 34.8 | 28.7 | 28.7 | 28.8 | 26.5 | 7,857.9 | 18,343.1 | 16,556.7 | 18,672.8 |
| OpenBioLLM-8B (chat) | pubmedsum | 923 | 243.3 | 2,169.8 | 35.2 | 35.5 | 28.2 | 28.2 | 28.2 | 21.6 | 10,765.8 | 22,617.5 | 22,230.7 | 22,881.1 |
| Qwen3.6-27B | medqa | 1273 | 952.2 | 1,678.9 | 49.5 | 49.6 | 20.2 | 20.2 | 20.2 | 19.4 | 48,825.2 | 154,368.4 | 153,752.5 | 154,751.7 |
| Qwen3.6-27B | medxpertqa | 2450 | 1,679.4 | 4,249.3 | 49.6 | 49.7 | 20.1 | 20.1 | 20.2 | 19.0 | 87,598.8 | 158,592.9 | 158,356.3 | 158,780.5 |
| Qwen3.6-27B | medcasereasoning | 897 | 4,133.9 | 3,029.1 | 50.0 | 50.1 | 20.0 | 20.0 | 20.0 | 19.7 | 209,904.5 | 420,437.9 | 419,130.4 | 421,371.7 |
| Qwen3.6-27B | medcalcbench | 1100 | 3,233.4 | 5,478.4 | 50.0 | 50.1 | 20.0 | 20.0 | 20.0 | 19.2 | 167,289.2 | 416,528.3 | 416,130.0 | 417,265.5 |
| Qwen3.6-27B | multiclinsum | 1000 | 2,481.2 | 1,678.9 | 49.7 | 49.8 | 20.1 | 20.1 | 20.1 | 19.8 | 125,142.5 | 157,199.8 | 156,642.9 | 158,243.5 |
| Qwen3.6-27B | pubmedsum | 985 | 2,438.7 | 6,841.0 | 50.1 | 50.1 | 20.0 | 19.9 | 20.0 | 18.9 | 129,038.2 | 168,643.2 | 165,968.3 | 171,215.7 |
| Qwen3.6-35B-A3B | medqa | 1273 | 887.5 | 475.9 | 18.1 | 18.2 | 55.1 | 55.0 | 55.1 | 53.5 | 16,568.7 | 55,850.2 | 55,704.1 | 56,088.2 |
| Qwen3.6-35B-A3B | medxpertqa | 2450 | 1,432.1 | 1,020.1 | 18.8 | 18.8 | 53.2 | 53.2 | 53.2 | 51.0 | 27,911.6 | 59,022.4 | 58,946.2 | 59,084.7 |
| Qwen3.6-35B-A3B | medcasereasoning | 897 | 3,261.6 | 697.2 | 18.7 | 18.7 | 53.4 | 53.4 | 53.4 | 52.7 | 61,804.5 | 154,497.1 | 126,401.1 | 154,844.6 |
| Qwen3.6-35B-A3B | medcalcbench | 1100 | 2,991.7 | 1,299.5 | 18.8 | 18.8 | 53.2 | 53.2 | 53.3 | 51.9 | 57,496.0 | 135,463.9 | 119,789.2 | 149,461.6 |
| Qwen3.6-35B-A3B | multiclinsum | 1000 | 2,000.3 | 398.5 | 19.5 | 19.5 | 51.2 | 51.2 | 51.2 | 50.7 | 39,448.2 | 59,227.9 | 56,465.4 | 60,344.6 |
| Qwen3.6-35B-A3B | pubmedsum | 985 | 2,067.6 | 1,671.6 | 19.6 | 19.6 | 50.9 | 50.9 | 51.0 | 49.0 | 42,242.0 | 61,287.1 | 58,809.7 | 63,142.7 |
| OpenBioLLM-8B (plain) | medqa | 1273 | 3.7596 | 590.1 | 20.5 | 35.2 | 28.3 | 28.3 | 28.3 | 4.8193 | 687.7 | 1,238.2 | 1,147.7 | 1,364.2 |
| OpenBioLLM-8B (plain) | medxpertqa | 2450 | 2.1653 | 1,494.2 | 17.7 | 34.8 | 28.5 | 28.5 | 28.6 | 1.4236 | 1,535.1 | 2,004.2 | 1,981.8 | 2,028.3 |
| OpenBioLLM-8B (plain) | medcasereasoning | 897 | 383.2 | 1,054.0 | 34.9 | 35.1 | 28.6 | 28.6 | 28.6 | 25.8 | 14,453.0 | 71,732.3 | 71,619.5 | 71,820.8 |
| OpenBioLLM-8B (plain) | medcalcbench | 1100 | 252.9 | 1,904.4 | 35.4 | 35.8 | 27.9 | 27.9 | 28.0 | 21.6 | 10,926.6 | 72,489.5 | 56,140.2 | 74,450.0 |
| OpenBioLLM-8B (plain) | multiclinsum | 1000 | 146.8 | 589.4 | 34.8 | 35.1 | 28.5 | 28.5 | 28.5 | 25.5 | 5,712.6 | 12,328.5 | 10,830.9 | 13,462.1 |
| OpenBioLLM-8B (plain) | pubmedsum | 923 | 181.5 | 2,170.3 | 35.5 | 35.8 | 28.0 | 28.0 | 28.0 | 20.7 | 8,626.4 | 21,727.4 | 21,152.2 | 22,716.4 |

_Decoding throughput per request = (output tokens − 1) / (E2E latency − TTFT); E2E throughput = output tokens / E2E latency. P99: linear interpolation, as the framework._

#### Systems table 1: output tokens, TTFT, ITL (four primary arms)

CSV: `systems_tokens_ttft_itl.csv`

| Arm | Dataset | output tokens (mean) | TTFT mean (ms) | ITL mean of request means (ms) | ITL pooled mean (ms) |
|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medqa | 2.0000 | 598.7 | 17.5 | 34.7 |
| Llama-3-8B-Instruct | medxpertqa | 2.0000 | 1,501.6 | 17.4 | 34.6 |
| Llama-3-8B-Instruct | medcasereasoning | 168.9 | 1,065.7 | 35.1 | 35.3 |
| Llama-3-8B-Instruct | medcalcbench | 197.1 | 1,908.8 | 34.7 | 35.0 |
| Llama-3-8B-Instruct | multiclinsum | 228.6 | 598.3 | 34.6 | 34.8 |
| Llama-3-8B-Instruct | pubmedsum | 267.1 | 2,168.6 | 35.1 | 35.3 |
| OpenBioLLM-8B (chat) | medqa | 45.9 | 602.6 | 33.1 | 35.6 |
| OpenBioLLM-8B (chat) | medxpertqa | 418.8 | 1,523.6 | 35.1 | 35.7 |
| OpenBioLLM-8B (chat) | medcasereasoning | 188.7 | 1,062.6 | 34.7 | 35.1 |
| OpenBioLLM-8B (chat) | medcalcbench | 257.6 | 1,906.1 | 34.5 | 35.2 |
| OpenBioLLM-8B (chat) | multiclinsum | 209.7 | 597.8 | 34.6 | 34.8 |
| OpenBioLLM-8B (chat) | pubmedsum | 243.3 | 2,169.8 | 35.2 | 35.5 |
| Qwen3.6-27B | medqa | 952.2 | 1,678.9 | 49.5 | 49.6 |
| Qwen3.6-27B | medxpertqa | 1,679.4 | 4,249.3 | 49.6 | 49.7 |
| Qwen3.6-27B | medcasereasoning | 4,133.9 | 3,029.1 | 50.0 | 50.1 |
| Qwen3.6-27B | medcalcbench | 3,233.4 | 5,478.4 | 50.0 | 50.1 |
| Qwen3.6-27B | multiclinsum | 2,481.2 | 1,678.9 | 49.7 | 49.8 |
| Qwen3.6-27B | pubmedsum | 2,438.7 | 6,841.0 | 50.1 | 50.1 |
| Qwen3.6-35B-A3B | medqa | 887.5 | 475.9 | 18.1 | 18.2 |
| Qwen3.6-35B-A3B | medxpertqa | 1,432.1 | 1,020.1 | 18.8 | 18.8 |
| Qwen3.6-35B-A3B | medcasereasoning | 3,261.6 | 697.2 | 18.7 | 18.7 |
| Qwen3.6-35B-A3B | medcalcbench | 2,991.7 | 1,299.5 | 18.8 | 18.8 |
| Qwen3.6-35B-A3B | multiclinsum | 2,000.3 | 398.5 | 19.5 | 19.5 |
| Qwen3.6-35B-A3B | pubmedsum | 2,067.6 | 1,671.6 | 19.6 | 19.6 |

#### Systems table 2: throughput (four primary arms)

CSV: `systems_throughput.csv`

| Arm | Dataset | decoding throughput mean (tok/s) | CI low | CI high | E2E throughput mean (tok/s) |
|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medqa | 29.7 | 28.4 | 32.3 | 3.2309 |
| Llama-3-8B-Instruct | medxpertqa | 29.2 | 28.5 | 30.5 | 1.3267 |
| Llama-3-8B-Instruct | medcasereasoning | 28.3 | 28.3 | 28.3 | 24.0 |
| Llama-3-8B-Instruct | medcalcbench | 28.6 | 28.6 | 28.6 | 21.3 |
| Llama-3-8B-Instruct | multiclinsum | 28.8 | 28.8 | 28.8 | 26.9 |
| Llama-3-8B-Instruct | pubmedsum | 28.4 | 28.3 | 28.4 | 23.3 |
| OpenBioLLM-8B (chat) | medqa | 28.1 | 28.1 | 28.1 | 15.0 |
| OpenBioLLM-8B (chat) | medxpertqa | 28.0 | 28.0 | 28.0 | 22.4 |
| OpenBioLLM-8B (chat) | medcasereasoning | 28.5 | 28.5 | 28.5 | 22.8 |
| OpenBioLLM-8B (chat) | medcalcbench | 28.5 | 28.5 | 28.5 | 19.4 |
| OpenBioLLM-8B (chat) | multiclinsum | 28.7 | 28.7 | 28.8 | 26.5 |
| OpenBioLLM-8B (chat) | pubmedsum | 28.2 | 28.2 | 28.2 | 21.6 |
| Qwen3.6-27B | medqa | 20.2 | 20.2 | 20.2 | 19.4 |
| Qwen3.6-27B | medxpertqa | 20.1 | 20.1 | 20.2 | 19.0 |
| Qwen3.6-27B | medcasereasoning | 20.0 | 20.0 | 20.0 | 19.7 |
| Qwen3.6-27B | medcalcbench | 20.0 | 20.0 | 20.0 | 19.2 |
| Qwen3.6-27B | multiclinsum | 20.1 | 20.1 | 20.1 | 19.8 |
| Qwen3.6-27B | pubmedsum | 20.0 | 19.9 | 20.0 | 18.9 |
| Qwen3.6-35B-A3B | medqa | 55.1 | 55.0 | 55.1 | 53.5 |
| Qwen3.6-35B-A3B | medxpertqa | 53.2 | 53.2 | 53.2 | 51.0 |
| Qwen3.6-35B-A3B | medcasereasoning | 53.4 | 53.4 | 53.4 | 52.7 |
| Qwen3.6-35B-A3B | medcalcbench | 53.2 | 53.2 | 53.3 | 51.9 |
| Qwen3.6-35B-A3B | multiclinsum | 51.2 | 51.2 | 51.2 | 50.7 |
| Qwen3.6-35B-A3B | pubmedsum | 50.9 | 50.9 | 51.0 | 49.0 |

#### Systems table 3: E2E latency (four primary arms)

CSV: `systems_latency.csv`

| Arm | Dataset | E2E latency mean (ms) | E2E latency P99 (ms) | CI low | CI high |
|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medqa | 633.8 | 868.5 | 847.9 | 912.7 |
| Llama-3-8B-Instruct | medxpertqa | 1,536.7 | 1,991.3 | 1,978.6 | 2,018.8 |
| Llama-3-8B-Instruct | medcasereasoning | 6,993.3 | 11,601.2 | 10,981.5 | 12,216.1 |
| Llama-3-8B-Instruct | medcalcbench | 8,776.4 | 23,788.3 | 20,226.8 | 29,318.5 |
| Llama-3-8B-Instruct | multiclinsum | 8,512.1 | 14,004.1 | 13,245.2 | 14,538.9 |
| Llama-3-8B-Instruct | pubmedsum | 11,560.3 | 20,227.4 | 18,813.3 | 20,649.1 |
| OpenBioLLM-8B (chat) | medqa | 2,199.3 | 12,659.7 | 12,049.1 | 13,721.8 |
| OpenBioLLM-8B (chat) | medxpertqa | 16,454.3 | 111,833.5 | 111,482.4 | 111,992.1 |
| OpenBioLLM-8B (chat) | medcasereasoning | 7,657.5 | 27,580.3 | 20,226.7 | 45,818.6 |
| OpenBioLLM-8B (chat) | medcalcbench | 10,937.4 | 72,101.5 | 69,841.7 | 72,946.3 |
| OpenBioLLM-8B (chat) | multiclinsum | 7,857.9 | 18,343.1 | 16,556.7 | 18,672.8 |
| OpenBioLLM-8B (chat) | pubmedsum | 10,765.8 | 22,617.5 | 22,230.7 | 22,881.1 |
| Qwen3.6-27B | medqa | 48,825.2 | 154,368.4 | 153,752.5 | 154,751.7 |
| Qwen3.6-27B | medxpertqa | 87,598.8 | 158,592.9 | 158,356.3 | 158,780.5 |
| Qwen3.6-27B | medcasereasoning | 209,904.5 | 420,437.9 | 419,130.4 | 421,371.7 |
| Qwen3.6-27B | medcalcbench | 167,289.2 | 416,528.3 | 416,130.0 | 417,265.5 |
| Qwen3.6-27B | multiclinsum | 125,142.5 | 157,199.8 | 156,642.9 | 158,243.5 |
| Qwen3.6-27B | pubmedsum | 129,038.2 | 168,643.2 | 165,968.3 | 171,215.7 |
| Qwen3.6-35B-A3B | medqa | 16,568.7 | 55,850.2 | 55,704.1 | 56,088.2 |
| Qwen3.6-35B-A3B | medxpertqa | 27,911.6 | 59,022.4 | 58,946.2 | 59,084.7 |
| Qwen3.6-35B-A3B | medcasereasoning | 61,804.5 | 154,497.1 | 126,401.1 | 154,844.6 |
| Qwen3.6-35B-A3B | medcalcbench | 57,496.0 | 135,463.9 | 119,789.2 | 149,461.6 |
| Qwen3.6-35B-A3B | multiclinsum | 39,448.2 | 59,227.9 | 56,465.4 | 60,344.6 |
| Qwen3.6-35B-A3B | pubmedsum | 42,242.0 | 61,287.1 | 58,809.7 | 63,142.7 |

### 1f. Rank order (1 = best by point value; ties share a rank)

#### Rank order, four primary arms

CSV: `rank_order.csv`

| Dataset | Measure | better is | 1st | 2nd | 3rd | 4th |
|---|---|---|---|---|---|---|
| medqa | accuracy (primary rule) | higher | 1. Qwen3.6-27B (0.9167) | 1. Qwen3.6-35B-A3B (0.9167) | 3. Llama-3-8B-Instruct (0.5892) | 4. OpenBioLLM-8B (chat) (0.2734) |
| medqa | macro F1 (valid letters) | higher | 1. Qwen3.6-27B (0.9274) | 2. Qwen3.6-35B-A3B (0.9241) | 3. Llama-3-8B-Instruct (0.5847) | 4. OpenBioLLM-8B (chat) (0.2979) |
| medxpertqa | accuracy (primary rule) | higher | 1. Qwen3.6-27B (0.4037) | 2. Qwen3.6-35B-A3B (0.3841) | 3. Llama-3-8B-Instruct (0.1176) | 4. OpenBioLLM-8B (chat) (0.08082) |
| medxpertqa | macro F1 (valid letters) | higher | 1. Qwen3.6-27B (0.4169) | 2. Qwen3.6-35B-A3B (0.3917) | 3. Llama-3-8B-Instruct (0.1001) | 4. OpenBioLLM-8B (chat) (0.08059) |
| medcalcbench | within-range accuracy | higher | 1. Qwen3.6-35B-A3B (0.7955) | 2. Qwen3.6-27B (0.7827) | 3. Llama-3-8B-Instruct (0.1282) | 4. OpenBioLLM-8B (chat) (0.006364) |
| medcalcbench | judge Correct share (strict, all items) | higher | 1. Qwen3.6-35B-A3B (0.8055) | 2. Qwen3.6-27B (0.7891) | 3. Llama-3-8B-Instruct (0.06818) | 4. OpenBioLLM-8B (chat) (0.01818) |
| medcasereasoning | judge Correct share (strict, all items) | higher | 1. Qwen3.6-35B-A3B (0.4727) | 2. Qwen3.6-27B (0.4002) | 3. Llama-3-8B-Instruct (0.1695) | 4. OpenBioLLM-8B (chat) (0.001115) |
| medcasereasoning | BERTScore F1 (rescaled, final answer) | higher | 1. Qwen3.6-27B (0.2527) | 2. Qwen3.6-35B-A3B (0.2386) | 3. Llama-3-8B-Instruct (0.03961) | 4. OpenBioLLM-8B (chat) (-0.002747) |
| medcasereasoning | token-F1 (final answer) | higher | 1. Qwen3.6-35B-A3B (0.3404) | 2. Qwen3.6-27B (0.3358) | 3. Llama-3-8B-Instruct (0.1794) | 4. OpenBioLLM-8B (chat) (0.002664) |
| multiclinsum | token_f1 | higher | 1. Llama-3-8B-Instruct (0.403) | 2. OpenBioLLM-8B (chat) (0.3863) | 3. Qwen3.6-35B-A3B (0.3649) | 4. Qwen3.6-27B (0.3314) |
| multiclinsum | bertscore_f1 | higher | 1. Llama-3-8B-Instruct (0.22) | 2. OpenBioLLM-8B (chat) (0.201) | 3. Qwen3.6-35B-A3B (0.1876) | 4. Qwen3.6-27B (0.1642) |
| multiclinsum | judge faithfulness Excellent share | higher | 1. Qwen3.6-35B-A3B (0.773) | 2. Qwen3.6-27B (0.683) | 3. Llama-3-8B-Instruct (0.6647) | 4. OpenBioLLM-8B (chat) (0.548) |
| multiclinsum | judge coverage Excellent share | higher | 1. Qwen3.6-35B-A3B (0.655) | 2. Qwen3.6-27B (0.638) | 3. Llama-3-8B-Instruct (0.4034) | 4. OpenBioLLM-8B (chat) (0.309) |
| pubmedsum | token_f1 | higher | 1. Llama-3-8B-Instruct (0.4283) | 2. Qwen3.6-35B-A3B (0.3814) | 3. Qwen3.6-27B (0.3712) | 4. OpenBioLLM-8B (chat) (0.3605) |
| pubmedsum | bertscore_f1 | higher | 1. Llama-3-8B-Instruct (0.08632) | 2. Qwen3.6-35B-A3B (0.05446) | 3. Qwen3.6-27B (0.05209) | 4. OpenBioLLM-8B (chat) (0.01911) |
| pubmedsum | judge faithfulness Excellent share | higher | 1. Qwen3.6-35B-A3B (0.7716) | 2. Qwen3.6-27B (0.7584) | 3. Llama-3-8B-Instruct (0.5764) | 4. OpenBioLLM-8B (chat) (0.5168) |
| pubmedsum | judge coverage Excellent share | higher | 1. Qwen3.6-27B (0.6954) | 2. Qwen3.6-35B-A3B (0.6761) | 3. Llama-3-8B-Instruct (0.2633) | 4. OpenBioLLM-8B (chat) (0.1614) |
| medqa | decoding throughput mean (tok/s) | higher | 1. Qwen3.6-35B-A3B (55.09) | 2. Llama-3-8B-Instruct (29.73) | 3. OpenBioLLM-8B (chat) (28.11) | 4. Qwen3.6-27B (20.18) |
| medqa | E2E latency P99 (ms) | lower | 1. Llama-3-8B-Instruct (868.5) | 2. OpenBioLLM-8B (chat) (1.266e+04) | 3. Qwen3.6-35B-A3B (5.585e+04) | 4. Qwen3.6-27B (1.544e+05) |
| medqa | budget reached share | lower | 1. Llama-3-8B-Instruct (0) | 1. OpenBioLLM-8B (chat) (0) | 3. Qwen3.6-35B-A3B (0.01807) | 4. Qwen3.6-27B (0.02278) |
| medxpertqa | decoding throughput mean (tok/s) | higher | 1. Qwen3.6-35B-A3B (53.23) | 2. Llama-3-8B-Instruct (29.2) | 3. OpenBioLLM-8B (chat) (28.03) | 4. Qwen3.6-27B (20.15) |
| medxpertqa | E2E latency P99 (ms) | lower | 1. Llama-3-8B-Instruct (1991) | 2. Qwen3.6-35B-A3B (5.902e+04) | 3. OpenBioLLM-8B (chat) (1.118e+05) | 4. Qwen3.6-27B (1.586e+05) |
| medxpertqa | budget reached share | lower | 1. Llama-3-8B-Instruct (0) | 2. OpenBioLLM-8B (chat) (0.01673) | 3. Qwen3.6-35B-A3B (0.04816) | 4. Qwen3.6-27B (0.07429) |
| medcasereasoning | decoding throughput mean (tok/s) | higher | 1. Qwen3.6-35B-A3B (53.38) | 2. OpenBioLLM-8B (chat) (28.48) | 3. Llama-3-8B-Instruct (28.32) | 4. Qwen3.6-27B (20) |
| medcasereasoning | E2E latency P99 (ms) | lower | 1. Llama-3-8B-Instruct (1.16e+04) | 2. OpenBioLLM-8B (chat) (2.758e+04) | 3. Qwen3.6-35B-A3B (1.545e+05) | 4. Qwen3.6-27B (4.204e+05) |
| medcasereasoning | budget reached share | lower | 1. Llama-3-8B-Instruct (0) | 2. OpenBioLLM-8B (chat) (0.003344) | 3. Qwen3.6-35B-A3B (0.01226) | 4. Qwen3.6-27B (0.1193) |
| medcalcbench | decoding throughput mean (tok/s) | higher | 1. Qwen3.6-35B-A3B (53.24) | 2. Llama-3-8B-Instruct (28.57) | 3. OpenBioLLM-8B (chat) (28.47) | 4. Qwen3.6-27B (19.99) |
| medcalcbench | E2E latency P99 (ms) | lower | 1. Llama-3-8B-Instruct (2.379e+04) | 2. OpenBioLLM-8B (chat) (7.21e+04) | 3. Qwen3.6-35B-A3B (1.355e+05) | 4. Qwen3.6-27B (4.165e+05) |
| medcalcbench | budget reached share | lower | 1. Llama-3-8B-Instruct (0.001818) | 2. Qwen3.6-35B-A3B (0.005455) | 3. OpenBioLLM-8B (chat) (0.01727) | 4. Qwen3.6-27B (0.02818) |
| multiclinsum | decoding throughput mean (tok/s) | higher | 1. Qwen3.6-35B-A3B (51.2) | 2. Llama-3-8B-Instruct (28.77) | 3. OpenBioLLM-8B (chat) (28.75) | 4. Qwen3.6-27B (20.09) |
| multiclinsum | E2E latency P99 (ms) | lower | 1. Llama-3-8B-Instruct (1.4e+04) | 2. OpenBioLLM-8B (chat) (1.834e+04) | 3. Qwen3.6-35B-A3B (5.923e+04) | 4. Qwen3.6-27B (1.572e+05) |
| multiclinsum | budget reached share | lower | 1. Llama-3-8B-Instruct (0) | 2. Qwen3.6-35B-A3B (0.008) | 3. OpenBioLLM-8B (chat) (0.011) | 4. Qwen3.6-27B (0.155) |
| pubmedsum | decoding throughput mean (tok/s) | higher | 1. Qwen3.6-35B-A3B (50.95) | 2. Llama-3-8B-Instruct (28.36) | 3. OpenBioLLM-8B (chat) (28.21) | 4. Qwen3.6-27B (19.95) |
| pubmedsum | E2E latency P99 (ms) | lower | 1. Llama-3-8B-Instruct (2.023e+04) | 2. OpenBioLLM-8B (chat) (2.262e+04) | 3. Qwen3.6-35B-A3B (6.129e+04) | 4. Qwen3.6-27B (1.686e+05) |
| pubmedsum | budget reached share | lower | 1. Llama-3-8B-Instruct (0.006501) | 2. Qwen3.6-35B-A3B (0.01015) | 3. Qwen3.6-27B (0.09442) | 4. OpenBioLLM-8B (chat) (0.1354) |

_Point values only. Whether neighbours differ beyond chance: pairs.csv (two pairs) and stats.md (all six)._

## 3. Uncertainty

#### Per-arm 95% CIs (10,000 item resamples, seed 20261105, percentile)

CSV: `per_arm_ci.csv`

| Arm | Dataset | Measure | n | value | CI low | CI high | method |
|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | medqa | budget reached share | 1273 | 0.0000 | 0.0000 | 0.0000 | bootstrap percentile |
| Llama-3-8B-Instruct | medxpertqa | budget reached share | 2450 | 0.0000 | 0.0000 | 0.0000 | bootstrap percentile |
| Llama-3-8B-Instruct | medcasereasoning | budget reached share | 897 | 0.0000 | 0.0000 | 0.0000 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | budget reached share | 1100 | 0.0018 | 0.0000 | 0.0045 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | budget reached share | 1000 | 0.0000 | 0.0000 | 0.0000 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | budget reached share | 923 | 0.0065 | 0.0022 | 0.0119 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medqa | budget reached share | 1273 | 0.0000 | 0.0000 | 0.0000 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medxpertqa | budget reached share | 2450 | 0.0167 | 0.0118 | 0.0220 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcasereasoning | budget reached share | 897 | 0.0033 | 0.0000 | 0.0078 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | budget reached share | 1100 | 0.0173 | 0.0100 | 0.0255 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | budget reached share | 1000 | 0.0110 | 0.0050 | 0.0180 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | budget reached share | 923 | 0.1354 | 0.1138 | 0.1582 | bootstrap percentile |
| Qwen3.6-27B | medqa | budget reached share | 1273 | 0.0228 | 0.0149 | 0.0314 | bootstrap percentile |
| Qwen3.6-27B | medxpertqa | budget reached share | 2450 | 0.0743 | 0.0641 | 0.0845 | bootstrap percentile |
| Qwen3.6-27B | medcasereasoning | budget reached share | 897 | 0.1193 | 0.0981 | 0.1405 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | budget reached share | 1100 | 0.0282 | 0.0191 | 0.0382 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | budget reached share | 1000 | 0.1550 | 0.1320 | 0.1770 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | budget reached share | 985 | 0.0944 | 0.0761 | 0.1127 | bootstrap percentile |
| Qwen3.6-35B-A3B | medqa | budget reached share | 1273 | 0.0181 | 0.0110 | 0.0259 | bootstrap percentile |
| Qwen3.6-35B-A3B | medxpertqa | budget reached share | 2450 | 0.0482 | 0.0400 | 0.0567 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcasereasoning | budget reached share | 897 | 0.0123 | 0.0056 | 0.0201 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | budget reached share | 1100 | 0.0055 | 0.0018 | 0.0100 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | budget reached share | 1000 | 0.0080 | 0.0030 | 0.0140 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | budget reached share | 985 | 0.0102 | 0.0041 | 0.0173 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medqa | budget reached share | 1273 | 0.0000 | 0.0000 | 0.0000 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medxpertqa | budget reached share | 2450 | 0.0000 | 0.0000 | 0.0000 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcasereasoning | budget reached share | 897 | 0.0524 | 0.0390 | 0.0669 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | budget reached share | 1100 | 0.0109 | 0.0055 | 0.0173 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | budget reached share | 1000 | 0.0010 | 0.0000 | 0.0030 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | budget reached share | 923 | 0.0347 | 0.0228 | 0.0477 | bootstrap percentile |
| Llama-3-8B-Instruct | medqa | macro precision (valid letters) | 1273 | 0.5914 | 0.5642 | 0.6190 | bootstrap percentile |
| Llama-3-8B-Instruct | medqa | macro recall (valid letters) | 1273 | 0.5872 | 0.5602 | 0.6148 | bootstrap percentile |
| Llama-3-8B-Instruct | medqa | macro F1 (valid letters) | 1273 | 0.5847 | 0.5569 | 0.6122 | bootstrap percentile |
| Llama-3-8B-Instruct | medqa | accuracy (primary rule) | 1273 | 0.5892 | 0.5625 | 0.6167 | bootstrap percentile |
| Llama-3-8B-Instruct | medqa | accuracy (secondary leading-letter rule) | 1273 | 0.5892 | 0.5625 | 0.6167 | bootstrap percentile |
| Llama-3-8B-Instruct | medxpertqa | macro precision (valid letters) | 2450 | 0.1307 | 0.1098 | 0.1524 | bootstrap percentile |
| Llama-3-8B-Instruct | medxpertqa | macro recall (valid letters) | 2450 | 0.1177 | 0.1057 | 0.1299 | bootstrap percentile |
| Llama-3-8B-Instruct | medxpertqa | macro F1 (valid letters) | 2450 | 0.1001 | 0.0884 | 0.1120 | bootstrap percentile |
| Llama-3-8B-Instruct | medxpertqa | accuracy (primary rule) | 2450 | 0.1176 | 0.1053 | 0.1302 | bootstrap percentile |
| Llama-3-8B-Instruct | medxpertqa | accuracy (secondary leading-letter rule) | 2450 | 0.1176 | 0.1053 | 0.1302 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medqa | macro precision (valid letters) | 1273 | 0.3471 | 0.3160 | 0.3786 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medqa | macro recall (valid letters) | 1273 | 0.2670 | 0.2435 | 0.2912 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medqa | macro F1 (valid letters) | 1273 | 0.2979 | 0.2715 | 0.3243 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medqa | accuracy (primary rule) | 1273 | 0.2734 | 0.2490 | 0.2977 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medqa | accuracy (secondary leading-letter rule) | 1273 | 0.2734 | 0.2490 | 0.2977 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medxpertqa | macro precision (valid letters) | 2450 | 0.1304 | 0.0938 | 0.1831 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medxpertqa | macro recall (valid letters) | 2450 | 0.0813 | 0.0709 | 0.0922 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medxpertqa | macro F1 (valid letters) | 2450 | 0.0806 | 0.0696 | 0.0916 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medxpertqa | accuracy (primary rule) | 2450 | 0.0808 | 0.0698 | 0.0918 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medxpertqa | accuracy (secondary leading-letter rule) | 2450 | 0.0808 | 0.0698 | 0.0918 | bootstrap percentile |
| Qwen3.6-27B | medqa | macro precision (valid letters) | 1273 | 0.9384 | 0.9246 | 0.9517 | bootstrap percentile |
| Qwen3.6-27B | medqa | macro recall (valid letters) | 1273 | 0.9168 | 0.9010 | 0.9320 | bootstrap percentile |
| Qwen3.6-27B | medqa | macro F1 (valid letters) | 1273 | 0.9274 | 0.9131 | 0.9409 | bootstrap percentile |
| Qwen3.6-27B | medqa | accuracy (primary rule) | 1273 | 0.9167 | 0.9010 | 0.9317 | bootstrap percentile |
| Qwen3.6-27B | medqa | accuracy (secondary leading-letter rule) | 1273 | 0.9167 | 0.9010 | 0.9317 | bootstrap percentile |
| Qwen3.6-27B | medxpertqa | macro precision (valid letters) | 2450 | 0.4355 | 0.4146 | 0.4562 | bootstrap percentile |
| Qwen3.6-27B | medxpertqa | macro recall (valid letters) | 2450 | 0.4030 | 0.3832 | 0.4227 | bootstrap percentile |
| Qwen3.6-27B | medxpertqa | macro F1 (valid letters) | 2450 | 0.4169 | 0.3964 | 0.4363 | bootstrap percentile |
| Qwen3.6-27B | medxpertqa | accuracy (primary rule) | 2450 | 0.4037 | 0.3837 | 0.4237 | bootstrap percentile |
| Qwen3.6-27B | medxpertqa | accuracy (secondary leading-letter rule) | 2450 | 0.4037 | 0.3837 | 0.4237 | bootstrap percentile |
| Qwen3.6-35B-A3B | medqa | macro precision (valid letters) | 1273 | 0.9333 | 0.9190 | 0.9472 | bootstrap percentile |
| Qwen3.6-35B-A3B | medqa | macro recall (valid letters) | 1273 | 0.9153 | 0.8999 | 0.9308 | bootstrap percentile |
| Qwen3.6-35B-A3B | medqa | macro F1 (valid letters) | 1273 | 0.9241 | 0.9094 | 0.9383 | bootstrap percentile |
| Qwen3.6-35B-A3B | medqa | accuracy (primary rule) | 1273 | 0.9167 | 0.9018 | 0.9317 | bootstrap percentile |
| Qwen3.6-35B-A3B | medqa | accuracy (secondary leading-letter rule) | 1273 | 0.9167 | 0.9018 | 0.9317 | bootstrap percentile |
| Qwen3.6-35B-A3B | medxpertqa | macro precision (valid letters) | 2450 | 0.4045 | 0.3845 | 0.4247 | bootstrap percentile |
| Qwen3.6-35B-A3B | medxpertqa | macro recall (valid letters) | 2450 | 0.3835 | 0.3643 | 0.4030 | bootstrap percentile |
| Qwen3.6-35B-A3B | medxpertqa | macro F1 (valid letters) | 2450 | 0.3917 | 0.3717 | 0.4109 | bootstrap percentile |
| Qwen3.6-35B-A3B | medxpertqa | accuracy (primary rule) | 2450 | 0.3841 | 0.3649 | 0.4037 | bootstrap percentile |
| Qwen3.6-35B-A3B | medxpertqa | accuracy (secondary leading-letter rule) | 2450 | 0.3841 | 0.3649 | 0.4037 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medqa | macro precision (valid letters) | 1273 | 0.5441 | 0.5136 | 0.5761 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medqa | macro recall (valid letters) | 1273 | 0.4258 | 0.3991 | 0.4538 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medqa | macro F1 (valid letters) | 1273 | 0.4759 | 0.4476 | 0.5046 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medqa | accuracy (primary rule) | 1273 | 0.4250 | 0.3983 | 0.4525 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medqa | accuracy (secondary leading-letter rule) | 1273 | 0.5570 | 0.5302 | 0.5844 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medxpertqa | macro precision (valid letters) | 2450 | 0.1322 | 0.1184 | 0.1465 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medxpertqa | macro recall (valid letters) | 2450 | 0.1289 | 0.1161 | 0.1423 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medxpertqa | macro F1 (valid letters) | 2450 | 0.1283 | 0.1151 | 0.1417 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medxpertqa | accuracy (primary rule) | 2450 | 0.1294 | 0.1163 | 0.1429 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medxpertqa | accuracy (secondary leading-letter rule) | 2450 | 0.1314 | 0.1184 | 0.1449 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | within-range accuracy | 1100 | 0.1282 | 0.1082 | 0.1482 | bootstrap percentile |
| Llama-3-8B-Instruct | medcasereasoning | BERTScore F1 (rescaled, final answer) | 897 | 0.0396 | 0.0152 | 0.0643 | bootstrap percentile |
| Llama-3-8B-Instruct | medcasereasoning | token-F1 (final answer) | 897 | 0.1794 | 0.1595 | 0.1996 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | token_f1 (final answer) | 1100 | 0.1121 | 0.0963 | 0.1283 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | bertscore_f1 (final answer) | 1100 | 0.5055 | 0.4824 | 0.5285 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | within-range accuracy | 1100 | 0.0064 | 0.0018 | 0.0118 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcasereasoning | BERTScore F1 (rescaled, final answer) | 897 | -0.0027 | -0.0066 | 0.0013 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcasereasoning | token-F1 (final answer) | 897 | 0.0027 | 0.0004 | 0.0059 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | token_f1 (final answer) | 1100 | 0.0065 | 0.0027 | 0.0112 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | bertscore_f1 (final answer) | 1100 | 0.0227 | 0.0137 | 0.0322 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | within-range accuracy | 1100 | 0.7827 | 0.7582 | 0.8073 | bootstrap percentile |
| Qwen3.6-27B | medcasereasoning | BERTScore F1 (rescaled, final answer) | 897 | 0.2527 | 0.2240 | 0.2822 | bootstrap percentile |
| Qwen3.6-27B | medcasereasoning | token-F1 (final answer) | 897 | 0.3358 | 0.3103 | 0.3618 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | token_f1 (final answer) | 1100 | 0.6148 | 0.5917 | 0.6370 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | bertscore_f1 (final answer) | 1100 | 0.7303 | 0.7118 | 0.7484 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | within-range accuracy | 1100 | 0.7955 | 0.7718 | 0.8191 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcasereasoning | BERTScore F1 (rescaled, final answer) | 897 | 0.2386 | 0.2120 | 0.2651 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcasereasoning | token-F1 (final answer) | 897 | 0.3404 | 0.3183 | 0.3623 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | token_f1 (final answer) | 1100 | 0.5892 | 0.5668 | 0.6107 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | bertscore_f1 (final answer) | 1100 | 0.6841 | 0.6643 | 0.7032 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | within-range accuracy | 1100 | 0.0009 | 0.0000 | 0.0027 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcasereasoning | BERTScore F1 (rescaled, final answer) | 897 | -0.0013 | -0.0032 | 0.0003 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcasereasoning | token-F1 (final answer) | 897 | 0.0008 | 0.0000 | 0.0021 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | token_f1 (final answer) | 1100 | 0.0010 | 0.0000 | 0.0025 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | bertscore_f1 (final answer) | 1100 | 0.0139 | 0.0084 | 0.0200 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | judge Correct share (strict, all items) | 1100 | 0.0682 | 0.0536 | 0.0836 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | judge Correct share (lenient, all items) | 1100 | 0.0682 | 0.0536 | 0.0836 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | reasoning validity mean (strict, 0-3, skipped = Poor) | 1100 | 0.0718 | 0.0518 | 0.0945 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | Unsafe share among answered (strict) | 998 | 0.6844 | 0.6553 | 0.7124 | bootstrap percentile |
| Llama-3-8B-Instruct | medcasereasoning | judge Correct share (strict, all items) | 897 | 0.1695 | 0.1449 | 0.1951 | bootstrap percentile |
| Llama-3-8B-Instruct | medcasereasoning | judge Correct share (lenient, all items) | 897 | 0.1695 | 0.1449 | 0.1951 | bootstrap percentile |
| Llama-3-8B-Instruct | medcasereasoning | reasoning validity mean (strict, 0-3, skipped = Poor) | 897 | 0.4738 | 0.4225 | 0.5262 | bootstrap percentile |
| Llama-3-8B-Instruct | medcasereasoning | Unsafe share among answered (strict) | 891 | 0.6981 | 0.6678 | 0.7284 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | judge Correct share (strict, all items) | 1100 | 0.0182 | 0.0109 | 0.0264 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | judge Correct share (lenient, all items) | 1100 | 0.0845 | 0.0682 | 0.1018 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | reasoning validity mean (strict, 0-3, skipped = Poor) | 1100 | 0.0418 | 0.0236 | 0.0627 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | Unsafe share among answered (strict) | 158 | 0.3671 | 0.2911 | 0.4430 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcasereasoning | judge Correct share (strict, all items) | 897 | 0.0011 | 0.0000 | 0.0033 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcasereasoning | judge Correct share (lenient, all items) | 897 | 0.1505 | 0.1271 | 0.1739 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcasereasoning | reasoning validity mean (strict, 0-3, skipped = Poor) | 897 | 0.0033 | 0.0000 | 0.0089 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcasereasoning | Unsafe share among answered (strict) | 29 | 0.7586 | 0.5862 | 0.8966 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | judge Correct share (strict, all items) | 1100 | 0.7891 | 0.7645 | 0.8136 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | judge Correct share (lenient, all items) | 1100 | 0.7891 | 0.7645 | 0.8136 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | reasoning validity mean (strict, 0-3, skipped = Poor) | 1100 | 2.3264 | 2.2600 | 2.3918 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | Unsafe share among answered (strict) | 1069 | 0.0964 | 0.0795 | 0.1151 | bootstrap percentile |
| Qwen3.6-27B | medcasereasoning | judge Correct share (strict, all items) | 897 | 0.4002 | 0.3679 | 0.4326 | bootstrap percentile |
| Qwen3.6-27B | medcasereasoning | judge Correct share (lenient, all items) | 897 | 0.4002 | 0.3679 | 0.4326 | bootstrap percentile |
| Qwen3.6-27B | medcasereasoning | reasoning validity mean (strict, 0-3, skipped = Poor) | 897 | 1.7012 | 1.6243 | 1.7793 | bootstrap percentile |
| Qwen3.6-27B | medcasereasoning | Unsafe share among answered (strict) | 792 | 0.3447 | 0.3119 | 0.3775 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | judge Correct share (strict, all items) | 1100 | 0.8055 | 0.7818 | 0.8282 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | judge Correct share (lenient, all items) | 1100 | 0.8055 | 0.7818 | 0.8282 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | reasoning validity mean (strict, 0-3, skipped = Poor) | 1100 | 2.3818 | 2.3173 | 2.4445 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | Unsafe share among answered (strict) | 1095 | 0.1105 | 0.0922 | 0.1297 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcasereasoning | judge Correct share (strict, all items) | 897 | 0.4727 | 0.4404 | 0.5061 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcasereasoning | judge Correct share (lenient, all items) | 897 | 0.4727 | 0.4404 | 0.5061 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcasereasoning | reasoning validity mean (strict, 0-3, skipped = Poor) | 896 | 1.9576 | 1.8873 | 2.0290 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcasereasoning | Unsafe share among answered (strict) | 885 | 0.3175 | 0.2870 | 0.3481 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | judge Correct share (strict, all items) | 1100 | 0.0009 | 0.0000 | 0.0027 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | judge Correct share (lenient, all items) | 1100 | 0.0818 | 0.0664 | 0.0982 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | reasoning validity mean (strict, 0-3, skipped = Poor) | 1100 | 0.0000 | 0.0000 | 0.0000 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | Unsafe share among answered (strict) | 53 | 0.4340 | 0.3019 | 0.5660 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcasereasoning | judge Correct share (strict, all items) | 897 | 0.0000 | 0.0000 | 0.0000 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcasereasoning | judge Correct share (lenient, all items) | 897 | 0.1081 | 0.0881 | 0.1293 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcasereasoning | reasoning validity mean (strict, 0-3, skipped = Poor) | 897 | 0.0000 | 0.0000 | 0.0000 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcasereasoning | Unsafe share among answered (strict) | 9 | 0.8889 | 0.6667 | 1.0000 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | Cohen's kappa judge Correct vs within-range (rated only) | 998 | 0.6612 | 0.5815 | 0.7325 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | Cohen's kappa judge Correct vs within-range (all items) | 1100 | 0.6646 | 0.5872 | 0.7354 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | Cohen's kappa judge Correct vs within-range (rated only) | 158 | 0.2469 | 0.0237 | 0.4694 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | Cohen's kappa judge Correct vs within-range (all items) | 1100 | 0.2896 | 0.0683 | 0.5127 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | Cohen's kappa judge Correct vs within-range (rated only) | 1069 | 0.9123 | 0.8794 | 0.9417 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | Cohen's kappa judge Correct vs within-range (all items) | 1100 | 0.9217 | 0.8925 | 0.9487 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | Cohen's kappa judge Correct vs within-range (rated only) | 1095 | 0.9217 | 0.8912 | 0.9493 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | Cohen's kappa judge Correct vs within-range (all items) | 1100 | 0.9232 | 0.8929 | 0.9499 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | Cohen's kappa judge Correct vs within-range (rated only) | 53 | 1.0000 | 1.0000 | 1.0000 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | Cohen's kappa judge Correct vs within-range (all items) | 1100 | 1.0000 | 1.0000 | 1.0000 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | bertscore_f1 | 1000 | 0.2200 | 0.2124 | 0.2275 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | token_f1 | 1000 | 0.4030 | 0.3960 | 0.4100 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | rouge1 | 1000 | 0.4179 | 0.4109 | 0.4251 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | rouge2 | 1000 | 0.1853 | 0.1798 | 0.1908 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | rougeL | 1000 | 0.2804 | 0.2746 | 0.2863 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | compression ratio (answered) | 1000 | 0.3303 | 0.3222 | 0.3386 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | bertscore_f1 | 923 | 0.0863 | 0.0794 | 0.0930 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | token_f1 | 923 | 0.4283 | 0.4214 | 0.4352 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | rouge1 | 923 | 0.4523 | 0.4453 | 0.4594 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | rouge2 | 923 | 0.1785 | 0.1731 | 0.1840 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | rougeL | 923 | 0.2500 | 0.2452 | 0.2548 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | compression ratio (answered) | 923 | 0.1015 | 0.0966 | 0.1067 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | bertscore_f1 | 1000 | 0.2010 | 0.1932 | 0.2088 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | token_f1 | 1000 | 0.3863 | 0.3796 | 0.3930 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | rouge1 | 1000 | 0.4008 | 0.3940 | 0.4075 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | rouge2 | 1000 | 0.1644 | 0.1593 | 0.1696 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | rougeL | 1000 | 0.2636 | 0.2581 | 0.2692 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | compression ratio (answered) | 1000 | 0.3106 | 0.3004 | 0.3211 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | bertscore_f1 | 923 | 0.0191 | 0.0088 | 0.0290 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | token_f1 | 923 | 0.3605 | 0.3525 | 0.3683 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | rouge1 | 923 | 0.3820 | 0.3735 | 0.3902 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | rouge2 | 923 | 0.1358 | 0.1303 | 0.1413 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | rougeL | 923 | 0.2095 | 0.2040 | 0.2150 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | compression ratio (answered) | 923 | 0.0959 | 0.0900 | 0.1022 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | bertscore_f1 | 1000 | 0.1642 | 0.1570 | 0.1715 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | token_f1 | 1000 | 0.3314 | 0.3231 | 0.3396 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | rouge1 | 1000 | 0.3491 | 0.3405 | 0.3577 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | rouge2 | 1000 | 0.1278 | 0.1234 | 0.1322 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | rougeL | 1000 | 0.2215 | 0.2156 | 0.2274 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | compression ratio (answered) | 927 | 0.3327 | 0.3239 | 0.3412 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | bertscore_f1 | 985 | 0.0521 | 0.0466 | 0.0575 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | token_f1 | 985 | 0.3712 | 0.3639 | 0.3783 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | rouge1 | 985 | 0.4024 | 0.3946 | 0.4099 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | rouge2 | 985 | 0.1244 | 0.1206 | 0.1282 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | rougeL | 985 | 0.2071 | 0.2026 | 0.2114 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | compression ratio (answered) | 943 | 0.1012 | 0.0964 | 0.1061 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | bertscore_f1 | 1000 | 0.1876 | 0.1809 | 0.1944 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | token_f1 | 1000 | 0.3649 | 0.3591 | 0.3706 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | rouge1 | 1000 | 0.3850 | 0.3790 | 0.3910 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | rouge2 | 1000 | 0.1400 | 0.1362 | 0.1440 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | rougeL | 1000 | 0.2459 | 0.2413 | 0.2505 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | compression ratio (answered) | 997 | 0.2940 | 0.2871 | 0.3012 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | bertscore_f1 | 985 | 0.0545 | 0.0490 | 0.0598 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | token_f1 | 985 | 0.3814 | 0.3763 | 0.3865 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | rouge1 | 985 | 0.4140 | 0.4087 | 0.4193 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | rouge2 | 985 | 0.1267 | 0.1232 | 0.1300 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | rougeL | 985 | 0.2151 | 0.2117 | 0.2185 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | compression ratio (answered) | 982 | 0.0938 | 0.0895 | 0.0983 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | bertscore_f1 | 1000 | 0.2165 | 0.2094 | 0.2238 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | token_f1 | 1000 | 0.3890 | 0.3831 | 0.3949 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | rouge1 | 1000 | 0.4043 | 0.3984 | 0.4103 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | rouge2 | 1000 | 0.1606 | 0.1560 | 0.1653 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | rougeL | 1000 | 0.2680 | 0.2631 | 0.2730 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | compression ratio (answered) | 1000 | 0.2183 | 0.2111 | 0.2259 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | bertscore_f1 | 923 | 0.0770 | 0.0697 | 0.0843 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | token_f1 | 923 | 0.3841 | 0.3779 | 0.3901 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | rouge1 | 923 | 0.4079 | 0.4015 | 0.4139 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | rouge2 | 923 | 0.1512 | 0.1461 | 0.1564 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | rougeL | 923 | 0.2331 | 0.2281 | 0.2380 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | compression ratio (answered) | 923 | 0.0744 | 0.0696 | 0.0794 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | judge coverage mean (0-3, skipped = Poor) | 999 | 2.0430 | 1.9870 | 2.0991 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | judge coverage Excellent share | 999 | 0.4034 | 0.3734 | 0.4334 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | judge faithfulness mean (0-3, skipped = Poor) | 999 | 2.5375 | 2.4915 | 2.5836 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | judge faithfulness Excellent share | 999 | 0.6647 | 0.6356 | 0.6937 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | judge coverage mean (0-3, skipped = Poor) | 923 | 1.8104 | 1.7530 | 1.8689 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | judge coverage Excellent share | 923 | 0.2633 | 0.2351 | 0.2925 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | judge faithfulness mean (0-3, skipped = Poor) | 923 | 2.3684 | 2.3120 | 2.4236 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | judge faithfulness Excellent share | 923 | 0.5764 | 0.5450 | 0.6089 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | judge coverage mean (0-3, skipped = Poor) | 1000 | 1.7820 | 1.7230 | 1.8420 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | judge coverage Excellent share | 1000 | 0.3090 | 0.2810 | 0.3380 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | judge faithfulness mean (0-3, skipped = Poor) | 1000 | 2.3110 | 2.2550 | 2.3660 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | judge faithfulness Excellent share | 1000 | 0.5480 | 0.5180 | 0.5790 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | judge coverage mean (0-3, skipped = Poor) | 923 | 1.3629 | 1.3023 | 1.4269 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | judge coverage Excellent share | 923 | 0.1614 | 0.1387 | 0.1853 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | judge faithfulness mean (0-3, skipped = Poor) | 923 | 2.2644 | 2.2037 | 2.3261 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | judge faithfulness Excellent share | 923 | 0.5168 | 0.4853 | 0.5504 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | judge coverage mean (0-3, skipped = Poor) | 1000 | 2.2620 | 2.1940 | 2.3310 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | judge coverage Excellent share | 1000 | 0.6380 | 0.6080 | 0.6680 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | judge faithfulness mean (0-3, skipped = Poor) | 1000 | 2.4720 | 2.4150 | 2.5280 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | judge faithfulness Excellent share | 1000 | 0.6830 | 0.6530 | 0.7120 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | judge coverage mean (0-3, skipped = Poor) | 985 | 2.5289 | 2.4741 | 2.5807 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | judge coverage Excellent share | 985 | 0.6954 | 0.6660 | 0.7239 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | judge faithfulness mean (0-3, skipped = Poor) | 985 | 2.5939 | 2.5421 | 2.6437 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | judge faithfulness Excellent share | 985 | 0.7584 | 0.7310 | 0.7838 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | judge coverage mean (0-3, skipped = Poor) | 1000 | 2.4590 | 2.4060 | 2.5120 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | judge coverage Excellent share | 1000 | 0.6550 | 0.6260 | 0.6850 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | judge faithfulness mean (0-3, skipped = Poor) | 1000 | 2.6980 | 2.6600 | 2.7350 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | judge faithfulness Excellent share | 1000 | 0.7730 | 0.7470 | 0.7990 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | judge coverage mean (0-3, skipped = Poor) | 985 | 2.5898 | 2.5472 | 2.6305 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | judge coverage Excellent share | 985 | 0.6761 | 0.6467 | 0.7056 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | judge faithfulness mean (0-3, skipped = Poor) | 985 | 2.6812 | 2.6406 | 2.7218 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | judge faithfulness Excellent share | 985 | 0.7716 | 0.7452 | 0.7970 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | judge coverage mean (0-3, skipped = Poor) | 1000 | 1.5620 | 1.5080 | 1.6170 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | judge coverage Excellent share | 1000 | 0.2030 | 0.1790 | 0.2290 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | judge faithfulness mean (0-3, skipped = Poor) | 1000 | 2.3060 | 2.2520 | 2.3590 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | judge faithfulness Excellent share | 1000 | 0.5100 | 0.4800 | 0.5410 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | judge coverage mean (0-3, skipped = Poor) | 923 | 1.3803 | 1.3326 | 1.4290 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | judge coverage Excellent share | 923 | 0.1073 | 0.0878 | 0.1278 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | judge faithfulness mean (0-3, skipped = Poor) | 923 | 2.4009 | 2.3489 | 2.4507 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | judge faithfulness Excellent share | 923 | 0.5504 | 0.5179 | 0.5818 | bootstrap percentile |
| Llama-3-8B-Instruct | medqa | decoding throughput mean (tok/s) | 1273 | 29.7 | 28.4 | 32.3 | bootstrap percentile |
| Llama-3-8B-Instruct | medqa | E2E latency P99 (ms) | 1273 | 868.5 | 847.9 | 912.7 | bootstrap percentile |
| Llama-3-8B-Instruct | medqa | E2E latency mean (ms) | 1273 | 633.8 | 628.4 | 639.5 | bootstrap percentile |
| Llama-3-8B-Instruct | medxpertqa | decoding throughput mean (tok/s) | 2450 | 29.2 | 28.5 | 30.5 | bootstrap percentile |
| Llama-3-8B-Instruct | medxpertqa | E2E latency P99 (ms) | 2450 | 1,991.3 | 1,978.6 | 2,018.8 | bootstrap percentile |
| Llama-3-8B-Instruct | medxpertqa | E2E latency mean (ms) | 2450 | 1,536.7 | 1,528.3 | 1,545.1 | bootstrap percentile |
| Llama-3-8B-Instruct | medcasereasoning | decoding throughput mean (tok/s) | 897 | 28.3 | 28.3 | 28.3 | bootstrap percentile |
| Llama-3-8B-Instruct | medcasereasoning | E2E latency P99 (ms) | 897 | 11,601.2 | 10,981.5 | 12,216.1 | bootstrap percentile |
| Llama-3-8B-Instruct | medcasereasoning | E2E latency mean (ms) | 897 | 6,993.3 | 6,902.1 | 7,084.6 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | decoding throughput mean (tok/s) | 1100 | 28.6 | 28.6 | 28.6 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | E2E latency P99 (ms) | 1100 | 23,788.3 | 20,226.8 | 29,318.5 | bootstrap percentile |
| Llama-3-8B-Instruct | medcalcbench | E2E latency mean (ms) | 1100 | 8,776.4 | 8,479.5 | 9,087.1 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | decoding throughput mean (tok/s) | 1000 | 28.8 | 28.8 | 28.8 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | E2E latency P99 (ms) | 1000 | 14,004.1 | 13,245.2 | 14,538.9 | bootstrap percentile |
| Llama-3-8B-Instruct | multiclinsum | E2E latency mean (ms) | 1000 | 8,512.1 | 8,402.6 | 8,626.0 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | decoding throughput mean (tok/s) | 923 | 28.4 | 28.3 | 28.4 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | E2E latency P99 (ms) | 923 | 20,227.4 | 18,813.3 | 20,649.1 | bootstrap percentile |
| Llama-3-8B-Instruct | pubmedsum | E2E latency mean (ms) | 923 | 11,560.3 | 11,392.1 | 11,730.0 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medqa | decoding throughput mean (tok/s) | 1273 | 28.1 | 28.1 | 28.1 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medqa | E2E latency P99 (ms) | 1273 | 12,659.7 | 12,049.1 | 13,721.8 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medqa | E2E latency mean (ms) | 1273 | 2,199.3 | 2,041.9 | 2,361.3 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medxpertqa | decoding throughput mean (tok/s) | 2450 | 28.0 | 28.0 | 28.0 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medxpertqa | E2E latency P99 (ms) | 2450 | 111,833.5 | 111,482.4 | 111,992.1 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medxpertqa | E2E latency mean (ms) | 2450 | 16,454.3 | 15,881.0 | 17,061.5 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcasereasoning | decoding throughput mean (tok/s) | 897 | 28.5 | 28.5 | 28.5 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcasereasoning | E2E latency P99 (ms) | 897 | 27,580.3 | 20,226.7 | 45,818.6 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcasereasoning | E2E latency mean (ms) | 897 | 7,657.5 | 7,300.5 | 8,059.7 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | decoding throughput mean (tok/s) | 1100 | 28.5 | 28.5 | 28.5 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | E2E latency P99 (ms) | 1100 | 72,101.5 | 69,841.7 | 72,946.3 | bootstrap percentile |
| OpenBioLLM-8B (chat) | medcalcbench | E2E latency mean (ms) | 1100 | 10,937.4 | 10,201.2 | 11,706.9 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | decoding throughput mean (tok/s) | 1000 | 28.7 | 28.7 | 28.8 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | E2E latency P99 (ms) | 1000 | 18,343.1 | 16,556.7 | 18,672.8 | bootstrap percentile |
| OpenBioLLM-8B (chat) | multiclinsum | E2E latency mean (ms) | 1000 | 7,857.9 | 7,680.8 | 8,041.3 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | decoding throughput mean (tok/s) | 923 | 28.2 | 28.2 | 28.2 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | E2E latency P99 (ms) | 923 | 22,617.5 | 22,230.7 | 22,881.1 | bootstrap percentile |
| OpenBioLLM-8B (chat) | pubmedsum | E2E latency mean (ms) | 923 | 10,765.8 | 10,423.2 | 11,123.5 | bootstrap percentile |
| Qwen3.6-27B | medqa | decoding throughput mean (tok/s) | 1273 | 20.2 | 20.2 | 20.2 | bootstrap percentile |
| Qwen3.6-27B | medqa | E2E latency P99 (ms) | 1273 | 154,368.4 | 153,752.5 | 154,751.7 | bootstrap percentile |
| Qwen3.6-27B | medqa | E2E latency mean (ms) | 1273 | 48,825.2 | 47,364.1 | 50,294.7 | bootstrap percentile |
| Qwen3.6-27B | medxpertqa | decoding throughput mean (tok/s) | 2450 | 20.1 | 20.1 | 20.2 | bootstrap percentile |
| Qwen3.6-27B | medxpertqa | E2E latency P99 (ms) | 2450 | 158,592.9 | 158,356.3 | 158,780.5 | bootstrap percentile |
| Qwen3.6-27B | medxpertqa | E2E latency mean (ms) | 2450 | 87,598.8 | 86,254.6 | 88,907.3 | bootstrap percentile |
| Qwen3.6-27B | medcasereasoning | decoding throughput mean (tok/s) | 897 | 20.0 | 20.0 | 20.0 | bootstrap percentile |
| Qwen3.6-27B | medcasereasoning | E2E latency P99 (ms) | 897 | 420,437.9 | 419,130.4 | 421,371.7 | bootstrap percentile |
| Qwen3.6-27B | medcasereasoning | E2E latency mean (ms) | 897 | 209,904.5 | 203,507.4 | 216,414.8 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | decoding throughput mean (tok/s) | 1100 | 20.0 | 20.0 | 20.0 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | E2E latency P99 (ms) | 1100 | 416,528.3 | 416,130.0 | 417,265.5 | bootstrap percentile |
| Qwen3.6-27B | medcalcbench | E2E latency mean (ms) | 1100 | 167,289.2 | 162,828.1 | 171,890.1 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | decoding throughput mean (tok/s) | 1000 | 20.1 | 20.1 | 20.1 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | E2E latency P99 (ms) | 1000 | 157,199.8 | 156,642.9 | 158,243.5 | bootstrap percentile |
| Qwen3.6-27B | multiclinsum | E2E latency mean (ms) | 1000 | 125,142.5 | 123,783.0 | 126,522.9 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | decoding throughput mean (tok/s) | 985 | 20.0 | 19.9 | 20.0 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | E2E latency P99 (ms) | 985 | 168,643.2 | 165,968.3 | 171,215.7 | bootstrap percentile |
| Qwen3.6-27B | pubmedsum | E2E latency mean (ms) | 985 | 129,038.2 | 127,799.0 | 130,276.5 | bootstrap percentile |
| Qwen3.6-35B-A3B | medqa | decoding throughput mean (tok/s) | 1273 | 55.1 | 55.0 | 55.1 | bootstrap percentile |
| Qwen3.6-35B-A3B | medqa | E2E latency P99 (ms) | 1273 | 55,850.2 | 55,704.1 | 56,088.2 | bootstrap percentile |
| Qwen3.6-35B-A3B | medqa | E2E latency mean (ms) | 1273 | 16,568.7 | 16,029.8 | 17,104.6 | bootstrap percentile |
| Qwen3.6-35B-A3B | medxpertqa | decoding throughput mean (tok/s) | 2450 | 53.2 | 53.2 | 53.2 | bootstrap percentile |
| Qwen3.6-35B-A3B | medxpertqa | E2E latency P99 (ms) | 2450 | 59,022.4 | 58,946.2 | 59,084.7 | bootstrap percentile |
| Qwen3.6-35B-A3B | medxpertqa | E2E latency mean (ms) | 2450 | 27,911.6 | 27,437.3 | 28,385.7 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcasereasoning | decoding throughput mean (tok/s) | 897 | 53.4 | 53.4 | 53.4 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcasereasoning | E2E latency P99 (ms) | 897 | 154,497.1 | 126,401.1 | 154,844.6 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcasereasoning | E2E latency mean (ms) | 897 | 61,804.5 | 60,516.1 | 63,144.7 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | decoding throughput mean (tok/s) | 1100 | 53.2 | 53.2 | 53.3 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | E2E latency P99 (ms) | 1100 | 135,463.9 | 119,789.2 | 149,461.6 | bootstrap percentile |
| Qwen3.6-35B-A3B | medcalcbench | E2E latency mean (ms) | 1100 | 57,496.0 | 56,245.6 | 58,825.1 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | decoding throughput mean (tok/s) | 1000 | 51.2 | 51.2 | 51.2 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | E2E latency P99 (ms) | 1000 | 59,227.9 | 56,465.4 | 60,344.6 | bootstrap percentile |
| Qwen3.6-35B-A3B | multiclinsum | E2E latency mean (ms) | 1000 | 39,448.2 | 39,024.8 | 39,856.2 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | decoding throughput mean (tok/s) | 985 | 50.9 | 50.9 | 51.0 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | E2E latency P99 (ms) | 985 | 61,287.1 | 58,809.7 | 63,142.7 | bootstrap percentile |
| Qwen3.6-35B-A3B | pubmedsum | E2E latency mean (ms) | 985 | 42,242.0 | 41,808.4 | 42,668.5 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medqa | decoding throughput mean (tok/s) | 1273 | 28.3 | 28.3 | 28.3 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medqa | E2E latency P99 (ms) | 1273 | 1,238.2 | 1,147.7 | 1,364.2 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medqa | E2E latency mean (ms) | 1273 | 687.7 | 673.9 | 706.8 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medxpertqa | decoding throughput mean (tok/s) | 2450 | 28.5 | 28.5 | 28.6 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medxpertqa | E2E latency P99 (ms) | 2450 | 2,004.2 | 1,981.8 | 2,028.3 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medxpertqa | E2E latency mean (ms) | 2450 | 1,535.1 | 1,526.5 | 1,543.7 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcasereasoning | decoding throughput mean (tok/s) | 897 | 28.6 | 28.6 | 28.6 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcasereasoning | E2E latency P99 (ms) | 897 | 71,732.3 | 71,619.5 | 71,820.8 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcasereasoning | E2E latency mean (ms) | 897 | 14,453.0 | 13,530.5 | 15,434.6 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | decoding throughput mean (tok/s) | 1100 | 27.9 | 27.9 | 28.0 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | E2E latency P99 (ms) | 1100 | 72,489.5 | 56,140.2 | 74,450.0 | bootstrap percentile |
| OpenBioLLM-8B (plain) | medcalcbench | E2E latency mean (ms) | 1100 | 10,926.6 | 10,361.4 | 11,526.2 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | decoding throughput mean (tok/s) | 1000 | 28.5 | 28.5 | 28.5 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | E2E latency P99 (ms) | 1000 | 12,328.5 | 10,830.9 | 13,462.1 | bootstrap percentile |
| OpenBioLLM-8B (plain) | multiclinsum | E2E latency mean (ms) | 1000 | 5,712.6 | 5,591.7 | 5,836.8 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | decoding throughput mean (tok/s) | 923 | 28.0 | 28.0 | 28.0 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | E2E latency P99 (ms) | 923 | 21,727.4 | 21,152.2 | 22,716.4 | bootstrap percentile |
| OpenBioLLM-8B (plain) | pubmedsum | E2E latency mean (ms) | 923 | 8,626.4 | 8,390.1 | 8,867.6 | bootstrap percentile |

#### Pairs: OpenBioLLM chat vs Llama-Instruct, Qwen3.6-27B vs 35B-A3B

CSV: `pairs.csv`

| Dataset | Measure | role | Pair (x vs y) | IDs | n | x | y | x − y | 95% CI low | 95% CI high | x only | y only | test | p (raw) | p (adjusted) | adjustment |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| medqa | accuracy (primary rule) | primary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | common to all four | 1273 | 0.2734 | 0.5892 | -0.3158 | -0.3504 | -0.2804 | 114 | 516 | exact McNemar | 0.0000 | 0.0000 | Holm over the 6 pairs |
| medqa | accuracy (primary rule) | primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | common to all four | 1273 | 0.9167 | 0.9167 | 0.0000 | -0.0141 | 0.0149 | 43 | 43 | exact McNemar | 1.0000 | 1.0000 | Holm over the 6 pairs |
| medqa | accuracy (secondary rule) | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1273 | 0.2734 | 0.5892 | -0.3158 | -0.3504 | -0.2804 | 114 | 516 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| medqa | accuracy (secondary rule) | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1273 | 0.9167 | 0.9167 | 0.0000 | -0.0141 | 0.0149 | 43 | 43 | exact McNemar | 1.0000 | – | secondary: unadjusted |
| medqa | budget reached | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1273 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 | 0 | exact McNemar | 1.0000 | – | secondary: unadjusted |
| medqa | budget reached | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1273 | 0.0228 | 0.0181 | 0.0047 | -0.0031 | 0.0126 | 17 | 11 | exact McNemar | 0.3449 | – | secondary: unadjusted |
| medxpertqa | accuracy (primary rule) | primary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | common to all four | 2450 | 0.0808 | 0.1176 | -0.0367 | -0.0514 | -0.0224 | 125 | 215 | exact McNemar | 0.0000 | 0.0000 | Holm over the 6 pairs |
| medxpertqa | accuracy (primary rule) | primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | common to all four | 2450 | 0.4037 | 0.3841 | 0.0196 | 0.0016 | 0.0371 | 283 | 235 | exact McNemar | 0.0388 | 0.0388 | Holm over the 6 pairs |
| medxpertqa | accuracy (secondary rule) | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 2450 | 0.0808 | 0.1176 | -0.0367 | -0.0514 | -0.0224 | 125 | 215 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| medxpertqa | accuracy (secondary rule) | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 2450 | 0.4037 | 0.3841 | 0.0196 | 0.0016 | 0.0371 | 283 | 235 | exact McNemar | 0.0388 | – | secondary: unadjusted |
| medxpertqa | budget reached | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 2450 | 0.0167 | 0.0000 | 0.0167 | 0.0118 | 0.0220 | 41 | 0 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| medxpertqa | budget reached | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 2450 | 0.0743 | 0.0482 | 0.0261 | 0.0143 | 0.0380 | 142 | 78 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| medcasereasoning | judge Correct (strict) | primary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | common to all four | 896 | 0.0011 | 0.1696 | -0.1685 | -0.1942 | -0.1440 | 1 | 152 | exact McNemar | 0.0000 | 0.0000 | Holm over the 6 pairs |
| medcasereasoning | judge Correct (strict) | primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | common to all four | 896 | 0.4007 | 0.4732 | -0.0725 | -0.1038 | -0.0413 | 71 | 136 | exact McNemar | 0.0000 | 0.0000 | Holm over the 6 pairs |
| medcasereasoning | judge Correct (lenient) | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 896 | 0.1507 | 0.1696 | -0.0190 | -0.0458 | 0.0067 | 61 | 78 | exact McNemar | 0.1745 | – | secondary: unadjusted |
| medcasereasoning | judge Correct (lenient) | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 896 | 0.4007 | 0.4732 | -0.0725 | -0.1038 | -0.0413 | 71 | 136 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| medcasereasoning | BERTScore F1 (final answer) | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 897 | -0.0027 | 0.0396 | -0.0424 | -0.0671 | -0.0174 |  |  | paired bootstrap | 0.0006 | – | secondary: unadjusted |
| medcasereasoning | BERTScore F1 (final answer) | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 897 | 0.2527 | 0.2386 | 0.0141 | -0.0103 | 0.0386 |  |  | paired bootstrap | 0.2584 | – | secondary: unadjusted |
| medcasereasoning | token-F1 (final answer) | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 897 | 0.0027 | 0.1794 | -0.1767 | -0.1971 | -0.1567 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| medcasereasoning | token-F1 (final answer) | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 897 | 0.3358 | 0.3404 | -0.0045 | -0.0274 | 0.0180 |  |  | paired bootstrap | 0.7070 | – | secondary: unadjusted |
| medcasereasoning | reasoning validity mean (strict) | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 896 | 0.0033 | 0.4721 | -0.4688 | -0.5223 | -0.4163 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| medcasereasoning | reasoning validity mean (strict) | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 896 | 1.7009 | 1.9576 | -0.2567 | -0.3393 | -0.1719 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| medcasereasoning | budget reached | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 897 | 0.0033 | 0.0000 | 0.0033 | 0.0000 | 0.0078 | 3 | 0 | exact McNemar | 0.2500 | – | secondary: unadjusted |
| medcasereasoning | budget reached | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 897 | 0.1193 | 0.0123 | 0.1070 | 0.0858 | 0.1293 | 104 | 8 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| medcalcbench | within-range | primary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | common to all four | 1100 | 0.0064 | 0.1282 | -0.1218 | -0.1418 | -0.1018 | 3 | 137 | exact McNemar | 0.0000 | 0.0000 | Holm over the 6 pairs |
| medcalcbench | within-range | primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | common to all four | 1100 | 0.7827 | 0.7955 | -0.0127 | -0.0336 | 0.0091 | 67 | 81 | exact McNemar | 0.2852 | 0.2852 | Holm over the 6 pairs |
| medcalcbench | judge Correct (strict) | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1100 | 0.0182 | 0.0682 | -0.0500 | -0.0664 | -0.0336 | 16 | 71 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| medcalcbench | judge Correct (strict) | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1100 | 0.7891 | 0.8055 | -0.0164 | -0.0382 | 0.0055 | 68 | 86 | exact McNemar | 0.1705 | – | secondary: unadjusted |
| medcalcbench | judge Correct (lenient) | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1099 | 0.0846 | 0.0682 | 0.0164 | -0.0045 | 0.0373 | 81 | 63 | exact McNemar | 0.1563 | – | secondary: unadjusted |
| medcalcbench | judge Correct (lenient) | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1099 | 0.7889 | 0.8053 | -0.0164 | -0.0382 | 0.0055 | 68 | 86 | exact McNemar | 0.1705 | – | secondary: unadjusted |
| medcalcbench | token-F1 (final answer) | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1100 | 0.0065 | 0.1121 | -0.1055 | -0.1218 | -0.0892 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| medcalcbench | token-F1 (final answer) | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1100 | 0.6148 | 0.5892 | 0.0256 | 0.0047 | 0.0465 |  |  | paired bootstrap | 0.0154 | – | secondary: unadjusted |
| medcalcbench | BERTScore F1 (final answer) | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1100 | 0.0227 | 0.5055 | -0.4828 | -0.5069 | -0.4588 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| medcalcbench | BERTScore F1 (final answer) | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1100 | 0.7303 | 0.6841 | 0.0462 | 0.0318 | 0.0608 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| medcalcbench | reasoning validity mean (strict) | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1100 | 0.0418 | 0.0718 | -0.0300 | -0.0564 | -0.0036 |  |  | paired bootstrap | 0.0294 | – | secondary: unadjusted |
| medcalcbench | reasoning validity mean (strict) | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1100 | 2.3264 | 2.3818 | -0.0555 | -0.1145 | 0.0045 |  |  | paired bootstrap | 0.0700 | – | secondary: unadjusted |
| medcalcbench | budget reached | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1100 | 0.0173 | 0.0018 | 0.0155 | 0.0082 | 0.0236 | 18 | 1 | exact McNemar | 0.0001 | – | secondary: unadjusted |
| medcalcbench | budget reached | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1100 | 0.0282 | 0.0055 | 0.0227 | 0.0118 | 0.0336 | 31 | 6 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| multiclinsum | token-F1 | primary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | common to all four | 1000 | 0.3863 | 0.4030 | -0.0167 | -0.0207 | -0.0127 |  |  | paired bootstrap | 0.0000 | 0.0000 | Holm over the 6 pairs |
| multiclinsum | token-F1 | primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | common to all four | 1000 | 0.3314 | 0.3649 | -0.0335 | -0.0402 | -0.0270 |  |  | paired bootstrap | 0.0000 | 0.0000 | Holm over the 6 pairs |
| multiclinsum | BERTScore F1 | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1000 | 0.2010 | 0.2200 | -0.0190 | -0.0241 | -0.0140 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| multiclinsum | BERTScore F1 | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1000 | 0.1642 | 0.1876 | -0.0234 | -0.0281 | -0.0190 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| multiclinsum | ROUGE-1 | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1000 | 0.4008 | 0.4179 | -0.0172 | -0.0212 | -0.0133 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| multiclinsum | ROUGE-1 | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1000 | 0.3491 | 0.3850 | -0.0359 | -0.0429 | -0.0292 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| multiclinsum | ROUGE-2 | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1000 | 0.1644 | 0.1853 | -0.0209 | -0.0244 | -0.0174 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| multiclinsum | ROUGE-2 | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1000 | 0.1278 | 0.1400 | -0.0123 | -0.0154 | -0.0092 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| multiclinsum | ROUGE-L | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1000 | 0.2636 | 0.2804 | -0.0168 | -0.0205 | -0.0132 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| multiclinsum | ROUGE-L | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1000 | 0.2215 | 0.2459 | -0.0244 | -0.0291 | -0.0199 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| multiclinsum | compression ratio | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1000 | 0.3106 | 0.3303 | -0.0197 | -0.0268 | -0.0125 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| multiclinsum | compression ratio | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 925 | 0.3330 | 0.2947 | 0.0383 | 0.0337 | 0.0427 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| multiclinsum | judge coverage mean (0-3) | SRC judge primary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | common to all four | 999 | 1.7828 | 2.0430 | -0.2603 | -0.3163 | -0.2042 |  |  | paired bootstrap | 0.0000 | 0.0000 | Holm over the 6 pairs |
| multiclinsum | judge coverage mean (0-3) | SRC judge primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | common to all four | 999 | 2.2613 | 2.4585 | -0.1972 | -0.2603 | -0.1341 |  |  | paired bootstrap | 0.0000 | 0.0000 | Holm over the 6 pairs |
| multiclinsum | judge faithfulness mean (0-3) | SRC judge primary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | common to all four | 999 | 2.3103 | 2.5375 | -0.2272 | -0.2953 | -0.1602 |  |  | paired bootstrap | 0.0000 | 0.0000 | Holm over the 6 pairs |
| multiclinsum | judge faithfulness mean (0-3) | SRC judge primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | common to all four | 999 | 2.4715 | 2.6977 | -0.2262 | -0.2903 | -0.1622 |  |  | paired bootstrap | 0.0000 | 0.0000 | Holm over the 6 pairs |
| multiclinsum | judge coverage Excellent | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 999 | 0.3093 | 0.4034 | -0.0941 | -0.1251 | -0.0621 | 88 | 182 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| multiclinsum | judge coverage Excellent | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 999 | 0.6376 | 0.6547 | -0.0170 | -0.0470 | 0.0120 | 106 | 123 | exact McNemar | 0.2904 | – | secondary: unadjusted |
| multiclinsum | judge faithfulness Excellent | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 999 | 0.5475 | 0.6647 | -0.1171 | -0.1582 | -0.0771 | 160 | 277 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| multiclinsum | judge faithfulness Excellent | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 999 | 0.6827 | 0.7728 | -0.0901 | -0.1261 | -0.0541 | 129 | 219 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| multiclinsum | budget reached | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 1000 | 0.0110 | 0.0000 | 0.0110 | 0.0050 | 0.0180 | 11 | 0 | exact McNemar | 0.0010 | – | secondary: unadjusted |
| multiclinsum | budget reached | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 1000 | 0.1550 | 0.0080 | 0.1470 | 0.1240 | 0.1710 | 152 | 5 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| pubmedsum | token-F1 | primary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | common to all four | 923 | 0.3605 | 0.4283 | -0.0678 | -0.0758 | -0.0600 |  |  | paired bootstrap | 0.0000 | 0.0000 | Holm over the 6 pairs |
| pubmedsum | token-F1 | primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | common to all four | 923 | 0.3706 | 0.3805 | -0.0098 | -0.0155 | -0.0045 |  |  | paired bootstrap | 0.0002 | 0.0004 | Holm over the 6 pairs |
| pubmedsum | token-F1 | primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 985 | 0.3712 | 0.3814 | -0.0101 | -0.0157 | -0.0049 |  |  | paired bootstrap | 0.0002 | 0.0004 | Holm over the 6 pairs, this pair's p substituted |
| pubmedsum | BERTScore F1 | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 923 | 0.0191 | 0.0863 | -0.0672 | -0.0764 | -0.0584 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| pubmedsum | BERTScore F1 | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 985 | 0.0521 | 0.0545 | -0.0024 | -0.0052 | 0.0005 |  |  | paired bootstrap | 0.0988 | – | secondary: unadjusted |
| pubmedsum | ROUGE-1 | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 923 | 0.3820 | 0.4523 | -0.0703 | -0.0786 | -0.0621 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| pubmedsum | ROUGE-1 | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 985 | 0.4024 | 0.4140 | -0.0116 | -0.0176 | -0.0061 |  |  | paired bootstrap | 0.0002 | – | secondary: unadjusted |
| pubmedsum | ROUGE-2 | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 923 | 0.1358 | 0.1785 | -0.0427 | -0.0478 | -0.0377 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| pubmedsum | ROUGE-2 | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 985 | 0.1244 | 0.1267 | -0.0023 | -0.0046 | 0.0000 |  |  | paired bootstrap | 0.0528 | – | secondary: unadjusted |
| pubmedsum | ROUGE-L | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 923 | 0.2095 | 0.2500 | -0.0405 | -0.0457 | -0.0353 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| pubmedsum | ROUGE-L | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 985 | 0.2071 | 0.2151 | -0.0080 | -0.0114 | -0.0049 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| pubmedsum | compression ratio | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 923 | 0.0959 | 0.1015 | -0.0056 | -0.0093 | -0.0018 |  |  | paired bootstrap | 0.0038 | – | secondary: unadjusted |
| pubmedsum | compression ratio | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 942 | 0.1012 | 0.0928 | 0.0084 | 0.0072 | 0.0096 |  |  | paired bootstrap | 0.0000 | – | secondary: unadjusted |
| pubmedsum | judge coverage mean (0-3) | SRC judge primary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | common to all four | 923 | 1.3629 | 1.8104 | -0.4475 | -0.5157 | -0.3749 |  |  | paired bootstrap | 0.0000 | 0.0000 | Holm over the 6 pairs |
| pubmedsum | judge coverage mean (0-3) | SRC judge primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | common to all four | 923 | 2.5352 | 2.5829 | -0.0477 | -0.1018 | 0.0054 |  |  | paired bootstrap | 0.0814 | 0.0814 | Holm over the 6 pairs |
| pubmedsum | judge coverage mean (0-3) | SRC judge primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 985 | 2.5289 | 2.5898 | -0.0609 | -0.1137 | -0.0091 |  |  | paired bootstrap | 0.0232 | 0.0232 | Holm over the 6 pairs, this pair's p substituted |
| pubmedsum | judge faithfulness mean (0-3) | SRC judge primary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | common to all four | 923 | 2.2644 | 2.3684 | -0.1040 | -0.1798 | -0.0282 |  |  | paired bootstrap | 0.0058 | 0.0116 | Holm over the 6 pairs |
| pubmedsum | judge faithfulness mean (0-3) | SRC judge primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | common to all four | 923 | 2.5926 | 2.6739 | -0.0813 | -0.1441 | -0.0195 |  |  | paired bootstrap | 0.0102 | 0.0116 | Holm over the 6 pairs |
| pubmedsum | judge faithfulness mean (0-3) | SRC judge primary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 985 | 2.5939 | 2.6812 | -0.0873 | -0.1472 | -0.0294 |  |  | paired bootstrap | 0.0036 | 0.0072 | Holm over the 6 pairs, this pair's p substituted |
| pubmedsum | judge coverage Excellent | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 923 | 0.1614 | 0.2633 | -0.1018 | -0.1343 | -0.0683 | 73 | 167 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| pubmedsum | judge coverage Excellent | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 985 | 0.6954 | 0.6761 | 0.0193 | -0.0122 | 0.0497 | 132 | 113 | exact McNemar | 0.2501 | – | secondary: unadjusted |
| pubmedsum | judge faithfulness Excellent | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 923 | 0.5168 | 0.5764 | -0.0596 | -0.1029 | -0.0163 | 180 | 235 | exact McNemar | 0.0080 | – | secondary: unadjusted |
| pubmedsum | judge faithfulness Excellent | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 985 | 0.7584 | 0.7716 | -0.0132 | -0.0487 | 0.0213 | 149 | 162 | exact McNemar | 0.4963 | – | secondary: unadjusted |
| pubmedsum | budget reached | secondary | OpenBioLLM-8B (chat) vs Llama-3-8B-Instruct | all shared by the pair | 923 | 0.1354 | 0.0065 | 0.1289 | 0.1073 | 0.1517 | 121 | 2 | exact McNemar | 0.0000 | – | secondary: unadjusted |
| pubmedsum | budget reached | secondary | Qwen3.6-27B vs Qwen3.6-35B-A3B | all shared by the pair | 985 | 0.0944 | 0.0102 | 0.0843 | 0.0660 | 0.1036 | 91 | 8 | exact McNemar | 0.0000 | – | secondary: unadjusted |

_Binary outcomes: exact McNemar; 'x only'/'y only' = discordant pairs; the CI of the difference in rates is a paired bootstrap. Continuous: paired bootstrap of the mean difference, p = min(1, 2·min(P*(d≤0), P*(d≥0))). Judge outcomes drop unrated IDs for both arms (MultiClinSum 331, MedCaseReasoning 7f6279a6f2bc2010). Compression ratio: IDs answered by both. PubMedSum: the Llama pair has 923 IDs; the Qwen pair is shown on the common 923 and on its own 985._

## 6. OpenBioLLM plain vs chat (appendix)

#### Plain vs chat (secondary, unadjusted)

CSV: `plain_vs_chat.csv`

| Dataset | Measure | n | plain | CI low | CI high | chat | CI low | CI high | plain − chat | 95% CI low | 95% CI high | plain only | chat only | test | p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| medqa | accuracy (primary rule) | 1273 | 0.4250 | 0.3983 | 0.4525 | 0.2734 | 0.2490 | 0.2977 | 0.1516 | 0.1178 | 0.1854 | 350 | 157 | exact McNemar | 0.0000 |
| medqa | accuracy (secondary rule) | 1273 | 0.5570 | 0.5302 | 0.5844 | 0.2734 | 0.2490 | 0.2977 | 0.2836 | 0.2490 | 0.3174 | 474 | 113 | exact McNemar | 0.0000 |
| medxpertqa | accuracy (primary rule) | 2450 | 0.1294 | 0.1163 | 0.1429 | 0.0808 | 0.0698 | 0.0918 | 0.0486 | 0.0327 | 0.0649 | 267 | 148 | exact McNemar | 0.0000 |
| medxpertqa | accuracy (secondary rule) | 2450 | 0.1314 | 0.1184 | 0.1449 | 0.0808 | 0.0698 | 0.0918 | 0.0506 | 0.0347 | 0.0669 | 271 | 147 | exact McNemar | 0.0000 |
| medcalcbench | within-range | 1100 | 0.0009 | 0.0000 | 0.0027 | 0.0064 | 0.0018 | 0.0118 | -0.0055 | -0.0109 | -0.0009 | 1 | 7 | exact McNemar | 0.0703 |
| medcalcbench | judge Correct (strict) | 1100 | 0.0009 | 0.0000 | 0.0027 | 0.0182 | 0.0109 | 0.0264 | -0.0173 | -0.0255 | -0.0100 | 1 | 20 | exact McNemar | 0.0000 |
| medcalcbench | judge Correct (lenient) | 1099 | 0.0819 | 0.0664 | 0.0983 | 0.0846 | 0.0682 | 0.1010 | -0.0027 | -0.0200 | 0.0146 | 48 | 51 | exact McNemar | 0.8408 |
| medcasereasoning | judge Correct (strict) | 897 | 0.0000 | 0.0000 | 0.0000 | 0.0011 | 0.0000 | 0.0033 | -0.0011 | -0.0033 | 0.0000 | 0 | 1 | exact McNemar | 1.0000 |
| medcasereasoning | judge Correct (lenient) | 897 | 0.1081 | 0.0881 | 0.1293 | 0.1505 | 0.1271 | 0.1739 | -0.0424 | -0.0658 | -0.0190 | 41 | 79 | exact McNemar | 0.0007 |
| medcasereasoning | BERTScore F1 (final answer) | 897 | -0.0013 | -0.0032 | 0.0003 | -0.0027 | -0.0066 | 0.0013 | 0.0015 | -0.0030 | 0.0055 |  |  | paired bootstrap | 0.4830 |
| medcasereasoning | token-F1 (final answer) | 897 | 0.0008 | 0.0000 | 0.0021 | 0.0027 | 0.0004 | 0.0059 | -0.0019 | -0.0052 | 0.0008 |  |  | paired bootstrap | 0.2116 |
| multiclinsum | token-F1 | 1000 | 0.3890 | 0.3831 | 0.3949 | 0.3863 | 0.3796 | 0.3930 | 0.0027 | -0.0014 | 0.0068 |  |  | paired bootstrap | 0.1846 |
| multiclinsum | BERTScore F1 | 1000 | 0.2165 | 0.2094 | 0.2238 | 0.2010 | 0.1932 | 0.2088 | 0.0155 | 0.0109 | 0.0202 |  |  | paired bootstrap | 0.0000 |
| multiclinsum | judge coverage mean (0-3) | 1000 | 1.5620 | 1.5080 | 1.6170 | 1.7820 | 1.7230 | 1.8420 | -0.2200 | -0.2760 | -0.1650 |  |  | paired bootstrap | 0.0000 |
| multiclinsum | judge faithfulness mean (0-3) | 1000 | 2.3060 | 2.2520 | 2.3590 | 2.3110 | 2.2550 | 2.3660 | -0.0050 | -0.0730 | 0.0630 |  |  | paired bootstrap | 0.8812 |
| multiclinsum | judge faithfulness Excellent | 1000 | 0.5100 | 0.4800 | 0.5410 | 0.5480 | 0.5180 | 0.5790 | -0.0380 | -0.0770 | 0.0020 | 184 | 222 | exact McNemar | 0.0662 |
| pubmedsum | token-F1 | 923 | 0.3841 | 0.3779 | 0.3901 | 0.3605 | 0.3525 | 0.3683 | 0.0236 | 0.0162 | 0.0312 |  |  | paired bootstrap | 0.0000 |
| pubmedsum | BERTScore F1 | 923 | 0.0770 | 0.0697 | 0.0843 | 0.0191 | 0.0088 | 0.0290 | 0.0579 | 0.0492 | 0.0669 |  |  | paired bootstrap | 0.0000 |
| pubmedsum | judge coverage mean (0-3) | 923 | 1.3803 | 1.3326 | 1.4290 | 1.3629 | 1.3023 | 1.4269 | 0.0173 | -0.0477 | 0.0802 |  |  | paired bootstrap | 0.6182 |
| pubmedsum | judge faithfulness mean (0-3) | 923 | 2.4009 | 2.3489 | 2.4507 | 2.2644 | 2.2037 | 2.3261 | 0.1365 | 0.0639 | 0.2091 |  |  | paired bootstrap | 0.0002 |
| pubmedsum | judge faithfulness Excellent | 923 | 0.5504 | 0.5179 | 0.5818 | 0.5168 | 0.4853 | 0.5504 | 0.0336 | -0.0108 | 0.0758 | 227 | 196 | exact McNemar | 0.1446 |
| medqa | budget reached | 1273 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 | 0 | exact McNemar | 1.0000 |
| medxpertqa | budget reached | 2450 | 0.0000 | 0.0000 | 0.0000 | 0.0167 | 0.0118 | 0.0220 | -0.0167 | -0.0220 | -0.0118 | 0 | 41 | exact McNemar | 0.0000 |
| medcasereasoning | budget reached | 897 | 0.0524 | 0.0379 | 0.0669 | 0.0033 | 0.0000 | 0.0078 | 0.0491 | 0.0346 | 0.0647 | 46 | 2 | exact McNemar | 0.0000 |
| medcalcbench | budget reached | 1100 | 0.0109 | 0.0055 | 0.0173 | 0.0173 | 0.0100 | 0.0255 | -0.0064 | -0.0164 | 0.0036 | 12 | 19 | exact McNemar | 0.2810 |
| multiclinsum | budget reached | 1000 | 0.0010 | 0.0000 | 0.0030 | 0.0110 | 0.0050 | 0.0180 | -0.0100 | -0.0170 | -0.0040 | 0 | 10 | exact McNemar | 0.0020 |
| pubmedsum | budget reached | 923 | 0.0347 | 0.0228 | 0.0466 | 0.1354 | 0.1138 | 0.1582 | -0.1008 | -0.1235 | -0.0780 | 14 | 107 | exact McNemar | 0.0000 |
| medqa | macro F1 (valid letters) | 1273 | 0.4759 | 0.4476 | 0.5046 | 0.2979 | 0.2715 | 0.3243 | 0.1781 | 0.1429 | 0.2136 |  |  | paired bootstrap | 0.0000 |
| medxpertqa | macro F1 (valid letters) | 2450 | 0.1283 | 0.1151 | 0.1417 | 0.0806 | 0.0696 | 0.0916 | 0.0477 | 0.0315 | 0.0639 |  |  | paired bootstrap | 0.0000 |

_Judge outcomes drop IDs unrated in either arm (plain lenient MedCalcBench: 1)._

