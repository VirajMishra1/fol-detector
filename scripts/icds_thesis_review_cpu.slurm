#!/bin/bash
#SBATCH --job-name=fol-review-cpu
#SBATCH --account=open
#SBATCH --partition=basic
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=03:00:00
#SBATCH --output=results/slurm-thesis-review-cpu-%j.out
#
# CPU only: NotInject under every seed's tuned thresholds, and Prompt Guard's
# third-party (injection-or-jailbreak) score on the data-channel sets
# (scripts/thesis_review_cpu.py). Submit: sbatch scripts/icds_thesis_review_cpu.slurm
set -euo pipefail
PROJECT_DIR="$(pwd)"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface" HF_HUB_CACHE="${PROJECT_DIR}/.cache/huggingface/hub"
export HF_HUB_OFFLINE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=""
CONDA_ENV_DIR="${PROJECT_DIR}/.conda_envs/fol"
export PATH="${CONDA_ENV_DIR}/bin:${PATH}" LD_LIBRARY_PATH="${CONDA_ENV_DIR}/lib:${LD_LIBRARY_PATH:-}"
"${CONDA_ENV_DIR}/bin/python" scripts/thesis_review_cpu.py
