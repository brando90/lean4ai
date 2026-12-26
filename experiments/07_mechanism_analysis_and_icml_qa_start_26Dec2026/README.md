# Experiment 07: Mechanism & Forgetting Analysis of Exp 03/04 + Two-Lane Round-Robin ICML 2027 QA Audit (12-26-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/07_mechanism_analysis_and_icml_qa_start_26Dec2026/README.md>

**TLDR:** CPU mechanism/forgetting/subject breakdown and optimizer-update audit of Exp 03–04 MATH-500 predictions (instructed-boxed eval, grader v2.1), paired with a two-lane non-Anthropic round-robin ICML 2027 & Award-Paper QA audit (`personal-codex` + `cursor-ultra` `grok-4.7-high`). All accuracy numbers are **benchmark scores** (no Lean check, no differential testing).

## Contents

- `analyze_mechanism.py`: deterministic analysis script over Exp 03 & Exp 04 MATH-500 predictions and Exp 04 `train_metrics.json`.
- `results/mechanism_summary.json`: machine-readable output.
- `results.md`: consolidated findings and ICML 2027 / Award-Paper consensus verdict.
- `qa/codex_icml_2027_audit.md`: verbatim Lane 1 audit (`personal-codex`).
- `qa/grok_icml_2027_audit.md`: verbatim Lane 2 audit (`cursor-ultra` / `grok-4.7-high`).
- `tests/test_mechanism.py`: verification tests asserting exact Exp 04 score reproduction and accounting invariants.

**TLDR-end:** [lean4ai: exp07_mechanism_and_icml_qa] Reproducible CPU mechanism/forgetting audit of Exp 03–04 and two-lane round-robin ICML 2027 readiness consensus.
