"""Paired significance tests between two runs of the SAME questions (e.g. base vs fine-tuned).

    python3 eval/stats.py eval/runs/B0/gemma eval/runs/E3/gemma-ft --name gemma_B0_vs_E3
    python3 eval/stats.py eval/runs/N0/gemma eval/runs/N1/gemma-ft --name gemma_N0_vs_N1

Reads scores.jsonl of both runs (score.py report must have run) and pairs answers by
(question id, effort, technicality). The model may differ (that is the point: base vs fine-tuned).

Unit of analysis = the QUESTION: the 9 (or 3) settings of one question are not independent, so
each metric is first averaged per question over the settings both runs share; n = questions.
Per metric:
  mean A, mean B, difference B - A with a 95% bootstrap CI (10,000 resamples of questions, seed 1),
  paired t-test (two-sided), Wilcoxon signed-rank test (two-sided; the judge scores are 1-5 ordinal),
  effect size Cohen's d_z = mean(diff) / sd(diff),
  Holm-adjusted p (on the t-test p) across all metrics of this comparison.
Yes/no metrics (ctx_hit, route_ok, language_ok, refused) additionally get an exact McNemar test on
the answer pairs (b = A yes/B no, c = A no/B yes), reported next to the question-level tests.
Breakdowns of judge correctness by language, effort, technicality, kind and domain are included
(means only, no p-values).

Writes eval/runs/stats/<name>.json and <name>.csv (one row per metric). Nothing else is changed.
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy import stats

METRICS = ["judge_correctness", "judge_faithfulness", "judge_technicality_fit", "judge_language_ok",
           "judge_refused", "ctx_hit_chunk", "ctx_hit_group", "route_ok", "domain_ok", "cite_recall",
           "cite_precision", "seconds", "tokens", "words"]
BINARY = {"judge_language_ok", "judge_refused", "ctx_hit_chunk", "ctx_hit_group", "route_ok", "domain_ok"}


def load(run):
    rows = {}
    with open(Path(run) / "scores.jsonl", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                rows[(r["id"], r["effort"], r["tech"])] = r
    return rows


def boot_ci(d, n=10000, seed=1):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n, len(d)))
    means = d[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, running = [None] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


def compare(a, b):
    keys = sorted(set(a) & set(b))
    out = []
    for m in METRICS:
        per_q = defaultdict(lambda: ([], []))
        pairs = []
        for k in keys:
            x, y = a[k].get(m), b[k].get(m)
            if x is None or y is None:
                continue
            per_q[k[0]][0].append(float(x))
            per_q[k[0]][1].append(float(y))
            pairs.append((float(x), float(y)))
        if len(per_q) < 2:
            continue
        xa = np.array([np.mean(v[0]) for v in per_q.values()])
        xb = np.array([np.mean(v[1]) for v in per_q.values()])
        d = xb - xa
        row = {"metric": m, "n_questions": len(d), "n_answer_pairs": len(pairs),
               "mean_a": float(xa.mean()), "mean_b": float(xb.mean()), "diff": float(d.mean())}
        row["ci95_low"], row["ci95_high"] = boot_ci(d)
        sd = d.std(ddof=1)
        if sd < 1e-9 and abs(d.mean()) > 1e-9:
            # every question moved by exactly the same amount (only in synthetic data): no variance
            row.update(t=None, p_t=0.0, dz=None, p_wilcoxon=float(stats.wilcoxon(d).pvalue))
        elif sd >= 1e-9:
            t = stats.ttest_rel(xb, xa)
            row["t"], row["p_t"] = float(t.statistic), float(t.pvalue)
            row["dz"] = float(d.mean() / sd)
            nz = d[d != 0]
            row["p_wilcoxon"] = float(stats.wilcoxon(nz).pvalue) if len(nz) >= 1 else 1.0
        else:
            row.update(t=0.0, p_t=1.0, dz=0.0, p_wilcoxon=1.0)
        if m in BINARY:
            bb = sum(1 for x, y in pairs if x >= 0.5 > y)
            cc = sum(1 for x, y in pairs if y >= 0.5 > x)
            row["mcnemar_b"], row["mcnemar_c"] = bb, cc
            row["p_mcnemar"] = float(stats.binomtest(min(bb, cc), bb + cc, 0.5).pvalue) if bb + cc else 1.0
        out.append(row)
    for row, p in zip(out, holm([r["p_t"] for r in out])):
        row["p_holm"] = p
    return out, keys


def breakdown(a, b, keys, field):
    g = defaultdict(lambda: ([], []))
    for k in keys:
        x, y = a[k].get("judge_correctness"), b[k].get("judge_correctness")
        if x is not None and y is not None:
            g[a[k].get(field)][0].append(x)
            g[a[k].get(field)][1].append(y)
    return {str(k): {"n": len(v[0]), "mean_a": float(np.mean(v[0])), "mean_b": float(np.mean(v[1])),
                     "diff": float(np.mean(v[1]) - np.mean(v[0]))}
            for k, v in sorted(g.items(), key=lambda t: str(t[0]))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_a", help="before (e.g. runs/B0/gemma)")
    ap.add_argument("run_b", help="after (e.g. runs/E3/gemma-ft)")
    ap.add_argument("--name", required=True)
    ap.add_argument("--out-dir", default=str(Path(__file__).parent / "runs" / "stats"))
    a = ap.parse_args()
    A, B = load(a.run_a), load(a.run_b)
    rows, keys = compare(A, B)
    if not keys:
        sys.exit("no common (question, effort, technicality) pairs")
    res = {"a": a.run_a, "b": a.run_b, "pairs": len(keys), "only_in_a": len(set(A) - set(B)),
           "only_in_b": len(set(B) - set(A)), "made": datetime.now().isoformat(timespec="seconds"),
           "unit": "question (metrics averaged over shared settings first)", "metrics": rows,
           "correctness_by": {f: breakdown(A, B, keys, f) for f in ("lang", "effort", "tech", "kind", "domain")}}
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{a.name}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    cols = ["metric", "n_questions", "n_answer_pairs", "mean_a", "mean_b", "diff", "ci95_low", "ci95_high",
            "t", "p_t", "p_wilcoxon", "p_holm", "dz", "mcnemar_b", "mcnemar_c", "p_mcnemar"]
    with open(out / f"{a.name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(keys)} answer pairs; written {out / a.name}.json/.csv")
    for r in rows:
        if r["metric"] in ("judge_correctness", "judge_faithfulness", "ctx_hit_chunk"):
            print(f"  {r['metric']:22s} {r['mean_a']:.3f} -> {r['mean_b']:.3f}  diff {r['diff']:+.3f} "
                  f"[{r['ci95_low']:+.3f}, {r['ci95_high']:+.3f}]  p_t {r['p_t']:.2g}  "
                  f"p_holm {r['p_holm']:.2g}  dz {r['dz'] if r['dz'] is None else round(r['dz'], 2)}")


if __name__ == "__main__":
    main()
