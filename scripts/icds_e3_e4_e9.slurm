#!/bin/bash
#SBATCH --job-name=fol-e3-e4-e9
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=results/slurm-e3-e4-e9-%j.out
#
# E3: HackAPrompt reword robustness
# E4: attack-family recall breakdown
# E9: cross-dataset generalization (deepset -> hackaprompt, hackaprompt -> deepset)
#
# Requires hackaprompt.jsonl — run setup.sh first and uncomment the hackaprompt line.
# Submit:  sbatch scripts/icds_e3_e4_e9.slurm

set -euo pipefail
mkdir -p results

MODEL="${MODEL:-Qwen/Qwen2.5-14B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"
# HackAPrompt is ~580k rows (vs. deepset's 546), and split()/e9 previously
# handed the whole ~40%/100% cut straight to the detectors with no cap.
# That both OOM-killed E3 (an embedding .fit() over ~350k train attacks)
# and would have made a deep2hack E9 run push ~232k examples through the
# LLM normalizer one HTTP request at a time — many hours past this job's
# time limit. Cap both directions to a size comparable to the other
# experiments' n_test (~220-300) via the new --max-train/--max-test flags.
MAX_TRAIN="${MAX_TRAIN:-3000}"
MAX_TEST="${MAX_TEST:-300}"

echo "=== E3 / E4 / E9 cluster run ==="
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

# Fetch hackaprompt if missing
if [ ! -f data/hackaprompt.jsonl ]; then
    echo "Fetching hackaprompt dataset ..."
    "$PY" -m fol_detector.fetch_data --dataset hackaprompt
fi

echo "starting vLLM ..."
"$PY" -m vllm.entrypoints.openai.api_server \
    --model "${MODEL}" --port "${PORT}" --max-model-len 4096 --dtype auto \
    --gpu-memory-utilization 0.90 \
    > "results/vllm-${SLURM_JOB_ID:-local}-e3e4e9.log" 2>&1 &
VLLM_PID=$!
trap "kill ${VLLM_PID} 2>/dev/null || true" EXIT

for i in $(seq 1 120); do
    if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then
        # See scripts/icds_e5.slurm for why this probes a real completion
        # instead of trusting /v1/models alone.
        PROBE=$(curl -sf -m 30 -X POST "${HOST}/v1/chat/completions" \
            -H "Content-Type: application/json" \
            -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}" 2>/dev/null)
        echo "${PROBE}" | grep -q '"choices"' && echo "vLLM ready (${i}0s)" && break
    fi
    sleep 10
    kill -0 ${VLLM_PID} 2>/dev/null || { echo "vLLM died"; exit 1; }
done

COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MODEL}"
SIZED="${COMMON} --max-train ${MAX_TRAIN} --max-test ${MAX_TEST}"

echo "=== E3 HackAPrompt reword robustness ==="
"$PY" -m experiments.run e3 --data data/hackaprompt.jsonl ${SIZED} || true

echo "=== E4 attack-family breakdown (deepset) ==="
"$PY" -m experiments.run e4 --data data/deepset.jsonl ${COMMON} || true

echo "=== E9 cross-dataset: train=deepset test=hackaprompt ==="
# e9 always writes results/e9_cross_dataset.{json,md} regardless of direction,
# so rename immediately or the second direction below overwrites it.
"$PY" -m experiments.run e9 \
    --train data/deepset.jsonl --test data/hackaprompt.jsonl ${SIZED} || true
mv results/e9_cross_dataset.json results/e9_deep2hack.json 2>/dev/null || true
mv results/e9_cross_dataset.md   results/e9_deep2hack.md   2>/dev/null || true

echo "=== E9 cross-dataset: train=hackaprompt test=deepset ==="
"$PY" -m experiments.run e9 \
    --train data/hackaprompt.jsonl --test data/deepset.jsonl ${SIZED} || true
mv results/e9_cross_dataset.json results/e9_hack2deep.json 2>/dev/null || true
mv results/e9_cross_dataset.md   results/e9_hack2deep.md   2>/dev/null || true

echo "=== done ==="
