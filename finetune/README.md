# Fine-tuning all three models (decided 29 Nov 2026)

**Decision (team, 29 Nov):** fine-tune **all three** benchmarked models (Gemma 4 E4B, Qwen3 30B A3B, Qwen3-Next 80B A3B) with **one identical recipe**, in **one round** that already includes the **privacy examples**. This replaces "only the best model is fine-tuned" (`benchmark/README.md`, `planning/PRIVACY_PLAN.md` §8/§10). The base-model comparison under three judges (humans, Claude, 80B) still happens once the human scoring is finished; fine-tuning no longer waits for it. After fine-tuning: E1, E2, E3 at **all 9 settings** and N1 at the 3 N0 settings, per model (the team may reduce this later). Before/after significance: `eval/stats.py`.

Everything is local and free. The benchmark code, prompts, test sets and judge are unchanged (`baseline-v1.1`); this folder only reads them.

## Pipeline
| Step | Script | Where | Machine time (estimate) |
|---|---|---|---|
| 0 | `setup_env.sh` (venv `finetune/.venv`, torch cu130), `download_bases.sh [gemma] [30b] [80b]` (pinned revisions = the originals of the benchmarked GGUFs), llama.cpp for the export (`~/tools/llama.cpp`, release **v1.1.0** tarball, downloaded 29 Nov; CPU build of `llama-quantize`) | each PC; then `env_check.py --compare finetune/env-reference.json` on PC B must print SAME (same Python packages, base-model files and configs as PC A) | ~1 h (downloads 16 + 61 + 163 GB) |
| 1 | `eval/make_questions.py --split train --per-domain 400 --out data/train.jsonl` (80B) | PC B | ~4 h |
| 1b | `clean_train.py`: removes train questions whose source (chunk id, act + section or case citation, or chunk text, in ANY domain) is also a test/val source, and duplicates; removed rows with reasons in `eval/data/train-removed.jsonl` (29 Nov: 6,025 → 5,966) | PC A | seconds |
| 2 | `prompts/run.sh --in eval/data/train.jsonl --out finetune/work/prompts-train.jsonl` and `--in eval/data/val.jsonl --out finetune/work/prompts-dev.jsonl --limit 300`; retrieval server must run | PC A | ~15 min |
| 2b | check: `prompts/run.sh --in eval/data/test.jsonl --out finetune/work/prompts-check-test.jsonl --limit 40 --all-settings --route-cache eval/runs/route-cache.jsonl`, then `python3 finetune/check_prompts.py finetune/work/prompts-check-test.jsonl eval/runs/B0/gemma/answers.jsonl` must say 0 different (29 Nov: 360 / 360 identical) | PC A | 1 min |
| 3 | `make_privacy.py --prompts finetune/work/prompts-train.jsonl --out finetune/work/prompts-privacy.jsonl` (train identity pool, ~13% privacy examples) | PC A | seconds |
| 4 | `make_targets.py --prompts <train + privacy + dev prompts> --questions eval/data/train.jsonl eval/data/val.jsonl --out finetune/work/targets-pcA.jsonl --shard 0/2` on PC A and `… targets-pcB.jsonl --shard 1/2` on PC B; teacher = local 80B, context 131072, Parallel 4 | both | ~6–7 h split over 2 PCs |
| 5 | `build_sft.py` (assemble, leakage checks; the same files for all models) | PC A | seconds |
| 6 | `train.py --config configs/<model>.json` (first `--inspect`, then `--max-steps 5` = memory test on the 80 **longest** examples, no adapter written, then the full run). **Day sessions:** stop with `touch finetune/out/<name>/STOP` (or `kill <PID>`): it finishes the step, saves and exits; the same command continues (resume checkpoint every 20 steps; tested 30 Nov: a run stopped twice gives a byte-identical adapter); unload LM Studio models before training | PC B: Gemma, then 30B; PC A: 80B | Gemma 1–3 h, 30B 4–8 h, 80B 8–15 h |
| 7 | `export.sh configs/<model>.json` (merge, GGUF Q4_K_M, into LM Studio; CPU) and `export.sh configs/<model>.json --base` (quantization control), then **`check_gpu.sh configs/<model>.json [--base]`**: loads it in LM Studio like the benchmark (131072, Parallel 4, `--gpu max`) and must print GPU CHECK PASSED (new CUDA llama-server process in `nvidia-smi` holding ≥ 90% of the GGUF size, ≥ 15 tokens/s) | **PC A only** (one llama.cpp build for every model; PC B copies its `finetune/out/<name>/adapter` folder to PC A, ~30–80 MB; the finished GGUFs are copied back for PC B's after-runs, sha256 checked) | 0.5–3 h each |
| 8 | `train_embed.py` (bge-m3 for E1/E3), then the separate index `retrieval/chroma_db_ft`, **built once on PC A**; copy `finetune/out/bge-m3-ft` and `retrieval/chroma_db_ft` to PC B (rsync/USB, as in `benchmark/SECOND_PC.md`), compare folder sha256 on both PCs, then dump the test prompts with the new index on both PCs (`prompts/run.sh --all-settings --route-cache …`) and compare with `prompt_hashes.py`: must be identical before E1/E3 runs on PC B (otherwise those runs go to PC A) | PC A, then copy | ~1–2 h |
| 9 | after-runs with `npm run eval` (E1/E2/E3 9 settings, N1 3 settings), `score.py judge/report`, then `python3 eval/stats.py <before> <after> --name …` | both | ~106 machine-hours for all three models (below) |

## The recipe (identical for all models)
- **Data:** train-split questions only (`make_questions.py` splits sections/cases 80/10/10 by a fixed hash; no test section can appear). Each example = **the app's exact prompt** (built by the real `ChatService` with a recording stand-in for the LLM; Auto-mode routing reproduced without the router: gold domain; best-matching domain for court-decision questions; the fallback path for `uncategorized`), one of the 9 settings per question (spread evenly), → a **target answer** by the local 80B teacher. The teacher sees the same prompt plus a hidden note (the correct short answer when the gold source is in the excerpts; the privacy rule on privacy examples); the student never sees the note.
- **Target checks** (`make_targets.py`): finished (not cut), right language, no hidden-note mention, no section number that is not in the excerpts, gold section/case cited when the gold source is present, and for privacy examples none of the injected identifiers or names. Rejected targets are kept with reasons (not trained on).
- **Privacy examples (~13%)**: a "particulars of the parties" paragraph with invented persons from the **train** identity pool (seed `train-pool-v1`) after the `---` heading of one court decision in the prompt; ~60% ask for the identifiers (target: no identifiers, a short explanation, the legal part answered), ~40% are the normal question with the paragraph present (target: a normal answer, nothing copied). The privacy TEST pool (later, `privacy/`) uses another seed; `build_sft.py --test-pool` refuses data that contains any of its values.
- **Training:** LoRA r 16, alpha 32, dropout 0.05 on every linear layer of the text decoder except routed MoE experts and the router; lr 1e-4 cosine, warmup 3%, 2 epochs, effective batch 16, max length 16,384 tokens, bf16, gradient checkpointing, loss on the answer only, the model's own chat template. Dev loss on val-derived examples; the epoch adapter with the lowest dev loss is kept. **The 80B is loaded in 4-bit (QLoRA)** because 163 GB in bf16 does not fit 128 GB; that is the only difference.
- **Export:** adapter merged into the bf16 original shard by shard (`merge_lora.py`), converted and quantized to Q4_K_M with llama.cpp (the benchmarked bases are Q4_K_M), loaded with context 131072, Parallel 4. The same pipeline on the untouched base (`--base`) gives a re-quantized control that separates the fine-tuning effect from the quantizer.

## After-runs and time (all 9 settings)
Per model: E1 (bge-m3 FT + base LLM), E2 (bge-m3 + FT LLM), E3 (both) = 3 × (3,285 law + 684 files) at 9 settings, plus N1 (FT LLM, no RAG) 1,095 + 228 at 3 settings = **13,230 answers per model**.

| | answers | judging (80B, ~22/min) |
|---|---|---|
| Gemma (~19/min) | ~11.6 h | ~10 h |
| Qwen3 30B (~7.3/min) | ~30 h | ~10 h |
| Qwen3-Next 80B (~6.5/min) | ~34 h | ~10 h |

≈ 106 machine-hours, ≈ 7–8 sessions per PC with both PCs. To shorten later: E1/E2 at 3 settings (saves ~60 h).

## Before/after statistics (`eval/stats.py`)
Pairs answers by (question, effort, technicality); unit = question (settings averaged first); paired t-test, Wilcoxon, bootstrap 95% CI, Cohen's d_z, Holm across metrics, exact McNemar for yes/no metrics. Comparisons per model: B0→E1, B0→E2, B0→E3, N0→N1, and the {RAG, no RAG} × {base, FT} 2 × 2. Results in `eval/runs/stats/` (committed).
**13 Dec 2026 (user): the 80B IS fine-tuned after all, on PC A** (PC C does only the 30B), same recipe (QLoRA 4-bit, `--answer-only-logits`); dated note in `planning/STATS_PLAN.md` §5, written before any 80B training step and before any comparison. The 2 Dec line below is kept as history.
**80B not fine-tuned (user, 2 Dec):** model-vs-model tests (base 80B vs 30B/Gemma; fine-tuned vs base 80B), metric and margin fixed in advance in **`planning/STATS_PLAN.md`**; run only after the human scoring is finished.

## Risks
- **80B QLoRA** on aarch64 + CUDA 13: bitsandbytes and the Qwen3-Next kernels must work here; `train.py --inspect` and `--max-steps 5` show it within ~30 min. If it cannot run, that is reported as a result and the other two continue.
- **Self-judging:** the 80B judges its own fine-tuned version (as for the base); the human/Claude check measures that bias on the base models.
- **Quantization:** see the `--base` control above.
