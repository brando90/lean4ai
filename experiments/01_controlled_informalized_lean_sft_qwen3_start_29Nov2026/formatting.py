"""Shared prompt template and token-budget helpers. No model imports."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Iterable, Sequence

PROMPT_HEAD = "Problem:\n"
PROMPT_TAIL = "\n\nSolution:\n"


def render_pair(problem: str, solution: str) -> tuple[str, str, str]:
    prompt = f"{PROMPT_HEAD}{problem.strip()}{PROMPT_TAIL}"
    response = solution.strip()
    return prompt, response, prompt + response


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_jsonl(path: Path, rows: Iterable[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True))
            handle.write("\n")


def select_to_budget(lengths: Sequence[int], budget: int) -> list[int]:
    """Pick a prefix, shortening the last item, so the sum equals min(budget, total)."""
    if budget < 0:
        raise ValueError("budget must be non-negative")
    taken: list[int] = []
    total = 0
    usable = [n for n in lengths if n > 0]
    pool = sum(usable)
    target = min(budget, pool)
    for n in usable:
        if total == target:
            break
        if total + n <= target:
            taken.append(n)
            total += n
            continue
        need = target - total
        if need > 0:
            taken.append(need)
            total += need
        break
    if total != target:
        raise RuntimeError(f"token selection summed to {total}, wanted {target}")
    return taken
