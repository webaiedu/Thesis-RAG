# Statistics plan: why the 80B is not fine-tuned (written 2 Dec 2026, BEFORE any comparison was run)

**Status:** plan only. The comparisons below are run **after the human scoring is finished** (user decision 1 Dec, confirmed 2 Dec). This file is written first so the test, the metric and the margin are fixed before anyone sees the numbers. Changes after that date are listed at the end, with the reason. **13 Dec 2026: the 80B is now fine-tuned too (user decision); see §5.**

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
- **13 Dec 2026 (PC A), user decision: the 80B is fine-tuned after all**, on PC A, with the same recipe (4-bit QLoRA, 2 epochs, same data, `--answer-only-logits` = same math). Recorded **before any 80B training step** (not even the memory test) and **before any comparison of the main runs** (`eval/runs/stats/` does not exist; no `score.py compare` / `stats.py` on B0/N0/E*/N1 runs; the only compare reports are the 24 Nov pilot ones, which are older than this plan).
  - **Why the 2 Dec reason no longer holds:** §1 was a compute argument (PC B down, every training run on PC A). Since 7 Dec PC C trains the 30B, Gemma finished on 9 Dec and bge-m3 on 10 Dec, so PC A is free for the 80B. It also restores the team's original decision of 29 Nov (all three models, one recipe). §1 stays as the record of the 2 Dec decision; it is no longer the plan.
  - **H5** (fine-tuned vs base, same model) now covers **all three** models, including the 80B (`B0/qwen3-next-80b` vs `E?/qwen3-next-80b-ft`, and N0 → N1).
  - **H3 / H4** are kept as written (fine-tuned 30B / Gemma vs **base** 80B) and get a second reading: **fine-tuned vs fine-tuned** (`E?/qwen3-30b-ft` vs `E?/qwen3-next-80b-ft`; `E?/gemma-ft` vs `E?/qwen3-next-80b-ft`). Same test, metric, margin δ = 0.25 and decision rule (§3, with "80B" read as "fine-tuned 80B").
  - H1 / H2, the test, the primary metric, δ, Holm and the bias checks (§4) are unchanged. The **judge stays the base 80B** (same model file and judge hash as the main runs); it now also judges its own fine-tuned version, so the human / Claude check on the human-rated subset applies to the 80B-FT results as well.
  - If the 80B cannot be trained here (memory test fails, or the full run does not finish), that is reported as a result and the 2 Dec plan applies to the 80B again.
- **17 Dec 2026 (PC A), user decision: human scoring before and after fine-tuning is done in one sitting.** Recorded **before any after-fine-tuning answer was judged** and before any comparison.
  - Each human bundle = one question x one model with **18 answers**: the 9 before (B0: base search + base model) and the 9 after (E3: fine-tuned search + fine-tuned model; for Gemma now).
  - **Not blind:** the page says which answer is before and which after (user's choice "for now"). Threat to validity: raters may favour the answers labelled "after". The blind checks are the 80B judge and Claude, which are not shown the label.
  - **H** = the questions the humans rate (as many as they choose). Claude scores H for before and after together; the 80B judges **all** after-answers, and its judgments are filtered to H for the comparisons and plots.
- **17 Dec 2026 (PC A), user decision: "for now we will not fine tune the 80b".** Made before any 80B training run (only the 13 Dec memory test) and before any comparison. While it stands, the 2 Dec plan applies to the 80B (base 80B only: comparator and judge); H5 covers Gemma and the 30B, and the 13 Dec fine-tuned-vs-fine-tuned readings are not run. It can be revisited; any change gets its own dated note first.

