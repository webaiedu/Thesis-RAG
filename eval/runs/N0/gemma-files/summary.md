# Results: runs/N0/gemma-files

- answers: 228, judged: 228 (judge qwen3-next-80b-a3b-instruct, aebea71088b8)
- test set sha256: 1e608e56e8816d8038f6c4b8fbd3a392d7f20b5e770feb1efb50f90b8ee86f53, git: c09b4926887647925e30c9775fc6317098959f21
- values: mean; [95% bootstrap CI over questions]; scores 1-5, rates 0-1

### Overall

| variant | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| N0 | 228 | 2.51 [2.26, 2.76] | 2.89 [2.56, 3.19] | 4.00 | – | 0.00 [0.00, 0.00] | 0.05 [0.01, 0.11] | 0.00 | 242 | 10.59 |

### By setting

| model | effort | tech | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | high | auto | 76 | 2.89 [2.61, 3.18] | 2.51 [2.18, 2.86] | 4.38 | – | 0.00 [0.00, 0.00] | 0.06 [0.01, 0.11] | 0.00 | 490 | 19.28 |
| low | low | auto | 76 | 2.18 [1.87, 2.50] | 3.17 [2.72, 3.59] | – | – | 0.00 [0.00, 0.00] | 0.04 [0.00, 0.10] | 0.00 | 58.63 | 4.13 |
| low | mid | auto | 76 | 2.45 [2.13, 2.74] | 2.97 [2.61, 3.38] | 3.17 | – | 0.00 [0.00, 0.00] | 0.06 [0.01, 0.11] | 0.00 | 178 | 8.35 |

### By domain

| domain | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| - | 12 | 4.17 [2.50, 5.00] | 3.83 [2.00, 5.00] | 4.00 | – | – | – | – | 110 | 5.00 |
| children_women | 18 | 1.67 [1.44, 2.00] | 4.00 [3.44, 4.56] | – | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 219 | 10.06 |
| criminal | 18 | 3.22 [3.00, 3.44] | 1.94 [1.22, 2.72] | 3.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 285 | 11.12 |
| family | 36 | 2.28 [1.94, 2.61] | 1.69 [1.36, 2.03] | 5.00 | – | 0.00 [0.00, 0.00] | 0.31 [0.08, 0.58] | 0.00 | 273 | 11.89 |
| labour | 54 | 2.74 [2.48, 3.00] | 2.59 [2.13, 3.06] | 4.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 280 | 11.88 |
| land | 18 | 3.00 [1.67, 4.33] | 4.56 [4.11, 5.00] | 4.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 177 | 9.38 |
| tax | 36 | 2.61 [1.78, 3.44] | 4.17 [3.64, 4.67] | 4.67 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 228 | 9.89 |
| uncategorized | 36 | 1.56 [1.22, 1.83] | 2.00 [1.44, 2.58] | – | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 235 | 10.51 |

### By language

| lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| bn | 114 | 2.18 [1.82, 2.58] | 2.86 [2.41, 3.32] | 4.44 | – | 0.00 [0.00, 0.00] | 0.10 [0.02, 0.21] | 0.00 | 238 | 11.19 |
| en | 114 | 2.84 [2.53, 3.21] | 2.91 [2.42, 3.39] | 3.60 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 246 | 9.98 |

### By question type

| type | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| file | 216 | 2.42 [2.18, 2.68] | 2.83 [2.50, 3.17] | 4.00 | – | 0.00 [0.00, 0.00] | 0.05 [0.01, 0.11] | 0.00 | 250 | 10.90 |
| file_general | 12 | 4.17 [2.50, 5.00] | 3.83 [2.00, 5.00] | 4.00 | – | – | – | – | 110 | 5.00 |

### By file format (file questions only; '-' = no file)

| format | lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| photo | bn | 39 | 2.13 [1.51, 2.85] | 2.95 [2.18, 3.69] | 4.50 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.42] | 0.00 | 231 | 11.00 |
| photo | en | 36 | 2.72 [2.28, 3.17] | 2.69 [1.81, 3.56] | 4.20 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 266 | 10.64 |
| scan | bn | 39 | 2.33 [1.72, 3.05] | 2.74 [2.05, 3.49] | 5.00 | – | 0.00 [0.00, 0.00] | 0.14 [0.00, 0.36] | 0.00 | 236 | 11.01 |
| scan | en | 36 | 2.67 [2.06, 3.28] | 2.81 [2.11, 3.56] | 2.75 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 247 | 10.09 |
| text | bn | 36 | 2.06 [1.56, 2.72] | 2.89 [2.17, 3.61] | 4.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 247 | 11.61 |
| text | en | 42 | 3.10 [2.48, 3.76] | 3.19 [2.50, 3.95] | 4.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 229 | 9.32 |

### Routing (expected vs actual)

| expected_route | route | n | judge_correctness |
|---|---|---|---|
| general | general | 12 | 4.17 [2.50, 5.00] |
| law | general | 216 | 2.42 [2.18, 2.68] |
