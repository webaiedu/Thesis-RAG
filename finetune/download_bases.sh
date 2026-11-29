#!/usr/bin/env bash
# Base weights (bf16 safetensors) of the three benchmarked models, pinned to the exact revision.
# These are the originals of the lmstudio-community Q4_K_M GGUFs used in B0/N0 (card base_model).
# Resumable: run again to continue an interrupted download.
set -uo pipefail
cd "$(dirname "$0")"
HF="../retrieval/.venv/bin/hf"
dl() { echo "=== $(date '+%F %T') $1@$2"; "$HF" download "$1" --revision "$2" --local-dir "models/$3" --exclude "*.gguf" && echo "=== $(date '+%F %T') done $3"; }
ARGS=("$@")
pick() { [ ${#ARGS[@]} -eq 0 ] && return 0; for x in "${ARGS[@]}"; do [ "$x" = "$1" ] && return 0; done; return 1; }
# Usage: download_bases.sh [gemma] [30b] [80b]   (no argument = all three; PC B needs only gemma 30b)
pick gemma && dl google/gemma-4-E4B-it                4ecc2ba63bcac23ba4a767fc87025b1450f84c9c  gemma-4-E4B-it
pick 30b && dl Qwen/Qwen3-30B-A3B-Instruct-2507     0d7cf23991f47feeb3a57ecb4c9cee8ea4a17bfe  Qwen3-30B-A3B-Instruct-2507
pick 80b && dl Qwen/Qwen3-Next-80B-A3B-Instruct     9c7f2fbe84465e40164a94cc16cd30b6999b0cc7  Qwen3-Next-80B-A3B-Instruct
echo "=== ALL DOWNLOADS DONE"
