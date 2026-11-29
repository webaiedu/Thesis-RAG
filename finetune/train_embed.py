"""E1/E3 search model: fine-tune bge-m3 on (training question -> its gold chunk), shared by all three LLMs.

    finetune/.venv/bin/python finetune/train_embed.py            # -> finetune/out/bge-m3-ft
Then build a SEPARATE index with it (the clean baseline index retrieval/chroma_db stays untouched):
    cd retrieval && EMBED_MODEL=../finetune/out/bge-m3-ft CHROMA_DIR=./chroma_db_ft python ingest.py --force
and for E1/E3 runs start the server with the same two variables (stop the normal server first).

Data: every train question with its gold chunk text (exactly the text the index embeds), plus one
hard negative per question: the highest-ranked NON-gold chunk the current search returned for it
(from finetune/work/prompts-train.jsonl). Loss: MultipleNegativesRankingLoss (in-batch negatives +
the hard negative). Dev: val questions, Hit@5 / MRR@10 over the val gold chunks + all hard
negatives, before and after (written to run.json). The test set is never used.
"""
import argparse
import hashlib
import json
import random
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="BAAI/bge-m3")
    ap.add_argument("--train", default=str(ROOT / "eval/data/train.jsonl"))
    ap.add_argument("--val", default=str(ROOT / "eval/data/val.jsonl"))
    ap.add_argument("--prompts", default=str(ROOT / "finetune/work/prompts-train.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "finetune/out/bge-m3-ft"))
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-5)
    ap.add_argument("--max-len", type=int, default=1024)  # = EMBED_MAX_TOKENS of the index
    a = ap.parse_args()

    from datasets import Dataset
    from sentence_transformers import SentenceTransformer, SentenceTransformerTrainer, SentenceTransformerTrainingArguments
    from sentence_transformers.evaluation import InformationRetrievalEvaluator
    from sentence_transformers.losses import MultipleNegativesRankingLoss

    text = {}
    for p in sorted((ROOT / "backend/data").glob("*.jsonl")):
        for r in jl(p):
            text[r["id"]] = r["text"]
    hard = {}
    if Path(a.prompts).exists():
        for r in jl(a.prompts):
            if "sources" in r:
                hard.setdefault(r["id"], [s["id"] for s in r["sources"]])

    rows, missing = [], 0
    for q in jl(a.train):
        gold = [g for g in q.get("gold_chunk_ids") or [] if g in text]
        if not gold:
            missing += 1
            continue
        neg = next((s for s in hard.get(q["id"], []) if s not in q["gold_chunk_ids"] and s in text), None)
        rows.append({"anchor": q["question"], "positive": text[gold[0]],
                     "negative": text[neg] if neg else text[random.Random(q["id"]).choice(list(text))]})
    random.Random(1).shuffle(rows)

    val = jl(a.val)
    corpus_ids = {g for q in val for g in q.get("gold_chunk_ids") or [] if g in text}
    for ids in hard.values():
        corpus_ids.update(i for i in ids if i in text)
    evaluator = InformationRetrievalEvaluator(
        queries={q["id"]: q["question"] for q in val},
        corpus={i: text[i] for i in corpus_ids},
        relevant_docs={q["id"]: set(q.get("gold_chunk_ids") or []) for q in val},
        accuracy_at_k=[1, 5, 10], mrr_at_k=[10], ndcg_at_k=[10], show_progress_bar=False, name="val")

    model = SentenceTransformer(a.base, device="cuda")
    model.max_seq_length = a.max_len
    before = evaluator(model)
    args = SentenceTransformerTrainingArguments(
        output_dir=str(Path(a.out) / "checkpoints"), num_train_epochs=a.epochs, per_device_train_batch_size=a.batch,
        learning_rate=a.lr, warmup_ratio=0.1, bf16=True, batch_sampler="no_duplicates",
        save_strategy="no", logging_steps=20, report_to=[], seed=42)
    trainer = SentenceTransformerTrainer(model=model, args=args, train_dataset=Dataset.from_list(rows),
                                         loss=MultipleNegativesRankingLoss(model))
    trainer.train()
    after = evaluator(model)
    model.save(a.out)
    pick = lambda m: {k: round(v, 4) for k, v in m.items() if any(x in k for x in ("accuracy@5", "mrr@10", "ndcg@10"))}
    run = {"base": a.base, "examples": len(rows), "train_questions_without_gold_text": missing,
           "hard_negatives_from_search": sum(1 for q in hard), "epochs": a.epochs, "batch": a.batch, "lr": a.lr,
           "val_before": pick(before), "val_after": pick(after),
           "train_sha256": hashlib.sha256(Path(a.train).read_bytes()).hexdigest(),
           "at": datetime.now().isoformat(timespec="seconds")}
    (Path(a.out) / "run.json").write_text(json.dumps(run, indent=1))
    print(json.dumps(run, indent=1))


if __name__ == "__main__":
    main()
