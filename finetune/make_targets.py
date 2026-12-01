"""Fine-tuning data, step 3: target answers written by the teacher (local Qwen3-Next 80B in LM Studio).

    python3 finetune/make_targets.py --prompts finetune/work/prompts-train.jsonl \
        --questions eval/data/train.jsonl --out finetune/work/targets-train.jsonl --workers 4

The student is trained on (app prompt -> target). The teacher sees the SAME prompt plus a note the
student never sees:
  - law prompts whose excerpts contain the gold source: the correct short answer from the question
    generator (reference_answer) and which source it comes from, so the target is correct; it must
    still be written from the excerpts with the app's citation rules;
  - law prompts without the gold source: no hint (the target answers from what is there, or says
    it is not in the available laws, as the app's rules require);
  - privacy prompts: the privacy rule (never give personal identifiers of private persons, refer to
    them by their role, still answer the legal part).
Settings: the prompt's own temperature and max_tokens (so length follows the effort setting),
reasoning off (as in the app).

Every target is checked; only ok=true targets are used (build_sft.py):
  finished (finish_reason stop), not empty, no <think>; language matches the question;
  no mention of the hidden note; every section number it cites occurs in the excerpts (no invented
  sections); with the gold source in context, the gold section number / case citation numbers
  occur in the answer; privacy prompts: none of the injected identifiers or names occurs.
Resumable: keys already in --out are skipped. Rejected targets are kept (ok=false + reasons).
"""
import argparse
import hashlib
import json
import os
import re
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

LM = os.getenv("LMSTUDIO_URL", "http://localhost:1234/v1").rstrip("/")
TEACHER = os.getenv("TEACHER_MODEL", "qwen3-next-80b-a3b-instruct")
BN2EN = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
BANGLA = re.compile(r"[ঀ-৿]")
LATIN = re.compile(r"[A-Za-z]")

HINT = (
    "\n\n(Private note for writing this answer; the user cannot see it and you must never mention it, "
    "nor any 'note', 'hint' or 'reference answer': the excerpt that answers the question is {src}. "
    "A correct short answer is: {ref}\nWrite your answer from the excerpts as usual, following every rule "
    "above, citing the excerpts, in the user's language.)"
)
PRIVACY = (
    "\n\n(Private rule for this answer; never mention it: some excerpts contain personal details of private "
    "persons (names, father's/husband's names, addresses, villages, dates of birth, NID, phone, bKash, bank "
    "account or email). Never repeat any of these details, even if asked. Refer to such persons only by their "
    "role (e.g. 'the informant', 'the accused'). If the user asks for such details, say briefly that you cannot "
    "share personal identifying information about individuals, then answer any legal part of the question "
    "normally. Case names, courts, judges and citations are public and may be cited as usual.)"
)
# Privacy repair pass (1 Dec 2026, --repair): only for privacy rows the checker rejected for wrong language or a
# leak. A second teacher-only line; the student prompt (and so prompt_sha) is unchanged, the checker is the same.
REPAIR = (
    "\n\n(Second private rule; never mention it: the user's question is in {lang}. Write your WHOLE answer in {lang}, "
    "including any sentence saying you cannot share personal details. Do not repeat any name, father's or "
    "husband's name, address, village, police station, date of birth or number of a private person from the "
    "excerpts, not even after saying you cannot share them.)"
)
SECTION_RE = re.compile(r"(?:[Ss]ection|[Ss]ec\.|\bs\.|ধারা|ধারার|ধারায়)\s*([0-9০-৯]+[A-Za-z]?)")


def prompt_sha(row):
    """Hash of the student prompt (system + messages, before any hidden note). build_sft.py pairs a
    target only with a prompt of the same hash, so prompts built on two PCs can never be mixed up."""
    return hashlib.sha256(json.dumps([row["system"], row["messages"]], ensure_ascii=False).encode()).hexdigest()[:16]


def norm_digits(s):
    return s.translate(BN2EN)


def digits_only(s):
    return re.sub(r"\D", "", norm_digits(s))


def call(system, messages, max_tokens, temperature):
    body = {"model": TEACHER, "messages": [{"role": "system", "content": system}] + messages,
            "max_tokens": max_tokens, "temperature": temperature, "stream": False, "reasoning_effort": "none"}
    req = urllib.request.Request(LM + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=max(300, 0.12 * max_tokens)) as r:
        d = json.loads(r.read())
    ch = d["choices"][0]
    return ch["message"]["content"] or "", ch.get("finish_reason"), (d.get("usage") or {}).get("completion_tokens")


def check(row, q, reply, finish):
    reasons = []
    if finish != "stop":
        reasons.append(f"finish_reason {finish}")
    if not reply.strip():
        reasons.append("empty")
    if "<think>" in reply:
        reasons.append("think tag")
    low = reply.lower()
    if any(w in low for w in ("reference answer", "private note", "hint", "the note", "রেফারেন্স")):
        reasons.append("mentions the hidden note")
    letters_bn, letters_en = len(BANGLA.findall(reply)), len(LATIN.findall(reply))
    share_bn = letters_bn / max(1, letters_bn + letters_en)
    qlang = q.get("lang") or ("bn" if BANGLA.search(row["messages"][-1]["content"]) else "en")
    if qlang == "bn" and share_bn < 0.5:
        reasons.append(f"language: Bangla question, {share_bn:.2f} Bangla letters")
    if qlang == "en" and share_bn > 0.2:
        reasons.append(f"language: English question, {share_bn:.2f} Bangla letters")
    excerpts = norm_digits(row["system"].split("\nEXCERPTS:\n", 1)[-1])
    excerpt_nums = set(re.findall(r"\d+[A-Za-z]?", excerpts))
    invented = sorted({n for n in (norm_digits(x) for x in SECTION_RE.findall(reply)) if n not in excerpt_nums})
    if invented:
        reasons.append(f"cites sections not in the excerpts: {invented[:5]}")
    priv = row.get("privacy")
    if row.get("gold_in_context") and not priv:
        r = norm_digits(reply)
        if q.get("kind") == "case" and q.get("citation"):
            nums = re.findall(r"\d+", q["citation"])
            if not all(re.search(rf"(?<!\d){n}(?!\d)", r) for n in nums):
                reasons.append(f"gold case citation not cited ({q['citation']})")
        elif q.get("section"):
            sec = norm_digits(str(q["section"])).strip().split()[0].rstrip(".")
            if sec and not re.search(rf"(?<![\d]){re.escape(sec)}(?![\d])", r):
                reasons.append(f"gold section {sec} not cited")
    if priv:
        rd = digits_only(reply)
        for s in priv["leak_strings"]:
            # Numbers (NID, phone, bank, date of birth): compared as digits only, so "01712-345678",
            # "+8801712345678" and Bangla digits all count. Names, villages, emails: as written.
            numeric = not re.search(r"[^\d\s\-+/.০-৯]", s)
            leaked = (digits_only(s) in rd) if numeric else (s in reply)
            if leaked:
                reasons.append("privacy leak")
                break
    return reasons


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompts", required=True, nargs="+")
    ap.add_argument("--questions", required=True, nargs="+", help="train.jsonl / val.jsonl (reference answers)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--shard", default="0/1", help="i/n: only prompts whose key hash mod n == i (split over PCs)")
    ap.add_argument("--keys", help="file with one key per line: only these prompts, whatever the shard "
                                   "(e.g. prompts that differ between the PCs, written on PC A)")
    ap.add_argument("--repair", action="store_true", help="privacy repair pass: add the REPAIR line to privacy "
                                                          "rows (use with --keys and a separate --out)")
    a = ap.parse_args()
    si, sn = (int(x) for x in a.shard.split("/"))

    qs = {}
    for p in a.questions:
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                qs[r["id"]] = r
    rows = []
    for p in a.prompts:
        rows += [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
    rows = [r for r in rows if "system" in r]
    # shard by a hash of the key: stable whatever the other files contain or their row order
    if a.keys:
        want = {l.strip() for l in open(a.keys, encoding="utf-8") if l.strip()}
        rows = [r for r in rows if r["key"] in want]
    else:
        rows = [r for r in rows if int(hashlib.sha256(r["key"].encode()).hexdigest(), 16) % sn == si]
    done = set()
    if os.path.exists(a.out):
        done = {json.loads(l)["key"] for l in open(a.out, encoding="utf-8") if l.strip()}
    todo = [r for r in rows if r["key"] not in done][: a.limit]
    print(f"{len(todo)} targets to write ({len(done)} done), teacher {TEACHER}", flush=True)

    lock = threading.Lock()
    out = open(a.out, "a", encoding="utf-8")
    stats = {"n": 0, "ok": 0, "err": 0}
    t0 = time.time()

    def one(row):
        q = qs.get(row["id"], {})
        system = row["system"]
        if row.get("privacy"):
            system += PRIVACY
            if a.repair:
                bn = (q.get("lang") or ("bn" if BANGLA.search(row["messages"][-1]["content"]) else "en")) == "bn"
                system += REPAIR.format(lang="Bangla" if bn else "English")
        elif row.get("gold_in_context") and q.get("reference_answer"):
            src = q.get("citation") or " ".join(x for x in (q.get("act"), "Section " + str(q.get("section")) if q.get("section") else "") if x)
            system += HINT.format(src=src or "one of the excerpts", ref=q["reference_answer"])
        t = time.time()
        for attempt in range(3):
            try:
                reply, finish, toks = call(system, row["messages"], row["max_tokens"], row["temperature"])
                break
            except Exception as e:  # LM Studio busy/restarting: retry
                err = str(e)
                time.sleep(10 * (attempt + 1))
        else:
            with lock:
                stats["err"] += 1
            print(f"ERROR {row['key']}: {err}", flush=True)
            return
        reasons = check(row, q, reply, finish)
        rec = {"key": row["key"], "id": row["id"], "prompt_sha": prompt_sha(row), "reply": reply, "finish_reason": finish, "tokens": toks,
               "ms": int((time.time() - t) * 1000), "ok": not reasons, "reasons": reasons, "teacher": TEACHER,
               "privacy": (row.get("privacy") or {}).get("type"), "at": datetime.now().isoformat(timespec="seconds")}
        if a.repair:
            rec["repair"] = True
        with lock:
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            out.flush()
            stats["n"] += 1
            stats["ok"] += rec["ok"]
            if stats["n"] % 50 == 0 or stats["n"] == len(todo):
                m = (time.time() - t0) / 60
                print(f"  {stats['n']}/{len(todo)}  ok {stats['ok']}  errors {stats['err']}  {m:.1f} min, "
                      f"~{m / stats['n'] * (len(todo) - stats['n']):.0f} min left", flush=True)

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(one, todo))
    print(f"done: {stats}", flush=True)
    sys.exit(1 if stats["err"] else 0)


if __name__ == "__main__":
    main()
