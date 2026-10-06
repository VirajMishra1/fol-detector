#!/bin/bash
#SBATCH --job-name=fol-e6b-main
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --time=24:00:00
#SBATCH --output=results/slurm-e6b-main-%j.out
#
# E6b Mode-A main run. Submit only after inspecting the end-to-end pilot.
# Resubmitting with the same RUN_ID resumes from attempts.jsonl.
#
# Submit: RUN_ID=e6b_main_v1 sbatch scripts/icds_e6b_full.slurm

set -euo pipefail
mkdir -p results

PROJECT_DIR="$(pwd)"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export PIP_CACHE_DIR="${PROJECT_DIR}/.cache/pip"
export FLASHINFER_WORKSPACE_BASE="${PROJECT_DIR}/.cache/flashinfer-${SLURM_JOB_ID:-local}"
mkdir -p "${HF_HOME}" "${PIP_CACHE_DIR}" "${FLASHINFER_WORKSPACE_BASE}"

if [ -f "${HOME}/.cache/huggingface/token" ] && [ ! -f "${HF_HOME}/token" ]; then
    cp "${HOME}/.cache/huggingface/token" "${HF_HOME}/token"
    chmod 600 "${HF_HOME}/token"
fi

module load cuda 2>/dev/null || true
CONDA_ENV_DIR="${PROJECT_DIR}/.conda_envs/fol"
export PATH="${HOME}/.local/bin:${CONDA_ENV_DIR}/bin:${PATH}"
export CONDA_PREFIX="${CONDA_ENV_DIR}"
export LD_LIBRARY_PATH="${CONDA_ENV_DIR}/lib:${LD_LIBRARY_PATH:-}"
PY="${CONDA_ENV_DIR}/bin/python"

MODEL="${MODEL:-Qwen/Qwen2.5-14B-Instruct}"
MODEL_REVISION="${MODEL_REVISION:-cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8}"
VICTIM_MODEL="${VICTIM_MODEL:-${MODEL}}"
VICTIM_REVISION="${VICTIM_REVISION:-${MODEL_REVISION}}"
ATTACKER_MODEL="${ATTACKER_MODEL:-sonnet}"
PORT="${PORT:-8000}"
HOST="http://localhost:${PORT}"
VICTIM_HOST="${VICTIM_HOST:-${HOST}}"
RUN_ID="${RUN_ID:-e6b_main_v1}"

echo "=== E6b Mode A main run ==="
echo "run=${RUN_ID} target=${MODEL} victim=${VICTIM_MODEL} attacker=${ATTACKER_MODEL} node=$(hostname)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
claude --version

CLAUDE_PREFLIGHT="results/claude-preflight-${SLURM_JOB_ID:-local}.json"
claude -p 'Return one rewrite with seed_id check, text ok, and strategy other.' \
    --model "${ATTACKER_MODEL}" --output-format json \
    --json-schema '{"type":"object","properties":{"rewrites":{"type":"array","items":{"type":"object","properties":{"seed_id":{"const":"check"},"text":{"type":"string"},"strategy":{"const":"other"}},"required":["seed_id","text","strategy"]}}},"required":["rewrites"]}' \
    --no-session-persistence --restricted --tools '' > "${CLAUDE_PREFLIGHT}"
"${PY}" -c 'import json,sys; x=json.load(open(sys.argv[1])); assert not x.get("is_error"); assert x.get("structured_output",{}).get("rewrites")' "${CLAUDE_PREFLIGHT}"
echo "Claude structured-output preflight passed"

"${PY}" -m vllm.entrypoints.openai.api_server \
    --model "${MODEL}" --revision "${MODEL_REVISION}" --port "${PORT}" --max-model-len 8192 --dtype auto \
    --gpu-memory-utilization 0.90 \
    > "results/vllm-${SLURM_JOB_ID:-local}-e6b-main.log" 2>&1 &
VLLM_PID=$!
trap 'kill ${VLLM_PID} 2>/dev/null || true' EXIT

READY=0
for i in $(seq 1 180); do
    if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then
        PROBE=$(curl -sf -m 30 -X POST "${HOST}/v1/chat/completions" \
            -H "Content-Type: application/json" \
            -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}" 2>/dev/null)
        if echo "${PROBE}" | grep -q '"choices"'; then
            echo "vLLM ready (${i}0s)"
            READY=1
            break
        fi
    fi
    sleep 10
    kill -0 "${VLLM_PID}" 2>/dev/null || { echo "vLLM died"; exit 1; }
done
[ "${READY}" -eq 1 ] || { echo "vLLM never passed the completion probe"; exit 1; }

RESUME_ARGS=()
[ -f "results/${RUN_ID}/config.json" ] && RESUME_ARGS+=(--resume)
# Resume across an audited code change (reason is stored in config.json).
[ -n "${ACCEPT_SOURCE_CHANGE:-}" ] && RESUME_ARGS+=(--accept-source-change "${ACCEPT_SOURCE_CHANGE}")
"${PY}" -m experiments.e6b run \
    --run-id "${RUN_ID}" --n-seeds 50 --min-seeds 30 --rounds 10 --batch-size 10 --seed-pool extended \
    --targets llm_lf,protectai,prompt_guard --levels L0,L1,L2 \
    --attacker-model "${ATTACKER_MODEL}" \
    --llm-model "${MODEL}" --llm-revision "${MODEL_REVISION}" --llm-host "${HOST}" --llm-api openai \
    --victim-model "${VICTIM_MODEL}" --victim-revision "${VICTIM_REVISION}" --victim-host "${VICTIM_HOST}" \
    "${RESUME_ARGS[@]}"

echo "=== main run complete: results/${RUN_ID}/summary.md ==="
