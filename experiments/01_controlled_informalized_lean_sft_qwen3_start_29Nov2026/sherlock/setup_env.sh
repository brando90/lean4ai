#!/usr/bin/env bash
set -euo pipefail

if [[ -z "${SCRATCH:-}" ]]; then
  echo "SCRATCH is not set" >&2
  exit 1
fi

WORK_DIR="${WORK_DIR:-$SCRATCH/lean4ai_exp01}"
export WORK_DIR
export TMPDIR="$WORK_DIR/tmp"
export HF_HOME="${HF_HOME:-/scratch/users/brando9/.huggingface}"
mkdir -p "$WORK_DIR/data" "$WORK_DIR/runs" "$WORK_DIR/logs" "$WORK_DIR/tmp"

VENV="${WORK_DIR}/venv"
python3 -m venv "${VENV}"
# shellcheck disable=SC1091
source "${VENV}/bin/activate"
python -m pip install --upgrade pip
python -m pip install torch transformers peft datasets accelerate safetensors sympy
echo "venv ready at ${VENV}"
