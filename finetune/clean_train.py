"""Remove training questions that could leak into the benchmark, and duplicates (29 Nov 2026).

    python3 finetune/clean_train.py            # rewrites eval/data/train.jsonl, writes eval/data/train-removed.jsonl
    python3 finetune/clean_train.py --check    # only report, change nothing

Why: make_questions.py splits train/val/test by gold_group = act|DOMAIN|act title|section. About 100
sections exist in two domain files (e.g. criminal and land), so the two copies can land in different
splits; and the 60 hand-written test questions and the 76 file questions had their sections picked by
hand, outside the split. A training question is therefore removed if any of its gold sources is the
same SOURCE as a gold source of a test or val question, where "same source" ignores the domain:
  - the same chunk id, or
  - the same act title + section number (cases: the same citation), or
  - the same chunk text (whitespace-normalised).
Then duplicates: a repeated id or a repeated question text (case/space-insensitive) keeps its first copy.
Every removed row is written to eval/data/train-removed.jsonl with "removed_reason" (kept for the thesis).
The test sets, val and the benchmark code are never changed. build_sft.py uses the same source_keys().
"""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "eval/data"


def jl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


_CHUNKS = None


def chunks():
    global _CHUNKS
    if _CHUNKS is None:
        _CHUNKS = {}
        for p in sorted((ROOT / "backend/data").glob("*.jsonl")):
            for c in jl(p):
                _CHUNKS[c["id"]] = c
    return _CHUNKS


def source_keys(q):
    """Domain-independent keys of a question's gold sources."""
    keys = set()
    for cid in q.get("gold_chunk_ids") or []:
        keys.add("id:" + cid)
        c = chunks().get(cid)
        if not c:
            continue
        if c.get("kind") == "case" or c.get("case_title"):
            keys.add("case:" + norm(c.get("citation") or cid.rsplit("-p", 1)[0]))
        elif c.get("section_no"):
            keys.add(f"sec:{norm(c.get('act_title'))}|{norm(str(c['section_no']))}")
        keys.add("text:" + hashlib.sha256(norm(c.get("text")).encode()).hexdigest()[:20])
    if q.get("kind") == "case" and q.get("citation"):
        keys.add("case:" + norm(q["citation"]))
    return keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    train = jl(DATA / "train.jsonl")
    val = jl(DATA / "val.jsonl")
    # 1 Dec 2026: the add-on test sets (file-only, Banglish; made 30 Nov, after the 29 Nov cleaning) count as test too
    test = jl(DATA / "test.jsonl") + jl(DATA / "test_files.jsonl") + [
        q for p in ("test_files_only.jsonl", "test_banglish.jsonl") if (DATA / p).exists() for q in jl(DATA / p)]
    test_keys = set().union(*(source_keys(q) for q in test))
    val_keys = set().union(*(source_keys(q) for q in val))
    other_ids = {q["id"] for q in test + val}
    other_text = {norm(q["question"]) for q in test + val}

    keep, removed, seen_id, seen_text = [], [], set(), set()
    for q in train:
        k = source_keys(q)
        reason = None
        if q["id"] in other_ids or norm(q["question"]) in other_text:
            reason = "same_question_as_test_or_val"
        elif k & test_keys:
            reason = "test_source"
        elif k & val_keys:
            reason = "val_source"
        elif q["id"] in seen_id:
            reason = "duplicate_id"
        elif norm(q["question"]) in seen_text:
            reason = "duplicate_text"
        if reason:
            removed.append({**q, "removed_reason": reason})
            continue
        seen_id.add(q["id"])
        seen_text.add(norm(q["question"]))
        keep.append(q)

    src = {r.get("gold_group") for r in removed if r["removed_reason"].endswith("_source")}
    print(f"train {len(train)} -> {len(keep)} (removed {len(removed)}: "
          f"{dict(Counter(r['removed_reason'] for r in removed))}; {len(src)} source sections/cases)")
    print("kept per domain:", dict(sorted(Counter(q["domain"] for q in keep).items())))
    if a.check or not removed:
        return
    path = DATA / "train-removed.jsonl"
    prev = jl(path) if path.exists() else []
    with open(path, "w", encoding="utf-8") as f:
        for r in prev + removed:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(DATA / "train.jsonl", "w", encoding="utf-8") as f:
        for q in keep:
            f.write(json.dumps(q, ensure_ascii=False) + "\n")
    print(f"written: eval/data/train.jsonl ({len(keep)}), eval/data/train-removed.jsonl ({len(prev) + len(removed)})")


if __name__ == "__main__":
    main()
