"""Build token-matched JSONL arms for the preregistered Qwen3 SFT run."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any

from formatting import file_sha256, render_pair, select_to_budget, write_jsonl

LEAN_DATASET = "AI4M/leandojo-informalized"
NL_DATASET = "AI-MO/NuminaMath-CoT"
MODEL_NAME = "Qwen/Qwen3-4B-Base"
# Hub card field observed empty for the LeanDojo informalization set.
LEAN_LICENSE_FIELD: list[str] = []


def _as_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        for key in ("text", "content", "informalization", "solution", "problem"):
            if isinstance(value.get(key), str):
                return str(value[key])
        return ""
    return str(value)


def lean_problem_solution(row: dict[str, Any]) -> tuple[str, str] | None:
    keys = set(row)
    if "informal_statement" in keys and "informal_proof" in keys:
        problem = _as_text(row.get("informal_statement")).strip()
        solution = _as_text(row.get("informal_proof")).strip()
    elif "problem" in keys and "solution" in keys:
        problem = _as_text(row.get("problem")).strip()
        solution = _as_text(row.get("solution")).strip()
    else:
        informal = _as_text(row.get("informalization") or row.get("informal")).strip()
        name = _as_text(row.get("full_name") or row.get("name")).strip()
        if not informal:
            return None
        problem = f"Theorem: {name}" if name else "Theorem:"
        solution = informal
    if not problem or not solution:
        return None
    return problem, solution


def nl_problem_solution(row: dict[str, Any]) -> tuple[str, str] | None:
    problem = _as_text(row.get("problem") or row.get("question")).strip()
    solution = _as_text(row.get("solution") or row.get("answer")).strip()
    if (not problem or not solution) and isinstance(row.get("messages"), list):
        user_bits: list[str] = []
        assistant_bits: list[str] = []
        for message in row["messages"]:
            if not isinstance(message, dict):
                continue
            role = str(message.get("role", ""))
            text = _as_text(message.get("content")).strip()
            if role in {"user", "human"} and text:
                user_bits.append(text)
            elif role in {"assistant", "gpt"} and text:
                assistant_bits.append(text)
        problem = problem or "\n".join(user_bits).strip()
        solution = solution or "\n".join(assistant_bits).strip()
    if not problem or not solution:
        return None
    return problem, solution


def _require_columns(name: str, columns: list[str], accepted: list[str]) -> None:
    if any(col in columns for col in accepted):
        return
    raise SystemExit(
        f"{name} columns {columns} do not include any of {accepted}. "
        "Refusing to guess a training field."
    )


def load_pairs(dataset_id: str, split: str, kind: str) -> list[tuple[str, str]]:
    from datasets import load_dataset

    dataset = load_dataset(dataset_id, split=split)
    columns = list(dataset.column_names)
    if kind == "lean":
        _require_columns(
            dataset_id,
            columns,
            ["informalization", "informal", "informal_statement", "problem"],
        )
        extract = lean_problem_solution
    else:
        _require_columns(dataset_id, columns, ["problem", "question", "messages"])
        extract = nl_problem_solution
    pairs: list[tuple[str, str]] = []
    for row in dataset:
        parsed = extract(dict(row))
        if parsed is not None:
            pairs.append(parsed)
    if not pairs:
        raise SystemExit(f"{dataset_id} produced no usable problem/solution rows")
    return pairs


def _encode_len(tokenizer: Any, prompt: str, response: str) -> int:
    prompt_ids = tokenizer.encode(prompt, add_special_tokens=False)
    response_ids = tokenizer.encode(response, add_special_tokens=False)
    eos = tokenizer.eos_token_id
    return len(prompt_ids) + len(response_ids) + (0 if eos is None else 1)


def truncate_pair(
    tokenizer: Any, problem: str, solution: str, max_seq_len: int, token_cap: int
) -> tuple[str, str, int] | None:
    prompt, response, _text = render_pair(problem, solution)
    eos = tokenizer.eos_token_id
    prompt_ids = tokenizer.encode(prompt, add_special_tokens=False)
    response_ids = tokenizer.encode(response, add_special_tokens=False)
    if not response_ids or token_cap < 2 or max_seq_len < 2:
        return None
    room = min(max_seq_len, token_cap) - (0 if eos is None else 1)
    if room < 2:
        return None
    if len(prompt_ids) >= room:
        prompt_ids = prompt_ids[: room - 1]
        response_ids = response_ids[:1]
    else:
        response_ids = response_ids[: room - len(prompt_ids)]
    if not response_ids:
        return None
    while response_ids:
        prompt_text = tokenizer.decode(prompt_ids, skip_special_tokens=True)
        response_text = tokenizer.decode(response_ids, skip_special_tokens=True)
        prompt_out, response_out, _text = render_pair(prompt_text, response_text)
        # render_pair strips and rebuilds the template. Keep the already-templated prompt.
        prompt_out = prompt_text
        response_out = response_text
        n_tokens = _encode_len(tokenizer, prompt_out, response_out)
        limit = min(max_seq_len, token_cap)
        if 2 <= n_tokens <= limit:
            return prompt_out, response_out, n_tokens
        response_ids = response_ids[:-1]
    return None


def pack_arm(
    tokenizer: Any,
    pairs: list[tuple[str, str]],
    budget: int,
    max_seq_len: int,
    shuffle_seed: int,
) -> tuple[list[dict[str, object]], int]:
    order = list(range(len(pairs)))
    random.Random(shuffle_seed).shuffle(order)
    prepared: list[tuple[str, str, int]] = []
    for index in order:
        packed = truncate_pair(tokenizer, pairs[index][0], pairs[index][1], max_seq_len, max_seq_len)
        if packed is not None:
            prepared.append(packed)
    lengths = [item[2] for item in prepared]
    chosen = select_to_budget(lengths, budget)
    rows: list[dict[str, object]] = []
    total = 0
    for index, take in enumerate(chosen):
        prompt, response, n_tokens = prepared[index]
        if n_tokens != take:
            trimmed = _cut_to_exact(tokenizer, prompt, response, take, max_seq_len)
            if trimmed is None:
                raise RuntimeError(f"could not cut an example toward {take} tokens")
            prompt, response, n_tokens = trimmed
        rows.append(
            {
                "n_tokens": n_tokens,
                "prompt": prompt,
                "response": response,
                "text": prompt + response,
            }
        )
        total += n_tokens
        if n_tokens != take:
            break
    return rows, total


def _cut_to_exact(
    tokenizer: Any, prompt: str, response: str, token_cap: int, max_seq_len: int
) -> tuple[str, str, int] | None:
    eos = tokenizer.eos_token_id
    prompt_ids = tokenizer.encode(prompt, add_special_tokens=False)
    response_ids = tokenizer.encode(response, add_special_tokens=False)
    content_cap = min(max_seq_len, token_cap) - (0 if eos is None else 1)
    if len(prompt_ids) >= content_cap:
        prompt_ids = prompt_ids[: max(content_cap - 1, 0)]
    response_ids = response_ids[: max(content_cap - len(prompt_ids), 0)]
    best: tuple[str, str, int] | None = None
    while response_ids:
        prompt_text = tokenizer.decode(prompt_ids, skip_special_tokens=True)
        response_text = tokenizer.decode(response_ids, skip_special_tokens=True)
        n_tokens = _encode_len(tokenizer, prompt_text, response_text)
        if n_tokens == token_cap and n_tokens <= max_seq_len:
            return prompt_text, response_text, n_tokens
        if n_tokens < token_cap and (best is None or n_tokens > best[2]):
            best = (prompt_text, response_text, n_tokens)
        response_ids = response_ids[:-1]
    return best


def match_arms(
    tokenizer: Any,
    lean_pairs: list[tuple[str, str]],
    nl_pairs: list[tuple[str, str]],
    target_tokens: int,
    max_seq_len: int,
    shuffle_seed: int,
) -> tuple[list[dict[str, object]], list[dict[str, object]], int]:
    budget = target_tokens
    lean_rows: list[dict[str, object]] = []
    nl_rows: list[dict[str, object]] = []
    lean_n = 0
    nl_n = 0
    for _ in range(8):
        lean_rows, lean_n = pack_arm(tokenizer, lean_pairs, budget, max_seq_len, shuffle_seed)
        nl_rows, nl_n = pack_arm(tokenizer, nl_pairs, lean_n, max_seq_len, shuffle_seed)
        if lean_n == nl_n and lean_n > 0:
            return lean_rows, nl_rows, lean_n
        budget = min(lean_n, nl_n)
    raise SystemExit(f"failed to match token budgets ({lean_n} vs {nl_n})")


def write_manifest(
    path: Path,
    lean_path: Path,
    nl_path: Path,
    lean_rows: list[dict[str, object]],
    nl_rows: list[dict[str, object]],
    achieved: int,
    args: argparse.Namespace,
) -> None:
    payload = {
        "achieved_tokens_per_arm": achieved,
        "label": "dataset manifest, not a benchmark score",
        "lean_license_field": LEAN_LICENSE_FIELD,
        "lean_license_note": (
            f"{LEAN_DATASET} cardData.license is an empty list. "
            "Re-check the Hub card before any public derivative dataset release."
        ),
        "max_seq_len": args.max_seq_len,
        "model": args.model,
        "nl_dataset": NL_DATASET,
        "lean_dataset": LEAN_DATASET,
        "shuffle_seed": args.shuffle_seed,
        "target_tokens": args.target_tokens,
        "arms": {
            "lean_unfiltered": {
                "path": lean_path.name,
                "rows": len(lean_rows),
                "sha256": file_sha256(lean_path),
                "tokens": sum(int(row["n_tokens"]) for row in lean_rows),
            },
            "nl_math_control": {
                "path": nl_path.name,
                "rows": len(nl_rows),
                "sha256": file_sha256(nl_path),
                "tokens": sum(int(row["n_tokens"]) for row in nl_rows),
            },
        },
    }
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("data"))
    parser.add_argument("--target-tokens", type=int, default=8_000_000)
    parser.add_argument("--max-seq-len", type=int, default=1024)
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--shuffle-seed", type=int, default=42)
    parser.add_argument("--lean-dataset", default=LEAN_DATASET)
    parser.add_argument("--nl-dataset", default=NL_DATASET)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.target_tokens < 1:
        raise SystemExit("--target-tokens must be positive")
    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    lean_pairs = load_pairs(args.lean_dataset, "train", "lean")
    nl_pairs = load_pairs(args.nl_dataset, "train", "nl")
    lean_rows, nl_rows, achieved = match_arms(
        tokenizer,
        lean_pairs,
        nl_pairs,
        args.target_tokens,
        args.max_seq_len,
        args.shuffle_seed,
    )
    out = args.output_dir
    lean_path = out / "lean_unfiltered.jsonl"
    nl_path = out / "nl_math_control.jsonl"
    write_jsonl(lean_path, lean_rows)
    write_jsonl(nl_path, nl_rows)
    write_manifest(out / "data_manifest.json", lean_path, nl_path, lean_rows, nl_rows, achieved, args)


if __name__ == "__main__":
    main()
