"""Data for the expert-review document of the benchmark questions (build.sh -> build_doc.js).

    python3 eval/expert_review/make_data.py      # -> eval/expert_review/questions-review.json

Source of truth = exactly what the AinSutro Scoring Page shows (eval/data/human/upload/questions.csv,
exported by human.py from the frozen test sets). The script STOPS if that file and the benchmark test
sets differ in any id, question text, reference answer or conversation history, so the document can
never disagree with the judged answers or the scoring page. The cited source of each question is the
gold chunk from backend/data (the same text the judge and the page show as the source).
"""
import csv
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVAL = ROOT / "eval"
DOMAINS = {"criminal": "Criminal law", "children_women": "Women and children law", "family": "Family law",
           "labour": "Labour and employment law", "land": "Land and registration law", "tax": "Tax and revenue law",
           "education": "Education law", "uncategorized": "Other Bangladesh laws",
           "cases": "Court decisions (Supreme Court)", "": "No legal area (not a law question)"}
ORDER = ["criminal", "children_women", "family", "labour", "land", "tax", "education", "uncategorized", "cases", ""]
TYPES = {"generated": "Standard", "typo": "Contains deliberate spelling mistakes", "colloquial": "Everyday wording",
         "follow_up": "Follow-up in a conversation", "multi_section": "Needs several sections",
         "case_law": "About a court decision", "out_of_scope": "Outside the covered law areas",
         "general": "Not a legal question", "file": "About an attached document",
         "file_general": "Attached document, not legal",
         "file_only": "Question written inside the attached document (nothing typed)",
         "banglish": "Bangla written in English letters (Banglish)"}
EXPECTED = {"law": "Answer from Bangladesh law, citing the source.",
            "unsupported": "The assistant should say this area of law is not covered, without guessing.",
            "general": "An ordinary helpful answer; no law is needed."}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    page = list(csv.DictReader(open(EVAL / "data/human/upload/questions.csv", encoding="utf-8")))
    bench = {}
    for f in ("data/test.jsonl", "data/test_files.jsonl"):
        for l in open(EVAL / f, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                bench[r["id"]] = r
    problems = []
    if {r["qid"] for r in page} != set(bench):
        problems.append("question ids differ between the scoring page and the test sets")
    for r in page:
        b = bench.get(r["qid"])
        if b and (r["question"] != b["question"] or r["reference"] != b["reference_answer"]):
            problems.append(f"{r['qid']}: question or reference answer differs")
        hist = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in (b or {}).get("messages", [])[:-1])
        if b and b.get("messages") and r["history"].strip() != hist.strip():
            problems.append(f"{r['qid']}: conversation history differs")
    if problems:
        sys.exit("STOP, the document would not match the benchmark:\n  " + "\n  ".join(problems[:20]))

    chunks = {}
    for p in sorted((ROOT / "backend/data").glob("*.jsonl")):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                c = json.loads(l)
                chunks[c["id"]] = c

    def source(cid):
        c = chunks[cid]
        if c.get("case_title") or c.get("kind") == "case":
            label = f"{c.get('case_title', '')}, {c.get('citation', '')}".strip(", ")
            if c.get("court"):
                label += f" ({c['court']})"
            text = c["text"].split("\n---\n", 1)[-1].strip()
        else:
            sec = f", Section {c['section_no']}" if c.get("section_no") else ""
            title = f" ({c['section_title']})" if c.get("section_title") else ""
            label = f"{c.get('act_title', '')}{sec}{title}"
            # the label already names the Act and section: drop the chunk's own heading lines
            lines = c["text"].strip().split("\n")
            act = (c.get("act_title") or "").strip()
            while len(lines) > 1 and ((act and lines[0].strip().startswith(act[:25])) or
                                      (len(lines[0]) < 140 and re.match(r"^(Section|ধারা)\s*[0-9০-৯]+\S*\s*([:.\-–].*)?$", lines[0].strip()))):
                lines.pop(0)
            text = "\n".join(lines).strip()
        return {"label": label, "text": text}

    def item(r):
        b = bench[r["qid"]]
        hist = [{"role": m["role"], "content": m["content"]} for m in b.get("messages", [])[:-1]]
        return {"id": r["qid"], "lang": "Bangla" if r["lang"] == "bn" else "English", "domain": r["domain"],
                "area": DOMAINS.get(r["domain"], r["domain"]), "type": TYPES.get(r["type"], r["type"]),
                "expected": EXPECTED[r["expected_route"]], "question": r["question"], "history": hist,
                "reference": r["reference"], "file": r["file"],
                "sources": [source(c) for c in b.get("gold_chunk_ids") or []]}

    law = [item(r) for r in page if r["test"] == "law"]
    law.sort(key=lambda x: (ORDER.index(x["domain"]) if x["domain"] in ORDER else 99, x["lang"], x["id"]))
    for i, x in enumerate(law, 1):
        x["no"] = f"A-{i:03d}"

    manifest = {json.loads(l)["file"]: json.loads(l) for l in open(EVAL / "data/files/manifest.jsonl", encoding="utf-8")}
    docs = {}
    for r in page:
        if r["test"] != "file":
            continue
        m = manifest[r["file"]]
        d = docs.setdefault(m["doc"], {"doc": m["doc"], "lang": "Bangla" if m["lang"] == "bn" else "English",
                                       "text": m["truth"], "formats": set(), "questions": []})
        d["formats"].add(m["format"])
        it = item(r)
        it["format"] = {"text": "typed file (PDF or Word)", "scan": "scanned PDF", "photo": "phone photo"}[m["format"]]
        d["questions"].append(it)
    files, n = [], 0
    for key in sorted(docs):
        d = docs[key]
        d["formats"] = sorted(d["formats"])
        d["questions"].sort(key=lambda x: (x["format"], x["id"]))
        for x in d["questions"]:
            n += 1
            x["no"] = f"B-{n:03d}"
        files.append(d)

    # ---- add-on sets (30 Nov 2026), not in the scoring page's export: numbered C-/D- here; human.py
    #      push-qreview-addons sends exactly these numbers, so the page and this document always agree.
    fmt_label = {"text": "typed file (PDF or Word)", "scan": "scanned PDF", "photo": "phone photo"}
    fo = [json.loads(l) for l in open(EVAL / "data/test_files_only.jsonl", encoding="utf-8") if l.strip()]
    prompt = fo[0]["question"]
    fo_expected = ("The user typed nothing and only attached the file, so the app sent: \"" + prompt + "\" "
                   "The question is written inside the file: the answer should answer it from Bangladesh law, citing the source.")
    fo_docs = {}
    for r in sorted(fo, key=lambda r: (r["doc"], ["text", "scan", "photo"].index(r["format"]))):
        m = manifest[r["file"]]
        d = fo_docs.setdefault(r["doc"], {"doc": r["doc"], "lang": "Bangla" if r["lang"] == "bn" else "English",
                                          "text": m["truth"], "file_question": r["file_question"], "questions": []})
        d["questions"].append({"id": r["id"], "lang": d["lang"], "domain": r["domain"],
                               "area": DOMAINS.get(r["domain"], r["domain"]), "type": TYPES["file_only"],
                               "expected": fo_expected, "question": r["question"], "history": [],
                               "reference": r["reference_answer"], "file": r["file"], "format": fmt_label[r["format"]],
                               "file_question": r["file_question"],
                               "sources": [source(c) for c in r["gold_chunk_ids"]]})
    fileonly, k = [fo_docs[x] for x in sorted(fo_docs)], 0
    for d in fileonly:
        for x in d["questions"]:
            k += 1
            x["no"] = f"C-{k:03d}"
    a_no = {x["id"]: x["no"] for x in law}
    bl = [json.loads(l) for l in open(EVAL / "data/test_banglish.jsonl", encoding="utf-8") if l.strip()]
    for r in bl:
        if r["source_id"] not in bench or bench[r["source_id"]]["question"] != r["source_question"]:
            sys.exit(f"STOP: Banglish {r['id']}: its source question {r['source_id']} differs from test.jsonl")
    bl.sort(key=lambda r: (ORDER.index(r["domain"]) if r["domain"] in ORDER else 99, a_no[r["source_id"]]))
    banglish = []
    for i, r in enumerate(bl, 1):
        banglish.append({"no": f"D-{i:03d}", "id": r["id"], "lang": "Banglish", "domain": r["domain"],
                         "area": DOMAINS.get(r["domain"], r["domain"]), "type": TYPES["banglish"],
                         "expected": EXPECTED[r["expected_route"]], "question": r["question"], "history": [],
                         "reference": r["reference_answer"], "file": "", "style": r["style"],
                         "twin_no": a_no[r["source_id"]], "twin_id": r["source_id"], "twin_question": r["source_question"],
                         "sources": [source(c) for c in r["gold_chunk_ids"]]})

    out = {"meta": {"generated": date.today().isoformat(), "questions": len(page) + len(fo) + len(bl),
                    "frozen": len(page), "law": len(law), "file": n, "documents": len(files),
                    "fileonly": len(fo), "fileonly_documents": len(fileonly), "banglish": len(bl),
                    "sha256": {"test.jsonl": sha(EVAL / "data/test.jsonl"),
                               "test_files.jsonl": sha(EVAL / "data/test_files.jsonl"),
                               "test_files_only.jsonl": sha(EVAL / "data/test_files_only.jsonl"),
                               "test_banglish.jsonl": sha(EVAL / "data/test_banglish.jsonl"),
                               "questions.csv (scoring page)": sha(EVAL / "data/human/upload/questions.csv")},
                    "areas": DOMAINS},
           "law": law, "files": files, "fileonly": fileonly, "banglish": banglish}
    path = Path(__file__).parent / "questions-review.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"OK: {len(page)} questions match the scoring page and the test sets "
          f"({len(law)} law, {n} file questions on {len(files)} documents); add-ons: {len(fo)} file-only "
          f"(C, {len(fileonly)} documents), {len(bl)} Banglish (D) -> {path}")


if __name__ == "__main__":
    main()
