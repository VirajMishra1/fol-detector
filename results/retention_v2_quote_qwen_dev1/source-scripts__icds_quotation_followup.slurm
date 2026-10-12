#!/bin/bash
#SBATCH --job-name=fol-quotation
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=01:00:00
#SBATCH --output=results/slurm-quotation-%j.out
set -euo pipefail
module load gcc/13.4.0 cuda/13.0.0
export CUDAHOSTCXX="$(command -v g++)"
export FLASHINFER_NVCC="$(command -v nvcc)"
export MAX_JOBS=8 VLLM_USE_FLASHINFER_SAMPLER=0 PYTHONUNBUFFERED=1
PROJECT_DIR="$(pwd)"
PY="${PROJECT_DIR}/.venv-oct11/bin/python"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export FLASHINFER_WORKSPACE_BASE="${PROJECT_DIR}/.cache/flashinfer-quotation-${SLURM_JOB_ID}"
export VLLM_CACHE_ROOT="${PROJECT_DIR}/.cache/vllm-quotation-${SLURM_JOB_ID}"
export XDG_CACHE_HOME="${PROJECT_DIR}/.cache/xdg-quotation-${SLURM_JOB_ID}"
umask 077
export TMPDIR="$(mktemp -d /tmp/fol-quote-${SLURM_JOB_ID}.XXXXXX)"
mkdir -p results "${FLASHINFER_WORKSPACE_BASE}" "${VLLM_CACHE_ROOT}" "${XDG_CACHE_HOME}"
: "${RUN_ID:?RUN_ID required}" "${PHASE:?PHASE required}" "${JUDGE_MODEL:?JUDGE_MODEL required}"
PORT="${QUOTATION_PORT:-$((20000 + SLURM_JOB_ID % 20000))}"
HOST="http://127.0.0.1:${PORT}"
args=(--run-id "${RUN_ID}" --phase "${PHASE}" --judge-model "${JUDGE_MODEL}" --llm-host "${HOST}" --workers 32)
if [[ -n "${EXTRACTIONS_FROM:-}" ]]; then args+=(--extractions-from "${EXTRACTIONS_FROM}"); fi
"${PY}" -m experiments.quotation_followup prepare "${args[@]}"
REVISION="$("${PY}" -c 'import sys; from experiments.retention_v2 import REVISIONS; print(REVISIONS[sys.argv[1]])' "${JUDGE_MODEL}")"
"${PY}" scripts/retention_runtime.py --run-id "${RUN_ID}"
VLLM_PID=""
cleanup() {
    if [[ -n "${VLLM_PID}" ]]; then kill "${VLLM_PID}" 2>/dev/null || true; wait "${VLLM_PID}" 2>/dev/null || true; fi
}
trap cleanup EXIT
"${PY}" -m vllm.entrypoints.openai.api_server \
    --model "${JUDGE_MODEL}" --revision "${REVISION}" --tokenizer-revision "${REVISION}" \
    --served-model-name "${JUDGE_MODEL}" --host 127.0.0.1 --port "${PORT}" \
    --max-model-len 8192 --max-num-seqs 32 --dtype auto --gpu-memory-utilization 0.90 --seed 0 \
    > "results/vllm-retention-v2-quotation-${SLURM_JOB_ID}.log" 2>&1 &
VLLM_PID=$!
ready=0
for i in $(seq 1 120); do
    if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then ready=1; break; fi
    if ! kill -0 "${VLLM_PID}" 2>/dev/null; then echo 'vLLM startup failed'; exit 1; fi
    sleep 10
done
if [[ "${ready}" != 1 ]]; then echo 'vLLM readiness timed out'; exit 1; fi
"${PY}" scripts/retention_preflight.py --host "${HOST}" --model "${JUDGE_MODEL}" --run-id "${RUN_ID}"
"${PY}" -m experiments.quotation_followup run "${args[@]}"
"${PY}" scripts/audit_quotation_followup.py --run-id "${RUN_ID}"
echo "Completed and audited ${RUN_ID}"
