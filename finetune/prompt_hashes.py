"""Compare training prompts between the two PCs, ignoring row order.

    python3 finetune/prompt_hashes.py finetune/work/prompts-train.jsonl finetune/work/prompts-dev.jsonl \
        finetune/work/prompts-privacy.jsonl [--out finetune/work/prompt-hashes-pcA.tsv]

Per file: number of prompts and one fingerprint over the sorted (key, prompt_sha) pairs, where prompt_sha is
exactly what make_targets.py stores and build_sft.py checks (system + messages). Equal fingerprints on both
PCs = the teacher sees identical prompts. dump-prompts writes rows in a varying order (parallel workers), so
plain sha256 of the files differs even when the content is the same.
--out writes every "key<TAB>prompt_sha" line, to find which prompts differ (diff the two files).
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_targets import prompt_sha  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out")
    a = ap.parse_args()
    lines = []
    for p in a.files:
        pairs = sorted((r["key"], prompt_sha(r)) for r in
                       (json.loads(l) for l in open(p, encoding="utf-8") if l.strip()) if "system" in r)
        fp = hashlib.sha256("\n".join(f"{k}\t{h}" for k, h in pairs).encode()).hexdigest()[:16]
        print(f"{Path(p).name}: {len(pairs)} prompts with a model call, fingerprint {fp}")
        lines += [f"{k}\t{h}" for k, h in pairs]
    if a.out:
        Path(a.out).write_text("\n".join(sorted(lines)) + "\n")
        print(f"-> {a.out}")


if __name__ == "__main__":
    main()
