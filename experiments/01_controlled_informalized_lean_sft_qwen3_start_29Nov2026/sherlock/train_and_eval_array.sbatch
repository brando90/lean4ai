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

if [[ -z "${SCRATCH:-}" ]]; then
  echo "SCRATCH is not set" >&2
  exit 1
fi

case "${SLURM_ARRAY_TASK_ID}" in
  0) ARM=lean_unfiltered; SEED=42 ;;
  1) ARM=lean_unfiltered; SEED=43 ;;
  2) ARM=lean_unfiltered; SEED=44 ;;
  3) ARM=nl_math_control; SEED=42 ;;
  4) ARM=nl_math_control; SEED=43 ;;
  5) ARM=nl_math_control; SEED=44 ;;
  *) echo "unexpected SLURM_ARRAY_TASK_ID=${SLURM_ARRAY_TASK_ID}" >&2; exit 1 ;;
esac

# Slurm copies this file to /var/spool/slurmd/job<id>/slurm_script, so do not
# derive the repo path from this script's own location.
if [[ -n "${SLURM_SUBMIT_DIR:-}" && -f "${SLURM_SUBMIT_DIR}/prepare_data.py" ]]; then
  EXP_DIR="${EXP_DIR:-$SLURM_SUBMIT_DIR}"
else
  EXP_DIR="${EXP_DIR:-$SCRATCH/lean4ai_exp01/repo/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026}"
fi
WORK_DIR="${WORK_DIR:-$SCRATCH/lean4ai_exp01}"
OUT="${WORK_DIR}/runs/${ARM}/seed_${SEED}"
export WORK_DIR
export EXP_DIR
export TMPDIR="$WORK_DIR/tmp"
export HF_HOME="${HF_HOME:-/scratch/users/brando9/.huggingface}"
export TOKENIZERS_PARALLELISM=false
mkdir -p "$WORK_DIR/data" "$WORK_DIR/runs" "$WORK_DIR/logs" "$WORK_DIR/tmp" "$OUT"

if [[ ! -f "${EXP_DIR}/train_sft.py" || ! -f "${WORK_DIR}/data/${ARM}.jsonl" ]]; then
  echo "missing ${EXP_DIR}/train_sft.py or ${WORK_DIR}/data/${ARM}.jsonl" >&2
  exit 1
fi

# shellcheck disable=SC1091
source "${WORK_DIR}/venv/bin/activate"
cd "${WORK_DIR}"

python3 "${EXP_DIR}/train_sft.py" \
  --train-jsonl "${WORK_DIR}/data/${ARM}.jsonl" \
  --output-dir "${OUT}" \
  --arm "${ARM}" \
  --seed "${SEED}"
python3 "${EXP_DIR}/eval_math.py" \
  --arm "${ARM}" \
  --seed "${SEED}" \
  --model Qwen/Qwen3-4B-Base \
  --adapter "${OUT}/adapter" \
  --output-dir "${OUT}"
