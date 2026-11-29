# Results: runs/N0/gemma

- answers: 1095, judged: 1095 (judge qwen3-next-80b-a3b-instruct, aebea71088b8)
- test set sha256: e085d165b541068da649ad882324027141794fcf404636646c81d08db73c0f7d, git: c09b4926887647925e30c9775fc6317098959f21
- values: mean; [95% bootstrap CI over questions]; scores 1-5, rates 0-1

### Overall

| variant | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| N0 | 1095 | 2.69 [2.58, 2.81] | – | 3.71 | – | 0.00 [0.00, 0.00] | 0.03 [0.01, 0.04] | 0.00 | 287 | 10.78 |

### By setting

| model | effort | tech | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | high | auto | 365 | 2.86 [2.72, 2.99] | – | 4.35 | – | 0.00 [0.00, 0.00] | 0.04 [0.02, 0.07] | 0.00 | 578 | 21.86 |
| low | low | auto | 365 | 2.39 [2.28, 2.51] | – | 1.85 | – | 0.00 [0.00, 0.00] | 0.01 [0.00, 0.03] | 0.00 | 53.79 | 1.82 |
| low | mid | auto | 365 | 2.82 [2.68, 2.97] | – | 3.00 | – | 0.00 [0.00, 0.00] | 0.02 [0.01, 0.04] | 0.00 | 229 | 8.66 |

### By domain

| domain | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| - | 48 | 3.25 [2.33, 4.17] | – | 1.67 | – | – | – | – | 265 | 10.85 |
| cases | 108 | 3.19 [2.76, 3.63] | – | 5.00 | – | 0.00 [0.00, 0.00] | 0.18 [0.08, 0.30] | 0.00 | 281 | 10.43 |
| children_women | 120 | 2.70 [2.40, 2.97] | – | 3.62 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 285 | 10.62 |
| criminal | 153 | 3.05 [2.78, 3.30] | – | 4.26 | – | 0.00 [0.00, 0.00] | 0.04 [0.01, 0.08] | 0.00 | 303 | 11.22 |
| education | 93 | 2.16 [1.84, 2.46] | – | 2.73 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 254 | 9.71 |
| family | 114 | 2.79 [2.40, 3.18] | – | 4.04 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 300 | 11.26 |
| labour | 132 | 2.68 [2.36, 2.98] | – | 3.64 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 278 | 10.51 |
| land | 105 | 2.33 [2.01, 2.66] | – | 3.10 | – | 0.00 [0.00, 0.00] | 0.01 [0.00, 0.03] | 0.00 | 285 | 10.63 |
| tax | 111 | 2.35 [2.03, 2.68] | – | 3.34 | – | 0.00 [0.00, 0.00] | 0.01 [0.00, 0.03] | 0.00 | 305 | 11.26 |
| uncategorized | 111 | 2.48 [2.17, 2.80] | – | 3.64 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 | 292 | 11.09 |

### By language

| lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| bn | 540 | 2.49 [2.33, 2.65] | – | 3.79 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.01] | 0.00 | 263 | 10.75 |
| en | 555 | 2.88 [2.72, 3.05] | – | 3.64 | – | 0.00 [0.00, 0.00] | 0.05 [0.02, 0.08] | 0.00 | 311 | 10.82 |

### By question type

| type | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| case_law | 18 | 2.22 [1.33, 3.33] | – | 5.00 | – | 0.00 [0.00, 0.00] | 0.06 [0.00, 0.17] | 0.00 | 264 | 9.82 |
| colloquial | 30 | 2.60 [2.13, 2.93] | – | 3.82 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | – | 257 | 10.39 |
| follow_up | 30 | 3.07 [2.27, 4.00] | – | 4.57 | – | 0.00 [0.00, 0.00] | 0.13 [0.00, 0.27] | 0.00 | 217 | 8.51 |
| general | 24 | 5.00 [5.00, 5.00] | – | 1.67 | – | – | – | – | 220 | 9.66 |
| generated | 915 | 2.65 [2.53, 2.78] | – | 3.70 | – | 0.00 [0.00, 0.00] | 0.02 [0.01, 0.04] | 0.00 | 293 | 10.90 |
| multi_section | 24 | 2.75 [1.92, 3.58] | – | 3.83 | – | 0.00 [0.00, 0.00] | 0.04 [0.00, 0.12] | 0.00 | 324 | 12.44 |
| out_of_scope | 24 | 1.50 [1.17, 2.00] | – | – | – | – | – | – | 310 | 12.04 |
| typo | 30 | 2.87 [2.27, 3.53] | – | 3.60 | – | 0.00 [0.00, 0.00] | 0.07 [0.00, 0.17] | 0.00 | 244 | 9.09 |

### By file format (file questions only; '-' = no file)

| format | lang | n | judge_correctness | judge_faithfulness | judge_technicality_fit | route_ok | ctx_hit_group | cite_recall | cite_precision | words | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| - | bn | 540 | 2.49 [2.33, 2.65] | – | 3.79 | – | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.01] | 0.00 | 263 | 10.75 |
| - | en | 555 | 2.88 [2.72, 3.05] | – | 3.64 | – | 0.00 [0.00, 0.00] | 0.05 [0.02, 0.08] | 0.00 | 311 | 10.82 |

### Routing (expected vs actual)

| expected_route | route | n | judge_correctness |
|---|---|---|---|
| general | general | 24 | 5.00 [5.00, 5.00] |
| law | general | 1047 | 2.66 [2.54, 2.77] |
| unsupported | general | 24 | 1.50 [1.17, 2.00] |
