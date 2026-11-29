# Results: runs/N0/qwen3-next-80b-files

- answers: 228, judged: 228 (judge qwen3-next-80b-a3b-instruct, aebea71088b8)
- test set sha256: 1e608e56e8816d8038f6c4b8fbd3a392d7f20b5e770feb1efb50f90b8ee86f53, git: b59f03ff6072c9d458de529e9b9e5e13d2c30da3
- values: mean; [95% bootstrap CI over questions]; scores 1-5, rates 0-1

### Overall

| variant | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| N0 | 228 | 3.07 [2.76, 3.40] | 2.31 [2.02, 2.63] | 4.82 | – | 0.00 [0.00, 0.00] | 0.21 [0.13, 0.28] | 0.00 | 213 | 30.02 |

### By setting

| model | effort | tech | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| high | high | auto | 76 | 3.21 [2.89, 3.55] | 2.18 [1.86, 2.53] | 5.00 | – | 0.00 [0.00, 0.00] | 0.32 [0.21, 0.43] | 0.00 | 410 | 54.79 |
| high | low | auto | 76 | 2.87 [2.55, 3.21] | 2.43 [2.07, 2.87] | 4.40 | – | 0.00 [0.00, 0.00] | 0.12 [0.06, 0.19] | 0.00 | 64.92 | 11.35 |
| high | mid | auto | 76 | 3.13 [2.76, 3.50] | 2.32 [1.93, 2.75] | 4.71 | – | 0.00 [0.00, 0.00] | 0.18 [0.10, 0.26] | 0.00 | 165 | 23.91 |

### By domain

| domain | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| - | 12 | 4.00 [2.00, 5.00] | 4.00 [2.00, 5.00] | – | – | – | – | – | 79.42 | 12.01 |
| children_women | 18 | 2.33 [1.89, 2.78] | 1.89 [1.22, 2.78] | 5.00 | – | 0.00 [0.00, 0.00] | 0.17 [0.06, 0.28] | 0.00 | 201 | 45.85 |
| criminal | 18 | 3.89 [3.33, 4.44] | 2.56 [1.44, 3.67] | 5.00 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.39] | 0.00 | 309 | 17.74 |
| family | 36 | 3.39 [2.83, 3.94] | 2.33 [1.64, 3.08] | 4.75 | – | 0.00 [0.00, 0.00] | 0.56 [0.33, 0.81] | 0.00 | 255 | 35.65 |
| labour | 54 | 3.70 [3.19, 4.15] | 1.96 [1.44, 2.56] | 5.00 | – | 0.00 [0.00, 0.00] | 0.19 [0.02, 0.35] | 0.00 | 244 | 27.66 |
| land | 18 | 3.56 [2.33, 4.67] | 3.00 [1.89, 4.00] | 4.75 | – | 0.00 [0.00, 0.00] | 0.17 [0.06, 0.28] | 0.00 | 135 | 34.38 |
| tax | 36 | 3.11 [2.28, 3.78] | 3.19 [2.42, 3.86] | 4.36 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 162 | 28.67 |
| uncategorized | 36 | 1.17 [1.00, 1.39] | 1.11 [1.00, 1.33] | – | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.36] | 0.00 | 219 | 31.32 |

### By language

| lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| bn | 114 | 2.81 [2.39, 3.26] | 2.25 [1.85, 2.69] | 4.58 | – | 0.00 [0.00, 0.00] | 0.27 [0.15, 0.40] | 0.00 | 188 | 45.10 |
| en | 114 | 3.33 [2.88, 3.79] | 2.37 [1.87, 2.88] | 4.95 | – | 0.00 [0.00, 0.00] | 0.15 [0.06, 0.24] | 0.00 | 238 | 14.93 |

### By question type

| type | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| file | 216 | 3.02 [2.71, 3.34] | 2.22 [1.93, 2.54] | 4.82 | – | 0.00 [0.00, 0.00] | 0.21 [0.13, 0.28] | 0.00 | 221 | 31.02 |
| file_general | 12 | 4.00 [2.00, 5.00] | 4.00 [2.00, 5.00] | – | – | – | – | – | 79.42 | 12.01 |

### By file format (file questions only; '-' = no file)

| format | lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| photo | bn | 39 | 2.28 [1.62, 3.05] | 2.15 [1.46, 2.90] | 4.50 | – | 0.00 [0.00, 0.00] | 0.31 [0.08, 0.56] | 0.00 | 192 | 47.18 |
| photo | en | 36 | 3.39 [2.61, 4.11] | 2.42 [1.53, 3.36] | 4.87 | – | 0.00 [0.00, 0.00] | 0.11 [0.00, 0.31] | 0.00 | 258 | 16.26 |
| scan | bn | 39 | 3.21 [2.59, 3.77] | 2.46 [1.74, 3.15] | 4.67 | – | 0.00 [0.00, 0.00] | 0.25 [0.08, 0.44] | 0.00 | 193 | 45.57 |
| scan | en | 36 | 3.28 [2.50, 4.06] | 2.22 [1.50, 3.03] | 5.00 | – | 0.00 [0.00, 0.00] | 0.14 [0.00, 0.33] | 0.00 | 244 | 15.43 |
| text | bn | 36 | 2.94 [2.22, 3.72] | 2.14 [1.39, 2.97] | 4.56 | – | 0.00 [0.00, 0.00] | 0.25 [0.06, 0.47] | 0.00 | 178 | 42.35 |
| text | en | 42 | 3.33 [2.62, 4.05] | 2.45 [1.67, 3.29] | 5.00 | – | 0.00 [0.00, 0.00] | 0.19 [0.06, 0.36] | 0.00 | 217 | 13.37 |

### Routing (expected vs actual)

| expected_route | route | n | judge_correctness |
|---|---|---|---|
| general | general | 12 | 4.00 [2.00, 5.00] |
| law | general | 216 | 3.02 [2.71, 3.34] |
