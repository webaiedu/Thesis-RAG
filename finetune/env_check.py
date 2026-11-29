"""Make sure both PCs train with exactly the same software, base models and recipe (29 Nov 2026).

    finetune/.venv/bin/python finetune/env_check.py --save finetune/env-reference.json   # PC A (committed)
    finetune/.venv/bin/python finetune/env_check.py --compare finetune/env-reference.json   # PC B: must print SAME

Compares: Python version, the key package versions and a fingerprint of the full `pip freeze`, the CUDA build
of torch and whether the GPU is visible, every downloaded base-model file (commit + etag = sha256 of the file
as published, from the hf download metadata), and the three training configs.
Exit 1 and a list of differences if anything differs.
"""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKGS = ["torch", "transformers", "peft", "accelerate", "bitsandbytes", "safetensors", "datasets",
        "sentence_transformers", "scipy", "numpy", "fla", "triton"]


def sha(b):
    return hashlib.sha256(b).hexdigest()[:16]


def collect():
    out = {"python": platform.python_version(), "packages": {}}
    for name in PKGS:
        try:
            out["packages"][name] = __import__(name).__version__
        except Exception as e:  # missing package = a difference
            out["packages"][name] = f"missing ({type(e).__name__})"
    freeze = subprocess.run([sys.executable, "-m", "pip", "freeze", "--exclude-editable"],
                            capture_output=True, text=True).stdout
    lines = sorted(l for l in freeze.splitlines() if l and not l.startswith("-e"))
    out["freeze_sha"], out["freeze"] = sha("\n".join(lines).encode()), lines
    try:
        import torch
        out["cuda"] = f"{torch.version.cuda} available={torch.cuda.is_available()}"
    except Exception:
        out["cuda"] = "torch missing"
    out["models"] = {}
    for m in sorted((ROOT / "finetune/models").glob("*")):
        d = m / ".cache/huggingface/download"
        meta = sorted(d.rglob("*.metadata")) if d.exists() else []
        rows = [f"{p.relative_to(d)} " + " ".join(p.read_text().splitlines()[:2]) for p in meta]
        out["models"][m.name] = {"fingerprint": sha("\n".join(rows).encode()), "files": len(rows)}
    out["configs"] = {p.name: sha(p.read_bytes()) for p in sorted((ROOT / "finetune/configs").glob("*.json"))}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save")
    ap.add_argument("--compare")
    a = ap.parse_args()
    cur = collect()
    if a.save:
        Path(a.save).write_text(json.dumps(cur, indent=1) + "\n")
        print(f"saved -> {a.save}")
    print(json.dumps({k: v for k, v in cur.items() if k != "freeze"}, indent=1))
    if a.compare:
        ref = json.loads(Path(a.compare).read_text())
        diffs = []
        for k in ("python", "cuda"):
            if cur[k] != ref[k]:
                diffs.append(f"{k}: here {cur[k]} / reference {ref[k]}")
        for k, v in ref["packages"].items():
            if cur["packages"].get(k) != v:
                diffs.append(f"package {k}: here {cur['packages'].get(k)} / reference {v}")
        if cur["freeze_sha"] != ref["freeze_sha"]:
            here, there = set(cur["freeze"]), set(ref["freeze"])
            diffs += [f"pip only here: {x}" for x in sorted(here - there)]
            diffs += [f"pip only in reference: {x}" for x in sorted(there - here)]
        for k, v in ref["configs"].items():
            if cur["configs"].get(k) != v:
                diffs.append(f"config {k}: differs")
        for name, v in ref["models"].items():
            c = cur["models"].get(name)
            if c is None:
                print(f"note: model {name} is not downloaded here (fine if this PC does not train it)")
            elif c != v:
                diffs.append(f"model {name}: here {c} / reference {v}")
        if diffs:
            print("DIFFERENT:")
            for x in diffs:
                print("  " + x)
            sys.exit(1)
        print("SAME: software, base models and configs match the reference")


if __name__ == "__main__":
    main()
