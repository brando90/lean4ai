#!/usr/bin/env bash
# Evaluate 0-shot MMLU Math on base + existing Exp 03/04 lean_2M & nl_2M adapters (seeds 42, 43, 44).
# Usage: run_exp05_mmlu_existing.sh <gpu_uuid>
set -euo pipefail
GPU=$1

W=/tmp/brando9_lean4ai_exp05
REPO=/lfs/mercury2/0/brando9/lean4ai_exp04/repo
EXP05=$REPO/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026

export HOME=/lfs/mercury2/0/brando9
export HF_HOME=/lfs/mercury2/0/brando9/.cache/huggingface
export HF_DATASETS_CACHE=$W/hf_datasets
export HF_HUB_OFFLINE=1
export TMPDIR=$W/tmp
export TOKENIZERS_PARALLELISM=false
export CUDA_VISIBLE_DEVICES=$GPU

source /lfs/mercury2/0/brando9/lean4ai_exp04/venv/bin/activate
mkdir -p "$W/tmp" "$W/runs/base/eval_mmlu"

echo "$(date) START MMLU_EXISTING gpu=$GPU"
python3 "$EXP05/eval_mmlu.py" --arm base --seed none --model Qwen/Qwen3-4B-Base --output-dir "$W/runs/base/eval_mmlu"

for ARM in lean_2M nl_2M; do
  if [ -d "$W/exp03_adapters/$ARM/seed_42/adapter" ]; then
    python3 "$EXP05/eval_mmlu.py" --arm "$ARM" --seed 42 --model Qwen/Qwen3-4B-Base \
      --adapter "$W/exp03_adapters/$ARM/seed_42/adapter" \
      --output-dir "$W/runs/$ARM/seed_42/eval_mmlu"
  fi
  for SEED in 43 44; do
    python3 "$EXP05/eval_mmlu.py" --arm "$ARM" --seed "$SEED" --model Qwen/Qwen3-4B-Base \
      --adapter "/lfs/mercury2/0/brando9/lean4ai_exp04/runs/$ARM/seed_$SEED/adapter" \
      --output-dir "$W/runs/$ARM/seed_$SEED/eval_mmlu"
  done
done
echo "$(date) MMLU_EXISTING_DONE"
