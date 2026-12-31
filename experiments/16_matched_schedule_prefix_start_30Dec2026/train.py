"""Matched schedules with identical initial adapters and explicit data streams."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np

MODEL = "Qwen/Qwen3-4B-Base"
REV = "906bfd4b4dc7f14ee4320094d8b41684abff8539"
SEEDS = (42, 43, 44)
TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]


def rate(step: int, horizon: int) -> float:
    warmup = {11: 1, 60: 3}[horizon]
    return 2e-5 * (step / warmup if step < warmup else
                   (1 + math.cos(math.pi * (step - warmup) / (horizon - warmup))) / 2)


def stream(seed: int) -> list[int]:
    rng = np.random.default_rng(seed)
    return np.concatenate([rng.permutation(167) for _ in range(12)])[:1920].tolist()


def encode(tok: Any, path: Path) -> list[tuple[list[int], list[int]]]:
    rows = []
    for line in path.read_text().splitlines():
        row = json.loads(line)
        prompt = "Problem:\n" + row["theorem_in_words_v2"].strip() + "\n\nSolution:\n"
        response = row["faithful_informal_proof"].strip() + "\n"
        p, r = [tok.encode(s, add_special_tokens=False) for s in (prompt, response)]
        assert p and r and len(p) + len(r) < 1024
        rows.append((p, r + [tok.eos_token_id]))
    assert len(rows) == 167 and sum(len(p) for p, _ in rows) == 41726
    assert sum(len(r) - 1 for _, r in rows) == 30215
    return rows


def batch(rows: list[tuple[list[int], list[int]]], pad: int) -> dict[str, Any]:
    import torch
    width = max(len(p) + len(r) for p, r in rows)
    tokens, labels, masks = [], [], []
    for p, r in rows:
        n = width - len(p) - len(r)
        tokens.append(p + r + [pad] * n)
        labels.append([-100] * len(p) + r + [-100] * n)
        masks.append([1] * (width - n) + [0] * n)
    return {k: torch.tensor(v, device="cuda") for k, v in
            (("input_ids", tokens), ("attention_mask", masks), ("labels", labels))}


def train(seed: int, horizon: int, rows: list, out: Path, pad: int) -> dict:
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM

    base = AutoModelForCausalLM.from_pretrained(MODEL, revision=REV, dtype=torch.bfloat16,
                                                attn_implementation="sdpa", local_files_only=True)
    base.config.use_cache = False
    torch.manual_seed(seed)
    model = get_peft_model(base, LoraConfig(
        r=16, lora_alpha=32, lora_dropout=0.05, target_modules=TARGETS, bias="none",
        task_type="CAUSAL_LM")).to("cuda").train()
    params = [p for p in model.parameters() if p.requires_grad]
    assert params and all(p.dtype == torch.float32 for p in params)
    initial = hashlib.sha256()
    for p in params:
        initial.update(p.detach().cpu().numpy().tobytes())
    opt = torch.optim.AdamW(params, lr=2e-5, weight_decay=0.0, betas=(0.9, 0.999), eps=1e-8)
    order = stream(seed)
    trace = []
    start = time.monotonic()
    torch.manual_seed(seed)
    for step in range(horizon):
        group = [rows[i] for i in order[32 * step:32 * (step + 1)]]
        total = sum(len(r) for _, r in group)
        opt.param_groups[0]["lr"] = rate(step, horizon)
        opt.zero_grad(set_to_none=True)
        value = torch.zeros((), device="cuda")
        for j in range(0, 32, 8):
            micro = group[j:j + 8]
            weight = sum(len(r) for _, r in micro) / total
            loss = model(**batch(micro, pad)).loss * weight
            value += loss.detach()
            loss.backward()
        norm = torch.nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True)
        opt.step()
        trace.append([step + 1, rate(step, horizon), total, value.item(), norm.item()])
        if step == 0 or (step + 1) % 5 == 0:
            print(seed, horizon, trace[-1], round(time.monotonic() - start, 2), "sec",
                  round(torch.cuda.max_memory_allocated() / 2**30, 2), "GiB", flush=True)
        if step + 1 in (11, 60):
            name = "S" if horizon == 11 else ("P" if step == 10 else "L")
            path = out / f"{name}{seed}"
            model.save_pretrained(path)
            info = dict(seed=seed, horizon=horizon, arm=name, trace=trace,
                        init_sha256=initial.hexdigest(), order=order[:32 * (step + 1)],
                        adapter_sha256=hashlib.sha256((path / "adapter_model.safetensors").read_bytes()).hexdigest())
            (path / "receipt.json").write_text(json.dumps(info) + "\n")
            print("saved", path, flush=True)
    return info


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("pairs", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    import torch
    import transformers
    import peft
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(MODEL, revision=REV, local_files_only=True)
    rows = encode(tok, args.pairs)
    args.out.mkdir(parents=True, exist_ok=True)
    config = dict(model=MODEL, revision=REV, torch=torch.__version__, transformers=transformers.__version__,
                  peft=peft.__version__, numpy=np.__version__, gpu=torch.cuda.get_device_name(),
                  pairs_sha256=hashlib.sha256(args.pairs.read_bytes()).hexdigest())
    print(config, flush=True)
    (args.out / "environment.json").write_text(json.dumps(config, indent=2) + "\n")
    for seed in SEEDS:
        runs = []
        for horizon, arm in [(11, "S"), (60, "L")]:
            done = args.out / f"{arm}{seed}" / "receipt.json"
            if not done.exists():
                train(seed, horizon, rows, args.out, tok.pad_token_id)
            runs.append(json.loads(done.read_text()))
        assert runs[0]["init_sha256"] == runs[1]["init_sha256"]
        assert runs[0]["order"] == runs[1]["order"][:352]
        assert [x[2] for x in runs[0]["trace"]] == [x[2] for x in runs[1]["trace"][:11]]


if __name__ == "__main__":
    main()
