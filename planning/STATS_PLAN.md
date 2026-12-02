# Statistics plan: why the 80B is not fine-tuned (written 2 Dec 2026, BEFORE any comparison was run)

**Status:** plan only. The comparisons below are run **after the human scoring is finished** (user decision 1 Dec, confirmed 2 Dec). This file is written first so the test, the metric and the margin are fixed before anyone sees the numbers. Changes after that date are listed at the end, with the reason.

## 1. Why the 80B is not fine-tuned (the facts, independent of the statistics)
- **Compute:** PC B (the second DGX Spark) has been unusable since 1 Dec, so all training runs on PC A, in day sessions (~6.5 h). Measured: Gemma ~90 s/step → ~21–23 h; the 30B is estimated at ~45–65 h (to be measured). The 80B QLoRA's first step on the longest examples took > 4.5 min (1 Dec, stopped); a full 2-epoch run would take an estimated 1–2+ weeks of day sessions on top.
- **Decision (user, 2 Dec):** fine-tune Gemma 4 E4B and Qwen3 30B; the 80B stays a base model (and the judge).
- The statistics below **support** this decision; they are not its only reason. Thesis wording must say so.

## 2. Questions and tests
Unit of analysis = the **question** (the 9 or 3 settings of one question are averaged first; `eval/stats.py` does this). Same questions, paired.

| # | Comparison | When | Runs |
|---|---|---|---|
| H1 | base 80B vs base 30B | after human scoring | `B0/qwen3-30b` vs `B0/qwen3-next-80b` (law, n = 365) and `-files` (n = 76) |
| H2 | base 80B vs base Gemma | after human scoring | `B0/gemma` vs `B0/qwen3-next-80b` (+ `-files`) |
| H3 | fine-tuned 30B vs base 80B | after the after-runs | `E?/qwen3-30b-ft` vs `B0/qwen3-next-80b` |
| H4 | fine-tuned Gemma vs base 80B | after the after-runs | `E?/gemma-ft` vs `B0/qwen3-next-80b` |
| H5 | fine-tuned vs base, same model (the main fine-tuning result) | after the after-runs | `B0/<m>` vs `E?/<m>-ft` |

Command (no new code): `python3 eval/stats.py <run A> <run B> --name <name>` → paired t-test, Wilcoxon signed-rank (primary for the 1–5 ordinal scores), 95% bootstrap CI of the difference (10,000 resamples, seed 1), Cohen's d_z, Holm correction across metrics.

**Primary metric:** `judge_correctness` (1–5). Secondary: faithfulness, technicality fit, language ok, cite recall. Law set is primary; the file set is reported next to it.

## 3. Decision rule (fixed now)
- **Margin δ = 0.25 points** on the 1–5 correctness scale (*proposed; the user may change it before any run*).
- "The 80B is **not meaningfully better**" if the 95% CI of (80B − other) has its **upper end below +δ**. A non-significant p-value alone is **not** taken as "equal" (absence of evidence ≠ evidence of absence).
- "The 80B is **better**" if Holm-adjusted p < 0.05 **and** the CI lies above 0. Then the thesis says so openly: the 80B was skipped for compute reasons, and its advantage is reported with the CI.
- H3/H4: "the fine-tuned model **reaches** the base 80B" if the CI of (80B − fine-tuned) has its upper end below +δ.

## 4. Checks against bias
- The 80B is also the judge (self-preference risk). Every result is repeated on the **human-rated subset** with the **human** scores and the **Claude** scores; the conclusion stands only if the judges agree in direction. Judge bias is measured as planned (THESIS_LOG_PC_A 5.4).
- No other comparisons are run "to see"; any extra test is labelled exploratory.

## 5. Changes to this plan
- 2 Dec 2026: created (PC A), before any model comparison was run.
