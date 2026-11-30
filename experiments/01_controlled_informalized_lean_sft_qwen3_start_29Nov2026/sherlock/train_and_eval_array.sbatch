#!/usr/bin/env bash
#SBATCH -p gpu
#SBATCH --constraint=GPU_SKU:L40S
#SBATCH -G 1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 1-00:00:00
#SBATCH --requeue
#SBATCH --array=0-5
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com
#SBATCH --job-name=exp01_sft
#SBATCH --output=/scratch/users/%u/lean4ai_exp01/logs/%x-%A_%a.out
#SBATCH --error=/scratch/users/%u/lean4ai_exp01/logs/%x-%A_%a.err

set -euo pipefail

case "${SLURM_ARRAY_TASK_ID}" in
  0) ARM=lean_unfiltered; SEED=42 ;;
  1) ARM=lean_unfiltered; SEED=43 ;;
  2) ARM=lean_unfiltered; SEED=44 ;;
  3) ARM=nl_math_control; SEED=42 ;;
  4) ARM=nl_math_control; SEED=43 ;;
  5) ARM=nl_math_control; SEED=44 ;;
  *) echo "unexpected SLURM_ARRAY_TASK_ID=${SLURM_ARRAY_TASK_ID}" >&2; exit 1 ;;
esac

EXP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT="${SCRATCH}/lean4ai_exp01"
OUT="${ROOT}/runs/${ARM}/seed_${SEED}"
mkdir -p "${ROOT}/logs" "${OUT}"
# shellcheck disable=SC1091
source "${ROOT}/venv/bin/activate"
export HF_HOME="${HF_HOME:-${SCRATCH}/.huggingface}"
export TOKENIZERS_PARALLELISM=false
cd "${EXP_DIR}"

python3 train_sft.py \
  --train-jsonl "${EXP_DIR}/data/${ARM}.jsonl" \
  --output-dir "${OUT}" \
  --arm "${ARM}" \
  --seed "${SEED}"
python3 eval_math.py \
  --arm "${ARM}" \
  --seed "${SEED}" \
  --model Qwen/Qwen3-4B-Base \
  --adapter "${OUT}/adapter" \
  --output-dir "${OUT}"
