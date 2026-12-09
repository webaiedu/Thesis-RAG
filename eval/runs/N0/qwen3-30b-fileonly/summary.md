# Results: runs/N0/qwen3-30b-fileonly

- answers: 108, judged: 108 (judge qwen3-next-80b-a3b-instruct, aebea71088b8)
- test set sha256: 278306f1bb3e4050bbea98522b2230d7079d84b0c4e1a3272c1254662567b83d, git: 408bf4856abd4cb3841bb3b19de573b258d6a1da
- values: mean; [95% bootstrap CI over questions]; scores 1-5, rates 0-1

### Overall

| variant | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| N0 | 108 | 3.03 [2.78, 3.30] | 2.07 [1.72, 2.48] | 4.69 | – | 0.00 [0.00, 0.00] | 0.19 [0.07, 0.31] | 0.00 | 382 | 20.35 |

### By setting

| model | effort | tech | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mid | high | auto | 36 | 2.83 [2.39, 3.28] | 2.06 [1.67, 2.50] | 5.00 | – | 0.00 [0.00, 0.00] | 0.22 [0.08, 0.36] | 0.00 | 627 | 32.08 |
| mid | low | auto | 36 | 3.06 [2.83, 3.33] | 2.11 [1.69, 2.61] | 4.30 | – | 0.00 [0.00, 0.00] | 0.17 [0.06, 0.31] | 0.00 | 188 | 11.50 |
| mid | mid | auto | 36 | 3.19 [2.92, 3.50] | 2.06 [1.64, 2.53] | 4.62 | – | 0.00 [0.00, 0.00] | 0.17 [0.06, 0.31] | 0.00 | 331 | 17.47 |

### By domain

| domain | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| children_women | 9 | 2.33 [1.67, 3.00] | 1.00 [1.00, 1.00] | – | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 404 | 22.73 |
| criminal | 18 | 3.61 [3.22, 4.00] | 3.83 [3.22, 4.39] | 4.89 | – | 0.00 [0.00, 0.00] | 0.50 [0.17, 0.83] | 0.00 | 355 | 17.32 |
| family | 18 | 3.44 [2.67, 4.22] | 1.78 [1.11, 2.56] | 5.00 | – | 0.00 [0.00, 0.00] | 0.11 [0.00, 0.22] | 0.00 | 392 | 20.90 |
| labour | 18 | 2.89 [2.67, 3.00] | 1.39 [1.11, 1.72] | 5.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 362 | 19.74 |
| land | 18 | 2.22 [1.89, 2.56] | 1.50 [1.17, 1.83] | 3.25 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 415 | 23.07 |
| tax | 18 | 3.22 [2.67, 3.78] | 2.06 [1.39, 2.72] | 2.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 356 | 18.54 |
| uncategorized | 9 | 3.22 [3.00, 3.67] | 2.78 [1.33, 4.00] | 5.00 | – | 0.00 [0.00, 0.00] | 1.00 [1.00, 1.00] | 0.00 | 421 | 22.31 |

### By language

| lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| bn | 54 | 3.09 [2.70, 3.50] | 1.91 [1.37, 2.52] | 4.72 | – | 0.00 [0.00, 0.00] | 0.20 [0.04, 0.39] | 0.00 | 371 | 20.69 |
| en | 54 | 2.96 [2.63, 3.26] | 2.24 [1.76, 2.74] | 4.67 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.39] | 0.00 | 393 | 20.01 |

### By question type

| type | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| file_only | 108 | 3.03 [2.78, 3.30] | 2.07 [1.72, 2.48] | 4.69 | – | 0.00 [0.00, 0.00] | 0.19 [0.07, 0.31] | 0.00 | 382 | 20.35 |

### By file format (file questions only; '-' = no file)

| format | lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| photo | bn | 18 | 2.89 [2.22, 3.56] | 1.78 [1.06, 2.94] | 5.00 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.50] | 0.00 | 380 | 21.65 |
| photo | en | 18 | 3.11 [2.33, 3.67] | 2.39 [1.61, 3.11] | 4.38 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.50] | 0.00 | 403 | 20.95 |
| scan | bn | 18 | 3.17 [2.56, 3.78] | 1.83 [1.00, 3.06] | 4.60 | – | 0.00 [0.00, 0.00] | 0.22 [0.00, 0.56] | 0.00 | 378 | 20.88 |
| scan | en | 18 | 2.67 [2.11, 3.11] | 1.89 [1.17, 2.61] | 5.00 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.50] | 0.00 | 391 | 19.48 |
| text | bn | 18 | 3.22 [2.56, 4.00] | 2.11 [1.28, 2.94] | 4.57 | – | 0.00 [0.00, 0.00] | 0.22 [0.00, 0.56] | 0.00 | 355 | 19.53 |
| text | en | 18 | 3.11 [2.78, 3.44] | 2.44 [1.72, 3.33] | 4.78 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.50] | 0.00 | 385 | 19.61 |

### Routing (expected vs actual)

| expected_route | route | n | judge_correctness |
|---|---|---|---|
| law | general | 108 | 3.03 [2.78, 3.30] |
