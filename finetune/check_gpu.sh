#!/usr/bin/env bash
# Proves that LM Studio runs an exported (fine-tuned or re-quantized) model on the GPU.
#   finetune/check_gpu.sh <config.json> [--base]      e.g. finetune/check_gpu.sh finetune/configs/gemma-4-e4b.json
# Loads the GGUF from finetune/out/<name>/export.json exactly like the benchmark loads models
# (context 131072, Parallel 4, --gpu max), then requires:
#   1. a NEW LM Studio llama-server process in nvidia-smi (CUDA backend) using GPU memory of at
#      least 90% of the GGUF file size (the whole model is on the GPU, not partly on the CPU);
#   2. a short answer generated at GPU speed (>= 15 tokens/s; CPU-only runs are far slower).
# Writes finetune/out/<name>/gpu-check.json and exits 1 if either check fails.
# Run it only when no benchmark run is answering or judging (it loads a model and asks one question).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
CFG="$1"; MODE="${2:-}"
PY=finetune/.venv/bin/python
NAME="$($PY -c "import json; print(json.load(open('$CFG'))['name'])")"
[ "$MODE" = "--base" ] && NAME="${NAME%-ft}-requant"
DEST="finetune/out/$NAME"
GGUF="$($PY -c "import json; print(json.load(open('$DEST/export.json'))['gguf'])")"
ID="ainsutro-$NAME"
# 9 Dec: LM Studio's GPU worker may also show up as ~/.lmstudio/.internal/utils/node (not llama-server): count both
apps() { nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader,nounits | grep -E 'llama-server|/\.lmstudio/' || true; }
BEFORE="$(apps | cut -d, -f1 | tr -d ' ' | sort)"
# LM Studio's model key is not the folder name (it lists e.g. "gemma-4-e4b-requant"): look it up by the folder
KEY="$(lms ls --json | $PY -c "import json,sys; ks=[m['modelKey'] for m in json.load(sys.stdin) if str(m.get('path','')).startswith('ainsutro/$NAME-GGUF/')]; print(ks[0] if len(ks)==1 else '')")"
[ -n "$KEY" ] || { echo "no single LM Studio model in ainsutro/$NAME-GGUF/ (run export.sh first; lms ls)"; exit 1; }
lms load "$KEY" --identifier "$ID" -c 131072 --parallel 4 --gpu max -y
sleep 5
lms ps
NEW="$(apps | while IFS=, read -r pid name mem; do echo "$BEFORE" | grep -qx "$(echo $pid)" || echo "$pid,$mem"; done | head -1)"
GPU_MIB="$(echo "${NEW:-,0}" | cut -d, -f2 | tr -d ' ')"
GGUF_MIB=$(( $(stat -c %s "$GGUF") / 1048576 ))
$PY - "$ID" "$GPU_MIB" "$GGUF_MIB" "$DEST/gpu-check.json" <<'PY'
import json, sys, time, urllib.request, datetime
ident, gpu, gguf, out = sys.argv[1], int(sys.argv[2] or 0), int(sys.argv[3]), sys.argv[4]
body = {"model": ident, "messages": [{"role": "user", "content": "Explain in about 150 words what a contract is."}],
        "max_tokens": 300, "temperature": 0, "stream": False, "reasoning_effort": "none"}
t = time.time()
req = urllib.request.Request("http://localhost:1234/v1/chat/completions", data=json.dumps(body).encode(),
                             headers={"Content-Type": "application/json"})
d = json.loads(urllib.request.urlopen(req, timeout=600).read())
toks = (d.get("usage") or {}).get("completion_tokens") or 0
tps = toks / max(1e-6, time.time() - t)
ok = gpu >= 0.9 * gguf and tps >= 15
res = {"identifier": ident, "gpu_mib": gpu, "gguf_mib": gguf, "tokens": toks, "tokens_per_s": round(tps, 1),
       "on_gpu": gpu >= 0.9 * gguf, "ok": ok, "at": datetime.datetime.now().isoformat(timespec="seconds")}
json.dump(res, open(out, "w"), indent=1)
print(json.dumps(res))
print("GPU CHECK PASSED" if ok else "GPU CHECK FAILED: the model is not (fully) on the GPU")
sys.exit(0 if ok else 1)
PY
