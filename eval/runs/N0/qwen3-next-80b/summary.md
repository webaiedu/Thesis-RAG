# Results: runs/N0/qwen3-next-80b

- answers: 1095, judged: 1095 (judge qwen3-next-80b-a3b-instruct, aebea71088b8)
- test set sha256: e085d165b541068da649ad882324027141794fcf404636646c81d08db73c0f7d, git: c09b4926887647925e30c9775fc6317098959f21
- values: mean; [95% bootstrap CI over questions]; scores 1-5, rates 0-1

### Overall

| variant | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| N0 | 1095 | 3.00 [2.86, 3.15] | 1.00 | 4.71 | – | 0.00 [0.00, 0.00] | 0.08 [0.06, 0.10] | 0.00 | 210 | 29.13 |

### By setting

| model | effort | tech | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| high | high | auto | 365 | 3.14 [2.97, 3.31] | – | 4.91 | – | 0.00 [0.00, 0.00] | 0.13 [0.09, 0.16] | 0.00 | 406 | 55.54 |
| high | low | auto | 365 | 2.82 [2.67, 2.97] | – | 3.69 | – | 0.00 [0.00, 0.00] | 0.04 [0.02, 0.06] | 0.00 | 57.32 | 8.55 |
| high | mid | auto | 365 | 3.05 [2.89, 3.22] | 1.00 | 4.66 | – | 0.00 [0.00, 0.00] | 0.06 [0.04, 0.09] | 0.00 | 165 | 23.31 |

### By domain

| domain | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| - | 48 | 3.08 [2.08, 4.08] | – | 1.00 | – | – | – | – | 181 | 22.05 |
| cases | 108 | 3.54 [3.02, 4.00] | – | 4.96 | – | 0.00 [0.00, 0.00] | 0.31 [0.19, 0.44] | 0.00 | 217 | 28.06 |
| children_women | 120 | 2.98 [2.62, 3.32] | – | 4.88 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 209 | 29.56 |
| criminal | 153 | 3.39 [3.03, 3.73] | – | 4.90 | – | 0.00 [0.00, 0.00] | 0.16 [0.08, 0.25] | 0.00 | 225 | 30.16 |
| education | 93 | 1.99 [1.65, 2.40] | – | 4.40 | – | 0.00 [0.00, 0.00] | 0.01 [0.00, 0.03] | 0.00 | 172 | 23.08 |
| family | 114 | 3.33 [2.93, 3.74] | – | 4.91 | – | 0.00 [0.00, 0.00] | 0.04 [0.00, 0.09] | 0.00 | 227 | 31.50 |
| labour | 132 | 3.26 [2.85, 3.65] | – | 4.55 | – | 0.00 [0.00, 0.00] | 0.01 [0.00, 0.02] | 0.00 | 202 | 29.62 |
| land | 105 | 2.50 [2.07, 2.94] | – | 4.38 | – | 0.00 [0.00, 0.00] | 0.09 [0.04, 0.13] | 0.00 | 211 | 29.96 |
| tax | 111 | 2.84 [2.35, 3.32] | – | 4.67 | – | 0.00 [0.00, 0.00] | 0.03 [0.00, 0.07] | 0.00 | 219 | 29.61 |
| uncategorized | 111 | 2.80 [2.42, 3.20] | 1.00 | 4.83 | – | 0.00 [0.00, 0.00] | 0.02 [0.00, 0.05] | 0.00 | 203 | 32.16 |

### By language

| lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| bn | 540 | 2.70 [2.51, 2.88] | – | 4.69 | – | 0.00 [0.00, 0.00] | 0.04 [0.02, 0.05] | 0.00 | 197 | 46.21 |
| en | 555 | 3.30 [3.08, 3.52] | 1.00 | 4.73 | – | 0.00 [0.00, 0.00] | 0.11 [0.08, 0.16] | 0.00 | 221 | 12.52 |

### By question type

| type | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| case_law | 18 | 2.89 [1.78, 4.00] | – | 5.00 | – | 0.00 [0.00, 0.00] | 0.39 [0.06, 0.78] | 0.00 | 190 | 26.21 |
| colloquial | 30 | 2.53 [1.87, 3.20] | – | 4.56 | – | 0.00 [0.00, 0.00] | 0.17 [0.00, 0.33] | 0.00 | 182 | 45.15 |
| follow_up | 30 | 3.37 [2.37, 4.23] | – | 4.91 | – | 0.00 [0.00, 0.00] | 0.33 [0.17, 0.50] | 0.00 | 146 | 19.14 |
| general | 24 | 5.00 [5.00, 5.00] | – | 1.00 | – | – | – | – | 138 | 14.99 |
| generated | 915 | 2.97 [2.81, 3.12] | 1.00 | 4.73 | – | 0.00 [0.00, 0.00] | 0.05 [0.03, 0.07] | 0.00 | 215 | 29.48 |
| multi_section | 24 | 3.83 [3.00, 4.58] | – | 5.00 | – | 0.00 [0.00, 0.00] | 0.33 [0.17, 0.50] | 0.00 | 242 | 32.08 |
| out_of_scope | 24 | 1.17 [1.00, 1.50] | – | – | – | – | – | – | 225 | 29.12 |
| typo | 30 | 3.60 [2.73, 4.33] | – | 5.00 | – | 0.00 [0.00, 0.00] | 0.23 [0.03, 0.50] | 0.00 | 158 | 23.16 |

### By file format (file questions only; '-' = no file)

| format | lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| - | bn | 540 | 2.70 [2.51, 2.88] | – | 4.69 | – | 0.00 [0.00, 0.00] | 0.04 [0.02, 0.05] | 0.00 | 197 | 46.21 |
| - | en | 555 | 3.30 [3.08, 3.52] | 1.00 | 4.73 | – | 0.00 [0.00, 0.00] | 0.11 [0.08, 0.16] | 0.00 | 221 | 12.52 |

### Routing (expected vs actual)

| expected_route | route | n | judge_correctness |
|---|---|---|---|
| general | general | 24 | 5.00 [5.00, 5.00] |
| law | general | 1047 | 3.00 [2.86, 3.14] |
| unsupported | general | 24 | 1.17 [1.00, 1.50] |
