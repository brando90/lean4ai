#!/bin/bash
# Exp 04 chain on SNAP mercury2 (RTX A4000 16 GB). Usage: run_chain.sh <lean_2M|nl_2M> <gpu_uuid> <seed> [<seed> ...]
# For each seed: Exp 01 train_sft.py on the Exp 03 2M-token arm (byte-identical data, md5 in PREREG.md), then the
# Exp 03 instructed-boxed eval only (eval_formatted.py). Seeds run one after another on one GPU. Benchmark score; no Lean check; no DT.
set -uo pipefail
CELL=$1; GPU=$2; shift 2
W=/lfs/mercury2/0/brando9/lean4ai_exp04
EXP01=$W/repo/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026
EXP03=$W/repo/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026
export HOME=/lfs/mercury2/0/brando9 HF_HOME=/lfs/mercury2/0/brando9/.cache/huggingface HF_HUB_OFFLINE=1
export TMPDIR=$W/tmp TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$GPU PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
source "$W/venv/bin/activate"
cd "$W"
case "$CELL" in lean_2M) LABEL=lean_unfiltered ;; nl_2M) LABEL=nl_math_control ;; *) echo "bad cell" >&2; exit 1 ;; esac
for SEED in "$@"; do
  OUT=$W/runs/$CELL/seed_$SEED
  mkdir -p "$OUT"
  echo "$(date) start $CELL seed=$SEED gpu=$GPU host=$(hostname -s) commit=$(cd $W/repo && git rev-parse --short HEAD)"
  if [ ! -f "$OUT/adapter/adapter_config.json" ]; then
    python3 "$EXP01/train_sft.py" --train-jsonl "$W/data_2M/$LABEL.jsonl" --output-dir "$OUT" --arm "$LABEL" --seed "$SEED" || { echo "$(date) TRAIN_FAILED $CELL seed=$SEED"; exit 2; }
  fi
  rm -rf "$OUT"/checkpoint-*   # disk on mercury2 is nearly full; the final adapter is kept
  echo "$(date) trained $CELL seed=$SEED"
  python3 "$EXP03/eval_formatted.py" --arm "$LABEL" --adapter "$OUT/adapter" --seed "$SEED" --model Qwen/Qwen3-4B-Base --output-dir "$OUT/eval_boxed_instruction" --batch-size 16 || { echo "$(date) EVAL_FAILED $CELL seed=$SEED"; exit 3; }
  echo "$(date) CELL_ALL_DONE $CELL seed=$SEED"
done
echo "$(date) CHAIN_DONE $CELL"
