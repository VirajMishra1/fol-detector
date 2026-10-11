#!/bin/bash
#SBATCH --job-name=fol-advisor-package
#SBATCH --account=open
#SBATCH --partition=basic
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=13:00:00
#SBATCH --output=results/slurm-advisor-package-%j.out
# CPU only. Submit afterany:PRIMARY_JOB; waits for independent replication/reviews.
set -euo pipefail
export PYTHONUNBUFFERED=1
.venv-oct11/bin/python scripts/finalize_advisor.py --hours 12
