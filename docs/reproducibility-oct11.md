# Reproducibility and release notes, October 11

## Frozen core and audited candidate

Qwen2.5-14B v1 `llm_lf` remains the headline. The thesis's Appendix A maps
empirical tables to saved sources. `docs/codex-review-oct11.md` records a separate
prose audit with original line numbers. `results/number_audit_oct11/audit.json`
contains 9,059 saved-result checks, zero mismatches, 74,560 rows across audited
files, input hashes, and scope limitations. Bootstrap intervals were inspected
but not recomputed in that audit. These checks do not certify human labels.

`scripts/build_advisor_package.py` preserves the original thesis source and
applies exact guarded corrections to a single candidate. Its manifest hashes
the source, review files, result inputs and output. The PDF builder records a
PDF hash. The package refuses a final status until required results are complete
and independently audited, all human checks are valid, and E4 meets its existing
label-retention rule. Review rejections and below-rule agreement require
adjudication/correction, not automatic suppression of the evidence.

## New isolated environment

The original `.conda_envs/fol` has missing standard-library/package files and is
preserved. A fresh `.venv-oct11` uses managed Python 3.12.14 with development
headers. The system Python lacks `Python.h`, which broke Triton's JIT despite
working CUDA tensor operations. Its replacement preserved all 216 installed
package versions, and compiled/loaded a C extension with Triton's own builder.
The local interpreter is under `.cache/python-managed/`. Recreate in a new location:

```bash
uv python install 3.12.14 --no-bin
uv venv --managed-python --python 3.12.14 --seed .venv-oct11
uv pip install --python .venv-oct11/bin/python -r scripts/retention-environment-oct11.txt
.venv-oct11/bin/python -m unittest discover -s tests -q
```

The pinned environment uses vLLM 0.29.0, PyTorch 2.13.0 and CUDA 13.0 wheels.
The Slurm launcher loads ICDS gcc/13.4.0 and cuda/13.0.0. It disables unused
stochastic FlashInfer sampler warmup; frozen temperature-zero requests already
use vLLM's native greedy path.
An allocated GPU must pass a real CUDA operation, Triton CUDA-helper compilation,
and ordinary plus constrained
inference before any experimental row. Each job records actual packages,
CUDA version, GPU/driver, node and job ID. The runtime check is authoritative;
successful imports on a login node alone do not establish GPU compatibility.

## Model and cohort provenance

The new retention runs pin:

| Role | Model | Revision |
|---|---|---|
| Extractor and primary judge | Qwen/Qwen2.5-14B-Instruct | cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8 |
| Independent judge | meta-llama/Llama-3.1-8B-Instruct | 0e9e39f249a16976918f6564b8830bc894c89659 |

Historical experiments retain their recorded revision information; newly
pinned revisions do not retroactively prove immutable revisions for every old
run. Original raw-prediction hashes are in the numerical audit. Current data
hashes and label counts are in `results/retention_execution_oct11/data-manifest.json`.
The current HackAPrompt conversion has 19,803 attacks and 19,803 benign rows;
the audited seed-0 split reproduces the saved 300-row comparison in order.

The new protocol amendment and executable code were committed as ee220af
before inference. Per-run `manifest.json` records dataset, cohort, prompt,
source and configuration hashes; executed source snapshots are saved. The
Llama judge uses the same frozen Qwen extraction receipts. Full raw call
requests, responses, retries, offsets and API usage remain under `private/`.

```bash
sbatch scripts/icds_retention_v2.slurm
# Use the returned primary job ID in this dependent submission:
sbatch --dependency=afterok:PRIMARY_JOB --time=08:00:00 \
  --export=ALL,RUN_ID=retention_v2_qwen14_greedy1_llama_judge,JUDGE_MODEL=meta-llama/Llama-3.1-8B-Instruct,EXTRACTIONS_FROM=retention_v2_qwen14_greedy1 \
  scripts/icds_retention_v2.slurm
```

Run identities enforce unchanged configuration and data on resume. A changed
protocol requires a new run ID and an explicit amendment. Dry/limited runs
cannot evaluate final gates. Repeating an existing complete run does not send
new model calls. An interrupted attempt remains spent and recorded.

## Analyses and final package

```bash
.venv-oct11/bin/python -m experiments.retention_v2 analyze --run-id retention_v2_qwen14_greedy1
.venv-oct11/bin/python scripts/audit_retention.py --run-id retention_v2_qwen14_greedy1
.venv-oct11/bin/python scripts/collision_context.py
.venv-oct11/bin/python scripts/build_advisor_package.py --require-final
bash -l scripts/build_advisor_pdf.sh
```

The independent receipt audit recomputes raw API verdicts, failure accounting,
quote offsets, extraction sharing, cohort counts and paired discordances.
The collision diagnostic is a post hoc finite-cohort oracle, not a new defense.
The collector job waits for completed replication and human reviews, builds
the same consolidated package, and stops explicitly if correction is required.
It never emails the advisor or publishes the project.

## Dataset access and privacy

Fetch permitted public sets with the existing `fol_detector.fetch_data` and
`scripts/convert_external.py` recipes. Preserve the frozen local conversions
and hashes; an upstream download can change. Full reproduction of the licensed
PromptSleuth-Bench results requires obtaining the same benchmark with permission
from its owner. Use permission was granted October 7; redistribution remains
unanswered. Do not distribute its source texts, quoted spans or raw per-row
receipts. Public reports and diagnostics contain aggregate statistics and hashes.

Model access may require accepting the model owner's terms. No token or secret
environment value is included in the public manifests or job logs. The inference
server binds to localhost and request logging is disabled for this new study.
