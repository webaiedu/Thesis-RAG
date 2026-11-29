#!/usr/bin/env bash
# Fine-tuning, step 6: merged model -> GGUF Q4_K_M -> LM Studio (the same quant type as the benchmarked bases).
#   finetune/export.sh <config.json>            # merge + convert + quantize the fine-tuned model
#   finetune/export.sh <config.json> --base     # same pipeline on the UNCHANGED base (quantization control)
# The control matters: the "before" GGUFs are lmstudio-community's Q4_K_M files; ours are made with
# our llama.cpp. Running a small B0 subset on our own re-quantized base shows how much of a before/after
# difference could come from the quantization alone (report it next to the fine-tuning effect).
# Needs llama.cpp in ~/tools/llama.cpp (release v1.1.0 tarball, 29 Nov; CPU build of llama-quantize) and ~2x the
# model size of free disk. Writes finetune/out/<name>/export.json (paths, sha256, llama.cpp commit).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
CFG="$1"; MODE="${2:-}"
PY=finetune/.venv/bin/python
LC="${LLAMACPP_DIR:-$HOME/tools/llama.cpp}"
get() { $PY -c "import json,sys; print(json.load(open('$CFG'))['$1'])"; }
NAME="$(get name)"; BASE="$(get base)"; OUT="$(get out)"
if [ "$MODE" = "--base" ]; then
  NAME="${NAME%-ft}-requant"; SRC="$BASE"; DEST="finetune/out/$NAME"; mkdir -p "$DEST"
else
  DEST="$OUT"; SRC="$OUT/merged"
  [ -f "$SRC/merge.json" ] || $PY finetune/merge_lora.py --base "$BASE" --adapter "$OUT/adapter" --out "$SRC"
fi
F16="$DEST/$NAME-BF16.gguf"; Q4="$DEST/$NAME-Q4_K_M.gguf"
[ -f "$F16" ] || $PY "$LC/convert_hf_to_gguf.py" "$SRC" --outtype bf16 --outfile "$F16"
[ -f "$Q4" ] || "$LC/build/bin/llama-quantize" "$F16" "$Q4" Q4_K_M
LMS_DIR="$HOME/.lmstudio/models/ainsutro/$NAME-GGUF"; mkdir -p "$LMS_DIR"
ln -f "$Q4" "$LMS_DIR/$(basename "$Q4")" 2>/dev/null || cp "$Q4" "$LMS_DIR/"
$PY - "$DEST" "$Q4" "$LMS_DIR" "$LC" <<'PY'
import hashlib, json, subprocess, sys, datetime
dest, q4, lms, lc = sys.argv[1:]
h = hashlib.sha256()
with open(q4, "rb") as f:
    for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
import os
vf = os.path.join(lc, "VERSION")  # release tarball (no .git): the tag is written to VERSION
commit = open(vf).read().strip() if os.path.exists(vf) else subprocess.run(
    ["git", "-C", lc, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
json.dump({"gguf": q4, "sha256": h.hexdigest(), "lmstudio_dir": lms, "llama_cpp": commit,
           "at": datetime.datetime.now().isoformat(timespec="seconds")}, open(f"{dest}/export.json", "w"), indent=1)
print("exported", q4, h.hexdigest())
PY
rm -f "$F16"   # the BF16 GGUF is only an intermediate (re-made from merged/ if needed)
echo "Next (when no run is answering or judging): finetune/check_gpu.sh $CFG $MODE   (loads it on the GPU and proves it: must print GPU CHECK PASSED)"
