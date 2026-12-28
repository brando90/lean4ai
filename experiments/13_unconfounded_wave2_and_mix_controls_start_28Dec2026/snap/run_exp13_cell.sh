#!/usr/bin/env bash
# Exp 13 single-cell runner on SNAP mercury2 (RTX A4000 16 GB).
# Usage: run_exp13_cell.sh <arm> <seed> <gpu_uuid> [max_steps]
set -euo pipefail
ARM=$1
SEED=$2
GPU=$3
MAX_STEPS=${4:-60}

W=/tmp/brando9_lean4ai_exp13
REPO=/lfs/mercury2/0/brando9/lean4ai_exp04/repo
EXP05=$REPO/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026
EXP13=$REPO/experiments/13_unconfounded_wave2_and_mix_controls_start_28Dec2026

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

STEP_ARG=()
if [ "$MAX_STEPS" != "none" ]; then
  STEP_ARG=(--max-steps "$MAX_STEPS")
fi

echo "$(date) START Exp13 $ARM seed=$SEED gpu=$GPU max_steps=$MAX_STEPS"
if [ ! -f "$OUT/TRAIN_DONE" ]; then
  python3 "$EXP13/train_exp13.py" \
    --train-jsonl "$W/data/$ARM.jsonl" \
    --output-dir "$OUT" \
    --arm "$ARM" \
    --seed "$SEED" \
    --learning-rate 2e-5 \
    "${STEP_ARG[@]}"
fi
rm -rf "$OUT/trainer"
echo "$(date) TRAINED Exp13 $ARM seed=$SEED"

if [ ! -f "$OUT/eval_boxed_instruction/CELL_DONE" ]; then
  python3 "$EXP13/eval_exp13_boxed.py" \
    --arm "$ARM" \
    --adapter "$OUT/adapter" \
    --seed "$SEED" \
    --model Qwen/Qwen3-4B-Base \
    --output-dir "$OUT/eval_boxed_instruction" \
    --batch-size 16
fi
echo "$(date) EVAL_BOXED_DONE Exp13 $ARM seed=$SEED"

if [ ! -f "$OUT/eval_mmlu/MMLU_DONE" ]; then
  python3 "$EXP05/eval_mmlu.py" \
    --arm "$ARM" \
    --seed "$SEED" \
    --model Qwen/Qwen3-4B-Base \
    --adapter "$OUT/adapter" \
    --output-dir "$OUT/eval_mmlu"
fi
echo "$(date) CELL_ALL_DONE Exp13 $ARM seed=$SEED"
