# Dispatch: Wave 1 controlled informalized-Lean SFT

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/claude_code.md>

**TLDR:** This prompt tells an agent to follow `PREREG.md` and the Sherlock commands in `README.md`. Success is a finished base eval plus six training cells, then `results.md`, without changing the frozen rule. The deliverable is the run directory under `$SCRATCH/lean4ai_exp01/` and `results.md`. Do not add a filtered training arm in this wave, and do not start a feature branch.

Read `PREREG.md` before editing hyperparameters, seeds, datasets, or the decision rule. Launch only with `sherlock/setup_env.sh`, `sherlock/prepare_and_eval_base.sbatch`, and `sherlock/train_and_eval_array.sbatch`. Label every accuracy as a benchmark score.

TL;DR: Run the preregistered Qwen3-4B Wave 1 SFT comparison on Sherlock and write `results.md` from the cell summaries.
