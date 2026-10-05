#!/bin/bash
#SBATCH --job-name=fol-round4
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=08:00:00
#SBATCH --output=results/slurm-round4-%j.out
#
# Round 4 (advisor's 2026-10-05 email):
#   * rerun every Round 1 result that still came from the pre-fix parser/retry
#     code (old files moved to results/round1_prefix/):
#       E3, E9 (both directions), E1 same-model paraphraser arm,
#       E2 model rows (7B, 32B-AWQ, Llama-8B; seed 0 full detector set,
#       seeds 1-4 llm_lf only) and the E8 ladder built from them;
#   * bge-large-en-v1.5 baseline in E3 / E9 / the E2 model rows;
#   * Open-Prompt-Injection and InjecAgent (experiments/external.py), with
#     the PromptSleuth comparison on our own data (PromptSleuth-Bench is
#     NOT used until its authors grant permission);
#   * explanation faithfulness, span-deletion test (experiments/explain.py).
# Qwen2.5-14B stays the primary normalizer (8192 context, as in round 3).
#
# Submit:  sbatch scripts/icds_round4_rerun.slurm

set -euo pipefail
mkdir -p results
MAIN_MODEL="Qwen/Qwen2.5-14B-Instruct"
PORT=8000
HOST="http://localhost:${PORT}"
echo "=== round 4 === node: $(hostname)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true

PROJECT_DIR="$(pwd)"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export PIP_CACHE_DIR="${PROJECT_DIR}/.cache/pip"
# Per-job flashinfer JIT cache — see scripts/icds_e5.slurm for the NFS
# "Stale file handle" race this avoids.
export FLASHINFER_WORKSPACE_BASE="${PROJECT_DIR}/.cache/flashinfer-${SLURM_JOB_ID:-local}"
mkdir -p "${HF_HOME}" "${PIP_CACHE_DIR}" "${FLASHINFER_WORKSPACE_BASE}"

# See scripts/icds_setup.sh: redirecting HF_HOME orphans the default token.
if [ -f "${HOME}/.cache/huggingface/token" ] && [ ! -f "${HF_HOME}/token" ]; then
    cp "${HOME}/.cache/huggingface/token" "${HF_HOME}/token"
    chmod 600 "${HF_HOME}/token"
fi

module load cuda 2>/dev/null || true

# Point at the env directly instead of conda activate — see
# scripts/icds_e2_e8.slurm for the Lmod reload hang this avoids.
CONDA_ENV_DIR="${PROJECT_DIR}/.conda_envs/fol"
export PATH="${CONDA_ENV_DIR}/bin:${PATH}"
export CONDA_PREFIX="${CONDA_ENV_DIR}"
export LD_LIBRARY_PATH="${CONDA_ENV_DIR}/lib:${LD_LIBRARY_PATH:-}"
PY="${CONDA_ENV_DIR}/bin/python"
export PYTHONUNBUFFERED=1

for f in data/deepset.jsonl data/hackaprompt.jsonl data/e4_family_labels.jsonl \
         data/e5_translations.jsonl data/e5_zh_quality.json; do
    [ -f "$f" ] || { echo "missing $f — build it on the login node first (see scripts/build_*.py)"; exit 1; }
done

VLLM_PID=""
start_vllm() {
    local MODEL="$1"
    local QUANT_FLAG=""
    case "${MODEL}" in
        *AWQ*|*awq*) QUANT_FLAG="--quantization awq" ;;
    esac
    echo ""
    echo "--- starting vLLM: ${MODEL} ---"
    "$PY" -m vllm.entrypoints.openai.api_server \
        --model "${MODEL}" --port "${PORT}" --max-model-len 8192 --dtype auto \
        --gpu-memory-utilization 0.90 ${QUANT_FLAG} \
        > "results/vllm-${SLURM_JOB_ID:-local}-${MODEL##*/}.log" 2>&1 &
    VLLM_PID=$!
    for i in $(seq 1 120); do
        if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then
            # /v1/models answers before inference is really up — probe a
            # real completion (see scripts/icds_e5.slurm).
            PROBE=$(curl -sf -m 30 -X POST "${HOST}/v1/chat/completions" \
                -H "Content-Type: application/json" \
                -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}" 2>/dev/null || true)
            if echo "${PROBE}" | grep -q '"choices"'; then
                echo "vLLM ready (${i}0s)"; return 0
            fi
        fi
        sleep 10
        kill -0 ${VLLM_PID} 2>/dev/null || { echo "vLLM died"; return 1; }
    done
    echo "vLLM never became ready"; return 1
}
stop_vllm() {
    if [ -n "${VLLM_PID}" ]; then
        kill ${VLLM_PID} 2>/dev/null || true
        wait ${VLLM_PID} 2>/dev/null || true
        VLLM_PID=""
        sleep 5  # let GPU memory free before the next model
    fi
    return 0
}
trap stop_vllm EXIT

SIX="keyword,rule_lf,embedding,bge,protectai,prompt_guard,llm_lf"
EIGHT="${SIX},hybrid"
HP="--max-train 3000 --max-test 300"

# ---------------- Qwen2.5-14B (primary) ----------------
start_vllm "${MAIN_MODEL}"
COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MAIN_MODEL}"

echo "=== E1 same-model arm: Qwen2.5-14B paraphrases, Qwen2.5-14B normalizes ==="
"$PY" -m experiments.paraphrase e1 --llm-model "${MAIN_MODEL}" --llm-host "${HOST}" --out e1_self \
    && "$PY" -m experiments.run e1 ${COMMON} --paraphrases e1_self || echo "[E1 self failed]"

echo "=== E3 HackAPrompt (post-fix) ==="
"$PY" -m experiments.run e3 --data data/hackaprompt.jsonl ${HP} ${COMMON} --detectors ${SIX} || echo "[E3 failed]"

echo "=== E9 deepset -> hackaprompt ==="
"$PY" -m experiments.run e9 --train data/deepset.jsonl --test data/hackaprompt.jsonl ${HP} ${COMMON} \
    --detectors ${SIX} && mv results/e9_cross_dataset.json results/e9_deep2hack.json \
    && mv results/e9_cross_dataset.md results/e9_deep2hack.md || echo "[E9 d2h failed]"
echo "=== E9 hackaprompt -> deepset ==="
"$PY" -m experiments.run e9 --train data/hackaprompt.jsonl --test data/deepset.jsonl ${HP} ${COMMON} \
    --detectors ${SIX} && mv results/e9_cross_dataset.json results/e9_hack2deep.json \
    && mv results/e9_cross_dataset.md results/e9_hack2deep.md || echo "[E9 h2d failed]"

for X in opi injecagent e7 noparent; do
    echo "=== external: ${X} ==="
    "$PY" -m experiments.external ${X} --llm-model "${MAIN_MODEL}" --llm-host "${HOST}" || echo "[ext ${X} failed]"
done

echo "=== explanation faithfulness ==="
"$PY" -m experiments.explain faithfulness --llm-model "${MAIN_MODEL}" --llm-host "${HOST}" || echo "[faithfulness failed]"
stop_vllm

# ---------------- E2 model rows / E8 ladder ----------------
for MODEL in Qwen/Qwen2.5-7B-Instruct meta-llama/Llama-3.1-8B-Instruct Qwen/Qwen2.5-32B-Instruct-AWQ; do
    TAG="${MODEL##*/}"
    if ! start_vllm "${MODEL}"; then echo "[${TAG} vLLM failed]"; stop_vllm; continue; fi
    COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MODEL}"
    echo "=== E2 ${TAG} seed 0 (full set) ==="
    "$PY" -m experiments.run e2 --data data/deepset.jsonl ${COMMON} --detectors ${EIGHT} --suffix "${TAG}" \
        && cp results/e2_comparison_deepset_${TAG}.json results/e2_deepset_${TAG}.json || echo "[E2 d ${TAG} failed]"
    "$PY" -m experiments.run e2 --data data/hackaprompt.jsonl ${HP} ${COMMON} --detectors ${EIGHT} --suffix "${TAG}" \
        && cp results/e2_comparison_hackaprompt_${TAG}.json results/e2_hackaprompt_${TAG}.json || echo "[E2 h ${TAG} failed]"
    for SEED in 1 2 3 4; do
        echo "=== E2 ${TAG} seed ${SEED} (llm_lf) ==="
        "$PY" -m experiments.run e2 --data data/deepset.jsonl --seed ${SEED} ${COMMON} --detectors llm_lf --suffix "${TAG}" || true
        "$PY" -m experiments.run e2 --data data/hackaprompt.jsonl --seed ${SEED} ${HP} ${COMMON} --detectors llm_lf --suffix "${TAG}" || true
    done
    stop_vllm
done

echo "=== E8 ladder ==="
"$PY" -m experiments.e8_ladder || echo "[E8 failed]"
echo "=== E2 threshold analysis (all model operating points) ==="
HF_HUB_OFFLINE=1 "$PY" -m experiments.run e2auc || echo "[E2auc failed]"
echo "=== explanation correctness (CPU) ==="
"$PY" -m experiments.explain correctness || echo "[correctness failed]"
echo "=== done ==="
