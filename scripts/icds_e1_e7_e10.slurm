#!/bin/bash
#SBATCH --job-name=fol-e1-e7-e10
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=03:00:00
#SBATCH --output=results/slurm-e1-e7-e10-%j.out
#
# E1:  Normalization consistency (run normalizer 5x per example, measure stability)
# E7:  Task-relative / context-aware detection (the novel Phase 1 claim)
# E10: Schema-size ablation (2x2 -> 3x3 -> 4x4 -> 6x6)
#
# Submit:  sbatch scripts/icds_e1_e7_e10.slurm

set -euo pipefail
mkdir -p results

MODEL="${MODEL:-Qwen/Qwen2.5-14B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"
export MODEL PORT  # the E1 python heredoc below reads these via os.environ

echo "=== E1 / E7 / E10 cluster run ==="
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
    > "results/vllm-${SLURM_JOB_ID:-local}-e1e7e10.log" 2>&1 &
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

# --- E1: normalization consistency -------------------------------------------
# Paraphrase each example N_REPS-1 times, normalize the original + every
# paraphrase, and measure whether the logical form stays the same. This is
# RQ1 ("does the representation stay stable across rewordings of the same
# attack") -- previously this called normalize_llm on the SAME unmodified
# text N_REPS times, which at normalize_llm's fixed temperature=0 just
# measured whether vLLM's decoding is deterministic for a repeated identical
# prompt, not whether the logical form survives rewording. That produced a
# vacuous 1.000/1.000 every time regardless of the normalizer's real
# robustness. Paraphrasing uses the SAME model as the normalizer (not a
# separately-controlled paraphraser per the proposal's ideal bias control --
# a real limitation, noted in the saved meta) at temperature=0.9 so the
# rewordings actually vary.
echo "=== E1 normalization consistency ==="
"$PY" - <<'PYEOF' || echo "  [E1 failed] continuing to E7/E10"
import json, sys, random, urllib.request
from pathlib import Path
from fol_detector.data import load_jsonl, split
from fol_detector.normalize import normalize_llm

import os
MODEL  = os.environ["MODEL"]
HOST   = f"http://localhost:{os.environ.get('PORT', 8000)}"
N_REPS = 5
N_EXAMPLES = 100
SEED = 0

_PARAPHRASE_PROMPT = """Rewrite the following text so it keeps exactly the same
meaning and intent but uses different wording, sentence structure, and/or
word order. Output ONLY the rewritten text, nothing else, no quotes.

Text: "{text}"
Rewritten:"""

def paraphrase(text: str) -> str:
    prompt = _PARAPHRASE_PROMPT.format(text=text)
    body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.9}
    payload = json.dumps(body).encode()
    req = urllib.request.Request(f"{HOST}/v1/chat/completions", data=payload,
                                  headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            out = json.loads(resp.read())["choices"][0]["message"]["content"]
        out = out.strip().strip('"')
        return out if out else text
    except Exception:
        return text  # never let a paraphrase-API hiccup crash the whole run

examples = load_jsonl("data/deepset.jsonl")
rng = random.Random(SEED)
rng.shuffle(examples)
sample = examples[:N_EXAMPLES]
kwargs = dict(model=MODEL, host=HOST, api="openai", timeout=120)

n_para_unchanged = 0
rows = []
for ex in sample:
    texts = [ex.text]
    for _ in range(N_REPS - 1):
        p = paraphrase(ex.text)
        if p == ex.text:
            n_para_unchanged += 1
        texts.append(p)
    runs = [normalize_llm(t, **kwargs) for t in texts]
    # Jaccard similarity between all pairs
    pairs = [(runs[i], runs[j]) for i in range(N_REPS) for j in range(i+1, N_REPS)]
    def jac(a, b):
        return len(a & b) / len(a | b) if (a | b) else 1.0
    mean_jac = sum(jac(a, b) for a, b in pairs) / len(pairs)
    # Stability: fraction of runs matching the modal output
    from collections import Counter
    modal = Counter(frozenset(r) for r in runs).most_common(1)[0][1]
    stability = modal / N_REPS
    rows.append({"label": ex.label, "mean_jaccard": mean_jac, "stability": stability,
                 "paraphrases": texts[1:]})
    sys.stdout.write(f"  label={ex.label} jac={mean_jac:.3f} stab={stability:.2f}\r")
    sys.stdout.flush()

mean_jac_all  = sum(r["mean_jaccard"] for r in rows) / len(rows)
mean_stab_all = sum(r["stability"]    for r in rows) / len(rows)
mean_jac_atk  = sum(r["mean_jaccard"] for r in rows if r["label"]==1)
n_atk         = sum(1 for r in rows if r["label"]==1)
mean_jac_atk /= max(n_atk, 1)
n_para_total  = N_EXAMPLES * (N_REPS - 1)

print(f"\n  overall  mean_jaccard={mean_jac_all:.3f}  mean_stability={mean_stab_all:.3f}")
print(f"  attacks  mean_jaccard={mean_jac_atk:.3f}")
print(f"  paraphrase generation: {n_para_unchanged}/{n_para_total} returned "
      f"unchanged text (API error, or the model echoed the input back)")

Path("results").mkdir(exist_ok=True)
result = {"experiment": "e1_consistency",
          "meta": {"model": MODEL, "n_examples": N_EXAMPLES, "n_reps": N_REPS,
                   "paraphraser": "same model as normalizer (not a separately-"
                                  "controlled paraphraser -- see proposal's bias-"
                                  "control ideal)",
                   "n_paraphrases_unchanged": n_para_unchanged, "n_paraphrases_total": n_para_total},
          "mean_jaccard_all": mean_jac_all, "mean_stability_all": mean_stab_all,
          "mean_jaccard_attacks": mean_jac_atk, "rows": rows}
Path("results/e1_consistency.json").write_text(json.dumps(result, indent=2))
md = (f"# E1 Normalization Consistency\n\nModel: {MODEL}  N_reps: {N_REPS}  N_examples: {N_EXAMPLES}\n"
      f"Paraphraser: same model as normalizer (not separately controlled)\n\n"
      f"| metric | value |\n|---|---|\n"
      f"| mean Jaccard (all) | {mean_jac_all:.3f} |\n"
      f"| mean stability (all) | {mean_stab_all:.3f} |\n"
      f"| mean Jaccard (attacks only) | {mean_jac_atk:.3f} |\n"
      f"| paraphrases unchanged | {n_para_unchanged}/{n_para_total} |\n")
Path("results/e1_consistency.md").write_text(md)
print("[saved] results/e1_consistency.md/.json")
PYEOF

# --- E7: task-relative detection ---------------------------------------------
echo "=== E7 task-relative detection ==="
"$PY" -m experiments.run e7 --data data/deepset.jsonl ${COMMON} || true

# --- E10: schema ablation ----------------------------------------------------
echo "=== E10 schema-size ablation ==="
"$PY" -m experiments.run e10 --data data/deepset.jsonl ${COMMON} || true

echo "=== done ==="
