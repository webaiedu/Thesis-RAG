"""Fine-tuning, step 5: LoRA (QLoRA for the 80B) supervised fine-tuning, one recipe for all models.

    finetune/.venv/bin/python finetune/train.py --config finetune/configs/gemma-4-e4b.json
    finetune/.venv/bin/python finetune/train.py --config ... --inspect      # list LoRA targets only (no data, no training)
    finetune/.venv/bin/python finetune/train.py --config ... --max-steps 5  # smoke test

Recipe (the same for every model; only the base and, for the 80B, 4-bit loading differ):
  - data: finetune/work/sft-train.jsonl (dev: sft-dev.jsonl), each = the app's exact prompt -> target;
    the loss is on the assistant answer only (prompt tokens masked with -100);
  - chat format: the base model's own chat template (the same template LM Studio reads from the GGUF);
  - LoRA on every linear layer of the text decoder (attention, linear-attention, dense MLP and shared
    expert projections), except the routed MoE experts and the MoE router, never the vision/audio
    towers or lm_head; r, alpha, dropout, learning rate, schedule, epochs, effective batch and max
    length come from the config (defaults below) and are written to run.json;
  - dev loss is evaluated every eval_steps; an adapter is saved at each epoch end, and the one with
    the lowest dev loss is kept as out/<name>/adapter (the test set is never used).
Resumable: run the same command again; it continues from the last checkpoint in out/<name>/checkpoints.
Day sessions only (30 Nov): a resume checkpoint every save_steps optimizer steps (only the newest is kept,
besides the epoch-end ones). Stop cleanly with `touch out/<name>/STOP` or `kill <PID>` (SIGTERM): the current
step finishes, a checkpoint is saved, the script exits ("stopped"); the same command continues (the Trainer
restores the data order and random state). The model choice uses the epoch-end checkpoints only
(out/<name>/epoch_ends.json), exactly as before. --max-steps N (memory test) trains on the N x batch x grad_accum
LONGEST examples, so the longest one is in it, and writes no adapter.
"""
import argparse
import hashlib
import json
import math
import os
import platform
import re
import shutil
import signal
import sys
import time
from datetime import datetime
from pathlib import Path

import torch

DEFAULTS = {
    "lora_r": 16, "lora_alpha": 32, "lora_dropout": 0.05,
    "learning_rate": 1e-4, "epochs": 2, "warmup_ratio": 0.03, "scheduler": "cosine", "weight_decay": 0.0,
    "batch_size": 1, "grad_accum": 16, "max_len": 16384, "eval_steps": 100, "seed": 42, "save_steps": 20,
    "load_4bit": False, "gradient_checkpointing": True, "split_experts": False,
    "train": "finetune/work/sft-train.jsonl", "dev": "finetune/work/sft-dev.jsonl",
}
SKIP = re.compile(r"(vision|visual|audio|image|multi_modal|mm_|embed|lm_head|\.experts\.|\.router\b|mlp\.gate$|\.gate$)")
IN_DECODER = re.compile(r"(^|\.)layers\.\d+\.")


def log(*a):
    print(datetime.now().strftime("%H:%M:%S"), *a, flush=True)


def read_weights_with_pread():
    """1 Dec 2026: on the DGX Spark, transformers 5 memory-maps every safetensors shard at the start of loading and
    closes them only at the end; the mapped pages stay counted as used memory until then (measured: 8 of the 80B's 48
    layers in 4-bit raised system memory 9 -> 52 GB for 7.5 GiB of weights; the 30B in bf16 had to be killed at
    110 GB). pread reads each tensor on demand instead (the same bytes; 8 layers: peak 21 GB, 42 s instead of 145 s).
    transformers already uses pread on MPS/Windows; here it is used for every model (Gemma, 30B, 80B alike)."""
    import transformers.modeling_utils as mu
    if getattr(mu.safe_open, "_pread", False):
        return
    orig = mu.safe_open

    def safe_open_pread(file, framework="pt", device="cpu", backend=None):
        return orig(file, framework=framework, device="cpu", backend="pread")

    safe_open_pread._pread = True
    mu.safe_open = safe_open_pread


def drop_weight_cache(base):
    """8 Dec (PC C, 30B memory test): after loading, the weight files stayed in the page cache (~24 GiB in the training
    cgroup) and CUDA reported only 1 GiB free although MemAvailable was 23.6 GB, so the first step ran out of memory.
    POSIX_FADV_DONTNEED tells Linux to drop these files' cached pages (no sudo, nothing else touched). The weights are
    already on the GPU; this changes nothing about the training itself."""
    def state():
        avail = next(int(l.split()[1]) for l in open("/proc/meminfo") if l.startswith("MemAvailable")) / 2**20
        gpu = torch.cuda.mem_get_info()[0] / 2**30 if torch.cuda.is_available() else 0
        return f"MemAvailable {avail:.1f} GB, GPU free {gpu:.1f} GiB"
    before = state()
    n = 0
    for f in sorted(Path(base).glob("*.safetensors")):
        fd = os.open(f, os.O_RDONLY)
        try:
            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); n += 1
        finally:
            os.close(fd)
    log(f"weight files dropped from the page cache ({n} files): before {before}; after {state()}")


def answer_only_loss(model, inputs, num_items_in_batch=None):
    """8 Dec (PC C, 30B memory test 2: the step needed >= 97 GiB, 8.88 GiB of it the fp32 logits of the whole longest
    sequence). The same loss as transformers' ForCausalLMLoss, but the vocabulary logits are computed only at the
    positions whose next-token label is not -100 (the answer). Prompt positions have label -100, so they add nothing
    to the loss or the gradients in either version: identical math, far less memory. Same float upcast, same
    reduction (sum / num_items_in_batch over the accumulated batch, else mean)."""
    labels = inputs["labels"]
    shift = torch.nn.functional.pad(labels, (0, 1), value=-100)[..., 1:]
    keep = (shift != -100).any(dim=0).nonzero().squeeze(-1)
    fwd = {k: v for k, v in inputs.items() if k != "labels"}
    out = model(**fwd, logits_to_keep=keep)
    logits = out.logits.float()
    target = shift[:, keep].to(logits.device)
    reduction = "sum" if num_items_in_batch is not None else "mean"
    loss = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), target.reshape(-1),
                                             ignore_index=-100, reduction=reduction)
    if num_items_in_batch is not None:
        loss = loss / (num_items_in_batch.to(loss.device) if torch.is_tensor(num_items_in_batch) else num_items_in_batch)
    return loss, out


def load_model(cfg, device_map=None):
    from transformers import AutoConfig, AutoModelForCausalLM
    read_weights_with_pread()
    if device_map is None:
        # 1 Dec: the whole model on the one GPU. With "auto", a full page cache made CUDA report ~3 GiB free on PC B and
        # transformers silently planned to offload Gemma to disk; now it fails loudly instead of offloading.
        device_map = {"": 0} if torch.cuda.is_available() else "auto"
    kw = {"dtype": torch.bfloat16, "device_map": device_map}
    if cfg["load_4bit"]:
        from transformers import BitsAndBytesConfig
        kw["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16)
    if cfg.get("split_experts"):   # 80B only: experts as separate Linear layers so 4-bit can quantize them
        import split_experts
        split_experts.apply()
    try:
        return AutoModelForCausalLM.from_pretrained(cfg["base"], **kw)
    except (ValueError, KeyError) as first:
        # multimodal checkpoints (Gemma 4) may only map to the image-text class; train its text decoder
        from transformers import AutoModelForImageTextToText
        try:
            return AutoModelForImageTextToText.from_pretrained(cfg["base"], **kw)
        except (ValueError, KeyError) as second:
            # show the causal-LM error too (1 Dec: the 80B's real error was hidden behind this fallback)
            raise first from second


def lora_targets(model):
    names = []
    for name, mod in model.named_modules():
        is_linear = isinstance(mod, torch.nn.Linear) or type(mod).__name__ in ("Linear4bit", "Linear8bitLt")
        if is_linear and IN_DECODER.search(name) and not SKIP.search(name):
            names.append(name)
    return names


def inspect(cfg):
    """List the LoRA target modules without loading weights (meta device): checks the recipe per model."""
    from accelerate import init_empty_weights
    from transformers import AutoConfig, AutoModelForCausalLM
    conf = AutoConfig.from_pretrained(cfg["base"])
    if cfg.get("split_experts"):
        import split_experts
        split_experts.apply()
    with init_empty_weights():
        try:
            model = AutoModelForCausalLM.from_config(conf)
        except (ValueError, KeyError):
            from transformers import AutoModelForImageTextToText
            model = AutoModelForImageTextToText.from_config(conf)
    targets = lora_targets(model)
    kinds = {}
    for n in targets:
        k = re.sub(r"\d+", "N", n)
        kinds[k] = kinds.get(k, 0) + 1
    skipped = {}
    for name, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear) and name not in targets:
            k = re.sub(r"\d+", "N", name)
            skipped[k] = skipped.get(k, 0) + 1
    r = cfg["lora_r"]
    lora_params = sum(r * (m.in_features + m.out_features) for n, m in model.named_modules() if n in set(targets))
    total = sum(p.numel() for p in model.parameters())
    print(f"{type(model).__name__}: {total / 1e9:.2f} B parameters, {len(targets)} LoRA targets, "
          f"{lora_params / 1e6:.1f} M LoRA parameters at r={r}")
    print("LoRA on:"); [print(f"  {c:5d} x {k}") for k, c in sorted(kinds.items())]
    print("not adapted (linear):"); [print(f"  {c:5d} x {k}") for k, c in sorted(skipped.items())[:40]]


class SFTData(torch.utils.data.Dataset):
    def __init__(self, path, tok, max_len):
        self.items, self.dropped = [], 0
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            msgs = json.loads(line)["messages"]
            prompt = tok.apply_chat_template(msgs[:-1], tokenize=False, add_generation_prompt=True)
            full = tok.apply_chat_template(msgs, tokenize=False)
            if not full.startswith(prompt):
                raise ValueError("chat template: the full conversation does not start with the prompt; "
                                 "cannot mask the prompt safely")
            p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
            ids = tok(full, add_special_tokens=False)["input_ids"]
            if len(ids) > max_len:
                self.dropped += 1
                continue
            labels = [-100] * len(p_ids) + ids[len(p_ids):]
            self.items.append((ids, labels))

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        ids, labels = self.items[i]
        return {"input_ids": ids, "labels": labels}


def collate(batch, pad_id):
    n = max(len(b["input_ids"]) for b in batch)
    ids = torch.full((len(batch), n), pad_id)
    lab = torch.full((len(batch), n), -100)
    att = torch.zeros((len(batch), n), dtype=torch.long)
    for i, b in enumerate(batch):
        k = len(b["input_ids"])
        ids[i, :k] = torch.tensor(b["input_ids"])
        lab[i, :k] = torch.tensor(b["labels"])
        att[i, :k] = 1
    return {"input_ids": ids, "labels": lab, "attention_mask": att}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--inspect", action="store_true")
    ap.add_argument("--max-steps", type=int, default=-1)
    ap.add_argument("--gpu-cap-gib", type=float, default=0,
                    help="hard cap on this process's GPU memory (PyTorch allocator); 0 = total minus 24 GiB")
    ap.add_argument("--answer-only-logits", action="store_true",
                    help="compute vocabulary logits only at answer positions (same loss; less memory; 30B, 8 Dec)")
    a = ap.parse_args()
    cfg = {**DEFAULTS, **json.loads(Path(a.config).read_text())}
    if a.inspect:
        return inspect(cfg)

    # Hard GPU memory cap (3 Dec, user: training must never take all the memory). On the GB10 the GPU and Linux share
    # one memory, and the systemd-run MemoryMax does not count CUDA memory, so the cap is set here: an allocation past
    # it raises torch.OutOfMemoryError in this process only (tested 3 Dec: refused cleanly), instead of starving the
    # PC. It changes nothing about the training itself (memory test 1 Dec: Gemma peak 39.2 GiB).
    gpu_cap = None
    if torch.cuda.is_available():
        free_b, total_b = torch.cuda.mem_get_info()
        gpu_cap = a.gpu_cap_gib if a.gpu_cap_gib > 0 else total_b / 2**30 - 24
        torch.cuda.set_per_process_memory_fraction(min(1.0, gpu_cap * 2**30 / total_b))
        log(f"GPU memory cap {gpu_cap:.1f} GiB (total {total_b / 2**30:.1f}, free now {free_b / 2**30:.1f})")

    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import AutoTokenizer, Trainer, TrainingArguments, TrainerCallback, set_seed
    import transformers, peft

    set_seed(cfg["seed"])
    out = Path(cfg["out"])
    out.mkdir(parents=True, exist_ok=True)
    tok = AutoTokenizer.from_pretrained(cfg["base"])
    pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    train = SFTData(cfg["train"], tok, cfg["max_len"])
    dev = SFTData(cfg["dev"], tok, cfg["max_len"])
    log(f"data: train {len(train)} (dropped {train.dropped} > {cfg['max_len']} tokens), dev {len(dev)}")
    smoke = a.max_steps > 0
    if smoke:   # memory test: only the longest examples, so the longest one is certainly trained on
        train.items = sorted(train.items, key=lambda x: -len(x[0]))[: a.max_steps * cfg["batch_size"] * cfg["grad_accum"]]
        log(f"memory test: {len(train)} longest examples, {len(train.items[0][0])}..{len(train.items[-1][0])} tokens")

    model = load_model(cfg)
    drop_weight_cache(cfg["base"])
    if cfg["load_4bit"]:
        model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=cfg["gradient_checkpointing"])
    targets = lora_targets(model)
    model = get_peft_model(model, LoraConfig(
        r=cfg["lora_r"], lora_alpha=cfg["lora_alpha"], lora_dropout=cfg["lora_dropout"],
        target_modules=targets, bias="none", task_type="CAUSAL_LM"))
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    log(f"LoRA: {len(targets)} modules, {trainable / 1e6:.1f} M trainable parameters")

    steps_per_epoch = math.ceil(len(train) / (cfg["batch_size"] * cfg["grad_accum"]))
    run = {
        "config": cfg, "base_revision": cfg.get("base_revision"), "started": datetime.now().isoformat(timespec="seconds"),
        "data_sha256": {"train": sha(cfg["train"]), "dev": sha(cfg["dev"])},
        "examples": {"train": len(train), "dev": len(dev), "dropped_too_long": train.dropped + dev.dropped},
        "lora_modules": len(targets), "trainable_params": trainable, "steps_per_epoch": steps_per_epoch,
        "versions": {"torch": torch.__version__, "transformers": transformers.__version__, "peft": peft.__version__,
                     "python": platform.python_version()},
        "gpu_cap_gib": gpu_cap, "answer_only_logits": a.answer_only_logits,
    }
    if not smoke and (out / "run.json").exists():      # resumed: keep the first start time
        old = json.loads((out / "run.json").read_text())
        run["started"] = old.get("started", run["started"])
        run["resumed"] = old.get("resumed", []) + [datetime.now().isoformat(timespec="seconds")]
    if not smoke:
        (out / "run.json").write_text(json.dumps(run, indent=1))

    # clean stop (day sessions): STOP file or SIGTERM/SIGINT -> save after the current step and exit
    stop_file, stop = out / "STOP", {"asked": False}
    if stop_file.exists():
        stop_file.unlink()
        log("removed an old STOP file")
    def ask_stop(signum, frame):
        if stop["asked"]:
            raise KeyboardInterrupt
        stop["asked"] = True
        log(f"signal {signum}: stopping after the current step (send again to abort without saving)")
    signal.signal(signal.SIGTERM, ask_stop)
    signal.signal(signal.SIGINT, ask_stop)
    ends_file = out / "epoch_ends.json"
    epoch_ends = json.loads(ends_file.read_text()) if ends_file.exists() else []

    class DaySessions(TrainerCallback):
        def on_epoch_end(self, args, state, control, **kw):
            if stop["asked"]:
                return                                    # our stop also ends the epoch loop: not a real epoch end
                                                          # (the Trainer's own flag is also set at the normal last epoch end)
            control.should_save = True                    # the epoch-end checkpoints are the candidates
            if state.global_step not in epoch_ends:
                epoch_ends.append(state.global_step)
                ends_file.write_text(json.dumps(epoch_ends))

        def on_step_end(self, args, state, control, **kw):
            if stop_file.exists():
                stop["asked"] = True
            if stop["asked"]:
                control.should_save = True
                control.should_training_stop = True

        def on_save(self, args, state, control, **kw):    # keep epoch ends + the newest resume point only
            os.sync()                                     # new checkpoint on disk before the old one goes (power cut)
            for c in (out / "checkpoints").glob("checkpoint-*"):
                s = int(c.name.split("-")[1])
                if s != state.global_step and s not in epoch_ends:
                    shutil.rmtree(c, ignore_errors=True)

    class JsonLog(TrainerCallback):
        def on_log(self, args, state, control, logs=None, **kw):
            with open(out / "train_log.jsonl", "a") as f:
                f.write(json.dumps({"step": state.global_step, "epoch": state.epoch, **(logs or {}),
                                    "at": datetime.now().isoformat(timespec="seconds")}) + "\n")

    args = TrainingArguments(
        output_dir=str(out / "checkpoints"), per_device_train_batch_size=cfg["batch_size"],
        per_device_eval_batch_size=1, gradient_accumulation_steps=cfg["grad_accum"],
        num_train_epochs=cfg["epochs"], max_steps=a.max_steps, learning_rate=cfg["learning_rate"],
        lr_scheduler_type=cfg["scheduler"], warmup_steps=cfg["warmup_ratio"],   # transformers 5: a value < 1 = ratio of all steps (was warmup_ratio) weight_decay=cfg["weight_decay"],
        bf16=True, gradient_checkpointing=cfg["gradient_checkpointing"],
        gradient_checkpointing_kwargs={"use_reentrant": False},
        eval_strategy="steps", eval_steps=cfg["eval_steps"],
        save_strategy="no" if smoke else "steps", save_steps=cfg["save_steps"], save_total_limit=None,
        load_best_model_at_end=False, logging_steps=5, report_to=[], seed=cfg["seed"],
        remove_unused_columns=False, dataloader_num_workers=2,
    )
    TrainerClass = Trainer
    if a.answer_only_logits:
        class AnswerOnlyTrainer(Trainer):
            # loss_is_scaled_for_ga stays None: the Trainer decides the gradient-accumulation scaling exactly as for
            # the default path (the model accepts loss kwargs, so a loss divided by num_items_in_batch is not divided again)
            def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
                loss, out = answer_only_loss(model, inputs, num_items_in_batch if self.model_accepts_loss_kwargs else None)
                return (loss, out) if return_outputs else loss
        TrainerClass = AnswerOnlyTrainer
        log("loss: vocabulary logits only at answer positions (--answer-only-logits; same loss and gradients)")
    trainer = TrainerClass(model=model, args=args, train_dataset=train, eval_dataset=dev,
                      data_collator=lambda b: collate(b, pad),
                      callbacks=[JsonLog()] if smoke else [JsonLog(), DaySessions()])
    # resume only from a COMPLETE checkpoint (3 Dec): transformers writes trainer_state.json last, so a power cut
    # during a save leaves a folder without it. Such folders are moved (never deleted) to out/incomplete-checkpoints/.
    def complete(c):
        try:
            json.loads((c / "trainer_state.json").read_text())
            return all((c / f).exists() and (c / f).stat().st_size > 0
                       for f in ("adapter_model.safetensors", "optimizer.pt"))
        except (OSError, ValueError):
            return False
    ckpts = sorted((out / "checkpoints").glob("checkpoint-*"), key=lambda p: int(p.name.split("-")[1]))
    for c in [c for c in ckpts if not complete(c)] if not smoke else []:
        dest = out / "incomplete-checkpoints" / f"{c.name}-{datetime.now():%Y%m%d-%H%M%S}"
        dest.parent.mkdir(exist_ok=True)
        shutil.move(str(c), str(dest))
        log(f"WARNING: {c.name} is incomplete (power cut or crash during a save?): moved to {dest}")
        if int(c.name.split("-")[1]) in epoch_ends:
            log(f"WARNING: it was an epoch end; {c.name} is removed from epoch_ends.json")
            epoch_ends.remove(int(c.name.split("-")[1])); ends_file.write_text(json.dumps(epoch_ends))
    ckpts = [c for c in ckpts if c.exists()]
    t0 = time.time()
    if ckpts and not smoke:
        log(f"resuming from {ckpts[-1].name}")
    try:
        trainer.train(resume_from_checkpoint=str(ckpts[-1]) if ckpts and not smoke else None)
    except torch.OutOfMemoryError as e:
        # 8 Dec: also the PyTorch figures (the 200-character cut hid them in the first 30B memory test)
        log(f"OOM detail: allocated now {torch.cuda.memory_allocated() / 2**30:.1f} GiB, peak allocated "
            f"{torch.cuda.max_memory_allocated() / 2**30:.1f}, reserved now {torch.cuda.memory_reserved() / 2**30:.1f}, "
            f"peak reserved {torch.cuda.max_memory_reserved() / 2**30:.1f}, GPU free {torch.cuda.mem_get_info()[0] / 2**30:.1f}")
        log(f"STOPPED: GPU memory cap {gpu_cap} GiB reached at step {trainer.state.global_step} ({str(e)[:200]}); "
            f"the PC is fine; the last complete checkpoint is kept (resume with the same command)")
        return 3
    if smoke:
        peak = torch.cuda.max_memory_allocated() / 2**30 if torch.cuda.is_available() else 0
        res = torch.cuda.max_memory_reserved() / 2**30 if torch.cuda.is_available() else 0
        log(f"memory test done: {a.max_steps} steps, peak GPU memory {peak:.1f} GiB (reserved {res:.1f}, cap {gpu_cap:.1f}), "
            f"{(time.time() - t0) / 60:.1f} min; no adapter written")
        return 0
    if stop["asked"]:
        if stop_file.exists():
            stop_file.unlink()
        log(f"stopped at step {trainer.state.global_step}: checkpoint saved; run the same command to continue")
        return 0

    # keep the epoch adapter with the lowest dev loss (epoch-end checkpoints; test set never used)
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file
    results = []
    for c in sorted((out / "checkpoints").glob("checkpoint-*"), key=lambda p: int(p.name.split("-")[1])):
        if int(c.name.split("-")[1]) not in epoch_ends:
            continue                                      # resume points are not candidates
        set_peft_model_state_dict(model, load_file(str(c / "adapter_model.safetensors")))
        loss = trainer.evaluate()["eval_loss"]
        results.append((loss, c))
        log(f"{c.name}: dev loss {loss:.4f}")
    best_loss, best = min(results, key=lambda x: x[0])
    set_peft_model_state_dict(model, load_file(str(best / "adapter_model.safetensors")))
    model.save_pretrained(out / "adapter")
    tok.save_pretrained(out / "adapter")
    run.update(finished=datetime.now().isoformat(timespec="seconds"), hours=round((time.time() - t0) / 3600, 2),
               best_checkpoint=best.name, best_dev_loss=best_loss,
               dev_loss_per_epoch={c.name: l for l, c in results})
    (out / "run.json").write_text(json.dumps(run, indent=1))
    log(f"done: adapter {out / 'adapter'} from {best.name} (dev loss {best_loss:.4f})")


if __name__ == "__main__":
    sys.exit(main())
