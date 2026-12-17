"""
Human scoring of EVERY model and setting, shared through a Google Sheet + web page (HUMAN_GUIDE.md),
with Claude scoring the same answers and the 80B judge compared on them.

    python3 human.py export --model gemma         # CSVs for the Sheet -> data/human/upload/ (drag into Drive)
    python3 human.py pull                         # ratings from the AinSutro store (or: pull Ratings.csv) -> ratings.jsonl
    python3 human.py status                       # human progress + what Claude still has to score
    python3 human.py claude-batch --size 20       # next answers for Claude to score (prints them)
    python3 human.py claude-add claude_out.jsonl  # store Claude's scores (JSONL: key, correctness, ...)
    python3 human.py analyze                      # humans vs 80B judge vs Claude -> data/human/report.md

Design:
  - Unit of work = a "bundle": one question x one model, i.e. its 9 answers (3 effort x 3 technicality).
    The web app hands each bundle to one rater only; nobody gets an answer that is done or being done.
  - Questions get a fixed priority rank (seed 23, balanced over domain x language, special types spread out),
    so whatever has been rated so far is a fair sample. Every 20th question (rank 20, 40, ...) is rated by a
    second rater too (~5%), for human-human agreement.
  - Rubric = the 80B judge's prompt j1 (score.py): correctness 1-5, faithfulness 1-5|null,
    technicality_fit 1-5|null, language_ok, refused.
  - Claude scores exactly the answers humans scored, plus the same question x setting for the other models.
Uses only the Python standard library, plus helpers from score.py and gold.py.
"""
import argparse
import csv
import hashlib
import json
import math
import random
import sys
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import score as S  # noqa: E402
import gold as G   # noqa: E402

OUT = HERE / "data" / "human"
UPLOAD = OUT / "upload"
RUNS = HERE / "runs"
MODELS = {"gemma": "B0/gemma", "qwen3-30b": "B0/qwen3-30b", "qwen3-next-80b": "B0/qwen3-next-80b"}
MODEL_ORDER = list(MODELS)
SELF_MODEL = "qwen3-next-80b"
AFTER = {"gemma": "E3/gemma"}          # after fine-tuning (fine-tuned search + model), rated next to B0
TESTS = (("law", HERE / "data" / "test.jsonl", ""), ("file", HERE / "data" / "test_files.jsonl", "-files"))
EFFORTS, TECHS = ["low", "mid", "high"], ["low", "auto", "high"]
METRICS = ["correctness", "faithfulness", "technicality_fit"]
OVERLAP_EVERY = 20
SEED = 23
CELL_LIMIT = 49000                     # Google Sheets: 50,000 chars per cell
PART_BYTES = 7_000_000                 # answers CSVs are split into parts below ~8 MB


# ---------------------------------------------------------------- helpers
def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")      # Apps Script's Utilities.parseCsv wants \n
        w.writerow(header)
        for r in rows:
            w.writerow(["" if v is None else v for v in r])


def cell(v):
    v = "" if v is None else str(v).replace("\r\n", "\n").replace("\r", "\n")
    if len(v) > CELL_LIMIT:
        print(f"warning: text cut to {CELL_LIMIT} chars (was {len(v)})")
        v = v[:CELL_LIMIT]
    return v


def history_text(q):
    """Earlier turns of a follow-up question, as plain text."""
    msgs = q.get("messages") or []
    if isinstance(msgs, str):
        return msgs
    return "\n".join(f"{m.get('role', '?').upper()}: {m.get('content', '')}" for m in msgs
                     if m.get("content") != q.get("question"))


def load_questions():
    """qid -> question record (+ test name), for both test sets."""
    out = {}
    for name, path, _ in TESTS:
        for qid, q in S.load_test(path).items():
            out[qid] = {**q, "_test": name}
    return out


def addon_answers(model, variant):
    """key -> answer for a model's add-on runs (file-only C-..., Banglish D-...) of B0 or E3."""
    out = {}
    for _, _, suffix in ADDON_TESTS:
        p = RUNS / f"{variant}/{model}{suffix}" / "answers.jsonl"
        if p.exists():
            out.update({a["key"]: a for a in S.read_jsonl(p)})
    return out


def all_questions():
    """load_questions() plus the add-on sets (kept out of load_questions so the priority ranks don't move)."""
    out = load_questions()
    for name, path, _ in ADDON_TESTS:
        out.update({qid: {**q, "_test": name} for qid, q in S.load_test(path).items()})
    return out


def priority(questions):
    """Fixed order of all questions; special types and domain x language cells spread round-robin."""
    rng = random.Random(SEED)

    def cell_of(qid):
        q = questions[qid]
        t = q.get("type", "generated")
        if t not in ("generated", None, ""):
            return ("special", t)
        return (q["_test"], q.get("domain") or "-", q.get("lang") or "-")
    order = G.pick_balanced(sorted(questions), cell_of, len(questions), rng)
    return {qid: n for n, qid in enumerate(order, 1)}


def run_answers(model, runs=MODELS):
    """key -> answer for a model's law + file runs (whatever exists)."""
    out = {}
    for _, _, suffix in TESTS:
        if model not in runs:
            break
        p = RUNS / (runs[model] + suffix) / "answers.jsonl"
        if p.exists():
            for a in S.read_jsonl(p):
                out[a["key"]] = a
    return out


def setting(a):
    return a["settings"]["effort"], a["settings"]["technicality"]


def source_label(s):
    if s.get("kind") == "case":
        return f"{s.get('caseTitle', '')} ({s.get('citation', '')})"
    sec = f", s. {s['section']}" if s.get("section") else ""
    return f"{s.get('act', '')}{sec}"


# ---------------------------------------------------------------- export
def export(args):
    questions = load_questions()
    rank = priority(questions)
    UPLOAD.mkdir(parents=True, exist_ok=True)

    qrows = []
    for qid in sorted(questions, key=rank.get):
        q = questions[qid]
        truth = S.file_truth(q["file"]) if q.get("file") else ""
        qrows.append([qid, rank[qid], int(rank[qid] % OVERLAP_EVERY == 0), q["_test"], q.get("lang", ""),
                      q.get("domain", ""), q.get("type", "generated"), q.get("expected_route", "law"),
                      q.get("file") or "", cell(history_text(q)), cell(q["question"]),
                      cell(q.get("reference_answer") or "(none)"), cell(truth or "")])
    write_csv(UPLOAD / "questions.csv",
              ["qid", "rank", "overlap", "test", "lang", "domain", "type", "expected_route", "file", "history",
               "question", "reference", "file_truth"], qrows)
    print(f"questions.csv: {len(qrows)} questions, {sum(r[2] for r in qrows)} double-rated (every {OVERLAP_EVERY}th)")

    ch = S.chunks()
    used = set()
    for model in args.model:
        ans = run_answers(model)
        want = {(qid, e, t) for qid in questions for e in EFFORTS for t in TECHS}
        have = {(a["id"], *setting(a)) for a in ans.values() if a.get("reply")}
        missing = want - have
        if missing and not args.allow_partial:
            by_test = Counter(questions[m[0]]["_test"] for m in missing)
            sys.exit(f"{model}: {len(missing)} answers missing ({dict(by_test)}); the run isn't finished. "
                     "Export it when it is (or --allow-partial for a test).")
        rows = []
        for a in sorted(ans.values(), key=lambda a: (rank.get(a["id"], 10**6), EFFORTS.index(setting(a)[0]),
                                                     TECHS.index(setting(a)[1]))):
            if a["id"] not in questions or not a.get("reply"):
                continue
            srcs = []
            for s in a.get("sources", []):
                srcs.append({"id": s["id"], "label": source_label(s), "kind": s.get("kind", "act")})
                used.add(s["id"])
            route = a.get("route") or {}
            route_txt = route.get("type", "") + (": " + ", ".join(d.get("label", d.get("id", ""))
                                                                  for d in route.get("domains", []))
                                                 if route.get("domains") else "")
            e, t = setting(a)
            rows.append([a["key"], a["id"], model, (a.get("meta") or {}).get("modelLabel", model), e, t,
                         route_txt, cell(a.get("corrected") or ""), cell(a["reply"]),
                         json.dumps(srcs, ensure_ascii=False), a.get("file") or ""])
        # parts under PART_BYTES (Drive upload limit from Claude Code is 10 MB; also keeps each Sheet import short),
        # split only between questions so a question's 9 answers stay together and in order
        for old in UPLOAD.glob(f"answers-{model}*.csv"):
            old.unlink()
        head = ["key", "qid", "model", "model_label", "effort", "technicality", "route", "corrected", "reply",
                "sources", "file"]
        parts, part, size = [], [], 0
        for i, r in enumerate(rows):
            new_q = i == 0 or r[1] != rows[i - 1][1]
            if new_q and part and size > PART_BYTES:
                parts.append(part)
                part, size = [], 0
            part.append(r)
            size += sum(len(str(v).encode()) for v in r) + 30
        if part:
            parts.append(part)
        for n, p in enumerate(parts, 1):
            write_csv(UPLOAD / f"answers-{model}-{n}.csv", head, p)
        print(f"answers-{model}-1..{len(parts)}.csv: {len(rows)} answers, {len({r[1] for r in rows})} questions, "
              f"{len(rows) // 9 if rows else 0} bundles")

    # chunks: everything any exported model cited (the sheet appends only new ids)
    prev = UPLOAD / "chunks.csv"
    if prev.exists():
        with open(prev, encoding="utf-8", newline="") as f:
            used |= {r["id"] for r in csv.DictReader(f)}
    missing_chunks = sorted(i for i in used if i not in ch)
    write_csv(prev, ["id", "text"], [[i, cell(ch[i].get("text", ""))] for i in sorted(used) if i in ch])
    print(f"chunks.csv: {len(used) - len(missing_chunks)} chunks"
          + (f" ({len(missing_chunks)} cited ids not in the database: {missing_chunks[:3]})" if missing_chunks else ""))
    print(f"-> {UPLOAD}/  Drag these files into the Drive folder 'Gold Judge', then AinSutro -> Import files from Gold Judge folder in the Sheet.")


# ---------------------------------------------------------------- ratings in
def boolish(v, default):
    if v in (None, ""):
        return default
    return str(v).strip().lower() in ("1", "true", "yes", "y")


def score_or_none(v):
    if v in (None, "", "null", "n/a", "na", "NA"):
        return None
    v = int(round(float(v)))
    if not 1 <= v <= 5:
        raise ValueError(f"score {v} not in 1-5")
    return v


def clean(r, rater):
    out = {"key": r["key"].strip(), "rater": rater,
           "correctness": score_or_none(r.get("correctness")),
           "faithfulness": score_or_none(r.get("faithfulness")),
           "technicality_fit": score_or_none(r.get("technicality_fit")),
           "language_ok": boolish(r.get("language_ok"), True), "refused": boolish(r.get("refused"), False),
           "note": (r.get("note") or r.get("reason") or "").strip(), "time": r.get("time", "")}
    if out["correctness"] is None:
        raise ValueError("correctness is required")
    return out


def all_answers():
    """key -> (model, answer) for every model run on disk."""
    out = {}
    for m in MODELS:
        for runs in (MODELS, AFTER):
            for k, a in run_answers(m, runs).items():
                out[k] = (m, a)
        for variant, runs in (("B0", MODELS), ("E3", AFTER)):
            if m in runs:
                out.update({k: (m, a) for k, a in addon_answers(m, variant).items()})
    return out


def pseudonym(rater):
    """Rater ids in the repo are anonymous: r-<hash of the Google email>. Names/emails stay in the private Sheet."""
    return "r-" + hashlib.sha256(rater.strip().lower().encode()).hexdigest()[:10]


def fetch_ratings():
    """All rows of the Sheet's Ratings tab, straight from the AinSutro store (data/human/api.json, not committed)."""
    cfg = json.loads((OUT / "api.json").read_text(encoding="utf-8"))
    req = urllib.request.Request(cfg["url"], data=json.dumps({"secret": cfg["secret"], "action": "admin_ratings"}).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:     # follows Google's redirect to the result
        out = json.loads(r.read())
    if out.get("error"):
        sys.exit("store refused: " + out["error"])
    return out["result"]


def store_call(action, data=None, timeout=360):
    """One admin call to the AinSutro store (data/human/api.json, not committed)."""
    cfg = json.loads((OUT / "api.json").read_text(encoding="utf-8"))
    body = {"secret": cfg["secret"], "action": action, "data": data or {}}
    for attempt in range(3):
        try:
            req = urllib.request.Request(cfg["url"], data=json.dumps(body, ensure_ascii=False).encode(),
                                         headers={"content-type": "text/plain;charset=utf-8"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                out = json.loads(r.read())
            break
        except Exception as e:  # noqa: BLE001 (Google sometimes answers 500 once; the import skips rows already in)
            if attempt == 2:
                raise
            print(f"  store call failed ({e}); retrying")
    if out.get("error"):
        sys.exit("store refused: " + out["error"])
    return out["result"]


def push(args):
    """Send the exported CSVs straight to the store (instead of the Drive folder), then build the queue."""
    names = ["questions.csv", "chunks.csv"] + sorted(p.name for p in UPLOAD.glob("answers-*.csv")
                                                    if not args.model or any(p.name.startswith(f"answers-{m}-") for m in args.model))
    for name in names:
        p = UPLOAD / name
        if not p.exists():
            sys.exit(f"missing {p}: run export first")
        with open(p, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
        head, body = rows[0], rows[1:]
        added, part, size = 0, [], 0
        for i, r in enumerate(body + [None]):
            if r is not None:
                part.append(r)
                size += sum(len(v.encode()) for v in r) + 20
            if part and (r is None or size > 1_500_000):
                res = store_call("admin_import_rows", {"name": name.split("-")[0].replace(".csv", ""), "rows": [head] + part})
                if res.get("left"):
                    sys.exit(f"{name}: the store stopped early ({res}); run push again (rows already in are skipped)")
                added += res["added"]
                part, size = [], 0
        print(f"{name}: {len(body)} rows, {added} new")
    print("new questions in the queue:", store_call("admin_build_queue")["added"])


def push_qreview(args):
    """Questions rating (29 Nov): send the 441 questions' review data (number A-001…/B-001…, area, type, expected
    behaviour, source texts) from the expert-review document's data file to the store, then build its queue.
    The question texts themselves are the scoring page's (Questions tab); make_data.py has checked they match."""
    data = json.loads((HERE / "expert_review" / "questions-review.json").read_text(encoding="utf-8"))
    items = list(data["law"]) + [q for d in data["files"] for q in d["questions"]]
    head = ["qid", "no", "area", "type_label", "expected", "sources"]
    rows = []
    for x in items:
        budget, srcs = CELL_LIMIT - 2000, []
        for s in x.get("sources") or []:
            t = s["text"][: max(0, budget - len(s["label"]) - 40)]
            budget -= len(t) + len(s["label"]) + 40
            srcs.append({"label": s["label"], "text": t + (" …" if len(t) < len(s["text"]) else "")})
        typ = x["type"] + (f" · {x['format']}" if x.get("format") else "")
        rows.append([x["id"], x["no"], x["area"], typ, x["expected"], json.dumps(srcs, ensure_ascii=False)])
    added, part, size = 0, [], 0
    for r in rows + [None]:
        if r is not None:
            part.append(r)
            size += sum(len(v.encode()) for v in r) + 20
        if part and (r is None or size > 1_500_000):
            res = store_call("admin_import_rows", {"name": "qreview", "rows": [head] + part})
            if res.get("left"):
                sys.exit(f"the store stopped early ({res}); run push-qreview again (rows already in are skipped)")
            added += res["added"]
            part, size = [], 0
    print(f"questions rating: {len(rows)} questions, {added} new; queue +{store_call('admin_qbuild')['added']}")


def push_qreview_addons(args):
    """Questions rating, add-on sets (30 Nov 2026): C-001… file-only items (question written inside the file,
    nothing typed; File section) and D-001… Banglish questions (Law section, group "Other"). Numbers, areas, types and
    sources come from expert_review/questions-review.json (make_data.py), the same data as the Word document.
    Sends their Questions rows (same columns as export's questions.csv, rank 10001+/20001+, no double rating; for
    Banglish the Bangla-script twin is stored as the page's Bangla translation) and QReview rows, then builds the
    queue. Rows already in the store are skipped. Answer rating, A/B numbers and export are not touched."""
    data = json.loads((HERE / "expert_review" / "questions-review.json").read_text(encoding="utf-8"))
    sets = {"fileonly": [(d, x) for d in data["fileonly"] for x in d["questions"]], "banglish": [(None, x) for x in data["banglish"]]}
    want = ["fileonly", "banglish"] if args.set == "all" else [args.set]
    tests = {"fileonly": S.load_test(HERE / "data" / "test_files_only.jsonl"), "banglish": S.load_test(HERE / "data" / "test_banglish.jsonl")}
    qhead = ["qid", "rank", "overlap", "test", "lang", "domain", "type", "expected_route", "file", "history",
             "question", "reference", "file_truth", "question_tr", "reference_tr"]
    qrows, rrows = [], []
    for name in want:
        for n, (doc, x) in enumerate(sets[name], 1):
            q = tests[name][x["id"]]
            if q["question"] != x["question"] or q["reference_answer"] != x["reference"]:
                sys.exit(f"{x['id']}: questions-review.json differs from the test set (run expert_review/make_data.py)")
            if name == "fileonly":
                qrows.append([q["id"], 10000 + n, 0, "file", q["lang"], q["domain"], q["type"], q["expected_route"],
                              q["file"], "", cell(q["question"]), cell(q["reference_answer"]),
                              cell(S.file_truth(q["file"]) or ""), "", ""])
                typ = "Question written inside the file (nothing typed) · " + x["format"]
            else:
                qrows.append([q["id"], 20000 + n, 0, "law", "banglish", q["domain"], "banglish", q["expected_route"],
                              "", "", cell(q["question"]), cell(q["reference_answer"]), "",
                              cell(q["source_question"]), ""])
                typ = x["type"] + f" · same question in Bangla script: {x['twin_no']}"
            rrows.append([x["id"], x["no"], x["area"], typ, x["expected"], json.dumps(x["sources"], ensure_ascii=False)])
    if args.dry:
        print(f"dry run: {len(qrows)} questions ({', '.join(want)}): first {rrows[0][:4]}, last {rrows[-1][:4]}")
        return
    a = store_call("admin_import_rows", {"name": "questions", "rows": [qhead] + qrows})
    b = store_call("admin_import_rows", {"name": "qreview", "rows": [["qid", "no", "area", "type_label", "expected", "sources"]] + rrows})
    if a.get("left") or b.get("left"):
        sys.exit(f"the store stopped early ({a}, {b}); run push-qreview-addons again (rows already in are skipped)")
    print(f"add-on questions ({', '.join(want)}): {len(qrows)} items, questions +{a['added']}, qreview +{b['added']}; "
          f"queue +{store_call('admin_qbuild')['added']}")


ADDON_TESTS = (("fileonly", HERE / "data" / "test_files_only.jsonl", "-fileonly"),
               ("banglish", HERE / "data" / "test_banglish.jsonl", "-banglish"))


def answer_row(a, model, used):
    """One Answers row, exactly as export() writes it (same columns, same route text and source labels)."""
    srcs = []
    for s in a.get("sources", []):
        srcs.append({"id": s["id"], "label": source_label(s), "kind": s.get("kind", "act")})
        used.add(s["id"])
    route = a.get("route") or {}
    route_txt = route.get("type", "") + (": " + ", ".join(d.get("label", d.get("id", "")) for d in route.get("domains", []))
                                         if route.get("domains") else "")
    e, t = setting(a)
    return [a["key"], a["id"], model, (a.get("meta") or {}).get("modelLabel", model), e, t,
            route_txt, cell(a.get("corrected") or ""), cell(a["reply"]), json.dumps(srcs, ensure_ascii=False), a.get("file") or ""]


def push_addons(args):
    """Answer rating, add-on sets (3 Dec 2026): the B0 answers (with RAG, 9 settings) of all 3 models on the file-only
    (C-001…) and Banglish (D-001…) questions, B0/<model>-fileonly and B0/<model>-banglish = 3 x 648 answers. Their
    questions are already in the store (push-qreview-addons, ranks 10001+/20001+, so in each group they come after
    the original questions, as in the Questions rating). Refuses unless every model has all 9 answers of every add-on
    question. Sends the cited chunks, then the answers (each question x model's 9 rows together, as the queue needs),
    then builds the queue and checks it grew by exactly 72 questions x 3 models. Rows already in the store are skipped;
    existing answers, ratings and the queue's old rows are not touched. N0 (no RAG) is judged by the 80B only."""
    head = ["key", "qid", "model", "model_label", "effort", "technicality", "route", "corrected", "reply", "sources", "file"]
    rows, used, qids = [], set(), []
    for name, path, suffix in ADDON_TESTS:
        test = S.load_test(path)
        qids += list(test)
        for model in MODEL_ORDER:
            p = RUNS / (MODELS[model] + suffix) / "answers.jsonl"
            ans = {(a["id"], *setting(a)): a for a in S.read_jsonl(p)} if p.exists() else {}
            missing = [(q, e, t) for q in test for e in EFFORTS for t in TECHS if not (ans.get((q, e, t)) or {}).get("reply")]
            if missing:
                sys.exit(f"{model} {name}: {len(missing)} of {len(test) * 9} answers missing (first {missing[0]}); not sending anything")
            for q in test:
                for e in EFFORTS:
                    for t in TECHS:
                        rows.append(answer_row(ans[(q, e, t)], model, used))
    if len({r[0] for r in rows}) != len(rows):
        sys.exit("duplicate answer keys; not sending anything")
    ch = S.chunks()
    missing_chunks = sorted(i for i in used if i not in ch)
    crow = [[i, cell(ch[i].get("text", ""))] for i in sorted(used) if i in ch]
    want_bundles = len(qids) * len(MODEL_ORDER)
    print(f"add-on answers: {len(rows)} rows = {len(qids)} questions x {len(MODEL_ORDER)} models x 9 settings "
          f"({want_bundles} bundles); {len(crow)} cited chunks"
          + (f"; {len(missing_chunks)} cited ids not in the database: {missing_chunks[:3]}" if missing_chunks else ""))
    if args.dry:
        print("dry run: first", rows[0][:7], "\n         last ", rows[-1][:7])
        return
    for tab_name, hd, body in (("chunks", ["id", "text"], crow), ("answers", head, rows)):
        added, part, size = 0, [], 0
        for r in body + [None]:
            if r is not None:
                part.append(r)
                size += sum(len(str(v).encode()) for v in r) + 20
            if part and (r is None or size > 1_500_000):
                res = store_call("admin_import_rows", {"name": tab_name, "rows": [hd] + part})
                if res.get("left"):
                    sys.exit(f"{tab_name}: the store stopped early ({res}); run push-addons again (rows already in are skipped)")
                added += res["added"]
                part, size = [], 0
        print(f"{tab_name}: {len(body)} rows, {added} new")
    q = store_call("admin_build_queue")["added"]
    print(f"new bundles in the queue: {q} (expected {want_bundles} on the first push)")
    if q != want_bundles:
        print("CHECK: the queue did not grow by the expected number (already pushed before? questions missing in the store?)")


def push_after(args):
    """Send the after-fine-tuning answers (AFTER runs) and attach them to the existing bundles (17 Dec), so a rater
    scores before and after together. Refuses unless every question has all 9 settings. Existing rows, ratings and
    claims are not touched."""
    questions = load_questions()
    rank = priority(questions)
    rows, used = [], set()
    for model in AFTER:
        ans = {(a["id"], *setting(a)): a for a in run_answers(model, AFTER).values()}
        want = [(q, e, t) for q in sorted(questions, key=rank.get) for e in EFFORTS for t in TECHS]
        missing = [w for w in want if not (ans.get(w) or {}).get("reply")]
        if missing:
            sys.exit(f"{model}: {len(missing)} after answers missing (first {missing[0]}); not sending anything")
        rows += [answer_row(ans[w], model, used) for w in want]
        extra = {(a["id"], *setting(a)): a for a in addon_answers(model, "E3").values()}
        want = [(q, e, t) for _, path, _ in ADDON_TESTS for q in S.load_test(path) for e in EFFORTS for t in TECHS]
        missing = [w for w in want if not (extra.get(w) or {}).get("reply")]
        if missing:
            sys.exit(f"{model}: {len(missing)} add-on after answers missing (first {missing[0]}); not sending anything")
        rows += [answer_row(extra[w], model, used) for w in want]
    if len({r[0] for r in rows}) != len(rows) or not all(r[0].startswith("E3|") for r in rows):
        sys.exit("unexpected answer keys; not sending anything")
    ch = S.chunks()
    gone = sorted(i for i in used if i not in ch)
    crow = [[i, cell(ch[i].get("text", ""))] for i in sorted(used) if i in ch]
    bundles = len(rows) // 9
    print(f"after answers: {len(rows)} rows = {bundles} bundles; {len(crow)} cited chunks"
          + (f"; {len(gone)} cited ids not in the database: {gone[:3]}" if gone else ""))
    if args.dry:
        print("dry run: first", rows[0][:7], "\n         last ", rows[-1][:7])
        return
    head = ["key", "qid", "model", "model_label", "effort", "technicality", "route", "corrected", "reply", "sources", "file"]
    for tab_name, hd, body in (("chunks", ["id", "text"], crow), ("answers", head, rows)):
        added, part, size = 0, [], 0
        for r in body + [None]:
            if r is not None:
                part.append(r)
                size += sum(len(str(v).encode()) for v in r) + 20
            if part and (r is None or size > 1_500_000):
                res = store_call("admin_import_rows", {"name": tab_name, "rows": [hd] + part})
                if res.get("left"):
                    sys.exit(f"{tab_name}: the store stopped early ({res}); run push-after again")
                added += res["added"]
                part, size = [], 0
        print(f"{tab_name}: {len(body)} rows, {added} new")
    res = store_call("admin_attach_after")
    print(f"attached {res['attached']}; bundles with after answers {res['with_after']} (expected {bundles}); bad {res['bad'][:5]}")
    for model in AFTER:
        got = store_call("admin_audit", {"model": model}, timeout=600)
        md5 = lambda v: hashlib.md5(v.encode()).hexdigest()
        wrong = [r[0] for r in rows if r[2] == model and (got["answers"].get(r[0]) or [""])[0] != md5(r[8])]
        print(f"{model}: {sum(r[2] == model for r in rows)} after answers checked against the store, {len(wrong)} differ "
              f"{wrong[:3]}; queue rows {got['queue']['rows']}, bad {len(got['queue']['bad'])}")


def pull_qreviews():
    """Every keep/remove choice of the questions rating (rater ids anonymous) -> data/human/question_reviews.jsonl."""
    rows = store_call("admin_qratings")
    out = [{"time": r["time"], "rater": pseudonym(r["rater"]), "qid": r["qid"], "no": r["no"], "verdict": r["verdict"],
            "note": r["note"], "version": r["version"]} for r in rows if (r.get("rater") or "").strip()]
    G.write_jsonl(OUT / "question_reviews.jsonl", out)
    latest = {}
    for r in out:                       # the expert's latest choice per question counts
        latest[r["qid"]] = r["verdict"]
    print(f"questions rating: {len(out)} choices, {len(latest)} questions rated "
          f"({dict(Counter(latest.values()))}) -> {OUT}/question_reviews.jsonl")


def pull(args):
    if args.file:
        with open(args.file, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    else:
        rows = fetch_ratings()
    known = all_answers()
    good, bad = [], []
    for r in rows:
        try:
            if not (r.get("rater") or "").strip():
                raise ValueError("no rater")
            c = clean(r, pseudonym(r["rater"]))
            if c["key"] not in known:
                raise ValueError("unknown key")
            good.append(c)
        except (ValueError, KeyError, TypeError) as e:
            bad.append((r.get("key"), str(e)))
    OUT.mkdir(parents=True, exist_ok=True)
    G.write_jsonl(OUT / "ratings.jsonl", good)       # the sheet is the source of truth: replace, don't append
    print(f"pulled {len(good)} human ratings from {len(rows)} rows"
          + (f", skipped {len(bad)}: {bad[:5]}" if bad else "") + f" -> {OUT}/ratings.jsonl")
    print("raters:", dict(Counter(c["rater"] for c in good)))
    if not args.file:
        pull_qreviews()


def load_human():
    """(key, rater) -> rating; later rows win (a rater who went Back and re-rated)."""
    latest = {}
    for r in S.read_jsonl(OUT / "ratings.jsonl") if (OUT / "ratings.jsonl").exists() else []:
        latest[(r["key"], r["rater"])] = r
    return latest


def load_claude():
    latest = {}
    for r in S.read_jsonl(OUT / "claude.jsonl") if (OUT / "claude.jsonl").exists() else []:
        latest[r["key"]] = r
    return latest


# ---------------------------------------------------------------- Claude
def claude_todo(known=None):
    """Keys Claude must score: every human-rated answer + the same question x setting for the other models."""
    known = known or all_answers()
    human = load_human()
    done = load_claude()
    cells = {(known[k][1]["id"], *setting(known[k][1])) for k, _ in human if k in known}
    by_cell = defaultdict(list)
    for k, (m, a) in known.items():
        if a.get("reply"):
            by_cell[(a["id"], *setting(a))].append((MODEL_ORDER.index(m), k))
    rank = priority(load_questions())
    todo = []
    for c in sorted(cells, key=lambda c: (rank.get(c[0], 10**6), EFFORTS.index(c[1]), TECHS.index(c[2]))):
        todo += [k for _, k in sorted(by_cell[c], key=lambda x: (x[0], alias(x[1]))) if k not in done]
    return todo


def alias(key):
    """The id Claude sees: a key starts with B0 / E3, which would tell it before from after fine-tuning."""
    return "k-" + hashlib.sha256(key.encode()).hexdigest()[:16]


def claude_batch(args):
    known = all_answers()
    todo = claude_todo(known)
    if not todo:
        sys.exit("nothing for Claude to score (pull the human ratings first).")
    questions = all_questions()
    chunk = todo[: args.size]
    print(f"# Claude batch: {len(chunk)} of {len(todo)} answers still to score\n"
          "Score each answer with the j1 rubric (HUMAN_GUIDE.md). You don't see any human or judge scores.\n"
          "Output one JSON line per answer:\n"
          '{"key": "...", "correctness": 1-5, "faithfulness": 1-5 or null, "technicality_fit": 1-5 or null, '
          '"language_ok": true, "refused": false, "reason": "..."}\n')
    for k in chunk:
        m, a = known[k]
        q = questions[a["id"]]
        e, t = setting(a)
        print(f"=== {alias(k)}\n(expected handling: {q.get('expected_route', 'law')}"
              f"{', the user attached a file' if a.get('file') else ''}; language {q.get('lang')}; "
              f"technicality {t} = {S.TECH_HINT[t]}; effort {e})")
        h = history_text(q)
        if h:
            print("EARLIER CONVERSATION:", h)
        print("QUESTION:", q["question"])
        print("REFERENCE ANSWER:", q.get("reference_answer") or "(none)")
        print("SOURCE EXCERPTS:", S.excerpts_for(a, S.CONFIG["judge"]["excerpt_chars"]))
        print(f"--- ANSWER:\n{a.get('reply') or ''}\n")


def claude_add(args):
    known = all_answers()
    real = {alias(k): k for k in known}
    good, bad = [], []
    for r in S.read_jsonl(args.file):
        try:
            c = clean({**r, "key": real.get(r["key"], r["key"])}, "claude")
            if c["key"] not in known:
                raise ValueError("unknown key")
            c["time"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            good.append(c)
        except (ValueError, KeyError, TypeError) as e:
            bad.append((r.get("key"), str(e)))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "claude.jsonl", "a", encoding="utf-8") as f:
        for c in good:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(f"claude: added {len(good)}" + (f", skipped {len(bad)}: {bad[:5]}" if bad else "")
          + f"; {len(claude_todo(known))} still to score")


# ---------------------------------------------------------------- status
def status(args):
    known = all_answers()
    human = load_human()
    keys = {k for k, _ in human}
    print(f"human ratings: {len(human)} (on {len(keys)} different answers), raters: "
          f"{dict(Counter(r for _, r in human))}")
    print("\nanswers rated by humans, per model (of answers on disk):")
    for m in MODELS:
        tot = sum(1 for k, (mm, _) in known.items() if mm == m)
        n = sum(1 for k in keys if k in known and known[k][0] == m)
        print(f"  {m:16s} {n:5d} / {tot}")
    twice = defaultdict(set)
    for k, r in human:
        twice[k].add(r)
    print(f"answers rated by 2+ people (agreement): {sum(len(v) >= 2 for v in twice.values())}")
    todo = claude_todo(known)
    print(f"\nClaude: {len(load_claude())} scored, {len(todo)} still to score "
          f"(~{len(todo) * 3 / 1000:.1f}M tokens at ~3k per answer)")


# ---------------------------------------------------------------- analyze
def judge80_by_key():
    h = S.judge_config_hash()
    out = {}
    for p in list(MODELS.values()) + list(AFTER.values()):
        for _, _, suffix in TESTS + ADDON_TESTS:
            f = RUNS / (p + suffix) / "judgments.jsonl"
            if f.exists():
                for j in S.read_jsonl(f):
                    if j.get("judge") == h and "error" not in j:
                        out[j["key"]] = j
    return out


def analyze(args):
    known = all_answers()
    human = load_human()
    claude = load_claude()
    j80 = judge80_by_key()
    model_of = {k: m for k, (m, _) in known.items()}
    qid_of = {k: a["id"] for k, (_, a) in known.items()}
    set_of = {k: setting(a) for k, (_, a) in known.items()}
    models = [m for m in MODEL_ORDER if any(model_of.get(k) == m for k, _ in human)]
    L = ["# Human scoring report\n",
         f"Human ratings: {len(human)} on {len({k for k, _ in human})} answers; Claude: {len(claude)}; "
         f"80B judge `{S.judge_config_hash()}`: {len(j80)} answers judged.\n"]
    res = {"judge_hash": S.judge_config_hash(), "metrics": {}}

    # coverage
    L.append("## Coverage (answers with at least one human rating)\n\n| model | "
             + " | ".join(f"{e}/{t}" for e in EFFORTS for t in TECHS) + " | total |\n|" + "---|" * 11)
    rated = {k for k, _ in human if k in known}
    for m in models:
        c = Counter(set_of[k] for k in rated if model_of[k] == m)
        L.append(f"| {m} | " + " | ".join(str(c[(e, t)]) for e in EFFORTS for t in TECHS) + f" | {sum(c.values())} |")

    for met in METRICS:
        R = res["metrics"][met] = {}
        hs = defaultdict(dict)                      # key -> rater -> score
        for (k, rater), r in human.items():
            if r.get(met) is not None and k in known:
                hs[k][rater] = r[met]
        gold = {k: sum(v.values()) / len(v) for k, v in hs.items() if v}
        if not gold:
            continue
        L.append(f"\n## {met}\n")

        # 1) human-human agreement (answers rated by 2+ people; first two raters)
        pairs = [tuple(v[r] for r in sorted(v)[:2]) for v in hs.values() if len(v) >= 2]
        if pairs:
            xs, ys = zip(*pairs)
            R["humans"] = {"n": len(pairs), "kappa": G.qwk(xs, ys),
                           "exact": sum(x == y for x, y in pairs) / len(pairs),
                           "within1": sum(abs(x - y) <= 1 for x, y in pairs) / len(pairs)}
            h = R["humans"]
            L.append("### Agreement between human raters\n\n| n | weighted κ | exact | within 1 |\n|---|---|---|---|\n"
                     f"| {h['n']} | {G.f2(h['kappa'])} | {h['exact']:.0%} | {h['within1']:.0%} |")

        # 2) judges vs human
        judges = {"80B judge": {k: j.get(met) for k, j in j80.items()},
                  "Claude": {k: r.get(met) for k, r in claude.items()}}
        L.append("\n### Judges vs humans (human score = mean of the raters)\n\n"
                 "| judge | n | Spearman ρ | weighted κ | mean diff (judge − human) | MAE |\n|---|---|---|---|---|---|")
        R["judges"] = {}
        for name, js in judges.items():
            both = [(js[k], gold[k], k) for k in gold if js.get(k) is not None]
            if len(both) < 3:
                L.append(f"| {name} | {len(both)} | | | | |")
                continue
            jv, gv, _ = zip(*both)
            d = [x - y for x, y in zip(jv, gv)]
            row = {"n": len(both), "spearman": G.spearman(list(jv), list(gv)),
                   "kappa": G.qwk(list(jv), [min(5, max(1, int(math.floor(g + 0.5)))) for g in gv]),
                   "mean_diff": sum(d) / len(d), "mae": sum(map(abs, d)) / len(d)}
            by_q = defaultdict(list)
            for x, y, k in both:
                by_q[qid_of[k]].append((x - y, model_of[k] == SELF_MODEL))

            def self_bias(groups):
                s = [d for g in groups for d, own in g if own]
                o = [d for g in groups for d, own in g if not own]
                return None if not s or not o else sum(s) / len(s) - sum(o) / len(o)
            groups = list(by_q.values())
            row["self_bias"], row["self_bias_ci"] = self_bias(groups), G.boot(groups, self_bias)
            row["diff_by_model"] = {}
            for mo in models:
                v = [x - y for x, y, k in both if model_of[k] == mo]
                row["diff_by_model"][mo] = sum(v) / len(v) if v else None
            R["judges"][name] = row
            L.append(f"| {name} | {row['n']} | {G.f2(row['spearman'])} | {G.f2(row['kappa'])} | "
                     f"{row['mean_diff']:+.2f} | {row['mae']:.2f} |")
        if R["judges"]:
            L.append(f"\n### Self-preference: does a judge over-rate the {SELF_MODEL} answers?\n\n"
                     "bias = mean(judge − human) on the 80B's answers − mean(judge − human) on the others; "
                     "95% CI by resampling questions. Empty until humans have rated 80B answers.\n\n"
                     "| judge | " + " | ".join(f"judge − human on {mo}" for mo in models)
                     + " | self-bias [95% CI] |\n|" + "---|" * (len(models) + 2))
            for name, row in R["judges"].items():
                L.append(f"| {name} | " + " | ".join(G.f2(row["diff_by_model"][mo]) for mo in models)
                         + f" | {G.f2(row['self_bias'])}{G.ci2(row['self_bias_ci'])} |")

        # 3) model means, on the PAIRED set: question x setting cells that humans rated for every model shown
        cells = defaultdict(dict)
        for k in gold:
            cells[(qid_of[k], *set_of[k])][model_of[k]] = k
        paired = {c: v for c, v in cells.items() if all(m in v for m in models)}
        sources = [("humans", gold)] + [(n, {k: v for k, v in js.items() if v is not None})
                                        for n, js in judges.items()]
        L.append(f"\n### Model means on the same answers ({len(paired)} question×setting cells rated for all of "
                 f"{', '.join(models)}), 95% CI over questions\n\n| source | " + " | ".join(models) + " |\n|"
                 + "---|" * (len(models) + 1))
        R["ranking"] = {}
        for name, src in sources:
            row, R["ranking"][name] = [], {}
            for mo in models:
                by_q = defaultdict(list)
                for c, v in paired.items():
                    if src.get(v[mo]) is not None:
                        by_q[c[0]].append(src[v[mo]])
                groups = list(by_q.values())
                mean = G.mean_of_groups(groups)
                ci = G.boot(groups, G.mean_of_groups) if groups else None
                R["ranking"][name][mo] = {"mean": mean, "ci": ci, "n": sum(map(len, groups))}
                row.append(f"{G.f2(mean)}{G.ci2(ci)}")
            L.append(f"| {name} | " + " | ".join(row) + " |")

        # 4) human means by setting, per model (all rated answers)
        L.append(f"\n### Human means by setting ({met})\n\n| model | "
                 + " | ".join([f"effort {e}" for e in EFFORTS] + [f"tech {t}" for t in TECHS]) + " |\n|" + "---|" * 7)
        for mo in models:
            cellsv = []
            for i, val in enumerate(EFFORTS + TECHS):
                pos = 0 if i < 3 else 1
                v = [g for k, g in gold.items() if model_of[k] == mo and set_of[k][pos] == val]
                cellsv.append(f"{G.f2(sum(v) / len(v) if v else None)} (n={len(v)})")
            L.append(f"| {mo} | " + " | ".join(cellsv) + " |")

    (OUT / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (OUT / "report.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print("\n".join(L))
    print(f"\n-> {OUT}/report.md")


# ---------------------------------------------------------------- cli
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("export")
    p.add_argument("--model", action="append", choices=list(MODELS), required=True)
    p.add_argument("--allow-partial", action="store_true", help="export an unfinished run (testing only)")
    p = sub.add_parser("pull")
    p.add_argument("file", nargs="?", help="the Sheet's Ratings tab saved as CSV (default: fetch it from the store)")
    p = sub.add_parser("push", help="send the exported CSVs straight to the store (no Drive upload)")
    p.add_argument("--model", action="append", choices=list(MODELS), help="only this model's answers (default: all exported)")
    sub.add_parser("push-qreview", help="questions rating: send the review data of the 441 questions to the store")
    p = sub.add_parser("push-qreview-addons", help="questions rating: add the add-on sets (C-001… file-only, D-001… Banglish)")
    p.add_argument("--set", choices=["all", "fileonly", "banglish"], default="all")
    p.add_argument("--dry", action="store_true", help="build the rows and print a sample, send nothing")
    p = sub.add_parser("push-addons", help="answer rating: add the add-on B0 answers (file-only C, Banglish D; 3 models x 648)")
    p.add_argument("--dry", action="store_true", help="build and check the rows, send nothing")
    p = sub.add_parser("push-after", help="answer rating: add the after-fine-tuning answers next to the before ones")
    p.add_argument("--dry", action="store_true", help="build and check the rows, send nothing")
    sub.add_parser("status")
    p = sub.add_parser("claude-batch")
    p.add_argument("--size", type=int, default=20)
    p = sub.add_parser("claude-add")
    p.add_argument("file")
    sub.add_parser("analyze")
    a = ap.parse_args()
    {"export": export, "push": push, "push-qreview": push_qreview, "push-qreview-addons": push_qreview_addons, "push-addons": push_addons, "push-after": push_after, "pull": pull, "status": status, "claude-batch": claude_batch, "claude-add": claude_add,
     "analyze": analyze}[a.cmd](a)


if __name__ == "__main__":
    main()
