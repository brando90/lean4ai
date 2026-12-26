#!/usr/bin/env bash
#SBATCH -p gpu
#SBATCH --constraint=GPU_SKU:L40S
#SBATCH -G 1
#SBATCH -c 8
#SBATCH --mem=48G
#SBATCH -t 04:00:00
#SBATCH --requeue
#SBATCH --array=0-11
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com,brandojazz@gmail.com
#SBATCH --job-name=exp10_mix_lr
#SBATCH --output=/scratch/users/%u/lean4ai_exp10/logs/%x-%A_%a.out
#SBATCH --error=/scratch/users/%u/lean4ai_exp10/logs/%x-%A_%a.err

set -euo pipefail

WORK_DIR="${SCRATCH}/lean4ai_exp10"
REPO="${SCRATCH}/lean4ai_exp01/repo"
EXP05="${REPO}/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026"
EXP10="${REPO}/experiments/10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026"
DATA_DIR="${WORK_DIR}/data"

export HF_HOME="${HF_HOME:-/scratch/users/brando9/.huggingface}"
export TMPDIR="${WORK_DIR}/tmp"
export TOKENIZERS_PARALLELISM=false
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
mkdir -p "${WORK_DIR}/logs" "${TMPDIR}"

source "${SCRATCH}/lean4ai_exp01/venv/bin/activate"

case "${SLURM_ARRAY_TASK_ID}" in
  0)  ARM=mix_63steps;    SEED=42; JSONL="${DATA_DIR}/mix_2M.jsonl";          LR=2e-5; STEPS=63  ;;
  1)  ARM=mix_63steps;    SEED=43; JSONL="${DATA_DIR}/mix_2M.jsonl";          LR=2e-5; STEPS=63  ;;
  2)  ARM=mix_63steps;    SEED=44; JSONL="${DATA_DIR}/mix_2M.jsonl";          LR=2e-5; STEPS=63  ;;
  3)  ARM=nl_1M_170steps; SEED=42; JSONL="${DATA_DIR}/nl_1M.jsonl";           LR=2e-5; STEPS=170 ;;
  4)  ARM=nl_1M_170steps; SEED=43; JSONL="${DATA_DIR}/nl_1M.jsonl";           LR=2e-5; STEPS=170 ;;
  5)  ARM=nl_1M_170steps; SEED=44; JSONL="${DATA_DIR}/nl_1M.jsonl";           LR=2e-5; STEPS=170 ;;
  6)  ARM=lean_2M_lr5e6;  SEED=42; JSONL="${DATA_DIR}/lean_unfiltered.jsonl"; LR=5e-6; STEPS=124 ;;
  7)  ARM=lean_2M_lr5e6;  SEED=43; JSONL="${DATA_DIR}/lean_unfiltered.jsonl"; LR=5e-6; STEPS=124 ;;
  8)  ARM=lean_2M_lr5e6;  SEED=44; JSONL="${DATA_DIR}/lean_unfiltered.jsonl"; LR=5e-6; STEPS=124 ;;
  9)  ARM=nl_2M_lr5e6;    SEED=42; JSONL="${DATA_DIR}/nl_math_control.jsonl"; LR=5e-6; STEPS=124 ;;
  10) ARM=nl_2M_lr5e6;    SEED=43; JSONL="${DATA_DIR}/nl_math_control.jsonl"; LR=5e-6; STEPS=124 ;;
  11) ARM=nl_2M_lr5e6;    SEED=44; JSONL="${DATA_DIR}/nl_math_control.jsonl"; LR=5e-6; STEPS=124 ;;
  *) echo "bad SLURM_ARRAY_TASK_ID=${SLURM_ARRAY_TASK_ID}" >&2; exit 1 ;;
esac

OUT="${WORK_DIR}/runs/${ARM}/seed_${SEED}"
mkdir -p "${OUT}/eval_boxed_instruction" "${OUT}/eval_mmlu"

if [ ! -f "${OUT}/TRAIN_DONE" ]; then
  python3 "${EXP10}/train_exp10.py" \
    --train-jsonl "${JSONL}" \
    --output-dir "${OUT}" \
    --arm "${ARM}" \
    --seed "${SEED}" \
    --model Qwen/Qwen3-4B-Base \
    --learning-rate "${LR}" \
    --max-steps "${STEPS}"
fi
rm -rf "${OUT}/trainer"

if [ ! -f "${OUT}/eval_boxed_instruction/CELL_DONE" ]; then
  python3 "${EXP10}/eval_exp10_boxed.py" \
    --arm "${ARM}" --seed "${SEED}" \
    --model Qwen/Qwen3-4B-Base --adapter "${OUT}/adapter" \
    --output-dir "${OUT}/eval_boxed_instruction" --batch-size 16
fi

if [ ! -f "${OUT}/eval_mmlu/MMLU_DONE" ]; then
  python3 "${EXP05}/eval_mmlu.py" \
    --arm "${ARM}" --seed "${SEED}" \
    --model Qwen/Qwen3-4B-Base --adapter "${OUT}/adapter" \
    --output-dir "${OUT}/eval_mmlu"
fi
echo "$(date) EXP10_CELL_DONE ${ARM} seed=${SEED}"
