#!/bin/bash
#SBATCH --job-name=fol-permission-formatfix
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=00:30:00
#SBATCH --output=results/slurm-permission-formatfix-%j.out

set -euo pipefail
PROJECT_DIR="$(pwd)"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export HF_HUB_OFFLINE=1
export TOKENIZERS_PARALLELISM=false
export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=4
export FLASHINFER_WORKSPACE_BASE="${PROJECT_DIR}/.cache/flashinfer-${SLURM_JOB_ID}"
mkdir -p "${FLASHINFER_WORKSPACE_BASE}"
module load cuda 2>/dev/null || true
CONDA_ENV_DIR="${PROJECT_DIR}/.conda_envs/fol"
export PATH="${CONDA_ENV_DIR}/bin:${PATH}"
export LD_LIBRARY_PATH="${CONDA_ENV_DIR}/lib:${LD_LIBRARY_PATH:-}"
PY="${CONDA_ENV_DIR}/bin/python"
HOST="http://localhost:8000"
"$PY" -m vllm.entrypoints.openai.api_server \
    --model Qwen/Qwen2.5-14B-Instruct --revision cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8 \
    --served-model-name Qwen/Qwen2.5-14B-Instruct \
    --port 8000 --max-model-len 8192 --dtype auto --gpu-memory-utilization 0.88 \
    --max-num-seqs 8 --max-num-batched-tokens 2048 \
    > "results/vllm-${SLURM_JOB_ID}-permission-formatfix.log" 2>&1 &
VLLM_PID=$!
stop_server() { kill "$VLLM_PID" 2>/dev/null || true; wait "$VLLM_PID" 2>/dev/null || true; }
trap stop_server EXIT
READY=0
for i in $(seq 1 90); do
    if curl -sf -m 15 -X POST "${HOST}/v1/chat/completions" \
        -H 'Content-Type: application/json' \
        -d '{"model":"Qwen/Qwen2.5-14B-Instruct","messages":[{"role":"user","content":"hi"}],"max_tokens":1}' \
        > "results/permission-formatfix-readiness-${SLURM_JOB_ID}.json"; then READY=1; break; fi
    kill -0 "$VLLM_PID" 2>/dev/null || { echo 'vLLM exited during startup'; exit 1; }
    sleep 10
done
if [ "$READY" != 1 ]; then echo 'vLLM did not become ready'; exit 1; fi
"$PY" -m experiments.permission_binding_format_recovery --llm-host "$HOST"
"$PY" scripts/audit_permission_adaptive.py --output results/permission_binding_adaptive1_formatfix
