#!/usr/bin/env bash
# Exp 14 single-cell runner on SNAP mercury2 (RTX A4000 16 GB).
# Usage: run_exp14_cell.sh <arm> <seed> <gpu_idx> <max_steps>
set -euo pipefail
ARM=$1
SEED=$2
GPU=$3
MAX_STEPS=$4

W=/tmp/brando9_lean4ai_exp14
REPO=/lfs/mercury2/0/brando9/lean4ai_exp04/repo
EXP05=$REPO/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026
EXP14=$REPO/experiments/14_neutral_filler_low_epoch_and_decontam_start_29Dec2026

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

echo "$(date) START Exp14 $ARM seed=$SEED gpu=$GPU max_steps=$MAX_STEPS"
if [ ! -f "$OUT/TRAIN_DONE" ]; then
  python3 "$EXP14/train_exp14.py" \
    --train-jsonl "$W/data/$ARM.jsonl" \
    --output-dir "$OUT" \
    --arm "$ARM" \
    --seed "$SEED" \
    --learning-rate 2e-5 \
    --max-steps "$MAX_STEPS"
fi
rm -rf "$OUT/trainer"
echo "$(date) TRAINED Exp14 $ARM seed=$SEED"

if [ ! -f "$OUT/eval_boxed_instruction/CELL_DONE" ]; then
  python3 "$EXP14/eval_exp14_boxed.py" \
    --arm "$ARM" \
    --adapter "$OUT/adapter" \
    --seed "$SEED" \
    --model Qwen/Qwen3-4B-Base \
    --output-dir "$OUT/eval_boxed_instruction" \
    --batch-size 16
fi
echo "$(date) EVAL_BOXED_DONE Exp14 $ARM seed=$SEED"

if [ ! -f "$OUT/eval_mmlu/MMLU_DONE" ]; then
  python3 "$EXP05/eval_mmlu.py" \
    --arm "$ARM" \
    --seed "$SEED" \
    --model Qwen/Qwen3-4B-Base \
    --adapter "$OUT/adapter" \
    --output-dir "$OUT/eval_mmlu"
fi
echo "$(date) CELL_ALL_DONE Exp14 $ARM seed=$SEED"
