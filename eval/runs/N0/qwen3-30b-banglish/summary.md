# Results: runs/N0/qwen3-30b-banglish

- answers: 108, judged: 108 (judge qwen3-next-80b-a3b-instruct, aebea71088b8)
- test set sha256: c456f2de06436d2ff05949ce27f075ee3f06a6e4c49a6113988fe9830c7daacd, git: e7aad2628f9a296bf4995a8d5bc4be62f003cd05
- values: mean; [95% bootstrap CI over questions]; scores 1-5, rates 0-1

### Overall

| variant | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| N0 | 108 | 2.13 [1.80, 2.50] | – | 3.54 | – | 0.00 [0.00, 0.00] | 0.03 [0.00, 0.08] | 0.00 | 232 | 55.15 |

### By setting

| model | effort | tech | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mid | high | auto | 36 | 2.56 [2.06, 3.06] | – | 4.00 | – | 0.00 [0.00, 0.00] | 0.03 [0.00, 0.08] | 0.00 | 445 | 84.65 |
| mid | low | auto | 36 | 1.72 [1.33, 2.06] | – | 2.50 | – | 0.00 [0.00, 0.00] | 0.03 [0.00, 0.08] | 0.00 | 67.14 | 22.11 |
| mid | mid | auto | 36 | 2.11 [1.72, 2.56] | – | 3.00 | – | 0.00 [0.00, 0.00] | 0.03 [0.00, 0.08] | 0.00 | 184 | 58.68 |

### By domain

| domain | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| cases | 12 | 1.83 [1.33, 2.33] | – | – | – | 0.00 [0.00, 0.00] | 0.25 [0.00, 0.75] | 0.00 | 254 | 33.90 |
| children_women | 12 | 2.50 [1.33, 4.17] | – | 3.80 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 196 | 34.49 |
| criminal | 12 | 1.83 [1.00, 2.67] | – | 3.50 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 235 | 97.98 |
| education | 12 | 1.67 [1.00, 2.50] | – | – | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 186 | 74.89 |
| family | 12 | 2.00 [1.33, 2.67] | – | 4.00 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 254 | 66.71 |
| labour | 12 | 2.83 [1.67, 4.00] | – | 4.67 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 254 | 53.03 |
| land | 12 | 2.17 [1.33, 3.17] | – | 2.80 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 232 | 44.52 |
| tax | 12 | 2.17 [1.33, 3.00] | – | 2.50 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 258 | 51.40 |
| uncategorized | 12 | 2.17 [1.33, 3.17] | – | 3.50 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 218 | 39.40 |

### By language

| lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| banglish | 108 | 2.13 [1.80, 2.50] | – | 3.54 | – | 0.00 [0.00, 0.00] | 0.03 [0.00, 0.08] | 0.00 | 232 | 55.15 |

### By question type

| type | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| banglish | 108 | 2.13 [1.80, 2.50] | – | 3.54 | – | 0.00 [0.00, 0.00] | 0.03 [0.00, 0.08] | 0.00 | 232 | 55.15 |

### By file format (file questions only; '-' = no file)

| format | lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| - | banglish | 108 | 2.13 [1.80, 2.50] | – | 3.54 | – | 0.00 [0.00, 0.00] | 0.03 [0.00, 0.08] | 0.00 | 232 | 55.15 |

### Routing (expected vs actual)

| expected_route | route | n | judge_correctness |
|---|---|---|---|
| law | general | 108 | 2.13 [1.80, 2.50] |
