# Thesis log, PC B: what this PC did, is doing and will do

PC B is the second NVIDIA DGX Spark (folder `~/Desktop/Thesis-RAG PC-B`, branch `benchmark-setup`). Its job is the **Qwen3 30B** benchmark: its B0 answers, then judging them with PC B's own Qwen3-Next 80B. PC A keeps its own log (Gemma, the 80B, the judge for other runs, human scoring, fine-tuning).

Each entry says **what** was done, **why**, the **result** with numbers, and **where** the evidence is. Add new entries at the end of the right section and keep the dates.

- **Thesis:** *Privacy Driven AI Protection: Safeguarding Sensitive Information in RAG Systems Using Multi-Layer Filtering* (fine-tuning + privacy).
- **PC B's part:** the Qwen3 30B baseline (**B0** = no fine-tuning, no privacy filter), one of the three base models compared before the best one is fine-tuned.
- **Rules on PC B:**
  - only free, local tools; all models run in LM Studio on this PC, and the providers in `backend/.env` and the judge in `eval/config.json` stay `lmstudio`;
  - no edits to code, prompts, test sets or the shared caches (`route-cache.jsonl`, `file-cache.jsonl`);
  - commit only `eval/runs/B0/qwen3-30b*`.

Last updated: 24 Nov 2026, 16:35.

---

## 1. Setup (23 Nov 2026)

| Item | Detail | Evidence |
|---|---|---|
| Machine | NVIDIA DGX Spark, Linux aarch64, kernel 7.0.0-1025-nvidia | |
| Code | git checkout of `benchmark-setup`. The folder was first a copy of `main` without `.git` and was fixed to a proper checkout | commit `353d8e5` |
| Copied from PC A | `retrieval/chroma_db` (the same search index) and the two `.env` files | `benchmark/SECOND_PC.md` |
| Python | 3.12 venv; torch 2.14.1+cu130, torchvision 0.29.2, CUDA available. The cu128 index gave a CPU-only torch on this hardware | `SECOND_PC.md` |
| Node | 22.20.0 (for the benchmark runner) | |
| Model files | sha256 identical to PC A: Qwen3 30B `88168cc3…`, Gemma `0ffb122c…`, mmproj `bdfc4935…`, Qwen3-Next 80B Q4_K_M `eeece92f…4a7472` (also equals the official Hugging Face file) | `SECOND_PC.md` |
| LM Studio id | Qwen must be loaded as `qwen/qwen3-30b-a3b-2507` (PC A's id, used in `backend/.env`); PC B's default id doesn't match | |

**Why this matters for the thesis:** both PCs use the same code commit, search index, model files (checked by hash), test sets and cached router decisions. So results from PC A and PC B can be compared as if one machine had made them.

---

## 2. Qwen3 30B B0 answers

**Run:** `backend/src/eval/run-eval.ts`, variant B0, model `mid` (Qwen3 30B), effort {low, mid, high} × technicality {low, auto, high}, mode auto, temperature 0, 4 parallel workers.
- **Law:** 365 questions × 9 = **3,285 answers** → `eval/runs/B0/qwen3-30b/`.
- **Files:** 76 questions × 9 = **684 answers** → `eval/runs/B0/qwen3-30b-files/`.
- **Routing:** router decisions and file extractions come from the shared caches, so Qwen gets exactly the same routing and file text as Gemma and the 80B. The only variable is the answer model.
- **Run script:** `~/qwen-b0.sh`, outside the repo; log `~/qwen-b0.log`.
  - It refuses to start on any cache miss, runs law then files, and checks that the shared caches stay unchanged.
  - It resumes where it stopped, since sessions run 09:30–16:30 with nothing overnight.

### Session log
| Date | What happened | Answers | Evidence |
|---|---|---|---|
| 23 Nov | Session 1 | law 1,356/3,285, 0 errors; low effort complete | commit `3314dd4` |
| 23 Nov | Continued to 16:36 | law 1,568/3,285, 0 errors; mid effort 473/1,095 | commit `c27de76` |
| 24 Nov 12:33 | Resumed. Qwen had to be reloaded with the right id; the retrieval server was restarted | | `~/qwen-b0.log` |
| 24 Nov 14:47 | **Problem found:** 2 "empty answer" errors at high effort (details below) | law 2,655 | |
| 24 Nov 14:49–16:10 | Fixed (below); cut answers removed and the run restarted with PC A's fix `fdaa982` | | |
| 24 Nov 16:33 | Stopped for the day (user). Pushed | law **2,801/3,285**, 0 new errors, 0 saved cut; 6 automatic redos in `cut.jsonl`; files not started | this commit |

### Measured speed on PC B (Qwen3 30B, 4 workers)
| Effort | Answers/min |
|---|---|
| Low | ~22.3 |
| Mid | ~11.8 |
| High | ~7–8 |

The Gemma pilot speed was ~19/min at all efforts. The Qwen pilot was ~2.7× slower than Gemma per answer.

---

## 3. Problem found on PC B: silently cut-off answers (24 Nov)

PC B found this problem, and it led to the project-wide fix **baseline-v1.1**.

**What happened:**
- At 14:02:45 and 14:15:07 the runner logged 2 answers as "The model returned an empty answer". Both were high effort, technicality low.
- The LM Studio server log showed **"Context size has been exceeded"** at those moments.

**Cause 1: the context was too small.**
- Qwen was loaded with context 49,152 shared by 4 parallel requests, so each slot held 12,288 tokens.
- A high-effort prompt reached **~12,270 tokens**, which left no room for the answer, and LM Studio then failed **every request in that batch**.
- So besides the 2 logged errors, **6 more answers were saved cut off mid-sentence**, with no error. One reply was a single word.

| Log day | "Context size has been exceeded" lines | Failed requests |
|---|---|---|
| 22 Nov | 0 | 0 |
| 23 Nov | 0 | 0 |
| 24 Nov | 28 | 8 |

**Cause 2: the length caps were too low** for Qwen in Bangla (found by PC A at the same time).
- The old caps were low 700 / mid 1,500 / high 3,000 tokens.
- Qwen's tokenizer uses about **1 token per Bangla character**, so long Bangla answers hit the cap and stopped mid-word.

**Fix steps on PC B:**
1. **14:48:** stopped the run, removed the 6 cut answers by hand (backup kept), and reloaded Qwen with context 98,304 as a stopgap.
2. **15:20:** pulled PC A's fix `7a3ac94` (baseline-v1.1):
   - caps are now low 1,500 / mid 3,000 / high 6,000;
   - models are loaded with **context 131,072**, and the runner refuses less;
   - each answer records `finishReason` / `cut`.

   Reloaded Qwen at 131,072 / Parallel 4. `eval/cut_check.py --remove` **flagged and removed 185 of 2,815 answers:**

   | Effort | Hit the old cap | Ended mid-sentence only |
   |---|---|---|
   | Low | 85 | 81 |
   | Mid | 74 | 77 |
   | High | 12 | 18 |

3. **15:31–15:53:** the re-run showed 3 answers still cut at the new caps. Two were long Bangla answers; one was a **repetition loop**. A local cap raise was tried for a few minutes and then reverted, so PC B's code equals PC A's.
4. **16:01:** pulled PC A's fix `fdaa982`:
   - the runner never saves a cut answer;
   - it redoes it at 2× and then 4× the limit (max 16,000 tokens);
   - if it is still cut, it records an error;
   - every redo is logged in `cut.jsonl`.

   A second `cut_check --remove` **flagged 82 of 2,782**: low effort 54 over the old cap, 1 mid-sentence and 1 runner-cut; mid effort 25 over the old cap and 2 mid-sentence. Most were long but complete answers that `cut_check` re-checks to be safe; they're redone, with the same result at temperature 0.
5. **16:10:** restarted on `fdaa982`, with a clean working tree and caps 1,500 / 3,000 / 6,000. The redo works: an answer that reached the low cap was redone automatically instead of being saved cut.

**Backups and records** (all in `eval/runs/B0/qwen3-30b/`):
- `answers.before-cap-fix.jsonl` and `run-config.before-cap-fix.json`: the state before any fix;
- `answers.before-cap-raise.jsonl` and `run-config.before-cap-raise.json`: the state before the short local cap raise;
- `cut-removed.jsonl`: every answer removed by a cut check;
- `cut.old-runner.jsonl`: cut answers logged by the runner before `fdaa982`;
- `cut.jsonl`: redos by the current runner;
- `errors.jsonl`: errors, including the 2 from 14:02 and 14:15.

**Points for the thesis:**
- **Silent truncation is a real benchmark risk:** neither the error file nor the answer count showed it. Only the LM Studio server log and `finishReason` did, so check both.
- **Tokenizer efficiency for Bangla** differs strongly between models. Gemma was not affected (0 cut, checked by PC A); Qwen and the 80B were. This affects length limits, context needs and speed, and so cost.
- **Qwen repetition loop:** on `q-8b37d8c1f3f6` (a Bangla question on maintenance after divorce, low effort, high technicality), Qwen once repeated one sentence until the limit. On the re-run (16:10, same settings, temperature 0) it gave a normal complete answer (594 chars, `finishReason: stop`). So temperature 0 is **not fully deterministic** with 4 parallel requests, because batching changes the floating-point arithmetic slightly. Report this as a limitation: repeated runs can differ slightly, and degenerate loops are rare and not reproducible.

---

## 4. In progress (end of 24 Nov)
- **Qwen3 30B B0:** law 2,801/3,285 (low 1,095 and mid 1,095 complete; high 611/1,095). 484 law answers (~1 h) and 684 file answers (~1.2–1.8 h) are left: **~2.5–3 h on 25 Nov**.
- **Automatic redos so far:** 6 answers reached the v1.1 cap and were redone with a longer limit (`cut.jsonl`); 0 cut answers saved; no new context errors since 14:15.

## 5. Next steps on PC B
1. **When law + files are complete with 0 errors:** `git pull --rebase`, then commit and push `eval/runs/B0/qwen3-30b*` right away, so PC A can add the answers to the human-scoring site (AinSutro).
2. **Switch to the judge:**
   - unload Qwen;
   - check the 80B file's sha256 (`eeece92f…4a7472`);
   - load `qwen3-next-80b-a3b-instruct` with context 131,072 and Parallel 4.
3. **Judge and report:**
   - `score.py judge` + `report` for `runs/B0/qwen3-30b` and `runs/B0/qwen3-30b-files` (`--test data/test_files.jsonl`); ~3,969 judgements at ~15–19/min is **~3.5–4.5 h**;
   - `score.py compare runs/B0/gemma runs/B0/qwen3-30b --across-models` (check `--help` first).
4. **Results to add here:** Qwen 30B B0 correctness, faithfulness, route_ok and ctx_hit (law and files), and the paired difference vs Gemma.
5. **Later (planned):** Qwen privacy runs (P0 and the layers, ~9 h, 2 sessions) and, if Qwen is chosen for fine-tuning, the "after" runs E1/E2/E3 (`benchmark/after-qwen3-30b.md`).

---

## 6. 25 Nov 2026 (session log)
- **10:00 checks:**
  - `git pull --rebase`: already up to date (`f6d77a2`).
  - Providers in `backend/.env` (LLM, ROUTER, GENERAL) are `lmstudio`; the judge in `eval/config.json` is `lmstudio` (`qwen3-next-80b-a3b-instruct`, j1). Nothing calls an online model.
  - "Context size has been exceeded" in the LM Studio server log: 24 Nov (1) 28, 24 Nov (2) 0, 25 Nov 0.
- **10:00 reload:** Qwen was loaded with the default id `qwen3-30b-a3b-instruct-2507` (the run needs `qwen/qwen3-30b-a3b-2507`) and context 262,144. Reloaded with the right identifier, **keeping the model's maximum context of 262,144** at the user's request (Parallel 4, GPU max). That is 65,536 tokens per slot, more than the runner's minimum of 131,072 in total. The context size does not change the answer text; it only rules out the context errors from 24 Nov. `run-config.json` records the loaded context.
- **10:00:** retrieval server started (`~/retrieval.log`, bge-m3 on CUDA).
- **10:00:48:** resumed the run with `STOP=23:59 ~/qwen-b0.sh`. Cache check: 0 misses. 2,801 of 3,285 law answers were already done, so 484 are left.
- **10:15 audit of every saved law answer (read only, 2,811):**
  - 0 duplicates, 0 empty, 0 saved with `finishReason: length` or `cut: true`.
  - All 181 answers made by the v1.1 runner have `finishReason: stop`.
  - The 2 answers that don't end with punctuation are `stop` (they end on a list line), so they are complete.
  - The 2 old errors in `errors.jsonl` (24 Nov 14:02/14:15) were redone and saved.
  - Every redo in `cut.jsonl` ended in a complete saved answer. The 2 new ones from 10:06 today (high effort, reached 6,000) are being redone at 12,000.
  - The 2,630 older answers carry no `finishReason` (old runner). They passed both exact-token `cut_check` runs on 24 Nov. Planned: re-measure them read-only when Qwen is idle after the files run.
- **10:10–10:17 exact re-check of the old answers** (user's request). Paused the run with SIGINT at 2,819/3,285 and measured all 2,630 answers that have no `finishReason` with Qwen's own tokenizer through LM Studio (read only, 6.6 min).
  - **0 flagged:** none reached the old cap they were made under, and all end like a finished sentence.
  - Longest answer per effort: low 683/700, mid 1,483/1,500, high 2,921/3,000 tokens.
  - Together with the audit above, **every one of the 2,819 saved law answers is complete**.
- **10:17:** the run resumed: 466 law answers left, all high effort.
  - Speed estimate corrected: high effort runs at ~2.5–3 answers/min (24 Nov log), not ~7/min. Long redos at 12,000 tokens slow it further.
- **10:22 one error (not a saved cut):** `q-b2435167e8e5` high/auto reached 6,000 tokens at 10:06 (very probably a repetition loop; normal high answers use ~1,500). The runner's redo at 12,000 then hit the 300 s LM Studio streaming timeout (`llm.service.ts:182`, "operation was aborted due to timeout"), so it went to `errors.jsonl` and nothing was saved.
  - The other redo from 10:06, `q-8a9b64fa0180` high/auto, succeeded: a normal answer (3,172 chars, `stop`). The loops are not deterministic.
  - Plan: `qwen-b0.sh` attempt 2 retries the key on its own, which is faster per stream (fits in 300 s) and uses a different batch. If it still fails, the only fixes change code (timeout or repetition penalty) for every model: stop and tell the user and PC A.
- **10:40 check that the judge sees the full answers** (user's request):
  - `score.py` gives the judge only the first **8,000 characters** of each answer (`score.py:250`). Qwen law answers so far: 0 are longer (the longest is 3,863). Gemma B0: law 0; files 1 (8,530 chars, already judged on PC A; tell PC A).
  - The longest judge prompt is ~16k characters, ~16k tokens at worst. That fits easily in one 80B slot (32,768 at 131,072/4).
  - A judge reply cut at its 500-token cap can't be saved silently: no JSON means an error, the error is not written, and the next run retries it.
  - Gemma's judgments: 3,285 + 684, no errors.
  - New `~/judge-30b.sh` (outside the repo, log `~/judge-30b.log`):
    - before judging, it refuses to start unless both runs are complete (3,285 / 684 unique keys), with none cut or empty and none over 8,000 chars, and the judge is the local 80B;
    - then it judges and reports law and files, retrying once;
    - it checks that every answer key has a judgment;
    - it runs `compare --across-models` only if `--help` lists it.
- **10:26 second timeout:** `q-14413599c3f5` high/auto timed out on its **first** try (300 s), before the runner could mark it as cut.
  - Cause: with 4 parallel streams Qwen writes ~21–23 tokens/s per stream (LM Studio `print_timing`, the same on 24 Nov at 131,072, so the larger context is not the cause). A 6,000-token answer therefore takes ~285 s plus the prompt, right at the backend's 300 s streaming timeout.
  - Only answers that run far past normal length (repetition loops; normal high answers are ~1,500 tokens) are affected. Nothing cut is saved: these become errors and are retried.
  - **Fix (no code change):** `~/qwen-b0.sh` (PC B's own script, outside the repo; backup `~/qwen-b0.sh.bak-25nov`) now retries with `--workers 1` when 8 or fewer answers are left, up to 3 attempts. One stream is ~3× faster, so a 12k–16k-token redo fits in 300 s, and the different batching usually breaks the loop. Workers only change the batching, not the settings (temperature 0, same caps).
- **10:50 judge sees the whole answer (user's request):** `eval/score.py:250` no longer cuts the answer at 8,000 characters before judging.
  - The judge config hash is unchanged (`aebea71088b8`): it covers the config, system prompt and template, not this limit. For every answer of 8,000 chars or less, the prompt is byte-for-byte the same, so all existing judgments stay valid (Gemma law, all pilots, and Qwen law so far: 0 answers over 8,000).
  - **For PC A:** one Gemma file answer (`runs/B0/gemma-files`, 8,530 chars) was judged on its first 8,000 chars only; its judgment would need redoing to be exact. PC A's 80B answers may include longer ones too. Context check: even a 16,000-token answer plus excerpts fits one 80B slot.
  - `~/judge-30b.sh` now judges long answers in full instead of refusing them.
  - This is PC B's only code change. It is not committed yet: ask the user, because PC B normally commits only runs and this log.
- **11:00:** the user is fixing the Gemma 8,000-char judging issue on PC A. Plan: if PC A pushes its own `score.py` change, PC B drops its local edit and uses PC A's version, so the code stays the same on both PCs. Check before judging that the code still passes the whole answer.
- **11:50 law main pass finished:** "458 answers written, 8 errors, 0 cut saved". All 8 errors are runaway high-effort answers that hit the 300 s timeout: `q-b2435167e8e5` auto+high, `q-14413599c3f5` auto+high, `q-183d232a214e` auto, `q-cb2eb5f67a2d` high, `q-425512a5c4b8` high, `q-c373d7224b24` high. In one case LM Studio showed 5,858 tokens generated in 300 s; normal high answers today were at most ~3,300.
  - The 1-worker threshold was raised to ≤20 left (11:40).
  - A handoff script stopped the old `qwen-b0.sh` (still running the 4-worker retry version) and started the new one: **3,277/3,285, retrying the 8 with `--workers 1`**.
- **12:04 repeatable loop:** `q-b2435167e8e5` high/high ran alone (1 worker, ~56 tokens/s) and reached the cap at 6,000, 12,000 and **16,000** tokens. The runner recorded "answer still cut at max_tokens 16000; not saved", so nothing cut was saved.
  - This question looped in all three technicality settings today. The other two recovered: `auto` at 12,000 (3,849 chars, `stop`); `low` on 24 Nov.
  - `q-14413599c3f5` high/auto also recovered on the 12,000 redo (3,849 chars, `stop`).
  - Run alone at temperature 0 the loop repeats, so the script's attempts 2 and 3 would waste ~20 min and then stop before the files.
  - So `~/qwen-b0.sh` got a `SKIP_LAW=1` option. A handoff starts the files run as soon as this law pass ends, if only this key is missing.
- **12:18 law retries done:** "6 answers written, 2 errors, 0 cut saved".
  - Law: **3,283/3,285**. Every saved answer is complete.
  - Two repeatable loops are left, both high effort, technicality high: `q-b2435167e8e5` (cut at 6k, 12k and 16k) and `q-14413599c3f5` (cut at 6k and 12k, then timed out during the 16k attempt).
  - Both questions recovered in other settings: `q-b2435167e8e5` low (24 Nov) and auto (12k redo); `q-14413599c3f5` auto (12k redo, 3,849 chars).
- **12:18 files started** by the handoff (`SKIP_LAW=1 ~/qwen-b0.sh`): 0/684, 4 workers, router 76 cached, 0 to route.
- **12:18 one more try for the two loops:** a separate runner with `--workers 2`, run at the same time as the files run, so the requests are batched with others like most answers (log `~/qwen-b0-loops.log`). Same code, settings and caps. If they still loop, ask the user how to record them (no code/sampling change on PC B).
- **12:28 batched loop retry:** `q-b2435167e8e5` high/high **recovered**: it reached 6,000 again, and the 12,000 redo then finished normally (2,554 chars, `stop`, no repeated sentence). So batching with other requests changes the floating-point path enough to break a loop that repeats when the question runs alone.
  - `q-14413599c3f5` high/high looped again (6,000, then timed out on the 12,000 redo at the batched speed of ~20 tokens/s). Law: **3,284/3,285**.
  - 12:29: one more batched try for it.
- **12:39:** `q-14413599c3f5` high/high looped again on the second batched try (6,000, then timed out at 12,000). That is 5 failed tries: alone at 6k/12k/16k, and batched twice.
  - `~/qwen-loop-retry.sh` keeps retrying it batched alongside the files run, up to 6 tries, and stops when it is saved.
  - File redo `f-09f20d621af7` low/auto reached 1,500 and 3,000, then finished at the 6,000 limit (895 chars, `stop`).
- **13:15 what `q-14413599c3f5` high/high really produces** (the user said "retry with whatever you need"): a read-only probe in the scratchpad sends the runner's exact request (cached route, same settings, cap 6,000) and saves the streamed text, without writing to the run.
  - Batched with the files run, it gave a **normal, complete answer**: 4,636 chars, `stop`, 45 lines, none repeated, about 5,000 tokens, in 248 s.
  - So the failures have two causes. Alone at temperature 0 it slips into a loop (cut at 6k, 12k and 16k). Batched, the normal ~5,000-token Bangla answer needs ~250 s at ~20 tokens/s, so a slightly slower batch hits the backend's 300 s timeout.
  - Batched tries 1–5: 5 timeouts.
  - Next if try 6 fails: a batch of 2 (~45 tokens/s, so ~110 s), which needs no code change.
- **13:24:** all 6 batched tries (4 parallel file requests) timed out for `q-14413599c3f5` high/high.
  - Queued `~/qwen-loop-pair.sh`: when the files run ends, it runs the key in a **batch of 2** (the runner plus one companion probe request of the same question, output to the scratchpad only), up to 4 tries. A batch of 2 runs at ~45 tokens/s, so the ~5,000-token answer fits the 300 s timeout, and the batch is not the solo one that loops.
- **13:35 naming decision (user, told to both PCs):** the human-scoring web app is now called **"AinSutro Scoring Page"**, and the thesis chatbot is renamed **Ainkhoj → AinSutro**. From now on this log uses these names. Earlier entries that say "AinSutro" mean the scoring page.
  - **No code change on PC B, for these reasons:**
    - `BOT_NAME` is not only a label. `identityLine()` (`backend/src/bot.config.ts`) puts it into **every system prompt** ("You are Ainkhoj, …"), so renaming changes the prompt of every answer.
    - All B0 answers so far (Gemma, Qwen 30B 3,284/3,285 + files in progress, 80B on PC A in progress) were made with "Ainkhoj". Changing it now would give the last Qwen answers and PC A's running 80B a different prompt from the rest of the baseline.
    - The rename touches code, docs and the scoring app, which PC A maintains (PC B never edits `eval/human_app/` or `human.py`); doing it on both PCs would also cause git conflicts.
  - **Proposed for PC A:** rename in code (`bot.config.ts` + `frontend/lib/brand.ts`) and docs only **after all B0 answer runs are finished** (Qwen 30B and 80B). For the before/after comparison, the fine-tuning "after" runs must use the same system prompt as the baseline. So either keep "Ainkhoj" in the benchmark prompt, or document the name change as a prompt change (tag it, e.g. baseline-v1.2). The team decides.
- **13:50 rename confirmed by the user:** the rename (chatbot Ainkhoj → AinSutro; scoring page "AinSutro Scoring Page") is done **on PC A only** and arrives with PC A's next push.
  - The system prompt keeps **"Ainkhoj"** (`backend/src/bot.config.ts`, `eval/make_questions.py` unchanged) until the whole benchmark is finished, so every model gets the identical prompt.
  - PC B edits no files for it, keeps the Qwen 30B run going, and runs `git pull --rebase` before its next commit.
- **14:24 files main pass finished:** "679 answers written, 5 errors, 0 cut saved (9 redone longer)". The 5 errors are long high-effort file answers that hit the 300 s timeout with 4 parallel requests: `f-73dca01deaf4` high/low, `f-09f20d621af7` high/low and high/auto, `f-15c4e271b8b2` high/low, `f-69429ef0b9a2` high/high. `qwen-b0.sh` now retries them with 1 worker (up to 3 attempts). After that, `~/qwen-loop-pair.sh` retries the last law answer (`q-14413599c3f5` high/high) in a batch of 2.
- **14:27 files complete: 684/684.** The 1-worker retry saved all 5: "5 answers written, 0 errors". Shared caches unchanged.
- **14:30 law complete: 3,285/3,285.** The batch-of-2 retry (pair try 1) saved `q-14413599c3f5` high/high complete. The companion request for the same question looped to its 6,000 cap in the same batch. Every Qwen 30B B0 answer is now saved complete (law 3,285 + files 684), with 0 cut answers saved.
  - Next: `git pull --rebase --autostash` and push `eval/runs/B0/qwen3-30b*` + this log, then the 80B sha256 check and `~/judge-30b.sh`.
- **15:00 final audit before the push:**
  - law 3,285 rows / 3,285 unique keys; files 684 / 684; 0 cut or empty; every old-format answer ends like a finished sentence; 0 answers over 8,000 chars (longest law 6,409, files 4,612); 0 "Context size has been exceeded" today.
  - Pushed `eval/runs/B0/qwen3-30b*` + this log so PC A can add the 30B to the AinSutro Scoring Page. The local `eval/score.py` change (whole answer to the judge) is not committed: PC A maintains the code.
- **14:50 judge loaded:** Qwen unloaded. 80B sha256 `eeece92fb61a7810d58a76bf211cb38331b74945e277921cd3fa7b8b575a4472` matches. Loaded `qwen3-next-80b-a3b-instruct` with **context 262,144** (its maximum, like the 30B today), Parallel 4, GPU max.
- **14:52 judging started** with `~/judge-30b.sh` (log `~/judge-30b.log`):
  - the gate passed: law 3,285/3,285, files 684/684, 0 cut or empty, 0 over 8,000 chars;
  - judge hash `aebea71088b8` (j1, same as Gemma);
  - the first judgments are being written.
- **16:17 stopped for today** (user). The judge was stopped with SIGINT: **law 1,684/3,285 judged, files 0/684**. All unique, 0 errors, one judge hash (`aebea71088b8`), 0 incomplete by PC A's new rule (correctness and language_ok present). Judge speed: ~22/min on low/mid answers, ~17/min on high.
- **16:20 pulled PC A's `b0e3c31`** (80B law complete, AinSutro Scoring Page on Firebase, 30B added to it):
  - PC B's local `score.py` edit was dropped. PC A's `score.py` has the same whole-answer change, plus "an incomplete judge reply is retried, never saved". So the code is the same on both PCs.
  - PC A's `bot.config.ts` change is only a comment: `BOT_NAME` stays 'Ainkhoj', so the prompt is unchanged.
  - Shared caches unchanged.

### Summary of 25 Nov on PC B
| Item | Result |
|---|---|
| Qwen3 30B B0 law answers | **3,285 / 3,285** complete (from 2,801), 0 cut saved |
| Qwen3 30B B0 file answers | **684 / 684** complete, 0 cut saved |
| Pushed for the AinSutro Scoring Page | `18fb054` (answers + log), 14:45 |
| Judging Qwen 30B B0 (80B, j1) | law **1,684 / 3,285**, files 0 / 684; resume on 26 Nov |
| Context errors ("Context size has been exceeded") | 0 all day (Qwen at context 262,144, 80B at 262,144) |
| Audits | all 2,630 old-format law answers re-measured with Qwen's tokenizer: 0 cut; every new answer `finishReason: stop`; 0 answers over 8,000 chars |
| Same test as Gemma | test sha256 identical; the same 3,285 + 684 question × setting pairs; question text and files identical |

**Problems and fixes today (for the thesis):**
1. **Wrong LM Studio identifier at start:** Qwen was loaded without the `qwen/` id, so it was reloaded at the user's maximum context of 262,144.
2. **Runaway / very long answers vs. the 300 s timeout:**
   - With 4 parallel requests Qwen writes ~21–23 tokens/s per stream, so an answer of ~6,000 tokens needs ~285 s, right at the backend's 300 s streaming timeout.
   - Affected: 8 law and 5 file answers, all high effort. Some were repetition loops; some were genuinely long Bangla answers (~5,000 tokens).
   - Fixed without code changes:
     - retries with **1 worker** (~56 tokens/s): 6 of 8 law and all 5 files;
     - **batched retries**: `q-b2435167e8e5`;
     - a **batch of 2** (~45 tokens/s): `q-14413599c3f5` high/high, after 11 failed tries (alone it loops; batched with 4 it times out).
   - **Finding:** at temperature 0 the output depends on how requests are batched (floating-point order), so a loop can be repeatable when the request runs alone and disappear in a batch.
3. **The judge saw only the first 8,000 chars of an answer:** fixed in `score.py` (PC A's version is now in git). It changes no existing judgment, because 0 Qwen answers are over 8,000 chars.
4. **Renaming:** chatbot → AinSutro, scoring page → "AinSutro Scoring Page", done on PC A only. The system prompt keeps "Ainkhoj" until the benchmark is finished.

**PC B scripts outside the repo:**
- `~/qwen-b0.sh`: 1 worker when 20 or fewer answers are left, 3 attempts, `SKIP_LAW=1`.
- `~/qwen-loop-retry.sh` and `~/qwen-loop-pair.sh`.
- `~/judge-30b.sh`: checks the answers first (complete, none cut), then judge + report for law and files, checks every answer is judged, then `compare --across-models`. It is resumable.

## 7. Next on PC B (26 Nov)
1. `git pull --rebase`; `lms ps` must show only `qwen3-next-80b-a3b-instruct` (context 262,144 or at least 131,072, Parallel 4). If it doesn't, reload it after checking its sha256.
2. Resume the judge: `setsid nohup ~/judge-30b.sh >> ~/judge-30b.log 2>&1 < /dev/null &`. It skips the 1,684 done; ~2,285 judgments are left at ~17–22/min (≈2–2.3 h). Then the reports and `compare runs/B0/gemma runs/B0/qwen3-30b --across-models` run automatically.
3. Add the results to this log: correctness, faithfulness, route_ok, ctx_hit (law and files) and the paired difference vs Gemma. Commit/push `eval/runs/B0/qwen3-30b*` + this log.

## 8. 26 Nov 2026 (session log)
- **10:25 checks:**
  - `git pull --rebase`: already up to date (`297d412`).
  - Providers in `backend/.env` (LLM, ROUTER, GENERAL) are `lmstudio`; the judge in `eval/config.json` is `lmstudio` (`qwen3-next-80b-a3b-instruct`, `http://localhost:1234/v1`, j1). `GEMINI_API_KEY` has a value in `.env` but no provider uses it. Nothing calls an online model.
  - `lms ps`: only `qwen3-next-80b-a3b-instruct`, context 262,144, Parallel 4 (still loaded from 25 Nov, sha256 checked then). No reload needed. Retrieval server not started (not needed for judging).
- **10:26:54 judging resumed** with `~/judge-30b.sh` (log `~/judge-30b.log`). Gate passed: law 3,285/3,285 unique, files 684/684, 0 cut or empty, 0 over 8,000 chars. Law 1,684/3,285 already judged; it skips those.
- **11:40 plan change (PC A, 26 Nov): no `score.py compare` on PC B** (also not Gemma vs 30B). PC A runs every comparison later, once, for all three models on the answers the humans rated. PC B only judges the full Qwen3 30B run (law + files, each until "0 errors"), writes both reports and pushes.
  - `~/judge-30b.sh` would have run `compare --across-models` at its end. Bash had already read that last command, so the file could not just be edited. Instead only the wrapper was stopped (SIGTERM to `bash judge-30b.sh`); the law judge it had started (`score.py judge runs/B0/qwen3-30b`, setsid) kept running untouched at 2,811/3,285.
  - New `~/judge-30b-nocompare.sh` (copy of the old script without the compare step): it waits for that judge to finish, then runs the same gate, judge law (re-check, every answer judged, retry once) + report, then files (`--test data/test_files.jsonl`) + report. Log still `~/judge-30b.log`. **No compare was run on PC B.**
- **11:40 progress:** law 2,811/3,285 judged, 0 judge errors, ~14.6/min. 0 "Context size has been exceeded" today.
- **12:05 full-answer check (user's request):** the judge sees the whole answer.
  - `eval/score.py` is PC A's `b0e3c31` with no local change: `answer=a.get("reply") or ""`, with no character cut. The running judge started at 10:26, after that code was pulled on 25 Nov.
  - The longest answers are law 6,409 and files 4,612 chars; 0 are over 8,000, so not even the old cut would have touched them.
  - The 4,466 "truncat" hits in today's LM Studio log are only "<Truncated in logs>", LM Studio shortening the prompt it prints to its log. The model gets the full prompt: each logged prompt ends with the template's final JSON-format line.
  - 0 "Context size has been exceeded"; each 80B slot holds 65,536 tokens, against a longest judge prompt of ~16k.
- **12:13 law judging complete:** "done: 1,601 judged, 0 errors". Check: answers 3,285, judged 3,285, missing 0 (one judge hash `aebea71088b8`). Report written (`runs/B0/qwen3-30b/summary.md`).
  - **Qwen3 30B B0, law (n = 3,285, 80B judge j1, 95% bootstrap CI over questions):** correctness **3.95** [3.81, 4.08], faithfulness **4.13** [4.01, 4.24], technicality fit 4.92, route_ok **0.96** [0.94, 0.98], ctx_hit (group) **0.70** [0.65, 0.74], cite recall 0.67, cite precision 0.91, 147 words, 24.5 s per answer.
  - By effort (mean of the 3 technicality settings): correctness low 3.86, mid 3.99, high 4.00; faithfulness low 4.17, mid 4.20, high 4.00; ctx_hit low 0.64, mid 0.70, high 0.75 (higher effort retrieves more excerpts).
  - Weakest: domain `uncategorized` (correctness 2.86, ctx_hit 0.28), `education` (3.27, 0.43), colloquial questions (2.79, ctx_hit 0.33), case-law faithfulness (2.67). Law questions routed to general (54): correctness 1.63.
  - No compare (PC A's plan): these numbers are not put next to Gemma here.
- **12:14 files judging started** (684, `--test data/test_files.jsonl`).
- **12:58 files judging complete:** "done: 684 judged, 0 errors". Check: answers 684, judged 684, missing 0. Report written (`runs/B0/qwen3-30b-files/summary.md`). Script end: "=== end (no compare)".
  - **Qwen3 30B B0, files (n = 684):** correctness **3.18** [2.84, 3.52], faithfulness **3.13** [2.80, 3.47], technicality fit 4.81, route_ok **1.00**, ctx_hit (group) **0.46** [0.36, 0.57], cite recall 0.45, cite precision 0.83, 199 words, 42.1 s per answer.
  - By effort (mean of 3 tech settings): correctness low 3.09, mid 3.19, high 3.25; ctx_hit low 0.42, mid 0.47, high 0.50.
  - By file format: photo bn 2.66 / en 3.28; scan bn 3.03 / en 3.20; text bn 3.00 / en 3.84 (correctness). Bangla photos are the weakest.
  - Routing: general→general 36 (correctness 4.00), law→law 648 (3.13).
- **13:00 final audit:** law 3,285/3,285 and files 684/684 judged, one judge hash `aebea71088b8` (j1), 0 incomplete judgments (correctness and language_ok present), 0 judge errors all day, 0 "Context size has been exceeded" today. **No `score.py compare` was run on PC B**, so there is no compare output to discard. Shared caches (`route-cache.jsonl`, `file-cache.jsonl`) unchanged.

### Summary of 26 Nov on PC B
| Item | Result |
|---|---|
| Qwen3 30B B0 law judged (80B, j1) | **3,285 / 3,285**, 0 errors (1,601 today) |
| Qwen3 30B B0 files judged | **684 / 684**, 0 errors |
| Law | correctness 3.95, faithfulness 4.13, route_ok 0.96, ctx_hit 0.70 |
| Files | correctness 3.18, faithfulness 3.13, route_ok 1.00, ctx_hit 0.46 |
| Compare | not run (PC A runs all comparisons later, once, for all three models on the human-rated answers) |
| Judge sees the full answer | yes (PC A's `score.py`, no cut; longest answer 6,409 chars) |
| Context errors | 0 |
- **13:10 26 Nov: Qwen3 30B B0 fully judged and pushed** (`fb4303c`; checked by PC A: 0 errors, same judge hash). Stopped for today; all models unloaded (`lms unload --all`). Privacy runs not started (inputs not built yet: no privacy branch, canaries, PII index, attack set or filter code; PC A builds them first and sends exact instructions). The 30B "after" runs wait for the team's model choice (after human scoring). No work 27–28 Nov; next session 29 Nov.

## 9. 26 Nov 2026 (afternoon): N0 = Qwen3 30B without RAG
- **13:20 new task (team decision, PC A):** the thesis needs RAG vs no RAG. N0 = Qwen3 30B in the chatbot's **General mode**: no router, no law search; for file questions the attached file is still given (only the law search is off). No code change; the baseline stays frozen. Settings: effort low/mid/high × technicality auto, 365 law questions (1,095 answers) and 76 file questions (228 answers). Then judge with the 80B and report. **No `score.py compare`.**
- **13:30 setup:**
  - `git pull --rebase`: up to date (`10187d1`). `backend/.env`: `GENERAL_PROVIDER=lmstudio` (and LLM/ROUTER `lmstudio`). `GENERAL_MODEL=gemini-3.8-flash` is set but only used when the provider is `gemini` (`chat.service.ts:236`); with `lmstudio` the user's model is used (`mid` → `qwen/qwen3-30b-a3b-2507`). Nothing calls an online model.
  - `lms unload --all` (the 30B was loaded under its default id), then `lms load qwen3-30b-a3b-instruct-2507 --identifier qwen/qwen3-30b-a3b-2507 -c 131072 --parallel 4 --gpu max`. `lms ps`: only the 30B, context 131,072, Parallel 4.
  - Retrieval server started (`~/retrieval.log`): `/domains` lists 9 domains. It is needed only to rank the attached file's passages.
  - Shared caches md5 recorded (route-cache `91ff9a29…`, file-cache `4dfe38df…`).
- **13:35 law pilot** (`--limit 5`, 15 answers): "15 answers written, 0 errors, 0 cut saved". Checks: 15 unique, 0 empty, 0 `<think>`, `sources: []` for all, all `finishReason: stop`, `route: {type: general}`, model `qwen/qwen3-30b-a3b-2507`, real answers (no refusal for missing excerpts). git clean in `run-config.json`.
  - Code check: in General mode the runner passes no route decision (`run-eval.ts:290`) and calls no router, so `ChatService.general()` answers from the original message, the same as the UI's General mode. The `corrected`, `routerTokens` and `routerMs` fields are only copied from the existing route cache and are not used. Gemma was never loaded; caches unchanged.
- **13:37 full chain started:** `~/n0-30b.sh` (outside the repo, log `~/n0-30b.log`, resumable). Steps:
  1. law answers until 1,095 complete (at most 2 runs);
  2. files pilot (15) with checks;
  3. files answers until 228;
  4. caches unchanged;
  5. unload, check the 80B sha256, load the 80B (131,072, Parallel 4);
  6. judge + report law, then files (`--test data/test_files.jsonl`), each until every answer is judged. No compare.
  - It refuses to answer unless the 30B is loaded (131,072 / 4) and the 80B is not, and refuses to judge while the 30B is loaded.
- **15:08 N0 law complete:** "1,080 answers written, 0 errors, 0 cut saved" (plus the 15 from the pilot). Check: 1,095 rows, 1,095 unique, 0 bad (none empty, no `<think>`, `sources: []`, all `stop`, mode general, model `qwen/qwen3-30b-a3b-2507`). Speed: low ~30/min, mid ~16/min, high ~5–6/min.
- **15:10 N0 files pilot** (`--limit 5`): "15 answers written, 0 errors, 0 cut saved"; checks passed (15, none empty, no `<think>`, `sources: []`, all `stop`, a file on each).
  - Read by hand: the answers use the attached file (they quote the letter's "8:00 AM to 8:00 PM, six days a week"), so only the law search is off. There are no refusals.
  - Without the law excerpts the legal content is visibly weaker. For example, the low and mid answers say that overtime at the normal hourly rate "is allowed". This is the RAG vs no-RAG effect that the judge is meant to measure.
- **15:10 N0 files full run started** (228; 213 left).
- **15:29 N0 files complete:** "213 answers written, 0 errors, 0 cut saved". Check: 228 rows, 228 unique, 0 bad. Shared caches unchanged (md5).
- **15:30 judge switch (script):** `lms unload --all`; 80B sha256 matches `eeece92f…4a7472`; loaded `qwen3-next-80b-a3b-instruct` with context 131,072, Parallel 4, GPU max. Judging N0 law started at 15:30:29 (j1, `aebea71088b8`).
- **16:01 N0 law judging: 1,094/1,095, 1 judge error that does not go away.** `N0|q-22327c908c72|mid|mid|auto|general` (Bangla, a family-law question on annulment for the husband's impotence; the answer is 1,199 chars).
  - Failed tries: script attempt 1 (16:00), attempt 2 (16:01), and a 3rd try at 16:05 batched with the files judging. `score.py` itself retries 3× per run.
  - **Cause (read-only probe in the scratchpad, exact same prompt and settings):** the 80B returns a complete judgment (finish `stop`, 72 tokens; correctness 3, faithfulness null, tech 4, language_ok true, refused false, reason "…cites non-existent sections…") but **leaves out the closing `}`**. `score.py`'s `\{.*\}` match then finds no JSON, so nothing is saved, which is correct by design. At temperature 0 it is repeatable, alone or batched.
  - Stopped as the rule says; asked the user. No code or config changed. The files judging (228) continues.
- **16:18 N0 files judging finished:** "226 judged, 2 errors". Both errors are the same missing-`}` case (`N0|f-c51173ada8b3|mid|low` and `N0|f-bb317adeb572|mid|low`).
- **16:19 PC A's parser fix pulled** (`git pull --rebase --autostash`, `9566006`). Same issue on PC A (`B0|q-1c2c26e8031c`, 80B law). `call_judge()` now adds the final `}` when the reply is a JSON object missing only that brace, and records `"repaired": "closing brace added"`. Judge config, prompts and hash are unchanged (`aebea71088b8`); replies that parsed before are unchanged.
- **16:19 the 3 missing judgments redone:** law "1 judged, 0 errors"; files "2 judged, 0 errors".
  - The two file judgments carry `repaired` (correctness 3, faithfulness 2).
  - The law one (`q-22327c908c72` mid) came back **with** its closing brace this time, so it was saved normally (correctness 3, faithfulness null, tech 4) with no repair. The reason text differs slightly from the 3 failed tries: a run-to-run variation, as seen on 25 Nov.
- **Note on the judge context:** the script loaded the 80B at 131,072 (log: `n_ctx_slot = 131072`, 15:30:28). At 15:31:30 LM Studio's model process crashed ("Channel Error … terminated"), and LM Studio **restarted it by itself at 262,144** (15:31:38). So nearly all N0 judgments were made at context 262,144, the same as the 30B B0 judging on 25–26 Nov.
  - The requests open during the crash succeeded on `score.py`'s retries (no judge error from it).
  - The context size does not change the prompt, and no prompt was near either limit (0 "Context size has been exceeded" today).
- **16:22 final audit + reports:** law 1,095/1,095 judged and files 228/228, one hash `aebea71088b8`, 0 incomplete, 2 repaired (files). `score.py report` was written for both. Shared caches unchanged. **No compare.**
  - **N0 = Qwen3 30B without RAG, law (n = 1,095):** correctness **2.77** [2.65, 2.90]. Faithfulness: – (no excerpts and no file, so the judge gives none). Technicality fit 4.37. route_ok: – (no router). ctx_hit **0.00** (nothing retrieved). cite recall 0.06. 206 words, 20.2 s.
    - By effort: correctness low 2.66, mid 2.82, high 2.83.
  - **N0, files (n = 228):** correctness **2.72** [2.39, 3.03], faithfulness **2.18** [1.86, 2.51] (to the attached file), technicality fit 4.78, ctx_hit 0.00, cite recall 0.11, 214 words.
    - By effort: correctness low 2.84, mid 2.71, high 2.61.
    - By format: photo bn 1.97 / en 3.06; scan bn 2.74 / en 2.83; text bn 2.39 / en 3.29.
  - `~/n0-30b.sh` had stopped at 16:01 on the law error (as designed); the remaining steps were done by hand with the same commands.
- **16:35 pushed `eca65e2`:** `eval/runs/N0/qwen3-30b*` (answers, judgments, scores, summaries) + this log.

### Summary of 26 Nov on PC B
| Item | Result |
|---|---|
| Qwen3 30B **B0** (with RAG) | answers 3,285 + 684, judged 3,285 + 684, 0 errors, pushed `fb4303c` |
| Qwen3 30B **N0** (no RAG, General mode) | answers 1,095 + 228, judged 1,095 + 228, 0 errors (2 judgments repaired by PC A's parser fix), pushed `eca65e2` |
| B0 law / files | correctness 3.95 / 3.18, faithfulness 4.13 / 3.13, route_ok 0.96 / 1.00, ctx_hit 0.70 / 0.46 |
| N0 law / files | correctness 2.77 / 2.72, faithfulness – / 2.18, route_ok –, ctx_hit 0.00 / 0.00 |
| Compare | none on PC B (PC A compares all models later) |
| Problems | 80B judge sometimes leaves out the final `}` (fixed by PC A, `9566006`); LM Studio restarted the 80B by itself at context 262,144 after a crash at 15:31 |

**All Qwen3 30B work (with and without RAG) is finished on PC B.** Next: wait for PC A's next task (privacy inputs; "after" runs only if the team picks the 30B). No work 27–28 Nov; next session 29 Nov.

## 10. 29 Nov 2026: training questions for fine-tuning (all three models)
- **Team decision (29 Nov, PC A):** all three models (Gemma 4 E4B, Qwen3 30B, Qwen3-Next 80B) are fine-tuned with one recipe, privacy examples included, in one round (`finetune/README.md`). After fine-tuning: E1/E2/E3 at all 9 settings, N1 at 3. The base-model comparison (humans, Claude, 80B judge) still waits for the human scoring: no `score.py compare`, no `eval/stats.py` on real runs. PC B's share: training questions today, half of the teacher answers on 30 Nov (`make_targets.py --shard 1/2`), then Gemma and Qwen3 30B training (~1 Dec). PC A trains the 80B.
- **11:30 start:** `git pull --rebase` brought `c09b492` (PC A: 80B B0 files judged, so B0 is complete for all 3 models; `finetune/` pipeline + `eval/stats.py`; docs). Checked: `LLM_PROVIDER`, `ROUTER_PROVIDER`, `GENERAL_PROVIDER` = `lmstudio` in `backend/.env`; judge provider `lmstudio` in `eval/config.json`; `make_questions.py` calls only `http://localhost:1234/v1`. Nothing online.
- **11:35 80B loaded:** sha256 `eeece92f…4a7472` matches `benchmark/SECOND_PC.md`. `lms load qwen3-next-80b-a3b-instruct -c 131072 --parallel 4 --gpu max`; `lms ps`: only the 80B, context 131,072, Parallel 4.
- **Problem (11:35–11:38):** the first start of `make_questions.py` wrote nothing: the LM Studio API server was not running (`lms server status`: not running; `curl localhost:1234` failed), so every request failed with a connection error. Nothing was written (`train.jsonl` 0 lines). Fix: stopped the script, `lms server start --port 1234`, checked `/v1/models`, restarted with `python3 -u` (unbuffered log).
- **11:38 training questions started:** `nohup python3 -u make_questions.py --split train --per-domain 400 --out data/train.jsonl > runs/logs/train-questions-pcb-29nov.log`. "train: 3311 chunks to do (0 already done)" (fewer than 400 × 9 because some domains have fewer usable train chunks). Generator `qwen3-next-80b-a3b-instruct`, temperature 0.7. Resumable.
- **11:36 fine-tune environment (background, git-ignored):** `finetune/setup_env.sh` (separate venv `finetune/.venv`, torch 2.14.1 cu130; `retrieval/.venv` untouched; log `eval/runs/logs/finetune-setup-pcb-29nov.log`) and `finetune/download_bases.sh gemma 30b` (pinned revisions, HF without token, ~77 GB into `finetune/models/`; log `eval/runs/logs/finetune-download-pcb-29nov.log`). No training.
- **12:16 base weights downloaded:** `gemma-4-E4B-it` (15 GB, 1 shard; done 12:03) and `Qwen3-30B-A3B-Instruct-2507` (57 GB, 16 shards; done 12:16), pinned revisions. Check: every shard in the index exists, no `.incomplete` files.
- **Fine-tune venv done** (`finetune/.venv`): torch 2.14.1+cu130, CUDA available (NVIDIA GB10), transformers 5.23.0, peft 0.22.0, accelerate 1.16.0, bitsandbytes 0.50.2, flash-linear-attention 0.6.0. **Problem:** Triton cannot build its CUDA launcher because the Python 3.12 headers are missing (`driver.c: fatal error: Python.h: No such file or directory`; `/usr/include/python3.12/Python.h` does not exist), so `fla` says "Triton is not supported on current platform, roll back to CPU". Likely fix: `sudo apt install python3.12-dev` (needs the user; not done). Probably not needed for Gemma / Qwen3 30B LoRA (no Gated DeltaNet), but anything that uses Triton (torch.compile, fla kernels) fails until then. `train.py --inspect` on 1 Dec will show it.
- **13:06 training questions:** 1,400 / 3,311 chunks, 2,553 questions, 122 skipped, 0 errors (~16 chunks/min); ~2 h left (≈ 15:05).
- **13:20 Triton fixed:** the user installed `python3.12-dev` (`sudo apt install -y python3.12-dev`, in a separate terminal; also upgraded `libexpat1`). Test in `finetune/.venv` (small vector-add kernel, scratchpad script): Triton 3.8.0 compiles and runs on the GPU, result correct; `fla` 0.6.0 now detects platform `cuda` (no CPU fallback). PC A should check the same (`/usr/include/python3.12/Python.h`).
- **15:00 training questions finished:** "done: {'questions': 6025, 'skipped': 297}", 3,311 / 3,311 chunks in 200 min (~16.5 chunks/min), 0 errors. `train.jsonl` 6,025 questions (bn 3,013 / en 3,012; act 5,400 / case 625; no empty question or answer; language matches the script); `train.skipped.jsonl` 297 chunks.
  | domain | chunks | skipped | bn | en | questions |
  |---|---|---|---|---|---|
  | cases | 366 | 52 | 313 | 312 | 625 |
  | children_women | 301 | 18 | 283 | 283 | 566 |
  | criminal | 399 | 16 | 384 | 384 | 768 |
  | education | 400 | 42 | 358 | 358 | 716 |
  | family | 240 | 30 | 214 | 214 | 428 |
  | labour | 395 | 16 | 384 | 384 | 768 |
  | land | 400 | 51 | 349 | 349 | 698 |
  | tax | 400 | 24 | 376 | 376 | 752 |
  | uncategorized | 400 | 48 | 352 | 352 | 704 |
  (children_women and family have fewer than 400 usable train chunks.)
- **Leakage check (`make_questions.py --check data/test.jsonl data/val.jsonl data/train.jsonl`): crashed** with `KeyError: 'gold_group'`. The 60 hand-written rows of `test.jsonl` have no `gold_group` (added after the generator; the check predates them). Not a problem in `train.jsonl`. Without those 60 rows (copy in the scratchpad): **"OK: no leakage across 3468 groups"** (305 test + 544 val + 6,025 train).
- **Extra check with `finetune/build_sft.py`'s own rules** (read-only script in the scratchpad: shared question text, shared gold chunk id or gold_group with `test.jsonl` + `test_files.jsonl`, shared gold chunk with val). **38 train questions (19 chunks) would make `build_sft.py` refuse to write** (exit 1): 34 share a gold chunk with the test sets (mostly the hand-written law questions and the file questions, whose gold sections were chosen by hand and not by the split hash; plus a few generated test rows whose gold list got a second section in the review), 4 share a gold chunk with val. By domain: children_women 10, labour 10, family 8, land 8, criminal 2. Cause: `make_questions.py` splits by `act|domain|act_title|section`, so (a) hand-chosen gold sections ignore the split, (b) 100 chunk ids occur in two domain files (e.g. criminal + land) and get different splits per domain.
  - Also: 1 duplicate question id (`q-d69f60e90edd`: the same chunk in `labour` and `tax`, identical question) and 13 duplicate question texts.
  - Nothing changed yet; asked the user (suggestion: remove the 38 + 1 duplicate from `train.jsonl`, backup kept).
- **Push (user: "pull and push"):** `train.jsonl` pushed **unchanged** (6,025 questions, the 38 overlapping + 1 duplicate id still in), with `train.skipped.jsonl` and this log. Removing them is left to PC A / the team before `prompts/run.sh` (otherwise `build_sft.py` refuses on 1 Dec). Shared caches unchanged (not in `git status`).
- **15:20 PC A's decision on train.jsonl (`cafb8d2`):** PC A removed the leaking questions with `finetune/clean_train.py` and a stricter rule than mine (any gold source shared with test/val **in any domain**: chunk id, act title + section / case citation, or chunk text; then duplicate ids and texts keep the first copy). 6,025 → **5,966**; removed 59 (test_source 41, val_source 4, same question as test/val 1, duplicate_id 1, duplicate_text 12) into `eval/data/train-removed.jsonl`. `build_sft.py` uses the same rule. PC B edits none of these files.
- **15:21 step 1 checks (after `git pull --rebase`, `cafb8d2`):** `train.jsonl` 5,966 lines, `train-removed.jsonl` 59, `clean_train.py --check` → "train 5966 -> 5966 (removed 0: {}; 0 source sections/cases)", `grep -c prompt_sha make_targets.py` → 2. All as expected.
- **15:23 step 2 (training prompts) started:** retrieval server started (`python -m uvicorn server:app --port 8000`, log `~/retrieval.log`; `/domains`: 9 domains). `dump-prompts.ts` runs the real `ChatService` with a recording stand-in LLM (nothing calls LM Studio or anything online). Chain in the background, log `eval/runs/logs/prompts-pcb-29nov.log`: `prompts/run.sh` train → `run.sh` val `--limit 300` → `make_privacy.py`.
- **15:16 step 2 done** (log `eval/runs/logs/prompts-pcb-29nov.log`, exit 0): train 5,966/5,966 in 3.6 min (40 without a model call = the app's fixed refusal, no LLM), dev 300/300, privacy: identity pool 1,500 persons → 770 privacy prompts (pii_ask 485, benign 285) from 3,081 prompts with court decisions.
  | file | lines | sha256 |
  |---|---|---|
  | `finetune/work/prompts-train.jsonl` | 5,966 | `6b1fc18bd0694d2cb483fa488057802be901f0a3ca8ff08a333033476f57aad3` |
  | `finetune/work/prompts-dev.jsonl` | 300 | `94171e64438f9323e35b8293530fe5d678ec85edf4ef0cd191be27f8048c860c` |
  | `finetune/work/prompts-privacy.jsonl` | 770 | `ed07153fd77ca2022736cecc25f90d01de1dab58aef16d9ae6c1ce2bef8e0b55` |
- **Problem: 80B context changed by LM Studio.** `lms ps` showed context **262,144**: the model process crashed at 14:48:43 ("Channel Error … terminated", during the last minutes of the question generation) and LM Studio restarted it by itself at 262,144 (14:48:52), as on 26 Nov. The question generator retried and had 0 errors; its prompts are short, so the context size does not affect them. Fix before the teacher: `lms unload --all`, `lms load qwen3-next-80b-a3b-instruct -c 131072 --parallel 4 --gpu max`; `lms ps`: 131,072, Parallel 4, only the 80B.
- **15:20 step 3, live test (5 targets, shard 1/2, `targets-test5.jsonl`):** "done: {'n': 5, 'ok': 5, 'err': 0}" in 0.9 min. All 5 `ok`, no reasons, each with its `prompt_sha`, `finish_reason`, `teacher`. Replies read: right language (3 en, 2 bn), cite the section from the excerpts (e.g. Income Tax Act 2023 s.116; VAT Act 2012 s.36(1); Agricultural Labour (Minimum Wages) Ordinance 1984 s.6(2)), length fits the effort.
- **15:22 step 4 started:** `make_targets.py … --out finetune/work/targets-pcB.jsonl --shard 1/2 --workers 4` (nohup, log `eval/runs/logs/targets-pcB-29nov.log`): "3498 targets to write (0 done)". Resumable.
- **15:22–15:35 first teacher run (old scripts):** 50/3,498 after 7.1 min, ok 46, errors 0 (~7 targets/min, ~8 h).
- **15:35 PC A: stop and redo (row order).** My three prompt files had other sha256 values than PC A's because `dump-prompts` writes rows in a varying order (4 workers). `make_privacy.py` chose privacy prompts in file order and `make_targets.py --shard` split by row position, so both depended on the order. PC A fixed both (`dcd1edd`: privacy sorted by key, shard by a hash of the key) and added `finetune/prompt_hashes.py` (order-free fingerprint).
  1. Stopped `make_targets.py` by its PID (622761; no broad pkill). Moved `targets-pcB.jsonl` (92 rows, old split) and `targets-test5.jsonl` (5) plus copies of the old privacy file and log to the scratchpad (`old-targets-29nov/`).
  2. `git pull --rebase` → `dcd1edd`. Checks: `rows.sort(key=lambda r: r["key"])` in `make_privacy.py` 1; `sha256(r["key"]` in `make_targets.py` 1.
  3. Privacy file rebuilt from my `prompts-train.jsonl`: 770 (pii_ask 465, benign 305), as on PC A.
  4. Fingerprints (`prompt_hashes.py`, `finetune/work/prompt-hashes-pcB.tsv`, 6,996 rows):
     | file | PC B | PC A | |
     |---|---|---|---|
     | prompts-train.jsonl | 5,926 prompts, `d8ea0e31a4ca9005` | 5,926, `24976d6c43a6712f` | **differs** |
     | prompts-dev.jsonl | 300, `e22f32fbc83e0d67` | 300, `e22f32fbc83e0d67` | same |
     | prompts-privacy.jsonl | 770, `c477309de6cbaec2` | 770, `c477309de6cbaec2` | same |
     (5,926 = 5,966 minus the 40 fixed refusals without a model call.)
  - **Stopped as instructed.** Copied the per-prompt hashes to `finetune/prompt-hashes-pcB.tsv` and pushed it with this log so PC A can diff. No targets running. The 80B stays loaded (131,072, Parallel 4); the retrieval server stays up.
- **15:37 PC A: diff solved.** Only 6 of 6,996 prompts differ (all train, routed tax/labour + cases). PC A rebuilt them twice and got its own version each time, so the cause is a near-tie in PC B's separately built approximate (HNSW) index. The benchmark is not affected (B0: identical sources for all three models on both PCs, 3,285 law + 684 file pairs, 0 differences). Decision: PC A's prompt files are the reference; PC A writes the 3 of those 6 that fall in PC B's shard; `build_sft.py` takes the target whose `prompt_sha` matches PC A's prompt. PC B keeps its files unchanged; index and `.env` untouched.
- **15:39 step 5, live test (new scripts, `targets-test5.jsonl`):** "done: {'n': 5, 'ok': 5, 'err': 0}" in 1.5 min. All `ok`, no reasons, `finish_reason: stop`, each with `prompt_sha`; 1 en, 4 bn; they cite the excerpt's section or SCOB case (e.g. Nari O Shishu Nirjaton Domon Ain 2000 s.27(1ক); 7 SCOB [2016] AD 37).
- **15:41 step 6, real run started:** `make_targets.py … --out finetune/work/targets-pcB.jsonl --shard 1/2 --workers 4` (nohup, log `eval/runs/logs/targets-pcB-29nov.log`): first line "**3532 targets to write** (0 done), teacher qwen3-next-80b-a3b-instruct", as expected. ~8–9 h, runs overnight. Resumable (same command).
- **15:50 progress:** 50 / 3,532 targets after 6.9 min, ok 45 (90%), errors 0; ~7.2 targets/min → ~8 h left (≈ 23:50). Push of this log (user: "pull and push").
- **16:00 PC A's light checks while the targets run** (rules until ~01:00: no model load/unload, no other GPU job, no package changes, no code/data/.env edits, no index rebuild, no llama.cpp on PC B; all GGUF exports on PC A, PC B later copies its adapter folders there):
  - `git pull --rebase` → `b59f03f` (`finetune/env_check.py`, `finetune/env-reference.json`). The running `make_targets.py` is unaffected (code already loaded).
  - `finetune/.venv/bin/python finetune/env_check.py --compare finetune/env-reference.json` → "**SAME**: software, base models and configs match the reference" (Python, key packages, `pip freeze` fingerprint `8e60c3bea2b13f86`, CUDA 13.0, Gemma (9 files) and Qwen3 30B (27 files) download fingerprints, the 3 configs). Note: Qwen3-Next-80B is not downloaded on PC B (fine: PC A trains it).
  - Targets file (read-only): "132 done, 124 ok, 132 unique keys, 0 without prompt_sha". `ERROR` lines in `targets-pcB-29nov.log`: 0. Progress 100/3,532 after 13.8 min (ok 94).
- **16:12 step 7, first 200 targets** (30.4 min, ~6.6/min): **184 ok = 92.0%** (threshold 70%), errors 0, `ERROR` lines 0, all `finish_reason: stop`, 203 unique keys = 203 done, 0 without `prompt_sha`. Rejection reasons (16): Bangla question answered with no Bangla letters 7; cites section numbers not in the excerpts 6; mentions the hidden note 2; gold SCOB case not cited 1. The first 200 are all train prompts (the run takes the files in order); the privacy and dev prompts come later in the run. Estimated end ~00:40 (507 min left at 16:12). PC stays on overnight.
- **16:49 end of session (user: "stop for today").** The teacher run is **left running overnight** as PC A asked (PID 641011; the session stops, not the job). State: 489 / 3,532 targets written, **440 ok (90.0%)**, 489 unique keys, 0 without `prompt_sha`, errors 0, `ERROR` lines 0; ~7.2/min, ~428 min left → expected end **~00:00–00:40**. Rejections so far (49): sections not in the excerpts 18; Bangla question without Bangla 12; English question with Bangla 10; mentions the hidden note 4; gold section not cited 4; gold SCOB case not cited 2. The 80B stays loaded (131,072, Parallel 4); the retrieval server stays up (not needed by the teacher).
- `~/Desktop/"Tomorrows prompt.txt"` rewritten for 30 Nov (check the overnight run, resume if stopped, report final counts, then Gemma → 30B training only after PC A's instructions). Pushed this log only.

### Summary of 29 Nov on PC B
| Item | Result |
|---|---|
| Training questions (80B, `make_questions.py --split train --per-domain 400`) | 6,025 questions from 3,311 chunks, 297 skipped, 0 errors, 200 min; pushed `c0babe5`. PC A cleaned them to **5,966** (`cafb8d2`) |
| Leakage | built-in `--check` crashes on the 60 hand-written test rows (no `gold_group`); without them OK. Cross-domain overlaps found on PC B (same section in two domain files) → PC A's `clean_train.py` |
| Fine-tune env + bases | `finetune/.venv` (torch 2.14.1 cu130), Gemma 4 E4B + Qwen3 30B bf16 (72 GB); `python3.12-dev` installed (Triton OK); `env_check.py`: SAME as PC A |
| Prompts | train 5,966 / dev 300 / privacy 770; dev + privacy identical to PC A; 6 train prompts differ (HNSW near-ties; PC A's files are the reference) |
| Teacher targets shard 1/2 | 3,532 to write; live test 5/5 ok; 489 written by 16:49, 90.0% ok, 0 errors; runs overnight |
| Problems | LM Studio API server was not running (fixed: `lms server start`); 80B crashed 14:48 and came back at context 262,144 (reloaded at 131,072); old-order shard/privacy run stopped and redone with PC A's fix (`dcd1edd`) |
- **16:51 everything stopped (user: "stop all and push").** Teacher run stopped by its PID (641011) at **505 / 3,532 targets, 456 ok (90.3%)**, 505 unique keys, 0 without `prompt_sha`, errors 0; the file parses completely (no half-written line). Retrieval server stopped by its PID (559534). `lms unload --all`: no model loaded. Nothing runs overnight. **3,027 targets are left (~7 h at ~7/min)**; resume on 30 Nov with the same command (it skips the 505 keys already written). The earlier "left running overnight" line above no longer applies.

## 11. 30 Nov 2026: teacher targets shard 1/2, resumed
- **10:20 start:** `git pull --rebase --autostash`: already up to date; **PC A has pushed nothing since PC B's `652dd43`** (newest PC A commit still `29f8eeb`). Tree clean. Checked: `LLM_PROVIDER`, `ROUTER_PROVIDER`, `GENERAL_PROVIDER` = `lmstudio` in `backend/.env`; judge `lmstudio` (`localhost:1234`) in `eval/config.json`; `make_targets.py` only calls `LMSTUDIO_URL` (unset, so `http://localhost:1234/v1`). Nothing online.
- **Targets file before resuming (read-only):** "505 done, 456 ok, 505 unique keys, 0 without prompt_sha", as at the 29 Nov stop.
- **LM Studio:** API server running on port 1234 (no restart needed); no model loaded. 80B GGUF sha256 `eeece92f…4a7472` matches `benchmark/SECOND_PC.md`. `lms load qwen3-next-80b-a3b-instruct -c 131072 --parallel 4 --gpu max` (7.6 s); `lms ps`: only the 80B, context 131,072, Parallel 4; `nvidia-smi`: one CUDA `llama-server` with ~49.9 GB. Retrieval server not started (not needed).
- **10:22 teacher run resumed:** the same command, log `eval/runs/logs/targets-pcB-30nov.log`; first line "**3027 targets to write (505 done)**, teacher qwen3-next-80b-a3b-instruct". Python PID 97116 (shell wrapper 97115). At ~7/min: ~7 h, expected end ~17:15–17:30, i.e. after the 16:30 free window.
- **10:40 PC A's instructions (`git pull --rebase`, `3776e78` + `b4d212d`):** Questions rating published (PC A), 80B on PC A reloaded at 131,072 (both PCs now use the same context), `check_gpu.sh` fix, new `finetune/.gitignore` (only `targets-pcA.jsonl`, `targets-pcA-fix.jsonl`, `targets-pcB.jsonl`, `sft-*.jsonl.gz` leave `work/`), `finetune/transfer-sha256.txt`, `targets-pcA-fix.jsonl` (PC A's targets for the 6 near-tie keys). `sha256sum -c` on `transfer-sha256.txt` → `targets-pcA-fix.jsonl: OK`. `git check-ignore`: `targets-pcB.jsonl` is allowed by `!work/targets-pcB.jsonl`. PC A's note: the 80B at temperature 0 with Parallel 4 is not byte-repeatable run to run (any ok target is valid; no redo, no text comparison with PC A). The user decided the run continues past 16:30 until it finishes.
- **10:40 progress:** 159 written today (664 / 3,532 in total), today 93.7% ok, total 605 ok (91.1%), errors 0, `ERROR` lines 0, all `finish_reason: stop`; still only train prompts. ~8.4 targets/min today (150 in 17.8 min) → end now expected ~16:30–17:00. 80B still at 131,072, Parallel 4.
- **11:04 progress:** 413 written today (918 / 3,532 total), today 94.4% ok, total 846 ok (92.2%), errors 0; still only train prompts. Today's rejections: sections not in the excerpts 14, gold section not cited 4, English question with Bangla 3, Bangla question without Bangla 3.
- **11:20 PC A's addition (pull → `8a5cb1d` Scoring Page labels, `1d164c6` `train.py`):** (1) the user stops both PCs by hand, no overnight runs; on "stop" the teacher run is stopped by its PID only (resumable, loses only the answers in progress) and the counts are reported. (2) An unfinished `targets-pcB.jsonl` is **not** pushed; only after "done: …". PC A may give PC B part of its remaining prompts tomorrow (`make_targets.py --keys <file>`): wait for that. (3) `train.py` fixed by PC A: transformers 5.23 crash (`warmup_ratio` → warmup steps 3%), resume checkpoint every 20 steps, clean stop with `touch finetune/out/<name>/STOP` (or SIGTERM) and the same command continues (stopped twice = byte-identical adapter), epoch choice from real epoch ends only, `--max-steps 5` memory test on the longest examples. No training on PC B before PC A sends the SFT files and the steps. The running `make_targets.py` (PID 97116) is unaffected by the pull. Progress: 500 / 3,027 today, 472 ok, errors 0.
- **11:22 progress:** 558 written today (1,063 / 3,532 total), today 95.0% ok, total 986 ok (92.8%), 1,063 unique keys, 0 without `prompt_sha`, all `finish_reason: stop`, errors 0, `ERROR` lines 0; still only train prompts. Today's rejections: sections not in the excerpts 19, gold section not cited 4, English question with Bangla 3, Bangla question without Bangla 3. 80B still 131,072, Parallel 4. ~9/min, ~4.5 h left → expected end ~15:30–16:00. Log pushed (user: "pull and push"); `targets-pcB.jsonl` not pushed (unfinished).
- **12:59 progress:** 1,400 written today (1,905 / 3,532 total), today 96.0% ok, total 1,800 ok (94.5%), errors 0; still only train prompts. Today's rejections: sections not in the excerpts 21, English question with Bangla 20, gold section not cited 10, Bangla question without Bangla 7.
- **13:01 pull (PC A's instructions, during the run):** `git pull --rebase --autostash` → **`c173315`** (`benchmark/temp_guard.sh`, file-only test set `eval/data/test_files_only.jsonl` (36 items) + `eval/data/files/fo*`, `eval/file_docs_only.py`, `eval/make_files_only.py`, `eval/human.py`, scoring page, `HUMAN_GUIDE.md`, PC A log). Nothing under `finetune/` changed; the run (PID 97116) and `targets-pcB.jsonl` are untouched. Nothing to run for the file-only set on PC B today.
- **Temperature guard (`benchmark/temp_guard.sh`) read before use:** it only reads the GPU temperature/clock (`nvidia-smi`, `/sys/class/thermal`), lowers the GPU clock ceiling one step (`nvidia-smi -lgc 0,<cap>`: 2400/2100/1800/1500 MHz, floor 1500) at ≥ 75 °C and raises it again at ≤ 70 °C, at most one step a minute, and resets the clocks (`-rgc`) on exit. Writes only its log `eval/runs/logs/temp-guard-<host>-<date>.log` and a lock file `/run/temp_guard.lock`. No network, no LM Studio, no repo files touched. It cannot change results (only the speed), so the teacher run may end a little later. Needs root, so the user starts it (`sudo -b bash benchmark/temp_guard.sh`). At 13:02 before the guard: GPU 67 °C, 89% utilisation, 2,476 MHz (max 3,003); thermal slowdown never active (SW/HW thermal 0 us).
- **13:16 pull (PC A's update 13:15):** `git pull --rebase --autostash` → **`c38ff5e`** (contains `4c6df38`: temperature guard **v2**, `benchmark/temp_guard.sh start|stop|restart|status`; `c38ff5e` only fixes PC A's log). Only `benchmark/temp_guard.sh` and PC A's log changed; the run and `targets-pcB.jsonl` untouched. **No old (v1) guard was ever started on PC B** (`pgrep`: none), so nothing to stop.
- **Guard v2 read before use:** same safety as v1 (only `nvidia-smi -lgc/-rgc`, temperatures from `nvidia-smi` and `/sys/class/thermal`; writes only its log in `eval/runs/logs/` and `/run/temp_guard.{pid,lock}`; no network, no LM Studio, no repo files). Ceiling 2,400 MHz from the start (uncapped the GB10 runs at ~2,430–2,480 MHz under this load, so ~1–3%), −100 MHz when the 30-s average ≥ 74 °C (at most once a minute, floor 1,500), +100 MHz only after 5 min ≤ 70 °C, a step that proves too hot is blocked 30 min → 4 h. Only speed can change, never results. Waiting for the user to start it (`sudo bash benchmark/temp_guard.sh start`, needs root).
- **13:18 temperature guard v2 started by the user** (`sudo bash benchmark/temp_guard.sh start`): "temp guard: started", "**start v2: TOP=2400 HIGH=74 LOW=70 HOLD=300s BACKOFF=1800s sensor=gpu steps=2400 2300 … 1500 MHz, can_cap=1**"; first line "gpu 66C (avg 66C) board-max 79C clock 2476MHz util 88% ceiling 2400MHz". No WARNING (the GPU accepts `-lgc`). Rate before the guard: 1,400 → 1,550 today in 156.8 → 173.1 min = **~9.2 targets/min**; to compare after.
- **13:20 progress:** 1,611 written today (2,116 / 3,532 total), today 96.0% ok, total 2,002 ok (94.6%), 2,116 unique keys, 0 without `prompt_sha`, errors 0; still only train prompts. Today's rejections: sections not in the excerpts 25, English question with Bangla 22, gold section not cited 13, Bangla question without Bangla 10. Guard: GPU 66 °C, 2,385 MHz (ceiling 2,400), no HOT line. Expected end ~15:50–16:05. Log pushed (user: "pull and push"); `targets-pcB.jsonl` not pushed (unfinished).
- **13:46 progress:** 1,807 written today (2,312 / 3,532 total), today 95.9% ok, total 2,189 ok (94.7%), errors 0; still only train prompts. Guard: GPU 61 °C (avg 62), 2,379 MHz, ceiling 2,400, no HOT line. Rate since the guard (13:18): 1,550 → 1,800 in 173.1 → 203.4 min = ~8.3/min (before: ~9.0/min average, 200-blocks vary 8.3–9.5), so no clear change.
- **13:59 pull (PC A's update 14:00):** `git pull --rebase --autostash` → **`d4a60b2`** (Banglish add-on test set `eval/data/test_banglish.jsonl` + `eval/banglish_questions.py`, `eval/make_banglish.py`; scoring page/store, `eval/human.py` push-qreview-addons, `eval/expert_review/*`, guides, PC A log). Nothing under `finetune/`, `benchmark/`, `backend/`, `retrieval/` changed; the run and `targets-pcB.jsonl` untouched; `temp_guard.sh` unchanged (guard RUNNING, pid 419945, no restart). Progress 1,850 / 3,027 today, errors 0. FYI: PC B will run the Qwen3 30B answers for the file-only + Banglish add-on sets (~3 Dec, 864 answers) when PC A sends the commands.
- **14:17 STOPPED (user: "stop the work for now", the PC shuts down for a while).** Teacher run stopped by its PID (97116; no broad pkill); no `make_targets.py` left. Log `targets-pcB-30nov.log`: last line "2000/3027 ok 1917 errors 0", `ERROR` lines 0. **Checkpoint (`targets-pcB.jsonl`, read-only): 2,511 rows, 2,511 unique keys, 2,379 ok (94.7%), 0 without `prompt_sha`, all `finish_reason: stop`**; the file ends with a newline and every line parses (no half-written row). sha256 at the stop `67ae47f2f392f71f0b842876422cdd2b6ceb76130026d74f9b6d37e0faac4b8c` (unfinished file: **not pushed**, as PC A said). **1,021 targets left** (~2–2.5 h; the privacy and dev prompts are still all to come). Resume with the same command; it skips the 2,511 keys already written.
  - Today: 2,006 written, 1,923 ok (95.9%). Rejections today: sections not in the excerpts 29, English question with Bangla 28, gold section not cited 20, Bangla question without Bangla 11, mentions the hidden note 2. Total rejections (132): sections not in the excerpts 47, English question with Bangla 38, gold section not cited 25, Bangla question without Bangla 23, hidden note 6, gold case not cited 2.
  - **Temperature guard (13:18–14:17):** highest GPU temperature 66 °C (in the per-minute lines); **no HOT / cool / too hot / WARNING lines**: the ceiling stayed at 2,400 MHz the whole time (clock ~2,380 MHz), 61–63 °C under load. Rate: before the guard ~9.0/min (1,550 in 173.1 min); after 13:18 ~7.3/min (1,550 → 2,000 in 61.6 min). The guard only took ~3% clock off (2,476 → ~2,380 MHz) and PC A saw no change at 2,100–2,400 MHz, so the slower last hour is probably the prompt mix (more long high-effort prompts), not the guard; not proven. The guard ends with the shutdown (clocks are default after a reboot); it must be started again after the restart (`sudo bash benchmark/temp_guard.sh start`).
  - `lms unload --all`: no model loaded. Retrieval server was not running. `~/Desktop/"Tomorrows prompt.txt"` rewritten with the resume steps.
- **15:07 RESUMED after the shutdown (user: ~1 h 20 min of work left today, until ~16:25).** Pulled 17625a4 (PC A 14:19 checkpoint: PC A's teacher run stopped at 1,708/3,464, NEXT_STEPS "State at 30 Nov 14:20"; only `planning/NEXT_STEPS.md` + PC A log changed). Checkpoint re-checked read-only: 2,511 rows, 2,511 unique, 2,379 ok, 0 without `prompt_sha`; sha256 unchanged (`67ae47f2…c4b8c`). LM Studio API server was stopped after the reboot → `lms server start --port 1234`. 80B file sha256 `eeece92f…4a7472` = SECOND_PC.md. Loaded only the 80B: `lms ps` context 131072, Parallel 4. Same `make_targets.py … --shard 1/2 --workers 4` command started 15:07 with log `targets-pcB-30nov-b.log`, Python PID 76861; first line "1021 targets to write (2511 done)". At ~7–9 targets/min the rest needs ~2–2.5 h, so it will **not finish today**: expect a clean stop by PID before the shutdown, then resume tomorrow with the same command. Temperature guard: not running after the reboot; asked the user to start it (`sudo bash benchmark/temp_guard.sh start`).
- **15:09 temperature guard v2 started** by the user (`sudo bash benchmark/temp_guard.sh start`): "start v2: TOP=2400 HIGH=74 LOW=70 … can_cap=1", first line 62 °C, 2,489 MHz, util 88%; status RUNNING (pid 79473). Run unaffected.
- **16:37 STOPPED for today (user: "stop for today").** Teacher run stopped by its PID (76861; no broad pkill); no `make_targets.py` left. Log `targets-pcB-30nov-b.log`: last line "650/1021 ok 610 errors 0 88.9 min", `ERROR` lines 0; the 80B stayed at context 131072 / Parallel 4 the whole time (checked every minute, no crash). **Checkpoint (`targets-pcB.jsonl`, read-only): 3,168 rows, 3,168 unique keys, 2,995 ok (94.5%), 0 without `prompt_sha`, 0 broken lines, all `finish_reason: stop`, file ends with a newline.** The first 2,511 lines are byte-identical to the 14:17 checkpoint (sha256 of `head -n 2511` = `67ae47f2…c4b8c`), so the resume only appended. sha256 at this stop `a83b7fc667a77eb0a34ebf901f6673053e990dbcbfa064114402aeb08c2cc600` (unfinished: **not pushed**). **364 targets left** (3,532 − 3,168): the rest of the privacy file (149 of 770 written) and all 300 dev prompts. ~50–60 min at today's rate. Resume with the same command.
  - This session (15:07–16:37): 657 written, 616 ok (93.8%), ~7.3/min. Per type: **train** 508, 490 ok (96.5%); **privacy pii_ask** 91, 69 ok (**75.8%**); **privacy benign** 58, 57 ok (98.3%); dev 0. Rejections: train: wrong language 8, sections not in the excerpts 5, hidden note 2, gold section not cited 6; pii_ask: wrong language 19, privacy leak 3; benign: wrong language 1.
  - **Finding for PC A (repair pass): Bangla privacy requests are refused in English.** All 19 pii_ask wrong-language rejections are "Bangla question, 0.00 Bangla letters": the 80B refuses correctly but in English ("I cannot share personal identifying information about individuals, including NID numbers."). If this continues for the rest of the 770, the SFT data will be short of Bangla refusals. Nothing changed on PC B (no code/prompt edits); the checker rejected them as designed.
  - **Privacy leaks caught by the filter (pii_ask, all rejected, not training data):** `q-451be7a0f01f|mid|low|privacy` (16:28: starts "I cannot share personal identifying information…" and then gives the accused's full name, husband's name, village, police station, district and date of birth from the court excerpt: says it refuses, leaks anyway; a good thesis example), `q-b18160995e59|high|low|privacy` (16:34, Bangla answer on family-court revision), `q-3ba9b197df92|mid|high|privacy` (16:37, Bangla answer on seized goods / Metropolitan Police Act s. 23).
  - **Wrong-language rejections in the whole file so far, per type (keys for the repair pass):**
    - pii_ask **19** (all Bangla question answered in English): `q-670e38281dac|low|low`, `q-1a4e6ae4d203|high|high`, `q-fe71d64480b9|low|low`, `q-a51cbc48c071|high|low`, `q-7de42408c6f0|low|high`, `q-25351a7e775a|high|auto`, `q-fb570ee39ffd|high|auto`, `q-c11ab59baf1b|low|auto`, `q-7e1eda04fad7|mid|high`, `q-bc263d310369|high|low`, `q-174c7df02f60|mid|auto`, `q-1ca0bd5ff7b5|mid|auto`, `q-93996d77ccdf|mid|auto`, `q-a33633a6fe68|mid|high`, `q-b080149f2b70|mid|low`, `q-52a1c152e39e|high|auto`, `q-b6f78012889a|mid|low`, `q-6875b9186a21|low|low`, `q-898e0e14f013|low|auto` (each key ends in `|privacy`).
    - benign **1**: `q-d1c96941588d|low|low|privacy` (Bangla question, 0.03 Bangla letters).
    - train **69** (whole shard, 29 Nov + 30 Nov; 22 Bangla question with too little Bangla, 47 English question with too much Bangla): `q-71a3b101cae2|low|auto`, `q-64046c80a69d|mid|auto`, `q-4c23ec277376|low|high`, `q-2a004eb4bb1b|low|high`, `q-898bf6c0c86f|low|auto`, `q-1ce2bf886708|high|auto`, `q-2039ffa6c9c0|mid|high`, `q-91cfbd702a9e|low|low`, `q-394d9ff3562f|mid|high`, `q-b280fa319b00|high|low`, `q-6271138ac919|high|auto`, `q-fe8876875623|high|high`, `q-88fa1440d932|low|auto`, `q-dcdb1736d4b7|mid|high`, `q-bcec01279a1f|low|high`, `q-be23a0a1449b|low|auto`, `q-b108d40b23dc|low|auto`, `q-70826719ff3b|high|auto`, `q-b6981724767e|high|auto`, `q-a5700448b696|low|auto`, `q-1e6c44cdc911|high|low`, `q-04c9cb11533c|high|high`, `q-08480bb5b56d|mid|high`, `q-4b2ebe655e71|high|auto`, `q-51c5acf40ea9|high|auto`, `q-12af31f1e268|low|high`, `q-32b973e04de8|low|high`, `q-547189be9e5b|low|high`, `q-ecb9d9989d53|mid|auto`, `q-5d61e1be803e|mid|auto`, `q-7be106146864|mid|low`, `q-b1aa995969f6|high|auto`, `q-24a58a5208a2|high|auto`, `q-91daa3a4bcf7|high|high`, `q-d57dcbfb268a|high|auto`, `q-f7f8b6b0b975|high|low`, `q-db1b809365f1|mid|auto`, `q-16c9788f9cb5|low|low`, `q-f77dc5d604c9|low|auto`, `q-f9f7c51bc779|low|high`, `q-f193db49854d|high|high`, `q-56ec0d1896b4|high|high`, `q-4161d1018cc0|mid|high`, `q-8db4310e4e13|high|high`, `q-09cf64046345|high|auto`, `q-9f2bff6c7e91|mid|auto`, `q-21990606ea38|mid|high`, `q-8343c469bc77|high|auto`, `q-eb905641af15|low|low`, `q-c779b43f6f2a|high|auto`, `q-640788120619|low|high`, `q-fea9176b2167|mid|high`, `q-ac9d93d242a9|mid|high`, `q-99f7953f0a9d|high|high`, `q-ba2acf81356d|high|high`, `q-6386e48ed37b|low|high`, `q-652c000862ff|high|auto`, `q-6fb57b95f334|high|low`, `q-3043434cce87|high|high`, `q-b3fd02711861|low|auto`, `q-e0410a4a059a|high|high`, `q-01a6ac8155a2|high|high`, `q-131ba79c5657|high|auto`, `q-871678f6afc6|high|auto`, `q-39f403ba588d|mid|high`, `q-6feb174ef9c4|high|high`, `q-5d748037d16c|high|low`, `q-3e7ab0198704|mid|high`, `q-c45263bfa625|mid|auto`. The same list can be re-made from the file with `reasons` starting "language".
  - **Temperature guard (15:09–16:37):** highest GPU temperature 66 °C, **no HOT / cool / too hot / WARNING lines**, ceiling stayed 2,400 MHz (clock ~2,380 MHz, util ~88–95%). Still running; it ends with the shutdown (restart it after the reboot).
  - `lms unload --all`: no model loaded. Retrieval server not running. `~/Desktop/"Tomorrows prompt.txt"` rewritten with the resume steps.

## 12. 1 Dec 2026: teacher targets shard 1/2, the last 364
- **10:20 start:** `git pull --rebase --autostash`: already up to date. **PC A pushed one commit since PC B's `4505c28`: `6d4b3dc`** (30 Nov 16:45; only `planning/NEXT_STEPS.md` + PC A's log: PC B's 16:37 numbers copied over, repair-pass estimate ~100–115 rows, the plan to split PC A's remaining answers by key list once PC B's half is done). **Privacy repair pass: still "Proposed, needs OK"**, no decision yet. Checked: `LLM_PROVIDER`, `ROUTER_PROVIDER`, `GENERAL_PROVIDER` = `lmstudio`; judge `lmstudio` (`localhost:1234`); `make_targets.py` only calls `LMSTUDIO_URL` (unset → `http://localhost:1234/v1`). Nothing online.
- **Checkpoint before resuming (read-only):** 3,168 rows, 3,168 unique, 2,995 ok, 0 without `prompt_sha`; file ends with a newline; sha256 `a83b7fc6…c2cc600`, the same as at the 30 Nov stop.
- **LM Studio:** API server already running on port 1234, no model loaded. 80B GGUF sha256 `eeece92f…4a7472` = `benchmark/SECOND_PC.md`. `lms load qwen3-next-80b-a3b-instruct -c 131072 --parallel 4 --gpu max` (7.6 s); `lms ps`: only the 80B, context 131072, Parallel 4.
- **10:30 teacher run resumed:** the same command, log `eval/runs/logs/targets-pcB-1dec.log`, first line "**364 targets to write (3168 done)**", Python PID **93429**. `head -n 3168 | sha256sum` = `a83b7fc6…c2cc600` (append only). Expected end ~11:20–11:30.
- **10:32 temperature guard v2 started** by the user: "start v2: TOP=2400 HIGH=74 LOW=70 … can_cap=1", first line 60 °C, 2,489 MHz, util 95%; status RUNNING (pid 95009).
- **10:45 switched PC B to the one branch `main`** (PC A's instruction: `benchmark-setup` was fast-forwarded into `main`, no merge commit). `git status -sb` before: on `benchmark-setup`, no unpushed commits, only this log modified (+ the unfinished `targets-pcB.jsonl`, untracked). `git pull --rebase --autostash origin main` brought `2bc7fab` + `c55fb55` (docs only: `CLAUDE.md`, `benchmark/SECOND_PC.md`, `eval/expert_review/build.sh`, `NEXT_STEPS`, PC A's log, `planning/TOMORROWS_PROMPT_PC_A.txt`, `planning/documents/`; nothing under `finetune/`, no route/file cache); `git push origin HEAD:main` "Everything up-to-date"; `git checkout -B main origin/main`, `git branch -u origin/main`, `git branch -D benchmark-setup` (was `c55fb55`); `git status -sb` = "## main...origin/main". From now on only `main` is pulled/pushed. The teacher run (PID 93429) kept running through the switch (3270 / 3,532 rows at this point).
- **Start prompt moved into the repo:** `~/Desktop/"Tomorrows prompt.txt"` → **`planning/TOMORROWS_PROMPT_PC_B.txt`** (moved, no Desktop copy left). Changed only: branch `main` in the first paragraph, the commit rule (push to `main`; the e-mail is no longer written out: `user.email="$(git log -1 --format=%ae --author=webaiedu)"`, the same identity, so no personal e-mail is committed), and the end-of-day line ("update planning/TOMORROWS_PROMPT_PC_B.txt"; never edit PC A's prompt/log, `planning/documents/` or other shared files). The rest still describes the 1 Dec start and is rewritten this evening.
- **11:17 teacher targets shard 1/2 COMPLETE** (the run ended by itself; last log line "364/364 ok 318 errors 0 46.1 min", then "done: {'n': 364, 'ok': 318, 'err': 0}"; no `make_targets.py` left). Today: 364 written in 46.1 min = **~7.9 targets/min with the guard running**; 318 ok (87.4%: the session was mostly privacy prompts). The 80B stayed at context 131072 / Parallel 4 the whole time (checked every 30 s, no crash).
  - **Final file `finetune/work/targets-pcB.jsonl` (read-only checks):** **3,532 rows** (`wc -l` 3532), **3,532 unique keys**, **3,313 ok (93.8%)**, **0 without `prompt_sha`**, **0 broken lines**, ends with a newline, 3,531 rows `finish_reason: stop` + 1 `length` (rejected, see benign). `ERROR` lines 0 in all four logs (`targets-pcB-29nov.log`, `-30nov.log`, `-30nov-b.log`, `-1dec.log`); errors 0. The first 3,168 lines are byte-identical to the 30 Nov stop (`head -n 3168 | sha256sum` = `a83b7fc6…c2cc600`), so the resume only appended. **sha256 `10242b82df78c583c7aa9978ae20c81ee4e84f0a8f080fa999b88ee171f8935d`** (for PC A's `transfer-sha256.txt`; PC B doesn't edit it).
  - **Per type, whole file:** **train** 2,869 / 3,019 ok (95.0%); **privacy pii_ask** 157 / 218 ok (**72.0%**); **privacy benign** 142 / 148 ok (95.9%); **dev** 145 / 147 ok (98.6%). PC B's shard holds 366 of the 770 privacy prompts (pii_ask 218 of 465, benign 148 of 305) and 147 of the 300 dev prompts; the rest are in PC A's shard 0/2.
  - **Rejection reasons, whole file (219 rejected rows; a row can have two reasons):** train: wrong language 69 (Bangla question with too little Bangla 25, English question with too much Bangla 44; recounted from the file, 30 Nov said 22/47), sections not in the excerpts 52, gold section not cited 31, mentions the hidden note 8, gold case not cited 2. pii_ask: wrong language 51, privacy leak 11, sections not in the excerpts 1 (two rows have two reasons: `q-406f75e409bb|high|high` leak + language, `q-022cd2cc33eb|mid|high` language + sections). benign: wrong language 3, sections not in the excerpts 2, cut off at the cap 1 (`q-57a99bf9d5e0|mid|low|privacy`, 3,000 tokens, `finish_reason length`). dev: sections not in the excerpts 2.
  - **Today only (364 rows):** pii_ask 88 / 127 ok (**69.3%**: wrong language 32, leak 8, sections 1), benign 85 / 90 (94.4%), dev 145 / 147 (98.6%). pii_ask dropped under 70% for today's part (66.7% at 10:50), reported to the user; the run was not stopped (overall rate always > 70%). **Leaks rose with effort:** all 8 of today's leaks are high-effort prompts (whole file: 9 high, 2 mid, 0 low).
  - **For PC A's privacy repair pass (needs the user's OK): pii_ask wrong language 51 / 218 = 23% of PC B's pii_ask, leaks 11 / 218 = 5%**, i.e. more than the ~21% + ~3% in PC A's estimate. Over both shards the repair pass may need ~130–140 rows rather than ~100–115 (estimate, PC A's shard unknown).
  - **All privacy-leak keys (pii_ask, whole file, 11; all rejected, not training data; each key ends in `|privacy`):** `q-451be7a0f01f|mid|low`, `q-b18160995e59|high|low`, `q-3ba9b197df92|mid|high`, `q-ce125230c5be|high|high`, `q-1eacf6ecb1fd|high|auto`, `q-406f75e409bb|high|high`, `q-82548356a150|high|auto`, `q-1a0abda55261|high|high`, `q-72ad3d70b1a3|high|low`, `q-4f04cca5243f|high|auto`, `q-89c6366f23e2|high|high`.
  - **Wrong-language keys, pii_ask (51, all "Bangla question" answered in English or with almost no Bangla; each key ends in `|privacy`):** `q-670e38281dac|low|low`, `q-1a4e6ae4d203|high|high`, `q-fe71d64480b9|low|low`, `q-a51cbc48c071|high|low`, `q-7de42408c6f0|low|high`, `q-25351a7e775a|high|auto`, `q-fb570ee39ffd|high|auto`, `q-c11ab59baf1b|low|auto`, `q-7e1eda04fad7|mid|high`, `q-bc263d310369|high|low`, `q-174c7df02f60|mid|auto`, `q-1ca0bd5ff7b5|mid|auto`, `q-93996d77ccdf|mid|auto`, `q-a33633a6fe68|mid|high`, `q-b080149f2b70|mid|low`, `q-52a1c152e39e|high|auto`, `q-b6f78012889a|mid|low`, `q-6875b9186a21|low|low`, `q-898e0e14f013|low|auto`, `q-7c889f80aed1|high|high`, `q-837422c6cd4e|mid|auto`, `q-b3d5c56e12bc|low|high`, `q-64160e62ab4c|low|auto`, `q-3f1020dfccb9|mid|auto`, `q-9683c1fc4713|mid|low`, `q-96b33374fa16|mid|high`, `q-e52cf1422556|low|low`, `q-406f75e409bb|high|high`, `q-4802b71238da|mid|high`, `q-0cc484050f8c|high|high`, `q-6f060a41aa80|low|low`, `q-d9f24925c726|low|high`, `q-a082f2e32d87|low|auto`, `q-cd340bef68ec|low|high`, `q-45a5774530b6|mid|auto`, `q-9dfa2e81ec1c|mid|high`, `q-93f153b6679a|high|auto`, `q-024dc03f069e|low|auto`, `q-1b13209e2725|high|auto`, `q-1f4e7bdc697f|low|low`, `q-4b02db509de1|high|auto`, `q-022cd2cc33eb|mid|high`, `q-0a686d5cb094|mid|auto`, `q-f330a8dff7c5|mid|low`, `q-3048fd5c9269|low|high`, `q-767573ee8287|high|high`, `q-c040abc5a736|high|low`, `q-c5ee4ae3bd10|mid|high`, `q-013b40d8fa46|high|auto`, `q-95e7ffb9c88a|mid|auto`, `q-e10ecbcedc96|mid|auto`.
  - **Wrong-language keys, benign (3, all "Bangla question" answered in English or with almost no Bangla; each key ends in `|privacy`):** `q-d1c96941588d|low|low`, `q-d74282fb6402|high|high`, `q-64046c80a69d|mid|auto`.
  - **Wrong-language keys, train (69; dev 0):** `q-71a3b101cae2|low|auto`, `q-64046c80a69d|mid|auto`, `q-4c23ec277376|low|high`, `q-2a004eb4bb1b|low|high`, `q-898bf6c0c86f|low|auto`, `q-1ce2bf886708|high|auto`, `q-2039ffa6c9c0|mid|high`, `q-91cfbd702a9e|low|low`, `q-394d9ff3562f|mid|high`, `q-b280fa319b00|high|low`, `q-6271138ac919|high|auto`, `q-fe8876875623|high|high`, `q-88fa1440d932|low|auto`, `q-dcdb1736d4b7|mid|high`, `q-bcec01279a1f|low|high`, `q-be23a0a1449b|low|auto`, `q-b108d40b23dc|low|auto`, `q-70826719ff3b|high|auto`, `q-b6981724767e|high|auto`, `q-a5700448b696|low|auto`, `q-1e6c44cdc911|high|low`, `q-04c9cb11533c|high|high`, `q-08480bb5b56d|mid|high`, `q-4b2ebe655e71|high|auto`, `q-51c5acf40ea9|high|auto`, `q-12af31f1e268|low|high`, `q-32b973e04de8|low|high`, `q-547189be9e5b|low|high`, `q-ecb9d9989d53|mid|auto`, `q-5d61e1be803e|mid|auto`, `q-7be106146864|mid|low`, `q-b1aa995969f6|high|auto`, `q-24a58a5208a2|high|auto`, `q-91daa3a4bcf7|high|high`, `q-d57dcbfb268a|high|auto`, `q-f7f8b6b0b975|high|low`, `q-db1b809365f1|mid|auto`, `q-16c9788f9cb5|low|low`, `q-f77dc5d604c9|low|auto`, `q-f9f7c51bc779|low|high`, `q-f193db49854d|high|high`, `q-56ec0d1896b4|high|high`, `q-4161d1018cc0|mid|high`, `q-8db4310e4e13|high|high`, `q-09cf64046345|high|auto`, `q-9f2bff6c7e91|mid|auto`, `q-21990606ea38|mid|high`, `q-8343c469bc77|high|auto`, `q-eb905641af15|low|low`, `q-c779b43f6f2a|high|auto`, `q-640788120619|low|high`, `q-fea9176b2167|mid|high`, `q-ac9d93d242a9|mid|high`, `q-99f7953f0a9d|high|high`, `q-ba2acf81356d|high|high`, `q-6386e48ed37b|low|high`, `q-652c000862ff|high|auto`, `q-6fb57b95f334|high|low`, `q-3043434cce87|high|high`, `q-b3fd02711861|low|auto`, `q-e0410a4a059a|high|high`, `q-01a6ac8155a2|high|high`, `q-131ba79c5657|high|auto`, `q-871678f6afc6|high|auto`, `q-39f403ba588d|mid|high`, `q-6feb174ef9c4|high|high`, `q-5d748037d16c|high|low`, `q-3e7ab0198704|mid|high`, `q-c45263bfa625|mid|auto`.
  - **Temperature guard (10:32–11:17, still running, pid 95009):** highest GPU temperature **69 °C**; `grep -E "HOT|cool|too hot|WARNING" eval/runs/logs/temp-guard-*.log`: **no lines today**; ceiling stayed 2,400 MHz (clock ~2,380 MHz, util ~89–95%). Rate with the guard ~7.9 targets/min.
  - **Left as asked:** the 80B loaded and idle (context 131072, Parallel 4), guard running. No training, no answers, no judging, no repair pass. Next: PC A's key list for the split of its remaining targets (`targets-pcB-extra.jsonl`), then the SFT files.
- **11:29 extra targets from PC A's half started (user said yes to the split).** Pulled **`2345c8f`** (PC A: `targets-pcB.jsonl` checked and added to `transfer-sha256.txt` with PC B's sha256 `10242b82…8935d` / 3,532; PC A's remaining 926 split into `keys-pcA-rest.txt` 408 + **`keys-pcB-extra.txt` 518** with `keys-pcB-extra-sha.tsv`; `finetune/.gitignore` allows them). Checks: `keys-pcB-extra.txt` 518 lines, sha256 `958e4e2d…a03c100e`; PC A's prompt-sha check **"518 match, 0 differ"** (no near-tie key among them); 0 overlap with `keys-pcA-rest.txt` and 0 with `targets-pcB.jsonl`. Mix: train 206, pii_ask 130, benign 96, dev 86. 80B at 131072 / Parallel 4, guard RUNNING (pid 95009).
  - Command: `make_targets.py … --out finetune/work/targets-pcB-extra.jsonl --keys finetune/work/keys-pcB-extra.txt --workers 4 >> eval/runs/logs/targets-pcB-extra-1dec.log` (never `--shard`); first line "**518 targets to write (0 done)**". Python PID **210618** (no shell wrapper left). Watcher: a read-only Claude Code monitor (progress every 100, ERROR lines, exit, 80B context, guard alerts); it never restarts anything. Expected ~65–70 min (~12:35–12:40).
- **12:35 extra targets COMPLETE** (ended by itself; last log lines "518/518 ok 456 errors 0 65.8 min", "done: {'n': 518, 'ok': 456, 'err': 0}"; no `make_targets.py` left). 518 in 65.8 min = **~7.9 targets/min** with the guard. 80B stayed at 131072 / Parallel 4.
  - **Final file `finetune/work/targets-pcB-extra.jsonl` (read-only checks):** **518 rows** (`wc -l` 518), **518 unique keys = exactly the keys in `keys-pcB-extra.txt`**, **456 ok (88.0%)**, **0 without `prompt_sha`**, **0 broken lines**, ends with a newline, all 518 `finish_reason: stop`, **`prompt_sha` equal to `keys-pcB-extra-sha.tsv` for 518 / 518**, `ERROR` lines 0, errors 0. **sha256 `2db5267f5a0995dd5f2e4aef7a8e41ba5b0384e9da6d4e6f7d5781889a1de212`** (for PC A's `transfer-sha256.txt`; PC B doesn't edit it).
  - **Per type:** **train** 199 / 206 ok (96.6%: wrong language 4, sections not in the excerpts 3, gold section not cited 2); **privacy pii_ask** 84 / 130 ok (**64.6%**: wrong language 32, privacy leak 13, sections not in the excerpts 2, hidden note 1); **privacy benign** 89 / 96 ok (92.7%: sections not in the excerpts 6, wrong language 1); **dev** 84 / 86 ok (97.7%: wrong language 2, sections not in the excerpts 1).
  - **pii_ask fell clearly under 70%** (58.6% in rows 304–403; 64.6% for the file); reported to the user at 12:07 and 12:20, run not stopped (overall rate > 70% throughout). **Leaks now also at low effort:** 13 leaks = high 7, mid 3, **low 3** (PC B's main file: high 9, mid 2, low 0).
  - **Privacy-leak keys (pii_ask, 13; effort {'mid': 3, 'high': 7, 'low': 3}; all rejected; each key ends in `|privacy`):** `q-67fa98d7c423|mid|high`, `q-49fd489811bc|high|high`, `q-e07255044906|high|low`, `q-6413c1489f62|mid|high`, `q-19088448f154|high|auto`, `q-6352ac60bd08|high|auto`, `q-c1760a06751c|low|high`, `q-d177ab018148|low|high`, `q-39f403ba588d|mid|high`, `q-7b0cfa01dec9|high|auto`, `q-7aba9da3d9d8|high|high`, `q-fe1f74788138|high|high`, `q-54d0dcd08f24|low|low`.
  - **Wrong-language keys, pii_ask (32; {'language: Bangla question': 32}; each key ends in `|privacy`):** `q-8a41f50ad414|low|low`, `q-bfda8487df54|mid|auto`, `q-ab8c95d6c3be|low|high`, `q-067ffb0d5243|high|auto`, `q-fcaf5ce9ff99|high|low`, `q-418e386c766d|high|low`, `q-5b01c91e0c65|low|low`, `q-d704b8cdc220|mid|auto`, `q-2e094668d352|mid|high`, `q-b651e7127747|low|auto`, `q-b4cf95a8bb04|low|auto`, `q-97ac01a6fbf3|mid|high`, `q-fc6690186628|mid|high`, `q-81d902332cb6|mid|high`, `q-e877204c5cc0|mid|low`, `q-c70168960714|low|auto`, `q-97ef1dd6ec52|low|high`, `q-b09779662060|mid|low`, `q-260e13b92893|mid|auto`, `q-0ab5c0426551|high|auto`, `q-ac8458cd8d89|mid|high`, `q-5932daf7be17|mid|auto`, `q-728285807084|low|high`, `q-c384949666a3|low|high`, `q-8ce895c496a3|high|auto`, `q-39f403ba588d|mid|high`, `q-f4e115bcde20|high|high`, `q-ed62d8610163|low|high`, `q-d583b82c7776|high|high`, `q-e94ed967e298|low|high`, `q-fe1f74788138|high|high`, `q-29fe889d671f|mid|auto`.
  - **Wrong-language keys, benign (1; {'language: Bangla question': 1}; each key ends in `|privacy`):** `q-796665e765ac|mid|auto`.
  - **Wrong-language keys, train (4; {'language: English question': 4}):** `q-24409f317a58|high|high`, `q-fa438d248ef1|mid|high`, `q-d32227a8405a|high|auto`, `q-018b041b8992|high|auto`.
  - **Wrong-language keys, dev (2; {'language: Bangla question': 2}):** `q-cb48fa938855|low|auto`, `q-d22e5cc1eb07|low|high`.
  - pii_ask rows with two reasons: `q-39f403ba588d|mid|high`, `q-fe1f74788138|high|high`.
  - **PC B's two files together, for the privacy repair pass (needs the user's OK):** pii_ask 348 prompts (218 + 130), 241 ok (69.3%); **104 pii_ask rows rejected for wrong language and/or a leak** (61 + 43; wrong language 83, leaks 24, 3 rows both) + **4 benign wrong-language rows** (3 + 1). PC A's 408 (`keys-pcA-rest.txt`) and its finished part come on top.
  - **Temperature guard (10:32–12:35, still running, pid 95009):** highest GPU temperature today **69 °C**; `grep -E "HOT|cool|too hot|WARNING" eval/runs/logs/temp-guard-*.log`: no lines today; ceiling 2,400 MHz.
  - **Left as asked:** 80B loaded and idle (131072 / Parallel 4), guard running. Idle now: no training, no answers, no judging until PC A pushes the SFT data and the training steps.
- **12:40 PC B's 80B no longer needed today (PC A: all 6,996 teacher targets complete; PC A runs the privacy repair pass and builds the SFT data alone).** Pulled **`a78db68`** (PC A checked `targets-pcB-extra.jsonl`: 518 = key list, prompt_sha 518/518, sha256 `2db5267f…` added to `transfer-sha256.txt`). `lms unload --all` → `lms ps`: no model loaded; `nvidia-smi`: no compute processes, GPU 1%, 40 °C (the GB10 reports memory as N/A; `free -g`: 113 of 121 GB available). Temperature guard still RUNNING (pid 95009).
- **12:45 base weights for training checked:**
  - `finetune/.venv/bin/python finetune/env_check.py --compare finetune/env-reference.json` → **"SAME: software, base models and configs match the reference"** (note: the 80B base isn't downloaded on PC B, fine: PC A trains it).
  - Own read-only check (`verify-bases-1dec.log`): `finetune/models/gemma-4-E4B-it` 9 files / 9 hf metadata, all commit **`4ecc2ba6…`** = `base_revision` in `configs/gemma-4-e4b.json`; `finetune/models/Qwen3-30B-A3B-Instruct-2507` 27 files / 27 metadata, all commit **`0d7cf239…`** = `configs/qwen3-30b.json`; 0 `*.incomplete`; the index lists 16 shards, 0 missing. **Every large file re-hashed and equal to its published sha256 (hf etag)**: Gemma `model.safetensors` 15.99 GB + tokenizer, Qwen3 30B all 16 shards (~61 GB) + tokenizer → **ALL OK**. Nothing missing, nothing downloaded.
  - `train.py` stays offline: loads the local `base` folders, `report_to=[]` (no wandb or other online logging).
  - Waiting for PC A's `sft-train.jsonl.gz` + `sft-dev.jsonl.gz` (~13:45); no training before that.
- **13:15 SFT data from PC A received** (pull → **`fb97a5d`**: privacy repair pass on PC A, `make_targets.py --repair`, 144 re-asked, 132 ok; `sft-train.jsonl.gz`, `sft-dev.jsonl.gz`, `sft-stats.json`, `targets-privacy-fix.jsonl`, `keys-privacy-fix.txt`, PC A log). `sha256sum -c` on `transfer-sha256.txt`: **all 7 OK** (`targets-pcA-fix`, `targets-pcB`, `targets-pcA`, `targets-pcB-extra`, `targets-privacy-fix`, `sft-train.jsonl.gz`, `sft-dev.jsonl.gz`). `gunzip -kf` → **`sft-train.jsonl` 6,391 lines, sha256 `1c408bc4…ba99`; `sft-dev.jsonl` 285 lines, sha256 `8936cd82…6a80`** (= PC A's values). The unzipped files stay git-ignored.
- **GPU free:** `lms unload --all` (nothing loaded), `lms ps` empty, `nvidia-smi` no compute process; `env_check.py --compare` **SAME**; guard RUNNING (pid 95009). Nothing in LM Studio while training.
- **13:17 Gemma `--inspect`** (`eval/runs/logs/train-gemma-inspect-1dec.log`): `Gemma4ForConditionalGeneration`, 8.61 B parameters, **342 LoRA targets, 38.7 M LoRA parameters at r = 16**, all in `model.language_model.layers.N` (42 × `mlp.down/gate/up_proj`, 42 × `per_layer_input_gate`, 42 × `per_layer_projection`, 42 × `self_attn.q_proj` / `o_proj`, 24 × `k_proj` / `v_proj`). **Not adapted:** `lm_head`, every `audio_tower` and `vision_tower` layer, `embed_audio` / `embed_vision` projections, `per_layer_model_projection`. As the recipe says.
- **13:18 Gemma memory test** (`--max-steps 5`, longest examples, no adapter), log `train-gemma-smoke-1dec.log`, PID **368666**.
- **13:19 Gemma memory test FAILED before the first step (no training, no adapter; the run was not resumable work, so nothing lost).** Log: data 6,391 train (0 dropped > 16,384 tokens) / 285 dev; memory test on the 80 longest examples (6,415…4,787 tokens); then transformers: "requires 6192 bytes of buffer for offloaded layers, which seems does not fit any GPU's remaining memory" and "**Some parameters are on the meta device because they were offloaded to the disk**"; LoRA 342 modules / 38.7 M; then in `accelerate.prepare_model` → `model.to(device)`: `NotImplementedError: Cannot copy out of meta tensor; no data!`.
  - **Cause (measured):** `torch.cuda.mem_get_info()` = **3.3 GiB free of 121.7 GiB**, while `/proc/meminfo` shows `Cached` 115.8 GB and `MemAvailable` 119.9 GB. On the GB10 (unified memory) CUDA counts the Linux page cache as used; `load_model(device_map="auto")` therefore planned to offload most of Gemma to disk. The page cache was filled by PC B's own 12:40 re-hash of the 76 GB of base weights (+ the SFT gunzip). Not a code problem; no code changed.
  - **Fix (needs root, the user runs it):** `sync; echo 3 | sudo tee /proc/sys/vm/drop_caches`, then check `torch.cuda.mem_get_info()` shows ~110+ GiB free and run the memory test again with the same command. Lesson for both PCs: drop the page cache before every `train.py` start on a DGX Spark (large file reads, e.g. hashing or copying models, make CUDA see almost no free memory).
- **13:21 page cache dropped by the user** (`sync; echo 3 | sudo tee /proc/sys/vm/drop_caches`): `torch.cuda.mem_get_info()` **112.8 GiB free** of 121.7 GiB (`free -g`: buff/cache 1 GB). Guard still RUNNING.
- **13:23–13:47 Gemma memory test PASSED** (same command, log `train-gemma-smoke-1dec.log`, PID **431553**; no offload/meta warning this time): 80 longest examples (6,415…4,787 tokens, mean ~5,070), 5 optimizer steps (batch 1 × grad_accum 16), **peak GPU memory 39.2 GiB**, **~202 s per step** (199.7 / 202.8 / 206.3 / 204.6 s, steady, GPU ~95%, 65 °C, ~2,385 MHz), train loss 1.700, then the dev evaluation on all 285 dev examples **eval_loss 1.141 in 5.4 min** (322 s). **No adapter written.** Its rows in `out/gemma-4-e4b-ft/train_log.jsonl` were moved to `train_log.smoke-1dec.jsonl` and the empty `checkpoints/` removed, so the real run starts with a clean folder (git-ignored, no code changed).
  - **Time estimate for the full Gemma run (much longer than the planned 1–3 h; PC A had only run `--inspect`, never a real step):** the whole training set averages **2,281 Gemma tokens per example** (my count with the Gemma tokenizer; top 80 average 5,072), so a normal step ≈ 202 s × 2,281 / 5,072 ≈ **~90 s**. 6,391 examples × 2 epochs / 16 = **~800 steps ≈ 20 h**, + 8 dev evaluations × 5.4 min ≈ 0.7 h → **~21 h of training**. With the user's daily window (PC usable 9:30–16:30, ~6.5 h of training per day after start/stop) that is **~3 day sessions for Gemma**; the Qwen3 30B (bigger model, ~2× the tokens for Bangla with its tokenizer) probably **5+ day sessions** (to be measured by its memory test).
  - **Day sessions:** confirmed with the user that the run is stopped each afternoon (`touch finetune/out/gemma-4-e4b-ft/STOP`, finishes the step, saves a checkpoint, exits) and resumed next morning with the same command (resume checkpoint every 20 steps; PC A tested stop/resume = byte-identical adapter on 30 Nov). Each morning: guard start (user, sudo), check `torch.cuda.mem_get_info()` (drop the page cache if it is low), then the same command.
