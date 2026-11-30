#!/usr/bin/env bash
#SBATCH -p gpu
#SBATCH --constraint=GPU_SKU:L40S
#SBATCH -G 1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-06:00:00
#SBATCH --requeue
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com
#SBATCH --job-name=exp01_prep
#SBATCH --output=/scratch/users/%u/lean4ai_exp01/logs/%x-%j.out
#SBATCH --error=/scratch/users/%u/lean4ai_exp01/logs/%x-%j.err

set -euo pipefail

if [[ -z "${SCRATCH:-}" ]]; then
  echo "SCRATCH is not set" >&2
  exit 1
fi

# Slurm copies this file to /var/spool/slurmd/job<id>/slurm_script, so do not
# derive the repo path from this script's own location.
if [[ -n "${SLURM_SUBMIT_DIR:-}" && -f "${SLURM_SUBMIT_DIR}/prepare_data.py" ]]; then
  EXP_DIR="${EXP_DIR:-$SLURM_SUBMIT_DIR}"
else
  EXP_DIR="${EXP_DIR:-$SCRATCH/lean4ai_exp01/repo/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026}"
fi
WORK_DIR="${WORK_DIR:-$SCRATCH/lean4ai_exp01}"
export WORK_DIR
export EXP_DIR
export TMPDIR="$WORK_DIR/tmp"
export HF_HOME="${HF_HOME:-/scratch/users/brando9/.huggingface}"
export TOKENIZERS_PARALLELISM=false
mkdir -p "$WORK_DIR/data" "$WORK_DIR/runs" "$WORK_DIR/logs" "$WORK_DIR/tmp"

if [[ ! -f "${EXP_DIR}/prepare_data.py" ]]; then
  echo "prepare_data.py not found in EXP_DIR=${EXP_DIR}" >&2
  exit 1
fi

# shellcheck disable=SC1091
source "${WORK_DIR}/venv/bin/activate"
cd "${WORK_DIR}"

python3 "${EXP_DIR}/prepare_data.py" --output-dir "${WORK_DIR}/data" --target-tokens 8000000
python3 "${EXP_DIR}/eval_math.py" \
  --arm base \
  --model Qwen/Qwen3-4B-Base \
  --output-dir "${WORK_DIR}/runs/base"
