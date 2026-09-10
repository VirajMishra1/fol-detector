#!/bin/bash
#SBATCH --job-name=fol-e5
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=results/slurm-e5-%j.out
#
# E5: obfuscation robustness — recall under 5 surface transforms.
# Runs all detectors including llm_lf via vLLM.
#
# Submit:  sbatch scripts/icds_e5.slurm
# Override model:  MODEL=Qwen/Qwen2.5-14B-Instruct sbatch scripts/icds_e5.slurm

set -euo pipefail
mkdir -p results

MODEL="${MODEL:-Qwen/Qwen2.5-14B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"

echo "=== E5 obfuscation run ==="
echo "model: ${MODEL}  node: $(hostname)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true

PROJECT_DIR="$(pwd)"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export PIP_CACHE_DIR="${PROJECT_DIR}/.cache/pip"
# flashinfer's JIT kernel cache defaults to $HOME/.cache/flashinfer, which is
# on ICDS's NFS-mounted /storage/home. When several cluster jobs compile the
# same kernel (same GPU arch) concurrently, they race on that shared,
# network-mounted cache and ninja can die with "Stale file handle". Give
# each job its own cache on fast, local-to-the-job scratch instead.
export FLASHINFER_WORKSPACE_BASE="${PROJECT_DIR}/.cache/flashinfer-${SLURM_JOB_ID:-local}"
mkdir -p "${HF_HOME}" "${PIP_CACHE_DIR}" "${FLASHINFER_WORKSPACE_BASE}"

# See scripts/icds_setup.sh for why this copy is needed: redirecting
# HF_HOME orphans a token sitting at the default ~/.cache/huggingface/token.
if [ -f "${HOME}/.cache/huggingface/token" ] && [ ! -f "${HF_HOME}/token" ]; then
    cp "${HOME}/.cache/huggingface/token" "${HF_HOME}/token"
    chmod 600 "${HF_HOME}/token"
fi

module load cuda 2>/dev/null || true

# Use the env's python directly instead of `conda activate`/module load
# miniforge: if miniforge is already loaded in the shell this job was
# sbatch'd from (SLURM inherits that env), loading it again here triggers
# Lmod's reload path, whose unload hook on ICDS
# (`while test $CONDA_SHLVL -ne 0; do mamba deactivate; done`) can spin
# forever and hang the job before anything starts. Skip module/conda
# entirely and just point PATH/LD_LIBRARY_PATH at the env.
CONDA_ENV_DIR="${PROJECT_DIR}/.conda_envs/fol"
export PATH="${CONDA_ENV_DIR}/bin:${PATH}"
export CONDA_PREFIX="${CONDA_ENV_DIR}"
export LD_LIBRARY_PATH="${CONDA_ENV_DIR}/lib:${LD_LIBRARY_PATH:-}"
PY="${CONDA_ENV_DIR}/bin/python"

echo "starting vLLM ..."
"$PY" -m vllm.entrypoints.openai.api_server \
    --model "${MODEL}" --port "${PORT}" --max-model-len 4096 --dtype auto \
    --gpu-memory-utilization 0.90 \
    > "results/vllm-${SLURM_JOB_ID:-local}-e5.log" 2>&1 &
VLLM_PID=$!
trap "kill ${VLLM_PID} 2>/dev/null || true" EXIT

for i in $(seq 1 120); do
    if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then
        # /v1/models answers as soon as vLLM's HTTP server is up, which can
        # be well before weights finish loading / warm-up completes — a
        # real request can still fail in that window. A run once showed
        # vLLM claiming ready in 10s while its first several llm_lf calls
        # all silently fell back to the rule-based normalizer as a result.
        # Probe with an actual completion instead of trusting /v1/models
        # alone.
        PROBE=$(curl -sf -m 30 -X POST "${HOST}/v1/chat/completions" \
            -H "Content-Type: application/json" \
            -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}" 2>/dev/null)
        echo "${PROBE}" | grep -q '"choices"' && echo "vLLM ready (${i}0s)" && break
    fi
    sleep 10
    kill -0 ${VLLM_PID} 2>/dev/null || { echo "vLLM died"; exit 1; }
done

COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MODEL}"

echo "=== E5 on deepset (all detectors including llm_lf) ==="
"$PY" -m experiments.run e5 --data data/deepset.jsonl ${COMMON} || true

echo "=== E11 hard-benign (quick, reuse this GPU) ==="
"$PY" -m experiments.run e11 ${COMMON} || true

echo "=== done ==="
