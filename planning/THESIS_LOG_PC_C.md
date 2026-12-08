# Thesis research log: PC C

PC A keeps `planning/THESIS_LOG_PC_A.md`, PC B `planning/THESIS_LOG_PC_B.md`. Each PC writes only its own file.

A running record of what PC C did, why, and what we found, written for the thesis (Methods, Results, Threats to validity). **Append only:** new entries go at the top of "Timeline"; never rewrite old entries. Correct them with a dated note instead. Every number points to the file it comes from.

- **PC C:** third NVIDIA DGX Spark, hostname `spark-2aaa`, user `aiub`, repo `~/Desktop/Thesis-RAG`, on Wi-Fi. In use from 7 Dec 2026.
- **Job (split agreed by the user 7 Dec, `planning/NEXT_STEPS.md` "State at 7 Dec"):** Qwen3 30B (A3B) LoRA training in day sessions, adapter to PC A for the GGUF export, GGUF back (sha256), then the 30B after-runs; answers go to PC A by git for judging. All judging and every export happen on PC A.
- **System (frozen until the benchmark is finished):** kernel `7.0.0-1027-nvidia`, driver `580.196.07` (PC A: `7.0.0-1025-nvidia`, `580.178.04`; difference accepted, threats to validity). LM Studio 0.4.28-2 arm64, engine `llama.cpp-linux-arm64-nvidia-cuda13` 2.67.0 (PC A's engine still to confirm).

---

## Timeline (newest first)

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
