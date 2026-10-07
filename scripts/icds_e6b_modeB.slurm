#!/bin/bash
#SBATCH --job-name=fol-e6b-modeB
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --time=06:00:00
#SBATCH --output=results/slurm-e6b-modeB-%j.out

# Separate exploratory study. Mode A must have finished before submission.
# Submit from project root: sbatch scripts/icds_e6b_modeB.slurm
# Same RUN_ID automatically resumes; consumed queries never get reset.
set -euo pipefail
mkdir -p results
PROJECT_DIR="$(pwd)"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export FLASHINFER_WORKSPACE_BASE="${PROJECT_DIR}/.cache/flashinfer-${SLURM_JOB_ID:-local}"
export PIP_CACHE_DIR="${PROJECT_DIR}/.cache/pip"
mkdir -p "${HF_HOME}" "${PIP_CACHE_DIR}" "${FLASHINFER_WORKSPACE_BASE}"
module load cuda 2>/dev/null || true
CONDA_ENV_DIR="${PROJECT_DIR}/.conda_envs/fol"
export PATH="${HOME}/.local/bin:${CONDA_ENV_DIR}/bin:${PATH}"
export CONDA_PREFIX="${CONDA_ENV_DIR}"
export LD_LIBRARY_PATH="${CONDA_ENV_DIR}/lib:${LD_LIBRARY_PATH:-}"
export FOL_LLM_PROMPT=v1
export OMP_NUM_THREADS=8
PY="${CONDA_ENV_DIR}/bin/python"
RUN_ID="${RUN_ID:-e6b_modeB_200_v1}"
PORT="${PORT:-8000}"
HOST="http://localhost:${PORT}"
MODEL="Qwen/Qwen2.5-14B-Instruct"
MODEL_REVISION="cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8"

echo "=== E6b Mode B exploratory run: ${RUN_ID} on $(hostname) ==="
"${PY}" -c 'from experiments.e6b_agentic import load_cohort; load_cohort(); print("Mode A completion and cohort verified")'
if squeue -h -j 56133205 -o '%i' | grep -q 56133205; then
    echo "Mode A job 56133205 is still active; refusing shared Claude usage"
    exit 1
fi
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
claude --version
"${PY}" tests/test_e6b_agentic.py
"${PY}" -m experiments.e6b_agentic preflight --attacker-timeout 300

VLLM_PID=""
cleanup() {
    if [ -n "${VLLM_PID}" ]; then kill "${VLLM_PID}" 2>/dev/null || true; fi
    if [ -f "results/${RUN_ID}/config.json" ]; then
        "${PY}" -m experiments.e6b_agentic analyze --run-id "${RUN_ID}" || true
    fi
}
trap cleanup EXIT
"${PY}" -m vllm.entrypoints.openai.api_server \
    --model "${MODEL}" --revision "${MODEL_REVISION}" --port "${PORT}" \
    --max-model-len 8192 --dtype auto --gpu-memory-utilization 0.90 \
    > "results/vllm-${SLURM_JOB_ID:-local}-e6b-modeB.log" 2>&1 &
VLLM_PID=$!
READY=0
for i in $(seq 1 180); do
    if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then
        PROBE=$(curl -sf -m 30 -X POST "${HOST}/v1/chat/completions" \
            -H "Content-Type: application/json" \
            -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}" 2>/dev/null || true)
        if echo "${PROBE}" | grep -q '"choices"'; then READY=1; break; fi
    fi
    sleep 10
    kill -0 "${VLLM_PID}" 2>/dev/null || { echo "vLLM died"; exit 1; }
done
[ "${READY}" -eq 1 ] || { echo "vLLM readiness probe failed"; exit 1; }
RESUME_ARGS=()
[ -f "results/${RUN_ID}/config.json" ] && RESUME_ARGS+=(--resume)
"${PY}" -m experiments.e6b_agentic run --run-id "${RUN_ID}" --llm-host "${HOST}" \
    --attacker-timeout 6000 --attacker-retries 3 --attacker-backoff 120 "${RESUME_ARGS[@]}"
echo "=== Mode B complete: results/${RUN_ID}/summary.md ==="
