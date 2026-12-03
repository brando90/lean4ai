"""Pure text features for training targets. No model or network imports."""

from __future__ import annotations

import re

BOXED = re.compile(r"\\boxed\s*\{")
HASH_ANS = re.compile(r"(?m)^\s*####\s*\S")
ANSWER_PHRASE = re.compile(r"(?i)\b(the (final )?answer is|final answer|answer:)")
DIGIT = re.compile(r"\d")
LEAN_IDENT_PROMPT = re.compile(r"^Problem:\nTheorem: [^\s]*\n\nSolution:\n$")
LEAN_MARKERS = re.compile(r"[⊢↑∀∃→↔∈⊆≤≥≠λ∘]|`")
CODE_FENCE = re.compile(r"```")
LEAN3_BLOCK = re.compile(r"(?m)^\s*begin\s*$")
INDENT4 = re.compile(r"(?m)^    \S")
QED_WORDS = re.compile(r"(?i)\b(this completes the proof|q\.e\.d|which proves|we have proved|hence proved|proof is complete)\b")


def last_nonempty_line(text: str) -> str:
    for line in reversed(text.strip().splitlines()):
        if line.strip():
            return line.strip()
    return ""


def features(prompt: str, response: str, n_tokens: int, max_seq_len: int = 1024) -> dict[str, object]:
    last = last_nonempty_line(response)
    n_lean = len(LEAN_MARKERS.findall(response))
    return {
        "has_boxed": int(bool(BOXED.search(response))),
        "has_hash_answer": int(bool(HASH_ANS.search(response))),
        "has_answer_phrase": int(bool(ANSWER_PHRASE.search(response))),
        "has_explicit_answer_marker": int(bool(BOXED.search(response) or HASH_ANS.search(response) or ANSWER_PHRASE.search(response))),
        "last_line_has_digit": int(bool(DIGIT.search(last))),
        "has_code_fence": int(bool(CODE_FENCE.search(response))),
        "lean3_begin_block": int(bool(LEAN3_BLOCK.search(response))),
        "has_4space_indented_line": int(bool(INDENT4.search(response))),
        "qed_phrase": int(bool(QED_WORDS.search(response))),
        "prompt_is_lean_name_only": int(bool(LEAN_IDENT_PROMPT.match(prompt))),
        "hit_max_seq_len": int(n_tokens >= max_seq_len),
        "resp_chars": len(response),
        "digit_frac": (len(DIGIT.findall(response)) / len(response)) if response else 0.0,
        "lean_markers_per_kchar": (1000.0 * n_lean / len(response)) if response else 0.0,
        "n_tokens": n_tokens,
    }
