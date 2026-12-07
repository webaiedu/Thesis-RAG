# Thesis research log: PC C

PC A keeps `planning/THESIS_LOG_PC_A.md`, PC B `planning/THESIS_LOG_PC_B.md`. Each PC writes only its own file.

A running record of what PC C did, why, and what we found, written for the thesis (Methods, Results, Threats to validity). **Append only:** new entries go at the top of "Timeline"; never rewrite old entries. Correct them with a dated note instead. Every number points to the file it comes from.

- **PC C:** third NVIDIA DGX Spark, hostname `spark-2aaa`, user `aiub`, repo `~/Desktop/Thesis-RAG`, on Wi-Fi. In use from 7 Dec 2026.
- **Job (split agreed by the user 7 Dec, `planning/NEXT_STEPS.md` "State at 7 Dec"):** Qwen3 30B (A3B) LoRA training in day sessions, adapter to PC A for the GGUF export, GGUF back (sha256), then the 30B after-runs; answers go to PC A by git for judging. All judging and every export happen on PC A.
- **System (frozen until the benchmark is finished):** kernel `7.0.0-1027-nvidia`, driver `580.196.07` (PC A: `7.0.0-1025-nvidia`, `580.178.04`; difference accepted, threats to validity). LM Studio 0.4.28-2 arm64, engine `llama.cpp-linux-arm64-nvidia-cuda13` 2.67.0 (PC A's engine still to confirm).

---

## Timeline (newest first)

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
