#!/bin/bash
# Exp 03 follow-up cell on a SNAP direct-SSH node. Usage: run_cell.sh <lean_2M|nl_2M|base> <gpu_uuid>
# Train (unless base) with Exp 01 train_sft.py, then eval with the Exp 01 prompt and with the boxed instruction.
set -euo pipefail
CELL=$1; GPU=$2; SEED=42
W=/lfs/skampere1/0/brando9/lean4ai_exp03
EXP01=$W/repo/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026
EXP03=$W/repo/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026
export HOME=/lfs/skampere1/0/brando9 HF_HOME=/lfs/skampere1/0/brando9/.cache/huggingface
export TMPDIR=$W/tmp TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$GPU
mkdir -p "$TMPDIR" "$W/runs"
source "$W/venv/bin/activate"
cd "$W"
OUT=$W/runs/$CELL/seed_$SEED
mkdir -p "$OUT"
echo "$(date) start $CELL gpu=$GPU host=$(hostname -s) commit=$(cd $W/repo && git rev-parse --short HEAD)"
ADAPTER_ARGS=()
LABEL=base
if [ "$CELL" != base ]; then
  case "$CELL" in lean_2M) LABEL=lean_unfiltered ;; nl_2M) LABEL=nl_math_control ;; *) echo "bad cell" >&2; exit 1 ;; esac
  python3 "$EXP01/train_sft.py" --train-jsonl "$W/data_2M/$LABEL.jsonl" --output-dir "$OUT" --arm "$LABEL" --seed "$SEED"
  ADAPTER_ARGS=(--adapter "$OUT/adapter" --seed "$SEED")
  echo "$(date) trained $CELL"
fi
python3 "$EXP01/eval_math.py" --arm "$LABEL" "${ADAPTER_ARGS[@]}" --model Qwen/Qwen3-4B-Base --output-dir "$OUT/eval_exp01_prompt" --batch-size 16
echo "$(date) eval_exp01_prompt done"
python3 "$EXP03/eval_formatted.py" --arm "$LABEL" "${ADAPTER_ARGS[@]}" --model Qwen/Qwen3-4B-Base --output-dir "$OUT/eval_boxed_instruction" --batch-size 16
echo "$(date) CELL_ALL_DONE $CELL"
