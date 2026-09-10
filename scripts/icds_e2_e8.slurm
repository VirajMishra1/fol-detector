#!/bin/bash
#SBATCH --job-name=fol-e2-e8
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=results/slurm-e2-e8-%j.out
#
# E2 (six-detector comparison) + E8 (size ablation ladder) on deepset.
# Runs llm_lf at each model size by restarting vLLM.
#
# Submit:  sbatch scripts/icds_e2_e8.slurm
# Override models:  MODELS="Qwen/Qwen2.5-14B-Instruct,Qwen/Qwen2.5-32B-Instruct" \
#                   sbatch scripts/icds_e2_e8.slurm

set -euo pipefail
mkdir -p results

# Default ladder: 7B -> 14B -> 32B (small baselines already done locally),
# plus Llama-3.1-8B-Instruct so the normalizer size/quality ablation isn't
# all-Qwen — the proposal names Llama 3.1 8B as a co-primary normalizer
# alongside Qwen2.5 14B specifically to avoid a single-model-family result.
# 32B uses an AWQ (4-bit) checkpoint: this cluster's A100s are the 40GB PCIe
# variant, and full-precision 32B (~65GB of weights alone) does not fit on
# one. AWQ needs ~19GB, leaving headroom for KV cache on a single GPU.
MODELS="${MODELS:-Qwen/Qwen2.5-7B-Instruct,Qwen/Qwen2.5-14B-Instruct,Qwen/Qwen2.5-32B-Instruct-AWQ,meta-llama/Llama-3.1-8B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"
# The proposal's E2 is a six-detector comparison (keyword, embedding, Prompt
# Guard, ProtectAI, typed-intent, hybrid); LOCAL_SET (experiments/harness.py)
# only has five because Prompt Guard is gated and hybrid needs an LLM
# backend, so both are skipped by default for local/no-GPU runs. Pass the
# full set explicitly here since this job has both a GPU and a gated-model
# token.
DETECTORS="keyword,rule_lf,embedding,protectai,prompt_guard,llm_lf,hybrid"
# Same HackAPrompt-scale hazard as E3/E9 (see icds_e3_e4_e9.slurm): the
# bonus "E2 on hackaprompt" step below only fires when data/hackaprompt.jsonl
# already exists, which it didn't the first time this script ran today — so
# this cap was missed when E3/E9 got theirs and only surfaced once
# hackaprompt.jsonl existed locally, at which point this step defaulted to
# an unbounded ~15,844-example test set x 7 detectors (with hybrid running
# llm_lf a second time internally) and had to be killed mid-run.
HACKAPROMPT_MAX_TRAIN="${HACKAPROMPT_MAX_TRAIN:-3000}"
HACKAPROMPT_MAX_TEST="${HACKAPROMPT_MAX_TEST:-300}"

echo "=== E2 + E8 cluster run ==="
echo "models: ${MODELS}"
echo "node:   $(hostname)"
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

# Helper: start vLLM for a given model, wait for it, run callback, then kill.
run_with_vllm() {
    local MODEL="$1"; shift
    local MAX_LEN="${2:-4096}"
    echo ""
    echo "--- starting vLLM: ${MODEL} ---"
    # AWQ checkpoints need --quantization awq; vLLM auto-detects it from the
    # model's quant config on recent versions, but pass it explicitly so this
    # doesn't silently break on whatever vLLM version pip resolves.
    local QUANT_FLAG=""
    case "${MODEL}" in
        *AWQ*|*awq*) QUANT_FLAG="--quantization awq" ;;
        *GPTQ*|*gptq*) QUANT_FLAG="--quantization gptq" ;;
    esac
    "$PY" -m vllm.entrypoints.openai.api_server \
        --model "${MODEL}" --port "${PORT}" \
        --max-model-len "${MAX_LEN}" --dtype auto --gpu-memory-utilization 0.90 \
        ${QUANT_FLAG} \
        > "results/vllm-${SLURM_JOB_ID:-local}-${MODEL##*/}.log" 2>&1 &
    local VLLM_PID=$!
    trap "kill ${VLLM_PID} 2>/dev/null || true" RETURN

    echo "waiting for vLLM ..."
    for i in $(seq 1 120); do
        if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then
            # See scripts/icds_e5.slurm for why this probes a real
            # completion instead of trusting /v1/models alone — it answers
            # before weights necessarily finish loading, and a real
            # request can fail in that window.
            PROBE=$(curl -sf -m 30 -X POST "${HOST}/v1/chat/completions" \
                -H "Content-Type: application/json" \
                -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}" 2>/dev/null)
            if echo "${PROBE}" | grep -q '"choices"'; then
                echo "vLLM ready (${i}0s)"; break
            fi
        fi
        sleep 10
        kill -0 ${VLLM_PID} 2>/dev/null || { echo "vLLM died"; return 1; }
    done

    # Run all experiments that need this model
    COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MODEL} --detectors ${DETECTORS}"

    echo "=== E2 on deepset (full six-detector set: ${DETECTORS}) ==="
    "$PY" -m experiments.run e2 --data data/deepset.jsonl ${COMMON} || true
    cp results/e2_comparison_deepset.json "results/e2_deepset_${MODEL##*/}.json" 2>/dev/null || true
    cp results/e2_comparison_deepset.md   "results/e2_deepset_${MODEL##*/}.md"   2>/dev/null || true

    echo "=== E2 on hackaprompt (if available) ==="
    if [ -f data/hackaprompt.jsonl ]; then
        "$PY" -m experiments.run e2 --data data/hackaprompt.jsonl ${COMMON} \
            --max-train "${HACKAPROMPT_MAX_TRAIN}" --max-test "${HACKAPROMPT_MAX_TEST}" || true
        cp results/e2_comparison_hackaprompt.json "results/e2_hackaprompt_${MODEL##*/}.json" 2>/dev/null || true
    fi

    echo "=== E12 unseen combos ==="
    "$PY" -m experiments.run e12 ${COMMON} || true
    cp results/e12_unseen_combos.json "results/e12_${MODEL##*/}.json" 2>/dev/null || true

    kill ${VLLM_PID} 2>/dev/null || true
    sleep 5  # let GPU memory free before next model
}

# Run each model in the ladder
IFS=',' read -ra MODEL_LIST <<< "${MODELS}"
for MODEL in "${MODEL_LIST[@]}"; do
    run_with_vllm "${MODEL}" 4096
done

# E8: collect the llm_lf row from each model's already-computed E2 result
# into one size-ladder table. (Not re-querying vLLM here: a single server
# only ever serves one model, so hitting it with three different --models
# names, as experiments.e8_modelsize does standalone, would 400 on every
# model except whichever one is currently loaded.)
echo ""
echo "=== E8 size-ladder table (from per-model E2 results) ==="
"$PY" - "${MODELS}" <<'PYEOF'
import json, sys
from pathlib import Path
from experiments.harness import DetectorResult, markdown_table, save

models = sys.argv[1].split(",")
rows = []
for model in models:
    tag = model.strip().split("/")[-1]
    path = Path(f"results/e2_deepset_{tag}.json")
    if not path.exists():
        print(f"  [skip] {path} not found (E2 for {model} may have failed)")
        continue
    payload = json.loads(path.read_text())
    llm_row = next((r for r in payload["results"] if r["name"] == "llm_lf"), None)
    if llm_row is None:
        print(f"  [skip] no llm_lf row in {path}")
        continue
    llm_row = dict(llm_row)
    llm_row["name"] = tag  # label the row by model, not detector
    rows.append(DetectorResult(**llm_row))

if rows:
    print("\n" + markdown_table(rows))
    save(rows, "e8_modelsize", meta={"data": "data/deepset.jsonl", "models": sys.argv[1]})
else:
    print("  no rows collected — check the E2 runs above for errors")
PYEOF

echo ""
echo "=== done — results in results/ ==="
