#!/bin/bash
#SBATCH --job-name=fol-thresholds
#SBATCH --account=open
#SBATCH --partition=basic
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=03:00:00
#SBATCH --output=results/slurm-thresholds-%j.out
#
# CPU only: baseline threshold tuning on the training splits and matched-FPR
# combinations with llm_lf (experiments/thresholds.py), seeds 0-4.
# Submit:  sbatch scripts/icds_thresholds.slurm
set -euo pipefail
PROJECT_DIR="$(pwd)"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface" HF_HUB_CACHE="${PROJECT_DIR}/.cache/huggingface/hub"
export HF_HUB_OFFLINE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=8
CONDA_ENV_DIR="${PROJECT_DIR}/.conda_envs/fol"
export PATH="${CONDA_ENV_DIR}/bin:${PATH}" LD_LIBRARY_PATH="${CONDA_ENV_DIR}/lib:${LD_LIBRARY_PATH:-}"
"${CONDA_ENV_DIR}/bin/python" -m experiments.thresholds
