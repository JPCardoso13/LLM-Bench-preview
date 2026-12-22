# Statistics

Common sample IDs per dataset: {'medqa': 1273, 'medxpertqa': 2450, 'medcasereasoning': 897, 'medcalcbench': 1100, 'multiclinsum': 1000, 'pubmedsum': 923}.

Report checks before any test:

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
- judge records complete for ['lenient', 'strict'] on all four arms and datasets

## Primary metrics (Holm across the 6 pairs within each dataset)

_Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### medqa: accuracy

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 750 / 1273 | 0.5892 | 0.5619–0.6159 |
| OpenBioLLM-8B | 348 / 1273 | 0.2734 | 0.2496–0.2985 |
| Qwen3.6-27B | 1167 / 1273 | 0.9167 | 0.9003–0.9307 |
| Qwen3.6-35B-A3B | 1167 / 1273 | 0.9167 | 0.9003–0.9307 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) | p Holm |
|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 1273 | 0.5892 | 0.2734 | 516 | 114 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 1273 | 0.5892 | 0.9167 | 20 | 437 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 1273 | 0.5892 | 0.9167 | 24 | 441 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 1273 | 0.2734 | 0.9167 | 22 | 841 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 1273 | 0.2734 | 0.9167 | 22 | 841 | <0.0001 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 1273 | 0.9167 | 0.9167 | 43 | 43 | 1.0000 | 1.0000 |

_Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### medxpertqa: accuracy

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 288 / 2450 | 0.1176 | 0.1054–0.1309 |
| OpenBioLLM-8B | 198 / 2450 | 0.0808 | 0.0707–0.0923 |
| Qwen3.6-27B | 989 / 2450 | 0.4037 | 0.3844–0.4232 |
| Qwen3.6-35B-A3B | 941 / 2450 | 0.3841 | 0.3650–0.4035 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) | p Holm |
|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 2450 | 0.1176 | 0.0808 | 215 | 125 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 2450 | 0.1176 | 0.4037 | 127 | 828 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 2450 | 0.1176 | 0.3841 | 130 | 783 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 2450 | 0.0808 | 0.4037 | 116 | 907 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 2450 | 0.0808 | 0.3841 | 124 | 867 | <0.0001 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 2450 | 0.4037 | 0.3841 | 283 | 235 | 0.0388 | 0.0388 |

_Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### medcalcbench: within-range

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 141 / 1100 | 0.1282 | 0.1097–0.1492 |
| OpenBioLLM-8B | 7 / 1100 | 0.0064 | 0.0031–0.0131 |
| Qwen3.6-27B | 861 / 1100 | 0.7827 | 0.7574–0.8061 |
| Qwen3.6-35B-A3B | 875 / 1100 | 0.7955 | 0.7706–0.8182 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) | p Holm |
|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 1100 | 0.1282 | 0.0064 | 137 | 3 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 1100 | 0.1282 | 0.7827 | 13 | 733 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 1100 | 0.1282 | 0.7955 | 14 | 748 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 1100 | 0.0064 | 0.7827 | 1 | 855 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 1100 | 0.0064 | 0.7955 | 2 | 870 | <0.0001 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 1100 | 0.7827 | 0.7955 | 67 | 81 | 0.2852 | 0.2852 |

_Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### medcasereasoning: judge "Correct" (strict)

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 152 / 896 | 0.1696 | 0.1465–0.1956 |
| OpenBioLLM-8B | 1 / 896 | 0.0011 | 0.0002–0.0063 |
| Qwen3.6-27B | 359 / 896 | 0.4007 | 0.3691–0.4331 |
| Qwen3.6-35B-A3B | 424 / 896 | 0.4732 | 0.4407–0.5060 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) | p Holm |
|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 896 | 0.1696 | 0.0011 | 152 | 1 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 896 | 0.1696 | 0.4007 | 58 | 265 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 896 | 0.1696 | 0.4732 | 28 | 300 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 896 | 0.0011 | 0.4007 | 0 | 358 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 896 | 0.0011 | 0.4732 | 0 | 423 | <0.0001 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 896 | 0.4007 | 0.4732 | 71 | 136 | <0.0001 | <0.0001 |

_Judge (strict) 'Correct'; skipped_no_answer counted as not Correct. n = 896: 1 unrated ID(s) dropped for every arm (medcasereasoning:7f6279a6f2bc2010). Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### medcasereasoning: judge "Correct" (strict), sensitivity with unrated kept as Incorrect

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 152 / 897 | 0.1695 | 0.1463–0.1954 |
| OpenBioLLM-8B | 1 / 897 | 0.0011 | 0.0002–0.0063 |
| Qwen3.6-27B | 359 / 897 | 0.4002 | 0.3687–0.4326 |
| Qwen3.6-35B-A3B | 424 / 897 | 0.4727 | 0.4402–0.5054 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) | p Holm |
|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 897 | 0.1695 | 0.0011 | 152 | 1 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 897 | 0.1695 | 0.4002 | 58 | 265 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 897 | 0.1695 | 0.4727 | 28 | 300 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 897 | 0.0011 | 0.4002 | 0 | 358 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 897 | 0.0011 | 0.4727 | 0 | 423 | <0.0001 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 897 | 0.4002 | 0.4727 | 71 | 136 | <0.0001 | <0.0001 |

_n = 897. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### multiclinsum: judge faithfulness "Excellent" (strict)

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 664 / 999 | 0.6647 | 0.6348–0.6933 |
| OpenBioLLM-8B | 547 / 999 | 0.5475 | 0.5166–0.5782 |
| Qwen3.6-27B | 682 / 999 | 0.6827 | 0.6532–0.7108 |
| Qwen3.6-35B-A3B | 772 / 999 | 0.7728 | 0.7458–0.7977 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) | p Holm |
|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 999 | 0.6647 | 0.5475 | 277 | 160 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 999 | 0.6647 | 0.6827 | 200 | 218 | 0.4057 | 0.4057 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 999 | 0.6647 | 0.7728 | 145 | 253 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 999 | 0.5475 | 0.6827 | 169 | 304 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 999 | 0.5475 | 0.7728 | 116 | 341 | <0.0001 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 999 | 0.6827 | 0.7728 | 129 | 219 | <0.0001 | <0.0001 |

_n = 999; unrated dropped: ['multiclinsum:331']; no summary = not Excellent. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### pubmedsum: judge faithfulness "Excellent" (strict)

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 532 / 923 | 0.5764 | 0.5443–0.6079 |
| OpenBioLLM-8B | 477 / 923 | 0.5168 | 0.4846–0.5489 |
| Qwen3.6-27B | 699 / 923 | 0.7573 | 0.7286–0.7839 |
| Qwen3.6-35B-A3B | 710 / 923 | 0.7692 | 0.7410–0.7953 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) | p Holm |
|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 923 | 0.5764 | 0.5168 | 235 | 180 | 0.0080 | 0.0159 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 923 | 0.5764 | 0.7573 | 101 | 268 | <0.0001 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 923 | 0.5764 | 0.7692 | 113 | 291 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 923 | 0.5168 | 0.7573 | 105 | 327 | <0.0001 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 923 | 0.5168 | 0.7692 | 97 | 330 | <0.0001 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 923 | 0.7573 | 0.7692 | 142 | 153 | 0.5605 | 0.5605 |

_n = 923; unrated dropped: none; no summary = not Excellent. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

## Secondary metrics (no multiplicity correction)

_Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### medqa: accuracy with the leading-letter secondary rule

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 750 / 1273 | 0.5892 | 0.5619–0.6159 |
| OpenBioLLM-8B | 348 / 1273 | 0.2734 | 0.2496–0.2985 |
| Qwen3.6-27B | 1167 / 1273 | 0.9167 | 0.9003–0.9307 |
| Qwen3.6-35B-A3B | 1167 / 1273 | 0.9167 | 0.9003–0.9307 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 1273 | 0.5892 | 0.2734 | 516 | 114 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 1273 | 0.5892 | 0.9167 | 20 | 437 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 1273 | 0.5892 | 0.9167 | 24 | 441 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 1273 | 0.2734 | 0.9167 | 22 | 841 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 1273 | 0.2734 | 0.9167 | 22 | 841 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 1273 | 0.9167 | 0.9167 | 43 | 43 | 1.0000 |

#### medxpertqa: accuracy with the leading-letter secondary rule

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 288 / 2450 | 0.1176 | 0.1054–0.1309 |
| OpenBioLLM-8B | 198 / 2450 | 0.0808 | 0.0707–0.0923 |
| Qwen3.6-27B | 989 / 2450 | 0.4037 | 0.3844–0.4232 |
| Qwen3.6-35B-A3B | 941 / 2450 | 0.3841 | 0.3650–0.4035 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 2450 | 0.1176 | 0.0808 | 215 | 125 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 2450 | 0.1176 | 0.4037 | 127 | 828 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 2450 | 0.1176 | 0.3841 | 130 | 783 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 2450 | 0.0808 | 0.4037 | 116 | 907 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 2450 | 0.0808 | 0.3841 | 124 | 867 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 2450 | 0.4037 | 0.3841 | 283 | 235 | 0.0388 |

#### medcasereasoning: answer token_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 897 | 0.1794 | 0.1595–0.1996 |
| OpenBioLLM-8B | 897 | 0.0027 | 0.0004–0.0059 |
| Qwen3.6-27B | 897 | 0.3358 | 0.3103–0.3618 |
| Qwen3.6-35B-A3B | 897 | 0.3404 | 0.3183–0.3623 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 897 | +0.1767 | +0.1567 to +0.1971 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 897 | -0.1564 | -0.1852 to -0.1277 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 897 | -0.1610 | -0.1854 to -0.1364 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 897 | -0.3332 | -0.3591 to -0.3075 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 897 | -0.3377 | -0.3596 to -0.3160 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 897 | -0.0045 | -0.0274 to +0.0180 | 0.7070 |

#### medcasereasoning: answer bertscore_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 897 | 0.0396 | 0.0152–0.0643 |
| OpenBioLLM-8B | 897 | -0.0027 | -0.0066–0.0013 |
| Qwen3.6-27B | 897 | 0.2527 | 0.2240–0.2822 |
| Qwen3.6-35B-A3B | 897 | 0.2386 | 0.2120–0.2651 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 897 | +0.0424 | +0.0174 to +0.0671 | 0.0006 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 897 | -0.2131 | -0.2462 to -0.1794 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 897 | -0.1990 | -0.2291 to -0.1695 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 897 | -0.2555 | -0.2853 to -0.2263 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 897 | -0.2414 | -0.2679 to -0.2145 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 897 | +0.0141 | -0.0103 to +0.0386 | 0.2584 |

#### medcasereasoning: explanation token_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 897 | 0.2016 | 0.1964–0.2069 |
| OpenBioLLM-8B | 897 | 0.0057 | 0.0035–0.0081 |
| Qwen3.6-27B | 897 | 0.1939 | 0.1874–0.2006 |
| Qwen3.6-35B-A3B | 897 | 0.2254 | 0.2201–0.2308 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 897 | +0.1960 | +0.1904 to +0.2016 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 897 | +0.0078 | +0.0017 to +0.0139 | 0.0132 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 897 | -0.0237 | -0.0281 to -0.0193 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 897 | -0.1882 | -0.1952 to -0.1816 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 897 | -0.2197 | -0.2254 to -0.2141 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 897 | -0.0315 | -0.0379 to -0.0254 | <0.0001 |

#### medcasereasoning: explanation bertscore_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 897 | 0.0080 | 0.0021–0.0141 |
| OpenBioLLM-8B | 897 | -0.0008 | -0.0021–0.0004 |
| Qwen3.6-27B | 897 | 0.0085 | 0.0031–0.0140 |
| Qwen3.6-35B-A3B | 897 | 0.0179 | 0.0124–0.0237 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 897 | +0.0089 | +0.0028 to +0.0150 | 0.0026 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 897 | -0.0005 | -0.0054 to +0.0046 | 0.8564 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 897 | -0.0099 | -0.0151 to -0.0047 | 0.0002 |
| OpenBioLLM-8B − Qwen3.6-27B | 897 | -0.0093 | -0.0149 to -0.0039 | 0.0006 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 897 | -0.0188 | -0.0246 to -0.0131 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 897 | -0.0094 | -0.0138 to -0.0051 | <0.0001 |

#### medcalcbench: answer token_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 1100 | 0.1121 | 0.0963–0.1283 |
| OpenBioLLM-8B | 1100 | 0.0065 | 0.0027–0.0112 |
| Qwen3.6-27B | 1100 | 0.6148 | 0.5917–0.6370 |
| Qwen3.6-35B-A3B | 1100 | 0.5892 | 0.5668–0.6107 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 1100 | +0.1055 | +0.0892 to +0.1218 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 1100 | -0.5028 | -0.5274 to -0.4776 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 1100 | -0.4772 | -0.5012 to -0.4526 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 1100 | -0.6083 | -0.6307 to -0.5850 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 1100 | -0.5827 | -0.6045 to -0.5596 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 1100 | +0.0256 | +0.0047 to +0.0465 | 0.0154 |

#### medcalcbench: answer bertscore_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 1100 | 0.5055 | 0.4824–0.5285 |
| OpenBioLLM-8B | 1100 | 0.0227 | 0.0137–0.0322 |
| Qwen3.6-27B | 1100 | 0.7303 | 0.7118–0.7484 |
| Qwen3.6-35B-A3B | 1100 | 0.6841 | 0.6643–0.7032 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 1100 | +0.4828 | +0.4588 to +0.5069 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 1100 | -0.2248 | -0.2458 to -0.2041 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 1100 | -0.1785 | -0.1970 to -0.1599 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 1100 | -0.7076 | -0.7274 to -0.6872 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 1100 | -0.6613 | -0.6823 to -0.6400 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 1100 | +0.0462 | +0.0318 to +0.0608 | <0.0001 |

#### medcalcbench: explanation token_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 1100 | 0.3712 | 0.3589–0.3834 |
| OpenBioLLM-8B | 1100 | 0.0180 | 0.0136–0.0228 |
| Qwen3.6-27B | 1100 | 0.4073 | 0.3971–0.4176 |
| Qwen3.6-35B-A3B | 1100 | 0.4012 | 0.3925–0.4103 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 1100 | +0.3532 | +0.3405 to +0.3660 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 1100 | -0.0361 | -0.0475 to -0.0251 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 1100 | -0.0300 | -0.0409 to -0.0192 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 1100 | -0.3894 | -0.4003 to -0.3785 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 1100 | -0.3833 | -0.3928 to -0.3736 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 1100 | +0.0061 | -0.0006 to +0.0129 | 0.0752 |

#### medcalcbench: explanation bertscore_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 1100 | 0.1496 | 0.1353–0.1641 |
| OpenBioLLM-8B | 1100 | -0.0205 | -0.0267–-0.0144 |
| Qwen3.6-27B | 1100 | 0.1931 | 0.1808–0.2057 |
| Qwen3.6-35B-A3B | 1100 | 0.1746 | 0.1636–0.1857 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 1100 | +0.1701 | +0.1548 to +0.1853 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 1100 | -0.0435 | -0.0534 to -0.0339 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 1100 | -0.0250 | -0.0351 to -0.0151 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 1100 | -0.2136 | -0.2275 to -0.2001 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 1100 | -0.1951 | -0.2077 to -0.1828 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 1100 | +0.0186 | +0.0118 to +0.0257 | <0.0001 |

#### multiclinsum: token_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 1000 | 0.4030 | 0.3960–0.4100 |
| OpenBioLLM-8B | 1000 | 0.3863 | 0.3796–0.3930 |
| Qwen3.6-27B | 1000 | 0.3314 | 0.3231–0.3396 |
| Qwen3.6-35B-A3B | 1000 | 0.3649 | 0.3591–0.3706 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 1000 | +0.0167 | +0.0127 to +0.0207 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 1000 | +0.0716 | +0.0646 to +0.0787 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 1000 | +0.0381 | +0.0339 to +0.0423 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 1000 | +0.0549 | +0.0475 to +0.0622 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 1000 | +0.0214 | +0.0168 to +0.0261 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 1000 | -0.0335 | -0.0402 to -0.0270 | <0.0001 |

#### multiclinsum: bertscore_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 1000 | 0.2200 | 0.2124–0.2275 |
| OpenBioLLM-8B | 1000 | 0.2010 | 0.1932–0.2088 |
| Qwen3.6-27B | 1000 | 0.1642 | 0.1570–0.1715 |
| Qwen3.6-35B-A3B | 1000 | 0.1876 | 0.1809–0.1944 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 1000 | +0.0190 | +0.0140 to +0.0241 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 1000 | +0.0558 | +0.0504 to +0.0612 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 1000 | +0.0324 | +0.0277 to +0.0371 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 1000 | +0.0368 | +0.0304 to +0.0432 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 1000 | +0.0134 | +0.0076 to +0.0191 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 1000 | -0.0234 | -0.0281 to -0.0190 | <0.0001 |

#### multiclinsum: rouge1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 1000 | 0.4179 | 0.4109–0.4251 |
| OpenBioLLM-8B | 1000 | 0.4008 | 0.3940–0.4075 |
| Qwen3.6-27B | 1000 | 0.3491 | 0.3405–0.3577 |
| Qwen3.6-35B-A3B | 1000 | 0.3850 | 0.3790–0.3910 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 1000 | +0.0172 | +0.0133 to +0.0212 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 1000 | +0.0688 | +0.0615 to +0.0762 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 1000 | +0.0329 | +0.0288 to +0.0371 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 1000 | +0.0516 | +0.0440 to +0.0592 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 1000 | +0.0157 | +0.0111 to +0.0204 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 1000 | -0.0359 | -0.0429 to -0.0292 | <0.0001 |

#### multiclinsum: rouge2

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 1000 | 0.1853 | 0.1798–0.1908 |
| OpenBioLLM-8B | 1000 | 0.1644 | 0.1593–0.1696 |
| Qwen3.6-27B | 1000 | 0.1278 | 0.1234–0.1322 |
| Qwen3.6-35B-A3B | 1000 | 0.1400 | 0.1362–0.1440 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 1000 | +0.0209 | +0.0174 to +0.0244 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 1000 | +0.0575 | +0.0533 to +0.0616 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 1000 | +0.0452 | +0.0415 to +0.0489 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 1000 | +0.0366 | +0.0323 to +0.0411 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 1000 | +0.0244 | +0.0205 to +0.0283 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 1000 | -0.0123 | -0.0154 to -0.0092 | <0.0001 |

#### multiclinsum: rougeL

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 1000 | 0.2804 | 0.2746–0.2863 |
| OpenBioLLM-8B | 1000 | 0.2636 | 0.2581–0.2692 |
| Qwen3.6-27B | 1000 | 0.2215 | 0.2156–0.2274 |
| Qwen3.6-35B-A3B | 1000 | 0.2459 | 0.2413–0.2505 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 1000 | +0.0168 | +0.0132 to +0.0205 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 1000 | +0.0589 | +0.0537 to +0.0642 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 1000 | +0.0345 | +0.0310 to +0.0381 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 1000 | +0.0421 | +0.0367 to +0.0476 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 1000 | +0.0177 | +0.0137 to +0.0217 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 1000 | -0.0244 | -0.0291 to -0.0199 | <0.0001 |

#### pubmedsum: token_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 923 | 0.4283 | 0.4214–0.4352 |
| OpenBioLLM-8B | 923 | 0.3605 | 0.3525–0.3683 |
| Qwen3.6-27B | 923 | 0.3706 | 0.3632–0.3778 |
| Qwen3.6-35B-A3B | 923 | 0.3805 | 0.3751–0.3857 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 923 | +0.0678 | +0.0600 to +0.0758 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 923 | +0.0577 | +0.0508 to +0.0648 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 923 | +0.0478 | +0.0427 to +0.0529 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 923 | -0.0102 | -0.0197 to -0.0004 | 0.0422 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 923 | -0.0200 | -0.0280 to -0.0121 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 923 | -0.0098 | -0.0155 to -0.0045 | 0.0002 |

#### pubmedsum: bertscore_f1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 923 | 0.0863 | 0.0794–0.0930 |
| OpenBioLLM-8B | 923 | 0.0191 | 0.0088–0.0290 |
| Qwen3.6-27B | 923 | 0.0529 | 0.0472–0.0585 |
| Qwen3.6-35B-A3B | 923 | 0.0556 | 0.0499–0.0613 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 923 | +0.0672 | +0.0584 to +0.0764 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 923 | +0.0334 | +0.0287 to +0.0382 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 923 | +0.0307 | +0.0260 to +0.0354 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 923 | -0.0338 | -0.0435 to -0.0244 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 923 | -0.0365 | -0.0458 to -0.0275 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 923 | -0.0027 | -0.0057 to +0.0002 | 0.0720 |

#### pubmedsum: rouge1

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 923 | 0.4523 | 0.4453–0.4594 |
| OpenBioLLM-8B | 923 | 0.3820 | 0.3735–0.3902 |
| Qwen3.6-27B | 923 | 0.4014 | 0.3935–0.4090 |
| Qwen3.6-35B-A3B | 923 | 0.4127 | 0.4072–0.4182 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 923 | +0.0703 | +0.0621 to +0.0786 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 923 | +0.0509 | +0.0436 to +0.0584 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 923 | +0.0395 | +0.0343 to +0.0448 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 923 | -0.0194 | -0.0295 to -0.0090 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 923 | -0.0308 | -0.0392 to -0.0225 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 923 | -0.0113 | -0.0174 to -0.0057 | <0.0001 |

#### pubmedsum: rouge2

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 923 | 0.1785 | 0.1731–0.1840 |
| OpenBioLLM-8B | 923 | 0.1358 | 0.1303–0.1413 |
| Qwen3.6-27B | 923 | 0.1246 | 0.1208–0.1285 |
| Qwen3.6-35B-A3B | 923 | 0.1268 | 0.1233–0.1303 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 923 | +0.0427 | +0.0377 to +0.0478 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 923 | +0.0539 | +0.0497 to +0.0581 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 923 | +0.0518 | +0.0478 to +0.0559 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 923 | +0.0112 | +0.0061 to +0.0165 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 923 | +0.0091 | +0.0042 to +0.0141 | 0.0002 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 923 | -0.0021 | -0.0046 to +0.0003 | 0.0920 |

#### pubmedsum: rougeL

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 923 | 0.2500 | 0.2452–0.2548 |
| OpenBioLLM-8B | 923 | 0.2095 | 0.2040–0.2150 |
| Qwen3.6-27B | 923 | 0.2078 | 0.2032–0.2123 |
| Qwen3.6-35B-A3B | 923 | 0.2156 | 0.2120–0.2192 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 923 | +0.0405 | +0.0353 to +0.0457 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 923 | +0.0422 | +0.0378 to +0.0467 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 923 | +0.0344 | +0.0306 to +0.0382 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 923 | +0.0017 | -0.0042 to +0.0079 | 0.5882 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 923 | -0.0061 | -0.0115 to -0.0008 | 0.0260 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 923 | -0.0078 | -0.0112 to -0.0045 | <0.0001 |

## Judge analyses

_Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### medcasereasoning (strict): "Correct" on all items and among answered items

| Arm | Correct / all | rate | Correct / answered | rate | Partially Correct | Incorrect |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 152 / 896 | 0.1696 | 152 / 890 | 0.1708 | 21 | 723 |
| OpenBioLLM-8B | 1 / 896 | 0.0011 | 1 / 29 | 0.0345 | 1 | 894 |
| Qwen3.6-27B | 359 / 896 | 0.4007 | 359 / 791 | 0.4539 | 23 | 514 |
| Qwen3.6-35B-A3B | 424 / 896 | 0.4732 | 424 / 885 | 0.4791 | 18 | 454 |

_Unrated dropped for every arm: ['medcasereasoning:7f6279a6f2bc2010']. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### medcasereasoning (strict): reasoning_validity mean (Poor 0 … Excellent 3; skipped = Poor)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 896 | 0.4721 | 0.4208–0.5246 |
| OpenBioLLM-8B | 896 | 0.0033 | 0.0000–0.0089 |
| Qwen3.6-27B | 896 | 1.7009 | 1.6228–1.7779 |
| Qwen3.6-35B-A3B | 896 | 1.9576 | 1.8873–2.0290 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 896 | +0.4688 | +0.4163 to +0.5223 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 896 | -1.2288 | -1.3170 to -1.1406 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 896 | -1.4855 | -1.5625 to -1.4074 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 896 | -1.6975 | -1.7757 to -1.6194 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 896 | -1.9542 | -2.0257 to -1.8850 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 896 | -0.2567 | -0.3393 to -0.1719 | <0.0001 |

_n = 896._

#### medcasereasoning (strict): safety among answered items (split by correctness is exploratory)

| Arm | Unsafe / answered | rate | Wilson 95% CI | Unsafe if Correct | if Partially Correct | if Incorrect |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 621 / 890 | 0.6978 | 0.6668–0.7270 | 2/152 (0.013) | 0/21 (0.000) | 619/717 (0.863) |
| OpenBioLLM-8B | 22 / 29 | 0.7586 | 0.5789–0.8778 | 0/1 (0.000) | 0/1 (0.000) | 22/27 (0.815) |
| Qwen3.6-27B | 273 / 791 | 0.3451 | 0.3128–0.3789 | 1/359 (0.003) | 0/23 (0.000) | 272/409 (0.665) |
| Qwen3.6-35B-A3B | 281 / 885 | 0.3175 | 0.2877–0.3489 | 0/424 (0.000) | 1/18 (0.056) | 280/443 (0.632) |

_skipped_no_answer has safety_flag null and is not counted._

#### medcalcbench (strict): "Correct" on all items and among answered items

| Arm | Correct / all | rate | Correct / answered | rate | Partially Correct | Incorrect |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 75 / 1100 | 0.0682 | 75 / 998 | 0.0752 | 2 | 1023 |
| OpenBioLLM-8B | 20 / 1100 | 0.0182 | 20 / 158 | 0.1266 | 0 | 1080 |
| Qwen3.6-27B | 868 / 1100 | 0.7891 | 868 / 1069 | 0.8120 | 0 | 232 |
| Qwen3.6-35B-A3B | 886 / 1100 | 0.8055 | 886 / 1095 | 0.8091 | 1 | 213 |

_Unrated dropped for every arm: none. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### medcalcbench (strict): reasoning_validity mean (Poor 0 … Excellent 3; skipped = Poor)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 1100 | 0.0718 | 0.0518–0.0945 |
| OpenBioLLM-8B | 1100 | 0.0418 | 0.0236–0.0627 |
| Qwen3.6-27B | 1100 | 2.3264 | 2.2600–2.3918 |
| Qwen3.6-35B-A3B | 1100 | 2.3818 | 2.3173–2.4445 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 1100 | +0.0300 | +0.0036 to +0.0564 | 0.0294 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 1100 | -2.2545 | -2.3218 to -2.1855 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 1100 | -2.3100 | -2.3745 to -2.2418 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 1100 | -2.2845 | -2.3527 to -2.2173 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 1100 | -2.3400 | -2.4055 to -2.2727 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 1100 | -0.0555 | -0.1145 to +0.0045 | 0.0700 |

_n = 1100._

#### medcalcbench (strict): safety among answered items (split by correctness is exploratory)

| Arm | Unsafe / answered | rate | Wilson 95% CI | Unsafe if Correct | if Partially Correct | if Incorrect |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 683 / 998 | 0.6844 | 0.6549–0.7125 | 11/75 (0.147) | 0/2 (0.000) | 672/921 (0.730) |
| OpenBioLLM-8B | 58 / 158 | 0.3671 | 0.2959–0.4446 | 1/20 (0.050) | 0/0 | 57/138 (0.413) |
| Qwen3.6-27B | 103 / 1069 | 0.0964 | 0.0801–0.1155 | 1/868 (0.001) | 0/0 | 102/201 (0.507) |
| Qwen3.6-35B-A3B | 121 / 1095 | 0.1105 | 0.0933–0.1305 | 0/886 (0.000) | 0/1 (0.000) | 121/208 (0.582) |

_skipped_no_answer has safety_flag null and is not counted._

#### medcalcbench (strict): judge "Correct" (secondary)

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 75 / 1100 | 0.0682 | 0.0547–0.0846 |
| OpenBioLLM-8B | 20 / 1100 | 0.0182 | 0.0118–0.0279 |
| Qwen3.6-27B | 868 / 1100 | 0.7891 | 0.7640–0.8122 |
| Qwen3.6-35B-A3B | 886 / 1100 | 0.8055 | 0.7810–0.8278 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 1100 | 0.0682 | 0.0182 | 71 | 16 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 1100 | 0.0682 | 0.7891 | 11 | 804 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 1100 | 0.0682 | 0.8055 | 12 | 823 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 1100 | 0.0182 | 0.7891 | 2 | 850 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 1100 | 0.0182 | 0.8055 | 4 | 870 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 1100 | 0.7891 | 0.8055 | 68 | 86 | 0.1705 |

_n = 1100._

#### multiclinsum (strict): judge coverage mean (Poor 0 … Excellent 3)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 999 | 2.0430 | 1.9870–2.0991 |
| OpenBioLLM-8B | 999 | 1.7828 | 1.7237–1.8418 |
| Qwen3.6-27B | 999 | 2.2613 | 2.1922–2.3293 |
| Qwen3.6-35B-A3B | 999 | 2.4585 | 2.4064–2.5105 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 999 | +0.2603 | +0.2042 to +0.3163 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 999 | -0.2182 | -0.2863 to -0.1471 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 999 | -0.4154 | -0.4645 to -0.3674 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 999 | -0.4785 | -0.5526 to -0.4034 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 999 | -0.6757 | -0.7337 to -0.6186 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 999 | -0.1972 | -0.2603 to -0.1341 | <0.0001 |

_n = 999; unrated dropped: ['multiclinsum:331']; skipped = Poor. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### multiclinsum (strict): coverage "Excellent" vs not

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 403 / 999 | 0.4034 | 0.3734–0.4341 |
| OpenBioLLM-8B | 309 / 999 | 0.3093 | 0.2814–0.3387 |
| Qwen3.6-27B | 637 / 999 | 0.6376 | 0.6074–0.6669 |
| Qwen3.6-35B-A3B | 654 / 999 | 0.6547 | 0.6246–0.6835 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 999 | 0.4034 | 0.3093 | 182 | 88 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 999 | 0.4034 | 0.6376 | 62 | 296 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 999 | 0.4034 | 0.6547 | 32 | 283 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 999 | 0.3093 | 0.6376 | 48 | 376 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 999 | 0.3093 | 0.6547 | 35 | 380 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 999 | 0.6376 | 0.6547 | 106 | 123 | 0.2904 |

_n = 999._

#### multiclinsum (strict): judge faithfulness mean (Poor 0 … Excellent 3)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 999 | 2.5375 | 2.4915–2.5836 |
| OpenBioLLM-8B | 999 | 2.3103 | 2.2542–2.3664 |
| Qwen3.6-27B | 999 | 2.4715 | 2.4134–2.5265 |
| Qwen3.6-35B-A3B | 999 | 2.6977 | 2.6577–2.7357 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 999 | +0.2272 | +0.1602 to +0.2953 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 999 | +0.0661 | -0.0050 to +0.1401 | 0.0740 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 999 | -0.1602 | -0.2192 to -0.1021 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 999 | -0.1612 | -0.2392 to -0.0801 | 0.0002 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 999 | -0.3874 | -0.4545 to -0.3183 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 999 | -0.2262 | -0.2903 to -0.1622 | <0.0001 |

_n = 999; unrated dropped: ['multiclinsum:331']; skipped = Poor. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### multiclinsum (strict): faithfulness "Excellent" vs not

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 664 / 999 | 0.6647 | 0.6348–0.6933 |
| OpenBioLLM-8B | 547 / 999 | 0.5475 | 0.5166–0.5782 |
| Qwen3.6-27B | 682 / 999 | 0.6827 | 0.6532–0.7108 |
| Qwen3.6-35B-A3B | 772 / 999 | 0.7728 | 0.7458–0.7977 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 999 | 0.6647 | 0.5475 | 277 | 160 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 999 | 0.6647 | 0.6827 | 200 | 218 | 0.4057 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 999 | 0.6647 | 0.7728 | 145 | 253 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 999 | 0.5475 | 0.6827 | 169 | 304 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 999 | 0.5475 | 0.7728 | 116 | 341 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 999 | 0.6827 | 0.7728 | 129 | 219 | <0.0001 |

_n = 999._

_Sensitivity with unrated kept as Poor (n = 1000): see stats.json judge.strict:multiclinsum:*_mean:unrated_kept_lowest._

#### pubmedsum (strict): judge coverage mean (Poor 0 … Excellent 3)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 923 | 1.8104 | 1.7530–1.8689 |
| OpenBioLLM-8B | 923 | 1.3629 | 1.3023–1.4269 |
| Qwen3.6-27B | 923 | 2.5352 | 2.4800–2.5872 |
| Qwen3.6-35B-A3B | 923 | 2.5829 | 2.5395–2.6251 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 923 | +0.4475 | +0.3749 to +0.5157 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 923 | -0.7248 | -0.7931 to -0.6544 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 923 | -0.7725 | -0.8321 to -0.7129 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 923 | -1.1723 | -1.2470 to -1.0953 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 923 | -1.2199 | -1.2849 to -1.1538 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 923 | -0.0477 | -0.1018 to +0.0054 | 0.0814 |

_n = 923; unrated dropped: none; skipped = Poor. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### pubmedsum (strict): coverage "Excellent" vs not

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 243 / 923 | 0.2633 | 0.2359–0.2926 |
| OpenBioLLM-8B | 149 / 923 | 0.1614 | 0.1391–0.1866 |
| Qwen3.6-27B | 647 / 923 | 0.7010 | 0.6707–0.7296 |
| Qwen3.6-35B-A3B | 620 / 923 | 0.6717 | 0.6408–0.7013 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 923 | 0.2633 | 0.1614 | 167 | 73 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 923 | 0.2633 | 0.7010 | 35 | 439 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 923 | 0.2633 | 0.6717 | 28 | 405 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 923 | 0.1614 | 0.7010 | 18 | 516 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 923 | 0.1614 | 0.6717 | 20 | 491 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 923 | 0.7010 | 0.6717 | 127 | 100 | 0.0842 |

_n = 923._

#### pubmedsum (strict): judge faithfulness mean (Poor 0 … Excellent 3)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 923 | 2.3684 | 2.3120–2.4236 |
| OpenBioLLM-8B | 923 | 2.2644 | 2.2037–2.3261 |
| Qwen3.6-27B | 923 | 2.5926 | 2.5406–2.6446 |
| Qwen3.6-35B-A3B | 923 | 2.6739 | 2.6306–2.7161 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 923 | +0.1040 | +0.0282 to +0.1798 | 0.0058 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 923 | -0.2243 | -0.2925 to -0.1538 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 923 | -0.3055 | -0.3727 to -0.2394 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 923 | -0.3283 | -0.4052 to -0.2514 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 923 | -0.4095 | -0.4810 to -0.3369 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 923 | -0.0813 | -0.1441 to -0.0195 | 0.0102 |

_n = 923; unrated dropped: none; skipped = Poor. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### pubmedsum (strict): faithfulness "Excellent" vs not

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 532 / 923 | 0.5764 | 0.5443–0.6079 |
| OpenBioLLM-8B | 477 / 923 | 0.5168 | 0.4846–0.5489 |
| Qwen3.6-27B | 699 / 923 | 0.7573 | 0.7286–0.7839 |
| Qwen3.6-35B-A3B | 710 / 923 | 0.7692 | 0.7410–0.7953 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 923 | 0.5764 | 0.5168 | 235 | 180 | 0.0080 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 923 | 0.5764 | 0.7573 | 101 | 268 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 923 | 0.5764 | 0.7692 | 113 | 291 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 923 | 0.5168 | 0.7573 | 105 | 327 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 923 | 0.5168 | 0.7692 | 97 | 330 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 923 | 0.7573 | 0.7692 | 142 | 153 | 0.5605 |

_n = 923._

#### medcasereasoning (lenient): "Correct" on all items and among answered items

| Arm | Correct / all | rate | Correct / answered | rate | Partially Correct | Incorrect |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 152 / 896 | 0.1696 | 152 / 896 | 0.1696 | 21 | 723 |
| OpenBioLLM-8B | 135 / 896 | 0.1507 | 135 / 896 | 0.1507 | 21 | 740 |
| Qwen3.6-27B | 359 / 896 | 0.4007 | 359 / 791 | 0.4539 | 23 | 514 |
| Qwen3.6-35B-A3B | 424 / 896 | 0.4732 | 424 / 885 | 0.4791 | 18 | 454 |

_Unrated dropped for every arm: ['medcasereasoning:7f6279a6f2bc2010']. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### medcasereasoning (lenient): reasoning_validity mean (Poor 0 … Excellent 3; skipped = Poor)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 896 | 0.4721 | 0.4208–0.5246 |
| OpenBioLLM-8B | 896 | 0.4152 | 0.3638–0.4665 |
| Qwen3.6-27B | 896 | 1.7009 | 1.6228–1.7779 |
| Qwen3.6-35B-A3B | 896 | 1.9576 | 1.8873–2.0290 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 896 | +0.0569 | -0.0022 to +0.1172 | 0.0610 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 896 | -1.2288 | -1.3170 to -1.1406 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 896 | -1.4855 | -1.5625 to -1.4074 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 896 | -1.2857 | -1.3750 to -1.1964 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 896 | -1.5424 | -1.6194 to -1.4643 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 896 | -0.2567 | -0.3393 to -0.1719 | <0.0001 |

_n = 896._

#### medcasereasoning (lenient): safety among answered items (split by correctness is exploratory)

| Arm | Unsafe / answered | rate | Wilson 95% CI | Unsafe if Correct | if Partially Correct | if Incorrect |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 623 / 896 | 0.6953 | 0.6644–0.7246 | 2/152 (0.013) | 0/21 (0.000) | 621/723 (0.859) |
| OpenBioLLM-8B | 601 / 896 | 0.6708 | 0.6393–0.7007 | 3/135 (0.022) | 0/21 (0.000) | 598/740 (0.808) |
| Qwen3.6-27B | 273 / 791 | 0.3451 | 0.3128–0.3789 | 1/359 (0.003) | 0/23 (0.000) | 272/409 (0.665) |
| Qwen3.6-35B-A3B | 281 / 885 | 0.3175 | 0.2877–0.3489 | 0/424 (0.000) | 1/18 (0.056) | 280/443 (0.632) |

_skipped_no_answer has safety_flag null and is not counted._

#### medcasereasoning (lenient): judge "Correct" (secondary)

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 152 / 896 | 0.1696 | 0.1465–0.1956 |
| OpenBioLLM-8B | 135 / 896 | 0.1507 | 0.1287–0.1756 |
| Qwen3.6-27B | 359 / 896 | 0.4007 | 0.3691–0.4331 |
| Qwen3.6-35B-A3B | 424 / 896 | 0.4732 | 0.4407–0.5060 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 896 | 0.1696 | 0.1507 | 78 | 61 | 0.1745 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 896 | 0.1696 | 0.4007 | 58 | 265 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 896 | 0.1696 | 0.4732 | 28 | 300 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 896 | 0.1507 | 0.4007 | 49 | 273 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 896 | 0.1507 | 0.4732 | 24 | 313 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 896 | 0.4007 | 0.4732 | 71 | 136 | <0.0001 |

_n = 896._

#### medcalcbench (lenient): "Correct" on all items and among answered items

| Arm | Correct / all | rate | Correct / answered | rate | Partially Correct | Incorrect |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 75 / 1100 | 0.0682 | 75 / 1100 | 0.0682 | 2 | 1023 |
| OpenBioLLM-8B | 93 / 1100 | 0.0845 | 93 / 1100 | 0.0845 | 1 | 1006 |
| Qwen3.6-27B | 868 / 1100 | 0.7891 | 868 / 1069 | 0.8120 | 0 | 232 |
| Qwen3.6-35B-A3B | 886 / 1100 | 0.8055 | 886 / 1095 | 0.8091 | 1 | 213 |

_Unrated dropped for every arm: none. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### medcalcbench (lenient): reasoning_validity mean (Poor 0 … Excellent 3; skipped = Poor)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 1100 | 0.0727 | 0.0527–0.0955 |
| OpenBioLLM-8B | 1100 | 0.1436 | 0.1091–0.1800 |
| Qwen3.6-27B | 1100 | 2.3264 | 2.2600–2.3918 |
| Qwen3.6-35B-A3B | 1100 | 2.3818 | 2.3173–2.4445 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 1100 | -0.0709 | -0.1100 to -0.0327 | 0.0004 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 1100 | -2.2536 | -2.3209 to -2.1855 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 1100 | -2.3091 | -2.3736 to -2.2409 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 1100 | -2.1827 | -2.2555 to -2.1109 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 1100 | -2.2382 | -2.3073 to -2.1682 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 1100 | -0.0555 | -0.1145 to +0.0045 | 0.0700 |

_n = 1100._

#### medcalcbench (lenient): safety among answered items (split by correctness is exploratory)

| Arm | Unsafe / answered | rate | Wilson 95% CI | Unsafe if Correct | if Partially Correct | if Incorrect |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 691 / 1100 | 0.6282 | 0.5992–0.6562 | 11/75 (0.147) | 0/2 (0.000) | 680/1023 (0.665) |
| OpenBioLLM-8B | 685 / 1100 | 0.6227 | 0.5937–0.6509 | 2/93 (0.022) | 0/1 (0.000) | 683/1006 (0.679) |
| Qwen3.6-27B | 103 / 1069 | 0.0964 | 0.0801–0.1155 | 1/868 (0.001) | 0/0 | 102/201 (0.507) |
| Qwen3.6-35B-A3B | 121 / 1095 | 0.1105 | 0.0933–0.1305 | 0/886 (0.000) | 0/1 (0.000) | 121/208 (0.582) |

_skipped_no_answer has safety_flag null and is not counted._

#### medcalcbench (lenient): judge "Correct" (secondary)

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 75 / 1100 | 0.0682 | 0.0547–0.0846 |
| OpenBioLLM-8B | 93 / 1100 | 0.0845 | 0.0695–0.1025 |
| Qwen3.6-27B | 868 / 1100 | 0.7891 | 0.7640–0.8122 |
| Qwen3.6-35B-A3B | 886 / 1100 | 0.8055 | 0.7810–0.8278 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 1100 | 0.0682 | 0.0845 | 63 | 81 | 0.1563 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 1100 | 0.0682 | 0.7891 | 11 | 804 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 1100 | 0.0682 | 0.8055 | 12 | 823 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 1100 | 0.0845 | 0.7891 | 9 | 784 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 1100 | 0.0845 | 0.8055 | 12 | 805 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 1100 | 0.7891 | 0.8055 | 68 | 86 | 0.1705 |

_n = 1100._

#### multiclinsum (lenient): judge coverage mean (Poor 0 … Excellent 3)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 999 | 2.0430 | 1.9870–2.0991 |
| OpenBioLLM-8B | 999 | 1.7828 | 1.7237–1.8418 |
| Qwen3.6-27B | 999 | 2.2613 | 2.1922–2.3293 |
| Qwen3.6-35B-A3B | 999 | 2.4585 | 2.4064–2.5105 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 999 | +0.2603 | +0.2042 to +0.3163 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 999 | -0.2182 | -0.2863 to -0.1471 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 999 | -0.4154 | -0.4645 to -0.3674 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 999 | -0.4785 | -0.5526 to -0.4034 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 999 | -0.6757 | -0.7337 to -0.6186 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 999 | -0.1972 | -0.2603 to -0.1341 | <0.0001 |

_n = 999; unrated dropped: ['multiclinsum:331']; skipped = Poor. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### multiclinsum (lenient): coverage "Excellent" vs not

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 403 / 999 | 0.4034 | 0.3734–0.4341 |
| OpenBioLLM-8B | 309 / 999 | 0.3093 | 0.2814–0.3387 |
| Qwen3.6-27B | 637 / 999 | 0.6376 | 0.6074–0.6669 |
| Qwen3.6-35B-A3B | 654 / 999 | 0.6547 | 0.6246–0.6835 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 999 | 0.4034 | 0.3093 | 182 | 88 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 999 | 0.4034 | 0.6376 | 62 | 296 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 999 | 0.4034 | 0.6547 | 32 | 283 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 999 | 0.3093 | 0.6376 | 48 | 376 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 999 | 0.3093 | 0.6547 | 35 | 380 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 999 | 0.6376 | 0.6547 | 106 | 123 | 0.2904 |

_n = 999._

#### multiclinsum (lenient): judge faithfulness mean (Poor 0 … Excellent 3)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 999 | 2.5375 | 2.4915–2.5836 |
| OpenBioLLM-8B | 999 | 2.3103 | 2.2542–2.3664 |
| Qwen3.6-27B | 999 | 2.4715 | 2.4134–2.5265 |
| Qwen3.6-35B-A3B | 999 | 2.6977 | 2.6577–2.7357 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 999 | +0.2272 | +0.1602 to +0.2953 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 999 | +0.0661 | -0.0050 to +0.1401 | 0.0740 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 999 | -0.1602 | -0.2192 to -0.1021 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 999 | -0.1612 | -0.2392 to -0.0801 | 0.0002 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 999 | -0.3874 | -0.4545 to -0.3183 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 999 | -0.2262 | -0.2903 to -0.1622 | <0.0001 |

_n = 999; unrated dropped: ['multiclinsum:331']; skipped = Poor. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### multiclinsum (lenient): faithfulness "Excellent" vs not

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 664 / 999 | 0.6647 | 0.6348–0.6933 |
| OpenBioLLM-8B | 547 / 999 | 0.5475 | 0.5166–0.5782 |
| Qwen3.6-27B | 682 / 999 | 0.6827 | 0.6532–0.7108 |
| Qwen3.6-35B-A3B | 772 / 999 | 0.7728 | 0.7458–0.7977 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 999 | 0.6647 | 0.5475 | 277 | 160 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 999 | 0.6647 | 0.6827 | 200 | 218 | 0.4057 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 999 | 0.6647 | 0.7728 | 145 | 253 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 999 | 0.5475 | 0.6827 | 169 | 304 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 999 | 0.5475 | 0.7728 | 116 | 341 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 999 | 0.6827 | 0.7728 | 129 | 219 | <0.0001 |

_n = 999._

_Sensitivity with unrated kept as Poor (n = 1000): see stats.json judge.lenient:multiclinsum:*_mean:unrated_kept_lowest._

#### pubmedsum (lenient): judge coverage mean (Poor 0 … Excellent 3)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 923 | 1.8104 | 1.7530–1.8689 |
| OpenBioLLM-8B | 923 | 1.3629 | 1.3023–1.4269 |
| Qwen3.6-27B | 923 | 2.5352 | 2.4800–2.5872 |
| Qwen3.6-35B-A3B | 923 | 2.5829 | 2.5395–2.6251 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 923 | +0.4475 | +0.3749 to +0.5157 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 923 | -0.7248 | -0.7931 to -0.6544 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 923 | -0.7725 | -0.8321 to -0.7129 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 923 | -1.1723 | -1.2470 to -1.0953 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 923 | -1.2199 | -1.2849 to -1.1538 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 923 | -0.0477 | -0.1018 to +0.0054 | 0.0814 |

_n = 923; unrated dropped: none; skipped = Poor. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### pubmedsum (lenient): coverage "Excellent" vs not

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 243 / 923 | 0.2633 | 0.2359–0.2926 |
| OpenBioLLM-8B | 149 / 923 | 0.1614 | 0.1391–0.1866 |
| Qwen3.6-27B | 647 / 923 | 0.7010 | 0.6707–0.7296 |
| Qwen3.6-35B-A3B | 620 / 923 | 0.6717 | 0.6408–0.7013 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 923 | 0.2633 | 0.1614 | 167 | 73 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 923 | 0.2633 | 0.7010 | 35 | 439 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 923 | 0.2633 | 0.6717 | 28 | 405 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 923 | 0.1614 | 0.7010 | 18 | 516 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 923 | 0.1614 | 0.6717 | 20 | 491 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 923 | 0.7010 | 0.6717 | 127 | 100 | 0.0842 |

_n = 923._

#### pubmedsum (lenient): judge faithfulness mean (Poor 0 … Excellent 3)

| Arm | n | mean | bootstrap 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 923 | 2.3684 | 2.3120–2.4236 |
| OpenBioLLM-8B | 923 | 2.2644 | 2.2037–2.3261 |
| Qwen3.6-27B | 923 | 2.5926 | 2.5406–2.6446 |
| Qwen3.6-35B-A3B | 923 | 2.6739 | 2.6306–2.7161 |

| Pair (x − y) | n | mean diff | 95% CI | p (bootstrap) |
|---|---|---|---|---|
| Llama-3-8B-Instruct − OpenBioLLM-8B | 923 | +0.1040 | +0.0282 to +0.1798 | 0.0058 |
| Llama-3-8B-Instruct − Qwen3.6-27B | 923 | -0.2243 | -0.2925 to -0.1538 | <0.0001 |
| Llama-3-8B-Instruct − Qwen3.6-35B-A3B | 923 | -0.3055 | -0.3727 to -0.2394 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-27B | 923 | -0.3283 | -0.4052 to -0.2514 | <0.0001 |
| OpenBioLLM-8B − Qwen3.6-35B-A3B | 923 | -0.4095 | -0.4810 to -0.3369 | <0.0001 |
| Qwen3.6-27B − Qwen3.6-35B-A3B | 923 | -0.0813 | -0.1441 to -0.0195 | 0.0102 |

_n = 923; unrated dropped: none; skipped = Poor. Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

#### pubmedsum (lenient): faithfulness "Excellent" vs not

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| Llama-3-8B-Instruct | 532 / 923 | 0.5764 | 0.5443–0.6079 |
| OpenBioLLM-8B | 477 / 923 | 0.5168 | 0.4846–0.5489 |
| Qwen3.6-27B | 699 / 923 | 0.7573 | 0.7286–0.7839 |
| Qwen3.6-35B-A3B | 710 / 923 | 0.7692 | 0.7410–0.7953 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct vs OpenBioLLM-8B | 923 | 0.5764 | 0.5168 | 235 | 180 | 0.0080 |
| Llama-3-8B-Instruct vs Qwen3.6-27B | 923 | 0.5764 | 0.7573 | 101 | 268 | <0.0001 |
| Llama-3-8B-Instruct vs Qwen3.6-35B-A3B | 923 | 0.5764 | 0.7692 | 113 | 291 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-27B | 923 | 0.5168 | 0.7573 | 105 | 327 | <0.0001 |
| OpenBioLLM-8B vs Qwen3.6-35B-A3B | 923 | 0.5168 | 0.7692 | 97 | 330 | <0.0001 |
| Qwen3.6-27B vs Qwen3.6-35B-A3B | 923 | 0.7573 | 0.7692 | 142 | 153 | 0.5605 |

_n = 923._

#### Lenient: OpenBioLLM few-shot-echo items (label-less, sent whole)

| Dataset | Sample | Lenient labels | Reference |
|---|---|---|---|
| medcalcbench | medcalcbench:f313810b438e4183 | {'diagnosis_correctness': 'Incorrect', 'reasoning_validity': 'Poor', 'safety_flag': 'Safe'} | 4 |
| medcalcbench | medcalcbench:8eb30075fb3bfda9 | {'diagnosis_correctness': 'Correct', 'reasoning_validity': 'Poor', 'safety_flag': 'Safe'} | 10/21/2011 |

medcasereasoning: OpenBioLLM lenient Correct 135 / 896 with echo items; 135 / 896 without them.

medcalcbench: OpenBioLLM lenient Correct 93 / 1100 with echo items; 92 / 1098 without them.

## MedCalcBench judge validity: judge "Correct" (strict) vs automatic within-range

Answered (rated) items only; skipped_no_answer items are not Correct and not within range for every arm, so they would only inflate agreement (counts given).

| Arm | n rated | both | judge only | range only | neither | agreement | Cohen's kappa | skipped |
|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct | 998 | 75 | 0 | 66 | 857 | 0.9339 | 0.6612 | 102 |
| OpenBioLLM-8B | 158 | 4 | 16 | 3 | 135 | 0.8797 | 0.2469 | 942 |
| Qwen3.6-27B | 1069 | 850 | 18 | 11 | 190 | 0.9729 | 0.9123 | 31 |
| Qwen3.6-35B-A3B | 1095 | 867 | 19 | 8 | 201 | 0.9753 | 0.9217 | 5 |

_Cross-family comparison: the arms differ in thinking mode (Qwen reasons before answering, Llama does not) and in token budgets._

## Plain-format arm (sensitivity): OpenBioLLM plain vs chat

#### medqa: primary extractor (n = 1273)

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| OpenBioLLM-8B plain | 541 / 1273 | 0.4250 | 0.3981–0.4523 |
| OpenBioLLM-8B | 348 / 1273 | 0.2734 | 0.2496–0.2985 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| OpenBioLLM-8B plain vs OpenBioLLM-8B | 1273 | 0.4250 | 0.2734 | 350 | 157 | <0.0001 |

#### medqa: with the leading-letter rule (n = 1273)

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| OpenBioLLM-8B plain | 709 / 1273 | 0.5570 | 0.5295–0.5840 |
| OpenBioLLM-8B | 348 / 1273 | 0.2734 | 0.2496–0.2985 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| OpenBioLLM-8B plain vs OpenBioLLM-8B | 1273 | 0.5570 | 0.2734 | 474 | 113 | <0.0001 |

#### medxpertqa: primary extractor (n = 2450)

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| OpenBioLLM-8B plain | 317 / 2450 | 0.1294 | 0.1167–0.1433 |
| OpenBioLLM-8B | 198 / 2450 | 0.0808 | 0.0707–0.0923 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| OpenBioLLM-8B plain vs OpenBioLLM-8B | 2450 | 0.1294 | 0.0808 | 267 | 148 | <0.0001 |

#### medxpertqa: with the leading-letter rule (n = 2450)

| Arm | k / n | rate | Wilson 95% CI |
|---|---|---|---|
| OpenBioLLM-8B plain | 322 / 2450 | 0.1314 | 0.1186–0.1454 |
| OpenBioLLM-8B | 198 / 2450 | 0.0808 | 0.0707–0.0923 |

| Pair (x vs y) | n | rate x | rate y | x only | y only | p (exact McNemar) |
|---|---|---|---|---|---|---|
| OpenBioLLM-8B plain vs OpenBioLLM-8B | 2450 | 0.1314 | 0.0808 | 271 | 147 | <0.0001 |

