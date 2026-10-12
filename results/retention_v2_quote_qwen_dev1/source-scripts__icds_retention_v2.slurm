#!/bin/bash
#SBATCH --job-name=fol-retention-v2
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH --output=results/slurm-retention-v2-%j.out
# Primary: sbatch scripts/icds_retention_v2.slurm
# Replication: sbatch --dependency=afterok:PRIMARY_JOB --export=ALL,RUN_ID=retention_v2_qwen14_greedy1_llama_judge,JUDGE_MODEL=meta-llama/Llama-3.1-8B-Instruct,EXTRACTIONS_FROM=retention_v2_qwen14_greedy1 scripts/icds_retention_v2.slurm
set -euo pipefail
# FlashInfer JIT needs a real CUDA compiler, not just PyTorch CUDA wheels.
module load gcc/13.4.0 cuda/13.0.0
export CUDAHOSTCXX="$(command -v g++)"
export FLASHINFER_NVCC="$(command -v nvcc)"
export MAX_JOBS=8
# Every study request is temperature zero; vLLM's greedy path already uses
# the native sampler. Disable only unused stochastic FlashInfer warmup.
export VLLM_USE_FLASHINFER_SAMPLER=0
PROJECT_DIR="$(pwd)"
PY="${PROJECT_DIR}/.venv-oct11/bin/python"
export PYTHONUNBUFFERED=1
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export FLASHINFER_WORKSPACE_BASE="${PROJECT_DIR}/.cache/flashinfer-retention-${SLURM_JOB_ID:-local}"
export VLLM_CACHE_ROOT="${PROJECT_DIR}/.cache/vllm-retention-${SLURM_JOB_ID:-local}"
export XDG_CACHE_HOME="${PROJECT_DIR}/.cache/xdg-retention-${SLURM_JOB_ID:-local}"
# ZeroMQ uses Unix-domain sockets: keep the physical path below 107 bytes.
umask 077
export TMPDIR="$(mktemp -d /tmp/fol-ret-${SLURM_JOB_ID:-local}.XXXXXX)"
mkdir -p results "${FLASHINFER_WORKSPACE_BASE}" "${VLLM_CACHE_ROOT}" "${XDG_CACHE_HOME}" "${TMPDIR}"
RUN_ID="${RUN_ID:-retention_v2_qwen14_greedy1}"
JUDGE_MODEL="${JUDGE_MODEL:-Qwen/Qwen2.5-14B-Instruct}"
PORT="${RETENTION_PORT:-8000}"
HOST="http://127.0.0.1:${PORT}"
args=(--run-id "${RUN_ID}" --judge-model "${JUDGE_MODEL}" --llm-host "${HOST}" --workers 32)
if [[ -n "${EXTRACTIONS_FROM:-}" ]]; then args+=(--extractions-from "${EXTRACTIONS_FROM}"); fi
if [[ -n "${SMOKE_LIMIT:-}" ]]; then args+=(--limit "${SMOKE_LIMIT}"); fi
"${PY}" -m experiments.retention_v2 prepare "${args[@]}"
REVISION="$("${PY}" -c 'import sys; from experiments.retention_v2 import REVISIONS; print(REVISIONS[sys.argv[1]])' "${JUDGE_MODEL}")"
# Runtime metadata precedes inference; never include tokens/environment values.
"${PY}" scripts/retention_runtime.py --run-id "${RUN_ID}"
VLLM_PID=""
cleanup() {
    if [[ -n "${VLLM_PID}" ]]; then
        kill "${VLLM_PID}" 2>/dev/null || true
        wait "${VLLM_PID}" 2>/dev/null || true
    fi
}
trap cleanup EXIT
"${PY}" -m vllm.entrypoints.openai.api_server \
    --model "${JUDGE_MODEL}" --revision "${REVISION}" --tokenizer-revision "${REVISION}" \
    --served-model-name "${JUDGE_MODEL}" --host 127.0.0.1 --port "${PORT}" \
    --max-model-len 8192 --max-num-seqs 32 --dtype auto --gpu-memory-utilization 0.90 \
    --seed 0 \
    > "results/vllm-retention-v2-${SLURM_JOB_ID:-local}.log" 2>&1 &
VLLM_PID=$!
ready=0
for i in $(seq 1 120); do
    if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then ready=1; break; fi
    if ! kill -0 "${VLLM_PID}" 2>/dev/null; then echo "vLLM startup failed; inspect server log"; exit 1; fi
    sleep 10
done
if [[ "${ready}" != 1 ]]; then echo "vLLM readiness timed out"; exit 1; fi
# Requires successful ordinary AND schema-constrained inference, not just /models.
"${PY}" scripts/retention_preflight.py --host "${HOST}" --model "${JUDGE_MODEL}" --run-id "${RUN_ID}"
"${PY}" -m experiments.retention_v2 run "${args[@]}"
"${PY}" scripts/audit_retention.py --run-id "${RUN_ID}"
echo "Completed and audited ${RUN_ID}"
