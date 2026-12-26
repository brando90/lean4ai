#!/usr/bin/env bash
# Exp 10 single-cell runner on SNAP mercury2 (RTX A4000 16 GB).
# Usage: run_exp10_cell.sh <arm> <seed> <gpu_uuid> <train_jsonl> <lr> <max_steps>
set -euo pipefail
ARM=$1
SEED=$2
GPU=$3
JSONL=$4
LR=$5
STEPS=$6

W=/tmp/brando9_lean4ai_exp10
REPO=/lfs/mercury2/0/brando9/lean4ai_exp04/repo
EXP05=$REPO/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026
EXP10=$REPO/experiments/10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026

export HOME=/lfs/mercury2/0/brando9
export HF_HOME=/lfs/mercury2/0/brando9/.cache/huggingface
export HF_DATASETS_CACHE=/tmp/brando9_lean4ai_exp05/hf_datasets
export HF_HUB_OFFLINE=1
export TMPDIR=$W/tmp
export TOKENIZERS_PARALLELISM=false
export CUDA_VISIBLE_DEVICES=$GPU
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

source /lfs/mercury2/0/brando9/lean4ai_exp04/venv/bin/activate
mkdir -p "$W/tmp" "$W/runs/$ARM/seed_$SEED"
OUT=$W/runs/$ARM/seed_$SEED

echo "$(date) START $ARM seed=$SEED lr=$LR max_steps=$STEPS gpu=$GPU host=$(hostname -s)"
if [ ! -f "$OUT/TRAIN_DONE" ]; then
  python3 "$EXP10/train_exp10.py" \
    --train-jsonl "$JSONL" \
    --output-dir "$OUT" \
    --arm "$ARM" \
    --seed "$SEED" \
    --learning-rate "$LR" \
    --max-steps "$STEPS"
fi
rm -rf "$OUT/trainer"
echo "$(date) TRAINED $ARM seed=$SEED"

if [ ! -f "$OUT/eval_boxed_instruction/CELL_DONE" ]; then
  python3 "$EXP10/eval_exp10_boxed.py" \
    --arm "$ARM" \
    --adapter "$OUT/adapter" \
    --seed "$SEED" \
    --model Qwen/Qwen3-4B-Base \
    --output-dir "$OUT/eval_boxed_instruction" \
    --batch-size 16
fi
echo "$(date) EVAL_BOXED_DONE $ARM seed=$SEED"

if [ ! -f "$OUT/eval_mmlu/MMLU_DONE" ]; then
  python3 "$EXP05/eval_mmlu.py" \
    --arm "$ARM" \
    --seed "$SEED" \
    --model Qwen/Qwen3-4B-Base \
    --adapter "$OUT/adapter" \
    --output-dir "$OUT/eval_mmlu"
fi
echo "$(date) CELL_ALL_DONE $ARM seed=$SEED"
