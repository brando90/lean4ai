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

Submit from this directory so `SLURM_SUBMIT_DIR` contains `prepare_data.py`. Slurm runs a copy of the batch script from its spool, so the jobs do not locate the repo from the script file itself. If you submit from another directory, put a checkout at `$SCRATCH/lean4ai_exp01/repo` or set `EXP_DIR`.

Each array task trains one cell, then evaluates it. Data, runs, logs, and `TMPDIR` are under `$SCRATCH/lean4ai_exp01` (`$WORK_DIR`), not in the git checkout. After all six cells and the base eval finish:

```bash
python3 analyze.py --runs "$SCRATCH/lean4ai_exp01/runs" --out results.md
```

If a cell already wrote predictions and then died in the grader, re-score them without loading the model:

```bash
python3 eval_math.py --regrade-only --arm base --output-dir "$SCRATCH/lean4ai_exp01/runs/base"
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

On Sherlock, `prepare_data.py` writes `$SCRATCH/lean4ai_exp01/data/lean_unfiltered.jsonl`, `nl_math_control.jsonl`, and `data_manifest.json`. Training and eval outputs go to `$SCRATCH/lean4ai_exp01/runs/`.

## Status

| Step | Status | Notes |
|---|---|---|
| Preregistration | Done | `PREREG.md`, 11-29-2026, before any job from this folder |
| Data build | TODO | Sherlock prepare job |
| Base eval | TODO | same job |
| Six SFT cells | TODO | array 0-5 |
| `results.md` | TODO | `analyze.py` after the cells exist |
| Wave 2 `lean_filtered` | Blocked | 167/200 pilot is too small; scale the filter first |
