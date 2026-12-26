#!/usr/bin/env bash
#SBATCH -p gpu
#SBATCH --constraint=GPU_SKU:L40S
#SBATCH -G 1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 06:00:00
#SBATCH --requeue
#SBATCH --array=0-5
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com,brandojazz@gmail.com
#SBATCH --job-name=exp11_l3_sft
#SBATCH --output=/scratch/users/%u/lean4ai_exp11_llama3/logs/%x-%A_%a.out
#SBATCH --error=/scratch/users/%u/lean4ai_exp11_llama3/logs/%x-%A_%a.err

set -euo pipefail

WORK_DIR="${SCRATCH}/lean4ai_exp11_llama3"
REPO="${SCRATCH}/lean4ai_exp01/repo"
EXP05="${REPO}/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026"
MODEL="NousResearch/Meta-Llama-3.1-8B"

export HF_HOME="${HF_HOME:-/scratch/users/brando9/.huggingface}"
export TMPDIR="${WORK_DIR}/tmp"
export TOKENIZERS_PARALLELISM=false
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
mkdir -p "${WORK_DIR}/logs" "${TMPDIR}"

source "${SCRATCH}/lean4ai_exp01/venv/bin/activate"

MATCHED_STEPS=$(python3 -c "import json; print(json.load(open('${WORK_DIR}/data/data_manifest_llama3.json'))['matched_global_step'])")

case "${SLURM_ARRAY_TASK_ID}" in
  0) ARM=nl_math_control; SEED=42; EXTRA="" ;;
  1) ARM=nl_math_control; SEED=43; EXTRA="" ;;
  2) ARM=nl_math_control; SEED=44; EXTRA="" ;;
  3) ARM=lean_unfiltered; SEED=42; EXTRA="--max-steps ${MATCHED_STEPS}" ;;
  4) ARM=lean_unfiltered; SEED=43; EXTRA="--max-steps ${MATCHED_STEPS}" ;;
  5) ARM=lean_unfiltered; SEED=44; EXTRA="--max-steps ${MATCHED_STEPS}" ;;
  *) echo "bad SLURM_ARRAY_TASK_ID=${SLURM_ARRAY_TASK_ID}" >&2; exit 1 ;;
esac

OUT="${WORK_DIR}/runs/${ARM}/seed_${SEED}"
mkdir -p "${OUT}/eval_boxed_instruction" "${OUT}/eval_mmlu"

if [ ! -f "${OUT}/TRAIN_DONE" ]; then
  # shellcheck disable=SC2086
  python3 "${EXP05}/train_exp05.py" \
    --train-jsonl "${WORK_DIR}/data/${ARM}.jsonl" \
    --output-dir "${OUT}" \
    --arm "${ARM}" \
    --seed "${SEED}" \
    --model "${MODEL}" \
    ${EXTRA}
fi
rm -rf "${OUT}/trainer"

if [ ! -f "${OUT}/eval_boxed_instruction/CELL_DONE" ]; then
  python3 "${EXP05}/eval_exp05_boxed.py" --arm "${ARM}" --seed "${SEED}" \
    --model "${MODEL}" --adapter "${OUT}/adapter" \
    --output-dir "${OUT}/eval_boxed_instruction" --batch-size 8
fi

if [ ! -f "${OUT}/eval_mmlu/MMLU_DONE" ]; then
  python3 "${EXP05}/eval_mmlu.py" --arm "${ARM}" --seed "${SEED}" \
    --model "${MODEL}" --adapter "${OUT}/adapter" \
    --output-dir "${OUT}/eval_mmlu"
fi
echo "$(date) EXP11_CELL_DONE ${ARM} seed=${SEED}"
