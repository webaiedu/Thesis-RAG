# Results: runs/N0/qwen3-next-80b-banglish

- answers: 108, judged: 108 (judge qwen3-next-80b-a3b-instruct, aebea71088b8)
- test set sha256: c456f2de06436d2ff05949ce27f075ee3f06a6e4c49a6113988fe9830c7daacd, git: c5a72dd5d6044c54698e471e8f02acdefaab3f41
- values: mean; [95% bootstrap CI over questions]; scores 1-5, rates 0-1

### Overall

| variant | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| N0 | 108 | 2.70 [2.28, 3.19] | – | 4.35 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 228 | 56.92 |

### By setting

| model | effort | tech | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| high | high | auto | 36 | 3.00 [2.56, 3.50] | – | 4.47 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 424 | 104 |
| high | low | auto | 36 | 2.28 [1.83, 2.78] | – | 3.50 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 60.92 | 17.36 |
| high | mid | auto | 36 | 2.83 [2.28, 3.44] | – | 4.45 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 198 | 49.66 |

### By domain

| domain | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| cases | 12 | 3.00 [1.67, 4.33] | – | 5.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 227 | 56.58 |
| children_women | 12 | 3.00 [2.00, 4.33] | – | 4.80 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 191 | 45.74 |
| criminal | 12 | 2.33 [1.33, 3.67] | – | 5.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 215 | 52.25 |
| education | 12 | 1.17 [1.00, 1.50] | – | – | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 192 | 52.91 |
| family | 12 | 3.17 [2.00, 4.33] | – | 4.75 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 265 | 63.49 |
| labour | 12 | 2.50 [1.33, 3.67] | – | 3.67 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 248 | 63.03 |
| land | 12 | 3.17 [1.67, 4.67] | – | 4.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 232 | 60.18 |
| tax | 12 | 3.33 [2.00, 4.67] | – | 4.20 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 251 | 60.02 |
| uncategorized | 12 | 2.67 [1.50, 3.83] | – | 3.83 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 228 | 58.09 |

### By language

| lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| banglish | 108 | 2.70 [2.28, 3.19] | – | 4.35 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 228 | 56.92 |

### By question type

| type | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| banglish | 108 | 2.70 [2.28, 3.19] | – | 4.35 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 228 | 56.92 |

### By file format (file questions only; '-' = no file)

| format | lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| - | banglish | 108 | 2.70 [2.28, 3.19] | – | 4.35 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 228 | 56.92 |

### Routing (expected vs actual)

| expected_route | route | n | judge_correctness |
|---|---|---|---|
| law | general | 108 | 2.70 [2.28, 3.19] |
