# Results: runs/N0/gemma-banglish

- answers: 108, judged: 108 (judge qwen3-next-80b-a3b-instruct, aebea71088b8)
- test set sha256: c456f2de06436d2ff05949ce27f075ee3f06a6e4c49a6113988fe9830c7daacd, git: 2eb4091ee9e82160aa7154e4959974217d0376d6
- values: mean; [95% bootstrap CI over questions]; scores 1-5, rates 0-1

### Overall

| variant | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| N0 | 108 | 2.39 [2.02, 2.74] | – | 3.62 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 269 | 10.62 |

### By setting

| model | effort | tech | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | high | auto | 36 | 2.72 [2.28, 3.17] | – | 4.13 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 525 | 20.89 |
| low | low | auto | 36 | 2.11 [1.78, 2.44] | – | 2.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 54.81 | 2.09 |
| low | mid | auto | 36 | 2.33 [1.89, 2.78] | – | 3.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 229 | 8.88 |

### By domain

| domain | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| cases | 12 | 3.17 [1.83, 4.33] | – | 5.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 275 | 10.73 |
| children_women | 12 | 2.17 [1.33, 2.83] | – | 5.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 244 | 9.27 |
| criminal | 12 | 2.50 [1.83, 3.33] | – | 3.60 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 275 | 10.60 |
| education | 12 | 1.33 [1.00, 1.67] | – | 2.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 260 | 10.55 |
| family | 12 | 2.50 [1.33, 3.67] | – | 4.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 282 | 11.18 |
| labour | 12 | 2.67 [1.33, 4.00] | – | 4.67 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 279 | 11.13 |
| land | 12 | 2.33 [1.50, 3.00] | – | 2.86 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 273 | 10.54 |
| tax | 12 | 2.67 [1.50, 3.50] | – | 3.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 288 | 11.29 |
| uncategorized | 12 | 2.17 [1.33, 3.00] | – | 3.40 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 250 | 10.29 |

### By language

| lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| banglish | 108 | 2.39 [2.02, 2.74] | – | 3.62 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 269 | 10.62 |

### By question type

| type | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| banglish | 108 | 2.39 [2.02, 2.74] | – | 3.62 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 269 | 10.62 |

### By file format (file questions only; '-' = no file)

| format | lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| - | banglish | 108 | 2.39 [2.02, 2.74] | – | 3.62 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 269 | 10.62 |

### Routing (expected vs actual)

| expected_route | route | n | judge_correctness |
|---|---|---|---|
| law | general | 108 | 2.39 [2.02, 2.74] |
