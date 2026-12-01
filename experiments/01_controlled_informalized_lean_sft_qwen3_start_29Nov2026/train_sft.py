"""LoRA SFT with checkpoint resume. One epoch over a token-matched JSONL arm."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

TARGET_MODULES = [
    "q_proj",
    "k_proj",
    "v_proj",
    "o_proj",
    "gate_proj",
    "up_proj",
    "down_proj",
]


def set_seed(seed: int) -> None:
    import random

    import torch

    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    if not rows:
        raise SystemExit(f"{path} is empty")
    return rows


def encode_row(tokenizer: Any, row: dict[str, Any], max_seq_len: int) -> dict[str, list[int]]:
    prompt_ids = tokenizer.encode(str(row["prompt"]), add_special_tokens=False)
    response_ids = tokenizer.encode(str(row["response"]), add_special_tokens=False)
    eos = tokenizer.eos_token_id
    input_ids = prompt_ids + response_ids + ([] if eos is None else [eos])
    labels = [-100] * len(prompt_ids) + response_ids + ([] if eos is None else [eos])
    if len(input_ids) > max_seq_len:
        input_ids = input_ids[:max_seq_len]
        labels = labels[:max_seq_len]
    return {"input_ids": input_ids, "labels": labels}


def latest_checkpoint(trainer_dir: Path) -> str | None:
    if not trainer_dir.exists():
        return None
    checkpoints = sorted(
        trainer_dir.glob("checkpoint-*"),
        key=lambda path: int(path.name.split("-")[-1]),
    )
    if not checkpoints:
        return None
    return str(checkpoints[-1])


def optimizer_steps(n_rows: int, micro_batch: int, grad_accum: int, max_steps: int | None) -> int:
    if max_steps is not None:
        return max_steps
    return max(1, math.ceil(n_rows / (micro_batch * grad_accum)))


def integer_warmup_steps(total_steps: int, ratio: float) -> int:
    """transformers 5 dropped warmup_ratio; warmup_steps is an int on 4.x and 5.x."""
    if total_steps <= 1 or ratio <= 0:
        return 0
    steps = int(round(total_steps * ratio))
    return min(max(steps, 1), total_steps - 1)


def checkpointing_argument() -> dict[str, bool]:
    import inspect

    from transformers import TrainingArguments

    params = inspect.signature(TrainingArguments.__init__).parameters
    if "activation_checkpointing" in params:
        return {"activation_checkpointing": True}
    return {"gradient_checkpointing": True}


def enable_activation_checkpointing(model: Any) -> None:
    if hasattr(model, "activation_checkpointing_enable"):
        model.activation_checkpointing_enable()
        return
    model.gradient_checkpointing_enable()


def load_causal_lm(model_name: str, dtype: Any) -> Any:
    from transformers import AutoModelForCausalLM

    try:
        return AutoModelForCausalLM.from_pretrained(model_name, dtype=dtype)
    except TypeError:
        return AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=dtype)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-jsonl", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--arm", required=True, choices=["lean_unfiltered", "nl_math_control"])
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--model", default="Qwen/Qwen3-4B-Base")
    parser.add_argument("--max-seq-len", type=int, default=1024)
    parser.add_argument("--learning-rate", type=float, default=2e-5)
    parser.add_argument("--warmup-ratio", type=float, default=0.05)
    parser.add_argument("--micro-batch", type=int, default=2)
    parser.add_argument("--grad-accum", type=int, default=16)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    parser.add_argument("--lora-dropout", type=float, default=0.05)
    parser.add_argument("--max-steps", type=int, default=None)
    parser.add_argument("--smoke", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    done = args.output_dir / "TRAIN_DONE"
    if done.exists():
        return
    set_seed(args.seed)
    import torch
    from peft import LoraConfig, TaskType, get_peft_model
    from torch.utils.data import Dataset
    from transformers import (
        AutoTokenizer,
        Trainer,
        TrainingArguments,
    )

    class EncodedDataset(Dataset[dict[str, list[int]]]):
        def __init__(self, rows: list[dict[str, Any]], tokenizer: Any, max_seq_len: int) -> None:
            self.rows = [encode_row(tokenizer, row, max_seq_len) for row in rows]

        def __len__(self) -> int:
            return len(self.rows)

        def __getitem__(self, index: int) -> dict[str, list[int]]:
            return self.rows[index]

    def collate(batch: list[dict[str, list[int]]]) -> dict[str, torch.Tensor]:
        width = max(len(item["input_ids"]) for item in batch)
        pad_id = tokenizer.pad_token_id
        input_ids = []
        labels = []
        attention = []
        for item in batch:
            pad = width - len(item["input_ids"])
            input_ids.append(item["input_ids"] + [pad_id] * pad)
            labels.append(item["labels"] + [-100] * pad)
            attention.append([1] * len(item["input_ids"]) + [0] * pad)
        return {
            "input_ids": torch.tensor(input_ids, dtype=torch.long),
            "labels": torch.tensor(labels, dtype=torch.long),
            "attention_mask": torch.tensor(attention, dtype=torch.long),
        }

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    rows = read_jsonl(args.train_jsonl)
    dataset = EncodedDataset(rows, tokenizer, args.max_seq_len)
    if args.smoke and args.max_steps is None:
        args.max_steps = 2
        args.micro_batch = min(args.micro_batch, 1)
        args.grad_accum = 1
    dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
    model = load_causal_lm(args.model, dtype)
    if hasattr(model, "config") and hasattr(model.config, "use_cache"):
        model.config.use_cache = False
    if hasattr(model, "enable_input_require_grads"):
        model.enable_input_require_grads()
    enable_activation_checkpointing(model)
    model = get_peft_model(
        model,
        LoraConfig(
            r=args.lora_r,
            lora_alpha=args.lora_alpha,
            lora_dropout=args.lora_dropout,
            target_modules=TARGET_MODULES,
            bias="none",
            task_type=TaskType.CAUSAL_LM,
        ),
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    trainer_dir = args.output_dir / "trainer"
    total_steps = optimizer_steps(len(rows), args.micro_batch, args.grad_accum, args.max_steps)
    warmup_steps = integer_warmup_steps(total_steps, args.warmup_ratio)
    save_steps = 1 if args.smoke else 100
    train_args = TrainingArguments(
        output_dir=str(trainer_dir),
        per_device_train_batch_size=args.micro_batch,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.learning_rate,
        lr_scheduler_type="cosine",
        warmup_steps=warmup_steps,
        num_train_epochs=1,
        max_steps=args.max_steps if args.max_steps is not None else -1,
        bf16=torch.cuda.is_available(),
        logging_steps=1 if args.smoke else 10,
        save_steps=save_steps,
        save_total_limit=2,
        seed=args.seed,
        data_seed=args.seed,
        report_to="none",
        remove_unused_columns=False,
        dataloader_num_workers=0,
        **checkpointing_argument(),
    )
    trainer = Trainer(
        model=model,
        args=train_args,
        train_dataset=dataset,
        data_collator=collate,
    )
    resume = latest_checkpoint(trainer_dir)
    train_result = trainer.train(resume_from_checkpoint=resume)
    adapter_dir = args.output_dir / "adapter"
    trainer.save_model(str(adapter_dir))
    tokenizer.save_pretrained(adapter_dir)
    metrics = {
        "arm": args.arm,
        "global_step": int(trainer.state.global_step),
        "hyperparameters": {
            "grad_accum": args.grad_accum,
            "learning_rate": args.learning_rate,
            "lora_alpha": args.lora_alpha,
            "lora_dropout": args.lora_dropout,
            "lora_r": args.lora_r,
            "max_seq_len": args.max_seq_len,
            "micro_batch": args.micro_batch,
            "target_modules": TARGET_MODULES,
            "warmup_ratio": args.warmup_ratio,
            "warmup_steps": warmup_steps,
        },
        "label": "training log, not a benchmark score",
        "model": args.model,
        "seed": args.seed,
        "train_loss": float(train_result.training_loss),
        "train_rows": len(rows),
        "train_tokens": int(sum(int(row.get("n_tokens", 0)) for row in rows)),
    }
    (args.output_dir / "train_metrics.json").write_text(
        json.dumps(metrics, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    done.write_text("ok\n", encoding="utf-8")
    if args.smoke:
        from peft import PeftModel

        base = load_causal_lm(args.model, torch.float32)
        loaded = PeftModel.from_pretrained(base, adapter_dir)
        loaded.eval()
        probe = tokenizer("Problem:\n1+1\n\nSolution:\n", return_tensors="pt")
        with torch.no_grad():
            loaded(**probe)


if __name__ == "__main__":
    main()
