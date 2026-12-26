#!/usr/bin/env bash
# Exp 08a single-cell runner on SNAP mercury2 (RTX A4000 16 GB):
# Optimizer-step-matched Lean SFT (max_steps=124, matching nl_2M's 124 updates).
# Usage: run_exp08a_cell.sh <seed> <gpu_uuid>
set -euo pipefail
SEED=$1
GPU=$2

W=/tmp/brando9_lean4ai_exp08a
REPO=/tmp/brando9_lean4ai_exp08a/repo
EXP05=$REPO/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026
DATA=/lfs/mercury2/0/brando9/lean4ai_exp04/data_2M/lean_unfiltered.jsonl

export HOME=/lfs/mercury2/0/brando9
export HF_HOME=/lfs/mercury2/0/brando9/.cache/huggingface
export HF_DATASETS_CACHE=/tmp/brando9_lean4ai_exp05/hf_datasets
export HF_HUB_OFFLINE=1
export TMPDIR=$W/tmp
export TOKENIZERS_PARALLELISM=false
export CUDA_VISIBLE_DEVICES=$GPU
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

source /lfs/mercury2/0/brando9/lean4ai_exp04/venv/bin/activate
mkdir -p "$W/tmp" "$W/runs/lean_124steps/seed_$SEED"
OUT=$W/runs/lean_124steps/seed_$SEED

echo "$(date) START lean_124steps seed=$SEED gpu=$GPU host=$(hostname -s)"
if [ ! -f "$OUT/TRAIN_DONE" ]; then
  python3 "$EXP05/train_exp05.py" \
    --train-jsonl "$DATA" \
    --output-dir "$OUT" \
    --arm lean_unfiltered \
    --seed "$SEED" \
    --max-steps 124
  touch "$OUT/TRAIN_DONE"
fi
rm -rf "$OUT/trainer"
echo "$(date) TRAINED lean_124steps seed=$SEED"

if [ ! -f "$OUT/eval_boxed_instruction/CELL_DONE" ]; then
  python3 "$EXP05/eval_exp05_boxed.py" \
    --arm lean_unfiltered \
    --adapter "$OUT/adapter" \
    --seed "$SEED" \
    --model Qwen/Qwen3-4B-Base \
    --output-dir "$OUT/eval_boxed_instruction" \
    --batch-size 16
  touch "$OUT/eval_boxed_instruction/CELL_DONE"
fi
echo "$(date) EVAL_BOXED_DONE lean_124steps seed=$SEED"

if [ ! -f "$OUT/eval_mmlu/MMLU_DONE" ]; then
  python3 "$EXP05/eval_mmlu.py" \
    --arm lean_unfiltered \
    --seed "$SEED" \
    --model Qwen/Qwen3-4B-Base \
    --adapter "$OUT/adapter" \
    --output-dir "$OUT/eval_mmlu"
  touch "$OUT/eval_mmlu/MMLU_DONE"
fi
echo "$(date) CELL_ALL_DONE lean_124steps seed=$SEED"
