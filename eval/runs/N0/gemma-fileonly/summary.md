# Results: runs/N0/gemma-fileonly

- answers: 108, judged: 108 (judge qwen3-next-80b-a3b-instruct, aebea71088b8)
- test set sha256: 278306f1bb3e4050bbea98522b2230d7079d84b0c4e1a3272c1254662567b83d, git: 764de4c0fb476099e5b5ea2b15406bffde59042c
- values: mean; [95% bootstrap CI over questions]; scores 1-5, rates 0-1

### Overall

| variant | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| N0 | 108 | 2.87 [2.70, 3.04] | 3.19 [2.81, 3.56] | 2.30 | – | 0.00 [0.00, 0.00] | 0.03 [0.00, 0.07] | 0.00 | 280 | 11.32 |

### By setting

| model | effort | tech | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | high | auto | 36 | 3.06 [2.83, 3.28] | 2.56 [2.03, 3.11] | 2.88 | – | 0.00 [0.00, 0.00] | 0.06 [0.00, 0.14] | 0.00 | 468 | 17.91 |
| low | low | auto | 36 | 2.78 [2.44, 3.06] | 3.67 [3.14, 4.14] | 1.71 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 119 | 5.49 |
| low | mid | auto | 36 | 2.78 [2.50, 2.94] | 3.36 [2.81, 3.89] | 2.20 | – | 0.00 [0.00, 0.00] | 0.03 [0.00, 0.08] | 0.00 | 253 | 10.56 |

### By domain

| domain | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| children_women | 9 | 3.00 [3.00, 3.00] | 1.56 [1.00, 2.33] | – | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 250 | 9.87 |
| criminal | 18 | 3.00 [3.00, 3.00] | 4.56 [4.28, 4.83] | 2.89 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 296 | 11.86 |
| family | 18 | 3.22 [2.78, 3.56] | 3.00 [2.33, 3.78] | – | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 253 | 10.02 |
| labour | 18 | 2.78 [2.56, 3.00] | 3.11 [2.44, 3.67] | 1.50 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 296 | 11.50 |
| land | 18 | 2.33 [1.67, 2.89] | 2.94 [2.06, 3.83] | 2.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 316 | 13.46 |
| tax | 18 | 2.89 [2.44, 3.33] | 3.72 [2.89, 4.56] | – | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 254 | 9.99 |
| uncategorized | 9 | 3.00 [3.00, 3.00] | 2.11 [1.33, 2.67] | – | – | 0.00 [0.00, 0.00] | 0.33 [0.00, 0.67] | 0.00 | 283 | 12.32 |

### By language

| lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| bn | 54 | 2.74 [2.41, 3.04] | 2.50 [2.07, 2.94] | 2.43 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 280 | 11.47 |
| en | 54 | 3.00 [2.85, 3.15] | 3.89 [3.39, 4.35] | 2.00 | – | 0.00 [0.00, 0.00] | 0.06 [0.00, 0.15] | 0.00 | 280 | 11.17 |

### By question type

| type | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| file_only | 108 | 2.87 [2.70, 3.04] | 3.19 [2.81, 3.56] | 2.30 | – | 0.00 [0.00, 0.00] | 0.03 [0.00, 0.07] | 0.00 | 280 | 11.32 |

### By file format (file questions only; '-' = no file)

| format | lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| photo | bn | 18 | 2.56 [1.89, 3.11] | 2.28 [1.61, 3.22] | 2.75 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 297 | 12.32 |
| photo | en | 18 | 3.11 [3.00, 3.33] | 4.17 [3.50, 4.67] | 2.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 280 | 11.39 |
| scan | bn | 18 | 2.89 [2.56, 3.22] | 2.39 [1.72, 3.17] | 2.17 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 272 | 11.03 |
| scan | en | 18 | 3.11 [3.00, 3.33] | 3.78 [3.11, 4.44] | 2.00 | – | 0.00 [0.00, 0.00] | 0.11 [0.00, 0.33] | 0.00 | 290 | 11.46 |
| text | bn | 18 | 2.78 [2.33, 3.22] | 2.83 [2.11, 3.67] | 2.50 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 272 | 11.05 |
| text | en | 18 | 2.78 [2.56, 3.00] | 3.72 [2.72, 4.56] | 2.00 | – | 0.00 [0.00, 0.00] | 0.06 [0.00, 0.17] | 0.00 | 269 | 10.67 |

### Routing (expected vs actual)

| expected_route | route | n | judge_correctness |
|---|---|---|---|
| law | general | 108 | 2.87 [2.70, 3.04] |
