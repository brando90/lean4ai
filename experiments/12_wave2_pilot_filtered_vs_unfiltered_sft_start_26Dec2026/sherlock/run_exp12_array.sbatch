#!/usr/bin/env bash
#SBATCH -p gpu
#SBATCH --constraint=GPU_SKU:L40S
#SBATCH -G 1
#SBATCH -c 8
#SBATCH --mem=48G
#SBATCH -t 03:00:00
#SBATCH --requeue
#SBATCH --array=0-11
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com,brandojazz@gmail.com
#SBATCH --job-name=exp12_wave2
#SBATCH --output=/scratch/users/%u/lean4ai_exp12/logs/%x-%A_%a.out
#SBATCH --error=/scratch/users/%u/lean4ai_exp12/logs/%x-%A_%a.err

set -euo pipefail

WORK_DIR="${SCRATCH}/lean4ai_exp12"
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
  0)  ARM=wave2_filtered_nlprompt; SEED=42 ;;
  1)  ARM=wave2_filtered_nlprompt; SEED=43 ;;
  2)  ARM=wave2_filtered_nlprompt; SEED=44 ;;
  3)  ARM=wave2_filtered_idprompt; SEED=42 ;;
  4)  ARM=wave2_filtered_idprompt; SEED=43 ;;
  5)  ARM=wave2_filtered_idprompt; SEED=44 ;;
  6)  ARM=leandojo_unfiltered_54k; SEED=42 ;;
  7)  ARM=leandojo_unfiltered_54k; SEED=43 ;;
  8)  ARM=leandojo_unfiltered_54k; SEED=44 ;;
  9)  ARM=nl_math_54k;             SEED=42 ;;
  10) ARM=nl_math_54k;             SEED=43 ;;
  11) ARM=nl_math_54k;             SEED=44 ;;
  *) echo "bad SLURM_ARRAY_TASK_ID=${SLURM_ARRAY_TASK_ID}" >&2; exit 1 ;;
esac

OUT="${WORK_DIR}/runs/${ARM}/seed_${SEED}"
mkdir -p "${OUT}/eval_boxed_instruction" "${OUT}/eval_mmlu"

if [ ! -f "${OUT}/TRAIN_DONE" ]; then
  python3 "${EXP10}/train_exp10.py" \
    --train-jsonl "${DATA_DIR}/${ARM}.jsonl" \
    --output-dir "${OUT}" \
    --arm "${ARM}" \
    --seed "${SEED}" \
    --model Qwen/Qwen3-4B-Base \
    --learning-rate 2e-5 \
    --max-steps 60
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
echo "$(date) EXP12_CELL_DONE ${ARM} seed=${SEED}"
