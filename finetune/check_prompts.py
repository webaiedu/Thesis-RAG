"""Check that the prompt builder reproduces the benchmark exactly.

Run dump-prompts in check mode on test questions (cached router decisions, all 9 settings), then:
    python3 finetune/check_prompts.py finetune/work/prompts-check-test.jsonl eval/runs/B0/gemma/answers.jsonl

For every key present in both files, the retrieved sources (ids, in order) must be identical to
the stored B0 answer's. Prints the number of matching keys and every mismatch; exit code 1 on any
mismatch. (B0 does not store the system prompt, but it is built only from these sources, the
settings and the unchanged prompt code.)
"""
import json
import sys


def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main(prompts_path, answers_path):
    prompts = {r["key"]: r for r in load(prompts_path) if "system" in r}
    answers = {}
    for r in load(answers_path):
        s = r.get("settings") or {}
        answers[f"{r['id']}|{s.get('effort')}|{s.get('technicality')}"] = r
    same = diff = 0
    for key, p in prompts.items():
        a = answers.get(key)
        if a is None:
            continue
        mine = [s["id"] for s in p["sources"]]
        theirs = [s["id"] for s in a.get("sources") or []]
        if mine == theirs:
            same += 1
        else:
            diff += 1
            print(f"MISMATCH {key}\n  built: {mine}\n  B0:    {theirs}")
    print(f"compared {same + diff} prompts with B0 answers: {same} identical sources, {diff} different")
    return 1 if diff or not same else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
