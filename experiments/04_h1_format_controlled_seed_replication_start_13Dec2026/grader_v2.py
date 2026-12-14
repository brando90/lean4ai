r"""Grader v2 for lean4ai Exp 04: Exp 01's answers_equivalent plus two fixes, frozen before any Exp 04 seed 43/44 eval is read.

Fix 1 (tuples): Exp 01 normalize_answer strips every comma, so "(1,2)" and "12" collapse and "(3, 4)" vs "(4, 3)" can match.
  v2 splits top-level comma lists. Thousands separators ("1,000", "12,345.5") are still joined into one number.
  Bracketed lists ((), [], \left( ... ) are compared in order, element by element; a bare list "1, 2" is compared as a multiset.
  A list never equals a scalar.
Fix 2 (percent): a trailing "%" or "\%" is dropped on both sides ("50%" == "50"); Exp 01 dropped only "\%".
Everything else falls back to Exp 01 answers_equivalent (string, then 1 s SymPy). Benchmark score; no Lean check; no DT.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

EXP01 = Path(__file__).resolve().parent.parent / "01_controlled_informalized_lean_sft_qwen3_start_29Nov2026"
sys.path.insert(0, str(EXP01))

import eval_math as em  # noqa: E402

THOUSANDS = re.compile(r"^[+-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?$")
OPEN_CLOSE = {"(": ")", "[": "]", "\\{": "\\}"}


def _clean(text: str) -> str:
    t = (text or "").strip().replace("\\$", "").replace("$", "")
    t = t.replace("\\left", "").replace("\\right", "")
    # v2.1 (amended 12-13-2026 before any seed 43/44 prediction existed): LaTeX spacing and escaped dollars
    t = t.replace("\\!", "").replace("\\,", "").replace("\\;", "").replace("\\ ", "").replace("\\$", "")
    t = re.sub(r"\\text\s*\{\s*\}", "", t)
    t = t.strip()
    t = re.sub(r"(\\%|%)\s*$", "", t).strip()
    t = re.sub(r"\\text\s*\{\s*(\\%|%)\s*\}\s*$", "", t).strip()
    return t


def _split_top(text: str) -> list[str]:
    parts, depth, cur = [], 0, []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    parts.append("".join(cur).strip())
    return parts


def _as_list(text: str) -> tuple[str, list[str]] | None:
    """Return (kind, elements) if text is a top-level comma list, else None. kind is 'ordered' or 'bag'."""
    t = text.strip()
    if THOUSANDS.match(t.replace(" ", "")):
        return None
    for o, c in OPEN_CLOSE.items():
        if t.startswith(o) and t.endswith(c):
            inner = t[len(o) : len(t) - len(c)]
            if "," in inner and len(_split_top(inner)) > 1:
                parts = _split_top(inner)
                if all(THOUSANDS.match(p.replace(" ", "")) is None or len(parts) > 1 for p in parts):
                    return ("ordered" if o != "\\{" else "bag", parts)
            return None
    parts = _split_top(t)
    if len(parts) > 1:
        joined = t.replace(" ", "")
        if THOUSANDS.match(joined):
            return None
        return ("bag", parts)
    return None


def answers_equivalent_v2(prediction: str, gold: str) -> bool:
    try:
        p, g = _clean(prediction), _clean(gold)
        if not p or not g:
            return False
        lp, lg = _as_list(p), _as_list(g)
        if (lp is None) != (lg is None):
            return False
        if lp is not None and lg is not None:
            ep, eg = lp[1], lg[1]
            if len(ep) != len(eg):
                return False
            if lp[0] == "ordered" and lg[0] == "ordered":
                return all(answers_equivalent_v2(a, b) for a, b in zip(ep, eg))
            remaining = list(eg)
            for a in ep:
                hit = next((k for k, b in enumerate(remaining) if answers_equivalent_v2(a, b)), None)
                if hit is None:
                    return False
                remaining.pop(hit)
            return True
        return em.answers_equivalent(p, g)
    except Exception:
        return False


def grade_row_v2(row: dict, benchmark: str) -> bool:
    raw = row.get("pred_raw")
    answer = str(row.get("pred_answer") or "")
    if isinstance(raw, str) and raw:
        extracted = em.prediction_answer(raw, benchmark)
        answer = extracted or ("" if benchmark == "GSM8K" else answer)
    return bool(answer) and answers_equivalent_v2(answer, str(row.get("gold") or ""))
