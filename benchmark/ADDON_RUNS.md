# Add-on test sets: before-runs (prepared 30 Nov, planned ~3 Dec)

Two add-on sets, frozen sets unchanged:
- `eval/data/test_files_only.jsonl` (36): the question is written inside the file; the app sends its fixed "Summarize this file..." message.
- `eval/data/test_banglish.jsonl` (36): Banglish versions of Bangla test questions (`source_id` = the Bangla twin).

Per base model: B0 (RAG, 9 settings) + N0 (no RAG, 3 settings) for both sets: 36 × 12 × 2 = **864 answers per model**.
Same flags as the earlier B0/N0 law and file runs. Current code = baseline-v1.1 caps (1500/3000/6000), the same as the
30B/80B B0 and every N0 run.

## Rules
- **Never answer and judge at the same time.** Answering needs the answer model; judging needs the 80B.
- Every answer model is loaded with **context 131072, Parallel 4** (the runner refuses to start below 131072).
- The **router is Gemma** in every run (`LMSTUDIO_CHAT_MODEL=google/gemma-4-e4b`), as in all earlier runs.
- Clean tree: `git checkout frontend/tsconfig.tsbuildinfo` before a run (the runner records `git.dirty`).
- Retrieval server must run for B0 (`cd retrieval && source .venv/bin/activate && python -m uvicorn server:app --port 8000`).
- **Order matters:** the new questions are not in `eval/runs/route-cache.jsonl` (Banglish) or
  `eval/runs/file-cache.jsonl` (the 36 file-only files: OCR + vision). **PC A runs Gemma first**; that fills both
  caches. PC A commits and pushes the two caches; **only then** PC B pulls and runs the 30B, so both PCs use the
  same router decisions and the same extracted file text.

## 1. PC A: Gemma answers (fills the caches), Gemma loaded at 131072 / Parallel 4
```bash
cd ~/Desktop/Thesis-RAG/backend
export EVAL_TEMPERATURE=0
B="--models low --efforts low,mid,high --tech low,auto,high --workers 4"
N="--mode general --models low --efforts low,mid,high --tech auto --workers 4"
npm run eval -- --variant B0 $B --test ../eval/data/test_files_only.jsonl --out ../eval/runs/B0/gemma-fileonly
npm run eval -- --variant B0 $B --test ../eval/data/test_banglish.jsonl   --out ../eval/runs/B0/gemma-banglish
npm run eval -- --variant N0 $N --test ../eval/data/test_files_only.jsonl --out ../eval/runs/N0/gemma-fileonly
npm run eval -- --variant N0 $N --test ../eval/data/test_banglish.jsonl   --out ../eval/runs/N0/gemma-banglish
```
Then commit + push `eval/runs/route-cache.jsonl`, `eval/runs/file-cache.jsonl` and the four Gemma run folders.

## 2. PC B: Qwen3 30B answers (after pulling the caches), 30B loaded at 131072 / Parallel 4
Same four commands with `--models mid` and the out folders `qwen3-30b-fileonly` / `qwen3-30b-banglish`
under `runs/B0/` and `runs/N0/`. `git status` must show **no change** to `route-cache.jsonl` / `file-cache.jsonl`
afterwards (if it does, tell Claude before committing).

## 3. PC A: 80B answers, 80B loaded at 131072 / Parallel 4
Same four commands with `--models high` and the out folders `qwen3-next-80b-fileonly` / `qwen3-next-80b-banglish`.

## 4. PC A: judging with the 80B (after all answers are done; nothing else answering)
```bash
cd ~/Desktop/Thesis-RAG/eval
for m in gemma qwen3-30b qwen3-next-80b; do for v in B0 N0; do
  python3 score.py judge runs/$v/$m-fileonly --test data/test_files_only.jsonl && python3 score.py report runs/$v/$m-fileonly
  python3 score.py judge runs/$v/$m-banglish --test data/test_banglish.jsonl   && python3 score.py report runs/$v/$m-banglish
done; done
```
No `score.py compare` until the human scoring is finished.
