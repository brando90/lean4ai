# Controlled informalized-Lean SFT, Qwen3-4B (11-29-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/README.md>

**Date:** 11-29-2026

**TLDR:** Preregistered Wave 1 on `Qwen/Qwen3-4B-Base`: eval-only `base`, LoRA SFT on `AI4M/leandojo-informalized`, and a token-matched `AI-MO/NuminaMath-CoT` control, seeds 42, 43, 44. The filtered arm waits for Wave 2. Scores are benchmark scores (no Lean check, no DT). The frozen rule is `PREREG.md`.

## Launch on Sherlock

From this directory, after `SCRATCH` is set:

```bash
bash sherlock/setup_env.sh
mkdir -p "$SCRATCH/lean4ai_exp01/logs"
sbatch sherlock/prepare_and_eval_base.sbatch
sbatch --dependency=afterok:<PREP_ID> sherlock/train_and_eval_array.sbatch
```

`<PREP_ID>` is the job id printed by the prepare `sbatch`. One way to capture it:

```bash
PREP_ID=$(sbatch --parsable sherlock/prepare_and_eval_base.sbatch)
sbatch --dependency=afterok:${PREP_ID} sherlock/train_and_eval_array.sbatch
```

Each array task trains one cell, then evaluates it. Logs go to `$SCRATCH/lean4ai_exp01/logs/`. Run artifacts go to `$SCRATCH/lean4ai_exp01/runs/`. After all six cells and the base eval finish:

```bash
python3 analyze.py --runs "$SCRATCH/lean4ai_exp01/runs" --out results.md
```

## Layout

```text
PREREG.md
README.md
prepare_data.py
train_sft.py
eval_math.py
analyze.py
formatting.py
sherlock/setup_env.sh
sherlock/prepare_and_eval_base.sbatch
sherlock/train_and_eval_array.sbatch
tests/test_eval_parser.py
```

`prepare_data.py` writes `data/lean_unfiltered.jsonl`, `data/nl_math_control.jsonl`, and `data/data_manifest.json`. Those files are local run products.

## Status

| Step | Status | Notes |
|---|---|---|
| Preregistration | Done | `PREREG.md`, 11-29-2026, before any job from this folder |
| Data build | TODO | Sherlock prepare job |
| Base eval | TODO | same job |
| Six SFT cells | TODO | array 0-5 |
| `results.md` | TODO | `analyze.py` after the cells exist |
| Wave 2 `lean_filtered` | Blocked | 167/200 pilot is too small; scale the filter first |
