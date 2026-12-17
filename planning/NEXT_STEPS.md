# State at 17 Dec 14:0x (PC A; before + after scoring live, Gemma judging started)

Start prompt: `planning/TOMORROWS_PROMPT_PC_A.txt`. Details: `planning/THESIS_LOG_PC_A.md`, 17 Dec entries.

| Item | Status |
|---|---|
| **User decisions (17 Dec)** | humans rate before (B0) + after (E3) together, labelled; H = what they rate; Claude scores H (not shown which); 80B judges all after-answers, filtered to H later; **80B not fine-tuned for now** (`STATS_PLAN.md` §5) |
| **Scoring page** | live: 513 Gemma questions with 18 answers (9 + 9); 30B 9 + greyed "after" grid; 80B 9. 4,617 after answers match the run files |
| **Gemma judging** | E3 law **1,529 / 3,285**, 0 errors; 12,349 answers left (~11 h). Resume: `bash eval/runs/logs/gemma-after-judge-17dec.sh` |
| **30B (PC C)** | step 619/796 at the last pushed record (15 Dec) |
| **When the 30B after-runs exist** | add `qwen3-30b` to `AFTER` in `eval/human.py`, `python3 human.py push-after`; remove it from `AFTER_PENDING` in the store's `Code.gs` |
| **Still open** | refusals reported separately?; statistics only after all judging + the user says the human scoring is finished |

---
# State at 13 Dec 13:4x (PC A; restart for the model split, then Gemma after-runs)

**Update 15 Dec 13:06 (PC A):** ALL Gemma after-runs DONE (E1, E2, E3 = 3,969 answers each, N1 = 1,323; 0 errors, 0 bad). Not judged: the 80B judging (~10 h) waits for the user's go. The only 'unsupported' refusals (E1 and E3, one question x 9 settings) are on an out-of-scope question (EU GDPR) whose expected route IS `unsupported`: correct behaviour, not the problem described on 13 Dec.

**Update 13 Dec 16:2x (PC A):** Gemma after-runs: E3 (law 3,285 + files 684) DONE; E2 law 258/3,285; chain stopped 16:16 (rerun `eval/runs/logs/echain.sh` to resume, ~8 h left: E2, E1, N1). Finding: with the fine-tuned search a few questions end as the 'unsupported' refusal (FALLBACK_MIN_SCORE calibrated on the base bge-m3). Frozen-code check uses `baseline-v1` (tag `baseline-v1.1` does not exist).

Start prompt: `planning/TOMORROWS_PROMPT_PC_A.txt` (restart prompt for 13 Dec). Details: `planning/THESIS_LOG_PC_A.md`, 13 Dec entries.

| Item | Status |
|---|---|
| **80B decision (user, 13 Dec)** | fine-tune the 80B; dated note in `planning/STATS_PLAN.md` §5 (before any 80B step / comparison) + `finetune/README.md` |
| **80B inspect + memory test** | **passed**: 348 LoRA targets (24.6 M); peak 55.0 GiB allocated / 76.5 reserved (cap 95), lowest MemAvailable 31 GB, **29.9 min/step** on the longest batch, dev eval 34.5 min, GPU ≤ 67 °C |
| **80B full-run estimate** | ~100–165 h = 15–25 day sessions (~4–7 days day + night). **User decides after the Gemma after-runs** (day only / day + night / skip) |
| **Next** | restart Claude Code (Sonnet + Opus advisor) → Gemma after-runs E3 → E2 → E1 (9 settings) → N1 (3), ~11.6 h; router + vision = base Gemma (user-confirmed) |
| **11–12 Dec** | no work on PC A or PC C (30B still at step 256 / 796) |

---
# State at 10 Dec 11:4x (PC A stopped early for the day; bge-m3 fine-tuned + index chroma_db_ft done)

Start prompt: `planning/TOMORROWS_PROMPT_PC_A.txt` (for 11 Dec). Details: `planning/THESIS_LOG_PC_A.md`, 10 Dec entries.

| Item | Status |
|---|---|
| **bge-m3 (PC A)** | **done**: memory test 16.0 GiB (cap 40); full run 186 steps in 20.5 min; val Hit@5 **0.660 → 0.835**, MRR@10 0.541 → 0.700, nDCG@10 0.589 → 0.748 (val, not test). `finetune/out/bge-m3-ft`, file list `finetune/out/bge-m3-ft.sha256` |
| **Index `retrieval/chroma_db_ft`** | **done**: 57,132 chunks (same 9 law files), ~9 min; 40 val searches: gold in top 5 **33 / 40** (baseline 28 / 40). `chroma_db` untouched by the build. File list `finetune/out/chroma_db_ft.sha256` (compare on PC C right after copying, before any server start). `retrieval/.gitignore` ignores `chroma_db_ft/` |
| **Temperature** | bge-m3 training: board hottest zone 89 °C for ~1 min (GPU 78 °C), temp guard lowered 2400 → 1900 MHz, cooled to GPU 55–61 °C. Index build: GPU ≤ 73 °C |
| **Gemma** | trained + exported 9 Dec; **after-runs not started** (~11.6 h) |
| **30B (PC C)** | not used 10 Dec; step 256 / 796, ~20 h / 3 sessions left |
| **80B** | **user wants to fine-tune it too, on PC A (decision on 11 Dec)**; plan + estimate below |
| **Documents** | sample edition of the expert-review question document (16 questions, 13 pages, supervisor on the cover) |

## Plan with the 80B (given to the user 10 Dec; times = machine hours, day session ≈ 6.5 h)
| Step | Where | Estimate |
|---|---|---|
| STATS_PLAN dated note (80B fine-tuned after all; before any comparison) + 80B `--inspect` + **memory test** (`--max-steps 2 --answer-only-logits --gpu-cap-gib 95`) | PC A | ~1 h |
| Gemma after-runs (E1/E2/E3 × 9 settings + N1 × 3) | PC A | ~11.6 h (2 sessions) |
| Gemma judging | PC A | ~10 h (1.5 sessions) |
| 30B training (rest) → export on PC A → 30B after-runs | PC C / PC A / PC C | ~20 h (3 sessions) / ~1–2 h / ~30 h (5 sessions) |
| **80B training** (797 steps, QLoRA) | PC A | **~40–80 h = 6–12 sessions** (rough; the memory test measures it) |
| 80B export (merge 152 GB bf16, GGUF Q4_K_M ~45 GB) + `--base` control + GPU check | PC A | ~3–5 h |
| 80B after-runs | PC A | ~34 h (5–6 sessions) |
| Judging 30B + 80B after-runs | PC A | ~20 h (3 sessions) |
| Statistics (all comparisons at once) | PC A | ~1 day; only after all judging + the human scoring is finished |

**Work split (user, 10 Dec):** PC C does only the 30B (training + 30B after-runs); PC A everything else. Hand-overs only: 30B adapter → PC A export → GGUF back; bge-m3-ft + chroma_db_ft → PC C (sha256); PC C's answers → PC A by git for judging (one judge on one PC).

PC A total ≈ 125–165 machine-hours ≈ 19–25 day sessions. Without the 80B: PC A ≈ 35 h ≈ 5–6 sessions. Night runs for the 80B training (guards are automatic) would shorten its 6–12 sessions to ~2–4 calendar days: user decision (day sessions only so far).

---
# State at 9 Dec 16:15 (PC A stopped for the day; Gemma training + export done, add-on judging done)

Start prompt: `planning/TOMORROWS_PROMPT_PC_A.txt` (for 10 Dec). Details: `planning/THESIS_LOG_PC_A.md`, 9 Dec entries.

| Item | Status |
|---|---|
| **Gemma training (PC A)** | **finished** 9 Dec 11:07, 798 / 798. Final adapter = **epoch 2** (`checkpoint-798`, dev loss **0.5912**; epoch 1 `checkpoint-399` 0.5982); ~18 h over 4 day sessions, 0 warnings |
| **Gemma export** | merge (342 modules) → GGUF Q4_K_M 5.33 GB, sha256 `23b2b02c…bb7432fd78`, LM Studio `ainsutro/gemma-4-e4b-ft-GGUF`; **GPU CHECK PASSED** (5,438 MiB on the GPU, 48.7 tok/s) after a 1-line fix in `finetune/check_gpu.sh` (LM Studio's GPU worker now shows as `…/.lmstudio/.internal/utils/node`) |
| **Add-on judging** | **done**: 80B judged all 12 add-on runs, 2,592 / 2,592, 0 errors, judge hash = main runs, context 131072 throughout; reports only, **no compare** |
| **bge-m3** | first run stopped by the mem guard at step 23 / 186 (~95 GB GPU memory; PC fine, nothing written). `finetune/train_embed.py` fixed (GradCache loss = same math, mini-batch 8; `--gpu-cap-gib 40`; `--max-steps` memory test); **not run yet** |
| **Temperature** | temp guard works (GPU ≤ 74–77 °C, clock held at 2300 MHz); board hottest zone up to 82 °C on 9 Dec |
| **80B fine-tuning** | still not planned; user considering a QLoRA memory/speed test on a new 4th Spark (estimate in the PC A log, 9 Dec 10:5x) |
| **Next** | 10 Dec: drop cache + go → bge-m3 memory test → full bge-m3 → index `retrieval/chroma_db_ft` + checks → ask. Then Gemma after-runs (vision/router stay base Gemma: confirm), all judging, copy bge-m3-ft + index to PC C. PC C: 30B training continues (end ~12 Dec) |

---
# State at 8 Dec 16:40 (both PCs stopped for the day; Gemma 762 / 798, 30B 94 / 796)

Start prompts: `planning/TOMORROWS_PROMPT_PC_A.txt` / `planning/TOMORROWS_PROMPT_PC_C.txt`. Logs: `THESIS_LOG_PC_A.md` / `THESIS_LOG_PC_C.md`.

| Item | Status |
|---|---|
| **Gemma training (PC A)** | day 3 (8 Dec 09:50–16:25) stopped cleanly at **step 762 / 798**; `checkpoint-399` (epoch 1) + `checkpoint-762` complete. Dev loss 0.598 (400) → 0.600 (500) → 0.593 (600) → **0.591 (700)**. ~77 s/step; lowest MemAvailable 45 GB, GPU ≤ 70 °C, 0 warnings. **Left: 36 steps ≈ 45–50 min (9 Dec)**, then epoch-1 vs final adapter by dev loss |
| **30B (PC C)** | weights downloaded 8 Dec (46 min, not 2 days) + `env_check` SAME. Memory tests 1 + 2 failed (page cache of the weight files; then step 0 needed ≥ 97 GiB > 90 cap). Fixes in `train.py` (training math unchanged): `drop_weight_cache()` after loading (always) and **`--answer-only-logits`** (vocabulary logits only at answer positions; tested identical loss/gradients; off by default, **30B only**). Memory test 3 **passed** (peak 68.4 GiB allocated / 84.5 reserved, cap 90). PC A checked the answer lengths: the longest answer outside the test (5,452 tokens) fits the headroom. **Training day 1: 13:04–16:26, step 94 / 796**, ~118 s/step, loss 0.40 → ~0.26–0.32; lowest MemAvailable 22.9 GB (mem guard level 1 at ~18 GB: watch). **~24 h left → end ~12 Dec** |
| **Decision (user, 8 Dec)** | one shared `finetune/train.py` (no per-model copies); model differences only via config / opt-in flags |
| **Next** | 9 Dec: PC A drop cache + go → Gemma last 36 steps → adapter check → (go) 80B judging of the 12 add-on runs (~2–2.5 h). PC C: drop cache + go → 30B day 2 (~steps 95–300) |

---
# State at 7 Dec 16:30 (PC A stopped for the day; new PC C set up, 30B download 8 Dec)

Start prompts: **`planning/TOMORROWS_PROMPT_PC_A.txt`** (PC A) and **`planning/TOMORROWS_PROMPT_PC_C.txt`** (PC C, written by PC C). Logs: `planning/THESIS_LOG_PC_A.md`, `planning/THESIS_LOG_PC_C.md` (each PC writes only its own). **Git: one branch `main`.**

## New: PC C (7 Dec)
A third DGX Spark, **PC C** (`spark-2aaa`, user `aiub`, repo `~/Desktop/Thesis-RAG`, Wi-Fi). Not the old PC B (still down). **Split (agreed by the user 7 Dec):**

| PC | Work, in order |
|---|---|
| **PC A** | finish **Gemma training** (8 Dec) → **80B judging** of the 12 add-on runs (~2–2.5 h) → Gemma export + GPU check → fine-tuned bge-m3 + index `retrieval/chroma_db_ft` (copied to PC C) → **Gemma after-runs** (~11.6 h) → **all judging** (Gemma's and the 30B's after-runs) → privacy work between GPU jobs |
| **PC C** | setup → copy 30B base weights from PC A (LAN) → **30B memory/speed test** → **30B training** (day sessions) → adapter to PC A for export → GGUF back → **30B after-runs** (~30 h; answers to PC A by git for judging) |

**Decisions (user, 7 Dec):**
- **All judging on PC A** (one judge, one unchanged system for every score).
- **Day sessions on PC C too** (STOP 16:25, resume next morning), at least until its first full session has run cleanly.
- **Exports unchanged (rule of 29 Nov):** every GGUF export on PC A with its llama.cpp v1.1.0; PC C copies its adapter folder to PC A; the GGUF goes back to PC C (sha256 checked). PC C does not install llama.cpp.
- **No system updates on PC A or PC C until the benchmark is finished.** PC A: kernel `7.0.0-1025-nvidia`, driver `580.178.04`. PC C: `7.0.0-1027-nvidia`, `580.196.07` (updated 7 Dec; the channel had moved past PC A's version). Difference accepted and recorded (threats to validity). Optional before the 30B after-runs: ~50 questions of the 30B before-run on PC C vs PC A (speed + answers).
- Large files: no LAN route between PC A and PC C (7 Dec test); public files (base weights, GGUFs) are downloaded on PC C at the pinned revision and checked by sha256 against PC A; private files (keys, Claude memory) only by the user's private Google Drive, never git (repo is public).
- Never two big GPU jobs on one PC; never answer and judge at the same time on one PC; Claude never starts training without the user's go in that session (both PCs).

**PC C setup status (7 Dec):**

| Step | Status |
|---|---|
| Claude Code, repo clone, git config, Claude memory + `retrieval/.env` + `backend/.env` (Drive, sha256 ok) | done |
| DGX system update | done (1027 / 580.196.07) |
| mem guard (crontab autostart) + temp guard (systemd service) | running |
| LM Studio 0.4.28-2 arm64; engine `llama.cpp-linux-arm64-nvidia-cuda13` **2.67.0**; Qwen3 30B + Gemma + mmproj GGUFs | done, sha256 = PC A |
| Engine check: PC A's LM Studio uses **cuda13 2.67.0** (user, 7 Dec 16:4x) = PC C | done |
| `finetune/.venv` (`setup_env.sh`), then `python finetune/env_check.py --compare finetune/env-reference.json` must print SAME | to do |
| LAN test from PC C: **failed** (Wi-Fi 10.29.x cannot reach PC A's wired subnet). **User decision:** PC C downloads the 30B base weights itself from Hugging Face (pinned revision), in day sessions from 8 Dec; then `env_check.py --compare` (model fingerprints = PC A) | 8 Dec |
| Later, for the after-runs: retrieval venv, Node 22 + `backend npm install`, `retrieval/chroma_db` (904 MB, LAN), search check (`benchmark/SECOND_PC.md` step 5) | later |

| Item | Status |
|---|---|
| **Gemma training** | day 2 (7 Dec 10:21–16:25) stopped cleanly at **step 465 / 798 (58%)**; `checkpoint-399` (end of epoch 1) + `checkpoint-465` complete. Dev loss 0.661 → 0.626 → 0.609 → **0.598** (step 400). Lowest MemAvailable 47 GB, cgroup peak 22 GB, GPU max 71 °C, 0 warnings. **Left ≈ 7.3 h = one full day (8 Dec)** |
| **Next** | 8 Dec: PC A drop cache + go → Gemma day 3 (finish). PC C: 30B download (day sessions) → env_check → 30B memory/speed test (after the user's go) → 30B training. Then PC A: 80B judging of the 12 add-on runs |

---
# State at 3 Dec 16:27 (PC A stopped for the day; no work 4–6 Dec) → resume 7 Dec

Start prompt: **`planning/TOMORROWS_PROMPT_PC_A.txt`** (for 7 Dec). Details: `planning/THESIS_LOG_PC_A.md`, 3 Dec entries. **Git: one branch `main`.**

| Item | Status |
|---|---|
| **Plan (confirmed by the user 3 Dec)** | (a) add-on B0 answers on the Scoring Page **done** → (b) **Gemma training (running in day sessions)** → (c) 80B judging of all 12 add-on runs → (d) 30B training (memory/speed test first). 80B not fine-tuned |
| **Gemma training** | day 1 (3 Dec 12:13–16:25): **189 / 798 steps (23.7%)**, stopped cleanly by the STOP file, `checkpoints/checkpoint-189` complete. Loss 1.46 → 0.63, dev loss 0.661 at step 100. ~75 s/step. **Left ~13–13.5 h ≈ 2 full day sessions (7 + 8 Dec)**. Resume = the same command (picks up checkpoint-189) |
| **Run command (resume)** | `PYTHONUNBUFFERED=1 systemd-run --user --scope --unit=gemma-train-<date> -p MemoryMax=28G -p MemorySwapMax=0 finetune/.venv/bin/python finetune/train.py --config finetune/configs/gemma-4-e4b.json --gpu-cap-gib 64`; + `finetune/memwatch.sh`, `eval/runs/logs/train-monitor.sh`, a STOP timer (scripts in `eval/runs/logs/`, local, not in git) |
| **Measured on day 1** | lowest MemAvailable 50 GB, training cgroup peak 20 GB, GPU ≤ 63 °C, 0 warnings; memory test: peak 39.2 GiB (reserved 54.5) |
| **Guards** | mem guard (crontab @reboot), **temp guard now a systemd service (starts at boot by itself)**, hard GPU cap in `train.py --gpu-cap-gib`, resume only from complete checkpoints. **User before every start: drop the page cache** (`sync; echo 3 \| sudo tee /proc/sys/vm/drop_caches`) and give the go (Claude never starts training on its own) |
| **Add-on before-runs** | all done: Gemma 864, **30B 864 (loop answer saved 3 Dec in a batch of 2)**, 80B 864. **Not judged yet** (after Gemma) |
| **Scoring Page** | 13,851 answers (+1,944 add-on B0 answers, +216 bundles), 15 ratings. Before analysing add-on ratings: extend `human.py pull/analyze` (`all_answers()`) to the add-on runs |
| **Known small bug** | `benchmark/mem_guard.sh` `act stop` fails for a config with an absolute `out` path (every real config uses a relative one); fix when no training runs |
| **Next** | 7 Dec: drop cache + go → resume Gemma (day 2); 8 Dec: Gemma day 3 → finish (epoch-2 adapter) → GGUF export later; then 80B judging (~2–2.5 h) → 30B memory/speed test → 30B training |

---
# State at 2 Dec 16:35 (PC A stopped for the day; PC B still down) → resume 3 Dec

Start prompt: **`planning/TOMORROWS_PROMPT_PC_A.txt`**. Details: `planning/THESIS_LOG_PC_A.md`, 2 Dec entries. **Git: one branch `main`; pushes use a saved GitHub token (since 2 Dec).**

| Item | Status |
|---|---|
| **PC B** | stuck at boot since 1 Dec (memory + temperature); may be out for days. **Nothing thesis-relevant is only on PC B** (all results, targets, SFT data, base weights in git / on PC A) |
| **Decisions 2 Dec (user)** | **all fine-tuning on PC A**; **80B NOT fine-tuned** (compute); Gemma + 30B with the same recipe, **2 epochs, day sessions only** (STOP at 16:30, resume next morning). Order: add-on answers onto the Scoring Page → **Gemma training (from 3 Dec)** → 80B judging of all 12 add-on runs → **30B training**. User to **confirm this again on 3 Dec morning** |
| **Add-on before-runs** | **Gemma 864, 30B 863 (1 loop: N0 `bl-a0b626e75078` mid/auto; retry later like PC B), 80B 864**; 0 errors otherwise; caches unchanged. **Not judged** (after Gemma training) |
| **Statistics plan** | **`planning/STATS_PLAN.md`** written before any comparison (80B vs 30B/Gemma, fine-tuned vs base 80B; paired t-test + Wilcoxon + bootstrap CI; margin δ = 0.25 proposed); run only after the human scoring |
| **Estimates** | Gemma ~21–23 h (~3–4 day sessions); 30B ~45–65 h (~7–10 sessions, rough; memory/speed test first); judging 2,592 answers ~2–2.5 h |
| **Training safety (every start)** | user: temp guard start + drop_caches (sudo); Claude: check both (`torch.cuda.mem_get_info()` ≥ ~110 GiB free), GPU alone, memory test first, memwatch + mem_guard + systemd-run, checkpoints every 20 steps |
| **Finding** | the 30B writes very long / looping answers on **Banglish without RAG** (28 cut events); Gemma and the 80B did not |
| **Next** | 3 Dec: confirm order → Gemma memory test → Gemma training (day 1); during training (no GPU): add-on B0 answers onto the Scoring Page |

---
# State at 1 Dec 15:35 (PC A stopped for the day; PC B stuck at boot) → resume next session

Start prompt: **`planning/TOMORROWS_PROMPT_PC_A.txt`** (PC B: `planning/TOMORROWS_PROMPT_PC_B.txt`). Details: `planning/THESIS_LOG_PC_A.md`, 1 Dec entries. **Git: one branch `main`.**

| Item | Status |
|---|---|
| **Teacher targets** | **all 6,996 done** (targets-pcA 2,946 + targets-pcB 3,532 + targets-pcB-extra 518; sha256 in `finetune/transfer-sha256.txt`) |
| **Privacy repair pass** | 144 re-asked with a teacher-only language/no-repeat rule: wrong language 100 / 100 fixed, leaks 32 / 44 fixed (12 still leak, rejected); pii_ask ok 69.2% → 96.8% |
| **SFT data** | **sft-train 6,370 / sft-dev 283** (23 examples removed: their law sections overlapped the file-only add-on set; `clean_train.py` + `build_sft.py` now check all 4 test sets; 0 overlap) |
| **Add-on before-runs** | **Gemma done** (B0 324 + 324 with RAG, N0 108 + 108 without RAG, 0 errors); caches filled (route 513, file 76). Next: 30B (on PC A if its GGUF sha = PC B's) and 80B answers, then 80B judging of all; then the B0 add-on answers onto the Scoring Page (`human.py` extension) |
| **Loading fix** | transformers 5 kept every mmapped weight file counted as used until loading ended (30B bf16 > 110 GB, 80B ~230 GB) → `train.py` reads with **pread** (30B peak 67 GB, 80B 4-bit loads with 37 GB free) and loads onto the GPU directly |
| **80B QLoRA** | experts split into Linear layers (`finetune/split_experts.py`, identical math, 79.31 B params 4-bit-able); loads; first step on the longest examples > 4.5 min (stopped; no speed figure yet); `causal_conv1d` missing → slow fallback (install = proposal) |
| **Safeguards** | `finetune/memwatch.sh` with every training run; `systemd-run` cap (not GPU memory); drop the page cache before training; never two big jobs at once |
| **PC B** | Gemma training on the new data froze PC B (100% memory); stuck at the NVIDIA logo at 15:35; needs a hard restart; then check cause (journalctl -b -1), resume only if `run.json` data_sha256 train = 82c714ca… |
| **Next** | PC A: 30B + 80B add-on answers → judging → Scoring Page → 80B speed test → 80B training (day sessions). PC B: Gemma, then 30B (with the pread fix) |

---
# State at 30 Nov 16:31 (PC A stopped for the day) → resume next session

Start prompt: **`planning/TOMORROWS_PROMPT_PC_A.txt`** (moved from the Desktop on 1 Dec; PC B: `planning/TOMORROWS_PROMPT_PC_B.txt`). **Git: one branch `main` since 1 Dec 2026** (`benchmark-setup` fast-forwarded into it; the remote `benchmark-setup` is deleted once PC B has switched). Details: `planning/THESIS_LOG_PC_A.md`, 30 Nov entries (15:13–16:31).

| Item | Status |
|---|---|
| **Teacher targets PC A** (shard 0/2) | **2,190 / 3,464** (95.4% ok; this session 482 rows, 95.6% ok), 0 broken lines, 0 duplicates, 0 errors; stopped cleanly 16:30 (watcher first, then run by PID). **1,274 left**, resumable with the same command; ~6.2 / min → **~3 h 25 min alone**. 80B at **131072 / Parallel 4** |
| **Teacher targets PC B** (shard 1/2) | **3,168 / 3,532** at its 16:37 stop (94.5% ok, 0 errors, 0 broken lines), **364 left** (~50 min at ~7.3 / min), resumable; unfinished file not pushed (sha256 at the stop in PC B's log) |
| **Split of PC A's rest** (recommended next session) | when PC B's half is complete: `make_targets.py --keys` overrides `--shard`, resume is by the `--out` file. PC A writes two key lists of its remaining keys (`finetune/work/keys-pcA-rest.txt`, `keys-pcB-extra.txt`); PC A runs `--keys keys-pcA-rest.txt --out targets-pcA.jsonl`, PC B `--keys keys-pcB-extra.txt --out finetune/work/targets-pcB-extra.jsonl`. Both together **~2 h** (PC B first finishes its own 364). Check that `build_sft.py` reads the extra file (or merge it) |
| **Privacy targets (PC B finding 16:31)** | PC B at 16:37: pii_ask 69 / 91 ok (75.8%): the 80B refuses **Bangla** personal-data requests in **English** (19 rejected as wrong language) + 3 leaks caught (keys in PC B's log) ("I cannot share…" then full name, village, DOB). **Proposed, needs OK:** privacy repair pass on PC A after all targets (teacher-only language hint, same checker, `targets-privacy-fix.jsonl`, ~100–115 rows, ~20–25 min) before `build_sft.py`. Leak = thesis example |
| **Temperature guard v2** | `benchmark/temp_guard.sh start\|stop\|status` (sudo) on both PCs; restart after every reboot |
| **Add-on test sets** | before-runs ~3 Dec: exact commands and order in **`benchmark/ADDON_RUNS.md`** (Gemma on PC A first: it fills route/file caches for the 72 new questions; push them; then PC B 30B; then PC A 80B; then 80B judging) |
| **Scoring page** | live: button **Switch to Question Rating / Switch to Answer Rating**, title label **Before fine-tuning: Answer Scoring** / **Question Rating** (30 Nov). Human status 30 Nov 15:15: 14 answers rated, 0 / 513 questions rated |
| **Invitation PDFs** (since 1 Dec in `planning/documents/applications/`, in git; question-set docs in `planning/documents/question-set/`) | 5- and 10-page updated to **513 questions** (answers unchanged); new `AinSutro_Scoring_Page_Application_with_Question_Rating.pdf` (13 pages, section 6.6 + screenshots) |
| **Decided 30 Nov** | keep the 80B as teacher and the same 3 models (no new model); bias handled by humans + Claude as independent judges |
| **Next** | finish targets → `build_sft.py` → training (PC A 80B QLoRA; PC B Gemma, then 30B) → exports on PC A + add-on before-runs (~3 Dec) → after-runs → judging → `eval/stats.py` |

---
# State at 30 Nov 14:20 (PC A stopped for a shutdown) → resume (superseded by 16:31 above)

Start prompt: `~/Desktop/"Tomorrows promt.txt"` (PC A). Details: `planning/THESIS_LOG_PC_A.md`, 30 Nov entries.

| Item | Status |
|---|---|
| **Teacher targets PC A** (shard 0/2) | **1,708 / 3,464** (95.3% ok, 0 errors, 0 broken lines), stopped cleanly 14:19, **1,756 left**, resumable (`make_targets.py … --out finetune/work/targets-pcA.jsonl --shard 0/2 --workers 4`), ~3.5–4 h alone. 80B must be at **131072 / Parallel 4** |
| **Teacher targets PC B** (shard 1/2) | 2,355 / 3,532 at 13:59 (95.9% ok today, 0 errors); expected end ~16:15–16:20; then push `targets-pcB.jsonl` + log, PC A checks it and adds the sha256 line |
| **Split of PC A's rest** | optional, if PC B is idle: by key list (`--keys`), so no prompt is written twice; user decides |
| **Temperature guard v2** | `benchmark/temp_guard.sh start\|stop\|status` (sudo) on both PCs; restart after every reboot; ≤ ~74 °C, no measurable slowdown |
| **Add-on test sets** | `eval/data/test_files_only.jsonl` (36, question inside the file) and `eval/data/test_banglish.jsonl` (36, Banglish twins of Bangla questions); frozen sets unchanged; before-runs ~3 Dec (B0 9 settings + N0 3 settings, 864 answers per model for both) + 80B judging (exact commands and order: `benchmark/ADDON_RUNS.md`, Gemma on PC A first because it fills the route/file caches); after-runs with the others |
| **Scoring page** | Questions rating live with **513** (441 + C-001…036 + D-001…036; store @15); Word doc with Parts C/D (297 pages) on the Desktop |
| **Next** | finish targets → `build_sft.py` → training (PC A 80B QLoRA; PC B Gemma, then 30B) → exports on PC A + add-on before-runs (~3 Dec) → after-runs → judging → `eval/stats.py` |

---
# State at the end of 29 Nov 2026 (PC A) → start of 30 Nov

| Item | Status |
|---|---|
| **B0 (with RAG)** | all 3 models answered **and judged** |
| **N0 (no RAG)** | **all 3 models answered and judged** (law 1,095 + files 228 each, 0 errors). No comparison until the human scoring is finished |
| **Training questions** | `eval/data/train.jsonl` **5,966** (cleaned from 6,025 by `finetune/clean_train.py`: no source shared with test/val in any domain, no duplicates; removed rows in `train-removed.jsonl`) |
| **Training prompts** | built on both PCs (train 5,966, dev 300, privacy 770). Dev + privacy identical on both PCs; 6 train prompts differ on PC B (retrieval near-ties): **PC A's files are the reference**, `build_sft.py` picks the target with the matching `prompt_sha` |
| **Teacher targets** | *(update 30 Nov 10:40)* **PC B: shard 1/2 stopped 29 Nov at 505 / 3,532, resumed 30 Nov 10:22** (3,027 left, ~7/min, ends ~17:20–17:35). **PC A: shard 0/2 (3,464) running since 30 Nov 10:30**, ends ~21:00–21:30; near-tie keys done (6 / 6 ok). **Both PCs: 80B at context 131,072, Parallel 4** |
| **Same setup on both PCs** | `finetune/env_check.py --compare finetune/env-reference.json` = SAME on PC B. All GGUF exports on PC A only (one llama.cpp v1.1.0). Fine-tuned bge-m3 index built once on PC A and copied |
| **Dry run** | `build_sft.py` on the real prompts with stand-in targets: 6,696 train / 296 dev, no leakage; only a handful of Qwen examples may exceed 16,384 tokens |
| **AinSutro Scoring Page** | **Questions rating** built and tested (store 33/33, page 28/28 at 14 sizes × 2 browsers), **not published yet**: publish first thing 30 Nov (`eval/HUMAN_GUIDE.md`, "Questions rating") |
| **Expert review document** | `~/Desktop/AinSutro_Legal_Question_Set_Expert_Review.docx/.pdf` (441 questions, 232 pages) with the supervisor; corrections come back as keep/remove only |

## Plan from 30 Nov
| When | PC A | PC B |
|---|---|---|
| 30 Nov | publish Questions rating (store + `human.py push-qreview` + page) and check it live; `check_gpu.sh configs/gemma-4-e4b.json --base`; 5-target test; **targets shard 0/2 + the 3 near-tie keys** (~11 h); `human.py pull/status` | targets shard 1/2 finishes (~02:45); report counts; then idle or train Gemma once the SFT data exists |
| when both halves are done | `build_sft.py` (both target files), `train.py --inspect` + `--max-steps` **with the longest example** (memory), then 80B QLoRA | Gemma training, then 30B (copy adapters to PC A for export) |
| then | exports (PC A only) + GPU checks, fine-tuned bge-m3 + index (PC A, copied to PC B), after-runs E1/E2/E3 (9 settings) + N1, judging, `eval/stats.py` | after-runs with the copied GGUFs (sha256 checked) |

---
# Update 29 Nov 2026 (PC A): fine-tune ALL three models, start now

**Team decisions (29 Nov):** fine-tune **all three** models (not only the best), with **one recipe**, in **one round that includes the privacy examples**; after fine-tuning run **E1, E2, E3 at all 9 settings** and N1 at the 3 N0 settings (may be reduced later); store **paired before/after tests** (t-test, Wilcoxon, CIs, effect sizes; `eval/stats.py`) to show whether fine-tuning was worth it. The base-model comparison under three judges (humans, Claude, 80B) is unchanged and still waits until the user says the human scoring is finished; fine-tuning no longer waits for it. Runbook: **`finetune/README.md`**.

**Built on 29 Nov (PC A):** `finetune/` (prompt builder on the real `ChatService`, checked 360 / 360 identical to B0's sources; privacy examples from a train identity pool; teacher targets with automatic checks; SFT assembly with leakage checks; LoRA/QLoRA training; shard-wise merge; GGUF export; bge-m3 fine-tune), `eval/stats.py`. Base weights downloading on PC A (pinned revisions).

## Plan from 29 Nov
| When | PC A | PC B |
|---|---|---|
| 29 Nov | 80B B0 file judging (done ~11:30), then Gemma N0 (~2.5 h), then 80B N0 (~5 h, continues 30 Nov) via `n0chain.sh`; fine-tuning code + env | **train questions** `make_questions.py --split train --per-domain 400` with its 80B (~4 h); then (after PC A's push) `finetune/setup_env.sh` + `download_bases.sh gemma 30b` |
| 30 Nov | finish 80B N0 (~12:15); build prompts + privacy examples from `train.jsonl`; teacher targets shard 0/2 | teacher targets shard 1/2 (its 80B) |
| 1 Dec | build SFT data; 80B `--inspect` + smoke test, then 80B training (QLoRA, 8–15 h) | Gemma training (1–3 h), then 30B (4–8 h) |
| from ~3 Dec | export + after-runs (E1/E2/E3 9 settings, N1) + judging, both PCs (~106 machine-hours) | |
| any time | team: test-set recheck (needed before the after-runs), human scoring | |

---
# Where to start next (handoff, 26 Nov 2026 → 29 Nov; TWO PCs; no work on 27–28 Nov)

**Project name:** the thesis project and chatbot are **AinSutro** (formerly Ainkhoj). The human scoring page is the **AinSutro Scoring Page** (one main link, on PC A only). **The system-prompt name stays "Ainkhoj" until the whole benchmark (before and after fine-tuning) is finished** (`backend/src/bot.config.ts`, `eval/make_questions.py` unchanged). Never change anything that affects the benchmark.

**Thesis:** *Privacy Driven AI Protection: Safeguarding Sensitive Information in RAG Systems Using Multi-Layer Filtering*. Fine-tuning **and** privacy. Three base models. **Since 29 Nov: all three are fine-tuned** (one recipe, privacy examples included, `finetune/README.md`); the human-scored three-judge comparison of the base models still comes when the humans finish.

## State on 26 Nov evening
| Item | Status |
|---|---|
| **B0 (with RAG), answers** | Gemma, Qwen3 30B, Qwen3-Next 80B: **all complete** (law 3,285 + files 684 each, 0 cut saved) |
| **B0, judged by the 80B** | Gemma: done. Qwen3 30B (PC B): done (`fb4303c`). **80B: law 3,285 / 3,285 done; files 231 / 684** (stopped 16:30; resumes exactly) |
| **N0 (no RAG)**, law 1,095 + files 228 per model, effort low/mid/high × technicality auto | **Qwen3 30B (PC B): answered + judged, 0 errors** (`eca65e2`). Gemma and 80B: **not started** (PC A, `eval/runs/logs/n0chain.sh`, queued behind the 80B file judging) |
| Judge parser | `score.py` accepts a complete reply missing only its final `}` (marked `repaired`); hash unchanged `aebea71088b8`. 80B law: 1 repaired; 30B N0 files: 2 repaired |
| **AinSutro Scoring Page** | All three models (11,907 answers, 80B audited 0 problems). Responsive on every device, faster store (v13), My scored answers with choices, Share button, "(Before fine-tune)" label, guide updated. **Team: 14 answers rated** (Gemma 12, 30B 2, 80B 0; 2 raters) |
| Invitation document | `~/Desktop/AinSutro_Scoring_Page_Application_5pages.pdf` (to send) and `..._10pages.pdf` (long version); sources `~/Documents/AinSutro-application/` (not in git: contains the link) |

## Decisions (26 Nov)
- **No model comparisons** (`score.py compare`) on either PC **until the user says the human scoring is finished.** Then one final comparison: Gemma vs Qwen3 30B vs Qwen3-Next 80B under three judges (humans, Claude, 80B judge) on exactly the human-rated answers; Claude scores exactly those (ask first, token estimate); notebook with all figures for a Q1 paper (see "Final comparison" below).
- **RAG vs no RAG is required** (N0 now, N1 after fine-tuning): see "RAG vs no RAG" below.

## Plan
| When | PC A | PC B |
|---|---|---|
| **29 Nov** | Start the retrieval server; restart `judge80b.sh` (finishes the 80B file judging, ~30 min) and `n0chain.sh` behind it (Gemma N0 law+files ~2.5 h, then 80B N0 law+files ~5 h; may continue on 30 Nov). `human.py pull/status`. No comparisons. | Nothing to run: its benchmark part (30B B0 + N0) is done. Pull, check, stay free until PC A gives a task (privacy data comes first from PC A). |
| when the humans finish (the user says so) | Final comparison (Claude scores the human-rated set first, after asking) → **ask the team which model to fine-tune** | |
| then | Privacy part: build canaries, PII index, attack set, filter layers (`planning/PRIVACY_PLAN.md`), plan with the team first | privacy runs on the Qwen models when PC A gives the inputs |

## Start prompts
**PC A:** the same text as `~/Desktop/"Tomorrows promt.txt"` (on PC A's desktop).

**PC B (29 Nov):**
> This is PC B (`~/Desktop/Thesis-RAG PC-B`, branch `benchmark-setup`; quote the path). Read `CLAUDE.md`, `planning/NEXT_STEPS.md` and `planning/THESIS_LOG_PC_B.md`, then `git pull --rebase`. PC B's benchmark work is finished (Qwen3 30B B0 + N0, answered and judged, checked by PC A). **Nothing to run today**: no benchmark, no privacy runs and no `score.py compare` until PC A gives the next task. Check that `git log --oneline -3` shows PC A's latest commit, write a short dated entry in `planning/THESIS_LOG_PC_B.md`, and when I say "commit": `git pull --rebase`, then push only that log. Only PC B's own log and `eval/runs/B0/qwen3-30b*` / `eval/runs/N0/qwen3-30b*` may be edited.

---
# History (25 Nov handoff → 26 Nov, kept for reference)

**Project name:** the thesis project and chatbot are **AinSutro** (formerly Ainkhoj, renamed 25 Nov). The human gold-standard scoring page is the **AinSutro Scoring Page**. **The system-prompt name stays "Ainkhoj" until the whole benchmark (before and after fine-tuning) is finished** (`backend/src/bot.config.ts`, `eval/make_questions.py` unchanged), so every model gets the identical prompt. Never change anything that affects the benchmark.

**Thesis:** *Privacy Driven AI Protection: Safeguarding Sensitive Information in RAG Systems Using Multi-Layer Filtering*. Fine-tuning **and** privacy. Three base models; only the best is fine-tuned, **the team chooses**.

## State on 25 Nov evening
| Item | Status |
|---|---|
| Gemma B0 | Answers + judging done. The one answer longer than the old 8,000-char judge window was re-judged with its full text (scores unchanged). |
| **Qwen3 30B B0 (PC B)** | **Answers complete** (law 3,285 + files 684, 0 cut saved; `18fb054`). **Judging not done yet** (PC B, with its own 80B). |
| **80B B0 (PC A)** | **Law complete 3,285 / 3,285** (0 cut saved; 3 timeouts redone with the new time limit). **Files 273 / 684** (stopped 16:09; resumes exactly). Then judging (~4 h). |
| Judge | Now gets the **full answer** (`score.py`; hash still `aebea71088b8`); a judge reply without a score is retried, never saved. |
| Long answers | LM Studio time limit now grows with the length limit (`llm.service.ts`): max(5 min, 0.12 s × max_tokens). Fixes "aborted due to timeout" on long high-effort answers. |
| **AinSutro Scoring Page** | On **Firebase Hosting** (free; link on PC A only): Google sign-in, no warning; required legal-background acknowledgement; Law/File Answers with language (English default / Bangla / Other) and file-type choice; **Model menu** (80B greyed out until added); My ratings with re-scoring; one rater per answer enforced by the store. Holds **Gemma + Qwen3 30B (7,938 answers)**; audited: 0 differences from the judge's data (`eval/human_app/audit.py`). Team has rated 3 so far. |

## Plan
| When | PC A | PC B |
|---|---|---|
| 26 Nov morning | Resume the 80B file answers (~45 min), then the chain redoes 11 old pilot answers and judges the 80B (~4 h, automatic) | `git pull --rebase` (gets the judge full-answer fix), load the 80B, judge the Qwen 30B (law + files) |
| when the 80B answers are done | `human.py export` + `push --model qwen3-next-80b`, then `human_app/audit.py qwen3-next-80b` (must print TOTAL PROBLEMS: 0) | push the 30B judgments + reports |
| then | `human.py pull/status`. **No model comparisons yet (team decision, 26 Nov)**: see "Final comparison" below | judge the full 30B run (law + files), push; **no `score.py compare`** |
| when the team says the human scoring is finished | final comparison (below) → **ask the team which model to fine-tune** | |

## RAG vs no RAG (decided 26 Nov; required)
- The thesis needs "before RAG vs after RAG". **N0** = the same base model in the chatbot's General mode (no law search, no router; `--mode general`, no code change, baseline stays frozen). Law test set (365) and file test set (76), **3 settings**: effort low/mid/high × technicality auto = 1,095 + 228 answers per model. Compared with the same questions × settings of B0. After fine-tuning, **N1** = the fine-tuned model without RAG, next to E2/E3, giving the 2 × 2 {no RAG, RAG} × {base, fine-tuned}.
- **Who:** PC B Qwen3 30B (started 26 Nov afternoon), PC A Gemma + 80B (29 Nov; PC A's GPU is judging on 26 Nov). Judge: the 80B (j1) on every N0 answer; faithfulness is n/a without excerpts, so the main measures are correctness vs the reference, invented section numbers, refusals, language. Claude checks a sample (~150 B0/N0 pairs) only after asking (token estimate).
- **File questions too** (team choice, 26 Nov): `test_files.jsonl`, same 3 settings = 228 answers per model; the attached file is still given (it is the user's document), only the law search is off; needs the retrieval server (file passages via `/rank`). Output dirs: `eval/runs/N0/<model>/` and `eval/runs/N0/<model>-files/`.
- PC A chain: `eval/runs/logs/n0chain.sh` (Gemma law → Gemma files → 80B law → 80B files, each judged right after; resumable: run it again).

## Final comparison (decided 26 Nov; starts only when the user says the human scoring is finished)
- **Gemma vs Qwen3 30B vs Qwen3-Next 80B, under three judges: humans, Claude, the 80B judge, on exactly the same answers.**
- The 80B judges **every** answer of every model now (PC A: 80B; PC B: 30B; Gemma done), because nobody knows how many answers the humans will rate.
- When the humans finish: `human.py pull` → the human-rated set H. Claude scores **exactly H** (token estimate and ask first). The 80B judgments are **filtered to H**; 80B judgments outside H are not used in the comparison.
- Then `eval/final_compare.py` (one tidy table, checks the three judges cover identical answers) and `eval/analysis/thesis_figures.ipynb` (all plots, statistics and tables for a Q1 journal: model ranking per judge with CIs and tests, judge agreement, 80B self-preference bias, breakdowns, quality vs cost, coverage). Plan: `~/.claude/plans/i-want-to-do-calm-snail-of-22e3936d-fcbf-440a-9cd7-046b7b96c3ae.md` (PC A).
- **No `score.py compare` before that, on either PC.** The team chooses the model to fine-tune.

## Start prompts
**PC A:** the same text as `~/Desktop/"Tomorrows promt.txt"` (on PC A's desktop).

**PC B:**
> This is PC B (`~/Desktop/Thesis-RAG PC-B`, branch `benchmark-setup`; quote the path, use `python -m pip` / `python -m uvicorn`). Read `CLAUDE.md`, `planning/NEXT_STEPS.md`, `planning/THESIS_LOG_PC_B.md` and `benchmark/SECOND_PC.md`, then `git pull --rebase` (it brings PC A's fixes: the judge now sees the full answer; long answers get a longer time limit). The PC is free 09:30–16:30. Free, local tools only.
>
> The Qwen3 30B answers are complete and pushed. Today: unload the 30B, load the Qwen3-Next 80B (`lms load <80B id> -c 131072 --parallel 4 --gpu max`, check its sha256 against `SECOND_PC.md`), start the retrieval server, then judge both runs in the background with a log: `score.py judge runs/B0/qwen3-30b` + `report`, then `runs/B0/qwen3-30b-files` with `--test data/test_files.jsonl` (+ report). Each must end with "0 errors" (run again to retry). **Don't run any `score.py compare`** (team decision, 26 Nov: all comparisons are made later on PC A, for all three models). Give me time estimates; don't stop at 16:15 by yourself.
>
> The project is now called AinSutro (formerly Ainkhoj); PC A did the rename in shared files. **Don't edit shared files, and never change `backend/src/bot.config.ts` or `eval/make_questions.py`** (the prompt name stays "Ainkhoj" until the benchmark is finished). Don't run `human.py` or touch the AinSutro Scoring Page, `eval/data/human/` or the Drive folder (PC A does that). Log every change or action in `planning/THESIS_LOG_PC_B.md` only. When I say "commit": `git pull --rebase`, then commit/push only `eval/runs/B0/qwen3-30b*` and `planning/THESIS_LOG_PC_B.md`.

---
# History (24 Nov handoff → 25 Nov, kept for reference)

**Thesis:** *Privacy Driven AI Protection: Safeguarding Sensitive Information in RAG Systems Using Multi-Layer Filtering*. We do fine-tuning **and** privacy (`planning/PRIVACY_PLAN.md`). Three base models (Gemma 4 E4B, Qwen3 30B, Qwen3-Next 80B); **only the best is fine-tuned, and the team chooses**.

**Research logs:** each PC writes only its own log, append only, with an entry for every change or action:
- PC A: `planning/THESIS_LOG_PC_A.md`
- PC B: `planning/THESIS_LOG_PC_B.md`

**What changed on 24 Nov (read `benchmark/README.md`, "Cut-off answers"):**
- **baseline-v1.1:** effort caps 1,500 / 3,000 / 6,000.
- **Every model is loaded with context 131,072, Parallel 4.**
- The runner never saves a cut answer: it redoes it longer, or puts it in errors.jsonl.
- `eval/cut_check.py` removes old cut answers (with backups).
- **Human scoring:** the team scores in **AinSutro**, the Google-login web page. It covers Gemma now; the 30B and 80B are added when their runs are complete (`eval/HUMAN_GUIDE.md`, `eval/human.py`). The link and secrets are on PC A only, not in git.
- `score.py compare --across-models` compares two different models.

## State on 24 Nov evening
| Item | Status |
|---|---|
| Gemma B0 | Answers + judging done. **Verified 0 cut answers** (exact token count). |
| 80B pilot | 270/270, 0 errors, ~6.7/min law, ~5.9/min files |
| **80B B0 (PC A)** | **Paused at 1,875 / 3,285 law** (low done, mid 780 / 1,095). 0 errors, 0 cut. Left: mid 315 + high 1,095 + files 684 ≈ **7.5 h**, then judging ≈ **4 h**. 30 old cut answers were removed and redone. |
| **Qwen 30B B0 (PC B)** | 1,568 / 3,285 law pushed (23 Nov). PC B must apply the fix first: stop, pull, reload with 131,072, run `cut_check.py --remove`, continue. |
| AinSutro | Live with Gemma's 3,969 answers (law 3,285 + files 684). The team rates. |

## Plan
| Day | PC A | PC B |
|---|---|---|
| 25 Nov | Resume the 80B B0 (law mid/high, then files) | Apply the cut-off fix, then continue Qwen 30B law + files |
| 25–26 Nov | Judge the 80B B0 (context 131,072) → add the 80B to AinSutro → `compare --across-models` | Judge Qwen 30B B0 with its own 80B → push → PC A adds the 30B to AinSutro |
| ~26–27 Nov | `human.py pull/analyze`, Claude scoring (ask first) → three-model report → **ask the team which model to fine-tune** | |

## Start prompts (paste into Claude Code on each PC)
**PC A:** the same text as `~/Desktop/"Tomorrows promt.txt"` (kept on the desktop of PC A).

**PC B:**
> This is PC B (`~/Desktop/Thesis-RAG PC-B`, branch `benchmark-setup`; quote the path, use `python -m pip` / `python -m uvicorn`). Read `CLAUDE.md`, `planning/NEXT_STEPS.md`, `planning/THESIS_LOG_PC_B.md`, `benchmark/README.md` (section "Cut-off answers"), `benchmark/SECOND_PC.md` and `benchmark/before-qwen3-30b.md`, then `git pull --rebase`. The PC is free 09:30–16:30. Free, local tools only (no paid APIs).
>
> **First, the cut-off fix**, if it isn't done yet; check `planning/THESIS_LOG_PC_B.md`:
> 1. `git log --oneline -5` must show `fdaa982` and `7a3ac94`.
> 2. Load only Qwen3 30B: `lms unload --all && lms load <qwen3-30b id> -c 131072 --parallel 4 --gpu max`. `lms ps` must show context 131072 and Parallel 4.
> 3. Report the "Context size has been exceeded" counts per day from `~/.lmstudio/server-logs/2026-11/*.log`.
> 4. `cd eval && python3 cut_check.py runs/B0/qwen3-30b --remove` (also add `-files` if it exists), and report the numbers.
>
> **Then** start the retrieval server (background, log) and resume the Qwen B0 law run with the same command as before (it redoes the removed answers), then the files. Each run must end with "0 errors"; otherwise run it once more and tell me.
>
> **When law + files are complete:**
> - tell me, then `git pull --rebase` and push `eval/runs/B0/qwen3-30b*` right away, so PC A can add the 30B to AinSutro;
> - then load the 80B (`-c 131072 --parallel 4`; check its sha256 against `SECOND_PC.md`) and judge both runs (`score.py judge` + `report`; the files run with `--test data/test_files.jsonl`), then `score.py compare runs/B0/gemma runs/B0/qwen3-30b --across-models`.
>
> Run everything in the background with a log, give me time estimates, and don't stop at 16:15 by yourself; I'll tell you. Log every change or action in `planning/THESIS_LOG_PC_B.md`, and never edit PC A's log. Don't run `human.py` or touch AinSutro, `eval/data/human/` or the Drive folder (PC A does that). When I say "commit": `git pull --rebase`, then commit/push only `eval/runs/B0/qwen3-30b*` and `planning/THESIS_LOG_PC_B.md`.

---
# History (23 Nov handoff → 24 Nov, kept for reference)
**Thesis scope (decided 23 Nov): fine-tuning AND privacy.** Official title: *Privacy Driven AI Protection: Safeguarding Sensitive Information in RAG Systems Using Multi-Layer Filtering*. The B0 runs are also the "no-filter" utility baseline. Privacy plan: **`planning/PRIVACY_PLAN.md`**.

**Three answer models from 23 Nov (supervisor's request):**
- Gemma 4 E4B (`low`), Qwen3 30B (`mid`) and **Qwen3-Next 80B (`high`)**. The 80B runbook is `benchmark/before-qwen3-next-80b.md`.
- **Only the best one is fine-tuned.** It's chosen after the gold-standard check; **the team decides, so Claude must ask before choosing.**
- **Judge:** the 80B for everything (`eval/config.json`, `j1`, unchanged), so it also rates its own answers.
- **Human scoring (from 24 Nov, replaces the humans' blind 150-question gold set):**
  - The team scores answers continuously, for every model and setting, in a shared Google Sheet web page (Drive folder "Gold Judge"; `eval/HUMAN_GUIDE.md`, `eval/human.py`, `eval/human_app/`).
  - It starts with Gemma; each new model is added with `human.py export --model X` when its run finishes.
  - Nobody scores the same answers twice, except ~5% overlap for κ.
  - Claude scores the same answers (`human.py claude-batch`; **ask before each batch**, ~3k tokens per answer).
  - `human.py analyze` compares humans, Claude and the 80B judge, including self-preference bias.

**PCs:**
- **PC A** (`~/Desktop/Thesis-RAG`): Gemma (done), **80B answers**, the judge, Claude's gold ratings, training questions, fine-tuning.
- **PC B** (`~/Desktop/Thesis-RAG PC-B`): **Qwen3 30B** answers, then judging them with its own 80B (sha256 must match, `benchmark/SECOND_PC.md`).

**Sessions:** 09:30–16:30, nothing overnight. Every run resumes: stop at 16:15 (Ctrl+C or `timeout --signal=INT`) and rerun the same command next session.

## State on 23 Nov evening
| Item | Status |
|---|---|
| Qwen 30B pilot judged (180 + 90) | **Done** |
| Gemma B0 judging (3,285 law + 684 files) + reports | **Done 23 Nov, 0 errors.** Overall correctness 3.94 [3.79, 4.08], faithfulness 4.52, route_ok 0.96, ctx_hit 0.70 (`eval/runs/B0/gemma*/summary.md`) |
| Pilot comparison Gemma vs Qwen 30B | **Not made:** `score.py compare` pairs answers by model tier too, so two *different* models never match ("no common pairs"). Needs a small fix to `compare` (pair by question + effort + technicality). This is analysis code only, with no effect on answers or judge scores. **Ask the user before changing it** |
| Qwen 30B B0 answers (PC B) | **Started 23 Nov afternoon**, after PC B setup (torch cu130, system upgrade and reboot); ~9 h in total |
| 80B B0 answers | Not started (PC A from 24 Nov) |
| Training questions (`train.jsonl`) | Not started; moved after the 80B answers (needed only for the chosen model) |
| Docs | torch/torchvision fix in `SECOND_PC.md` + `requirements.txt`; 80B hash in `SECOND_PC.md`; 80B runbook; `PRIVACY_PLAN.md` |
| Gold-standard tooling (`eval/gold.py`, `gold.html`, `GOLD_GUIDE.md`) | **Done**, tested on mock data (Gemma's answers as all 3 models, the judge's scores as "human" ratings → κ 1.00, self-bias 0.00; random ratings → ρ ≈ 0; no model names in the blind sample). `gold.py sample` runs once all three B0 runs exist |

## Plan
| Day | PC A | PC B |
|---|---|---|
| 24 Nov | **80B pilot** (~30 min) → **80B B0 law answers** (Gemma judging is already done) | Qwen 30B B0 law continues |
| 25 Nov | 80B law + files finish → judge 80B B0 | Qwen 30B law + files finish → **check the 80B hash** → judge Qwen 30B B0 |
| 26 Nov | judging finishes; `gold.py sample`; Claude rates the gold set (ask first: ~1M tokens) | judging finishes; push |
| 26–27 Nov | team: gold ratings (~4–5 h each) + test-set recheck (~1.5–2 h each) | free: training questions or privacy data prep |
| 27 Nov | `gold.py analyze` → 3-model report → **ask the team which model to fine-tune** | |

**PC A, 24 Nov morning:** Gemma judging is done. Reload the 80B as the **answer model** (context 131072, Parallel 4), start the retrieval server, then follow `benchmark/before-qwen3-next-80b.md`: the pilot first, then B0 law.

## Start prompts (paste into Claude Code on each PC)
**PC A:**
> This is PC A (`~/Desktop/Thesis-RAG`). Read `CLAUDE.md`, `planning/NEXT_STEPS.md`, `benchmark/SECOND_PC.md` and `benchmark/before-qwen3-next-80b.md`, then `git pull`. The PC is free 09:30–16:30, nothing overnight. Only the Qwen3-Next 80B is loaded in LM Studio; check with `lms ps`.
>
> **Today:**
> 1. Gemma B0 judging is done (23 Nov). The Gemma-vs-Qwen pilot comparison failed because `score.py compare` pairs by model tier; propose the fix and ask me before changing it.
> 2. Benchmark the **80B as an answer model** (supervisor's request): the pilot first, then B0 law, from `before-qwen3-next-80b.md`. Load the 80B with context 49152, Parallel 4; never judge and answer at the same time.
>
> Run everything in the background with a log, so I can ask "how much is done?". Give me a time estimate before each long step. Make runs stop by themselves at 16:15.
>
> **Thesis:** *"Privacy Driven AI Protection: Safeguarding Sensitive Information in RAG Systems Using Multi-Layer Filtering"*. We do fine-tuning **and** privacy (`planning/PRIVACY_PLAN.md`). We benchmark three models (Gemma, Qwen 30B, Qwen 80B) and fine-tune **only the best**. Don't choose it yourself; ask us after the gold-standard check. The 80B judges everything; the gold standard (humans + Claude on a blind sample, `eval/gold.py`, `eval/GOLD_GUIDE.md`) checks it and measures self-preference bias. It's ready; `gold.py sample` runs once all three B0 runs exist (~26 Nov). Before Claude rates the gold set, ask me (~1M tokens).
>
> Don't change code, prompts, test sets or the judge config (`baseline-v1`). At 16:15: `git pull --rebase`, then commit/push only PC A's files (`eval/runs/pilot/qwen3-next-80b*`, `eval/runs/B0/qwen3-next-80b*`, docs). PC B pushes `eval/runs/B0/qwen3-30b*`.

**PC B:**
> This is PC B, a second DGX Spark. The project is in `~/Desktop/Thesis-RAG PC-B` (branch `benchmark-setup`); the path has a space, so quote it and use `python -m pip` / `python -m uvicorn`. Read `CLAUDE.md`, `planning/NEXT_STEPS.md`, `benchmark/SECOND_PC.md` and `benchmark/before-qwen3-30b.md`, then `git pull`. The PC is free 09:30–16:30, nothing overnight.
>
> **Setup is finished** (torch 2.14.1+cu130 with CUDA True, chroma_db and .env copied, Node + npm done). The **Qwen3 30B B0** answers started on 23 Nov.
>
> **Today:**
> 1. Load **only Qwen3 30B** (context 131072, Parallel 4, Flash Attention ON, GPU offload MAX); check with `lms ps`.
> 2. Start the retrieval server (`python -m uvicorn server:app --port 8000` in `retrieval`, background, log).
> 3. **Resume** the Qwen B0 law run with the same command (`before-qwen3-30b.md` section 2, `--out ../eval/runs/B0/qwen3-30b`). It skips finished answers. Then run the files.
>
> **Deviations from the runbook:** don't load Gemma (`route-cache.jsonl` and `file-cache.jsonl` cover everything; stop if the runner reports a cache miss or router call), and stay on `benchmark-setup`.
>
> Run it in the background with a log, so I can ask "how much is done?". Give me a time estimate. Make it stop by itself at 16:15.
>
> **When Qwen B0 answers are complete** (3,285 + 684, 0 errors): unload Qwen and load the **Qwen3-Next 80B**. **Check its sha256 against `SECOND_PC.md` first; if it differs, stop and tell me.** Then judge with context 32768, Parallel 4: `score.py judge` + `report` for `runs/B0/qwen3-30b` and `-files`, as in `before-qwen3-30b.md` section 3.
>
> **Thesis:** privacy-preserving RAG with multi-layer filtering, plus fine-tuning; three models are compared and only the best is fine-tuned. This Qwen B0 run is the "no-filter, before fine-tuning" baseline.
>
> Never edit code, prompts, test sets, docs or the shared caches. At 16:15: `git pull --rebase`, then commit/push **only** `eval/runs/B0/qwen3-30b*`.

---
# History (22 Nov handoff → 23 Nov, kept for reference)

### State on 22 Nov evening
| Item | Status |
|---|---|
| Test sets **v1** (`eval/data/test.jsonl` 365 q, `test_files.jsonl` 76 q + 40 files); hashes in `eval/data/README.md` | **Frozen for the baseline** (tag `baseline-v1`) |
| Team recheck (474 + 26 rows, `eval/recheck.html`) | **Postponed. Must be done before fine-tuning** |
| Bangla PDF fix (broken text layer → OCR), prompt fix (no self-introduction) | Done, part of `baseline-v1` |
| Judge: local Qwen3-Next 80B, `eval/config.json` (prompt j1, hash `aebea71088b8`) | Calibrated (`eval/runs/judge-calibration/`) |
| Pilots: Gemma (judged) and Qwen 30B (answers only) | Done, `eval/runs/pilot/` |
| **Gemma B0:** search, extraction, 3,285 law + 684 file answers (0 errors) | **Answers done**; **judging not yet** (~2.9 h incl. the Qwen pilot) |
| Qwen 30B B0 | Not started (PC B) |

### Tomorrow, 23 Nov
**PC A** (this PC). Load **only the 80B** (context ≥ 32768, Parallel 4).
```bash
cd ~/Desktop/Thesis-RAG && git pull
cd eval
python3 score.py judge runs/pilot/qwen3-30b --test data/pilot.jsonl
python3 score.py judge runs/pilot/qwen3-30b-files --test data/pilot_files.jsonl
python3 score.py judge runs/B0/gemma && python3 score.py judge runs/B0/gemma-files --test data/test_files.jsonl
python3 score.py report runs/B0/gemma && python3 score.py report runs/B0/gemma-files --test data/test_files.jsonl
python3 score.py report runs/pilot/qwen3-30b --test data/pilot.jsonl
python3 score.py compare runs/pilot/gemma runs/pilot/qwen3-30b --test data/pilot.jsonl
```
Then, with the same 80B, start the training questions (resumable):
```bash
python3 make_questions.py --split train --per-domain 600 --out data/train.jsonl
```
At 16:15, commit and push `eval/runs/B0/gemma*`, `eval/runs/pilot/qwen3-30b*`, `eval/data/train.jsonl`.

**PC B.** Follow `benchmark/SECOND_PC.md`: setup → verify the search (hit@5 0.714) → **Qwen B0 answers** (`benchmark/before-qwen3-30b.md`, ~9.3 h, so 2 days). At 16:15, commit and push `eval/runs/B0/qwen3-30b*` only.

### Start prompts (paste into Claude Code on each PC, 23 Nov morning)
**PC A:**
> This is PC A (`~/Desktop/Thesis-RAG`). Read `planning/NEXT_STEPS.md` and `benchmark/SECOND_PC.md`, then `git pull`. The PC is free 09:15–16:30, nothing overnight. Only the Qwen3-Next 80B is loaded in LM Studio. Do the PC A plan for today: judge the Qwen pilot and the Gemma B0 answers with `eval/score.py`, make the reports and the pilot comparison, then start `make_questions.py --split train` with the same 80B. Stop and commit only PC A's folders at 16:15. Before long steps, give me a short time estimate.

**PC B:**
> This is PC B, a second DGX Spark. The project is cloned in the folder `Thesis-RAG PC-B` (branch `benchmark-setup`); the path has a space, so quote it. Read `CLAUDE.md`, `planning/NEXT_STEPS.md` and `benchmark/SECOND_PC.md`. Guide me through the PC B setup exactly as written there:
> 1. Copy `retrieval/chroma_db` and the two `.env` files from PC A, by USB or by `rsync`/`scp` from 172.16.60.57.
> 2. Check the model hashes. Gemma and the 80B are already in LM Studio here; the Qwen3 30B download may still be needed.
> 3. Install the Python 3.12 venv with CUDA torch (use `python -m pip`) and Node 22, then `npm install`.
> 4. Start the retrieval server and verify that search gives hit@5 0.714 and hit@10 0.802 like PC A.
>
> Then, with only Qwen3 30B loaded (context 49152, Parallel 4), run the Qwen B0 answers from `benchmark/before-qwen3-30b.md`. The PC is free 09:15–16:30, nothing overnight. At 16:15 stop with Ctrl+C and commit/push only `eval/runs/B0/qwen3-30b*`. Never edit code, prompts, test sets or the shared caches. Before long steps, give me a short time estimate.

**25 Nov (planned):** judge Qwen B0 (on PC B with its own 80B, or on PC A), reports, the Gemma-vs-Qwen comparison. Then the team recheck, the B0 clean-up for changed questions, and **then** fine-tuning.

---
# History (19 Nov handoff, kept for reference)

## What was done today
| Item | Status |
|---|---|
| Child Marriage Restraint Act 2017 moved from `uncategorized` to `children_women` (+ router description) | **Done**, re-ingested, verified in search |
| Benchmark runbooks `benchmark/` (before/after × Gemma/Qwen3 30B, 27-setting grid) | **Done** |
| Test-set generator `eval/make_questions.py` (80/10/10 split by section/case, no leakage) | **Done**, trial checked |
| Test + val candidates | **Done**: 532 test candidates, 544 val, half Bangla/half English, all 9 domains; leakage check OK; review sheet exported |
| Review tool `eval/review.py` + team guide `eval/REVIEW_GUIDE.md` | **Done**, tested; recheck/team_decision added 22 Nov |
| Test-set first-pass review (Claude) + 60 hand-written questions | **Done 22 Nov**; team recheck pending (see step 2) |
| Benchmark runner `backend/src/eval/run-eval.ts` (`npm run eval`) | **Done**, smoke-tested with the 80B (routing cache, resume, run config) |
| `ChatService.reply()` accepts a cached router decision; `EVAL_TEMPERATURE` in `LlmService` | **Done**, type-checked; no effect on the normal app |
| Search benchmark `eval/eval_retrieval.py` (Hit/Recall@k, MRR, nDCG; oracle vs all domains; exact chunk vs same section/case) | **Done**, tested on the trial questions |
| `eval/score.py` (answer metrics + LLM judge) | **Not started** |
| Nothing committed yet | see "Commit" below |

## Start here tomorrow

### 1. Check the generated questions (5 min, already verified on 19 Nov: 532 test / 544 val, no leakage)
```bash
cd eval
wc -l data/test_candidates.jsonl data/val.jsonl          # 532 and 544
python3 make_questions.py --check data/test_candidates.jsonl data/val.jsonl   # must say "OK: no leakage"
ls data/review/                                          # test_review.csv + handwritten.csv
```
If a file is missing or short, the generation was interrupted. Load the 80B (context **32768**, Parallel 4) and run the same command again; it resumes:
```bash
python3 make_questions.py --split test --per-domain 34 --out data/test_candidates.jsonl
python3 make_questions.py --split val  --per-domain 34 --out data/val.jsonl
python3 review.py export data/test_candidates.jsonl data/review/test_review.csv
```

### 2. Test-set review: Claude's first pass DONE (22 Nov). Team recheck POSTPONED (must be done before fine-tuning; also `file_questions.csv`, 26 rows)
**Done by Claude (22 Nov):**
- **Review tool:** `review.py` gained `recheck`/`team_decision` columns, an `add-cols` command, `mark-recheck --handwritten … --keep-frac 0.2 --seed 42`, and an `import` that prefers `team_decision` and prints the Claude–team agreement rate.
- **First pass:** all 532 rows reviewed: 148 keep, 157 fix, 227 drop, which leaves 305 questions (151 bn / 154 en, 30–37 per domain). Every fix/drop has a reason in `notes`.
- **Hand-written:** 60 rows in `handwritten.csv` (types and counts as in REVIEW_GUIDE.md).
- **Recheck marking:** `recheck = yes` on 474 rows (all 157 fixes, all 227 drops, 30 random keeps, all 60 hand-written rows).
- **Provisional build:** `test.jsonl` (365 questions) was built by `import` with no problems reported. It is **provisional** until the recheck is done.
- **Details:** problem types and counts are in `eval/data/README.md` → "Hand-check".

**Team to do (~4.5–5.5 person-hours in total, so ~1.5–2 h each for 3 people):**
1. Open `eval/data/review/test_review.csv` and `handwritten.csv` (LibreOffice, UTF-8) and filter on `recheck = yes`. Split the rows by domain between the team members.
2. Fill in `team_decision` on every one of those rows (rules in `eval/REVIEW_GUIDE.md` → "Rechecking the first pass"):
   - `agree` if Claude was right;
   - otherwise `keep`/`fix`/`drop`, with your text in `question_fixed`/`answer_fixed` and a reason in `notes`.

   Rough time per row: drops ~20 s, fixes ~1 min (compare with `source_text`), keeps ~40 s, hand-written ~1 min.
3. Save as CSV UTF-8, then:
   ```bash
   cd eval && python3 review.py import data/review/test_review.csv --handwritten data/review/handwritten.csv
   ```
   It must end without "Fix these first". It prints the agreement rate and writes `data/test.jsonl` + `data/test.stats.txt`.
4. Fill in the reviewers, dates, agreement rate and final sha256 in `eval/data/README.md`. Commit the two CSVs, `test.jsonl` and `test.stats.txt`. Don't edit `test.jsonl` after that.

**Thesis wording:** "generated by an LLM, first-pass reviewed by an LLM, verified by the authors (agreement X%)".

**Note:** 32 of the 44 hand-written law questions have gold sections in the *train* split (common sections such as theft and maternity leave). Report the hand-written set separately when comparing before/after fine-tuning.

### 3. Benchmark tooling: DONE 22 Nov (Claude)
- **Judge and scoring:** `eval/score.py` (`judge` / `report` / `compare`). The judge is the **local Qwen3-Next 80B**, fixed in `eval/config.json`. Tested end to end against a mock judge; not yet against the real 80B (LM Studio wasn't running).
- **Recheck page:** `eval/recheck.html` (offline) plus `review.py merge-team`.
- **File-upload benchmark:**
  - 40 generated files in `eval/data/files/`: 12 documents × text/scan/photo, plus 4 non-law files.
  - 76 questions in `data/review/file_questions.csv`, built into `data/test_files.jsonl`.
  - `eval_extraction.py` measures OCR accuracy (CER). The runner's `--files` option caches the extraction.
- **Prompt fix:** the bot no longer introduces itself unless asked (`bot.config.ts`).
- **Runbooks:** `benchmark/*.md` were rewritten for **one 6-hour session per day (09:15–16:30), nothing overnight**. See the session plan in `benchmark/README.md`: about 14 working days, or ~10 with a second PC for the judge.

### 4. Pilot and baseline prep: DONE 22 Nov
- **Gemma pilot** (20 law + 10 file questions × 9 settings, judged by the 80B), in `eval/runs/pilot/`.
  - **Measured speeds:** Gemma ~19 answers/min; the 80B judge ~25/min. The Gemma baseline is about one session.
  - **Weak spots:** follow-ups, colloquial questions, Bangla photos, and Bangla questions about English Acts. The last one is a cross-language search gap: the gift-deed question never found Registration Act s.23.
- **Prompt fix:** no unprompted self-introduction (0 of 270 answers).
- **Bangla PDF fix** in `retrieval/files.py`:
  - Pages with broken glyphs, split vowel signs or old Bijoy/SutonnyMJ fonts are now read by OCR.
  - Bangla text-PDF CER fell from 0.23 to 0.04. English is unchanged. On 479 real Supreme Court Bulletin pages, 8 pages were flagged and all were really unreadable; clean LibreOffice Bangla PDFs are not flagged.
- **The team recheck is postponed** (decided 22 Nov). The baseline uses the v1 test sets; hashes are in `eval/data/README.md`.
  - **The recheck must be done before fine-tuning starts.**
  - After it, dropped questions are filtered out of B0, and changed questions are re-run in B0.

### 5. Next steps
1. **Qwen3 30B pilot** (load Qwen: context 49152, Parallel 4). Then fill in its speeds in `benchmark/README.md`.
2. **`git tag baseline-v1`** (done on 22 Nov if the tag exists: `git tag -l`).
3. **Session 1, Gemma B0:**
   - Load Gemma only: unload the 80B and Qwen, so the speed numbers stay clean.
   - Follow `benchmark/before-gemma.md`: search benchmark, extraction benchmark, law answers (~2.9 h), file answers (~40 min).
   - Then load the 80B and judge (~2.7 h).
4. **Session 2: Qwen 30B B0** (`benchmark/before-qwen3-30b.md`).
5. **Team recheck**, then the B0 clean-up, then fine-tuning, then the "after" sessions.

### 6. Optional: training questions (~6 h, needed only before fine-tuning)
```bash
cd eval && python3 make_questions.py --split train --per-domain 600 --out data/train.jsonl
```
80B loaded at context 32768, Parallel 4. It's resumable, so split it over sessions: stop with Ctrl+C at 16:15 and rerun next session.

## Things to remember
- **LM Studio context × Parallel:** the context is split across the parallel slots.
  - The generator needs ≥ 32768 on the 80B. With 8192, every parallel request failed with "Context size has been exceeded".
  - On benchmark days, load the answer models with **49152** (see `benchmark/README.md`).
- **Runner:** `cd backend && EVAL_TEMPERATURE=0 npm run eval -- --variant … --models … --efforts … --tech … --test … --out …`. The full option list is at the top of `backend/src/eval/run-eval.ts`.
  - It compiles to `backend/dist-eval/` (gitignored), so it doesn't clash with `npm run start:dev`.
  - Router decisions are cached in `eval/runs/route-cache.jsonl`, shared by all runs.
- **The trial runs found real baseline problems:**
  - English questions about Bangla-language laws are retrieved less often than Bangla ones (trial: Hit@5 0.71 vs 0.82). A cross-language gap; fine-tuning bge-m3 should help. Only 34 unchecked questions, so treat this as a hint, not a result;
  - context-less questions get routed to "general" and answered from outside knowledge (a hallucination);
  - the 80B router takes 7–15 s per question, Gemma ~1 s.

## Commit (19 Nov note, done since then)
New or changed files:
- **Data:** `backend/data/{children_women,uncategorized}.jsonl`, `backend/data/domains.json`
- **Benchmark plans:** `benchmark/`
- **Eval tooling and data:** `eval/` (scripts, guide, `data/`)
- **Runner:** `backend/src/eval/run-eval.ts`
- **Backend changes:** `backend/src/chat/{chat,llm}.service.ts`, `backend/package.json`, `backend/.gitignore`, `.gitignore`
- **This file:** `planning/NEXT_STEPS.md`

Ask Claude to commit when you're happy with it.

## Still open from 18 Nov
- [ ] **Browser tests:**
  - law question with typos (Auto);
  - Bangla question;
  - `/children_women minimum age of marriage for girls` (should now cite the Child Marriage Restraint Act 2017);
  - case law ("Case" badge + PDF link);
  - image/PDF/.docx upload + follow-up;
  - effort/technicality;
  - usage bar + 429;
  - retrieval down.

  Pick the model the loaded LM Studio model matches ("low" = Gemma). The agent can't do these, because minting a login token was blocked.
- [ ] Delete the Firebase test user `ainkhoj-e2e-test` (Authentication + Firestore `users/ainkhoj-e2e-test`).
- [ ] HawkScan: install `hawk` and create the API key (steps in git history of this file, or ask Claude).
- [ ] Supreme Court individual judgments: save the AD/HCD list pages from a browser into `prepareDataset/`, then `fetch_cases.py --no-scob --listing …`.
- [ ] LM Studio: set Qwen3-30B's saved default context to something below 262144 (it reverts to max on reload).

## Starting the services
```bash
# LM Studio: load what the task needs (lms ps to check)
cd retrieval && source .venv/bin/activate && python -m uvicorn server:app --port 8000
cd backend  && npm run start:dev      # only for the web app; the benchmark runner doesn't need it
cd frontend && npm run dev            # http://localhost:3000
```
(Node: `export PATH="$HOME/.local/node-v22.20.0-linux-arm64/bin:$PATH"`)
