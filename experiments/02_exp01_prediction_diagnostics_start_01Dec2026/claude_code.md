# Dispatch: Experiment 02 Diagnostics of Saved Experiment 01 Predictions

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/02_exp01_prediction_diagnostics_start_01Dec2026/claude_code.md>

**TLDR:** This prompt runs the locked CPU-only diagnostics in `PROTOCOL.md` and `PREREG.md` on the per-problem feature table (`feats.csv.gz`) extracted from Experiment `01_controlled_informalized_lean_sft_qwen3_start_29Nov2026` predictions, and refreshes `results/exp01_diagnostics.json`, `results/fig_exp01_diagnostics.png`, and `results.md` when `nl_math_control` seed `44` finishes on Sherlock. Success means `pytest` passes, `0` count mismatches appear against `eval_summaries.txt`, and every number in `results.md` matches `results/exp01_diagnostics.json`. Do not edit `PROTOCOL.md`, `PREREG.md`, or any file in `01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/`, and unset all paid LLM API keys before running.

Read `~/agents-config/INDEX_RULES.md`, `PROTOCOL.md`, and `PREREG.md` first. Run from this folder with `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, and `XAI_API_KEY` unset:

```bash
unset OPENAI_API_KEY ANTHROPIC_API_KEY GEMINI_API_KEY XAI_API_KEY
pytest -q tests/test_analyze.py
python3 analyze_exp01_preds.py \
  --feats ../../../exp01_runs/feats.csv.gz \
  --out results/exp01_diagnostics.json \
  --fig results/fig_exp01_diagnostics.png
```

Then update `results.md` from `results/exp01_diagnostics.json` (keeping every failed prediction and counterevidence note explicit) and label every accuracy as a benchmark score (no Lean check, no DT). Note: `ub9sc` and `ub9` mean ultimate brando9 scalable coworker, the assistant that works for Brando Miranda.

TL;DR: Run `pytest` and `analyze_exp01_preds.py` (CPU-only Python + numpy + matplotlib, no LLM/GPU/Lean calls) to produce `results/exp01_diagnostics.json` and `results/fig_exp01_diagnostics.png`, then sync `results.md`.
