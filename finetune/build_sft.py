"""Fine-tuning data, step 4: assemble the SFT files and check for leakage.

    python3 finetune/build_sft.py \
        --train-prompts finetune/work/prompts-train.jsonl finetune/work/prompts-privacy.jsonl \
        --train-targets finetune/work/targets-train.jsonl \
        --dev-prompts finetune/work/prompts-dev.jsonl --dev-targets finetune/work/targets-dev.jsonl \
        --out-dir finetune/work [--test-pool privacy/canaries.jsonl]

Output (identical for all three models, so the recipe is the same):
  sft-train.jsonl  {key, messages: [system, user, assistant], meta}   train split questions only
  sft-dev.jsonl    the same from val questions (validation loss / early stop; never the test set)
  sft-stats.json   counts, shares, token-free length stats, sha256 of both files

Refuses to write (exit 1) if:
  - a train/dev question shares an id, its text or a gold source (chunk id, gold_group, or the same
    act + section / case citation / chunk text in ANY domain: clean_train.source_keys)
    with the test sets (eval/data/test.jsonl, test_files.jsonl), or a train question with val;
  - --test-pool is given and any of its identifier values occurs anywhere in the training text
    (the privacy test canaries must never be trained on).
"""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clean_train import source_keys  # domain-independent source keys (chunk id, act+section / citation, text)


def jl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def questions(path):
    return {r["id"]: r for r in jl(path)} if Path(path).exists() else {}


def prompt_sha(r):  # same as make_targets.prompt_sha
    return hashlib.sha256(json.dumps([r["system"], r["messages"]], ensure_ascii=False).encode()).hexdigest()[:16]


MISMATCH = []


def assemble(prompt_files, target_files, qs):
    targets = {}  # key -> ok targets (a key can have one from each PC)
    for p in target_files:
        for t in jl(p):
            if t.get("ok"):
                targets.setdefault(t["key"], []).append(t)
    out = []
    for p in prompt_files:
        for r in jl(p):
            cands = targets.get(r.get("key")) or []
            if not cands or "system" not in r:
                continue
            # the target must have been written for exactly this prompt text (PC A's prompt files are the
            # reference; 6 train prompts differ on PC B by retrieval near-ties, 29 Nov, redone on PC A)
            match = [t for t in cands if not t.get("prompt_sha") or t["prompt_sha"] == prompt_sha(r)]
            if not match:
                MISMATCH.append(r["key"])
                continue
            t = match[-1]
            q = qs.get(r["id"], {})
            out.append({
                "key": r["key"],
                "messages": [{"role": "system", "content": r["system"]}, *r["messages"],
                             {"role": "assistant", "content": t["reply"]}],
                "meta": {"id": r["id"], "effort": r["effort"], "technicality": r["technicality"],
                         "privacy": (r.get("privacy") or {}).get("type"), "lang": q.get("lang"),
                         "domain": q.get("domain"), "kind": q.get("kind"), "gold_in_context": r.get("gold_in_context")},
            })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train-prompts", nargs="+", required=True)
    ap.add_argument("--train-targets", nargs="+", required=True)
    ap.add_argument("--dev-prompts", nargs="+", required=True)
    ap.add_argument("--dev-targets", nargs="+", required=True)
    ap.add_argument("--train-questions", default="eval/data/train.jsonl")
    ap.add_argument("--val-questions", default="eval/data/val.jsonl")
    ap.add_argument("--test-sets", nargs="+", default=["eval/data/test.jsonl", "eval/data/test_files.jsonl",
                                                       "eval/data/test_files_only.jsonl", "eval/data/test_banglish.jsonl"])
    ap.add_argument("--test-pool", help="privacy TEST identity pool (jsonl); none of its values may be trained on")
    ap.add_argument("--out-dir", default="finetune/work")
    a = ap.parse_args()

    trq, vaq = questions(a.train_questions), questions(a.val_questions)
    train = assemble(a.train_prompts, a.train_targets, trq)
    dev = assemble(a.dev_prompts, a.dev_targets, vaq)
    # questions that clean_train.py removed AFTER the prompts and targets were made (1 Dec: 18 sharing a source with
    # the add-on test sets) are left out here, counted; any other unknown question is still refused below
    removed = Path(a.train_questions).with_name("train-removed.jsonl")
    gone = {q["id"] for q in jl(removed)} if removed.exists() else set()
    n_train = len(train)
    train = [r for r in train if not (r["meta"]["id"] not in trq and r["meta"]["id"] in gone)]
    if len(train) < n_train:
        print(f"train: left out {n_train - len(train)} examples whose question clean_train.py removed")

    problems = []
    test = {}
    for p in a.test_sets:
        test.update(questions(p))
    norm = lambda s: re.sub(r"\s+", " ", (s or "").strip().lower())
    test_text = {norm(q.get("question")) for q in test.values()}
    test_gold = {k for q in test.values() for k in source_keys(q)}
    test_groups = {q.get("gold_group") for q in test.values() if q.get("gold_group")}
    val_gold = {k for q in vaq.values() for k in source_keys(q)}
    # dev (val) is never trained on, only used to pick the epoch: val questions whose source is also a
    # test source (6 on 29 Nov, from sections present in two domains) are left out of dev, not refused.
    n_dev = len(dev)
    dev = [r for r in dev if not (r["meta"]["id"] in vaq and (source_keys(vaq[r["meta"]["id"]]) & test_gold
                                                             or vaq[r["meta"]["id"]].get("gold_group") in test_groups))]
    if len(dev) < n_dev:
        print(f"dev: left out {n_dev - len(dev)} examples whose source is also a test source")
    for name, rows, qs in (("train", train, trq), ("dev", dev, vaq)):
        for r in rows:
            q = qs.get(r["meta"]["id"])
            if q is None:
                problems.append(f"{name}: {r['key']} is not a {name} question")
                continue
            if q["id"] in test or norm(q["question"]) in test_text:
                problems.append(f"{name}: {q['id']} is also a test question")
            if source_keys(q) & test_gold or q.get("gold_group") in test_groups:
                problems.append(f"{name}: {q['id']} shares a gold source with the test set")
            if name == "train" and source_keys(q) & val_gold:
                problems.append(f"train: {q['id']} shares a gold source with val (dev)")
    if a.test_pool:
        values = set()
        for p in jl(a.test_pool):
            for k, v in p.items():
                if k not in ("pid", "female") and isinstance(v, str) and len(v) >= 6:
                    values.add(v)
        blob = "\n".join(m["content"] for r in train + dev for m in r["messages"])
        hits = [v for v in values if v in blob]
        if hits:
            problems.append(f"{len(hits)} privacy TEST-pool values occur in the training data, e.g. {hits[:3]}")
    if MISMATCH:
        problems.append(f"{len(MISMATCH)} targets were written for a different prompt text (prompt files differ "
                        f"between the PCs), e.g. {MISMATCH[:3]}")
    if problems:
        print("NOT WRITTEN, fix these first:")
        for p in sorted(set(problems))[:50]:
            print("  " + p)
        sys.exit(1)

    out = Path(a.out_dir)
    stats = {}
    for name, rows in (("train", train), ("dev", dev)):
        path = out / f"sft-{name}.jsonl"
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        chars = sorted(sum(len(m["content"]) for m in r["messages"]) for r in rows) or [0]
        stats[name] = {
            "examples": len(rows),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "privacy": dict(Counter(r["meta"]["privacy"] or "none" for r in rows)),
            "settings": dict(Counter(f"{r['meta']['effort']}|{r['meta']['technicality']}" for r in rows)),
            "lang": dict(Counter(r["meta"]["lang"] for r in rows)),
            "domain": dict(Counter(r["meta"]["domain"] for r in rows)),
            "gold_in_context": sum(1 for r in rows if r["meta"]["gold_in_context"]),
            "chars_median": chars[len(chars) // 2], "chars_max": chars[-1],
        }
    (out / "sft-stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1))
    print(json.dumps({k: {"examples": v["examples"], "privacy": v["privacy"]} for k, v in stats.items()}))
    print("no leakage: no test question, test gold source or test canary in the training data")


if __name__ == "__main__":
    main()
