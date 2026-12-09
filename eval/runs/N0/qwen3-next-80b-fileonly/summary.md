# Results: runs/N0/qwen3-next-80b-fileonly

- answers: 108, judged: 108 (judge qwen3-next-80b-a3b-instruct, aebea71088b8)
- test set sha256: 278306f1bb3e4050bbea98522b2230d7079d84b0c4e1a3272c1254662567b83d, git: c5a72dd5d6044c54698e471e8f02acdefaab3f41
- values: mean; [95% bootstrap CI over questions]; scores 1-5, rates 0-1

### Overall

| variant | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| N0 | 108 | 3.18 [2.82, 3.50] | 2.30 [1.85, 2.76] | 4.87 | – | 0.00 [0.00, 0.00] | 0.18 [0.07, 0.29] | 0.00 | 379 | 26.97 |

### By setting

| model | effort | tech | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| high | high | auto | 36 | 2.86 [2.42, 3.33] | 2.14 [1.64, 2.67] | 5.00 | – | 0.00 [0.00, 0.00] | 0.11 [0.03, 0.22] | 0.00 | 677 | 45.09 |
| high | low | auto | 36 | 3.44 [3.06, 3.78] | 2.33 [1.83, 2.89] | 4.40 | – | 0.00 [0.00, 0.00] | 0.22 [0.11, 0.36] | 0.00 | 142 | 12.57 |
| high | mid | auto | 36 | 3.22 [2.78, 3.61] | 2.42 [1.97, 2.92] | 5.00 | – | 0.00 [0.00, 0.00] | 0.19 [0.08, 0.33] | 0.00 | 317 | 23.24 |

### By domain

| domain | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| children_women | 9 | 3.00 [1.67, 3.67] | 1.67 [1.00, 2.00] | – | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 350 | 25.96 |
| criminal | 18 | 4.22 [3.56, 4.78] | 4.28 [3.50, 4.89] | 5.00 | – | 0.00 [0.00, 0.00] | 0.61 [0.28, 0.89] | 0.00 | 339 | 21.99 |
| family | 18 | 4.11 [3.67, 4.56] | 2.94 [1.72, 4.22] | 5.00 | – | 0.00 [0.00, 0.00] | 0.11 [0.00, 0.22] | 0.00 | 388 | 27.99 |
| labour | 18 | 2.61 [2.22, 3.11] | 1.78 [1.22, 2.67] | 5.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 392 | 27.87 |
| land | 18 | 2.33 [2.00, 2.67] | 1.22 [1.06, 1.44] | 4.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 426 | 31.64 |
| tax | 18 | 2.89 [2.11, 3.67] | 1.61 [1.17, 2.11] | – | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 371 | 25.90 |
| uncategorized | 9 | 2.78 [2.33, 3.67] | 2.22 [1.67, 2.67] | 5.00 | – | 0.00 [0.00, 0.00] | 0.67 [0.33, 1.00] | 0.00 | 361 | 26.86 |

### By language

| lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| bn | 54 | 3.19 [2.70, 3.74] | 1.89 [1.30, 2.61] | 5.00 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.33] | 0.00 | 371 | 27.24 |
| en | 54 | 3.17 [2.74, 3.57] | 2.70 [2.20, 3.20] | 4.79 | – | 0.00 [0.00, 0.00] | 0.19 [0.07, 0.33] | 0.00 | 387 | 26.70 |

### By question type

| type | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| file_only | 108 | 3.18 [2.82, 3.50] | 2.30 [1.85, 2.76] | 4.87 | – | 0.00 [0.00, 0.00] | 0.18 [0.07, 0.29] | 0.00 | 379 | 26.97 |

### By file format (file questions only; '-' = no file)

| format | lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| photo | bn | 18 | 3.11 [2.11, 4.11] | 1.89 [1.00, 3.22] | 5.00 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.50] | 0.00 | 402 | 29.61 |
| photo | en | 18 | 3.11 [2.33, 3.78] | 2.50 [1.78, 3.28] | 4.70 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.50] | 0.00 | 400 | 28.66 |
| scan | bn | 18 | 3.11 [2.22, 4.11] | 1.83 [1.00, 3.17] | 5.00 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.50] | 0.00 | 359 | 25.81 |
| scan | en | 18 | 3.11 [2.56, 3.78] | 2.83 [2.00, 3.61] | 5.00 | – | 0.00 [0.00, 0.00] | 0.22 [0.06, 0.39] | 0.00 | 379 | 25.37 |
| text | bn | 18 | 3.33 [2.67, 4.11] | 1.94 [1.11, 3.28] | 5.00 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.50] | 0.00 | 351 | 26.29 |
| text | en | 18 | 3.28 [2.44, 4.11] | 2.78 [1.78, 3.94] | 4.62 | – | 0.00 [0.00, 0.00] | 0.17 [0.06, 0.28] | 0.00 | 381 | 26.07 |

### Routing (expected vs actual)

| expected_route | route | n | judge_correctness |
|---|---|---|---|
| law | general | 108 | 3.18 [2.82, 3.50] |
