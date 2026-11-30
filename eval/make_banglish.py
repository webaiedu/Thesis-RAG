"""
Build the BANGLISH add-on test set (added 30 Nov 2026) from banglish_questions.py:

    python3 eval/make_banglish.py     # -> eval/data/test_banglish.jsonl (+ .stats.txt)

Each item copies its source question from the frozen test set (eval/data/test.jsonl, read only): domain, kind,
expected route, gold chunk ids and reference answer stay the same; only the question text is the Banglish version.
New fields: source_id (the Bangla-script twin, for a one-to-one comparison), source_question, style.
lang = "banglish" (reports group by it; the judge accepts Bangla or English for Bangla in Latin letters).
If the experts remove a source question, remove its Banglish twin from the results too.
"""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from banglish_questions import BANGLISH  # noqa: E402

SRC = HERE / "data" / "test.jsonl"
OUT = HERE / "data" / "test_banglish.jsonl"
STATS = HERE / "data" / "test_banglish.stats.txt"


def main():
    src = {}
    for line in open(SRC, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            src[r["id"]] = r
    rows, problems = [], []
    seen = set()
    for sid, text, style in BANGLISH:
        b = src.get(sid)
        if not b:
            problems.append(f"{sid}: not in test.jsonl")
            continue
        if sid in seen:
            problems.append(f"{sid}: used twice")
        seen.add(sid)
        if re.search("[ঀ-৿]", text):
            problems.append(f"{sid}: Banglish text contains Bangla script")
        if style not in ("phonetic", "code_mixed"):
            problems.append(f"{sid}: bad style {style}")
        rows.append({
            "id": "bl-" + hashlib.sha1((sid + "|" + text).encode("utf-8")).hexdigest()[:12],
            "split": "test", "question": text, "lang": "banglish", "domain": b["domain"], "kind": b["kind"],
            "type": "banglish", "expected_route": b.get("expected_route", "law"),
            "gold_chunk_ids": b["gold_chunk_ids"], "reference_answer": b["reference_answer"],
            "review": b.get("review", ""), "reviewer": "claude", "notes": "",
            "source_id": sid, "source_question": b["question"], "style": style})
    if problems:
        sys.exit("STOP:\n  " + "\n  ".join(problems))
    with open(OUT, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    sha = hashlib.sha256(OUT.read_bytes()).hexdigest()
    with open(STATS, "w", encoding="utf-8") as f:
        f.write(f"test set: {OUT.name}\nsha256: {sha}\nquestions: {len(rows)}\n")
        f.write(f"source: {SRC.name} sha256 {hashlib.sha256(SRC.read_bytes()).hexdigest()}\n")
        f.write("by domain: " + json.dumps(dict(sorted(Counter(r['domain'] for r in rows).items()))) + "\n")
        f.write("by style: " + json.dumps(dict(Counter(r['style'] for r in rows))) + "\n")
        f.write("team recheck: not done\n")
    print(f"{len(rows)} Banglish questions -> {OUT} (sha256 {sha[:12]})")


if __name__ == "__main__":
    main()
