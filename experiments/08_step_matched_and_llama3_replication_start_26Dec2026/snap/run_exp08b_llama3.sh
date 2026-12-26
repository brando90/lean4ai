#!/usr/bin/env bash
# Exp 08b runner on SNAP skampere1 (A100-80GB):
# Second model family replication: meta-llama/Meta-Llama-3.1-8B (base, nl_2M, lean_2M step-matched, seeds 42-44).
# Usage: run_exp08b_llama3.sh <gpu_index_or_uuid>
set -euo pipefail
GPU=$1
W=/lfs/skampere1/0/brando9/lean4ai_exp08b_llama3
REPO=/lfs/skampere1/0/brando9/lean4ai_work_dec26/lean4ai
EXP05=$REPO/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026
DATA_DIR=/lfs/skampere1/0/brando9/lean4ai_exp03/data_2M
MODEL=meta-llama/Meta-Llama-3.1-8B

export HOME=/lfs/skampere1/0/brando9
export HF_HOME=/lfs/skampere1/0/brando9/.cache/huggingface
export HF_HUB_OFFLINE=1
export TOKENIZERS_PARALLELISM=false
export CUDA_VISIBLE_DEVICES=$GPU
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

source /lfs/skampere1/0/brando9/lean4ai_exp03/venv/bin/activate
mkdir -p "$W/runs" "$W/logs"

echo "$(date) START Exp 08b Llama-3.1-8B on gpu=$GPU"
# 1. Eval base
if [ ! -f "$W/runs/base/eval_boxed_instruction/CELL_DONE" ]; then
  python3 "$EXP05/eval_exp05_boxed.py" --arm base --seed 42 --model "$MODEL" --output-dir "$W/runs/base/eval_boxed_instruction" --batch-size 16
  touch "$W/runs/base/eval_boxed_instruction/CELL_DONE"
fi
if [ ! -f "$W/runs/base/eval_mmlu/MMLU_DONE" ]; then
  python3 "$EXP05/eval_mmlu.py" --arm base --seed 42 --model "$MODEL" --output-dir "$W/runs/base/eval_mmlu"
  touch "$W/runs/base/eval_mmlu/MMLU_DONE"
fi

# 2. Train & eval nl_2M first (to record exact global_step), then lean_2M matched to that exact global_step
for SEED in 42 43 44; do
  NL_OUT=$W/runs/nl_2M/seed_$SEED
  mkdir -p "$NL_OUT"
  if [ ! -f "$NL_OUT/TRAIN_DONE" ]; then
    python3 "$EXP05/train_exp05.py" --train-jsonl "$DATA_DIR/nl_math_control.jsonl" --output-dir "$NL_OUT" --arm nl_math_control --seed "$SEED" --model "$MODEL"
    touch "$NL_OUT/TRAIN_DONE"
  fi
  rm -rf "$NL_OUT/trainer"
  if [ ! -f "$NL_OUT/eval_boxed_instruction/CELL_DONE" ]; then
    python3 "$EXP05/eval_exp05_boxed.py" --arm nl_math_control --adapter "$NL_OUT/adapter" --seed "$SEED" --model "$MODEL" --output-dir "$NL_OUT/eval_boxed_instruction" --batch-size 16
    touch "$NL_OUT/eval_boxed_instruction/CELL_DONE"
  fi
  if [ ! -f "$NL_OUT/eval_mmlu/MMLU_DONE" ]; then
    python3 "$EXP05/eval_mmlu.py" --arm nl_math_control --adapter "$NL_OUT/adapter" --seed "$SEED" --model "$MODEL" --output-dir "$NL_OUT/eval_mmlu"
    touch "$NL_OUT/eval_mmlu/MMLU_DONE"
  fi

  NL_STEPS=$(python3 -c "import json; print(json.load(open('$NL_OUT/train_metrics.json'))['global_step'])")
  LEAN_OUT=$W/runs/lean_2M/seed_$SEED
  mkdir -p "$LEAN_OUT"
  if [ ! -f "$LEAN_OUT/TRAIN_DONE" ]; then
    python3 "$EXP05/train_exp05.py" --train-jsonl "$DATA_DIR/lean_unfiltered.jsonl" --output-dir "$LEAN_OUT" --arm lean_unfiltered --seed "$SEED" --model "$MODEL" --max-steps "$NL_STEPS"
    touch "$LEAN_OUT/TRAIN_DONE"
  fi
  rm -rf "$LEAN_OUT/trainer"
  if [ ! -f "$LEAN_OUT/eval_boxed_instruction/CELL_DONE" ]; then
    python3 "$EXP05/eval_exp05_boxed.py" --arm lean_unfiltered --adapter "$LEAN_OUT/adapter" --seed "$SEED" --model "$MODEL" --output-dir "$LEAN_OUT/eval_boxed_instruction" --batch-size 16
    touch "$LEAN_OUT/eval_boxed_instruction/CELL_DONE"
  fi
  if [ ! -f "$LEAN_OUT/eval_mmlu/MMLU_DONE" ]; then
    python3 "$EXP05/eval_mmlu.py" --arm lean_unfiltered --adapter "$LEAN_OUT/adapter" --seed "$SEED" --model "$MODEL" --output-dir "$LEAN_OUT/eval_mmlu"
    touch "$LEAN_OUT/eval_mmlu/MMLU_DONE"
  fi
done
echo "$(date) ALL_EXP08B_DONE"
