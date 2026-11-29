"""Fine-tuning, step 6a: merge the LoRA adapter into the ORIGINAL bf16 base weights, shard by shard.

    finetune/.venv/bin/python finetune/merge_lora.py --base finetune/models/Qwen3-Next-80B-A3B-Instruct \
        --adapter finetune/out/qwen3-next-80b-a3b-ft/adapter --out finetune/out/qwen3-next-80b-a3b-ft/merged

Never loads the whole model: each safetensors shard is read, the matching weights get
W + (alpha/r) * B @ A (computed in float32, stored in the shard's dtype), and the shard is written
with the same name, so the 163 GB 80B merges in a few GB of memory. Config, tokenizer, chat
template and generation files are copied unchanged. For the 80B (trained on a 4-bit base, QLoRA)
the adapter is merged into the bf16 original, as usual for QLoRA.

Every adapter module must match exactly one base weight (text decoder only); otherwise it stops.
"""
import argparse
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

import torch
from safetensors import safe_open
from safetensors.torch import load_file, save_file

SKIP = re.compile(r"(vision|visual|audio|image|multi_modal|mm_)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    base, adapter, out = Path(a.base), Path(a.adapter), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    acfg = json.loads((adapter / "adapter_config.json").read_text())
    r, alpha = acfg["r"], acfg["lora_alpha"]
    scale = alpha / (r ** 0.5) if acfg.get("use_rslora") else alpha / r
    lora = load_file(str(adapter / "adapter_model.safetensors"))
    mods = {}
    for k, v in lora.items():
        m = re.match(r"base_model\.model\.(.+)\.lora_([AB])(?:\.default)?\.weight$", k)
        if not m:
            raise SystemExit(f"unexpected adapter key {k}")
        mods.setdefault(m.group(1), {})[m.group(2)] = v

    shards = sorted(base.glob("*.safetensors"))
    keys = {}
    for s in shards:
        with safe_open(str(s), "pt") as f:
            for k in f.keys():
                keys[k] = s
    # adapter module -> base weight key (exact name, else the unique text-decoder key with the same tail)
    target = {}
    for m in mods:
        if f"{m}.weight" in keys:
            target[m] = f"{m}.weight"
            continue
        tail = m[m.index("layers."):] + ".weight" if "layers." in m else m + ".weight"
        cands = [k for k in keys if k.endswith(tail) and not SKIP.search(k)]
        if len(cands) != 1:
            raise SystemExit(f"adapter module {m}: {len(cands)} matching base weights {cands[:3]}")
        target[m] = cands[0]
    by_key = {v: k for k, v in target.items()}

    merged = 0
    for s in shards:
        tensors = load_file(str(s))
        for k in list(tensors):
            m = by_key.get(k)
            if m is None:
                continue
            A, B = mods[m]["A"].float(), mods[m]["B"].float()
            W = tensors[k]
            delta = (B @ A) * scale
            if delta.shape != W.shape:
                raise SystemExit(f"{k}: weight {tuple(W.shape)} vs LoRA delta {tuple(delta.shape)}")
            tensors[k] = (W.float() + delta).to(W.dtype)
            merged += 1
        save_file(tensors, str(out / s.name), metadata={"format": "pt"})
        print(f"  {s.name}: written", flush=True)
    if merged != len(mods):
        raise SystemExit(f"merged {merged} of {len(mods)} adapter modules")
    for f in base.iterdir():
        if f.is_file() and f.suffix != ".safetensors" and not f.name.startswith("."):
            shutil.copy2(f, out / f.name)
    (out / "merge.json").write_text(json.dumps({
        "base": str(base), "adapter": str(adapter), "modules_merged": merged, "r": r, "lora_alpha": alpha,
        "scale": scale, "at": datetime.now().isoformat(timespec="seconds")}, indent=1))
    print(f"merged {merged} modules (scale {scale}) -> {out}")


if __name__ == "__main__":
    with torch.no_grad():
        main()
