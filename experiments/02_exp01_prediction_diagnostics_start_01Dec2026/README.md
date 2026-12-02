# Experiment 02: Prediction Diagnostics for Experiment 01 (12-01-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/02_exp01_prediction_diagnostics_start_01Dec2026/README.md>

**Date:** 12-01-2026

**TLDR:** Exploratory CPU-only diagnostics on the `12,733` per-problem saved prediction features (`./exp01_runs/feats.csv.gz`, MD5 `cebb157a72a52d2d63a9397faea3b4f0`, all `7` cells; the first `6`-cell run had `10,914` rows) from `01_controlled_informalized_lean_sft_qwen3_start_29Nov2026` (`Qwen/Qwen3-4B-Base`, harness `eval_math.py`, **benchmark score**, no Lean check, no DT). Separates missing `\boxed{}` answer delimiters (`~20.6 pp` of the `-35.8 pp` `MATH-500` gap vs. `nl_math_control`), length-cap truncation / run-ons (ruled out), and `base` Python code blocks (ruled out) from the `-10.0 pp` to `-15.3 pp` deficit that persists even when answers are extracted, without altering Experiment 01's locked seed-level paired $t$-test.

## Goal and decision criterion

Test whether `lean_unfiltered`'s deficit below unmodified `base` and token-matched `nl_math_control` on `MATH-500` (`test`, $n = 500$) and `GSM8K` (`test`, $n = 1,319$) is explained by **(a)** missing `\boxed{}` / `####` answer delimiters, **(b)** `max_new_tokens = 1024` truncation (`n_tok >= 1020`) or `Problem:`/`Question:` run-ons, **(c)** `base` ```` ```python ... ```output ```` code blocks, or **(d)** a substantive / post-extraction accuracy gap, using the pre-computed thresholds in [`PROTOCOL.md`](PROTOCOL.md) and [`PREREG.md`](PREREG.md).

## Files (one sentence of purpose per file)

```text
PROTOCOL.md
PREREG.md
README.md
claude_code.md
pytest.ini
analyze_exp01_preds.py
tests/test_analyze.py
results/exp01_diagnostics.json
results/fig_exp01_diagnostics.png
results.md
```

- [`PROTOCOL.md`](PROTOCOL.md): Locks the exploratory scope, exact statistics, problem-level filters, `20,000`-draw problem-clustered bootstrap (`seed = 20261201`), exact McNemar formulas, and subtraction directions before computing any results.
- [`PREREG.md`](PREREG.md): Locks quantitative predictions `P1a`–`P6` for candidate explanations `(a)`–`(d)` and the deterministic classification rule before running `analyze_exp01_preds.py`.
- [`README.md`](README.md): Summarizes the experiment's goal, one-sentence file inventory, single-command reproduction instructions, dependencies, and execution status.
- [`claude_code.md`](claude_code.md): Provides the self-contained agent dispatch prompt for reproducing or rerunning Experiment 02 once `nl_math_control` seed `44` lands.
- [`pytest.ini`](pytest.ini): Scopes `pytest` discovery to `tests/` inside this experiment folder without traversing sibling symlinks.
- [`analyze_exp01_preds.py`](analyze_exp01_preds.py): Computes per-run Wilson intervals, format/truncation shares, conditional and per-subject accuracies, `20,000`-draw problem-clustered bootstrap contrasts, exact McNemar tests, transition tables, and the diagnostic figure from `--feats` into `--out` (and optional `--fig`).
- [`tests/test_analyze.py`](tests/test_analyze.py): Verifies hand-computed per-run counts, conditional accuracy, seed-pooled contrasts, exact McNemar $p$-values, `base`-to-`lean` transitions, and CLI execution on a tiny 16-row fixture.
- [`results/exp01_diagnostics.json`](results/exp01_diagnostics.json): Stores the complete machine-readable diagnostic output, `eval_summaries.txt` / `sherlock_aggregates.txt` cross-checks, bootstrap intervals, McNemar counts, transition matrices, and `PREREG.md` gate verdicts.
- [`results/fig_exp01_diagnostics.png`](results/fig_exp01_diagnostics.png): Plots `MATH-500` format shares, unconditional vs. conditional `MATH-500` accuracy, `GSM8K` accuracy vs. extractor sources, and paired problem-bootstrap contrasts with `ax.grid(True)` on every subplot.
- [`results.md`](results.md): Reports the headline findings, full metric and contrast tables, counterevidence, failed `PREREG.md` predictions, and the exact Sherlock `pred_raw` check needed to close remaining identification gaps.

## Method and single-command rerun

1. Lock [`PROTOCOL.md`](PROTOCOL.md) and [`PREREG.md`](PREREG.md) before running any calculation on `feats.csv.gz`.
2. Run unit tests and execute `analyze_exp01_preds.py` (rerunnable by the exact same command once `nl_math_control` seed `44` finishes and `feats.csv.gz` is regenerated):

```bash
unset OPENAI_API_KEY ANTHROPIC_API_KEY GEMINI_API_KEY XAI_API_KEY
pytest -q tests/test_analyze.py
python3 analyze_exp01_preds.py \
  --feats exp01_runs/feats.csv.gz \
  --out results/exp01_diagnostics.json \
  --fig results/fig_exp01_diagnostics.png
```

## Dependencies

- Python 3.10+ standard library, `numpy`, `matplotlib` (for `--fig`), and `pytest` (for `tests/test_analyze.py`).
- External inputs: `./exp01_runs/feats.csv.gz` (plus optional sibling `./exp01_runs/eval_summaries.txt` and `./exp01_runs/sherlock_aggregates.txt`). Zero GPU, zero network, zero LLM calls, zero Lean compilation.

## Status

| Step | Status | Notes |
|---|---|---|
| `PROTOCOL.md` & `PREREG.md` | Done | Locked `12-01-2026` prior to computing results |
| `analyze_exp01_preds.py` & `tests/test_analyze.py` | Done | `1 passed` in `pytest`; `0` cross-check mismatches |
| `results/exp01_diagnostics.json` & figure | Done | all `7` configs (`12,733` rows); same verdict, `P4a` now passes (12-01-2026 20:35) |
| `results.md` | Done | Includes all metrics, counterevidence, and `3` failed sub-predictions |
| Rerun with `nl_math_control` seed `44` | Done | 12-01-2026 20:35; see `results.md` "Seed 44 update" |
