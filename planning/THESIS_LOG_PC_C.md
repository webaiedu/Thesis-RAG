# Thesis research log: PC C

PC A keeps `planning/THESIS_LOG_PC_A.md`, PC B `planning/THESIS_LOG_PC_B.md`. Each PC writes only its own file.

A running record of what PC C did, why, and what we found, written for the thesis (Methods, Results, Threats to validity). **Append only:** new entries go at the top of "Timeline"; never rewrite old entries. Correct them with a dated note instead. Every number points to the file it comes from.

- **PC C:** third NVIDIA DGX Spark, hostname `spark-2aaa`, user `aiub`, repo `~/Desktop/Thesis-RAG`, on Wi-Fi. In use from 7 Dec 2026.
- **Job (split agreed by the user 7 Dec, `planning/NEXT_STEPS.md` "State at 7 Dec"):** Qwen3 30B (A3B) LoRA training in day sessions, adapter to PC A for the GGUF export, GGUF back (sha256), then the 30B after-runs; answers go to PC A by git for judging. All judging and every export happen on PC A.
- **System (frozen until the benchmark is finished):** kernel `7.0.0-1027-nvidia`, driver `580.196.07` (PC A: `7.0.0-1025-nvidia`, `580.178.04`; difference accepted, threats to validity). LM Studio 0.4.28-2 arm64, engine `llama.cpp-linux-arm64-nvidia-cuda13` 2.67.0 (PC A's engine still to confirm).

---

## Timeline (newest first)

### 17 Dec 2026, 15:40 (PC C): 30B training day 6 stopped cleanly at step 717/796 (user's request)
- STOP file by hand 15:38 (user: "stop for today"); `train.py` "15:39:59 stopped at step 717: checkpoint saved". **`checkpoint-717` complete**; `checkpoint-398` (epoch-1 end) kept; STOP file removed by train.py. 90.1 % done.
- Day 6: steps 619 -> 717 (98 steps) 12:01-15:40 incl. loading and one evaluation, ~126 s/step; average training loss 0.2386. Dev loss 0.2953 at step 700.
- Memory: lowest MemAvailable 20.2 GB and process GPU peak 90.1 GiB (both during the step-700 evaluation); no guard action, no WARN lines, GPU max 69 C. memwatch and train-monitor ended by themselves; STOP timer stopped by PID; GPU free (only gnome-remote-desktop-daemon 176 MiB).
- **Left: 79 steps ~= 2.8 h + re-evaluation of both epoch-end checkpoints (398, 796; ~9 min each) ~= 3.1 h.** Start prompt for 18 Dec written; user asked to pull and push.

### 17 Dec 2026, 15:06 (PC C): step-700 dev evaluation
- **Dev loss 0.2953 at step 700** (series 0.3213 / 0.3086 / 0.3033 / 0.2996 / 0.2971 / 0.2955 / 0.2953; evaluation 520.3 s; epoch 1.76). Training loss at step 700: 0.248.
- Memory during the evaluation: MemAvailable 20.2 GB (lowest), process GPU peak 90.1 GiB (torch cap 90; nvidia-smi figure). No WARN lines, no guard action. GPU max 67 C.

### 17 Dec 2026, 13:05 (PC C): short memory peak, training continues
- My alert fired: process GPU memory 92,249 MiB (90.1 GiB, alert line 89.5) with MemAvailable ~20 GB. Short peak: by 13:02-13:04 it was 82.8 GiB and 28.0 GB (step 645, GPU <= 67 C). No WARN lines, no guard action.
- Alert restarted with the GPU line at 91.5 GiB (MemAvailable < 19 GB unchanged; the guards are unchanged).

### 17 Dec 2026, 12:01 (PC C): 30B training day 6 resumed from checkpoint-619 (user's go)
- Page cache: the user ran the drop command ("done"); CUDA free 114.1 GiB before the start (113.9 in the run log), MemAvailable 115 GB.
- Same command as before, scope `qwen30b-train-17dec`, detached, **PID 94510**, log `eval/runs/logs/train-30b-17dec.log`.
- Watchers: memwatch (pid 94722), STOP timer 16:25 (94724), train-monitor (94725), background alert (MemAvailable < 19 GB, process GPU >= 89.5 GiB, errors, guard actions, eval_loss, process end). Boot guards (mem, temp) running.

### 17 Dec 2026, 11:55 (PC C): pre-run checks (no training started yet)
- No PC C training on 16 Dec (last `train_log.jsonl` entry: 15 Dec 16:24, step 619). `git pull`: already up to date.
- Guards after boot (~11:39): mem guard running (pid 46944), temp guard service enabled / active (GPU 37 C).
- MemAvailable 115 GB, CUDA free 109.6 GiB (buff/cache 6 GB); GPU: only gnome-remote-desktop-daemon (176 MiB); nothing on :1234/:8000, no train.py, no STOP file; `checkpoint-619` + `checkpoint-398` present.
- Expected if resumed ~12:05: stop by the 16:25 timer at about step 735-740 (step-700 evaluation ~14:55); the remaining steps, both epoch-end evaluations and the adapter move to 18 Dec.

### 15 Dec 2026, 16:25 (PC C): 30B training day 5 stopped cleanly at step 619/796 (user's request)
- STOP file by hand 16:23:37 (user: "stop cleanly for today"); `train.py` "16:24:46 stopped at step 619: checkpoint saved". **`checkpoint-619` complete** (global_step 619, 154 MB; checkpoint-398 = epoch-1 end, kept; checkpoint-493 rotated out). STOP file removed by train.py. 77.8 % done.
- Day 5: steps 493 -> 619 (126 steps) 11:41-16:24 incl. loading and 2 evaluations, ~126 s/step. Day-5 average training loss 0.2391 (`train_runtime` 16,860 s).
- **Dev loss series:** 0.3213 (100) / 0.3086 (200) / 0.3033 (300) / 0.2996 (400) / **0.2971 (500)** / **0.2955 (600)**; evaluations 519 s each.
- Memory: lowest MemAvailable **28.3 GB** (better than 21.4 / 21.9 GB on 13/14 Dec), process GPU peak **82.2 GiB** (cap 90), cgroup peak 56.2 GiB (loading). Mem guard no action, 0 WARN lines, GPU max 72 C. memwatch ended by itself; train-monitor and stop timer stopped by PID; GPU free (only gnome-remote-desktop-daemon 176 MiB).
- **Left: 177 steps ~= 6.2 h + step-700 evaluation + the end-of-run re-evaluation of both epoch-end checkpoints (398, 796; ~9 min each; `train.py` keeps the one with the lower dev loss as `adapter/`) ~= 6.7 h.** From a 09:30 start that ends ~16:15, just before the 16:25 timer; a later start moves the last steps to 17 Dec. Start prompt for 16 Dec written (`planning/TOMORROWS_PROMPT_PC_C.txt`).

### 15 Dec 2026, 15:44 (PC C): step-600 dev evaluation
- **Dev loss 0.2955 at step 600** (series 0.3213 / 0.3086 / 0.3033 / 0.2996 / 0.2971 / 0.2955; evaluation 519.5 s; epoch 1.508). Training loss at step 600: 0.254.
- Speed: steps 505 -> 600 in 12:16:52-15:36:13 = ~126 s/step.
- Memory: lowest MemAvailable 28.3 GB, process GPU memory peak 82.2 GiB (cap 90), cgroup peak 56.2 GiB (loading). GPU max 72 C. 0 WARN lines, no guard action. Alert restarted (new lines only); STOP timer 16:25 still set (expect ~step 615-620).

### 15 Dec 2026, 12:07 (PC C): step-500 dev evaluation
- **Dev loss 0.2971 at step 500** (series 0.3213 / 0.3086 / 0.3033 / 0.2996 / 0.2971; evaluation 519.2 s; epoch 1.257). Training loss at step 500: 0.258.
- Memory (`train-monitor-30b-15dec.log`): lowest MemAvailable 28.5 GB, process GPU memory peak 82.2 GiB (cap 90), cgroup peak 56.2 GiB (loading). GPU max 66 C. No warnings, no guard action. Alert restarted for new lines only.

### 15 Dec 2026, 11:41 (PC C): 30B training day 5 resumed (user's go)
- `git pull` brought PC A's Gemma E2 run files only; nothing changes PC C's plan.
- **Checks (11:40):** CUDA free 114.0 GiB of 121.7, MemAvailable 115 GB (buff/cache 2 GB); mem guard running (pid 41293), temp guard service active (GPU 36 C); GPU: only gnome-remote-desktop-daemon (176 MiB); nothing on :1234/:8000, no other train.py; no STOP file; `checkpoint-493` + `checkpoint-398` present.
- **Run (11:41:37):** same command as 9/13/14 Dec under scope `qwen30b-train-15dec` (MemoryMax=64G, MemorySwapMax=0, `--gpu-cap-gib 90 --answer-only-logits`), detached, **PID 95965** (from the scope's cgroup.procs), log `eval/runs/logs/train-30b-15dec.log` ("free now 113.8"). Resumes from checkpoint-493.
- Watchers: memwatch (pid 96370, `memwatch-30b-15dec.log`), train-monitor (96371, `train-monitor-30b-15dec.log`), STOP timer 16:25 (96372, `train-30b-15dec-stop.log`), background alert (MemAvailable < 19 GB, process GPU >= 89.5 GiB, errors, guard actions, eval_loss, process end).
- Late start (11:41), so expected today: about step 610-620, dev evaluations at 500 and 600.

### 14 Dec 2026, 16:19 (PC C): 30B training day 4 stopped cleanly at step 493/796 (user's request)
- STOP file by hand 16:18:19; `train.py` "16:19:28 stopped at step 493: checkpoint saved". **`checkpoint-493` complete** (checkpoint-398, epoch-1 end, kept). 61.9 % done.
- Day 4: steps 380 -> 493 (113 steps) 12:10-16:19, ~127 s/step, one 524 s evaluation. Dev loss 0.2996 at 400 (series 0.3213 / 0.3086 / 0.3033 / 0.2996). Training loss day-4 average 0.243.
- Memory: lowest MemAvailable 21.9 GB, process GPU peak 88.7 GiB (cap 90); mem guard no action; my alert (< 22 GB) fired once at 21 GB (12:4x), later set to 19 GB. GPU max 67 C, no warnings.
- Watchers (train-monitor, stop timer, alert) stopped by PID; STOP file removed; GPU free (only gnome-remote-desktop-daemon 176 MiB).
- **Left: 303 steps ~= 10.7 h + evaluations (500, 600, 700, final) ~= 11.3 h ~= 1.8 day sessions** (15 and part of 16 Dec). Start prompt for 15 Dec written (`planning/TOMORROWS_PROMPT_PC_C.txt`).

### 14 Dec 2026, 13:03 (PC C): 30B training day 4 resumed; step-400 dev evaluation
- Resumed 12:10 from `checkpoint-380` (user's go; same command as 9/13 Dec, scope `qwen30b-train-14dec`, PID 86963, GPU cap 90 GiB, `--answer-only-logits`). Page cache could not be dropped (sudo asks for a password); cache was only 1 GB, CUDA free 114 GiB. Guards: mem guard + temp guard running, memwatch, train-monitor, stop timer 16:25, alert (MemAvailable < 19 GB or process GPU >= 89 GiB). Training steps began 12:12:24.
- **Dev loss 0.2996 at step 400** (0.3033 at 300; evaluation 523.6 s; epoch 1.005). Training loss ~0.25-0.27.
- Memory (`train-monitor-30b-14dec.log`): lowest MemAvailable 21.9 GB (before the evaluation), process GPU peak 88.7 GiB (cap 90); mem guard no action (level 1 at 85 % used). GPU max 66 C.
- Plan: stop 16:25; expect ~step 490 today; step-500 evaluation probably tomorrow.

### 13 Dec 2026, 16:23 (PC C): 30B training day 3 stopped cleanly at step 380/796 (user's request)
- STOP file written by hand 16:20:58 (user: "stop for today"); `train.py` "16:23:41 stopped at step 380: checkpoint saved". **`checkpoint-380` complete** (checkpoint-360 rotated out). 47.7 % done.
- Day 3: steps 256 → 380 (124 steps) in 4 h 23 min including loading and one 523 s evaluation, ≈ 127 s/step. Training loss ~0.24–0.33 (run average since resume 0.259). **Dev loss 0.3033 at step 300** (no evaluation at 400 today).
- Memory (`train-monitor-30b-13dec.log`): **lowest MemAvailable 21.4 GB at 14:46 (step ~330, not during an evaluation)**; at the same time **process GPU memory peak 88.8 GiB** (cap 90; 9 Dec peak 86.2). Likely a batch of long examples. Mem guard: no action (only its 11:46 start line); its level 1 is 85 % used (~18 GB available): ~3 GB headroom at the worst point. Watch in the next sessions. cgroup peak 52.3 GiB (loading). GPU max 72 °C, temp guard no throttling. 0 warnings (apart from the known FutureWarning).
- Watchers stopped by PID after the end. GPU free (only gnome-remote-desktop-daemon 176 MiB).
- **Left: 416 steps ≈ 15 h + 4 evaluations (400, 500, 600, 700, ~9 min each) ≈ 15.6 h ≈ 2.5 day sessions.** Epoch 1 ends at step 398 (its checkpoint is kept).

### 13 Dec 2026, 13:37 (PC C): step-300 dev evaluation
- **Dev loss 0.3033 at step 300** (0.3213 at 100, 0.3086 at 200; `train_log.jsonl`), evaluation 523 s. Training loss ~0.25–0.33. First steps today ~130 s/step (257–260 by 12:09).
- Memory (`train-monitor-30b-13dec.log`): lowest MemAvailable **30.2 GB** during this first evaluation after loading (9 Dec: 24.5 GB); process GPU memory 80.2 GiB (cap 90); cgroup peak 52.3 GiB (loading); GPU max 72 °C. No warnings, no guard action.

### 13 Dec 2026, ~12:2x (PC C): Claude Code model split (local setting only, user's request)
- `.claude/settings.local.json` (new, PC C only, not in git; listed in `.git/info/exclude`): model `sonnet`, advisor `opus`, subagents `haiku` (`CLAUDE_CODE_SUBAGENT_MODEL`). Takes effect after a Claude Code restart. Tooling only: no effect on the benchmark or the training (30B run PID 85909 keeps running; nothing started or stopped).

### 13 Dec 2026, 11:58 (PC C): 30B training day 3 resumed (user's go)
- PC C was not used 10–12 Dec. Pulled PC A's 10 Dec commit `15cd46f` (bge-m3 fine-tuned, index `chroma_db_ft`, work split: PC C only the 30B). Nothing in it changes PC C's plan.
- **Checks (11:56):** mem guard RUNNING, temp guard service enabled/active (GPU 38 °C); only `gnome-remote-desktop-daemon` (176 MiB) on the GPU; no LM Studio/llmster/retrieval server/other train.py; no STOP file; `checkpoint-256` present; MemAvailable 115 GB, CUDA free 109.2 GiB of 121.7 (buff/cache 6 GB; drop_caches not possible without the sudo password; `train.py` drops the weight-file cache itself after loading).
- First launch attempt was blocked by Claude Code's auto-mode check (no explicit training go yet); the user then said "go, start the training".
- **Run (11:58:04):** same command as 9 Dec under scope `qwen30b-train-13dec` (MemoryMax=64G, MemorySwapMax=0, `--gpu-cap-gib 90 --answer-only-logits`), detached (setsid nohup), **PID 85909** (from the scope's cgroup.procs), log `eval/runs/logs/train-30b-13dec.log` ("free now 108.9"). Resumes from checkpoint-256.
- Watchers: `memwatch-30b-13dec.log`, `train-monitor-30b-13dec.log`, STOP timer 16:25 (`train-30b-13dec-stop.log`), background alert.

### 9 Dec 2026, 16:16 (PC C): 30B training day 2 stopped cleanly at step 256/796 (early stop, user's request)
- **Stop:** user asked at ~16:14 for a clean stop for today; STOP file written by hand at 16:14:55 (noted in `train-30b-9dec-stop.log`); train.py: "**16:16:26 stopped at step 256: checkpoint saved; run the same command to continue**". `checkpoints/checkpoint-256` complete (adapter, optimizer, scheduler, rng, `trainer_state.json` global_step 256; 154 MB); STOP file removed by train.py. memwatch and monitor ended by themselves (memwatch: 114 GB available after); the 16:25 timer was ended by hand (not needed). 0 training GPU processes after (only gnome-remote-desktop-daemon).
- **Day 2 (10:10-16:16):** steps 94 -> **256** (162 steps; **32.2 %**, epoch 0.644), resumed from checkpoint-94 at 10:12:02. Speed ~120-140 s/step, average **~128 s/step** without the 2 dev evaluations (a bit slower than day 1's ~118).
- **Dev loss:** **0.3213 (step 100)** -> **0.3086 (step 200)**; each evaluation 521-523 s (~8.7 min). Training loss (5-step rows) 0.281 (95), 0.236 (100), 0.292 (120), 0.240 (175), 0.265 (200), 0.226 (250), 0.273 (255); summary `train_loss 0.2636` = average over today's steps.
- **System:** lowest MemAvailable **24.5 GB**, only during the step-100 evaluation right after loading; otherwise steady **~39-40 GB** all day, including the step-200 evaluation and every checkpoint save (step 120 checked: no dip). Training process GPU memory 71.2 GiB while training, **peak 86.2 GiB** (step-100 evaluation). Cgroup peak 56.0 GiB (loading), ~4.6 GiB during the steps. GPU max **73 C**, **0 WARN lines**, no memwatch LOW/CRITICAL, no mem-guard LEVEL line, 90 GiB cap not reached. So yesterday's dip (after the step-20 save) and today's (first evaluation) both look like PyTorch's GPU cache growing once early in a session, not a trend.
- **Left:** 540 steps x ~128 s ≈ 19.2 h + 5 dev evaluations (300-700) x ~9 min + ~2 min loading per session ≈ **20 h ≈ 3 day sessions (10, 11, 12 Dec)**. Epoch 1 ends at step 398 (10 Dec; adapter kept).
- Note: an attempt to end the 16:25 timer with `pkill -f` also killed Claude's own shell command (exit 144), as the start prompt warns; the timer was ended all the same; no effect on training (already stopped).

### 9 Dec 2026, 10:10 (PC C): 30B training day 2 resumed (user's go)
- **Checks (10:0x):** `git pull` up to date (7ea355d); CUDA free **113.8 GiB** (page cache ~1 GB), MemAvailable 115 GB; mem guard RUNNING (pid 50624), temp guard service active; GPU: only gnome-remote-desktop-daemon (176 MiB); nothing on :1234/:8000, no other train.py; `checkpoint-94` present, no STOP file.
- **Run (10:10:04):** same command as 8 Dec under scope `qwen30b-train-9dec` (MemoryMax=64G, MemorySwapMax=0, `--gpu-cap-gib 90 --answer-only-logits`), detached (setsid nohup), **PID 86533** (from the scope's cgroup.procs), log `train-30b-9dec.log`; resumes from checkpoint-94 by itself.
- **Watchers:** `memwatch-30b-9dec.log`, `train-monitor-30b-9dec.log` (now with the process's GPU memory + peak), STOP timer 16:25 (`train-30b-9dec-stop.log`), background alert (Claude) on Traceback / Error / STOPPED / nan / "stopped at step", monitor WARN, memwatch/mem-guard actions, eval_loss lines and the process end.

### 8 Dec 2026, ~16:4x (PC C): monitor now logs the training process's GPU memory (user's OK)
- `finetune/out/qwen3-30b-a3b-ft-watchers/train-monitor.sh` (watcher only; training untouched): each 60 s line adds `proc GPU <x> GiB (peak <y>)` = the training PID's `used_memory` from `nvidia-smi --query-compute-apps`; the END line adds the peak. Tested on the running gnome-remote-desktop-daemon (176 MiB → "proc GPU 0.2 GiB"). Start prompt for 9 Dec updated (watch it around the checkpoint saves).

### 8 Dec 2026, ~16:5x (PC C): PC A's commit pulled; when the MemAvailable dip happened (PC A's watch point)
- Pulled 06d1f9c (PC A): Gemma at 762/798; NEXT_STEPS "State at 8 Dec 16:40"; user decision: one shared `train.py`, model differences only via config / opt-in flags; PC A reviewed PC C's day 1 and start prompt (fine) and asked PC C to find when the 22.9 GB dip happened.
- **From `train-monitor-30b-8dec.log`:** MemAvailable was 28.3–28.4 GB until 13:47:38, then **22.9 GB from 13:48:39 to 13:56:39 (~8 min, steps ~20–24)**, then 44.3 GB at 13:57:39, 42.3 until ~14:05, and **~35 GB from ~14:15 to the end** (34.7 at 16:18). So the dip was **after the first checkpoint save (step 20, 13:48:19), not at step 80** (my guess this afternoon was wrong). The process RSS stayed the same (python 3.7 GB, data workers 2.0 GB each, `memwatch-30b-8dec.log`), so the ~5.4 GB extra was most likely GPU memory (PyTorch's cache growing for a few long steps right after the save), released at 13:57; not proven, because the monitor does not log the process's GPU memory. Later checkpoint saves (40, 60, 80) caused no dip.
- Margin: 22.9 GB available ≈ 81 % used; mem guard level 1 (STOP file, clean stop + checkpoint) at 85 % ≈ 18 GB available. Possible small improvement for 9 Dec (ask the user first): log the training process's GPU memory in the monitor, to see the next dip's cause.

### 8 Dec 2026, 16:26 (PC C): 30B training day 1 stopped cleanly at step 94/796
- **Stop:** timer wrote `finetune/out/qwen3-30b-a3b-ft/STOP` at 16:25:00 (`train-30b-8dec-stop.log`); train.py: "**16:26:34 stopped at step 94: checkpoint saved; run the same command to continue**" (`train-30b-8dec.log`). `checkpoints/checkpoint-94` complete (adapter, optimizer, scheduler, rng, `trainer_state.json` global_step 94; 154 MB; checkpoint-80 replaced as designed); STOP file removed by train.py. memwatch, monitor, timer and alert ended by themselves; 0 training GPU processes after; MemAvailable 114–120 GB. **No retry was needed** (no unplanned stop all afternoon).
- **Day 1 (13:06–16:26, 3 h 20 min training):** **94 steps = 11.8 %** (epoch 0.237), **~118 s/step** on average (progress bar). Training loss 0.402 (step 5) → 0.295 (75) → 0.280 (80) → 0.262 (85) → 0.318 (90; single 5-step rows vary with the examples); summary `train_loss 0.3084` = average over today's steps. No dev evaluation yet (first at step 100).
- **System:** lowest MemAvailable **22.9 GB** (steady ~28–35 GB; the dip, ~5 GB below the morning level, possibly the checkpoint save at step 80: not checked), training cgroup peak **55.7 GiB** (loading; ~4.4 GiB during the steps), GPU max **71 °C** (temp guard: no step-down), **0 WARN lines**, no memwatch/mem-guard action, 90 GiB GPU cap not reached.
- **Left:** 702 steps ≈ 23 h at ~118 s/step + 7 dev evaluations (~9 min each) + ~2 min loading per session ≈ **24 h ≈ 3.5 day sessions** (9, 10, 11 Dec full + part of 12 Dec). Epoch 1 ends at step 398 (adapter kept).
- Watcher scripts copied from Claude's session scratchpad to `finetune/out/qwen3-30b-a3b-ft-watchers/` (`train-monitor.sh`, `stop-at-1625.sh`; gitignored), so tomorrow's session can reuse them.

### 8 Dec 2026, ~13:35 (PC C): user away; standing instruction for today
- Training keeps running. **User instruction:** if it stops before 16:25 for another reason (GPU cap, a guard), Claude retries **once** with the same command (resume from the last complete checkpoint, watchers and 16:25 STOP timer restarted); if the retry also stops, wait for the user. The 16:25 STOP itself is the planned end of the day, not a reason to retry.

### 8 Dec 2026, 13:27 (PC C): 30B training: first 10 steps, real speed and new estimate
- `train-30b-8dec.log`: loading 13:04:32–13:06:33 (cache drop: CUDA free 1.2 → 51.8 GiB), training from 13:06:33. `train_log.jsonl`: step 5 loss **0.402** (grad_norm 0.45, 13:17:15), step 10 loss **0.371** (grad_norm 0.48, 13:27:27). Progress bar: 10/796 in 20:53.
- **Real speed: ~122 s/step** (steps 5→10: 612 s / 5; average incl. first step 125 s), vs 387 s/step on the longest examples in the memory test (ratio 0.32; Gemma ~0.375).
- **System:** MemAvailable steady **28.4 GB**, cgroup 4.1 GiB (peak 55.7 during loading), GPU 62–66 °C at 93 %, 2372 MHz; no WARN, no guard action.
- **New estimate:** 796 × ~122 s ≈ **27 h** + 7 dev evaluations × ~9 min ≈ 1 h + ~2 min loading per session ≈ **28 h**. Today (13:06–16:25) ≈ 95–97 steps (the first dev evaluation, at step 100, falls in the next session). Then ~700 steps ≈ 24–25 h ≈ **3.5–4 more day sessions** (~6.8 h each from 09:30): end expected on **12 Dec** (9, 10, 11 full + part of 12 Dec), if every day is a full session. (Before: ~33 h, 5 sessions.)
- New background alert (Claude) until the process ends: WARN / Traceback / Error / STOPPED / nan / "stopped at step", guard actions.

### 8 Dec 2026, 13:04 (PC C): full 30B training started (day 1) (user's go)
- **User go** with the proposed command; PC A checked the answer lengths: the longest answer outside the memory test (5,452 tokens) adds only ~0.6 GB, within the headroom.
- **Checks (13:04):** `git pull` up to date; CUDA free **113.7 GiB** (page cache 1.7 GB: dropped), MemAvailable 120.6 GB; mem guard RUNNING, temp guard active; GPU: only gnome-remote-desktop-daemon (176 MiB); no LM Studio/retrieval (:1234/:8000), no other train.py. `finetune/out/qwen3-30b-a3b-ft/checkpoints/` empty (fresh start); memory test 3's `train_log.jsonl` moved (not deleted) to `train_log-memtest3-8dec.jsonl`.
- **Run (13:04:32):** `systemd-run --user --scope --unit=qwen30b-train-8dec -p MemoryMax=64G -p MemorySwapMax=0 finetune/.venv/bin/python finetune/train.py --config finetune/configs/qwen3-30b.json --gpu-cap-gib 90 --answer-only-logits`, **PID 443510**, log `train-30b-8dec.log` ("free now 113.5"). 796 steps (2 epochs × 398), checkpoint every 20 steps, dev evaluation every 100.
- **Watchers:** `finetune/memwatch.sh` (`memwatch-30b-8dec.log`); monitor every 60 s (`train-monitor-30b-8dec.log`: step/loss, MemAvailable + lowest, cgroup current/peak, GPU temp/util/clock; WARN lines for < 20 GB available, GPU ≥ 80 °C, loss NaN/inf or > 2× the first loss); **STOP timer** writes `finetune/out/qwen3-30b-a3b-ft/STOP` at 16:25 if PID 443510 still runs (`train-30b-8dec-stop.log`); background alert (Claude) on WARN / Traceback / Error / STOPPED / nan lines, guard actions, or the process ending. mem guard + temp guard running. (Monitor and timer scripts in Claude's session scratchpad, PID-based; no pkill.)

### 8 Dec 2026, 12:50 (PC C): 30B memory test 3 PASSED (options 1 + 2)
- `train-30b-smoke-8dec-c.log`: "**memory test done: 5 steps, peak GPU memory 68.4 GiB (reserved 84.5, cap 90.0), 41.1 min; no adapter written**". Cache drop after loading: CUDA free 1.1 → 52.1 GiB. **387 s/step** on the 80 longest examples (16,364 … 13,598 tokens), 5 steps = 32.3 min; then one dev evaluation (283 examples) **526 s (8.8 min)**, eval_loss 0.5394; train_loss 0.2718 (5 steps on the longest examples only: not a quality figure).
- **System:** lowest MemAvailable **26.3 GB** (of 121.7 GiB MemTotal; used ≈ 78 %, mem guard STOP at 85 %), training cgroup peak **55.3 GiB** (during loading; 2.7–3.2 GiB during the steps; data workers 2.3 GB each at the end), GPU max **74 °C** (1-min average max 68 °C; temp guard ceiling stayed 2400 MHz: no step-down), no LEVEL/LOW/CRITICAL lines; after the end 115 GB available, 0 training GPU processes.
- **Proposed for the full run (user decides):** same command without `--max-steps`: `systemd-run --user --scope --unit=qwen30b-train-<date> -p MemoryMax=64G -p MemorySwapMax=0 finetune/.venv/bin/python finetune/train.py --config finetune/configs/qwen3-30b.json --gpu-cap-gib 90 --answer-only-logits`, plus memwatch, monitor, STOP at 16:25. Caps: **GPU 90 GiB** (the memory test already had the longest examples: peak reserved 84.5, so ~5.5 GiB headroom; worst case at the cap ≈ 83 % used, still below the mem guard's 85 %); **MemoryMax 64G** (peak 55.3 GiB, while loading). 
- **Time estimate (rough):** 6,358 examples / 16 = 398 steps per epoch × 2 = **796 steps**. On PC A, Gemma's full-run average (~75 s/step) was ~0.375 × its memory-test speed (~200 s/step on the longest examples); the same ratio gives the 30B **~145 s/step** → 796 × 145 s ≈ 32 h, + 7 dev evaluations × ~9 min ≈ 1 h, + ~3 min loading per session → **~33 h ≈ 5 day sessions** (~6.5–7 h each); realistic range 28–40 h (5–6 sessions). The first full session will give the real s/step. (7 Dec estimate before any measurement: 45–65 h.)

### 8 Dec 2026, 12:07 (PC C): option 2 (user decision): logits only at answer positions; tested identical; memory test 3 started
- **User:** pull, then option 2. `git pull`: already up to date.
- **`finetune/train.py`:** new `answer_only_loss()` + flag **`--answer-only-logits`** (off by default, so PC A's Gemma run with the same file keeps the old path exactly; recorded in `run.json` as `answer_only_logits`). With the flag, a Trainer subclass computes the loss with `model(..., logits_to_keep=<positions whose next-token label ≠ −100>)` and the same cross-entropy as transformers' `ForCausalLMLoss` (fp32 upcast, `sum / num_items_in_batch` or mean); gradient-accumulation scaling left to the Trainer as in the default path (`loss_is_scaled_for_ga` None). The 30B has `output_router_logits: false` (`config.json`), so its loss is the cross-entropy only (no router aux loss to keep). Config file unchanged (env_check hash unchanged).
- **Equivalence test** (tiny random Qwen3-MoE, 3 layers, 8 experts, LoRA r=16 on q/k/v/o, 50 tokens with the first 30 masked, CUDA): loss default = answer-only **exactly** (diff 0) in fp32 and bf16, with and without `num_items_in_batch`; max LoRA-gradient difference **0 in bf16** (the training dtype), ≤ 1.3e-8 in fp32 (gradients ~1e-2; rounding only).
- **Memory test 3 (12:07:25):** as test 2 plus `--answer-only-logits` (scope `qwen30b-smoke-8dec-c`, MemoryMax=64G, MemorySwapMax=0, `--gpu-cap-gib 90`), **PID 330801**, log `train-30b-smoke-8dec-c.log`; memwatch `memwatch-30b-smoke-8dec-c.log`, monitor `smoke-monitor-30b-8dec-c.log`. Checks just before: mem guard RUNNING, temp guard active, CUDA free 113.0 GiB, only gnome-remote-desktop-daemon on the GPU, nothing on :1234/:8000.

### 8 Dec 2026, ~11:5x (PC C): what stopped the two 30B memory tests; open options (decision pending)
- **Test 2 (11:44) was stopped by the hard GPU cap in `train.py`** (`--gpu-cap-gib 90` → `torch.cuda.set_per_process_memory_fraction`), not by a guard: PyTorch had 88.0 GiB reserved and asked for 8.88 GiB more (≈ 97 GiB > 90) while 21.2 GiB was still physically free. train.py caught the `torch.OutOfMemoryError`, logged "STOPPED: GPU memory cap 90.0 GiB reached at step 0" and exited cleanly. **mem guard:** no LEVEL line in `mem-guard-spark-2aaa-08Dec.log` (use stayed ~80 %, below its 85 % STOP level). **memwatch:** no LOW/CRITICAL line (lowest 23.4 GB available; it acts below 8 GB).
- **Test 1 (11:33) was stopped by physical memory**, not by the cap: only 1.0 GiB was free (mostly the page cache of the weight files, see option 1), so CUDA refused before the cap was reached; train.py caught the error the same way. No guard acted either.
- **Options (user decides; nothing started):**
  1. *Drop the weight-file page cache after loading*: **done and kept** in `train.py` (test 2: CUDA free 0.7 → 51.8 GiB after loading). Necessary but not enough.
  2. *Loss only on the answer tokens* (compute the vocabulary logits only where labels ≠ −100; the prompt is already masked, so loss and gradients are identical): removes the 8.88 GiB fp32 logits spike (~15,700 tokens × 151,936 vocabulary × 4 bytes) and its bf16 copy/gradient. Code change in `train.py`; Gemma was trained with the current code → document as "identical math". **Claude's recommendation.** Then memory test 3 with the same 90 GiB cap.
  3. *4-bit (QLoRA) base for the 30B*, like the 80B: fits for certain (weights ~57 → ~17 GiB), but a recipe difference vs Gemma (bf16 LoRA) → threat to validity; team decision.
  4. *Raise the cap*: no: the step needs ≥ 97 GiB, and above ~94 GiB of GPU use the mem guard (85 % STOP / 92 % SIGTERM) would stop the run anyway; lowering the guard levels would weaken the protection of the PC.
  5. *Shorter max_len / dropping the longest examples*: not recommended: changes the training data compared with Gemma.

### 8 Dec 2026, 11:44 (PC C): memory test 2: option 1 worked as intended, but the step still needs more than the 90 GiB cap
- `train-30b-smoke-8dec-b.log`: data train 6,358 (12 > 16,384 tokens dropped, as on PC A), dev 283; memory test on the 80 longest examples (16,364 … 13,598 tokens). **Cache drop (11:42:40): CUDA free 0.7 → 51.8 GiB** right after loading (MemAvailable 53.5 GB both times). Then **11:44:34 STOPPED at step 0**, again "Tried to allocate 8.88 GiB", but now **21.2 GiB physically free**: this time the 90 GiB cap refused it. **OOM detail: allocated now 69.0 GiB, peak allocated 86.1, reserved now 88.0, peak reserved 88.0.** So the first step needs at least ~97 GiB (88 + 8.88), and possibly more later in the step (backward).
- System: lowest MemAvailable **23.4 GB**, cgroup peak 54.9 GiB (loading) and only **2.9 GiB** during the step (was 24.3 in test 1: the page cache is gone), GPU max 58 °C; no guard needed to act; afterwards 115 GB available, 0 training GPU processes.
- **Why a higher cap is not a way out:** the mem guard writes STOP at 85 % used (≈ 103 GB of 121.7) and SIGTERMs every GPU process at 92 %. With ~6 GB OS + ~3 GB cgroup, a GPU use above ~94 GiB would trigger the guard; the step needs ≥ 97 GiB. Next step (option 2, 4-bit, or other) is the user's decision.

### 8 Dec 2026, 11:40 (PC C): option 1 only (user decision): weight files dropped from the page cache after loading; memory test 2 started
- **User decision:** try only option 1 (free the weight-file page cache after loading); if it does not work, decide later. Loss computation, recipe, data and config unchanged.
- **`finetune/train.py` (training math unchanged):** new `drop_weight_cache(base)`, called right after `load_model()`: `os.posix_fadvise(..., POSIX_FADV_DONTNEED)` on every `*.safetensors` of the base model (no sudo), logs MemAvailable and CUDA free before/after. Plus diagnostics only: on an OOM, a line "OOM detail" with PyTorch allocated/reserved (now/peak) and CUDA free. `py_compile` OK.
- **Check with nothing running (11:40:34):** dropping the 16 shards moved CUDA free **91.9 → 112.9 GiB** (MemAvailable 114.6 → 114.5 GB): ~21 GiB of cached weight files counted as "not free" for the GPU although Linux counts them as available. Supports the reading of the first test.
- **Memory test 2 (11:40:44):** same command as test 1 in scope `qwen30b-smoke-8dec-b` (MemoryMax=64G, MemorySwapMax=0, `--gpu-cap-gib 90`), **PID 252362**, log `train-30b-smoke-8dec-b.log` ("free now 112.9"); memwatch (`memwatch-30b-smoke-8dec-b.log`), monitor (`smoke-monitor-30b-8dec-b.log`); guards checked again just before (mem guard RUNNING, temp guard active, only gnome-remote-desktop-daemon on the GPU, nothing on :1234/:8000).

### 8 Dec 2026, 11:33 (PC C): 30B memory test FAILED in step 1 (out of GPU memory); PC fine; nothing changed yet
- `train-30b-smoke-8dec.log`: weights loaded 11:30–11:31 (531 tensors, 66 s, pread), "LoRA: 192 modules, 13.4 M", then **11:33:08 STOPPED: GPU memory cap 90.0 GiB reached at step 0** ("CUDA out of memory. Tried to allocate **8.88 GiB**. GPU 0 has a total capacity of 121.69 GiB of which **1.02 GiB is free**"; train.py cuts the message at 200 characters, so PyTorch's allocated/reserved figures are not in the log). Exit clean; no adapter, nothing to resume (memory test).
- **System:** lowest MemAvailable **23.6 GB** (during the step), cgroup peak **55.5 GiB** (during loading; 24.3 GiB during the step, cap 64G), GPU max **58 °C**; memwatch/mem guard did not need to act (no LEVEL/LOW lines); after the end 115 GB available, 0 training GPU processes. No s/step figure (no step finished).
- **Reading (not yet tested):** (1) 8.88 GiB = fp32 logits for ~15,700 tokens × 151,936 vocabulary (4 bytes each): the loss over the whole longest sequence; (2) GPU "1.02 GiB free" while MemAvailable was 23.6 GB: ~24 GiB in the training cgroup during the step, but the python process itself only 2.6 GB RSS + 2 × 1.4 GB data workers, so most of it is likely page cache from reading the 57 GB weights, which the GPU allocator does not count as free. bf16 weights alone ≈ 57 GiB. Raising the 90 GiB cap cannot help (physical memory was full).
- Options put to the user (no code or config changed; waiting for the decision): see the report of 8 Dec ~11:4x.

### 8 Dec 2026, 11:29 (PC C): 30B memory test started (user's go, after the user dropped the page cache)
- **Checks before (11:2x):** mem guard RUNNING, temp guard service active; `torch.cuda.mem_get_info()` **113.5 GiB free** of 121.7; MemAvailable 120 GB; LM Studio/llmster and the retrieval server not running (nothing on :1234/:8000). **GPU processes: 1, `gnome-remote-desktop-daemon` (176 MiB)**: the desktop's own remote-access service, left running (stopping it could cut a remote session); otherwise 0.
- `train.py --config finetune/configs/qwen3-30b.json --inspect` (`train-30b-inspect-8dec.log`, 4 s): Qwen3MoeForCausalLM 30.53 B parameters; LoRA r=16 on q/k/v/o_proj of all 48 layers = 192 targets, **13.4 M** LoRA parameters; lm_head not adapted.
- **First attempt 11:28 failed before loading the model:** `finetune/work/sft-train.jsonl` missing; PC C had only the `.gz` copies from 7 Dec (log kept: `train-30b-smoke-8dec-nodata.log`). Fixed: `gunzip -k` both; sha256 of `sft-train.jsonl.gz` `24bda4d3…5be61` and `sft-dev.jsonl.gz` `b042856d…8c28e5d` = `finetune/transfer-sha256.txt`; unpacked `sft-train.jsonl` `82c714ca…e312` (6,370 lines) and `sft-dev.jsonl` `e544785e…2bba` (283) = `finetune/work/sft-stats.json` (= PC A, log 1 Dec).
- **Run (11:29:19):** `systemd-run --user --scope --unit=qwen30b-smoke-8dec -p MemoryMax=64G -p MemorySwapMax=0 finetune/.venv/bin/python finetune/train.py --config finetune/configs/qwen3-30b.json --max-steps 5 --gpu-cap-gib 90`, **PID 237778**, log `train-30b-smoke-8dec.log` ("GPU memory cap 90.0 GiB (total 121.7, free now 113.1)"); 5 steps on the 80 longest examples, no adapter written. Watchers: `finetune/memwatch.sh` (`memwatch-30b-smoke-8dec.log`), monitor every 30 s: MemAvailable + lowest, cgroup current/peak, GPU temp/util/clock (`smoke-monitor-30b-8dec.log`); mem guard sees the PID. (Watcher start needed two retries: first PID lookup missed the process; the first monitor could not resolve the cgroup path from a detached shell; fixed by passing the path. No effect on the run.)

### 8 Dec 2026, ~10:5x (PC C): env_check with the 30B: SAME
- `finetune/.venv/bin/python finetune/env_check.py --compare finetune/env-reference.json` (user's go) → **"SAME: software, base models and configs match the reference"**. Model `Qwen3-30B-A3B-Instruct-2507`: fingerprint `7c7146dc168814d7`, 27 files; packages as on 7 Dec (torch 2.14.1+cu130, transformers 5.23.0, peft 0.22.0, ...), freeze `8e60c3bea2b13f86`, CUDA 13.0 available; configs gemma/qwen3-30b/qwen3-next-80b match. Notes only for Gemma and 80B ("not downloaded here", expected: PC C trains only the 30B).
- What the fingerprint covers (`env_check.py` lines 6–8, 46–49): the hf download metadata (commit + etag = published sha256 per file), so it proves the same pinned files as PC A; it does not re-hash the 57 GB on disk (run took 9 s). A full local sha256 pass is optional.

### 8 Dec 2026, ~10:4x (PC C): 16:25 stopper cancelled (user's OK)
- Download already finished at 10:35, so the stopper was no longer needed (and its target PID could be reused). Killed the stopper shell and both leftover `sleep` timers (also the one from the first stopper version, replaced at 09:51). No stopper or timer left. env_check `--compare` still waits for the user's go.

### 8 Dec 2026, 10:35 (PC C): 30B base weights download finished
- `hf download` exited cleanly at **10:35:46** (~46 min in total, so the average was slower than the 98 MB/s measured at the start); `finetune/models/Qwen3-30B-A3B-Instruct-2507` = **57 GB**, all 16 `model-000NN-of-00016.safetensors` + index, config, tokenizer files; **0** `.incomplete` files left. Not checked yet: env_check `--compare` (waits for the user's go). The 16:25 stopper is still armed (waits for the user's OK to cancel).

### 8 Dec 2026, ~09:55 (PC C): 30B base weights download started; much faster than planned
- 09:50: started the pinned download (`finetune/.venv/bin/hf download Qwen/Qwen3-30B-A3B-Instruct-2507 --revision 0d7cf23991f47feeb3a57ecb4c9cee8ea4a17bfe --local-dir models/Qwen3-30B-A3B-Instruct-2507 --exclude "*.gguf"`, detached, log `eval/runs/logs/dl-30b-08Dec.log`); disk 3.4 TB free. A stopper (kills the hf PID at 16:25) runs in case it is not finished by then.
- Measured speed **~98 MB/s** (Wi-Fi rx ~26 MB/s in the first minute, then file growth 98 MB/s), not the ~1.5 MB/s assumed on 7 Dec: ~57 GB should finish by ~10:05 instead of in two day sessions. User away until ~11:20; next step (env_check) only after the user's go.

### 8 Dec 2026, 09:48 (PC C): guards checked after boot: both active
- Boot ~09:42. **mem guard** RUNNING (pid 50728, started 09:43:19 by crontab `@reboot`; STOP/TERM/KILL 85/92/96 %, 5 s, `dry=0`); now 4 % used, 115 GB available. **temp guard** systemd service `ainsutro-temp-guard.service` enabled / active (pid 2719; HIGH 74 / LOW 70 °C); GPU 33–35 °C, ceiling 2400 MHz. Both log every minute (`eval/runs/logs/mem-guard-spark-2aaa-08Dec.log`). Nothing changed.

### 7 Dec 2026, ~16:20 (PC C): PC C hours = PC A hours; download in day sessions
- User: PC C, like PC A, is available only **09:30–16:30 every day, never overnight**. So the 30B download (~57 GB, ~10–11 h) also runs in day sessions: start 8 Dec morning, stop ~16:25, resume 9 Dec with the same command (finished files are skipped). Expected end ~13:00 on 9 Dec, then env_check. The 30B memory/speed test moves to 9 Dec afternoon at the earliest, more likely 10 Dec (after the user's go). `planning/TOMORROWS_PROMPT_PC_C.txt` updated.

### 7 Dec 2026, ~16:10 (PC C): decision: download the 30B base weights on PC C (8 Dec morning); stopped for the day
- **User decision:** the LAN copy is not possible (ping test above), so PC C downloads the 30B base weights itself, first thing on 8 Dec. No other transfer route.
- How: the same pinned download as `finetune/download_bases.sh 30b` (`Qwen/Qwen3-30B-A3B-Instruct-2507` at revision `0d7cf23991f47feeb3a57ecb4c9cee8ea4a17bfe`, `--exclude "*.gguf"`, into `finetune/models/Qwen3-30B-A3B-Instruct-2507`). The script itself calls `retrieval/.venv/bin/hf`, which PC C doesn't have yet, so tomorrow the same command runs with `finetune/.venv/bin/hf`. ~57 GB at ~1.5 MB/s ≈ **10–11 h** (resumable: rerun the command). Check afterwards: `env_check.py --compare` must print SAME **including** the 30B model fingerprint (commit + sha256 etags of every file, compared with PC A's reference).
- Consequence: the 30B memory/speed test moves from 8 Dec to 9 Dec at the earliest (after the download and env_check), and only after the user's go.
- Start prompt for 8 Dec: `planning/TOMORROWS_PROMPT_PC_C.txt`.

### 7 Dec 2026, ~16:00 (PC C): LAN test to PC A failed
- PC C: `10.29.215.206` on Wi-Fi `wlP9s9` (route to PC A via gateway `10.128.128.128`). `ping -c 5 172.16.38.121`: 5/5 lost with errors; TCP to port 22: "No route to host". The two PCs are on different networks (Wi-Fi vs PC A's wired subnet); the Wi-Fi side refuses traffic to it.
- Not checked yet: PC A's current address (`hostname -I` on PC A). Options: Ethernet for PC C on PC A's network, a direct cable between the two Sparks, Tailscale on both (`benchmark/SECOND_PC.md`), or `finetune/download_bases.sh 30b` (57 GB at ~1.5 MB/s ≈ 10–11 h) + sha256 against PC A.

### 7 Dec 2026, 15:52 (PC C): fine-tuning venv ready; env_check SAME (after pinning 9 drifted packages)
- `bash finetune/setup_env.sh`: exit 0. torch 2.14.1+cu130, CUDA available, GPU "NVIDIA GB10"; transformers 5.23.0, peft 0.22.0, accelerate 1.16.0, bitsandbytes 0.50.2.
- First `env_check.py --compare finetune/env-reference.json`: **DIFFERENT**. Configs (3/3) and the pinned key packages matched. 9 packages that `finetune/requirements.txt` leaves unpinned had moved to newer releases since PC A's install (29 Nov): fla-core / flash-linear-attention 0.6.1 (ref 0.6.0), httpcore2 / httpx2 2.18.0 (2.16.2), huggingface_hub 2.6.0 (2.5.0), idna 3.21 (3.20), narwhals 2.30.0 (2.29.0), pandas 3.1.2 (3.1.1), regex 2026.12.6 (2026.11.25).
- **Fix:** `pip install --no-deps` of exactly the reference versions of those 9. Second compare: **SAME** (software and configs match; the full `pip freeze` fingerprint matches too). Base models: none on PC C yet (notes only); the 30B weights get checked after the LAN copy (8 Dec).
- `pip check` reports only "nvidia-cusparselt-cu13 0.8.1 is not supported on this platform". That comes from the torch wheel's metadata, and PC A has the same freeze.
- Lesson for any further PC: `setup_env.sh` alone does not reproduce the environment, because the unpinned packages drift; pin to the reference freeze afterwards (or install from it), then compare.

### 7 Dec 2026 (PC C): plan pulled; fine-tuning venv setup started
- `git pull` on `main`: NEXT_STEPS "State at 7 Dec 15:45", CLAUDE.md and `benchmark/SECOND_PC.md` now name PC C.
- Already done today (by the user, recorded in NEXT_STEPS): Claude Code, repo clone, git config, private files by Drive (sha256 ok), DGX system update (1027 / 580.196.07), mem guard + temp guard running, LM Studio + engine 2.67.0 + Qwen3 30B / Gemma / mmproj GGUFs (sha256 = PC A).
- Started `bash finetune/setup_env.sh` (creates `finetune/.venv`: torch 2.14.1 cu130 + `finetune/requirements.txt`), then `env_check.py --compare finetune/env-reference.json`. Result: see the next entry.
