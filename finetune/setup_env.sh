#!/usr/bin/env bash
# Fine-tuning environment (separate from retrieval/.venv so the benchmark stack is never touched).
# DGX Spark (aarch64, CUDA 13): torch from the cu130 index, like retrieval/requirements.txt.
set -euo pipefail
cd "$(dirname "$0")"
/usr/bin/python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -U pip wheel setuptools
python -m pip install "torch==2.14.1" --index-url https://download.pytorch.org/whl/cu130
python -m pip install -r requirements.txt
python - <<'PY'
import torch, transformers, peft, accelerate
print("torch", torch.__version__, "cuda", torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "")
print("transformers", transformers.__version__, "peft", peft.__version__, "accelerate", accelerate.__version__)
try:
    import bitsandbytes as bnb; print("bitsandbytes", bnb.__version__)
except Exception as e: print("bitsandbytes NOT usable:", e)
try:
    import fla; print("flash-linear-attention", getattr(fla, "__version__", "?"))
except Exception as e: print("flash-linear-attention NOT usable:", e)
PY
