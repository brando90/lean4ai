#!/usr/bin/env bash
#SBATCH -p gpu
#SBATCH -G 1
#SBATCH --constraint=GPU_SKU:L40S
#SBATCH -c 8
#SBATCH --mem=48G
#SBATCH -t 04:00:00
#SBATCH --requeue
#SBATCH --array=0-6
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com,brandojazz@gmail.com
#SBATCH --job-name=exp05b_8m_eval
#SBATCH --output=/scratch/users/%u/lean4ai_exp01/logs/%x-%A_%a.out
#SBATCH --error=/scratch/users/%u/lean4ai_exp01/logs/%x-%A_%a.err

set -euo pipefail

WORK_DIR="${SCRATCH}/lean4ai_exp01"
REPO="${WORK_DIR}/repo"
EXP03="${REPO}/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026"
EXP05="${REPO}/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026"
OUT_ROOT="${WORK_DIR}/exp05b_8m_eval"

export HF_HOME="${HF_HOME:-/scratch/users/brando9/.huggingface}"
export TMPDIR="${WORK_DIR}/tmp"
export TOKENIZERS_PARALLELISM=false
mkdir -p "${OUT_ROOT}" "${WORK_DIR}/logs" "${TMPDIR}"

source "${WORK_DIR}/venv/bin/activate"

case "${SLURM_ARRAY_TASK_ID}" in
  0) ARM=base; SEED=none; ADAPTER="" ;;
  1) ARM=lean_unfiltered; SEED=42; ADAPTER="${WORK_DIR}/runs/lean_unfiltered/seed_42/adapter" ;;
  2) ARM=lean_unfiltered; SEED=43; ADAPTER="${WORK_DIR}/runs/lean_unfiltered/seed_43/adapter" ;;
  3) ARM=lean_unfiltered; SEED=44; ADAPTER="${WORK_DIR}/runs/lean_unfiltered/seed_44/adapter" ;;
  4) ARM=nl_math_control; SEED=42; ADAPTER="${WORK_DIR}/runs/nl_math_control/seed_42/adapter" ;;
  5) ARM=nl_math_control; SEED=43; ADAPTER="${WORK_DIR}/runs/nl_math_control/seed_43/adapter" ;;
  6) ARM=nl_math_control; SEED=44; ADAPTER="${WORK_DIR}/runs/nl_math_control/seed_44/adapter" ;;
  *) echo "bad SLURM_ARRAY_TASK_ID=${SLURM_ARRAY_TASK_ID}" >&2; exit 1 ;;
esac

OUT="${OUT_ROOT}/${ARM}/seed_${SEED}"
mkdir -p "${OUT}/eval_boxed_instruction" "${OUT}/eval_mmlu"

if [ ! -f "${OUT}/eval_boxed_instruction/CELL_DONE" ]; then
  if [ -n "${ADAPTER}" ]; then
    python3 "${EXP03}/eval_formatted.py" --arm "${ARM}" --seed "${SEED}" \
      --model Qwen/Qwen3-4B-Base --adapter "${ADAPTER}" \
      --output-dir "${OUT}/eval_boxed_instruction" --batch-size 16
  else
    python3 "${EXP03}/eval_formatted.py" --arm base \
      --model Qwen/Qwen3-4B-Base \
      --output-dir "${OUT}/eval_boxed_instruction" --batch-size 16
  fi
fi

if [ ! -f "${OUT}/eval_mmlu/MMLU_DONE" ]; then
  if [ -n "${ADAPTER}" ]; then
    python3 "${EXP05}/eval_mmlu.py" --arm "${ARM}" --seed "${SEED}" \
      --model Qwen/Qwen3-4B-Base --adapter "${ADAPTER}" \
      --output-dir "${OUT}/eval_mmlu"
  else
    python3 "${EXP05}/eval_mmlu.py" --arm base --seed none \
      --model Qwen/Qwen3-4B-Base \
      --output-dir "${OUT}/eval_mmlu"
  fi
fi
echo "$(date) EXP05B_DONE ${ARM} seed=${SEED}"
