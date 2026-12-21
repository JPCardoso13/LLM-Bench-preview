### a. Truncated responses (finish_reason=length)

| Model | Dataset | Run | n | budget | truncated | inside reasoning | after </think> |
|---|---|---|---|---|---|---|---|
| Qwen3.6-27B | medqa | 175452 | 1273 | 3072 | 29 | 29 | 0 |
| Qwen3.6-27B | medxpertqa | 175452 | 2450 | 3072 | 182 | 181 | 1 |
| Qwen3.6-27B | medcasereasoning | 175452_oecr_src | 897 | 8192 | 107 | 105 | 2 |
| Qwen3.6-27B | medcalcbench | 175452_oecr_src | 1100 | 8192 | 31 | 31 | 0 |
| Qwen3.6-27B | multiclinsum | 175452_oecr_src | 1000 | 3072 | 155 | 73 | 82 |
| Qwen3.6-27B | pubmedsum | 175452_oecr_src | 985 | 3072 | 93 | 41 | 52 |
| Qwen3.6-35B-A3B | medqa | 175575 | 1273 | 3072 | 23 | 23 | 0 |
| Qwen3.6-35B-A3B | medxpertqa | 175575 | 2450 | 3072 | 118 | 117 | 1 |
| Qwen3.6-35B-A3B | medcasereasoning | 175592 | 897 | 8192 | 11 | 11 | 0 |
| Qwen3.6-35B-A3B | medcalcbench | 175592 | 1100 | 8192 | 6 | 5 | 1 |
| Qwen3.6-35B-A3B | multiclinsum | 175620 | 1000 | 3072 | 8 | 3 | 5 |
| Qwen3.6-35B-A3B | pubmedsum | 175620 | 985 | 3072 | 10 | 3 | 7 |

### b. Repetition loops in reasoning-truncated responses

| Model | Dataset | reasoning-truncated | loop (cycle) | loop (zlib<0.20) | loop (either) | no loop | zlib ratio of non-truncated tails: median (p5) |
|---|---|---|---|---|---|---|---|
| Qwen3.6-27B | medqa | 29 | 0 | 0 | 0 | 29 | 0.478 (0.430) |
| Qwen3.6-27B | medxpertqa | 181 | 0 | 0 | 0 | 181 | 0.483 (0.426) |
| Qwen3.6-27B | medcasereasoning | 105 | 5 | 12 | 12 | 93 | 0.434 (0.343) |
| Qwen3.6-27B | medcalcbench | 31 | 4 | 6 | 7 | 24 | 0.403 (0.313) |
| Qwen3.6-27B | multiclinsum | 73 | 0 | 0 | 0 | 73 | 0.449 (0.335) |
| Qwen3.6-27B | pubmedsum | 41 | 0 | 0 | 0 | 41 | 0.504 (0.392) |
| Qwen3.6-35B-A3B | medqa | 23 | 0 | 0 | 0 | 23 | 0.476 (0.429) |
| Qwen3.6-35B-A3B | medxpertqa | 117 | 1 | 2 | 2 | 115 | 0.475 (0.416) |
| Qwen3.6-35B-A3B | medcasereasoning | 11 | 0 | 4 | 4 | 7 | 0.453 (0.345) |
| Qwen3.6-35B-A3B | medcalcbench | 5 | 0 | 2 | 2 | 3 | 0.410 (0.343) |
| Qwen3.6-35B-A3B | multiclinsum | 3 | 0 | 0 | 0 | 3 | 0.416 (0.328) |
| Qwen3.6-35B-A3B | pubmedsum | 3 | 0 | 0 | 0 | 3 | 0.500 (0.369) |

Examples (10 per group where available, last 300 characters): truncation_loop_examples.csv

### c. Overlap between the two Qwen models; accuracy

| Dataset | 27B truncated | 35B truncated | both | Jaccard | 27B acc on its non-truncated items | 27B acc overall | 35B acc on 27B-truncated items | 35B acc overall |
|---|---|---|---|---|---|---|---|---|
| medqa | 29 | 23 | 12 | 0.3000 | 0.9381 | 0.9167 | 0.4483 | 0.9167 |
| medxpertqa | 182 | 118 | 40 | 0.1538 | 0.4361 | 0.4037 | 0.1978 | 0.3841 |
| medcasereasoning | 107 | 11 | 3 | 0.0261 | - | - | - | - |
| medcalcbench | 31 | 6 | 0 | 0.0000 | - | - | - | - |
| multiclinsum | 155 | 8 | 3 | 0.0187 | - | - | - | - |
| pubmedsum | 93 | 10 | 2 | 0.0198 | - | - | - | - |

### d. Completion tokens of non-truncated responses (reasoning + answer)

| Model | Dataset | budget | non-truncated n | completion tokens median | p90 | p99 | max | p99 / budget |
|---|---|---|---|---|---|---|---|---|
| Qwen3.6-27B | medqa | 3072 | 1244 | 795.0 | 1426 | 2488 | 3064 | 0.8099 |
| Qwen3.6-27B | medxpertqa | 3072 | 2268 | 1,488.0 | 2354 | 2968 | 3069 | 0.9661 |
| Qwen3.6-27B | medcasereasoning | 8192 | 790 | 3,214.0 | 5634 | 7592 | 7951 | 0.9268 |
| Qwen3.6-27B | medcalcbench | 8192 | 1069 | 2886 | 4850 | 7117 | 7890 | 0.8688 |
| Qwen3.6-27B | multiclinsum | 3072 | 845 | 2393 | 2869 | 3048 | 3072 | 0.9922 |
| Qwen3.6-27B | pubmedsum | 3072 | 892 | 2,366.0 | 2803 | 3052 | 3070 | 0.9935 |
| Qwen3.6-35B-A3B | medqa | 3072 | 1250 | 732.0 | 1354 | 2485 | 3062 | 0.8089 |
| Qwen3.6-35B-A3B | medxpertqa | 3072 | 2332 | 1,247.0 | 2112 | 2854 | 3065 | 0.9290 |
| Qwen3.6-35B-A3B | medcasereasoning | 8192 | 886 | 3,041.0 | 4377 | 6185 | 7774 | 0.7550 |
| Qwen3.6-35B-A3B | medcalcbench | 8192 | 1094 | 2,813.5 | 4359 | 6447 | 7885 | 0.7870 |
| Qwen3.6-35B-A3B | multiclinsum | 3072 | 992 | 1,978.0 | 2425 | 2877 | 3049 | 0.9365 |
| Qwen3.6-35B-A3B | pubmedsum | 3072 | 975 | 2046 | 2466 | 2882 | 3051 | 0.9382 |

