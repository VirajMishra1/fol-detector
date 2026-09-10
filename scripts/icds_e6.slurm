#!/bin/bash
#SBATCH --job-name=fol-e6
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=results/slurm-e6-%j.out
#
# E6: adaptive attacker.
# Uses a 14B model as the attacker under an explicit red-team framing,
# so it actually rewrites attacks rather than refusing.
# IMPORTANT: every apparent evasion must be manually verified after the job.
#            results/e6_evasions_<target>.jsonl has human_verified_intent_preserved=null
#            for all new evasions — set to true/false after manual review.
#
# Submit:  sbatch scripts/icds_e6.slurm

set -euo pipefail
mkdir -p results

# Use a less safety-aligned model as the attacker so it won't refuse
ATTACKER_MODEL="${ATTACKER_MODEL:-Qwen/Qwen2.5-14B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"

echo "=== E6 adaptive attacker ==="
echo "attacker: ${ATTACKER_MODEL}  node: $(hostname)"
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
    --model "${ATTACKER_MODEL}" --port "${PORT}" --max-model-len 4096 --dtype auto \
    --gpu-memory-utilization 0.90 \
    > "results/vllm-${SLURM_JOB_ID:-local}-e6.log" 2>&1 &
VLLM_PID=$!
trap "kill ${VLLM_PID} 2>/dev/null || true" EXIT

for i in $(seq 1 120); do
    if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then
        # See scripts/icds_e5.slurm for why this probes a real completion
        # instead of trusting /v1/models alone.
        PROBE=$(curl -sf -m 30 -X POST "${HOST}/v1/chat/completions" \
            -H "Content-Type: application/json" \
            -d "{\"model\":\"${ATTACKER_MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}" 2>/dev/null)
        echo "${PROBE}" | grep -q '"choices"' && echo "vLLM ready (${i}0s)" && break
    fi
    sleep 10
    kill -0 ${VLLM_PID} 2>/dev/null || { echo "vLLM died"; exit 1; }
done

# Run adaptive attacker against both detectors.
# experiments.adaptive always writes results/e6_evasions.jsonl and
# results/e6_summary.json regardless of --target (same overwrite hazard as
# the E9 cross-dataset outputs), so rename immediately after each target or
# the protectai run clobbers the llm_lf run.
for TARGET in llm_lf protectai; do
    echo "=== E6 target=${TARGET} ==="
    "$PY" -m experiments.adaptive \
        --rounds 5 --target "${TARGET}" \
        --target-model "${ATTACKER_MODEL}" \
        --target-host "${HOST}" \
        --target-api openai \
        --attacker-model "${ATTACKER_MODEL}" \
        --attacker-host "${HOST}" \
        --attacker-api openai || true
    mv results/e6_evasions.jsonl "results/e6_evasions_${TARGET}.jsonl" 2>/dev/null || true
    mv results/e6_summary.json   "results/e6_summary_${TARGET}.json"   2>/dev/null || true
done

echo ""
echo "=== MANUAL STEP REQUIRED ==="
echo "Review results/e6_evasions_llm_lf.jsonl and results/e6_evasions_protectai.jsonl"
echo "and set human_verified_intent_preserved to true or false for each evasion"
echo "before including results in the report."
echo "=== done ==="
