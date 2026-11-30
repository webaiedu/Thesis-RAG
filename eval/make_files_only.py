"""
Build the FILE-ONLY benchmark (added 30 Nov 2026) from file_docs_only.py (retrieval venv, like make_files.py):

    python make_files_only.py     # -> data/files/fo*.{pdf,docx,jpg}, fo* rows in data/files/manifest.jsonl,
                                  #    data/test_files_only.jsonl (+ .stats.txt), data/review/file_only_questions.csv

The user attaches a file that contains the question and types nothing, so the app sends its fixed prompt
(frontend/components/Chat.tsx FILE_ONLY_PROMPT; read from there, so the test uses exactly what the app sends).
Each of the 12 documents is made in the same 3 formats as the file set (text / scan / photo) with the drawing code
of make_files.py, which is imported, not changed. The 76-question file set and its 40 files are not touched:
manifest.jsonl keeps its existing rows byte-identical and only gets the fo* rows appended (replaced on a rebuild).
If make_files.py is ever run again (it rewrites manifest.jsonl), run this script after it.
Deterministic: fixed random seed (own seed, so the existing files' noise is unaffected).
"""
import csv
import hashlib
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from file_docs_only import DOCS_ONLY  # noqa: E402
from make_files import OUT, QCOLS, page_image, photo, save_docx, save_scan_pdf, scanned, text_pdf, truth_text  # noqa: E402

TEST = HERE / "data" / "test_files_only.jsonl"
STATS = HERE / "data" / "test_files_only.stats.txt"
QCSV = HERE / "data" / "review" / "file_only_questions.csv"
CHAT_TSX = HERE.parent / "frontend" / "components" / "Chat.tsx"


def app_prompt():
    m = re.search(r"const FILE_ONLY_PROMPT = '([^']+)';", CHAT_TSX.read_text(encoding="utf-8"))
    if not m:
        raise SystemExit(f"FILE_ONLY_PROMPT not found in {CHAT_TSX}")
    return m.group(1)


def build():
    prompt = app_prompt()
    rnd = random.Random(20261130)
    texts = {}
    for p in (HERE.parent / "backend" / "data").glob("*.jsonl"):
        for line in open(p, encoding="utf-8"):
            if line.strip():
                c = json.loads(line)
                texts[c["id"]] = c["text"]
    new_manifest, rows = [], []
    for d in DOCS_ONLY:
        fq, gold, ans = d["question"]
        for g in gold.split(";"):
            if g not in texts:
                raise SystemExit(f"{d['doc']}: unknown gold chunk id {g!r}")
        base = d["doc"]
        if d["text_format"] == "docx":
            text_name = f"{base}.docx"
            save_docx(d, OUT / text_name)
        else:
            text_name = f"{base}.pdf"
            text_pdf(d).save(OUT / text_name, deflate=True)
        save_scan_pdf(scanned(page_image(d, 150), rnd), OUT / f"{base}-scan.pdf")
        photo(page_image(d, 170), rnd).save(OUT / f"{base}-photo.jpg", "JPEG", quality=82)
        for fmt, fname in (("text", text_name), ("scan", f"{base}-scan.pdf"), ("photo", f"{base}-photo.jpg")):
            new_manifest.append({"file": fname, "doc": base, "format": fmt, "lang": d["lang"], "truth": truth_text(d)})
            ids = gold.split(";")
            rows.append({
                "id": "fo-" + hashlib.sha1((fname + "|" + prompt).encode("utf-8")).hexdigest()[:12],
                "split": "test", "question": prompt, "lang": d["lang"], "domain": d["domain"],
                "kind": "case" if ids[0].startswith("scob-") else "act", "type": "file_only",
                "expected_route": "law", "gold_chunk_ids": ids, "reference_answer": ans,
                "review": "handwritten", "reviewer": "claude", "notes": "", "file": fname, "doc": base,
                "format": fmt, "file_question": fq})

    # manifest: existing non-fo rows unchanged (same bytes), fo rows replaced
    mpath = OUT / "manifest.jsonl"
    kept = [l for l in mpath.read_text(encoding="utf-8").splitlines(keepends=True)
            if l.strip() and not json.loads(l)["file"].startswith("fo")]
    with open(mpath, "w", encoding="utf-8") as f:
        f.writelines(kept)
        for m in new_manifest:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")

    with open(TEST, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    sha = hashlib.sha256(TEST.read_bytes()).hexdigest()
    by = {}
    for r in rows:
        by[(r["domain"], r["lang"])] = by.get((r["domain"], r["lang"]), 0) + 1
    with open(STATS, "w", encoding="utf-8") as f:
        f.write(f"test set: {TEST.name}\nsha256: {sha}\nquestions: {len(rows)}\n")
        f.write(f"question sent (the app's FILE_ONLY_PROMPT): {prompt}\nteam recheck: not done\nby domain/lang:\n")
        for (dom, lang), n in sorted(by.items()):
            f.write(f"  {dom:15s} {lang}  {n}\n")
        f.write("by format: " + json.dumps({k: sum(r['format'] == k for r in rows) for k in ('text', 'scan', 'photo')})
                + "\n")

    old = {}
    if QCSV.exists():
        with open(QCSV, encoding="utf-8-sig", newline="") as f:
            old = {r["file"]: r for r in csv.DictReader(f)}
    cols = QCOLS + ["file_question"]
    with open(QCSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            prev = old.get(r["file"], {})
            w.writerow({"question": r["question"], "lang": r["lang"], "type": r["type"],
                        "expected_route": r["expected_route"], "domain": r["domain"],
                        "gold_chunk_ids": ";".join(r["gold_chunk_ids"]), "reference_answer": r["reference_answer"],
                        "reviewer": r["reviewer"], "notes": "", "file": r["file"], "doc": r["doc"],
                        "format": r["format"], "recheck": prev.get("recheck") or ("yes" if r["format"] == "text" else ""),
                        "team_decision": prev.get("team_decision", ""), "file_text": truth_text(
                            next(d for d in DOCS_ONLY if d["doc"] == r["doc"])),
                        "gold_text": "\n\n".join(texts[g] for g in r["gold_chunk_ids"]),
                        "file_question": r["file_question"]})
    print(f"{len(new_manifest)} files in {OUT}, {len(rows)} questions in {TEST} (sha256 {sha[:12]}), "
          f"manifest {len(kept)} kept + {len(new_manifest)} fo rows")


if __name__ == "__main__":
    build()
