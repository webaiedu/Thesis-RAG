# Thesis research log: PC A

PC B keeps its own log, `planning/THESIS_LOG_PC_B.md`. Each PC writes only its own file.

A running record of what we did, why, and what we found, written for the thesis (Methods, Results, Threats to validity). **Append only:** new entries go at the top of "Timeline"; never rewrite old entries. Correct them with a dated note instead. Every number points to the file it comes from.

- **Thesis:** *Privacy Driven AI Protection: Safeguarding Sensitive Information in RAG Systems Using Multi-Layer Filtering* (decided 23 Nov 2026).
- **System:** AinSutro (formerly Ainkhoj), a RAG chatbot for Bangladesh law (Bangla + English).
- **Human-scoring tool:** AinSutro Scoring Page.
- **Last updated:** 30 Nov 2026, 16:45 (PC A).

---

## 1. Thesis at a glance
- **Question:** how well does a local RAG legal assistant answer Bangladesh-law questions (Bangla and English, text and uploaded documents), and how do fine-tuning and a multi-layer privacy filter change its accuracy and its leakage of sensitive data?
- **System under test:** Ainkhoj. Retrieval with bge-m3 over 9 law domains in ChromaDB; an LLM router; an answer LLM run locally in LM Studio. See `CLAUDE.md`.
- **Models compared (base, before fine-tuning):** Gemma 4 E4B, Qwen3 30B (A3B), Qwen3-Next 80B (A3B). All are Q4_K_M, local, temperature 0. **Only the best is fine-tuned; the team decides.**
- **Automatic judge:** Qwen3-Next 80B with a fixed rubric `j1` (`eval/config.json`, hash `aebea71088b8`). It is also one of the answer models, so it may favour its own answers. This is checked against human and Claude ratings.
- **Privacy part:** canary-based leakage tests and filter layers; see `planning/PRIVACY_PLAN.md`.
- **Hardware:** two NVIDIA DGX Spark (128 GB unified memory). PC A: Gemma, the 80B, the judge, human-scoring tooling. PC B: Qwen3 30B.
- **Cost:** everything is free and local (LM Studio, open models, Google Apps Script/Sheets). No paid APIs.

---

## 2. Timeline (newest first)

### 2 Dec 2026, 16:36 (PC A): stopped for the day (user: "stop for today, push, update the prompt")
- Checked: nothing running (no eval, no training, no retrieval server), LM Studio has no model loaded, mem guard running; everything pushed (`d9a046d`, `98f2506`), `main` = `origin/main`. Not committed on purpose: the user's own `README.md` edit, `eval/data/human/question_reviews.jsonl` (untracked, not mine), `eval/runs/logs/` (local logs).
- Start prompt for 3 Dec written (`planning/TOMORROWS_PROMPT_PC_A.txt`): user runs temp guard + drop_caches first; Claude first asks the user to confirm the order (Scoring Page → Gemma training → add-on judging → 30B training) and when to retry the 30B loop answer; then the Gemma memory test and training day 1.

### 2 Dec 2026, 16:33 (PC A): 80B add-on COMPLETE (864); all add-on answers done except one 30B loop; stopped for the day
- **80B add-on answers (PID 500396, 13:13–16:32):** B0 file-only 324, B0 Banglish 324 (1 LM Studio "Content-only format" error at 15:29, saved on try 2), N0 file-only 108, N0 Banglish 108; **864 / 864, 0 errors, 0 cut saved, nothing redone longer**; caches unchanged ("caches unchanged (OK)", chain's own check). User at 16:28: "let it finish" (instead of the 16:30 stop); it ended 16:32.
- **Run-config git:** the B0 file-only run records `408bf48`, the other three `c5a72dd` (the 30B commit made in between); `git diff 408bf48 c5a72dd -- backend/src retrieval eval/config.json eval/data` is empty, so the code, config and test sets are identical; `dirty: false` everywhere.
- **Add-on before-runs, all three models:** Gemma 864 / 864, 30B **863 / 864** (`N0|bl-a0b626e75078|mid|mid|auto|general` loops, retry later like PC B, user), 80B 864 / 864. Not judged yet (judging after the Gemma training, user).
- **Speed (for planning):** the 80B took ~3 h 20 min for 864 (B0 file-only ~70 min incl. pilot, B0 Banglish ~90 min, N0 ~40 min); the 30B ~3 h incl. restarts; Gemma 50 min. The 80B did NOT loop on Banglish without RAG (0 cut), unlike the 30B (28 cut events).
- **Stopped for the day:** watcher ended with the chain; LM Studio: all models unloaded; retrieval server stopped (PID 106522); mem guard + temp guard still running (temp guard stops at shutdown). Memory 106 GB available.

### 2 Dec 2026, 14:00 (PC A): git push fixed (token instead of VS Code)
- The push of `c5a72dd` hung 15 min: this PC has no git credentials of its own; pushes used VS Code's askpass, which stopped answering after this morning's reboot (no popup; `Git: Push` in VS Code did nothing). Push stopped by PID (515507, helper 515509); nothing lost.
- **Fix (user):** GitHub fine-grained personal access token (free; only Thesis-RAG; Contents read/write; Metadata read-only is GitHub's fixed default), `git config --global credential.helper store` (`~/.git-credentials`, mode 600), pushed from a normal terminal: `408bf48..c5a72dd main -> main`. Test from Claude's shell: `git push --dry-run` OK, so later pushes work without VS Code. Token expires after ~90 days.

### 2 Dec 2026, 13:15 (PC A): 30B add-on 863 / 864 (one repeatable loop); 80B add-on answers started
- **N0 30B Banglish (after the 12:42 restart):** the 12:42 loop key `bl-28e7aef29827` mid/auto **recovered** when batched (saved complete). Try 1: 92 written, 2 errors (`bl-ab17f36918b8` low/auto cut at 6,000; `bl-a0b626e75078` mid/auto cut at 12,000); try 2: `bl-ab17f36918b8` saved, **`N0|bl-a0b626e75078|mid|mid|auto|general` cut at 12,000 again (3rd time) → repeatable loop, not saved.** Chain: "STOP: N0/qwen3-30b-banglish has 107 / 108".
- **30B add-on total: 863 / 864** (B0 file-only 324, B0 Banglish 324, N0 file-only 108, N0 Banglish 107); every saved answer complete; `cut.jsonl` of N0 Banglish: 28 cut events. **Finding for the thesis:** the 30B writes very long or looping answers on **Banglish without RAG** (17 + 5 redone longer in this run alone), not seen with RAG or with Gemma.
- Route/file caches unchanged vs git (checked by hand; the chain stopped before its own check).
- **13:13 80B started by hand** (the 80B-only chain stopped, as designed, because the 30B chain never wrote ALL DONE): `lms unload --all`, 80B loaded at 131072 / Parallel 4, `addon-80b.sh` (PID 500396, log `addon-80b-2dec.log`); stop at 16:30 (user).
- **Open (user):** the one 30B answer. PC B precedent (25 Nov, `q-14413599c3f5`): retried until saved, finally in a batch of 2, no code/cap change.

### 2 Dec 2026, 12:43 (PC A): 30B add-on: one probable loop (not saved); chains restarted
- 30B B0 Banglish DONE 12:22 (324; 0 errors; 3 cut answers redone longer, all saved complete); N0 file-only DONE 12:32 (108, 0 errors).
- **12:42 N0 Banglish pilot: 14 written, 1 error:** `N0|bl-28e7aef29827|mid|mid|auto|general` cut at 3,000, 6,000 and 12,000 tokens (finish_reason length) → not saved (protocol v1.1: still cut → errors.jsonl). Most likely a repetition loop, like PC B's `q-b2435167e8e5` (25 Nov), which broke when retried batched with other requests. The pilot rule stopped the 30B chain; the waiting 80B-only chain then stopped too ("30B chain ended without ALL 30B ADDON DONE"), as designed.
- **12:42 restarted both** (same scripts, resume): 30B chain (finished parts skipped; N0 Banglish 14 done, 94 to do with 4 workers, so the looping key is retried batched; 2 tries), 80B-only chain waiting again. If the key still loops: the chain stops at 107/108 and the user decides (no code or cap change without the user).

### 2 Dec 2026, 12:18 (PC A): time re-estimated; user chose option 3: stop 16:30, judging after the Gemma training
- **Re-estimate (measured):** the 30B is 2.5–4× slower than Gemma on the add-on sets (B0 file-only ~60 min, B0 Banglish ~60 min), not 2.2×. So: 30B ends ~12:55, 80B answers ~3.5–4 h (~16:30–17:00), judging 2,592 answers ~2–2.5 h → ~19:00–19:30: does not fit the day.
- **User decision (option 3):** stop at **16:30**; no judging today. Order: 80B add-on answers (today; any rest later) → all add-on B0 answers onto the **Scoring Page** → **Gemma training** → **80B judging of all 12 add-on runs** → **30B training**. The user wants to be **asked to confirm this again on 3 Dec morning** (written at the top of the start prompt and in Claude's memory).
- **Done:** watcher stopped first, then the waiting judge chain `addon-rest-2dec.sh` (PID 352070, still only waiting; nothing had run) stopped by exact PID and logged; replaced by **`eval/runs/logs/addon-80b-only-2dec.sh`** (same wait + 30B checks + 80B load + `addon-80b.sh`, **no judging**). A 16:28 reminder is set to stop the run (watcher → chain → runner by PID; the runner appends one complete line per answer, so a stop loses only the ~4 answers in flight, redone on resume).

### 2 Dec 2026, 12:05 (PC A): decisions (user): all training on PC A, 80B not fine-tuned, add-ons finished today, Gemma tomorrow
- **User:** PC B is down (memory + temperature), so **all fine-tuning runs on PC A**; **no 80B fine-tuning for now**; t-test / p-value to explain why; make sure temperature, memory and other problems cannot occur during training.
- **Decided (user answers):** (1) **finish all add-ons today** (80B answers + judging), **Gemma training starts tomorrow** (2) **day sessions only** (stop 16:30, resume next morning) (3) **keep 2 epochs** (4) **p-value test: plan now, run later** (after the human scoring, as decided 1 Dec).
- **Estimates given:** Gemma ~21–23 h (PC B measurement: ~90 s/step, ~800 steps, + dev evals) = ~3–4 day sessions; 30B ~45–65 h (rough, ~2× Bangla tokens; memory/speed test first) = ~7–10 day sessions.
- **Training safety, every run:** user starts the temp guard + drops the page cache (sudo); GPU alone (LM Studio unloaded, retrieval stopped, nothing answering/judging); memory test (5 steps, longest examples) before each full run; mem_guard (85/92/96%) + memwatch (STOP < 8 GB, SIGTERM < 4, SIGKILL < 2) + systemd-run cap; checkpoint every 20 steps, STOP file at 16:30; watcher reports loss, s/step, memory, temperature.
- **Statistics plan written before any comparison:** **`planning/STATS_PLAN.md`** (H1 80B vs 30B, H2 80B vs Gemma, H3/H4 fine-tuned vs base 80B, H5 before/after; `eval/stats.py`; primary metric judge correctness; decision by the 95% CI vs a margin δ = 0.25, proposed; a non-significant p alone is not "equal"; human + Claude scores must agree; compute is stated as the main reason). Linked from `finetune/README.md`.
- **Chain for the rest of today:** `eval/runs/logs/addon-rest-2dec.sh` (started 12:03, waits for the 30B chain): unload, 80B at 131072 / Parallel 4, `addon-80b.sh` (ADDON_RUNS section 3, same checks, caches must not change), then judging of all 12 add-on runs with the same 80B (section 4; reports only, no compare). Log `addon-judge-2dec.log`. Estimate: 80B answers ~2.2 h, judging ~2 h → end ~16:30–17:00.
- **30B add-on:** 11:13 one LM Studio error on `bl-082fb7f09680` (low/high) "output that does not match the expected Content-only format" (new; not seen in earlier runs); the pilot stopped the chain as designed (44 / 1 error); restarted 11:18 (PID 243383), the retry answered it normally. No broken answer saved.

### 2 Dec 2026, 10:11 (PC A): PC B still down; nothing is only on PC B; 30B add-on runs started on PC A
- **PC B** still stuck at boot (user); may be out for days.
- **Checked (read-only): no thesis file exists only on PC B.** In git on PC A: 30B B0 (law 3,285 + files 684) and N0 (law 1,095 + files 228) answers + judgments; `eval/data/train.jsonl`; `targets-pcB.jsonl` + `targets-pcB-extra.jsonl` (`transfer-sha256.txt`: all 7 OK); SFT data and all base weights are on PC A. Only on PC B (minor, git-ignored): its log entries after 1 Dec 13:47 (Gemma start + freeze), the partial Gemma run (restart from scratch anyway), raw `eval/runs/logs/*.log` (numbers already in PC B's log).
- **30B GGUF sha256 needs no report from PC B:** PC B's log (setup table) and `benchmark/SECOND_PC.md` already record `88168cc3…886d8`; PC A's file re-hashed today = same. So the 30B add-on runs go on PC A (user approved).
- **Prepared:** mem guard running (autostart worked, 4% used); temperature guard started by the user (10:10, v2, pid 108948); LM Studio server started (`llmster` was not running after the reboot); 30B loaded `qwen/qwen3-30b-a3b-2507` at 131072 / Parallel 4 (router from cache, 513/513, as on PC B); retrieval server up (9 domains, log `retrieval-2dec.log`); chain `eval/runs/logs/addon-30b.sh` = `addon-gemma.sh` with `--models mid`, the 30B check, `qwen3-30b-*` out folders, and a before/after sha256 check of route/file caches. `README.md` has an unrelated user edit (not in the runner's dirty check: `backend/src`, `retrieval/` only).
- **Estimate:** Gemma took 50 min for 864; 30B ~1.5–2 h. Started on the user's go (log `eval/runs/logs/addon-30b-2dec.log`).

### 1 Dec 2026, 15:40 (PC A): system-wide memory guard for both PCs (user)
- **User:** a guard so that neither PC can go above 80% memory. Answered: a hard 80% limit would stop the 80B training every time (its first step on the longest examples ran at ~80%, 97 / 121 GB, normal use); recommended three levels instead (configurable).
- **New `benchmark/mem_guard.sh`** (start|stop|status|autostart on/off; no sudo; like `temp_guard.sh`): every 5 s, share of memory in use = 100 − MemAvailable/MemTotal. **≥ 85%**: STOP file for every running `finetune/train.py` (its config's `out`; clean, resumable); **≥ 92%**: SIGTERM to every GPU process (`nvidia-smi --query-compute-apps`) and training process; **≥ 96%**: SIGKILL to them at once. Each level once per episode (reset below 80%); log `eval/runs/logs/mem-guard-<host>-<date>.log` (a line a minute + every action). Targets GPU processes because on the Spark their GPU memory does not show in RSS.
- **Tested** (dry run, thresholds 1/2/3%, fake `finetune/.venv/bin/python … finetune/train.py --config configs/gemma-4-e4b.json`): found the process, the right STOP folder (`finetune/out/gemma-4-e4b-ft`), all three levels logged, nothing done (dry run).
- **Started on PC A** and **autostart on** (user crontab `@reboot sleep 60 && bash "…/benchmark/mem_guard.sh" start`; path quoted because PC B's folder has a space). `finetune/memwatch.sh` stays as the per-run watchdog.

### 1 Dec 2026, 15:30 (PC A): stopped for the day (user); PC B stuck at the NVIDIA logo
- **80B test (c) stopped 15:29** (user: stop for today): memwatch 694800 first (`kill`), then run 690486 by exact PID (SIGTERM, still in the first step after 30 s → SIGKILL; a memory test writes no adapter, nothing lost). State at the stop: all weights loaded, LoRA 348 modules / 24.6 M, step 1 of 2 on the 32 longest examples (14,952–16,364 tokens) still running after ~4.5 min at GPU 94 %, 56 °C; available memory steady at **23 GB** (97 GB used) during the step. transformers warned: "`causal_conv1d_fn` is falling back to its reference PyTorch implementation because `causal_conv1d` is not installed … much slower". No speed figure yet. Memory back to 116 GB available.
- PC A at the stop: nothing running, no model loaded, retrieval server stopped, guard running (stops at shutdown). `planning/TOMORROWS_PROMPT_PC_A.txt` and `planning/NEXT_STEPS.md` ("State at 1 Dec 15:35") updated.
- **PC B (user):** stuck at the NVIDIA logo after the freeze; advice given (wait, hard power-off, recovery mode / ssh check).

### 1 Dec 2026, 15:25 (PC A): model loading needed far more memory than the model (root cause found and fixed); 80B loads
- **15:02 80B test (b) stopped by PC A at 11% loaded** (PID 651869, SIGTERM; user had asked to make sure nothing breaks): system memory grew ~1.8 GB per 1% of weights (used 49 → 69 GB from 2% to 10%), i.e. ~230 GB for the whole model; it would have frozen PC A like PC B. Memory back to normal at once (9 GB used). Note: the `systemd-run` cap showed only 2 GiB for the process: **GPU (unified) memory is not charged to the cgroup**; `memwatch.sh` is the real protection.
- **Diagnosis (partial loads, safe):** 2 of 48 layers: experts really are 4-bit (`Linear4bit`, uint8), 0.77 GiB per layer → ~38–40 GiB for the whole model; peak = final (no bf16 copies kept). 8 layers: PyTorch allocated 7.5 GiB, max reserved 13.5 GiB, but **system memory 9 → 52 GB during loading and back to 25 GB right after**; `expandable_segments` changed nothing (so not PyTorch's cache). Cause: transformers 5 opens every safetensors shard with **mmap** at the start (`modeling_utils`, `safe_open(..., backend="mmap")` for all shards) and closes them only at the end; the read pages stay counted as used until then. **The 30B in bf16 had the same problem:** full load killed by PC A's kill switch at 13.8 GB available (peak used 110.8 GB); PC B's 30B training would have crashed.
- **Fix (`train.py`, all models; same bytes, only the reading method):** `read_weights_with_pread()` makes transformers read each tensor with **pread** (its own MPS/Windows path) instead of mmap. Measured: 8 layers of the 80B peak **21 GB** (was 52), 42 s (was 145 s); **full 30B bf16 load: peak 67 GB used, ≥ 57.6 GB available, 66 s** (was > 110 GB). Also `load_model()` now loads onto the single GPU (`device_map={"": 0}`) instead of "auto", so a full page cache can no longer make transformers silently offload to disk (PC B's 13:19 failure). `memwatch.sh`: immediate SIGKILL below 2 GB available.
- **80B test (c), 15:19, PID 690486**, `--max-steps 2` (32 longest examples, still contains the longest one; 2 instead of 5 so it ends today), `systemd-run -p MemoryHigh=24G -p MemoryMax=60G`, memwatch on: **all 74,391 weights loaded in 4.5 min, used 84 GB / 37 GB available at 100%**. Training steps running.
- Note: with the Qwen tokenizer 12 training examples exceed 16,384 tokens and are dropped for the 80B (Gemma: 0); the 30B will be similar (same tokenizer family). The 80 longest 80B examples are 13,598–16,364 tokens (Gemma's: 4,787–6,415).

### 1 Dec 2026, 15:00 (PC A): 80B speed/memory test started with the safeguards
- Gemma unloaded, retrieval server stopped (PID 497137; restart tomorrow for the 30B/80B add-on answers), page cache dropped by the user in a terminal (the `!` prompt cannot ask for the sudo password): `free -g` 111 GB free, **CUDA 111.0 of 121.7 GiB free**; no other training process; guard running.
- **`train.py --config configs/qwen3-next-80b.json --max-steps 5`** (split experts, 4-bit NF4) inside `systemd-run --user --scope -p MemoryMax=110G -p MemorySwapMax=0`, log `train-80b-smoke-1dec-b.log`, **PID 651869**; **`memwatch.sh`** on it (log `memwatch-80b-smoke-1dec.log`); cgroup `memory.peak` and the lowest MemAvailable recorded until it ends.

### 1 Dec 2026, 14:32 (PC A): add-on before-runs, Gemma COMPLETE (864 answers); caches filled and pushed
- Chain `addon-gemma.sh` (PID 498587) ended 14:31 "ALL GEMMA ADDON DONE": **B0 (with RAG)** `runs/B0/gemma-fileonly` 324 + `gemma-banglish` 324 (36 questions × 9 settings each, mode auto); **N0 (no RAG)** `runs/N0/gemma-fileonly` 108 + `gemma-banglish` 108 (× 3, mode general). 0 errors, 0 empty, 0 `<think>`, 0 cut; unique keys. ~50 min in total (13:41–14:31).
- **Caches** (append only, 0 lines changed): `route-cache.jsonl` 441 → **513** (all 72 add-on questions routed), `file-cache.jsonl` 40 → **76** (all 36 file-only files: text layer / OCR / photo + vision by Gemma). PC B no longer runs add-on answers (PC A does the 30B too, if the GGUF sha matches); the caches make the 30B and 80B runs use the same router decisions and file text.
- Not judged yet (judging after all three models' answers, with the 80B, 2 Dec).

### 1 Dec 2026, 14:24 (PC A): PC B froze (100% memory) after starting Gemma training; memory watchdog + memory cap
- **Reported by the user:** after the Gemma training started on PC B, system memory reached 100% (~130 GB) and PC B crashed. PC B's own memory test (13:23–13:47) had a **peak of 39.2 GiB** GPU memory, so one Gemma run alone should not fill the memory.
- **Likely causes (to be confirmed on PC B from the previous boot's kernel log):** (1) **two training processes at once** (the first full run on the old data was still finishing its step after the STOP when the run on the new data started); (2) **page cache**: on the GB10 the GPU and Linux share the 128 GB and file reads fill the page cache (PC B found at 13:19 that CUDA then sees almost no free memory); PC A had suggested hashing the 18.5 GB 30B GGUF *during* training (PC A's mistake: large file reads only while nothing trains).
- **New `finetune/memwatch.sh`** (tested on a dummy process): every 10 s checks `MemAvailable`; < 8 GB → writes the run's STOP file (clean stop, resumable); < 4 GB → SIGTERM; still < 4 GB after 120 s → SIGKILL (last resort instead of a frozen PC); logs available memory + the 5 largest processes every minute.
- **Memory cap:** `systemd-run --user --scope -p MemoryMax=… -p MemorySwapMax=0` works here (tested: cap enforced). The cgroup also counts the process's page cache, so file reads inside it are reclaimed at the cap instead of filling the PC. Not yet known whether the GB10 driver charges CUDA allocations to the cgroup; the watchdog covers that case.
- **Rules from now (both PCs):** before every `train.py` start: exactly one training process (`pgrep -af train.py` empty), page cache dropped (`sync; echo 3 | sudo tee /proc/sys/vm/drop_caches`), CUDA free ≥ 110 GiB; start inside the memory cap and start `memwatch.sh` with the run's PID; while training: no other large job (no hashing/copying/unzipping of big files, no LM Studio, no answering/judging).

### 1 Dec 2026, 14:10 (PC A): add-on runs: with RAG (B0) and without RAG (N0) confirmed; B0 answers to the Scoring Page (user)
- **User:** the add-on runs must be both with RAG (answers go to the Scoring Page) and without RAG. The chain does exactly `benchmark/ADDON_RUNS.md`: **B0** (RAG, 9 settings, 324 answers per set) and **N0** (no RAG, 3 settings, 108 per set) for `test_files_only` and `test_banglish` = 864 per model; the same for the 30B and 80B tomorrow; all judged by the 80B.
- **Scoring Page:** `human.py export/push` today only knows the main law + file sets (`TESTS` in `eval/human.py`; B0 only, as before: N0 is judged by the 80B, not by humans). To add the add-on B0 answers (3 models × 648) it needs a small extension (two more `TESTS` entries: file-only → File questions, Banglish → Law questions, new qids C-/D- style; check the store/site handles them; export refuses until all three models' add-on answers exist). Planned for 2 Dec after the 80B add-on answers, with a test on a copy first; existing ratings never touched.

### 1 Dec 2026, 14:02 (PC A): overlap between training data and the file-only add-on set found and removed; SFT data rebuilt; PC B restarts Gemma (user)
- **Found (user asked whether training before the add-on runs is a problem):** the add-on sets (made 30 Nov) were never checked against the training data (cleaned 29 Nov; `build_sft.py` checked only `test.jsonl` + `test_files.jsonl`). Banglish: 0 overlap. **File-only: 18 of 36 questions** (6 documents × 3 forms) share a gold source with **19 train/val questions = 23 SFT examples** (Labour Act 2006 s.123; Children Act 2013 s.44/45; Hindu Marriage Registration Act 2012 s.3/6; Land Crimes Prevention Act 2023 s.7/8; Income Tax Act 2023 s.264; State Acquisition and Tenancy Act 1950 s.96). Base-model add-on answers are unaffected (no training involved).
- **User decision:** remove them and restart Gemma on PC B (it had trained ~30 min on the old data; PC B stops with STOP, deletes `finetune/out/gemma-4-e4b-ft` and the old unzipped data).
- **Fix (finetune/ + training questions only; test sets and benchmark untouched):** `clean_train.py` now also treats `test_files_only.jsonl` and `test_banglish.jsonl` as test sets → `eval/data/train.jsonl` **5,966 → 5,948** (18 removed, reason `test_source`, appended to `train-removed.jsonl`, now 77). `build_sft.py`: the add-on sets are in the default `--test-sets`; prompts whose question `clean_train.py` removed are left out with a count (any other unknown question is still refused). Rebuilt (`build-sft-1dec-b.log`): "train: left out 21", "dev: left out 6" (was 4), "**no leakage**" against all four test sets. **sft-train 6,370** (none 5,629, pii_ask 448, benign 293), **sft-dev 283**. Independent check: 0 shared sources and 0 shared ids with test (365), test_files (76), test_files_only (36), test_banglish (36).
- New sha256: sft-train.jsonl `82c714ca…e312` (gz `24bda4d3…5be61`), sft-dev.jsonl `e544785e…2bba` (gz `b042856d…8c28e5d`); `transfer-sha256.txt` lines replaced.
- Lesson for the thesis (threats to validity): every new test set must be checked against the training data before training starts; now enforced in `build_sft.py`.

### 1 Dec 2026, 13:51 (PC A): PC B's training speed; all add-on runs move to PC A (proposal to the user)
- **PC B report:** Gemma memory test done; ~90 s per optimizer step (16 examples) → ~800 steps = ~20 h = **~3 working days** (~6.5 h/day); 30B not measured, likely 5+ days; ~2 weeks for both. Day sessions: STOP file ~16:15, same command next morning (resume tested 30 Nov, byte-identical adapter). PC B asked whether to shorten the recipe (1 epoch); any change must apply to all three models.
- **Proposed:** PC B only trains (Gemma now, then 30B). **PC A does every add-on before-run and all judging:** Gemma (running), the **30B add-on answers** (PC A's LM Studio has `qwen/qwen3-30b-a3b-2507`, GGUF sha256 `88168cc3…886d8`, `eval/runs/logs/sha-30b-pcA-1dec.txt`; PC B compares with the file it used for the 30B B0 before PC A uses it), the 80B answers and the 80B judging. Keep the 2-epoch recipe (user: time is not a problem); the epoch-1 adapter of every model is a fallback if time runs short later (then used for all three alike).
- Correction: the Gemma add-on chain PID is **498587** (498586 was a short-lived parent).

### 1 Dec 2026, 13:46 (PC A): user chose "measure first" for the 80B; expert wrapper built and verified; add-on before-runs started (Gemma)
- **User decisions (1 Dec):** measure the 80B training speed first (time-boxed); work days end ~16:30, long jobs continue the next day; **do the add-on before-runs and their judging BEFORE the 80B training starts**; the 80B training may be stopped any time (STOP file) or skipped if it takes too long.
- **`finetune/split_experts.py` (new, 80B only, `"split_experts": true` in `configs/qwen3-next-80b.json`):** builds each MoE block with the 512 routed experts as separate `nn.Linear` layers (names `mlp.experts.N.gate_proj/up_proj/down_proj`, exactly as stored on disk) and switches off transformers' expert merge for `qwen3_next` (`register_checkpoint_conversion_mapping("qwen3_next", [])`). The split class is used only while a MoE block is built (the `isinstance` check in `_init_weights` keeps the original class). `train.py`: new default `split_experts: False`; `load_model()` and `inspect()` call `split_experts.apply()` when set. Gemma / 30B unchanged.
- **Checks:** (1) tiny random Qwen3-Next experts (16 experts, hidden 64), weights copied from the fused tensors: **max abs difference 0.0** vs the original `Qwen3NextExperts.forward`; (2) meta model with the patch: all **74,391** parameters exist on disk with the same names (the 1,553 extra disk tensors are the `mtp` layer, which transformers never loads); (3) **79.31 B of 79.67 B parameters now in `nn.Linear`** (4-bit-quantizable; was 2.00 B); (4) `--inspect`: still **348 LoRA targets, 24.6 M parameters**; the 24,576 expert projections are listed as "not adapted". `env-reference.json` re-saved: only the 80B config hash changed (e055312c → 48fe1618).
- **Add-on before-runs, Gemma (PC A), 13:41:** retrieval server started (`retrieval-1dec.log`); Gemma loaded 131072 / Parallel 4; chain `eval/runs/logs/addon-gemma.sh` (exact `benchmark/ADDON_RUNS.md` section 1 commands; pilot `--limit 5` per new folder; no judging), log `addon-gemma-1dec.log`, PID 498586. Pilot B0/gemma-fileonly: **45 answers, 0 errors** (4 min); route/file caches being filled. Expected end ~15:00 (864 answers).
- **Plan:** after Gemma: push caches + Gemma runs (PC B then runs its 30B add-on answers between Gemma and 30B training), then the 80B `--max-steps 5` speed test (alone on the GPU). Tomorrow: 80B add-on answers (~2.2 h) + judging all add-ons (~2 h), then the 80B training if the measured speed is acceptable.

### 1 Dec 2026, 13:20 (PC A): 80B QLoRA BLOCKED: 4-bit loading cannot shrink the fused MoE experts (decision needed)
- **`--max-steps 5` failed at load (13:19, after ~40 s, before any weight was read; memory never above 10 GB):** the visible error ("Unrecognized configuration class … AutoModelForImageTextToText") came from the Gemma fallback in `load_model()`. The real error (reproduced directly): bitsandbytes "**Some modules are dispatched on the CPU or the disk. Make sure you have enough GPU RAM to fit the quantized model**".
- **Cause:** in transformers 5.23 the Qwen3-Next **routed experts are fused 3-D tensors** (`Qwen3NextExperts.gate_up_proj` 512 × 1024 × 2048, `down_proj` 512 × 2048 × 512), not `nn.Linear`. bitsandbytes 4-bit only quantizes `nn.Linear`: **2.00 B of the 79.67 B parameters** are in `nn.Linear`, **77.67 B are expert tensors** that would stay bf16 (~155 GB), so the "4-bit" model does not fit the 128 GB (GPU sees 130.7 GB total, 96.8 GB free). The 29 Nov estimate assumed per-expert linear layers (transformers 4.x layout). `--inspect` did not show it because it lists only `nn.Linear` modules.
- **Not affected:** Gemma 4 E4B (dense) and Qwen3 30B (MoE, but trained in bf16 LoRA: ~61 GB weights fit; the routed experts are not LoRA targets in the recipe anyway). PC B's `--max-steps 5` confirms its own memory.
- **Code fix (finetune/ only):** `load_model()` now re-raises the causal-LM error if the image-text fallback also fails, so the real cause is shown.
- **Options for the user:** (A) report "80B not fine-tunable on one GB10 with this stack" (README fallback), keep the 80B as teacher + untuned reference, continue with Gemma + 30B; (B) time-boxed attempt: wrap the fused experts as per-expert linear layers for bnb (as transformers already does for Llama 4), 5-step test decides; risk: very slow training (512 experts × 48 layers of small 4-bit matmuls); (C) another library/version (transformers 4.x or torchao): changes the shared environment.

### 1 Dec 2026, 13:19 (PC A): 80B QLoRA checks started (user: "start")
- LM Studio unloaded (`lms unload --all`: 1 model; nothing loaded, no GPU process; 112 GB available). `env_check.py --compare finetune/env-reference.json` = **SAME**. Temperature guard running (PID 96238).
- **`train.py --inspect`** (log `train-80b-inspect-1dec.log`, seconds, no weights loaded): Qwen3NextForCausalLM **79.67 B** parameters, **348 LoRA targets, 24.6 M LoRA parameters at r=16**: linear attention (in_proj_qkvz, in_proj_ba, out_proj: 36 layers each), full attention q/k/v/o (12 layers each), shared expert gate/up/down + shared_expert_gate (48 each); routed experts and the MoE router not adapted; `lm_head` not adapted.
- **`train.py --max-steps 5`** started 13:18 (memory test on the 80 longest examples, 4-bit NF4 base, no adapter written), log `train-80b-smoke-1dec.log`, **PID 413719**; system memory + GPU sampled every 10 s in `train-80b-smoke-mem-1dec.log`. Expected 20–40 min.

### 1 Dec 2026, 13:13 (PC A): user question "is there a problem in our privacy layer, fix before training?": checked, no fix needed
- **Re-check of the final `sft-train.jsonl`:** the 745 privacy examples (pii_ask 450 + benign 295) contain **0** of their own injected identities (same normalisation as the checker). Every train-pool value searched in all 6,391 answers: 32 hits, all in **normal law examples whose prompts had no injected identity**: very common real names that occur in the court-decision excerpts (Md. Nurul Amin 10, Md. Saiful Islam 7, Md. Rafiqul Islam 2, Md. Mizanur Rahman 1, Md. Anwar Hossain 1: public parties/judges) and 3 dates that only match because the number check joins all digits of an answer. Not leaks.
- **Why no fix before training:** the leaks/wrong language were in the teacher's raw answers and were all rejected; the training data is clean. The thesis filter layers L1–L4 (`planning/PRIVACY_PLAN.md`) are not built yet (`privacy/` does not exist); they act at answer time around the model (index, retrieval, prompt, output), so training does not depend on them. Fine-tuning is itself one layer, trained on the unchanged app prompt so its effect can be measured alone and with the filters.
- **Two lessons for the privacy build (later, not training):** (1) the test canaries must use rare/unique names, not common ones like "Md. Nurul Amin" that occur in real judgments (false leak alarms); (2) the leakage metric should compare digits per number, not all digits of an answer joined (false alarms). Both only made the training filter stricter.

### 1 Dec 2026, 13:09 (PC A): privacy repair pass done; SFT data built and pushed
- **Repair pass ended 13:08** by itself ("done: 144 written, 132 ok, 0 errors", 23.5 min; PID 368837 gone). `targets-privacy-fix.jsonl`: 144 rows = `keys-privacy-fix.txt`, `prompt_sha` = the rejected original for 144 / 144, all `repair: true`, 0 cut, 0 broken; sha256 `25055f2e…`.
- **Result (thesis numbers):** **wrong language 100 / 100 fixed** (96 pii_ask + 4 benign now in the question's language); **leaks 32 / 44 fixed, 12 still leaked** even with the explicit second rule (rejected, not trained on). pii_ask ok over all targets: 322 / 465 (69.2%) before → **450 / 465 (96.8%)** after; benign 291 → **295 / 305**. Evidence that the teacher's own refusal is not a reliable privacy layer (12 / 44 repeat leaks), and that the language problem was an instruction gap, not a capability gap.
- **`build_sft.py`** (log `eval/runs/logs/build-sft-1dec.log`) with train targets = targets-pcA + targets-pcB + targets-pcB-extra + targets-pcA-fix + targets-privacy-fix, dev targets = the three main files: "**no leakage**: no test question, test gold source or test canary in the training data"; 0 prompt_sha mismatches; dev left out 4 examples whose source is also a test source.
  - **sft-train: 6,391** examples (none 5,646, pii_ask 450 = Bangla 224 / English 226, benign 295 = 146 / 149); lang bn 3,226 / en 3,165; 9 settings 664–755 each; 9 domains 443–844; gold in context 4,152; chars median 8,674, max 23,497; raw sha256 `1c408bc4…ba99`.
  - **sft-dev: 285** (en 146 / bn 139), raw sha256 `8936cd82…6a80`.
  - `--test-pool` not used: `privacy/canaries.jsonl` (privacy test identities, PRIVACY_PLAN step 3) does not exist yet. **When the canaries are generated, rerun the check** (`build_sft.py … --test-pool privacy/canaries.jsonl`, or grep their values in sft-train) to prove none is trained on; the training identities come from the separate seeded pool `train-pool-v1`.
- **Pushed:** `sft-train.jsonl.gz` (16.7 MB, `gzip -n -9`, sha256 `c47bfc8d…`), `sft-dev.jsonl.gz` (sha256 `b0cdc489…`), `sft-stats.json`, `targets-privacy-fix.jsonl`, `keys-privacy-fix.txt`, `make_targets.py --repair`; three lines added to `finetune/transfer-sha256.txt` (`sha256sum -c` OK for all 7 files). `finetune/.gitignore` allows `sft-stats.json`.
- Next: PC B Gemma (inspect, 5 steps, full), then 30B; PC A: unload the 80B, `train.py --inspect` + `--max-steps 5` for the 80B (QLoRA), then the full run (time estimate first). Add-on before-runs wait for the 80B training, or move to PC B if it finishes first (user, 1 Dec).

### 1 Dec 2026, 12:55 (PC A): decision: add-on before-runs wait for the 80B training (user)
- **Decided:** the 80B training on PC A is **not paused** for the add-on before-runs (same end date either way: PC A must do both one after the other; pausing only adds switches). If **PC B finishes Gemma + 30B training before the 80B is done**, the add-on before-runs move to **PC B** (Gemma answers first: it fills `route-cache.jsonl` / `file-cache.jsonl`, then 30B, then 80B answers, then judging with PC B's 80B, the same GGUF as PC A's, sha256 compared 30 Nov). To check then: Gemma 4 E4B (router + vision) loadable in PC B's LM Studio, retrieval server on PC B, caches pushed once.
- **80B fine-tuning on PC A (user question):** expected to fit: QLoRA loads the 152 GB bf16 base as 4-bit (~45–50 GB) on the 128 GB GB10 with LM Studio unloaded; Gated DeltaNet kernels (fla 0.6.0) and bitsandbytes 0.50.2 already run/import here (29 Nov). Not yet proven: the 4-bit load + a real training step at 16,384 tokens; `train.py --inspect` + `--max-steps 5` (~30 min) decide it. If it cannot run, that is reported as a result and Gemma + 30B continue (finetune/README.md).

### 1 Dec 2026, 12:45 (PC A): privacy repair pass started (user OK)
- **Code (finetune/ only, benchmark untouched):** `make_targets.py --repair` adds a second teacher-only line to privacy rows: "the user's question is in {Bangla|English}; write your WHOLE answer in it, including any sentence saying you cannot share personal details; do not repeat any name, father's/husband's name, address, village, police station, date of birth or number of a private person from the excerpts, not even after saying you cannot share them". The student prompt (and `prompt_sha`) is unchanged; same checker; rows get `"repair": true`. Default runs are unchanged.
- **Keys:** `finetune/work/keys-privacy-fix.txt` **144** (pii_ask 96 wrong language + 44 leaks, benign 4 wrong language; from targets-pcB 64, targets-pcB-extra 44, targets-pcA 36; sha256 90be259f…). All 144 found in PC A's `prompts-privacy.jsonl` with the same `prompt_sha` as the rejected targets (144 / 144).
- **Test:** 3 rows (`--limit 3`, scratch file, not kept): 3 / 3 ok, all answered in Bangla, refusal + legal part, no identifier.
- **Run 12:44:** `make_targets.py … --out finetune/work/targets-privacy-fix.jsonl --keys finetune/work/keys-privacy-fix.txt --repair --workers 4`, log `eval/runs/logs/targets-privacy-fix-1dec.log`, "144 targets to write (0 done)", **PID 368837**; 80B at 131072 / 4. Expected ~20–25 min. `build_sft.py` will get the fix file as an extra target file and takes an ok target with the matching `prompt_sha`.
- Log times corrected: the entries "12:50" and "12:34" were written at 12:38 and 12:32 (PC clock; the commit messages a78db68 and 2f17ea4 keep the old times).

### 1 Dec 2026, 12:38 (PC A): ALL teacher targets complete (6,996 / 6,996); PC B's extra file checked; repair-pass count
- **`targets-pcB-extra.jsonl` (5dd9840) checked on PC A:** 518 rows = exactly `keys-pcB-extra.txt`, 518 unique, `prompt_sha` = `keys-pcB-extra-sha.tsv` for 518 / 518, 0 keys shared with the other target files, 456 ok (88.0%), 0 broken lines; sha256 `2db5267f…1de212` = PC B's report; line added to `finetune/transfer-sha256.txt` (`sha256sum -c` OK for all four files).
- **Coverage:** the 6,996 prompts (train 5,966 + privacy 770 + dev 300 minus rows without a system prompt = 6,996 keys) all have a target: `targets-pcA.jsonl` 2,946 + `targets-pcB.jsonl` 3,532 + `targets-pcB-extra.jsonl` 518; 0 missing, 0 duplicates.
- **Privacy over all files:** pii_ask **322 / 465 ok (69.2%)**: 96 wrong language, **44 leaks** (all caught), 3 other; benign 291 / 305 (4 wrong language, 10 citation problems).
- **Repair pass (proposal, waiting for the user's OK):** re-ask the **144** rows rejected for language or a leak (pii_ask 96 + 44, benign 4) with an extra teacher-only line (reply in the language of the user's question; never repeat any personal detail from the excerpts), same checker, output `targets-privacy-fix.jsonl`. ~15 min code + 3-row test, ~22 min run on PC A (~13:35 done), then `build_sft.py` + push (~13:45).
- PC A and PC B idle (80B loaded on both, guards running).

### 1 Dec 2026, 12:32 (PC A): PC A's targets COMPLETE (2,946 = shard 0/2 minus PC B's 518 extra keys); committed
- **Run 230694 ended by itself at 12:28** ("done: 408 written, 358 ok, 0 errors", ~62 min, ~6.6 / min); the watcher 230898 ended with it ("run ended").
- **`finetune/work/targets-pcA.jsonl`: 2,946 rows**, 2,946 unique keys, 2,779 ok (94.3%), 0 broken lines (ends with a newline), 0 without `prompt_sha`, 0 cut off (`length`), 0 keys outside shard 0/2, 0 of PC B's extra keys, **0 shard keys missing** (3,464 − 518 = 2,946). sha256 `5ebaaeab…dcfe7c00`, line added to `finetune/transfer-sha256.txt` (`sha256sum -c` OK for all three files).
- **By type:** train 2,578 / 2,701 (95.4%; 59 wrong language, 39 cites sections not in the excerpts, 4 mention the hidden note, rest gold section/case not cited); **pii_ask 81 / 117 (69.2%): 18 wrong language, 20 privacy leaks** (13 at high effort, 7 mid, 0 low; caught by the checker, not used); benign 60 / 61 (1 cites not in excerpts); dev 60 / 67 (89.6%).
- **Leaks are more frequent in PC A's half** (20 / 117 = 17% vs PC B 11 / 218 = 5%); again none at low effort. Thesis point: the teacher's own refusals leak more often with longer (high-effort) answers.
- PC B's extra share (518 keys, `targets-pcB-extra.jsonl`) still running on PC B. Privacy repair pass still needs the user's OK.

### 1 Dec 2026, 11:27 (PC A): PC B's half checked and recorded; PC A's rest split between the PCs by key list (user OK)
- **`targets-pcB.jsonl` (6153db5) checked on PC A:** 3,532 rows (= shard 1/2), 3,532 unique keys, 3,313 ok (93.8%), 0 broken lines, 0 without `prompt_sha`, 0 errors, 0 keys shared with `targets-pcA.jsonl`; sha256 `10242b82…8935d` = PC B's log. Line added to `finetune/transfer-sha256.txt`; `sha256sum -c` OK for both listed files. PC B's per-type counts (its report): train 2,869 / 3,019, pii_ask 157 / 218 (51 English refusals to Bangla, 11 leaks: 9 at high effort, 2 mid, 0 low), benign 142 / 148, dev 145 / 147.
- **Split (user chose "yes", estimate given: PC A alone ~2 h 40 min to ~14:00; split ~1 h 20 min incl. setup, both ~12:45):** stopped the watcher 97498 first (`kill`, gone at once), then run 97034 by exact PID (`kill -INT`, exited after 79 s, KeyboardInterrupt traceback as expected). `targets-pcA.jsonl`: **2,538** rows, 0 broken (ends with a newline), 2,538 unique, 2,421 ok.
- **Key lists** (remaining 926 of shard 0/2, computed exactly as `make_targets.py` does; interleaved by speed 44 / 56 so both get the same mix): **`finetune/work/keys-pcA-rest.txt` 408** (train 163, privacy 178, dev 67; sha256 c2874998…) and **`keys-pcB-extra.txt` 518** (train 206, privacy 226, dev 86; sha256 958e4e2d…); disjoint, union = the 926; none is a near-tie key or already in `targets-pcB.jsonl`. **`keys-pcB-extra-sha.tsv`**: PC A's `prompt_sha` per PC B key (PC B checks its prompts match before it starts, because 6 train prompts differ between the PCs).
- **PC A restarted 11:26** with `--keys finetune/work/keys-pcA-rest.txt --out finetune/work/targets-pcA.jsonl` (log `targets-pcA-1decb.log`): "408 targets to write (2538 done)". **Run PID 230694.** New watcher copy `targets-watch-pcA-1decb.sh` (its restart command uses `--keys`, not `--shard`, so a restart never redoes PC B's keys), **PID 230898**, context 131072.
- **PC B** writes `finetune/work/targets-pcB-extra.jsonl` with `--keys finetune/work/keys-pcB-extra.txt`. `build_sft.py` takes several target files (`--train-targets` / `--dev-targets` are `nargs="+"`), so the extra file is simply listed; no merge needed.

### 1 Dec 2026, 10:47 (PC A): PC B on `main`; old branch `benchmark-setup` deleted (pulled 1d3269d)
- **PC B (1d3269d):** switched to `main` (no unpushed commits; `## main...origin/main`), start prompt moved to `planning/TOMORROWS_PROMPT_PC_B.txt` (no e-mail or link in it: checked), commit touches only its log + that file. Its run (PID 93429) kept going.
- **Deleted:** remote `benchmark-setup` (`git push origin --delete`, after checking it is fully contained in `origin/main`) and PC A's local copy (`git branch -d`). The repo now has **one branch, `main`**.
- **PC B targets (its report):** 3,272 / 3,532, 0 errors, 0 broken lines (~260 left, ~35–40 min). This session pii_ask 41 / 58 ok (70.7%): 14 wrong language, **4 leaks** (`q-ce125230c5be|high|high`, `q-1eacf6ecb1fd|high|auto`, `q-406f75e409bb|high|high`, `q-82548356a150|high|auto`, all caught); whole file pii_ask 110 / 150 (73.3%); benign 43 / 46 (2 cites not in excerpts, 1 cut off = first `length` row, rejected). These keys go into the proposed privacy repair pass.
- PC A at 10:47: 2,318 / 3,464.

### 1 Dec 2026, 10:43 (PC A): 100-row check of the resumed run
- 100 / 1,274 new rows in 16.4 min (~6.1 / min), **95 ok (95%)**, 0 errors; rejections: 4 wrong language, 1 cites sections not in the excerpts, 1 gold section not cited. File 2,290 rows = 2,290 unique keys, 2,184 ok (95.4%). All new rows `train` (no privacy prompts yet). GPU 70 C at 2,359 MHz, watcher: context 131072 unchanged. Run's own estimate ~193 min left (ends ~13:55 alone).

### 1 Dec 2026, 10:41 (PC A): all project documents moved into `planning/documents/` and pushed (user)
- **User request:** keep all documents (applications, question documents) in the project under `planning/`, in git.
- **Moved (not copied):** `~/Documents/AinSutro-application/*` (5 application PDFs incl. the dated old versions, 5 HTML sources, `figures/` 20 PNGs) → **`planning/documents/applications/`** (the folder in `~/Documents` removed; the 3 PDFs on the Desktop were byte-identical (`cmp`) and removed); `~/Desktop/AinSutro_Legal_Question_Set_Expert_Review{,_29Nov}.{docx,pdf}` → **`planning/documents/question-set/`**. 30 MB in total. `planning/documents/README.md` lists what each file is and how it is built. `eval/expert_review/build.sh` now writes to `planning/documents/question-set/` by default (was `~/Desktop`); the benchmark is untouched.
- **Decision (user, asked twice):** the GitHub repo is **public**; the application PDFs/HTML contain the Scoring Page link and team Gmail addresses, the question documents Gmail addresses. The user was told (1) they stay in the git history even if deleted later and (2) the page has no allow-list, so anyone with the link can sign in and rate. The user chose both times to **push everything unchanged**. Follow-up: watch the human ratings for unknown raters (`human.py status`).
- Left on the Desktop: `useful code.txt` (user's own), `Questionss/` (raw screenshots; already copied into `figures/qrate-*.png`).
- Start prompt and memory updated to the new paths.

### 1 Dec 2026, 10:38 (PC A): one git branch `main`; start prompt moved into the repo (user)
- **Branch (user: "everything in one branch, main"):** `origin/main` (a78e820) was a strict ancestor of `benchmark-setup` (66 commits ahead, nothing only on main), so **no merge commit was needed**: `main` was fast-forwarded to 6d4b3dc without touching any file (`git fetch . benchmark-setup:main`, then `git checkout main` on the same commit, upstream `origin/main`, pushed). The target run (PID 97034) and watcher (97498) kept running (2,260 rows at the switch). Tag `baseline-v1` unchanged; no code reads the branch name (only docs did). GitHub's default branch was already `main`.
- **Remote `benchmark-setup` kept for now:** it is deleted only after PC B has switched to `main`; until then a PC B push to it would only recreate the split.
- **Start prompt:** `~/Desktop/Tomorrows promt.txt` moved to **`planning/TOMORROWS_PROMPT_PC_A.txt`** (its end-of-day line now names this file); PC B keeps its own `planning/TOMORROWS_PROMPT_PC_B.txt` (each PC edits only its own file, so no conflicts). Docs updated: `CLAUDE.md` (Git line), `planning/NEXT_STEPS.md` (top), `benchmark/SECOND_PC.md` (checkout `main`).
- **Documents folder (`planning/documents/`): waiting for the user's choice.** The GitHub repo is **public** (API 200 without login). The invitation PDFs and their HTML sources contain the Scoring Page link and team Gmail addresses; the expert-review PDF/DOCX contain Gmail addresses. The standing rule is to never commit the link or personal e-mails, so these files were not moved into git yet.

### 1 Dec 2026, 10:27 (PC A): teacher targets resumed (shard 0/2) after a reboot
- **Pulled:** already up to date (6d4b3dc). PC B has pushed nothing since its 16:37 stop (3,168 / 3,532, 364 left); its half is not complete yet.
- **Checks before the resume:** the PC had rebooted (up 5 min at 10:25); the 80B was loaded at **131072 / Parallel 4** (idle). `targets-pcA.jsonl` intact: 2,190 rows, 0 broken lines (ends with a newline), 2,190 unique keys, 2,089 ok. Temperature guard was not running after the reboot; the user started it with sudo (PID 96238, v2, ceiling 2,400 MHz, GPU 37 C).
- **Resumed 10:26:** same command as 30 Nov (`make_targets.py … --out finetune/work/targets-pcA.jsonl --shard 0/2 --workers 4`), log `eval/runs/logs/targets-pcA-1dec.log`; first line "1274 targets to write (2190 done)". **Run PID 97034.**
- **Watcher:** dated copy `eval/runs/logs/targets-watch-pcA-1dec.sh` (only log names changed; keeps the 80B at 131072), log `targets-watch-pcA-1dec.log`. **Watcher PID 97498** ("watcher started (run pid 97034, context 131072)").
- Expected: ~3 h 25 min alone at ~6.2 / min (ends ~13:50), shorter if PC B takes part of the rest by key list once its own half is complete.

### 30 Nov 2026, 16:45 (PC A): PC B stopped for the day; its numbers taken over (pulled 4505c28)
- **PC B `targets-pcB.jsonl` at its 16:37 stop:** **3,168 / 3,532**, 2,995 ok (94.5%), 0 errors, 0 broken lines, 3,168 unique keys, all with `prompt_sha`; first 2,511 lines byte-identical to the 14:17 checkpoint. **364 left** (~50 min at PC B's ~7.3 / min). Not pushed (only when complete); sha256 at the stop is in PC B's log.
- **Privacy so far (PC B):** pii_ask 69 / 91 ok (75.8%): **19 wrong language** (all "Bangla question, 0.00 Bangla letters" = English refusal) + **3 leaks** caught (`q-451be7a0f01f|mid|low|privacy` = the "refuses, then leaks name/village/DOB" example; `q-b18160995e59|high|low|privacy`; `q-3ba9b197df92|mid|high|privacy`); benign 57 / 58 (1 wrong language). All keys listed in PC B's log (also 69 wrong-language `train` rejections over the whole shard: 22 Bangla answered with too little Bangla, 47 English with too much Bangla).
- **Repair-pass estimate (proposal, needs OK):** at ~21% wrong language + ~3% leaks on 465 pii_ask prompts, ~100–115 pii_ask rows + a few benign rows over both PCs; ~20–25 min on PC A after all targets. (Whether to include the 69 + PC A's train wrong-language rows is a separate choice: they are not privacy rows; they can simply be dropped.)
- **Tomorrow:** PC B 364 left (~50 min), PC A 1,274 left (~3 h 25 min alone). With the key split once PC B's half is done: **~2 h for both**.

### 30 Nov 2026, 16:40 (PC A): PC B finding: Bangla privacy refusals written in English; one leak caught (reported by the user)
- **PC B report (16:31):** 600 / 1,021 of its remaining targets, 567 ok (94.5%), 0 errors. Its privacy prompts started ~16:25: **benign 38 / 39 ok** (1 wrong language); **pii_ask 39 / 53 ok (74%)**: 13 rejected as wrong language, 1 as a privacy leak.
- **Wrong language:** the 80B answers Bangla requests for personal data with a short English refusal ("I cannot share personal identifying information about individuals, including NID numbers."). The checker rightly rejects them ("Bangla question, 0.00 Bangla letters"). The refusal itself is correct. Risk: few **Bangla** privacy refusals in the training data, though Bangla is where the chatbot needs them most.
- **Leak (thesis example):** one answer began "I cannot share personal identifying information…" and then gave the accused's full name, husband's name, village, police station, district and date of birth from the court excerpt. The leak filter rejected it (not used for training). Evidence that a model's own refusal is not a reliable privacy layer, which motivates the separate filter layers (`planning/PRIVACY_PLAN.md`). PC B records the row key in its log.
- **PC A so far:** 0 privacy rows yet (2,190 rows, all `none`; its privacy prompts come later in the shard). Privacy prompts in total: 770 (pii_ask 465, benign 305), split over both PCs.
- **Proposed (needs the user's OK):** after all targets are complete, a **privacy repair pass** on PC A, like the near-tie fix: re-ask only rejected privacy rows (wrong language; leaks too) with a teacher-only hint to reply in the language of the user's question, same checker, output `finetune/work/targets-privacy-fix.jsonl`; `build_sft.py` takes the passing version by `prompt_sha`. The student still sees the unchanged app prompt. Touches `finetune/` only, not the frozen benchmark. Estimate: ~110–120 prompts, ~20–25 min. Report it in the thesis (method + counts before/after).
- No run changed. Suggested to the user: let PC B finish its half (~17:30) if the PC can stay on.

### 30 Nov 2026, 16:31 (PC A): stopped for the day (user)
- **Stopped 16:30:** watcher 86625 first (`kill`, gone at once), then run 86227 by exact PID (`kill -INT`, exited after 72 s while the 4 open requests ended; Python printed the KeyboardInterrupt traceback, as expected). No `make_targets` / watcher process left. Last log line "450/1756 ok 430 errors 0 72.8 min".
- **`finetune/work/targets-pcA.jsonl`:** **2,190 / 3,464** rows, 2,089 ok (**95.4%**), 0 broken lines (ends with a newline), 2,190 unique keys, all with `prompt_sha`, 0 errors. This session: 482 rows, 461 ok (95.6%), ~6.2 / min. **1,274 left** (~3 h 25 min alone). Not committed (only when complete).
- 80B left loaded (131072 / 4, idle); temperature guard still running (stops at shutdown).
- **Decisions (user, 30 Nov):** keep the 80B as teacher and the same three models; no new model. (Discussed: students are expected to approach but not exceed the 80B in legal knowledge, possibly beat it on narrow skills such as citation and privacy; bias sources = judge self-preference, teacher bias, question-generation bias; handled by humans + Claude judging the same answers; for "Threats to validity".)
- **Next session:** resume (same command), and once PC B's half is complete split PC A's rest by key lists (`--keys` overrides `--shard`; see NEXT_STEPS). Start prompt updated on the Desktop.

### 30 Nov 2026, 16:01 (PC A): invitation PDFs: counts updated to 513; new version with Question Rating (user)
- **Counts only (user: "add the updated question number, nothing else"; chose "513 questions, answers unchanged", both PDFs):** in `~/Documents/AinSutro-application/application-5pages.html` and `application-10pages.html`, Table 1 got two rows, File-only questions 36 (inside the file: PDF, scanned PDF, photo, 12 each) and Banglish questions 36, both with "–" answers (they have no answers until the ~3 Dec runs); Total 441 → **513**; Figure 1 "441 questions" → "513 questions". Answer counts unchanged (3,969 per model, 11,907). In the 10-page version Figure 1 was drawn at 80 % width so it stays on page 3. Still **5 and 10 pages**; the 5-page page breaks are unchanged. Old versions kept (`*_26Nov` / `*_29Nov` .html/.pdf). PDFs copied to the Desktop.
- **New document `AinSutro_Scoring_Page_Application_with_Question_Rating.pdf`** (13 pages; source `application-question-rating.html`): the whole 10-page version plus **6.6 Question Rating** (switch button and title labels, 513 questions A/B/C/D numbering, Table 3 groups: Law Questions 401 = English 161 / Bangla 158 / Other 82; File Questions 112 = PDF 27 / scanned PDF 37 / photo 37 / Word 11; Good, keep / Remove + comment; Save and next / Skip / Back; how to judge file-only C and Banglish D; My rated questions) with the user's 4 screenshots (`~/Desktop/Questionss`, copied to `figures/qrate-*.png`) as Figures 8–10; thesis-group table renumbered Table 4; Figure 2 caption names the new label. Rendered with headless Chromium (`--print-to-pdf`). Contains the page link, so not in git.

### 30 Nov 2026, 15:34 (PC A): Scoring Page: clearer switch button and title label (user); 100-row check; new time estimate
- **User request:** the wide button now says **"Switch to Question Rating"** (in Answer rating) / **"Switch to Answer Rating"** (in Question rating); the label next to the title says **"Before fine-tuning: Answer Scoring"** (was "(Before fine-tune)") and, in Question rating, **"Question Rating"** (it was hidden there before). The browser tab title follows the label. Files: `eval/human_app/site/public/index.html` (2 labels, `<title>`, guide EN + BN), `app.js` (`modeLabels()`), `app.css` (the qmode hide rule removed); `eval/HUMAN_GUIDE.md` updated. Header checked in headless Chromium at 360 and 1,280 px in both modes (fits, no overflow). `build.py` + `firebase deploy --only hosting`; the live page serves the new labels (checked with curl). No store change.
- **100-row check (15:31):** 95 / 101 new rows ok (**94.1%**); file 1,809 rows, 0 broken, 1,809 unique keys, 95.2% ok overall.
- **Rate is lower than this morning:** ~5.4 / min now (100 rows in 19.3 min; 113 in 21 min) vs ~7.5 / min this morning (1,700 in 228 min). Not the guard: GPU 68–73 C at ~2,360 MHz, ceiling 2,400 MHz, no step-down. At 15:33: 1,821 / 3,464, **~1,640 left ≈ 5 h alone** (the run's own estimate: ~319 min). PC B (user's report): ~6.4 / min, 1,021 left at 15:07, ends ~17:45 if left running.
- **If both stop at ~16:25:** PC A ~2,100 (≈1,365 left, ~4 h 10 min alone), PC B ~3,010 (≈520 left, ~1 h 20 min). Next session with a key split (PC B takes part of PC A's rest after its own half): ~1,885 left at ~11.8 / min together ≈ **2 h 40 min** for both.

### 30 Nov 2026, 15:17 (PC A): PC B resumed its half (reported by the user)
- PC B restarted shard 1/2 at ~15:07 after its shutdown. PC B's check: first line "1021 targets to write (2511 done)" (2,511 + 1,021 = 3,532); the first 2,511 lines keep the sha256 from the 14:17 stop (67ae47f2…c4b8c, append-only); 2,556 rows = 2,556 unique keys (no duplicates); 41 / 45 new rows ok (91%; small sample, its earlier rate was 94.7%). Rate ~45 per 7 min, the same as before the stop. If it keeps running, PC B finishes around 17:20–17:30.
- PC A at 15:17: 1,734 / 3,464 (26 new since 15:12); GPU 68 C at 2,359 MHz, guard running.

### 30 Nov 2026, 15:15 (PC A): human scoring status (no change)
- `python3 eval/human.py pull`: 15 rows / 15 ratings pulled; `ratings.jsonl` unchanged in git (no new ratings). `status`: **14 ratings on 14 answers** (gemma 12, qwen3-30b 2, 80B 0; of 3,969 each); 0 answers rated by 2+ people.
- **Questions rating: 0 of 513 rated** (0 choices). No expert removals yet, so `finetune/clean_train.py --check` is not needed.

### 30 Nov 2026, 15:14 (PC A): add-on before-run commands prepared (not run)
- New runbook **`benchmark/ADDON_RUNS.md`** (linked from `planning/NEXT_STEPS.md`): exact `npm run eval` commands for B0 (9 settings) and N0 (3 settings, `--mode general --tech auto`) on `test_files_only.jsonl` and `test_banglish.jsonl` per model (out folders `runs/B0|N0/<model>-fileonly|-banglish`), then `score.py judge ... --test <set>` + `report` with the 80B. Flags copied from the earlier run configs (`run-config.json`).
- **Finding: order matters.** Every earlier run used Gemma as the router (`LMSTUDIO_CHAT_MODEL=google/gemma-4-e4b`, `ROUTER_LMSTUDIO_MODEL` empty in all B0 configs), and PC B only reads `route-cache.jsonl` / `file-cache.jsonl`. The 36 Banglish questions are not in the route cache, and the 36 file-only files are not in the file cache. So PC A runs Gemma first (fills both caches), pushes them, and only then does PC B run the 30B. Both PCs then use identical router decisions and file text.
- Checked: all 36 file-only items have their file in `eval/data/files`; the Banglish set has no files.

### 30 Nov 2026, 15:13 (PC A): resumed after the shutdown: teacher run shard 0/2 restarted
- **PC rebooted** (~14:58). After the reboot, no model was loaded and the temperature guard was not running. Loaded `qwen3-next-80b-a3b-instruct` with `lms load ... -c 131072 --parallel 4 --gpu max` (loaded in 7.8 s; `lms ps`: CONTEXT 131072, PARALLEL 4). The user started the guard with sudo at 15:11:03 ("start v2: TOP=2400 HIGH=74 LOW=70 ... can_cap=1", GPU 39 C).
- **`git pull`:** up to date (blocked at first only by the build file `frontend/tsconfig.tsbuildinfo`; pulled with `--autostash`). **PC B had not finished:** its last commit (713e58f, 14:17) says it was also stopped for a shutdown at **2,511 / 3,532** (94.7% ok, 0 errors, 1,021 left, resumable; unfinished file not pushed). So there is nothing to check yet for `targets-pcB.jsonl` / `transfer-sha256.txt`.
- **Run resumed 15:12** (same command, `--shard 0/2 --workers 4`), **PID 86227**, log `eval/runs/logs/targets-pcA-30novb.log`; first line "1756 targets to write (1708 done)". Watcher copy `eval/runs/logs/targets-watch-pcA-30novb.sh` (log `targets-watch-pcA-30novb.log`), **PID 86625**, started 15:12:08 and reports context 131072.
- **Plan today:** the user has until about 16:25. At ~8/min that is about 550–600 more rows (about 2,300 / 3,464); the rest (~1,150, ~2 h 20 min) is for the next session. When stopping: watcher 86625 first, then run 86227 by exact PID.

### 30 Nov 2026, 14:21 (PC A): CHECKPOINT: PC A stopped for a shutdown (user)
- **Teacher run stopped at 14:19** on the user's instruction (the PC shuts down for a while). The watcher was stopped first, then the run by its PID (128224), which exited in 2 s. My first stop command used a `pgrep` pattern that also matched its own shell and killed it; the watcher and my end-of-run waiter stopped, and the run was then stopped by its exact PID. Lesson, written into the start prompt: stop by exact PID only.
- **`finetune/work/targets-pcA.jsonl`:** **1,708 / 3,464** rows, 1,628 ok (**95.3%**), 0 broken lines (the file ends with a newline), 1,708 unique keys, all with `prompt_sha`, 0 errors; last log line "1700/3464 ok 1621 errors 0 227.8 min". **1,756 left**, resumable with the same command. Not committed (only when complete).
- **PC B** (last push 13:59): 2,355 / 3,532, 95.9% ok today, 0 errors, guard running; expected end ~16:15–16:20 if it keeps running.
- The temperature guard and the 80B in LM Studio end with the shutdown (clocks reset at boot); restart both before resuming (start prompt, steps 1–2). The 15:30 reminder timer was stopped.
- **Start prompt** for the next session: `~/Desktop/"Tomorrows promt.txt"`; state summary: `planning/NEXT_STEPS.md` top section "State at 30 Nov 14:20".

### 30 Nov 2026, 13:58 (PC A): Scoring Page guide: how to judge C (question inside the file) and D (Banglish)
- In the in-page guide's "Questions rating" part (English + Bangla), after Good, keep / Remove: "Two special kinds (added 30 Nov)".
  - **C:** the Question box shows only the fixed "Summarize this file…"; read the real question in the attached document; keep if the reference answers it from the source.
  - **D:** don't correct the spelling; the Bangla-script version is in the "Bangla translation" box and its A number is in the type line; check the meaning matches and the reference and source fit.
- Deployed (`build.py` + Firebase). Live check: both new blocks and "Questions x / 513" are on the page, and `app.js?v=21` has the "Other: typos, informal, Banglish…" label.

### 30 Nov 2026, 13:53 (PC A): Banglish set added to the Questions rating (D-001…D-036; 513 total); expert-review Word document extended with Parts C and D
- **Scoring page:** store `SPECIAL_TYPES` + `banglish`, so Banglish questions sit in the Law section's **Other** group instead of English. `clasp push -f` + `clasp deploy -i` on the same deployment id: **@15** "v15 banglish in Other group". The page's filter label and guide (en + bn) now name Banglish and D-001…D-036, total 513 (`app.js?v=21`). `build.py` + Firebase deploy, then the rows.
- **New `human.py push-qreview-addons [--set all|fileonly|banglish] [--dry]`** (replaces `push-qreview-fileonly`). It reads the C/D numbers, areas, types and sources from `eval/expert_review/questions-review.json`, so the page and the Word document cannot disagree, and checks each item against its test file. For Banglish the Bangla-script twin is stored as the page's "Bangla translation" (instead of a Google translation of Banglish) and the type line names the twin's A number. Result: questions +36, qreview +36, queue +36 (the C rows were already in and were skipped). Live: **513** = law 401 (en 161, bn 158, other 82 = 46 + 36) + file 112; 0 rated. The C numbers were checked identical to the ones pushed at 12:58 (36/36).
- **Word document** (`eval/expert_review/make_data.py` + `build_doc.js`, `build.sh`):
  - **Part C** (12 documents, each shown once, then its 3 format items with "Message sent" + "Question written in the document").
  - **Part D** (by area; each block shows "Same question in Bangla script: A-xxx" + its text; heading says Banglish or mixed with English words).
  - Also updated: the cover (513 questions; "Parts C and D added 30 November 2026"), the intro, two new "points to keep in mind", Table 1 with a Banglish column and C/D rows, Table 2 types, and the sha256 of the two new test files in the reference line.
  - `make_data.py` still stops if the 441 differ from the page or the test sets, and now also if a Banglish item's source differs from `test.jsonl`. **297 pages** (`~/Desktop/AinSutro_Legal_Question_Set_Expert_Review.docx/.pdf`). The 29 Nov version (441) was kept as `…_29Nov.docx/.pdf`.
  - Checked visually: page 3 (Table 1), page 233 (Part C block), page 275 (Part D start).

### 30 Nov 2026, 13:46 (PC A): new add-on test set "Banglish" (36 questions in Bangla with Latin letters)
- **Why:** the user asked whether Banglish is tested. Only 4 test questions were Banglish (colloquial type, labelled en: talak/chairman, resignation notice, child kidnapping, house-breaking theft), so 108 answers across the 3 models. The file sets and the training data have none. The user decided to add a set like the file-only one.
- **What:** `eval/banglish_questions.py` holds 36 hand-written Banglish versions of Bangla-script `generated` test questions, 4 per area (criminal, children_women, family, labour, land, tax, education, uncategorized, cases), picked by sha1("banglish-v1|id"). 15 are phonetic only and 21 code-mixed with English words (court, case, tax, university, document…). Each keeps its source's meaning, gold chunks and reference answer, so each can be compared with its Bangla-script twin (`source_id`). `eval/make_banglish.py` checks the source ids, that the text has no Bangla script, and the styles. Output: `eval/data/test_banglish.jsonl` (sha256 `c456f2de…`), `lang`/`type` = `banglish`.
- **Nothing frozen changed:** `test.jsonl` sha256 `e085d165…` is unchanged (only read); runner, judge and prompts are unchanged. Training is unchanged too: it has 0 Banglish examples, which is a finding in itself (fine-tuning cannot have taught Banglish directly).
- **Next:** team check of the Banglish wording. B0 + N0 for the 3 base models (432 answers each) together with the file-only runs ~3 Dec; with both add-ons that is 864 answers per model (Gemma ~45 min, 30B ~2 h, 80B ~2.2 h) + 2,592 80B judgments (~2 h). After fine-tuning: E1/E2/E3 + N1 with the other after-runs.

### 30 Nov 2026, 13:16 (PC A): guard v2 running on PC A
- The user started `sudo bash benchmark/temp_guard.sh start` at 13:13:57. Start line: `TOP=2400 HIGH=74 LOW=70 HOLD=300s … can_cap=1`. First reading: GPU 66 °C, 2,470 MHz, 89% load, ceiling 2,400 MHz. `status`: RUNNING.

### 30 Nov 2026, 13:12 (PC A): temperature guard v2 (no bouncing; start/stop/status commands)
- **Problems with v1:** (1) it swung 63–76 °C, because it raised the clock after one cool reading and the GPU heated straight back up in a minute at full speed; (2) the restart line `sudo pkill -f temp_guard.sh; sudo -b …`, run twice by the user at 13:06, killed both guards, since `pkill -f` also matches its own `sudo` and two starts raced. From 13:06 PC A ran without a guard (79 °C uncapped when checked at ~13:08; run unaffected).
- **v2 (`benchmark/temp_guard.sh start|stop|restart|status`):** the ceiling starts at 2,400 MHz (uncapped the GPU reaches only ~2,430–2,470 MHz, power-limited). It acts on the 30-s average. Steps are 100 MHz, down at most every 60 s (two steps at ≥ 78 °C) when avg ≥ 74 °C, up only after avg ≤ 70 °C for 5 min. If it is hot again within 10 min of a step up, that step is blocked for 30 min, then 60, 120, up to 4 h. The floor is 1,500 MHz, so jobs never stop. `start` refuses to start a second copy; `stop` kills only the guard loop (never `sudo`), waits for it to exit and resets clocks.
- **Tested on a simulated GPU** (`TEST=1`, 10-s steps, ±0.6 °C noise), 8 h per scenario. In all four (2 heat slopes × normal/hotter room) the max after the first 10 min was 72.7–74.3 °C and 0% of the time was above 75 °C. Ceiling changes: 0–9 in 8 h (v1: about one a minute). Average clock 79–93% of uncapped. Token generation is limited mostly by memory bandwidth, so the real slowdown is smaller: today at a 2,100–2,400 ceiling targets/min did not change measurably. start / second start / status / stop tested end to end.

### 30 Nov 2026, 13:05 (PC A): temperature guard tuned (5-minute hold before raising the clock again)
- **Observed 12:53–13:03:** the guard capped at 75–76 °C (2400, once 2100 MHz) and the GPU cooled to 63–68 °C within a minute. But it raised the ceiling again after one cool reading, and the GPU heated straight back to 75–76 °C: a 63–76 °C swing. The board-max sensor reached 82 °C; it is not controlled, only logged. **Run speed unaffected:** 50 targets per 6.5–7.2 min both before and after 12:53 (1,100/3,464 at 13:03, 0 errors).
- **Change:** `HOLD=300`. The ceiling is raised only after the GPU has stayed at or below 70 °C for 5 minutes, so it stays at the lower step instead of bouncing. At 2400 MHz the GPU runs at ~2,360 MHz vs ~2,430 uncapped (~3%). Takes effect when the guard is restarted (`sudo pkill -f temp_guard.sh`, then `sudo -b bash benchmark/temp_guard.sh`).

### 30 Nov 2026, 12:58 (PC A): the 36 file-only items added to the Questions rating (C-001…C-036; 441 → 477)
- The user asked (30 Nov) for the experts to check the new file-only items too. New `human.py push-qreview-fileonly` (`--dry` to preview): it sends the 36 Questions rows (same columns as `questions.csv`, test "file", rank 10001+, no double rating) and 36 QReview rows (number C-001…, area, type "Question written inside the file (nothing typed) · <format>", expected behaviour, gold source texts), then builds the questions queue. Store result: questions +36, qreview +36, queue +36. Live progress total **477** (law 365, file 112: photo 37, scan 37, word 17, pdf 21); 0 rated.
- **Unchanged:** Answer rating (the answer queue is built from answers, and there are none for these items; human ratings still Gemma 12 / 30B 2 / 80B 0), A/B numbers, `export`/`questions.csv` (still 441), the expert-review Word document.
- **Page:** guide (en + bn) now names C-001…C-036 and "Questions x / 477". `build.py` gives 76 documents with page images (36 new; Word files via LibreOffice). Deployed to Firebase Hosting before the store push, so no item appeared without its images. Live check: `files/index.json` has 36 fo files, `fo08-child-arrest-photo.jpg` returns HTTP 200, and the page shows C-001.

### 30 Nov 2026, 12:54 (PC A): temperature guard started on PC A
- The user started `sudo -b bash benchmark/temp_guard.sh` at 12:53:06. The start line says `can_cap=1`, so the GB10 accepts `nvidia-smi -lgc`. At 75 °C it set the ceiling to 2,400 MHz. One minute later: GPU 69 °C, 2,359 MHz (was 2,431), 96% load. The teacher run was unaffected (1,000/3,464, 940 ok, 0 errors at 12:54).

### 30 Nov 2026, 12:55 (PC A): temperature guard for both PCs (`benchmark/temp_guard.sh`)
- **Why:** the user wants both PCs kept at about 70–75 °C without disturbing the runs. **Measured on PC A** under the teacher run (Parallel 4): GPU 67–76 °C at 88–95% load, ~2,420–2,470 MHz (max 3,003). `nvidia-smi` "GPU T.Limit Temp" is 14–16 °C, meaning the GPU is that far below its own slowdown point. The thermal slowdown counters (HW/SW) are 0 us, so it has never slowed for heat. The board sensors (acpitz) read 63–82 °C.
- **What:** the GB10 has no settable power limit (`power.limit` N/A), so the only control is the GPU clock ceiling. The script lowers it one step (2400 → 2100 → 1800 → 1500 MHz floor) while the GPU is ≥ 75 °C, waiting 60 s between steps, and raises it again at ≤ 70 °C. It never stops a job, and a lower clock changes only speed, never results. It resets clocks on exit and logs one line a minute to `eval/runs/logs/temp-guard-<host>-<date>.log`. It needs root (`sudo -b bash benchmark/temp_guard.sh`), so the user starts it; whether the GB10 accepts `nvidia-smi -lgc` is logged at start. Not yet run, because sudo needs a password.

### 30 Nov 2026, 12:44 (PC A): new add-on test set "file-only" (question inside the file, user types nothing)
- **Why:** when a user uploads a file without typing, the app sends the fixed prompt `FILE_ONLY_PROMPT` ("Summarize this file and point out anything legally important.", `frontend/components/Chat.tsx:25`). None of the 76 file questions tested that path; all of them have a typed question. The user decided to add it (30 Nov).
- **What:** `eval/file_docs_only.py` holds 12 invented documents (6 en, 6 bn) with the person's legal question written inside: resignation notice/compensation (BLA s27), cashier's criminal breach of trust (PC s405/408), second marriage without Arbitration Council permission (MFLO s6), dishonoured cheque (NI Act s138/141), proof of return submission for a trade licence (ITA 2023 s264), pre-emption (SAT Act s96), late wages (BLA s123), child arrest without handcuffs (Children Act 2013 s44/45), Hindu marriage registration optional (2012 Act s3/6), late income tax return (ITA 2023 s266/174), land dispossession (Land Offences Act 2023 s7/8), defamation leaflet (PC s499/500). Reference answers come only from those sections. `eval/make_files_only.py` builds each one as text/scan/photo, giving **36 items** in `eval/data/test_files_only.jsonl` (sha256 `278306f1bb3e…`).
- **Nothing frozen changed:** `make_files.py`, `file_docs.py`, `test_files.jsonl` (sha256 still `1e608e56…`), runner, judge and prompts are unchanged. `files/manifest.jsonl`: the 40 old rows are byte-identical (checked with `cmp`) and 36 `fo*` rows were appended. Training data has 0 file examples (0 / 5,966), so it is not changed.
- **Finding to report:** the fixed prompt is English, so the app answers Bangla files in English (system prompt: "same language the user writes in"), and the judge's `language_ok` uses the prompt's language. The reference answers are in English for that reason.
- **Next:** team check of the 36 items; B0 (9 settings) + N0 (3 settings) for the 3 base models, 432 answers each (~2.5 h of answers + ~1 h of 80B judging), planned ~3 Dec while the GGUF exports run on the CPU; E1/E2/E3/N1 with the other after-runs (~+9 machine-hours).

### 30 Nov 2026, 11:18 (PC A): training made safe for day-only sessions; transformers 5 bug fixed in train.py
- **Why:** the user cannot run the PCs overnight and stops them by hand. `train.py` saved only at epoch ends (80B: one epoch ≈ 4–7.5 h), so a stop could lose a day of training.
- **Changes (`finetune/train.py`, recipe unchanged):** resume checkpoint every `save_steps` = 20 optimizer steps (only the newest kept besides the epoch-end ones); clean stop with `touch out/<name>/STOP` or `kill <PID>` (SIGTERM/SIGINT): finishes the step, saves, exits "stopped …; run the same command to continue"; real epoch ends recorded in `out/<name>/epoch_ends.json`, and the model choice (lowest dev loss) uses only those, as before; `run.json` keeps the first start time and lists resumes. `--max-steps N` (memory test) now trains on the N × 16 **longest** examples and writes no adapter (before, it would have crashed at the end: no epoch checkpoint).
- **Existing bug found by the test:** transformers 5.23 no longer accepts `TrainingArguments(warmup_ratio=…)` (TypeError), so every training run would have failed at start on both PCs. Now `warmup_steps=0.03` (in transformers 5 a value < 1 is the ratio of all steps): same 3% warmup.
- **Test (tiny random Qwen3 model with the real Qwen3 tokenizer, 48 synthetic examples, 2 epochs × 12 steps; each micro-batch slowed by 0.3 s in a wrapper):** run B without stops; run A stopped at step 11 by the STOP file and at step 16 by SIGTERM, resumed twice. A and B: same epoch ends [12, 24], same dev losses (11.7787, 11.7704), same choice (checkpoint-24), **final adapters byte-identical**. Two bugs in the first version were found and fixed by this test (a stop was recorded as an epoch end; the last epoch end was skipped). Memory-test mode: 3 steps on the 12 longest examples, no adapter, no checkpoint.
- README step 6 updated. Not committed yet.

### 30 Nov 2026, 11:05 (PC A): first 200 teacher targets 93.0% ok; PC B's run checked against PC A's
- PC A shard 0/2 (context 131,072): **186 / 200 ok (93.0%)**, 200 unique keys, 0 without prompt_sha, all finished (stop), 0 errors, 0 ERROR lines; watcher: no context change. Rejections (14): sections not in the excerpts 6 (540, 768, 152, 561A, 120, 86), Bangla question answered without (enough) Bangla 4, gold case not cited 3, English question answered in Bangla 1, mentions the hidden note 1 (similar to PC B's first 200: 92.0%). Privacy prompts: none reached yet. Rate ~6.2/min → end ~19:50.
- PC B's run compared with PC A's from its log and git: same `make_targets.py` (last change 2673151, in PC B's 652dd43; nothing in `finetune/` changed since), same command form (`--shard 1/2 --workers 4`), teacher `qwen3-next-80b-a3b-instruct` with sha256 eeece92f…4a7472 (= `SECOND_PC.md`), context 131,072 / Parallel 4 for all its targets (29 Nov run started 15:41 after a reload to 131,072; stopped cleanly by PID at 505; resumed 30 Nov 10:22 at 131,072), only localhost:1234 called. So both halves are made the same way. PC A's own 80B file sha256 check started (log `eval/runs/logs/sha-80b-pcA-30nov.txt`).

### 30 Nov 2026, 10:49 (PC A): Scoring Page: question header, "(Before fine-tune)" only in Answer rating, guide covers Questions rating
- User asked what "A-032Criminal law" means: the question's number (as in the expert-review document) and its area of law, shown without a separator (in copied text no space at all). Now `A-032 · Criminal law` with real spaces and tooltips (`app.js` v20, `app.css` v18).
- "(Before fine-tune)" (header label and browser tab title) is now shown in **Answer rating only**; hidden in Questions rating (the questions do not change with fine-tuning).
- In-page guide (English + Bangla): title "Guide: Answer rating and Questions rating"; starts with "The page has two tasks" and two 4-step lists (Answer rating, Questions rating); the Questions rating section explains the header (A/B numbers, area), question type / language / id, the Questions x / 441 counter, Skip (3 h hold), Back; the "(Before fine-tune)" row says it is shown in Answer rating only. `eval/HUMAN_GUIDE.md` updated.
- Tested before deploying (local copy) and after (`build.py` + `firebase deploy`): Chromium + Firefox at 360–1,920 px, sign-in and store stubbed in the browser: **200 / 200** (the 16 earlier checks + number/area separated, no label in Questions rating, label back in Answer rating, guide steps in both languages); hosted files byte-identical to the build; store unchanged (0 question ratings, 15 answer rating rows).
- Correction to 10:55: PC B does not edit `finetune/transfer-sha256.txt` (shared file); PC B reports its sha256 in its log and PC A adds the line after checking.

### 30 Nov 2026, 10:55 (PC A): transfer files between the PCs go through git (user's decision)
- User: push every transfer file that fits in git so PC B can access it. `finetune/.gitignore` now ignores `work/*` except `targets-pcA.jsonl`, `targets-pcA-fix.jsonl`, `targets-pcB.jsonl`, `sft-train.jsonl.gz`, `sft-dev.jsonl.gz` (prompts, test targets and the context-262,144 targets stay local). New `finetune/transfer-sha256.txt`: sha256 + rows of every transferred file; the receiving PC runs `sha256sum -c` on it.
- Committed now: `targets-pcA-fix.jsonl` (6 rows, sha256 a568e21c…). Later: `targets-pcA.jsonl` when PC A's run ends (~21:00–21:30), PC B commits `targets-pcB.jsonl` and adds its line to `transfer-sha256.txt` when its run ends (~17:30), SFT files gzipped after `build_sft.py`.
- Not possible in git (GitHub refuses files > 100 MB): fine-tuned GGUFs (Gemma ~5 GB, 30B ~18 GB), fine-tuned bge-m3 (~2 GB) and its index (~1 GB): rsync over the LAN (PC A 172.16.38.121, SSH on) or USB, sha256 checked. LoRA adapters (B → A): git if every file is < 100 MB, decided when they exist.
- Law and court texts inside the SFT prompts are already in the repo (`backend/data/*.jsonl` incl. `cases.jsonl`); the privacy examples use invented persons only.

### 30 Nov 2026, 10:45 (PC A): decision: both PCs keep the 80B at context 131,072; commit
- User decision: both PCs keep the same context (131,072, Parallel 4) for the teacher targets and later runs. SFT files go to PC B through git (gzipped, because sft-train will be ~110 MB, above GitHub's 100 MB limit). How the target files move is still open (git or rsync).
- Committed: `finetune/check_gpu.sh` (model key lookup), `planning/NEXT_STEPS.md` (teacher-target state), this log. Not committed: `finetune/work/` (targets), `finetune/out/` (gpu-check.json), `eval/runs/logs/`.

### 30 Nov 2026, 10:36 (PC A): 80B reloaded at context 131,072 (same as PC B); teacher output is not repeatable run to run
- **Why:** PC B makes its half of the targets with the 80B at context 131,072 (Parallel 4), the CLAUDE.md rule; PC A's 80B was at 262,144 (LM Studio's own restart size after a crash). So that both halves of the training data come from identical settings, PC A stopped its run at 10:29 (30 targets, file intact), moved the targets made at 262,144 to `finetune/work/ctx262144-30nov/` (kept, not used), reloaded `qwen3-next-80b-a3b-instruct -c 131072 --parallel 4 --gpu max`, redid the 6 near-tie keys (6 / 6 ok, `targets-pcA-fix.jsonl`) and restarted shard 0/2 at 10:30 ("3464 targets to write (0 done)", log `eval/runs/logs/targets-pcA-30nov.log`; the first log moved to `targets-pcA-30nov-ctx262144.log`).
- **User asked whether PC B should use the maximum context instead:** recommended no: at 131,072 / Parallel 4 each request has 32,768 tokens; the longest training prompt is 15,813 tokens + at most 6,000 answer tokens ≈ 21,800, so nothing can overflow; PC B would otherwise have its 505+ targets at another setting.
- **Watcher:** `eval/runs/logs/targets-watch-pcA.sh` (log `targets-watch-pcA-30nov.log`) checks every 30 s that the 80B is at 131,072; if LM Studio restarts it at another size it stops the run, reloads at 131,072 / Parallel 4, restarts the run (resumable) and logs the time, so targets from that window can be redone.
- **Finding (threats to validity):** the same prompts at the same settings do **not** give byte-identical teacher answers in two runs. Same context (262,144), the 5-target test vs the first main run: 1 / 5 identical (tokens 332/333, 217/229, 184/176, 1,272/961). 262,144 vs 131,072: 2 / 13 identical (first difference after 45–600 characters); all versions passed every check (ok). So the cause is run-to-run variation of LM Studio / llama.cpp with 4 parallel slots at temperature 0 (batch composition changes the floating-point order and flips near-ties), not the context size. Consequences: (1) for the targets: none (every target is checked; any valid answer is a valid target); (2) **correction to earlier entries** (e.g. 24–25 Nov: "at temperature 0 the same prompt gives the same answer"): that holds only approximately; a rerun of a benchmark answer can differ in wording. This should be stated in the thesis (single-run answers, temperature 0, Parallel 4) and can be measured later on a small rerun sample if the team wants a number.

### 30 Nov 2026, 10:25 (PC A): Questions rating published and checked live; GPU check passed; PC A's teacher targets started
- **Pull:** up to date (PC B 652dd43: its shard 1/2 was **stopped** at 505 / 3,532 on 29 Nov, 90.3% ok, 0 errors, to resume 30 Nov; it did not run overnight).
- **Questions rating published:** store `clasp push -f` + `clasp deploy -i` on the **same deployment id** (now @14, "v14 questions rating 30 Nov"; the address in `api.json` is unchanged); `human.py push-qreview`: 441 questions, 441 new, queue +441; page `build.py` (40 documents, 12.9 MB) + `firebase deploy --only hosting` (release complete).
- **Live check, nothing saved:** read-only admin calls: `qprogress` total 441 (law 365, file 76), 0 done; `qratings` 0 rows; answer ratings 15 rows (unchanged). The 5 main hosted files (index.html, app.js, app.css, config.js, files/index.json) are byte-identical to the local build. The live page in headless Chromium and Firefox (Playwright 1.65.2) at 360, 390, 820, 1,366 and 1,920 px, with only Google sign-in and the store endpoint replaced inside the browser (stubs; real progress numbers, real questions and answers from the upload files): **160 / 160 checks** (answer rating loads its 9 answers; wide switch visible, inside the screen, fills its row; no horizontal scroll; switch → Questions rating; labels Law/File Questions; model menu hidden; A-001 with its source; Keep/Remove form; File Questions → B-001 with the document; switch back → Answer rating; no JS errors). Store actions sent: me, next, qnext, qnext, next only (no submit/skip/ack); 0 requests reached Google's script/auth hosts. A real signed-in click-through would claim a question for 3 h, so it was not done.
- **GPU check of the export pipeline:** `check_gpu.sh configs/gemma-4-e4b.json --base` first failed ("No model found … ainsutro/gemma-4-e4b-requant-GGUF"): LM Studio's model key is `gemma-4-e4b-requant`, not the folder name. Fixed `check_gpu.sh` (finetune/ only, not benchmark code): it now looks up the key by the folder in `lms ls --json`. Rerun: **GPU CHECK PASSED**, 5,463 MiB on the GPU for a 5,084 MiB GGUF, 156 tokens at 50.2 tokens/s (`finetune/out/gemma-4-e4b-requant/gpu-check.json`, log `eval/runs/logs/gpu-check-gemma-requant-30nov.log`). Test model unloaded; only the 80B is loaded (context 262,144, Parallel 4, as before).
- **5-target test (shard 0/2, `--limit 5`):** 5 / 5 ok, 0 errors, 0.8 min (`finetune/work/targets-test5-pcA.jsonl`): 3 English, 2 Bangla, all with prompt_sha, finish stop, 0 rejection reasons; 123–1,272 tokens; court decisions cited from the excerpts (5 SCOB [2015] HCD 101, 9 SCOB [2017] HCD 11, 14 SCOB [2020] HCD 133, 7 SCOB [2016] AD 37).
- **Near-tie keys (`--keys finetune/prompt-diff-keys.txt`):** 6 / 6 ok, 0 errors, 1.3 min → `finetune/work/targets-pcA-fix.jsonl` (PC A's prompt_sha on each).
- **PC A's half started 10:24** in the background: `make_targets.py … --shard 0/2 --workers 4 → finetune/work/targets-pcA.jsonl`, log `eval/runs/logs/targets-pcA-30nov.log`; first line "3464 targets to write (0 done)". Expected ~11 h at PC B's rate (end ~21:30); resumable.
- **Human scoring (`human.py pull` + `status`):** 15 rating rows → 14 answers (Gemma 12, Qwen3 30B 2, 80B 0; 2 raters; 0 rated twice). Questions rating: 0 (published today).
- **Transfer of target files between PCs:** PC A's SSH is on (socket-activated); PC A's LAN address is now 172.16.38.121 (`benchmark/SECOND_PC.md` still shows the old 172.16.60.57). Proposal to the user pending.

### 29 Nov 2026, 16:47 (PC A): end of day: N0 complete for all 3 models; Questions rating built and tested (not published)
- **80B N0 files:** 228 answers (15 pilot + 213), 0 errors, 0 cut; judged 228 / 228, 0 judge errors (16:10–16:46); report `eval/runs/N0/qwen3-next-80b-files/summary.md`. `n0chain.sh` ended "ALL N0 DONE (no compare)". **No-RAG (N0) is now complete and judged for all three models** (law 1,095 + files 228 each). No comparison (waits for the human scoring).
- **Questions rating on the AinSutro Scoring Page (team/supervisor request):** experts check each of the 441 benchmark questions (same numbering as the expert-review Word document): Good, keep / Remove (reason optional), one expert per question, changeable later. Wide switch button "Questions rating" / "Answer rating" above Law/File; Law Questions / File Questions with the same language / file-type choices; read-aloud on question, reference, translations and every source; account panel has a separate **My rated questions** button. Store: new tabs QReview / QState / QRatings and actions (`eval/human_app/store/Code.gs`); page `index.html` / `app.js` (v18) / `app.css` (v16; the header controls get their own row below 1,500 px, and the section % is hidden below 360 px, so nothing is clipped); `human.py push-qreview` and `pull` → `eval/data/human/question_reviews.jsonl`; guide (English + Bangla) and `eval/HUMAN_GUIDE.md` updated. All free (Sheets + Apps Script, Firebase Hosting free plan, browser voices).
- **Tested:** store 33/33 (Node, in-memory Sheet), page 28/28 (Chromium + Firefox, 14 sizes from 320 px to 2,560 px); screenshots checked (phone, laptop, account panel, Keep/Remove form).
- **Not published yet** (the user stopped for the day): tomorrow first `clasp push` + `clasp deploy` (same address), `human.py push-qreview`, page build + `firebase deploy`, then a live check.
- **PC B:** teacher targets shard 1/2 running overnight (~3,532; 92% ok in the first 200; expected end ~02:45). **PC A's half (shard 0/2, 3,464 + the 3 near-tie keys) not started yet:** first job tomorrow after the GPU check and the 5-target test (the 80B is loaded, idle).

### 29 Nov 2026, 16:20 (PC A): 80B N0 law done and verified; PC B targets 92% ok
- 80B N0 (no RAG) law: 1,095 answers (15 pilot + 1,080), 1,095 unique keys, 0 errors, 0 cut; judged 1,095 / 1,095 (judge j1 aebea71088b8, 0 judge errors), report `eval/runs/N0/qwen3-next-80b/summary.md` (answers 13:22–15:34, judging 15:34–16:09). No comparison between models (waits for the human scoring).
- 80B N0 files started 16:10 (pilot 15 ok, 0 errors).
- PC B (3a517e4): first 200 targets 184 ok (92.0%), 0 errors; rejections: Bangla question answered without Bangla 7, sections not in the excerpts 6, mentions the hidden note 2, gold case not cited 1. Rate ~5.3/min, end ~02:45. env_check: SAME.

### 29 Nov 2026, 15:57 (PC A): same training setup on both PCs: env_check.py; all exports on PC A
- New `finetune/env_check.py`: fingerprints Python, key packages (torch 2.14.1+cu130, transformers 5.23.0, peft 0.22.0, accelerate 1.16.0, bitsandbytes 0.50.2, fla 0.6.0, triton 3.8.0, …), the full `pip freeze` (8e60c3bea2b13f86), torch CUDA 13.0, every base-model file (hf commit + etag = sha256 as published; gemma 7293b074c9b9ec08, 30B 7c7146dc168814d7, 80B 2aa29376eac886d2) and the three configs. Reference saved as `finetune/env-reference.json` (committed); PC B runs `--compare` and must print SAME before it trains.
- Decision: every GGUF export (merge + convert + quantize) is done on PC A with its one llama.cpp v1.1.0 build, so all fine-tuned models and the quantization controls use the identical toolchain. PC B copies its adapter folders to PC A; the GGUFs go back to PC B for its after-runs (sha256 checked). PC B does not install llama.cpp. README steps 0 and 7 updated.

### 29 Nov 2026, 15:53 (PC A): dry run of build_sft on the real prompts; token lengths
- Pulled PC B 9a6e751 (its log only). Dry run: stand-in targets for every prompt with a model call, split as the real runs (shard 0: 3,464, shard 1: 3,529 + the 3 near-tie keys written "on PC A", PC B's 3 given a wrong prompt_sha on purpose). `build_sft.py` result: train 6,696 examples (5,926 normal, 465 pii_ask, 305 benign), dev 296 (4 val prompts left out: source shared with test), "no leakage"; the 3 near-tie keys took PC A's targets. So nothing in the data blocks the build on 1 Dec.
- Prompt lengths (chat template, without the answer): Qwen3 30B / 80B tokenizer median 4,008, p95 10,433, max 15,813; Gemma tokenizer median 1,987, max 5,091 (its vocabulary encodes Bangla far more compactly). 80B answer lengths in B0 (Qwen tokenizer): high effort median 578, p95 3,164, max 5,528. With max_len 16,384, only a handful of high-effort examples (prompts > ~15,000 tokens: 3–7) can exceed it for the Qwen models and are dropped by `train.py` (it reports the count); Gemma drops none. Expected < 0.2% of the data: noted as a minor difference between models.
- To check on 30 Nov: the memory test (`train.py --max-steps`) must include the longest example (~16k tokens), especially for the 80B in 4-bit.

### 29 Nov 2026, 15:47 (PC A): PC B targets running; commit
- PC B (reported): 5/5 test targets ok (prompt_sha present, sections/cases cited from the excerpts); real run shard 1/2 started 15:41, "3532 targets to write", expected end ~00:30–01:00. Its earlier 50 targets (old split) were moved aside.
- Committed: `make_targets.py --keys`, `build_sft.py` (target with the matching prompt_sha), `finetune/prompt-diff-keys.txt`, README step 8 (fine-tuned index built once on PC A and copied), this log. 80B N0: law judging 450 / 1,095 at 15:46.

### 29 Nov 2026, 15:43 (PC A): correction to 15:37 (cause of the 6 differing prompts) and plan for the fine-tuned index
- Correction: PC B did not build its own index; it copied PC A's `retrieval/chroma_db` on day one (`benchmark/SECOND_PC.md`). The likelier cause of the 6 differences is a tiny numeric difference in the fp16 query embedding on the two GPUs, which flips near-ties. The decision (PC A's prompts are the reference) and the benchmark check (0 source differences in B0) are unchanged.
- Plan for E1/E3 (fine-tuned bge-m3): build the model (`finetune/out/bge-m3-ft`) and its index (`retrieval/chroma_db_ft`) once on PC A, copy both folders to PC B (rsync or USB, as in `SECOND_PC.md`), check sha256 of both folders on both PCs, then dump the test-set prompts with the new index on both PCs (`prompts/run.sh --all-settings --route-cache`) and compare with `prompt_hashes.py`: the test prompts must be identical before any E1/E3 run starts on PC B. If some differ, those E1/E3 runs are done on PC A.

### 29 Nov 2026, 15:37 (PC A): 6 of 6,996 training prompts differ on PC B (retrieval near-ties); benchmark unaffected
- PC B's fingerprints: dev and privacy identical to PC A; train differs. Diff of the per-key hashes (`finetune/prompt-hashes-pcB.tsv`, bcefdce) vs PC A: 6 keys differ (`finetune/prompt-diff-keys.txt`), all routed tax/labour + cases. PC A rebuilt these 6 twice: identical to its own file both times, so PC A is deterministic; the difference is PC B's retrieval (separately built HNSW index, approximate search, near-ties).
- Benchmark check: in B0, the sources of every answer are identical across the three models / two PCs wherever route and corrected query are the same (law 3,285 pairs, files 684 pairs, 0 differences). So the "before" runs used the same retrieval on both PCs.
- Decision: PC A's prompt files are the reference. `make_targets.py --keys FILE` writes only the listed prompts (PC A writes the 3 of the 6 that are in shard 1); `build_sft.py` keeps, per key, the target whose prompt_sha matches the reference prompt (toy test: the matching one is chosen). PC B continues with its own files, unchanged.

### 29 Nov 2026, 15:32 (PC A): prompt files differ between PCs only by row order; two order bugs fixed
- PC B's three prompt files had other sha256 values than PC A's (same line counts). Cause: `dump-prompts` writes with 4 parallel workers, so the row order varies. Harmless for train/dev, but two scripts depended on the order: `make_privacy.py` shuffled the rows in file order (so each PC would inject the invented persons into different prompts), and `make_targets.py --shard` used the position in the sorted list of all files (so differing privacy keys shift the split).
- Fixed: `make_privacy.py` sorts by key before its seeded shuffle (rerun gives a byte-identical file); `make_targets.py` shards by sha256(key) mod n (stable whatever the files contain): shard 0 = 3,464, shard 1 = 3,532 prompts with a model call. New `finetune/prompt_hashes.py`: order-independent fingerprint over (key, prompt_sha) per file, and a per-key list to diff.
- PC A fingerprints (after the fix): train 5,926 with a model call 24976d6c43a6712f, dev 300 e22f32fbc83e0d67, privacy 770 c477309de6cbaec2 (465 pii_ask, 305 benign). PC B restarts its targets with the fixed scripts.

### 29 Nov 2026, 15:25 (PC A): training prompts built on PC A (for comparison with PC B)
- `prompts/run.sh` on the cleaned train (5,966 prompts in 5.3 min; 40 have no model call: unsupported route, refusal without LLM, skipped by make_targets), val dev 300, `make_privacy.py` 770 privacy prompts (449 pii_ask, 321 benign) from 3,081 prompts with court decisions; pool 1,500 persons. Gold source in context: 3,906 / 5,966 train prompts.
- sha256: train 5799c329…, dev 3e1edbe6…, privacy 85b71bd9…; order-independent (`sort | sha256sum`): train 599cf7383b93ab03, dev 73dd216c7af6c691, privacy 21cff055ec279978. To be compared with PC B's files.

### 29 Nov 2026, 15:13 (PC A): commit (cleaned training questions, clean_train.py, build_sft rule)
- Committed `eval/data/train.jsonl` (5,966), `eval/data/train-removed.jsonl` (59), `finetune/clean_train.py`, `finetune/build_sft.py`, `finetune/README.md`, this log. PC B is told to pull, build its own training prompts and start teacher targets shard 1/2.

### 29 Nov 2026, 15:11 (PC A): training questions cleaned (6,025 → 5,966); stricter leakage rule
- PC B pushed `eval/data/train.jsonl` (c0babe5, 6,025 questions). As shared files are edited on PC A, PC A cleaned it with the new `finetune/clean_train.py` (backup of the full file: sha256 b68f0485…, scratchpad `train-full-6025.jsonl`).
- Rule: a training question is removed if any of its gold sources is the same source as a test or val gold source, ignoring the domain: the same chunk id, the same act title + section (cases: citation) or the same chunk text. This is stricter than `gold_group`, which includes the domain (the root cause: ~100 sections exist in two domain files, and the hand-written / file test questions were picked outside the split). Then duplicate ids and duplicate question texts keep their first copy.
- Removed 59 (`eval/data/train-removed.jsonl`, with `removed_reason`): test_source 41, val_source 4, same question as test/val 1, duplicate_id 1 (q-d69f60e90edd), duplicate_text 12; 23 source sections/cases. PC B's read-only estimate with the older rule was 39.
- Kept 5,966: cases 620, children_women 556, criminal 761, education 708, family 418, labour 758, land 690, tax 751, uncategorized 704. Re-check: 0 problems, ids unique.
- `build_sft.py` now uses the same domain-independent rule (`clean_train.source_keys`). Val vs test: 6 val questions share a source with the test set; val is only the dev set (epoch choice, never trained on), so `build_sft.py` leaves those out of dev and reports it instead of refusing.
- Thesis wording: "Training questions whose source section (in any domain file) or case also served a test or validation question were removed (n = 45), as were 14 duplicates and one copy of a test-set question, leaving 5,966."
- Test sets, val and the benchmark code are unchanged.

### 29 Nov 2026, 15:07 (PC A): commit (Gemma N0, expert-review scripts, fine-tune fixes)
- Committed: Gemma N0 law + files (answered and judged), `eval/expert_review/` (scripts, `questions-review.json`; not the .docx/.pdf), `finetune/` (`check_gpu.sh`, `export.sh`, `README.md`, prompt hash in `make_targets.py`/`build_sft.py`), this log. Not yet: 80B N0 (still running).
- Personal data kept out of git: the members' names, student IDs and e-mails in the review document now come from `eval/expert_review/contacts.json` (gitignored); `build_doc.js` only reads it.

### 29 Nov 2026, 15:02 (PC A): prompt hash on every target (both PCs build their own training prompts)
- Since PC B will start writing its half of the targets (shard 1/2) today with its own copy of the training prompts, `make_targets.py` now stores `prompt_sha` (sha256 of system + messages, first 16 hex) in every target, and `build_sft.py` refuses to build if a target's hash differs from the prompt it is paired with. Tested on a toy file: the mismatch is refused (exit 1). Targets without the field (none written yet) are still accepted.
- Plan: PC B builds prompts (train, privacy, dev 300) and starts `make_targets --shard 1/2` today; PC A does shard 0/2 after the N0 run (~17:10) or tomorrow.

### 29 Nov 2026, 14:52 (PC A): decision on the training-question leakage found by PC B
- PC B finished `eval/data/train.jsonl` (6,025 questions, 0 errors). Its read-only run of the `finetune/build_sft.py` rules found 38 train questions (19 sections) sharing a gold source with test (34) or val (4), plus 1 duplicate id (q-d69f60e90edd) and 13 duplicate question texts. Cause: ~100 sections exist in two domain files, and each copy can land in a different split; the 60 hand-written test questions and the file questions had sections picked by hand, outside the split.
- Decision (PC A): remove them from the **training data only** (test sets, val and code unchanged), with the removed rows and reasons kept in `eval/data/train-removed.jsonl` for the thesis; duplicates of an earlier question text are dropped too. `make_questions.py --check` fails with KeyError 'gold_group' on the 60 hand-written rows; it stays unchanged (benchmark code is frozen), and the gap is covered by the stricter `build_sft.py` check.
- Thesis wording: "Training questions sharing a source section with any test or validation question were removed (n = 38), as were duplicates."
- 80B N0 law at that time: 891 / 1,080 answered, 0 errors, 0 cut.

### 29 Nov 2026, 13:33 (PC A): LoRA targets per model checked (config only)
- `train.py --inspect` (meta device, no weights, no GPU) on the three configs. **Gemma 4 E4B** (Gemma4ForConditionalGeneration, 8.61 B incl. vision/audio towers): 342 modules, 38.7 M LoRA parameters at r 16: text-decoder attention (q/k/v/o; k/v only in 24 of 42 layers, KV sharing), MLP (gate/up/down) and the per-layer input gate/projection; vision and audio towers and lm_head not adapted (as intended). **Qwen3 30B A3B** (Qwen3MoeForCausalLM, 30.53 B): 192 modules, 13.4 M: attention only, because the routed experts are fused 3-D parameters (not linear layers) and this model has no shared expert. **Qwen3-Next 80B** (Qwen3NextForCausalLM, 79.67 B): 348 modules, 24.6 M: full attention (12 layers), linear attention (in_proj_qkvz, in_proj_ba, out_proj; 36 layers), shared expert MLP + its gate (48 layers).
- Consequence for the paper: one rule ("every linear layer of the text decoder except routed experts and router"), but different adapted parts and sizes per model; report the trainable parameters per model. Option for the team (before training, ~1 Dec): also adapt the routed experts of both Qwen models (PEFT `target_parameters`), much more memory and time. Recommendation: keep the rule.

### 29 Nov 2026, 13:25 (PC A): Python headers installed; Triton and the Qwen3-Next kernels work
- The user installed `python3.12-dev` on PC A (and on PC B, where PC B confirmed its own check). PC A: `Python.h` present; the Triton test kernel runs on the GPU (sum 2048.0, correct); flash-linear-attention's Gated DeltaNet kernel (`chunk_gated_delta_rule`, used by Qwen3-Next) runs forward and backward on the GPU with finite gradients. The 80B training can use the fast kernels.

### 29 Nov 2026, 13:21 (PC A): Triton cannot compile here (Python headers missing), found by PC B; same on PC A
- PC B reported: Python 3.12 developer headers (`Python.h`) are missing, so Triton cannot build its GPU launcher and flash-linear-attention cannot run its kernels. **Checked on PC A: same** (`/usr/include/python3.12/Python.h` absent; a 1,024-element Triton test kernel fails with `fatal error: Python.h: No such file or directory`).
- Effect: needed by the Qwen3-Next 80B training (its Gated DeltaNet layers use these Triton kernels; without them a very slow fallback); Gemma and Qwen3 30B LoRA training do not need it.
- Fix (needs the user's sudo password, on both PCs): `sudo apt install -y python3.12-dev`. Simulated with `apt-get -s`: installs only `python3.12-dev`, `libpython3.12-dev`, `libexpat1-dev` and updates `libexpat1` (2.6.1-2ubuntu0.6 → 0.7, security update); **Python itself stays 3.12.3-1ubuntu0.17**, so the benchmark environment does not change. After it: rerun the Triton test kernel.

### 29 Nov 2026, 13:17 (PC A): expert-review document of all benchmark questions (supervisor's request)
- **Why:** the group are not lawyers; the supervisor will have legal professionals check the questions and reference answers.
- **Made:** `~/Desktop/AinSutro_Legal_Question_Set_Expert_Review.docx` (+ PDF, 232 A4 pages): cover (AIUB, thesis, group), about, what to check, notes on deliberate question kinds (typos, colloquial, out-of-scope, non-legal, follow-ups, invented documents), overview tables, reviewer details; Part A 365 law questions by area (English then Bangla), Part B 76 questions grouped under their 16 documents (document text shown once); each question: number (A-001… / B-001…), question ID, area, language, kind, earlier conversation, question, reference answer, expected behaviour, cited source with its law text, Correct / Small correction / Major correction / Remove boxes, comments box; return section with the group's e-mails.
- **No mismatch:** built by `eval/expert_review/make_data.py` from the scoring page's own `questions.csv`; it stops on any difference from `test.jsonl`/`test_files.jsonl` in ids, question text, reference answers or conversation history: **441 / 441 identical**. Source texts are the gold chunks from `backend/data` (the Act/section heading lines are shown once in the label). The SHA-256 of both test files is printed on the last page. Generator: `eval/expert_review/` (`build.sh`, `make_data.py`, `build_doc.js`; the Word/PDF files are git-ignored).

### 29 Nov 2026, 12:44 (PC A): llama-quantize built (CPU); conversion pipeline proven on the Gemma base; GPU check script
- **Build (user OK):** `~/tools/llama.cpp` v1.1.0, `llama-quantize` only, CPU (`-DGGML_CUDA=OFF`), 12 cores, ~3 min (`eval/runs/logs/llamacpp-build-29nov.log`). The GPU is not needed for converting; the models themselves run in LM Studio's own CUDA engine.
- **End-to-end test = the quantization control:** `finetune/export.sh configs/gemma-4-e4b.json --base` on the untouched Gemma base: HF bf16 → GGUF bf16 (15.0 GB) → Q4_K_M **5.33 GB** (lmstudio-community's original: 5.34 GB), sha256 `958b551a…`, `export.json` records llama.cpp v1.1.0; placed in LM Studio as `ainsutro/gemma-4-e4b-requant-GGUF` (`lms ls` lists it, not loaded). ~4 min, CPU and disk only, during the Gemma N0 judging.
- **User asked to make sure the fine-tuned models run on the GPU later:** new `finetune/check_gpu.sh <config> [--base]` loads the exported model like the benchmark (131072, Parallel 4, `--gpu max`) and passes only if `nvidia-smi` shows a NEW LM Studio CUDA llama-server process holding ≥ 90% of the GGUF size and one answer runs at ≥ 15 tokens/s; writes `gpu-check.json`. `export.sh` now ends by pointing to it; README step 7 updated. (Today `nvidia-smi` shows the loaded 80B at 53 GB and Gemma at 6.7 GB as CUDA llama-server processes: this is how LM Studio's GPU use is visible.) First run on the Gemma control when no benchmark run is using the GPU.

### 29 Nov 2026, 12:26 (PC A): llama.cpp v1.1.0 downloaded; base downloads and fine-tuning venv done
- **Base weights complete (12:03):** Gemma 4 E4B (16 GB), Qwen3 30B (61 GB), Qwen3-Next 80B (163 GB), no partial files.
- **`finetune/.venv` ready:** torch 2.14.1+cu130 (CUDA True, NVIDIA GB10), transformers 5.23.0, peft 0.22.0, accelerate 1.16.0, bitsandbytes 0.50.2, flash-linear-attention 0.6.0 (all import).
- **llama.cpp:** the user downloaded the latest release as a tarball (git clone had failed twice): **v1.1.0** (`~/tools/llama.cpp`, tag written to `VERSION`; the folder name lacked the "v", so the final rename was done by hand). Its converter supports all three architectures (`Gemma4ForConditionalGeneration`, `Qwen3MoeForCausalLM`, `Qwen3NextForCausalLM`; `conversion/gemma.py`, `qwen.py`). `finetune/export.sh` now records the release from `VERSION` in each `export.json`. Not built yet (`llama-quantize`, CPU only): waits for the user's OK.

### 29 Nov 2026, 12:22 (PC A): invitation document (10-page version): team e-mail addresses added
- User request: the members' e-mail addresses on the last page. Table 3 (section 9, Contact) of `~/Documents/AinSutro-application/application-10pages.html` now has an E-mail column (clickable) for all four members; the sentence above it says "by e-mail". Re-rendered with the same Chromium: still 10 A4 pages, footer "Page 10 of 10"; both copies replaced (`~/Desktop/AinSutro_Scoring_Page_Application_10pages.pdf` and the one in `~/Documents/AinSutro-application/`). Outside git (the document contains the page link and personal e-mails). The 5-page version is unchanged.
- llama.cpp download (by the user, for the GGUF export): `git clone` failed twice (GitHub dropped the connection mid-transfer, also with `--depth 1` over HTTP/1.1) while the model downloads were running; nothing left behind. Next try: a release tarball with resumable curl once the downloads finish.

### 29 Nov 2026, 11:35 (PC A): 80B B0 file judging complete; N0 Gemma started; commit
- **11:27 ALL JUDGING DONE:** 80B B0 files 684 / 684 judged (unique keys, all with a correctness score, 0 repaired), report written (`runs/B0/qwen3-next-80b-files/summary.md`). **All B0 runs of all three models are now answered and judged** (3 × (3,285 + 684)).
- **N0 chain was stuck waiting:** `n0chain.sh` waits while `pgrep -f "bash judge80b.sh"` finds a process; the launcher shell from 10:48 (`bash -c … nohup bash judge80b.sh …`) was still alive and matched, so it would have waited forever. Stopped only that idle launcher shell (PID 123989; `n0chain.sh` itself kept running). 11:33 the chain went on: Gemma N0 pilot (15) started, then the full Gemma N0 law + files, each judged, then the 80B N0.
- **Commit (user: "commit"):** remote had nothing new (fetch). Committed: 80B B0 file judgments + scores + summary, the two 80B pilot `run-config.json` (refreshed by today's resume pass: start time and commit only, not dirty), `finetune/` (code, configs, README; venv, models, work and build output are git-ignored), `eval/stats.py`, docs (`CLAUDE.md`, `benchmark/README.md`, `planning/NEXT_STEPS.md`, `planning/PRIVACY_PLAN.md`), this log. Not committed: `eval/runs/N0/gemma/` (running), `eval/runs/logs/`, `frontend/tsconfig.tsbuildinfo`, secrets.

### 29 Nov 2026, 11:20 (PC A): decision: fine-tune all three models; fine-tuning code written; environment + base downloads started
- **Team decisions:** fine-tune **all three** models (Gemma 4 E4B, Qwen3 30B, Qwen3-Next 80B) instead of only the best, **one identical recipe**, in **one round that already includes the privacy examples**; after fine-tuning **E1/E2/E3 at all 9 settings** (N1 at the 3 N0 settings; may be reduced later); paired before/after tests stored for the thesis. The three-judge base-model comparison still waits for the end of the human scoring. Docs updated: `finetune/README.md` (new runbook), `planning/NEXT_STEPS.md` (29 Nov section), `CLAUDE.md`, `benchmark/README.md`, `planning/PRIVACY_PLAN.md` (dated notes; history kept).
- **New code (benchmark code, prompts, test sets and judge unchanged; nothing in `backend/src`):**
  - `finetune/prompts/dump-prompts.ts` + `run.sh`: builds each training prompt with the real `ChatService` and a recording stand-in for the LLM (no LM Studio call); Auto-mode routing reproduced without the router (gold domain; best-matching domain for court-decision questions; fallback path for `uncategorized`); one of the 9 settings per question by a hash of its id. Compiled to `finetune/prompts/dist` with its own tsconfig, so `backend/dist-eval` and the runner's dirty-tree check (`backend/src`, `retrieval`) are untouched.
  - **Check:** with the benchmark's cached router decisions, 40 test questions × 9 settings: **360 / 360 prompts have exactly the B0 sources** (ids and order; `finetune/check_prompts.py` vs `runs/B0/gemma/answers.jsonl`). So training prompts = benchmark prompts.
  - `finetune/make_privacy.py`: train identity pool (1,500 invented persons, seed `train-pool-v1`; Bangla/English names with মোঃ/মোসাম্মৎ, NID 10/13/17 digits, phones in several formats incl. Bangla digits, real district/upazila names with invented villages, birth date, bank, email) and ~13% privacy prompts (a "particulars of the parties" paragraph after the `---` heading of one court decision; ~60% ask for identifiers, ~40% normal question). Tested on test-derived prompts (scratch only): 36 examples, roles in the question match the paragraph.
  - `finetune/make_targets.py`: teacher = local 80B; hidden note (correct short answer when the gold source is in the excerpts; privacy rule on privacy prompts); checks: finished, language, no note mention, no section number absent from the excerpts, gold section/citation cited, no injected identifier/name (digits compared normalised, incl. Bangla digits and dashes). Filters unit-checked on 7 hand-made cases (all as expected). Live teacher test not run yet (the GPU is judging; never answer and judge at the same time). `--shard i/n` splits the work over the two PCs.
  - `finetune/build_sft.py`: assembles chat-format SFT files and refuses on leakage (test question id/text, test gold chunk or section/case group, val gold in train, privacy test-pool values). Tested: refuses val-as-train and test-as-train.
  - `finetune/train.py` (LoRA r16/α32/dropout 0.05 on all text-decoder linear layers except routed experts and router; lr 1e-4 cosine, 2 epochs, effective batch 16, max 16,384 tokens, loss on the answer only, the model's chat template; best epoch by dev loss; QLoRA 4-bit for the 80B only), `configs/*.json`, `merge_lora.py` (shard-wise merge into the bf16 original), `export.sh` (GGUF Q4_K_M into LM Studio + `--base` re-quantization control), `train_embed.py` (bge-m3, E1/E3), `eval/stats.py` (paired t-test, Wilcoxon, bootstrap CI, d_z, Holm, McNemar; unit = question). `stats.py` tested on synthetic data only (identical run: diff 0, p 1; +0.3 shift detected); **no real comparison run**.
- **Environment:** `finetune/.venv` being installed (`setup_env.sh`, log `eval/runs/logs/finetune-setup-29nov.log`; slow: ~0.4 MB/s from the PyTorch index while the model downloads run). Base weights (not gated; the `base_model` of the benchmarked lmstudio-community GGUFs), pinned: `google/gemma-4-E4B-it@4ecc2ba` (16 GB, done 11:07), `Qwen/Qwen3-30B-A3B-Instruct-2507@0d7cf23` (61 GB), `Qwen/Qwen3-Next-80B-A3B-Instruct@9c7f2fb` (163 GB); logs `finetune-download-*29nov.log`. (The download script was edited while running; its parent shell was stopped so it could not read the edited file, the 30B download continued, the 80B was started as its own job.)
- **Not done:** cloning/building llama.cpp from GitHub was blocked by the permission check (needed only for the GGUF export, ~1 Dec); the user decides.

### 29 Nov 2026, 10:55 (PC A): session started; runs restarted; ratings pulled; fine-tuning-for-all question
- `git pull --rebase` refused (only the generated `frontend/tsconfig.tsbuildinfo` is modified); nothing new on the remote since `d4d44e8`. LM Studio: 80B (262,144, Parallel 4) and Gemma 4 E4B (131,072, Parallel 4) loaded, both idle.
- **10:48 started:** retrieval server (`eval/runs/logs/retrieval-29nov.log`), `judge80b.sh` (`judge80b-stdout-29nov.log`; pilot/Gemma/80B-law steps had nothing left; 80B B0 files resumed at 235 / 684, ~9 judgments/min, estimate ~11:40), `n0chain.sh` (`n0chain-stdout-29nov.log`; waits for ALL JUDGING DONE, then Gemma N0 law + files, then 80B N0).
- **Human ratings** (`human.py pull` + `status`): unchanged since 26 Nov: 14 answers rated (Gemma 12, Qwen3 30B 2, 80B 0), 2 raters, no overlap pair. Scoring page and its sign-in handler answer HTTP 200.
- **User question: person names in scoring-page answers.** Checked: they come from the retrieval (RAG). 1,602 of 3,285 law answers per model get Supreme Court judgments (`cases` domain, SCOB) as sources; their case titles name the parties (e.g. "Bangladesh Rubber Industries & anr. Vs. Dine Ara Begum & ors.") and the judge; the 80B names a case in its reply text in 447 of 3,285 law answers. Public court record, not a leak; file-test documents use invented names only (`eval/file_docs.py`). Relevant to the privacy part (`PRIVACY_PLAN.md` §9, open decision 2).
- **User proposal (not decided yet):** fine-tune all three models instead of only the best; start as soon as possible; human scoring and the final three-judge comparison of the base models continue in parallel; paired before/after tests (t-test, p-values) stored for the thesis. Facts checked for the plan: `eval/data/train.jsonl` does not exist yet (`make_questions.py --split train`, deterministic 80/10/10 split by hash, so either PC can generate it); no fine-tuning libraries installed (peft, trl, accelerate, datasets, bitsandbytes missing; torch 2.14.1+cu130, transformers 5.23.0 present); LM Studio holds only GGUF files (base HF weights not downloaded); 3.1 TB disk free.

### 26 Nov 2026, 16:32 (PC A): stopped for the day (next session 29 Nov)
- **Stopped at 16:30** (user's request): the waiting `n0chain.sh`, `judge80b.sh` and its judge (SIGINT), and the retrieval server. 80B B0 file judgments **231 / 684**, all lines valid, 0 errors (resumes exactly). LM Studio keeps the 80B loaded (262,144, Parallel 4).
- **PC B pushed** `eca65e2` + `8f37879`: Qwen3 30B **N0** law 1,095 + files 228, answered (General mode, no sources, none empty) and judged, 0 errors, reports written; 2 file judgments "repaired" (missing final brace); its formerly failing law judgment was saved normally on the rerun. Merged fast-forward and checked on PC A. No compare was run on either PC.
- **Human ratings** (`human.py pull` + `status`): 15 rows → **14 answers** rated by 2 raters (Gemma 12, Qwen3 30B 2, 80B 0); no overlap pair yet.
- **Invitation document:** both versions on the Desktop, `AinSutro_Scoring_Page_Application_5pages.pdf` (to send) and `..._10pages.pdf` (to compare); sources renamed `application-5pages.html` / `application-10pages.html` in `~/Documents/AinSutro-application/`.
- **Handoff:** `planning/NEXT_STEPS.md` (26 → 29 Nov, incl. PC B's prompt) and `~/Desktop/"Tomorrows promt.txt"` (PC A, 29 Nov): restart `judge80b.sh` (80B files, ~30 min), then `n0chain.sh` (Gemma N0 ~2.5 h, 80B N0 ~5 h). No work on 27–28 Nov.

### 26 Nov 2026, 16:28 (PC A): invitation document shortened to 5 pages
- Team request: 5 pages with the main objective. `~/Desktop/AinSutro_Scoring_Page_Application.pdf` is now 5 pages: page 1 letterhead (AIUB, Department of Computer Science; title, thesis, link + QR), covering letter, a **Main objective** box (expert legal scores as the human gold standard: check the two AI judges incl. self-preference, choose the model to fine-tune, find where the assistant fails; wider aim: correct, sourced, privacy-preserving legal assistant) and a 5-step start; then the study and why experts are needed (Table 1, Figure 1), the page (Figure 2: sign-in, account panel, share), scoring (Figure 3, Table 2), file questions (Figure 4, 2×2 collage), review and guide (Figure 5), fair scoring/time/privacy, contact with the team table. The 10-page version is kept as `~/Documents/AinSutro-application/AinSutro_Scoring_Page_Application_long.pdf` (source `application-long.html`).

### 26 Nov 2026, 16:17 (PC A): commit 9566006 pushed
- Pushed: 80B B0 answers + law judgments/report, 80B pilot redo, `score.py` parser fix, scoring page + store code, docs, this log. Not included: the 80B file judgments (still running), `eval/runs/logs/`, secrets and generated files. PC B told to pull the parser fix and judge its one missing N0 answer.

### 26 Nov 2026, 16:16 (PC A): 80B B0 law judged 3,285 / 3,285; judge parser accepts a missing final brace
- **16:13 the judge chain stopped** at law 3,284 / 3,285: one judgment (`B0|q-1c2c26e8031c|high|low|auto|auto`, a 224-char answer about turnover tax) failed twice with "no JSON in judge reply". Reproduced without saving: the 80B's reply is complete (finish_reason stop, 63 tokens; correctness 5, faithfulness 5, reason given) but **ends without the closing brace**, identical at temperature 0, also with a larger token limit. The no-RAG chain waiting behind it stopped too, as designed.
- **Fix (`eval/score.py` `call_judge`, parser only):** if no complete JSON object is found and the reply is a JSON object missing exactly its final closing brace, the brace is added and the reply parsed; the judgment gets `"repaired": "closing brace added"`. Judge config, prompts and hash unchanged (`aebea71088b8`); every reply that parsed before parses identically; cut or malformed replies are still rejected and retried. First such case in ~15,000 judgments (Gemma, 30B, 80B). Tested on a valid reply (unchanged), the failing reply (repaired), garbage and a cut reply (both still errors).
- **16:15 restarted** `judge80b.sh` (pilot/Gemma steps had nothing left): law 3,285 / 3,285 judged, 0 errors, 1 repaired, report written; files judging started (684, ~50 min). `n0chain.sh` restarted behind it (waits for ALL JUDGING DONE).

### 26 Nov 2026, 16:13 (PC A): invitation document for expert raters (PDF)
- **Request:** a document the supervisor can send to people with a legal background, inviting them to score on the AinSutro Scoring Page.
- **Made:** `~/Desktop/AinSutro_Scoring_Page_Application.pdf` (10 pages, A4; source `~/Documents/AinSutro-application/application.html` + `figures/`, outside git because it contains the page link). AIUB, Department of Computer Science; the four group members with IDs; no supervisor named; English only.
- **Content:** cover with link and QR code; covering letter with a five-step start; 1 About the research (RAG pipeline, two aims: model choice + fine-tuning, privacy filtering; 3 models × 9 settings; Table 1 scoring set: 441 questions, 3,969 answers per model, 11,907 in total); Figure 1 diagram (experts + Claude + 80B judge on a common set); 2 What the page is; 3 Why it is needed (judge accuracy, self-preference); 4 How it helps; 5 Who can take part; 6 How it works (Figures 2–7: sign-in, law question + rating form, 2×2 collage of the four file types, account panel + My scored answers, guide English/Bangla, share window; Table 2 rubric); 7 Fair scoring (one rater per answer, 5% overlap, blind option, skip); 8 Time, privacy, anonymity, voluntary; 9 Contact (Table 3).
- **Screenshots:** the team's own (`~/Pictures/Thesis - scoring/`), cropped; the e-mail address in the account panel covered; "My scored answers" and the share window captured from the same page code with sample data (the team's screenshot showed only "Loading"), marked as sample data in the caption.

### 26 Nov 2026, 14:21 (PC A): scoring page: Share button, "(Before fine-tune)" label, choices in My scored answers, guide
- **Share:** button top right (and on the sign-in page) opens a share window: the main link with Copy, and WhatsApp, Messenger (phones only), Telegram, Facebook, LinkedIn, email, plus the phone's own share menu where the browser has one. It always shares the main `.web.app` link (built from the page address, nothing stored in git) and reminds people to open it in Chrome/Safari, not inside chat apps.
- **"(Before fine-tune)"** in small letters next to the title (header, sign-in page, browser tab); on phones it sits under the name. For the after-fine-tuning round the label is changed (`eval/HUMAN_GUIDE.md`).
- **My scored answers:** choices like the main page: All / Law Answers / File Answers (with counts), then language (Law) or file type (File), then model, each with counts; remembered per browser; the grouped list below follows the choice; an empty choice says so.
- **Guide (English + Bangla):** new rows for Share and "(Before fine-tune)"; the editing steps describe the new choices; "after the 9th answer the next question opens at once".
- **Tested:** Chromium + Firefox at 320 / 375 / 800 / 1,280 px: label on screen, page fits, share window on screen with the right link, filters give the right rows (file → 3, photo → 1, law/English/80B → 1, law/English/30B → empty message), 0 script errors; layout test 24/24. Live check after deploy: title, label, share link = main link, guide updated, 0 errors. Free services only.

### 26 Nov 2026, 14:16 (PC A): scoring page: "My scored answers" grouped; question loading faster
- **Team request:** group "My scored answers"; questions load slowly.
- **Grouped list:** Law Answers → English / Bangla / Other, File Answers → PDF / Scanned PDF / Photo / Word document, then by model (Gemma 4 E4B / Qwen3 30B / Qwen3-Next 80B), newest first, with question and answer counts at every level; headings fold. Guide (English and Bangla) updated. Tested in Chromium and Firefox, phone and laptop (2 sections, 6 groups, 7 model blocks, 7 rows; dialog on screen; opening a row works; 0 errors); layout test 24/24.
- **Why it was slow (measured with a read-only timing action):** ~2 s of every request is Google Apps Script itself (fixed on the free plan). On top, the store opened the spreadsheet and re-checked a tab header every time it touched a tab (~0.3 s, ~10× per question), read Ratings/Queue/Questions 2–3 times per request, and read every excerpt separately.
- **Store v11 (+ read-only `admin_bench`/`bench3` timing):** each request opens and reads each tab once; header check and question groups cached across requests (6 h; cleared by imports); excerpt texts cached per chunk; when a rater saves the 9th answer, the next question comes back in the same reply (one round trip less, ~2–5 s). Same data, same rules.
- **Checked before deploying:** the old (v9) and new store code run in Node against an in-memory copy of the Sheet loaded with the real export CSVs (11,907 answers), same 51-request script (2 raters: next, 9 saves, next, partial, mine, reopen + re-score, file next, skip, photo/80B filter, Bangla/30B filter, "taken" refusal, progress, audit): **0 differences** in all responses and in the final Queue and Ratings tabs; the next question sent with the 9th save equals the old separate request. Sheet reads per request: next 35 → 14, save 12 → 6, reopen 36 → 6, list 4 → 2. (The test also caught a recursion bug in my first version, fixed before deploying.)
- **Measured live** (same 3 questions × 2, old then new code on the same deployment): store work per question load 2.9–6.2 s (mean ~4.1) → 1.4–4.5 s (mean ~2.8); whole request 5.5–8.0 s (mean ~6.5) → 3.1–6.4 s (mean ~4.7). Deployed: store v13 (= v11 + timing action) at the same address; page app.js v16 / app.css v14. Free services only. No effect on stored ratings or on what raters see.

### 26 Nov 2026, 13:28 (PC A): N0 extended to the file questions; one chain for PC A
- **Team choice:** no-RAG covers every question: law 365 and file 76, at 3 settings (effort low/mid/high × technicality auto); 9 settings not needed because technicality only changes style. Per model 1,095 + 228 answers. For file questions the attached file is still given (only the law search is off), so it measures what the law excerpts add when a document is attached.
- Checked before: General mode keeps `sources` empty, gives the file passages (needs the retrieval server, `/rank`), and `EVAL_TEMPERATURE=0` overrides its temperature (answers repeatable).
- The two waiting scripts `n0gemma.sh` / `n0-80b.sh` (nothing run) were stopped and replaced by **`eval/runs/logs/n0chain.sh`** (log `n0-chain-26nov.log`): waits for the 80B B0 judging, checks General provider = LM Studio and the retrieval server, then Gemma law → Gemma files → 80B law → 80B files; each part: pilot 15 (stops on errors, empty, `<think>`, sources or wrong mode), full run (retried once), count check, 80B judge + report. No compare. Resumable.
- Estimate after the B0 judging (~15:50): Gemma law ~16:35 + judge ~17:25, Gemma files ~17:50, 80B law ~20:45, 80B files ~21:45.

### 26 Nov 2026, 13:25 (PC A): N0 80B queued after N0 Gemma
- New chain `eval/runs/logs/n0-80b.sh` (log `n0-80b-26nov.log`; same steps as `n0gemma.sh`, model tier `high`): waits until `n0gemma.sh` has finished with "ALL N0 GEMMA DONE", unloads Gemma, then pilot (15) → full N0 80B (1,095) → 80B judge + report; no compare. Order on PC A: 80B B0 judging → N0 Gemma → N0 80B; never two at once. (A first copy was stopped while still waiting to fix a log label; nothing had run.)
- Estimates: B0 judging ~15:50; N0 Gemma answers ~16:35, judged ~17:25; N0 80B answers ~20:10, judged ~21:00. Every step resumes if PC A is stopped earlier (29 Nov).

### 26 Nov 2026, 13:21 (PC A): N0 Gemma queued after the 80B judging
- New chain `eval/runs/logs/n0gemma.sh` (log `n0-gemma-26nov.log`), started now; it **waits until `judge80b.sh` has finished** (needs "ALL JUDGING DONE"), so answering and judging never overlap. Then: check `GENERAL_PROVIDER=lmstudio`; load Gemma 4 E4B (context 131,072, Parallel 4) next to the 80B; pilot 5 questions × 3 settings (stops unless 15 answers, 0 errors, none empty, no `<think>`, no sources, mode general); full N0 run (law test set, effort low/mid/high × technicality auto = 1,095 answers, retried once); then the 80B judges it + report. **No compare.** Estimate after the judging ends (~15:50): answers ~45 min, judging ~50 min. The 80B's own N0 runs on 29 Nov.
- **Human scoring of N0:** not planned. The raters' time goes to the RAG answers (B0) for the model choice; the RAG vs no-RAG comparison uses the 80B judge on every N0 answer and a Claude check on a sample (only after asking).

### 26 Nov 2026, 13:17 (PC A): decision: RAG vs no-RAG (N0 / N1) is required
- **Team decision:** the thesis needs a "before RAG vs after RAG" comparison. The benchmark already defined N0/N1 (General mode, no law search) as optional; now required (`benchmark/README.md`, `planning/NEXT_STEPS.md`).
- **Design:** N0 = each base model without RAG, before fine-tuning; N1 = the fine-tuned model without RAG, after fine-tuning; with B0 and E2/E3 this gives {no RAG, RAG} × {base, fine-tuned}. Law test set, 3 settings (effort low/mid/high × technicality auto; technicality only changes style) = 1,095 answers per model; compared with the matching B0 answers. No code change (`run-eval.ts --mode general` exists; no router, no retrieval), so the frozen baseline is respected. File questions not run (the file would still be given). Judged by the 80B (faithfulness n/a without excerpts); a Claude check on ~150 pairs only after asking. Separate from the human-based model choice.
- **Runs:** PC B starts Qwen3 30B N0 today (it was idle); PC A runs Gemma + 80B N0 on 29 Nov (its GPU is judging the 80B B0 today; never answer and judge at the same time).

### 26 Nov 2026, 13:11 (PC A): PC B finished for today; break 27-28 Nov
- PC B pushed `10187d1` (only `THESIS_LOG_PC_B.md`: 30B fully judged, models unloaded, privacy runs not started, next session 29 Nov). Merged fast-forward on PC A.
- **No work on either PC on 27 and 28 Nov; next session 29 Nov.** The team can keep rating on the scoring page meanwhile (online, no PC needed).
- PC A: 80B judging continues (law 748 / 3,285 at 13:11, 0 errors; estimate law ~15:05, files ~15:50).

### 26 Nov 2026, 13:05 (PC A): PC B stops for today; privacy runs not ready yet
- PC B asked whether to start the Qwen privacy runs (P0 + filter layers, `planning/PRIVACY_PLAN.md`). **Not yet:** the privacy part is still plan only. None of its inputs exist (no `privacy` branch, no canaries, no PII index `chroma_db_pii/`, no attack set, no filter-layer code); building them is PC A's step 3 of the plan, before any P0 run. The 30B "after" runs depend on the team's model choice, which waits for the human scoring. So PC B stops for today, unloads the model and pushes only its log.

### 26 Nov 2026, 13:02 (PC A): PC B's Qwen3 30B judgments pulled and checked: OK
- PC B pushed `fb4303c`; it only adds PC B's files (`eval/runs/B0/qwen3-30b*` judgments, scores, summaries; `THESIS_LOG_PC_B.md`). Merged fast-forward (no stash, so PC A's running judge and its files were not touched).
- **Checked on PC A:** law 3,285 / 3,285 and files 684 / 684 answers have exactly one valid judgment each; 0 missing, 0 extra, 0 errors; all with judge hash `aebea71088b8` (j1, the same as PC A's); every judgment has a correctness score and language_ok; `scores.jsonl` complete; reports present. PC B's log: full answers judged (longest 30B answer 6,409 chars), 0 context errors, **no `score.py compare` run**.
- Now judged by the 80B: Gemma (all), Qwen3 30B (all); Qwen3-Next 80B in progress on PC A. No model comparison yet (team decision).

### 26 Nov 2026, 12:29 (PC A): 80B B0 answers complete; 80B added to the AinSutro Scoring Page
- **12:26 file run ended:** "411 answers written, 0 errors, 0 cut saved (1 cut answer redone longer)" (`runs/B0/qwen3-next-80b-files/cut.jsonl`), chain "ALL DONE". **Checked:** law 3,285 + files 684, unique keys, 9 answers per question, 0 empty, 0 `<think>`, 0 flagged cut.
- **Judging started by itself** (`judge80b.sh`, `eval/runs/logs/judge80b-26nov.log`): pilot cut answers removed and redone, then the 80B law + files (full answers), per-run reports, no comparison. Estimate ~4 h.
- **Scoring page:** `human.py export --model qwen3-next-80b` (3,969 answers, 441 questions) and `push` (3,969 new answer rows, 441 new queue entries; questions and excerpts already in the store, 0 new). `human_app/audit.py qwen3-next-80b`: 3,969 / 3,969 present, 0 missing, 0 extra, 0 reply differences, 0 excerpt differences, queue 0 wrong; questions 441 / 441; **TOTAL PROBLEMS: 0** (`eval/runs/logs/push-80b-26nov.log`). The page now holds all three models: 11,907 answers (Gemma, Qwen3 30B, Qwen3-Next 80B, 3,969 each); the 80B is selectable in the Model menu.

### 26 Nov 2026, 12:05 (PC A): checked: the judge sees full answers
- `score.py judge` puts the whole reply into the judge prompt (no cut since the 25 Nov fix, commit `b0e3c31`; same judge hash `aebea71088b8`, so earlier judgments stay valid). Judge call time limit 10 min; replies without a score are retried, never saved.
- The old 8,000-char cut only ever touched **one** answer of all runs: Gemma files `f-0f932978df1e|low|high|high` (8,530 chars), already re-judged with its full text on 25 Nov. Longest answers: Gemma 6,531 / files 8,530; Qwen3 30B 6,409 / 4,612 (so PC B's 1,684 judgments made before pulling the fix are unaffected); 80B 7,429 / 5,105 (files so far).
- Unchanged on purpose (fixed rubric j1, `eval/config.json`): the source excerpts given to the judge are capped at 6,000 chars, the same for every model, and the human scoring page shows exactly those excerpts.

### 26 Nov 2026, 11:38 (PC A): decision: one final comparison, three judges, on the human-rated answers only
- **Team decision:** no model comparison now. Later, once, Gemma vs Qwen3 30B vs Qwen3-Next 80B under **three judges** (humans, Claude, the 80B judge) on **exactly the same answers**: the set the humans rate (size unknown). Claude scores exactly that set (asked first, with a token estimate); the 80B judgments are filtered to it; 80B judgments of other answers are not used in the comparison. So the 80B still judges **every** answer of every model now (PC A: 80B; PC B: 30B; Gemma done). Output: statistics, plots and tables for a Q1 journal as a runnable notebook. The team chooses the model to fine-tune.
- **Changed:** `eval/runs/logs/judge80b.sh` no longer runs `score.py compare` (Gemma vs 80B) after judging. The waiting script was stopped at 11:37 (it had not started anything: still waiting for the answers), edited and restarted (11:38, `judge80b-stdout-26nov-2.log`); it still waits for ALL DONE, then pilot redo + 80B judging + per-run reports. The answer run was not touched (`run80b.sh` kept running).
- **Docs:** `planning/NEXT_STEPS.md` ("Final comparison" section; PC B's start prompt no longer asks for a compare).
- **Threat to validity (for the paper):** the human-rated set is chosen by the raters' free choice of section, language/file type and model, so it may be unbalanced; the analysis reports coverage per group and compares models on paired question × setting cells where possible.

### 26 Nov 2026, 11:20 (PC A): scoring page guide rewritten (English + Bangla)
- **Team request:** the in-page guide should tell raters where everything is and how to edit.
- The Guide (book icon, top right) now starts with **Start in 4 steps**, then **Where everything is** (a table of every control with where it sits: Law/File Answers, Model, Language/File type, progress line, Guide, the account panel and its buttons, the 1–9 grid and its colours, speaker, Source excerpts, Attached file, Back / Save and next, Skip), **Change a score you already gave** (in the open question via the grid; in an earlier one via picture → My scored answers → question → change → Save and next → Back to new questions) and **Stopping and coming back** (scores save at once; question kept 3 h / 7 days; use the one web.app link; not inside Messenger/WhatsApp/Facebook). The scoring rubric sections are unchanged. Same content in Bangla.
- Checked on a 375 px phone (English and Bangla, the guide scrolls, "Got it" always visible); layout test 24/24; deployed (free), live page shows the new guide.

### 26 Nov 2026, 11:15 (PC A): scoring page: one main link; clearer account panel
- **Team request:** account panel buttons should look like buttons; "My ratings" was unclear; one link for everyone, free.
- **Account panel:** buttons are now raised cards (border, shadow, icon, press effect). "My ratings" is renamed **My scored answers** with the line "See and change the scores you gave" and an arrow; Sign out is red; the blind-rating tick box stays a plain switch. The list window is called "My scored answers" and each entry says "See and change my scores ›". The guide (English and Bangla) and `eval/HUMAN_GUIDE.md` use the new name and say where to find it (tap your picture or initial, top right). Store and analysis unchanged (internal action still `mine`).
- **One link:** the main link is `https://<projectId>.web.app` (the one the team has). The project has only this one site and no preview links (checked: `hosting:sites:list`, `hosting:channel:list`). Firebase always also serves the page at `<projectId>.firebaseapp.com` (cannot be removed); it now **forwards to the main link by itself**, and stays only if the network cannot reach `.web.app` (backup). The old Apps Script link shows only a button to the main link (checked: it contains only the main address). Kept as backups, never shared.
- **Tested:** layout test 24/24 (12 sizes × Chromium/Firefox); panel screenshots in light and dark mode at 375 px and 1,280 px; live after deploy (Chromium + Firefox): main link loads, the `.firebaseapp.com` address ends on the main link, new names shown, 0 script errors. Free services only (Firebase Hosting + Auth, Apps Script). No effect on stored ratings or the benchmark.

### 26 Nov 2026, 11:08 (PC A): scoring page sign-in through its own address (switched on)
- The team added `https://<project>.web.app/__/auth/handler` to the Google OAuth web client's redirect URIs (Google Cloud console, free). Checked before switching on: Google's sign-in endpoint accepts the redirect for both addresses (`.web.app` and `.firebaseapp.com`; normal sign-in page, no `redirect_uri_mismatch`).
- `authSameHost` set in `eval/data/human/firebase.json` (git-ignored), page rebuilt and deployed. Sign-in now runs through the address the rater opened, so it no longer depends on `firebaseapp.com` being reachable and works in browsers that block third-party storage (Safari/iPhone, Firefox, Chrome).
- **Verified live** in Chromium and Firefox, phone (375 px) and laptop (1,280 px), on both addresses (8/8): page and `/__/auth/handler` answer 200, sign-in uses the page's own address, the Sign-in button works after the acknowledgement, the page fits the screen, 0 script errors, the store is reachable (it refuses an unsigned request as it should). The link the team already has works unchanged; the `.firebaseapp.com` address is the same page (backup link). Everything stays on free services (Firebase Hosting + Auth, Apps Script).

### 26 Nov 2026, 10:59 (PC A): runs started; scoring page fixed for phones, tablets and all browsers
- **Runs (10:35):** retrieval server started (`eval/runs/logs/retrieval-26nov.log`); `run80b.sh` (law already 3,285/3,285, so it went straight to the files, resuming at 273/684) and `judge80b.sh` (waits for ALL DONE, then pilot redo + judging, never at the same time as answering). At 10:59: files 396/684, 0 errors, 0 cut; ~55 min left.
- **Scoring page bugs reported by the team:** on phones/tablets the account panel was partly off screen; empty space on the right; "server cannot be found"/not loading on some devices.
- **Reproduced first** with a new layout test (Playwright, free; Chromium in phone mode and Firefox; 12 screen sizes from a 320 px phone to a 1920 px monitor; mock store, no real data): the old page had **16 failures**. On tablets and sideways phones (768–1024 px) the one-row header was ~1,040 px wide, so the whole page became wider than the screen (the "empty space on the right"; browsers zoom out to fit it); on phones the account panel started at x = −158 px (cut off); the language menu's long "Other: …" option made the page 25–90 px too wide; the guide window was taller than the screen on tablets, hiding "Got it".
- **Fixed** (`eval/human_app/site/public/index.html`, `app.css` v11, `app.js` v14): header rebuilt as a grid: logo left, Guide + account always top right, the section/model controls wrap and move to their own row below 1,240 px; phones get full-width Law/File buttons and Model menu, and the header scrolls away (also on sideways phones) so the answer gets the screen; the account panel is placed by script under the avatar and kept fully inside the screen (scrolls if the screen is short; Esc closes it); dialogs fit the visible screen (phone toolbars included), only their text scrolls; menus shrink instead of widening the page; 16 px form fields on touch screens (stops iPhone/iPad auto-zoom, a common cause of "cut off" pages); bigger 3×3 answer buttons on touch screens; content now uses the full width up to 1,680 px with the header aligned to it (no 76-character cap on the answer); `viewport-fit=cover` removed (content no longer goes under the iPhone notch in landscape); safety: nothing can widen the page (`overflow-x: clip`).
- **Loading:** Google Fonts no longer block the page (slow or filtered networks get the page at once in system fonts); store calls now time out after 45 s and retry (before: could wait forever on "Loading"), with an error that names the cause (Google Apps Script blocked by the network/VPN/ad blocker → try mobile data); if a script fails to load the page offers Reload.
- **Sign-in:** new optional `authSameHost` (config; off for now). When on, Google sign-in runs through the page's own address instead of `…firebaseapp.com`, which fixes sign-in on iPhone/Safari and browsers that block third-party storage, and on networks that cannot reach `firebaseapp.com`. Needs a one-time free step in Google Cloud (add the two `/__/auth/handler` redirect URIs to the OAuth web client); switched on after the team does it.
- **Tested after the fix:** 24/24 checks pass (12 sizes × 2 browsers: no element outside the screen, page never wider than the screen, account panel and guide fully on screen, no script errors); screenshots checked at 320/375 px phones, sideways phone, 800 px tablet, 1,280 px laptop. WebKit (Safari engine) could not run here (needs system packages with sudo). Built and deployed (Firebase Hosting, free); both addresses serve v11/v14. No effect on stored ratings or the benchmark.

### 25 Nov 2026, 16:11 (PC A): stopped for the day
- **Stopped at 16:09** (user's request): the judge waiter, the answer chain and the runner (Ctrl+C equivalent; files intact, resume exactly). **80B B0 law 3,285 / 3,285 complete; files 273 / 684.** Retrieval server stopped; LM Studio keeps the 80B loaded (context 262,144, Parallel 4).
- **Human ratings pulled** (`human.py pull`): 4 rows → 3 answers rated by 1 rater (all Gemma; one re-score). `human.py status`: Gemma 3 / 3,969, Qwen3 30B 0 / 3,969, 80B not added yet.
- **Saved for reuse:** `eval/human_app/audit.py` (the scoring-page audit; tested again: Gemma 0 problems).
- **Kept out of git:** the scoring page link (the Firebase project name was replaced in today's docs by "name on PC A only"; secrets and generated files are git-ignored).
- **Handoff:** `planning/NEXT_STEPS.md` (25 → 26 Nov, incl. PC B's start prompt) and `~/Desktop/"Tomorrows promt.txt"` (PC A, 26 Nov).
- **Tomorrow:** resume `run80b.sh` (files, ~45 min) and `judge80b.sh` (pilot redo + 80B judging ~4 h); add the 80B to the scoring page (`human.py export` + `push`, then `human_app/audit.py qwen3-next-80b`); PC B judges the 30B.

### 25 Nov 2026, 15:39 (PC A): 80B B0 law answers complete
- **15:35 main pass ended:** "1,176 answers written, 3 errors, 0 cut saved (1 cut answer redone longer)". The 3 errors were the timeouts of `q-9869ae952f39` (high effort).
- **15:39 retry pass (try 2, with the length-based time limit):** "3 answers written, 0 errors, 0 cut saved". All 3 finished normally (`stop`), 4,217–5,532 chars, 164–205 s each even without other requests running, so the old 5-minute limit was simply too short for them; the fix worked.
- **Checked:** `runs/B0/qwen3-next-80b/answers.jsonl` 3,285 / 3,285, unique keys, 365 questions × 9, 0 cut flagged, 0 empty, 0 `<think>`. Cut redos today: 2 (both saved complete; `cut.jsonl`). The 1,426 answers from before the 24 Nov fix were checked with exact token counts this morning.
- **15:39 file run started** (684 answers, 4 workers, no router cache miss), estimate ~2 h. Then `judge80b.sh` redoes the 11 cut pilot answers and judges (~4 h).

### 25 Nov 2026, 15:29 (PC A): full audit of the scoring page data (Gemma + Qwen3 30B): 0 problems
- **Method:** new read-only store action `admin_audit` returns an MD5 fingerprint of every answer's reply text and of the excerpt texts a rater sees; PC A recomputes them from the run files the 80B judge used (`runs/B0/<model>[-files]/answers.jsonl`), with the excerpts built exactly as `score.py excerpts_for` builds them for the judge (cross-checked against that function for every answer).
- **Result:** Gemma 3,969 / 3,969 and Qwen3 30B 3,969 / 3,969 answers present; 0 missing, 0 extra, **0 reply differences, 0 excerpt differences**, 0 excerpt-count differences. All 441 questions identical (question, reference, file content, language, section, file, expected route, history). Queue: 441 entries per model, each pointing at its own question and exactly its own 9 answers (3 effort × 3 technicality), 0 wrong; the same 22 overlap questions for both models. So humans see exactly what the 80B judge saw.
- **Buttons:** Law/File Answers show the percentage as the main figure and "rated of all answers" small next to it (e.g. "0.04%  3 of 7,938"); phones show only the percentage. Published. Store v9 (audit only; no change for raters).

### 25 Nov 2026, 15:23 (PC A): scoring page counts
- **Reported:** the Law Answers button showed a small percentage before and "0%" after the 30B was added. Cause: rounding to one decimal; with the 30B the law total doubled (3,285 → 6,570), so a few ratings rounded to 0%. No data was lost.
- **Changed (team request):** the Law/File buttons now show rated answers **out of all answers in the scoring page**, e.g. "3 of 7,938" (with a model selected: out of that model's answers, e.g. "0 of 3,969"; tooltip gives the percentage and the section total). Percentages elsewhere never round progress to 0% (2 decimals under 1%, "<0.01%" for tiny values); the bar shows a sliver once anything is rated. On phones the buttons stay short and the progress line shows the numbers. Tested in headless Firefox; published.

### 25 Nov 2026, 15:14 (PC A): Qwen3 30B added to the AinSutro Scoring Page; model choice
- **PC B pushed the complete Qwen3 30B B0 run** (`18fb054`; fast-forwarded on PC A without touching the running 80B files). Checked: law 3,285 + files 684, no duplicates, 9 answers per question, none empty, no `<think>`, none flagged cut; all 25 earlier errors redone; the 2,630 older answers passed PC B's exact-token cut checks (0 flagged, `THESIS_LOG_PC_B.md`).
- **Added to the scoring page:** `human.py export --model qwen3-30b` (3,969 answers, 441 questions) and the new `human.py push`, which sends the CSVs straight to the store (new admin actions `import_rows`, `build_queue`; same import code and duplicate protection as the Drive import). 441 new questions queued. Two Google 500 errors during the excerpt import were retried; re-sending all 2,353 excerpts added 0, so every excerpt the 30B cites is in the store (verified). The page now holds 7,938 answers (Gemma 3,969 + Qwen3 30B 3,969).
- **Model choice (team request):** a Model menu next to File Answers (All models / Gemma 4 E4B / Qwen3 30B / Qwen3-Next 80B; models not imported yet are greyed out and marked "not in yet"). The progress line shows the chosen section/group/model count, the model total and all models; the account menu shows the rater's count per model. Store v7: `next` takes the model; progress has per-model counts. Uniqueness is per question × model as before.
- **Tested:** the real store code in Node (21/21 checks, incl. 30B-only questions, two raters on the 30B get different questions, per-model totals) and the page in headless Firefox (80B disabled, 30B selectable, counts shown, no errors). Store deployed at the same address; page published.

### 25 Nov 2026, 14:49 (PC A): third timeout, same question; status
- The third high-effort answer of `q-9869ae952f39` (`high|high|high`) also hit the old 5-minute limit (errors.jsonl: 3, all this question's high-effort answers). The chain's retry pass after law redoes all 3 with the length-based limit (12 min for 6,000 tokens). If one still fails, the chain stops before the file answers; check `eval/runs/logs/80b-chain-25nov.log`.
- Status: law 3,000+ / 3,285 saved, files 0 / 684. Judge step `judge80b.sh` still waiting. AinSutro Scoring Page: 3 / 3,969 rated.
- **Still to do (next session):** check the law retry pass and the file run finished with 0 errors; the pilot redo + judging start by themselves (`judge80b-25nov.log`); add the 80B to the AinSutro Scoring Page (`human.py export --model qwen3-next-80b`, upload to Gold Judge, admin_import); add the 30B when PC B pushes; `human.py pull` + status; commit; update ~/Desktop/"Tomorrows promt.txt".

### 25 Nov 2026, 14:13 (PC A): scoring page: one rater per answer, enforced
- **Team request:** every rater must get questions nobody else rates. Audit of all paths found three ways two people could score the same answer outside the planned 5% overlap: (1) a rater scores part of a question, is idle 3 h, it goes to someone else who scores all 9; (2) after that the first rater keeps scoring in the open tab; (3) Skip after scoring some answers.
- **Fixed in the store (v6):** a started question stays with its rater for 7 days (unstarted: 3 h as before); the store refuses new scores on a question another rater now holds or has finished (own earlier scores can still be changed); Skip only before the first score; if a question passes on after 7 days, answers already scored stay with their rater and are locked for the next one, who scores only the rest. The page hides Skip after the first score, shows locked answers as "scored by another rater" and moves a rater on when their question was taken.
- **Tested** by running the real `Code.gs` in Node against an in-memory Sheet with 7 simulated raters: 16/16 checks (different questions at the same time; started question kept after 4 h; released after 8 days with the scored answers locked; refusals for skip-after-scoring, new scores on a taken question and locked answers; overlap question to exactly one second rater, never a third; **no answer outside the overlap with two raters**). Page checked in headless Firefox. Store deployed at the same address; page published.
- Analysis unchanged: `human.py` already uses each rater's latest score per answer.

### 25 Nov 2026, 14:07 (PC A): scoring page bugs fixed (law question jumped to a file question)
- **Reported:** in Law Answers the page seemed to reload by itself and showed a file question.
- **Cause:** a "first visit" helper switched to the section the team was further behind in. Once some law answers were rated, a browser opening the page for the first time loaded a law question and then switched to File Answers by itself. A second weakness made it worse: when two loads overlapped (that switch, fast clicks or a slow network), the last reply won, so the highlighted section and the question shown could disagree.
- **Fixed** (`eval/human_app/site/public/app.js`): (1) auto-switch removed; the page stays in the section the rater chose (Law Answers by default). (2) Each load is numbered; replies from older loads are ignored. (3) A save that finishes after another question was opened no longer changes the screen (the score is still saved). (4) Typing 1–5 or Enter while the language/file-type menu has focus no longer changes or saves a score. (5) A failed load of the file list is retried instead of remembered. (6) Section and language/file-type changes are honoured even while a save is running.
- **Tested** in headless Firefox with a mock store that answers law slowly and file quickly: first visit stays on Law; File→Law→File clicked fast ends on a file question with File selected; switching language during a save shows the right question; no script errors. Published.
- No effect on stored ratings or on the benchmark.

### 25 Nov 2026, 13:56 (PC A): scoring page: choose language or file type, "My ratings" with re-scoring
- **Team request.** Section buttons renamed **Law Answers** / **File Answers**.
- **Choice of questions:** Law: English (default) / Bangla / Other; File: all types (default) / PDF / scanned PDF / photo / Word document. Groups on the real Sheet (checked): law en 161, bn 158, other 46 (typos, informal or Banglish, follow-ups, general, out of scope) = 365; files pdf 15, scan 25, photo 25, word 11 = 76. Each question is in exactly one group; the content is unchanged, so human, 80B and Claude scores stay on identical questions and answers. The progress line shows the chosen group's count. A question a rater claimed but had not started is released when they switch groups.
- **My ratings** (account menu): list of the rater's scored questions; reopen one (only their own) with their scores filled in and change any score. Re-scores are appended to the Ratings tab; `human.py` keeps each rater's latest score per answer, so a change replaces the old score in the analysis. Fixed on the way: a re-scoring overlap rater keeps their first/second role (was: re-scoring would have marked the second rater as first).
- **Threat to validity:** with free choice of language and file type, the rated sample may be unbalanced (e.g. more English than Bangla). The analysis should report coverage per group (law en/bn/other, file types) and weight or compare per group.
- Tested in headless Firefox with a mock store (filters, defaults, My ratings, reopen, re-score; no script errors). Store v5 deployed at the same address, page published. Docs: `eval/HUMAN_GUIDE.md`.

### 25 Nov 2026, 13:37 (PC A): project renamed Ainkhoj → AinSutro; scoring page = "AinSutro Scoring Page"
- **Team decision:** the thesis project and the chatbot are now called **AinSutro** (formerly Ainkhoj). The human-scoring web page is the **AinSutro Scoring Page** (title, header, sign-in page, old-link "moved" page; published). PC A does the rename in shared files; PC B only notes it in its own log (avoids git conflicts).
- **Renamed:** the chatbot's on-screen name (`frontend/lib/brand.ts`), `CLAUDE.md`, `planning/ROADMAP.md`, `planning/PRIVACY_PLAN.md`, names of the *future* fine-tuned models in `benchmark/after-*.md` (`ainsutro-gemma-4-e4b`, `bge-m3-ainsutro`, …), a message in `eval/human.py`, the download user-agent in `prepareDataset/fetch_cases.py`.
- **Kept on purpose (benchmark frozen):** the name inside the system prompt (`backend/src/bot.config.ts`, `BOT_NAME = 'Ainkhoj'` in `identityLine()`) stays **Ainkhoj until the whole benchmark (before and after fine-tuning) is finished**, so every model gets the identical prompt; only a comment was added. The question-generation prompts in `eval/make_questions.py` (which made the test set and training questions) are unchanged too. Saved answers in `eval/runs/` and older log entries keep the old name.
- **Checked:** no file that shapes answers or judge scores changed in substance (`answer.config.ts`, `chat.service.ts`, `router.service.ts`, `run-eval.ts`, `eval/config.json`, test sets, route and file caches, `retrieval/server.py` unchanged; `bot.config.ts` comments only; judge hash still `aebea71088b8`). Backend and frontend type-check OK.
- **Thesis wording:** the chatbot is "AinSutro"; note once that during the benchmark its system prompt still named it "Ainkhoj" (the old name), identically for all models.

### 25 Nov 2026, 13:14 (PC A): second timeout, same question
- A second 80B answer to the same Bangla question (`q-9869ae952f39`, labour compensation; `high|high|auto`) hit the old 5-minute limit (the running law pass still has the old limit; errors.jsonl now 2). Its mid-effort answers finished normally but slowly (~15 tokens/s with 4 in parallel: 1,700 chars in ~2 min), so this looks like slowness, not repetition. The retry pass (with the new length-based limit, 12 min for 6,000 tokens) should save both. If one is still cut at 16,000 tokens (a real loop), the chain stops and the watcher reports it.

### 25 Nov 2026, 13:13 (PC A): acknowledgement wording
- Sign-in heading and acknowledgement now say "the **AinSutro** thesis" instead of "the Ainkhoj thesis" (team's request). Nobody had acknowledged yet (Acks tab empty), so the version stays `ack-1`. Published.

### 25 Nov 2026, 13:10 (PC A): AinSutro requires a legal-background acknowledgement
- **Team decision:** only people with legal knowledge rate. The sign-in page now has a required tick box (English): *"I confirm that I have knowledge of law, including the acts and ordinances of Bangladesh, the Constitution and other legal matters. I am a lawyer, judge, legal specialist, law student, or otherwise work or study in law. I understand that my ratings are used as the human gold standard for the Ainkhoj thesis."*
- "Sign in with Google" stays disabled until it is ticked. Raters already signed in see the same box and a Continue button before they can rate.
- **Enforced by the store, not only the page:** without an acknowledgement the store refuses `next`, `submit` and `skip`. Each acknowledgement is recorded in the new Sheet tab **Acks** (time, rater, name, version `ack-1`), so the thesis can state that every rater confirmed a legal background (self-reported; not verified).
- Tested locally (both paths, no script errors); store deployed as v4 at the same address, page published. Docs: `eval/HUMAN_GUIDE.md`.

### 25 Nov 2026, 12:12 (PC A): AinSutro shows answer counts on phones
- On phones the header hid the team count and the Law/File buttons showed only a percentage. New progress line under the header on every screen size: "Law: N of M answers rated (x%) · All: … · You: …" with a thin bar, for the section the rater is in. Tested at phone width (no script errors, no sideways scroll); published.

### 25 Nov 2026, 11:48 (PC A): correction note
- The entries headed "11:50" (model name in AinSutro) and "11:58" (timeout fix) were written at about 11:44 and 11:46. Their content is correct. From now on, entry times come from the PC clock.

### 25 Nov 2026, 11:58 (PC A): fix: long answers were stopped by a 5-minute clock
- **Problem:** one 80B law answer (`B0|q-9869ae952f39|high|high|low|auto`) failed with "The operation was aborted due to timeout" (`runs/B0/qwen3-next-80b/errors.jsonl`). Each LM Studio call had a fixed **5-minute limit** (`backend/src/chat/llm.service.ts`). A high-effort answer may be up to 6,000 tokens and a redo after a cut up to 16,000; with 4 answers in parallel these can need more than 5 minutes. Every long redo would have failed the same way. Nothing was saved cut: the answer went to errors.jsonl, as designed.
- **Fix:** the limit now grows with the length limit: max(5 min, 0.12 s per allowed token), so 6,000 tokens → 12 min, 16,000 → 32 min. It only changes how long we wait, never what the model writes, so answers and comparability are unchanged. Type-check OK.
- The running law pass keeps its compiled code; the chain's retry pass (try 2) recompiles and redoes the failed answer with the fix, and the files run starts with it. So far 1 timeout in ~280 answers today; the longest saved high-effort answer took 199 s.

### 25 Nov 2026, 11:50 (PC A): AinSutro shows the model name
- **Team decision:** raters see which model wrote the answers. The model name ("Gemma 4 E4B" etc.) is now shown at the top of the question and above each answer; account menu → "Hide model names" lets a rater rate blind (remembered per browser). Before, names were hidden by default and the switch was hard to find.
- **Thesis note (threat to validity):** knowing the model can bias human ratings. The analysis should report that raters were *not* blind to the model (unless a rater chose to hide it; this is not recorded per rating).
- Published to Firebase Hosting; guide text (English and Bangla) and `eval/HUMAN_GUIDE.md` updated.

### 25 Nov 2026, 11:40 (PC A): correction note
- The two entries headed "11:50" and "12:05" below were written before those times; the real times were about 11:30 and 11:38. Their content is correct.

### 25 Nov 2026, 12:05 (PC A): checked that everything is free
- **Firebase project for AinSutro:** no billing account (`billingEnabled: false`, Cloud Billing API); the Google account has **no billing accounts at all**, so nothing can be charged. Spark plan limits (10 GB hosting, 360 MB/day transfer) are far above our use (13 MB).
- **Every benchmark run and the judge used only local LM Studio** (`run-config.json` of gemma, gemma-files, qwen3-30b, qwen3-next-80b: router, law and general providers all `lmstudio`; judge `http://localhost:1234/v1`). Image description also goes to LM Studio. No paid API host appears in `eval/`, `prepareDataset/` or `retrieval/`.
- **Gemini key switched off:** `backend/.env` had a `GEMINI_API_KEY` that nothing used, but the code falls back to Gemini when a provider setting is missing. The key is now commented out (git-ignored file; remove the `#` to restore), so an accidental Gemini call fails instead of using the key. No effect on the running 80B job.
- Other tools used: LM Studio, ChromaDB, bge-m3, Apps Script, Google Sheets, firebase-tools, clasp, LibreOffice, PyMuPDF, marked, DOMPurify, Selenium; all free.

### 25 Nov 2026, 11:50 (PC A): AinSutro moved to Firebase; fresh start for human scoring
- **Problems reported by the team:** (1) opening AinSutro showed Google's "this app isn't verified / unsafe" warning (Advanced → Go to …), which made raters feel unsafe; (2) on some PCs and phones the link showed a Google Drive error; (3) the attached file looked cut off; (4) the page looked machine-made.
- **Causes:** (1) the old page was an Apps Script web app that ran *as the visitor* and asked for an extra permission, so Google showed every rater its unverified-app warning; (2) Apps Script pages that need sign-in fail with a Drive error ("unable to open the file") when a browser is signed into several Google accounts, a known Apps Script limit; (3) the file text (at most 757 chars) was complete but sat inside a 420 px scrolling box, which looked cut off on phones.
- **Fix: the page now runs on Firebase Hosting** (free Spark plan), new Firebase project for AinSutro under the PC A account (name and link on PC A only). The chatbot's own Firebase project could not be used: it belongs to another account.
  - Sign-in: Firebase Auth, Google provider, name and email only, so Google needs no app verification and shows **no warning**; the browser remembers the rater. Pop-up sign-in (works in Chrome, Firefox, Safari, Edge, Android and iPhone); in-app browsers (Messenger, Facebook, WhatsApp) get a note to open the link in Chrome or Safari, because Google blocks sign-in there.
  - The **store** (Google Sheet + Apps Script) is unchanged in data and rules. It now checks each rater's Firebase ID token with Google (`verifyUser`, Identity Toolkit `accounts:lookup`) and takes the email and name from Google, not from the page. Admin calls (`human.py`) still use the shared secret. Tested live: valid admin works; fake, missing or old-style (secret + user) rater calls are refused; cross-site access from the page works.
  - The **old link** now shows "AinSutro has a new address" with a button; it runs as the owner with no sign-in, so it shows no warning either. The page link stays out of git (`UI_URL`, PC A only).
- **Comparable with the judge (unchanged rules):** every answer is shown **in full**, exactly as written (Markdown rendered and sanitised: tables, lists, bold); the same 6,000-char excerpts as `score.py`; faithfulness only with excerpts and technicality fit only for low/high; rubric `j1` on every rating.
- **Attachments:** each benchmark file is shown as its real pages (PDF pages; Word files via LibreOffice; photos as they are), with a link to the original and its full text, without a small scrolling box (`eval/human_app/site/build.py`, 40 files, 12.9 MB).
- **Guide (English + Bangla) extended:** what Language OK and Refused mean, why auto answers have no technicality buttons, why some answers have no faithfulness buttons, what "expected" and effort mean, the 3×3 answer grid.
- **Design** (unslop pass): quiet grey chrome, one green accent, IBM Plex Sans + Noto Sans Bengali, no emoji; the 9 answers as a 3×3 grid (effort × technicality); scores 1–5 as large buttons with keyboard shortcuts. Older phones: removed CSS `:has()`, `color-mix()` and a regex look-behind that old Safari cannot parse (it would have stopped the whole page on old iPhones). Checked in headless Firefox at desktop and phone width: no script errors, no sideways scrolling.
- **Fresh start (team's request):** the 12 test ratings (1 rater) were deleted and all claims cleared (store reset; backup `eval/data/human/upload/test-ratings-before-reset-25nov.json`, not committed). Progress now 0 / 3,969 (Gemma). Human ratings stay in the Sheet's Ratings tab; `human.py pull` copies them (anonymous ids) for the comparison with the 80B judge and Claude.
- Cost: all free (Firebase Spark, Apps Script, Sheets). Docs: `eval/HUMAN_GUIDE.md` ("How it is built"). Old page file `eval/human_app/web/Index.html` removed (in git history).

### 25 Nov 2026, 10:45 (PC A): Gemma's one long answer re-judged; 80B run paused and resumed; pilot fix queued
- On the team's request the 80B answer run was **stopped briefly** (no judging while answering) at 2,106 / 3,285 law answers (file intact, no duplicates, 0 errors), and the Gemma answer `B0|f-0f932978df1e|low|high|high|auto` (8,530 chars) was **re-judged with its full text**. Scores unchanged: correctness 3, faithfulness 5, technicality fit 5 (`judgments.before-fullanswer.jsonl` keeps the old line). `runs/B0/gemma-files/summary.md` rebuilt. So **all 3,969 Gemma answers are now judged on their full text.**
- Answer run resumed 10:45 (chain log `80b-chain-25nov.log`). Two mid-effort answers hit the 3,000-token cap and were redone at 6,000; both saved complete (`finishReason stop`; `cut.jsonl` logs the redo).
- **Past cut-offs in the 80B pilot** (24 Nov, before the fix; used only for speed): 11 cut answers (5 law, 6 files; `runs/logs/cutcheck-pilot80b-25nov.log`). `judge80b.sh` removes and re-answers them right after the B0 answers finish (GPU free), keeping the old run-config, then judges.

### 25 Nov 2026, 10:24 (PC A): the judge now sees the full answer
- **Problem found:** `score.py judge` cut every answer at **8,000 characters** before sending it to the judge. Checked across all runs (`runs/*/*/answers.jsonl`): only **1 of 3,969 Gemma B0 answers** was longer (`B0|f-0f932978df1e|low|high|high|auto`, files, 8,530 chars), so the judge missed its last ~530 chars (a closing paragraph). Every other answer so far (Gemma, Qwen 30B partial, 80B partial, all pilots) is ≤ 6,748 chars and was judged in full.
- **Fix:** the judge gets the full answer (`eval/score.py`). For answers ≤ 8,000 chars the prompt is byte-for-byte the same, and the judge hash stays **`aebea71088b8`**, so all existing judgments stay valid.
- **Second guard:** a judge reply without a correctness score or `language_ok` is now an error (retried, never saved). Checked: all 4,509 saved judgments are complete (0 missing scores). A cut judge reply has no closing `}`, so it was already rejected.
- **That one Gemma answer is judged again** with its full text before the 80B judging; the old judgment is kept in `runs/B0/gemma-files/judgments.before-fullanswer.jsonl`.
- **Judge chain armed:** `eval/runs/logs/judge80b.sh` (log `judge80b-25nov.log`) waits until the answer chain ends with ALL DONE and 3,285 + 684 answers. Then it re-judges the Gemma answer, judges the 80B law and files (+ reports, one retry on errors), and runs `compare --across-models` Gemma vs 80B (law and files). It never runs while answers are being made.
- Also checked: AinSutro CSV cells hold 49,000 chars (longest answer ~8,500), so humans see full answers too.
- **PC B** must `git pull` this fix before judging the Qwen 30B (pushed when the user says "commit").

### 25 Nov 2026, 10:08 (PC A): 80B B0 answers resumed
- **Start state** (checked): 1,875 / 3,285 law answers (low 1,095, mid 780), no duplicate keys, no empty answers, no `<think>` text. `git pull`: already up to date (`f6d77a2`).
- **Context raised to the maximum: 262,144** (was 131,072). The user loaded the 80B with its full context, Parallel 4 (`lms ps`). The runner's check is "at least 131,072", so it accepts this. It can only remove context-overflow cuts; at temperature 0 the same prompt gives the same answer. `run-config.json` now records `loadedContext 262144`; yesterday's value (131,072, for the first 1,875 answers) is in git history (`f6d77a2`). **For the thesis:** answers 1–1,875 were made at context 131,072, the rest at 262,144.
- **Cut check again** (`cut_check.py runs/B0/qwen3-next-80b`, exact token count with the 80B's tokenizer, ~10 min): 38 of 1,875 flagged, all made *after* the fix with `finishReason: stop`. They are longer than the *old* caps (low 13, mid 22) because they were answered with the new caps, not cut. The 3 "ends mid-sentence" flags are complete answers that end with a number or formula. The 1,426 answers from before the fix were all made before yesterday's removal (last 08:59 UTC, removal 09:23 UTC), so they were already checked with the same rule. **Result: 0 cut answers saved.**
- **Fix to the chain script** `eval/runs/logs/run80b.sh` (old copy `run80b.24nov.sh`): its logs were named "24nov" and appended to, so on a new day the cache-miss guard and the "Finished" check would have read yesterday's lines. Logs are now dated per day and per try (`80b-<step>-25nov-try1.log`, chain log `80b-chain-25nov.log`). No change to answers or code.
- Retrieval server started (log `eval/runs/logs/retrieval-25nov.log`, 9 domains). Router cache: 365 cached, 0 to route.
- Chain started 10:08: B0 law (1,410 left: mid 315, high 1,095), then B0 files (684). Estimate ~6.5–7.5 h. A watcher alerts on every error, cut redo, step end, or service failure.

### 24 Nov 2026, 16:29 (PC A): stopped for the day
- **80B B0 law stopped** (Ctrl+C, resumes exactly): **1,875 / 3,285** answers (low 1,095 done, mid 780 / 1,095), **0 errors, 0 cut answers saved, 0 redos needed** since the fix. The 30 removed cut answers were all redone complete.
- **Still to do:** law mid 315, law high 1,095, files 684 (~7.5 h), then judging the 80B (~4 h).
- Retrieval server stopped. LM Studio keeps the 80B loaded (context 131,072, Parallel 4).
- Pushed to GitHub: the 80B B0 partial answers (with backups `answers.before-cap-fix.jsonl`, `cut-removed.jsonl`), this log, `NEXT_STEPS.md`, `CLAUDE.md`.

### 24 Nov 2026, 16:20 (PC A): log renamed, logging rule
- `planning/THESIS_LOG.md` renamed to **`THESIS_LOG_PC_A.md`**. PC B keeps **`THESIS_LOG_PC_B.md`**. Each PC writes only its own log, so git never conflicts.
- **Rule from now on:** every change or action on PC A for the project gets a dated entry here: code or doc changes, runs started/stopped/finished, results, decisions, problems, commits. `CLAUDE.md` says the same for both PCs.

### 24 Nov 2026 (PC A)
- **Human scoring tool AinSutro built and live.**
  - **What:** a shared web page where the team (and other volunteers) rate answers with the same rubric as the 80B judge.
  - **How it works:** Google sign-in identifies raters. There are two sections, Law and File. Each question × model (its 9 answers) goes to **one** rater only, except 5% overlap rated twice for inter-rater κ. Raters get the Bangla/English machine translation of the question and reference, read-aloud (browser voices) and a short bilingual guide.
  - **Storage:** ratings go to a private Google Sheet; the repo stores anonymous rater ids only.
  - **Why:** humans validate the automatic judge and measure its self-preference bias. Scoring continuously, model by model, saves time compared with waiting for all runs.
  - **Files:** `eval/HUMAN_GUIDE.md`, `eval/human.py`, `eval/human_app/`.
- **Rules kept identical to the judge** (so human and judge scores are comparable):
  - the same 6,000-character excerpts (checked character by character against `score.py`);
  - the same 1–5 scales;
  - faithfulness is n/a only when no excerpts were given;
  - technicality fit is n/a for `auto`.
  - Each rating carries `rubric = j1`.
- **Decision:** Claude scores **the same answers** humans score, plus the same question × setting for the other models (not all ~12k answers), at ~3k tokens per answer, asking the team before each batch.
- **Decision:** the humans' fixed blind 150-question gold set (`eval/gold.py`) is replaced by this continuous scoring.
- **Qwen3-Next 80B pilot:** 270/270 answers, 0 errors. ~6.7 answers/min (law), ~5.9 (files), ~36 s / ~41 s per answer. Source: `benchmark/README.md`.
- **Analysis fix:** `score.py compare` could not compare two *different* models, because it paired answers by model tier. Added `--across-models`, which pairs by question + effort + technicality.
- **Pilot comparison, Qwen 30B minus Gemma** (`eval/runs/pilot/qwen3-30b*/compare-vs-pilot-gemma*.md`):
  - law correctness +0.10 [−0.21, 0.42], no clear difference;
  - faithfulness −0.29 (law) and **−0.83 [−1.44, −0.29] (files)**;
  - Qwen ~2.7× slower per answer.
- **Problem found: answers silently cut off** (reported by PC B, investigated on PC A). Details are in section 5.3. **Fixed the same day (baseline-v1.1).**
  - Effort length caps raised.
  - Context raised to 131,072.
  - The runner records why every answer stopped and never saves a cut answer: it redoes it with a longer limit, or reports an error.
  - 30 cut 80B answers were removed and redone.
  - Gemma was verified clean (0 of 3,969, exact token count).
- **Now running:** 80B B0 answers (section 3).

### 23 Nov 2026
- **Thesis scope fixed:** the official title is about multi-layer privacy filtering. The team does both fine-tuning and privacy (`planning/PRIVACY_PLAN.md`).
- **Supervisor request:** add the Qwen3-Next 80B as a third answer model.
- **Second DGX Spark (PC B)** set up for the Qwen 30B. Model files are checked by sha256 (`benchmark/SECOND_PC.md`).
- **Gemma B0 judged:** 3,285 law + 684 file answers, 0 errors. Results in section 4.
- **Qwen 30B B0 answers** on PC B: 1,568 / 3,285 law answers by the evening, 0 runner errors.

### 22 Nov 2026
- **Test sets v1 frozen** (git tag `baseline-v1`):
  - 365 law questions (`eval/data/test.jsonl`);
  - 76 file questions on 40 generated documents (`eval/data/test_files.jsonl`);
  - the team recheck postponed (it must happen before fine-tuning).
- **Test-set review, first pass by an LLM** (Claude):
  - 532 generated candidates reviewed: 148 kept, 157 fixed, 227 dropped, leaving 305;
  - plus 60 hand-written questions (typo, colloquial, follow-up, multi-section, general, out-of-scope, case law);
  - details in `eval/data/README.md`.
- **Judge sanity check:** 14 answers of known quality; the judge's scores matched (section 4.4).
- **Benchmark tooling:** `eval/score.py` (judge, metrics, bootstrap CIs, paired compare), the file-upload benchmark, the OCR (CER) benchmark, and the runner (`backend/src/eval/run-eval.ts`) with router and file caches.
- **Bangla PDF fix:** pages with a broken Bangla text layer (old non-Unicode fonts, split vowel signs) are now OCR'd. Bangla text-PDF CER fell from 0.23 to 0.04.
- **Gemma pilot** and **Qwen 30B pilot** (20 law + 10 file questions × 9 settings each). **Gemma B0 answers** made.
- **Search and OCR baselines** measured (section 4.1).

### 19 Nov 2026
- **Benchmark design:**
  - test-set generator: questions written by the 80B from law chunks, 1 Bangla + 1 English per chunk;
  - train/val/test split by statute section or case with no leakage (`sha256(group) mod 100`: 80/10/10);
  - review tool, runner and runbooks;
  - grid of 3 effort × 3 technicality settings.

### 17–18 Nov 2026
- **Ainkhoj** first version.
- Case law added: Supreme Court Online Bulletin vols 1–20, with OCR for old Bangla fonts.
- Typo correction in the router, faster file handling.

---

## 3. Now (24 Nov 2026, 16:29, end of day)
| Item | State |
|---|---|
| **PC A: 80B B0 answers** | **Paused for the night at 1,875 / 3,285 law** (low done, mid 780 / 1,095), 0 errors, 0 cut. Left: mid 315 + high 1,095 + files 684 (~7.5 h), then judging (~4 h). Fixed runner (context 131,072, caps 1,500 / 3,000 / 6,000, auto-redo of cut answers). |
| **PC B: Qwen 30B B0 answers** | 1,568 / 3,285 law answers pushed. PC B has been told to stop, pull the fix, reload with context 131,072, remove its cut answers (`eval/cut_check.py --remove`) and continue. |
| **Gemma B0** | Done and judged; verified free of cut answers. |
| **AinSutro** | Live with the Gemma answers (3,969; law 3,285 + file 684). Ratings start now. |
| **Docs** | Runbooks updated (context 131,072 everywhere). `CLAUDE.md` notes baseline-v1.1. |

---

## 4. Results so far (numbers for the Results chapter)

### 4.1 Retrieval and file extraction (baseline; `eval/runs/B0/retrieval.json`, `extraction.json`)
| Search over 349 law questions with a gold chunk | group hit@5 | chunk hit@5 | chunk MRR@10 |
|---|---|---|---|
| all domains searched | 0.714 | 0.673 | 0.554 |
| oracle (only the right domain) | 0.797 | 0.759 | 0.625 |

| File text extraction (CER, lower is better) | Bangla | English |
|---|---|---|
| text documents | 0.040 | 0.010 |
| scans | 0.056 | 0.057 |
| phone photos | 0.149 | 0.144 |

### 4.2 Gemma 4 E4B, B0 (judged by the 80B; `eval/runs/B0/gemma*/summary.md`)
| | Law (3,285) | Files (684) |
|---|---|---|
| Correctness (1–5) | **3.94** [3.79, 4.08] | **3.15** [2.80, 3.51] |
| Faithfulness (1–5) | 4.52 [4.43, 4.60] | 4.13 [3.90, 4.35] |
| Technicality fit | 4.89 | 4.76 |
| Routed to the right domain | 0.96 | 1.00 |
| Right source retrieved (group) | 0.70 | 0.46 |
| Mean answer time | 9.2 s | 12.3 s |

**Reading:** law answers are good. File questions are the weak spot, mainly because retrieval finds the right law for a document question only 46% of the time.

### 4.3 Speeds (pilots; `benchmark/README.md`)
| Model | Law answers/min | File answers/min |
|---|---|---|
| Gemma 4 E4B | ~19 | ~17 |
| Qwen3 30B | ~7.3 | ~6.3 |
| Qwen3-Next 80B | ~6.7 | ~5.9 |

### 4.4 Judge sanity check (`eval/runs/judge-calibration/README.md`)
- Reference answer: correctness 5 / faithfulness 5 (4 of 4).
- Reference with facts flipped: 1 (3 of 4; one 3 because only the section number was wrong).
- "Sorry, I could not find this.": 1.
- Polite decline on an out-of-scope question: 5.
- No parse errors.

### 4.5 Pending
- Qwen 30B B0 and 80B B0 judged results.
- The three-model comparison.
- Human and Claude agreement with the judge, and the 80B's self-preference bias (`human.py analyze`).
- Fine-tuned ("after") runs, privacy runs.

---

## 5. Problems found and how we fixed them (threats to validity)

### 5.1 Broken Bangla text in PDFs (22 Nov)
Some PDFs have a Bangla text layer that is unreadable (old Bijoy/SutonnyMJ fonts, split vowel signs). Such pages are now detected and OCR'd. Bangla text-PDF CER fell from 0.23 to 0.04; English was unchanged.

### 5.2 Comparing different models (24 Nov)
`score.py compare` paired answers by model tier, so it could not compare two different models. We added `--across-models`, which pairs by question + effort + technicality. Same-model before/after comparisons are unchanged.

### 5.3 Silently cut-off answers (24 Nov): baseline-v1 → v1.1
- **What happened:** some answers stopped mid-sentence, but the runner saved them as complete. No error appeared in `errors.jsonl`.
- **Cause 1, context overflow:** models were loaded with context 49,152 and 4 parallel requests, which share the context. Long high-effort answers ran out of room, and LM Studio logged "Context size has been exceeded". This was seen on PC B with Qwen 30B; on PC A the detailed LM Studio logs show none for Gemma or the 80B.
- **Cause 2, effort length caps:** the caps were low 700 / mid 1,500 / high 3,000 tokens.
  - Qwen's tokenizer needs about **one token per Bangla character**, so Qwen's Bangla answers hit the cap and stopped mid-word.
  - Gemma's tokenizer is far more efficient for Bangla, so Gemma was not affected.
- **How many answers were affected:**

  | Model | Affected | How measured |
  |---|---|---|
  | Gemma | **0** of 3,969 | exact count with Gemma's tokenizer |
  | Qwen3-Next 80B | **29** of 1,456 at the cap, plus 1 harmless false positive | exact count |
  | Qwen 30B | ~**100** of the first 1,568, almost all Bangla, low/mid effort | heuristic; the exact count runs on PC B |

- **Fix (approved by the team):**
  1. **Caps raised** to low 1,500 / mid 3,000 / high 6,000 tokens. The effort instruction in the prompt still sets the intended length.
  2. **Every model is loaded with context 131,072.** The runner refuses to start with less.
  3. **The runner records `finishReason` for every answer and never saves a cut answer.** It redoes it at once with 2×, then 4× the limit (max 16,000 tokens). If the answer is still cut, it goes to `errors.jsonl` instead. Every redo is logged in `cut.jsonl`. This was tested with a forced 40-token limit.
  4. **Old cut answers** were found with `eval/cut_check.py` (exact token count + "ends mid-sentence" check) and removed with backups (`answers.before-cap-fix.jsonl`), then redone by the normal run.
- **Why redoing only the cut answers is valid:** at temperature 0, a higher cap changes only the answers that reached the old cap. Every other answer would come out the same, so "redo the cut ones" is equivalent to "rerun everything with the new caps".
- **For the thesis:**
  - Report the cap change as a protocol amendment (baseline-v1.1).
  - Report that tokenization makes the same "short answer" instruction much more expensive for Qwen in Bangla than for Gemma. This is a real finding about deploying LLMs for Bangla.

### 5.4 The judge rates its own answers (design risk)
The 80B is both an answer model and the judge. It is checked by human ratings (AinSutro) and an independent second judge (Claude) on the same answers. The report measures the self-preference bias with a 95% CI; if the CI excludes 0, the model ranking uses human and Claude scores.

### 5.5 Other known limits
- **Test-set recheck postponed:** questions were generated by the 80B and first-pass reviewed by an LLM. The team recheck must happen before fine-tuning. Thesis wording: "generated by an LLM, first-pass reviewed by an LLM, verified by the authors (agreement X%)".
- **Raters can see the model name** unless they tick "hide model name". The guide recommends hiding it.
- **Machine translation** of questions is only a reading aid; ratings are made against the original.
- **Read-aloud voice** quality depends on the browser (best in Microsoft Edge or Android).
- **Bangla questions about English Acts** retrieve worse than English ones (a cross-language search gap); fine-tuning bge-m3 may help.

---

## 6. Next (plan)
| When | PC A | PC B |
|---|---|---|
| 24–25 Nov | 80B B0 law (high effort) + files finish | Qwen 30B: apply the fix, remove cut answers, finish law + files |
| 25–26 Nov | Judge the 80B B0 (~4 h, context 131,072). Add the 80B answers to AinSutro. | Judge Qwen 30B B0 with its own 80B. Push. Then PC A adds the 30B to AinSutro. |
| ongoing | Team rates in AinSutro. Claude scores the same answers (ask before each batch). | |
| ~26–27 Nov | `human.py analyze` + `score.py compare --across-models` → three-model report → **team chooses the model to fine-tune** | |
| after | Team recheck of the test set → B0 clean-up → fine-tuning → "after" runs (E1–E3) → privacy layers and attack sets (`PRIVACY_PLAN.md`) | |

**Open decisions (team / supervisor):**
- which model to fine-tune;
- whether to keep the raised caps for the "after" runs (yes, by default, for comparability with v1.1);
- the privacy-plan choices in `PRIVACY_PLAN.md` section 9.

---

## 7. Draft wording for the thesis (edit freely)
- *Answers were generated locally with LM Studio (Q4_K_M quantization, temperature 0, 4 parallel requests, context 131,072 tokens) on two NVIDIA DGX Spark machines.*
- *Each test question was answered at 9 settings (3 effort levels × 3 technicality levels).*
- *Answers were scored by a fixed LLM judge (Qwen3-Next 80B, rubric j1) for correctness, faithfulness to the retrieved excerpts, technicality fit, language and refusal.*
- *The judge was validated against human ratings collected with a purpose-built tool (AinSutro) and against an independent LLM judge (Claude) on the same answers. We report inter-rater agreement (weighted κ), judge–human agreement (Spearman ρ, weighted κ) and the judge's self-preference bias with 95% bootstrap confidence intervals.*
- *During the baseline runs we found that answers were silently truncated, by the per-effort generation limit and, at a smaller context, by context overflow. Because Qwen's tokenizer needs roughly one token per Bangla character, this affected Qwen's Bangla answers far more than Gemma's. We raised the limits, enlarged the context, made the runner detect truncation (finish_reason) and regenerate affected answers with a higher limit, and re-ran only the affected answers, which is equivalent under greedy decoding (protocol v1.1).*

---

## 8. Changes to this file
- 24 Nov 2026: created (PC A), covering 17–24 Nov.
- 24 Nov 2026: renamed THESIS_LOG.md → THESIS_LOG_PC_A.md (PC B keeps THESIS_LOG_PC_B.md).
