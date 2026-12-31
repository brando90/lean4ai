"""Greedy evaluation of each frozen adapter. No server or sampling."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from train import MODEL, REV, SEEDS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(next(ROOT.glob("01_*"))))
import eval_math as em

TASKS = {"math500": ("MATH-500", 500), "gsm8k": ("GSM8K", 1319)}


def prompt(problem: str) -> str:
    return "Problem:\n" + problem.strip() + "\n\nPut your final answer within \\boxed{}.\n\nSolution:\n"


def inputs(task: str) -> list[dict[str, str]]:
    name, n = TASKS[task]
    rows = em.load_benchmark(name)
    ref = next(ROOT.glob(f"03_*/results/followup/base/seed_42/eval_boxed_instruction/preds_{task}.jsonl"))
    baseline = [json.loads(line) for line in ref.read_text().splitlines()]
    keys = {r["id"]: r["gold"] for r in rows}
    assert len(keys) == len(rows) == len(baseline) == n
    assert keys == {r["id"]: r["gold"] for r in baseline}
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    datasets = {task: inputs(task) for task in TASKS}
    import vllm
    from vllm import LLM, SamplingParams
    from vllm.lora.request import LoRARequest

    settings = dict(model=MODEL, revision=REV, tokenizer_revision=REV, dtype="bfloat16", max_model_len=4096,
                    enable_lora=True, max_lora_rank=16, max_loras=1, max_num_seqs=512,
                    gpu_memory_utilization=0.80, generation_config="vllm", seed=0)
    (args.root / "engine.json").write_text(json.dumps(dict(vllm=vllm.__version__, **settings), indent=2) + "\n")
    llm = LLM(**settings)
    for i, (seed, arm) in enumerate([(s, a) for s in SEEDS for a in "PLS"], 1):
        key = f"{arm}{seed}"
        folder = (args.root / key).resolve()
        info = json.loads((folder / "receipt.json").read_text())
        assert info["adapter_sha256"] == hashlib.sha256((folder / "adapter_model.safetensors").read_bytes()).hexdigest()
        request = LoRARequest(key, i, str(folder))
        for task, rows in datasets.items():
            path = folder / f"preds_{task}.jsonl"
            if path.exists():
                continue
            params = SamplingParams(temperature=0, top_p=1, max_tokens=1024,
                                    stop=list(em.GSM8K_STOP_STRINGS) if task == "gsm8k" else None)
            prompts = [prompt(r["problem"]) for r in rows]
            outputs = llm.generate(prompts, params, lora_request=request, use_tqdm=False)
            assert len(outputs) == len(rows)
            tmp = path.with_suffix(".partial")
            with tmp.open("w") as handle:
                for row, p, output in zip(rows, prompts, outputs, strict=True):
                    assert p == output.prompt and len(output.outputs) == 1
                    item = output.outputs[0]
                    assert item.finish_reason in ("length", "stop") and len(item.token_ids) <= 1024
                    rec = dict(id=row["id"], gold=row["gold"], pred_raw=item.text,
                               finish=item.finish_reason, tokens=len(item.token_ids))
                    handle.write(json.dumps(rec) + "\n")
            tmp.replace(path)
            print("FINISHED", key, task, len(rows), flush=True)


if __name__ == "__main__":
    main()
