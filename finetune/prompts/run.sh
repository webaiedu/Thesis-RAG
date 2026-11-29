#!/usr/bin/env bash
# Compile and run dump-prompts.ts against the unchanged backend code. Output goes to
# finetune/prompts/dist (never backend/dist or backend/dist-eval). Run from anywhere:
#   finetune/prompts/run.sh --in eval/data/train.jsonl --out finetune/work/prompts-train.jsonl
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
export PATH="$HOME/.local/node-v22.20.0-linux-arm64/bin:$PATH"
"$ROOT/backend/node_modules/.bin/tsc" -p "$HERE/tsconfig.json"
cd "$ROOT"
NODE_PATH="$ROOT/backend/node_modules" node "$HERE/dist/finetune/prompts/dump-prompts.js" "$@"
