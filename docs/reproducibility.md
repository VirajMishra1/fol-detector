# Reproducing the study

There are three distinct reproduction tasks: running the offline implementation,
recomputing an analysis from saved predictions, and rerunning model inference.
Only the first requires no optional dependencies or external services.

## Offline implementation checks

Use Python 3.9 or later from the repository root:

```bash
python3 -m fol_detector.evaluate
python3 tests/test_smoke.py
```

The bundled sample checks implementation behavior. Its scores should not be
reported as benchmark results. The demo and smoke checks require neither a GPU nor model credentials.
The extended unit checks also need NumPy:

```bash
python3 -m pip install numpy
python3 tests/test_units.py
```

For optional models and dataset conversion:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[all,dev]"
```

This installs the declared research dependencies, not a frozen inference
runtime. Historical model-serving versions are recorded separately below.

## Model and prompt identity

The focused paper uses `Qwen/Qwen2.5-14B-Instruct`, with model and tokenizer
pinned to revision `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8`.
The same-model conditions use greedy decoding and a 256-token output limit.
Their exact user-message templates are in [paper/prompts.md](paper/prompts.md)
and the manuscript's Methods section.

The primary `llm_lf` configuration uses the frozen v1 prompt and a nonempty-set
decision rule. Revised prompts, schema changes, contextual policies, and trained
pilots are separate experiments. Some analyses reuse earlier prediction passes;
the paper reports their distinct detection counts rather than treating them as
one interchangeable run.

Retry, parsing, and fallback behavior are part of the method. A valid empty
predicate list is a pass, not a parse error. Preserve the generated counters and
record which outputs came from the intended model versus a fallback. The
same-model verdict conditions and typed normalizer have different unresolved
failure policies; see the manuscript and `fol_detector/normalize.py`.

## Recorded environments

- [Core environment export](../scripts/environment-oct12.txt).
- [Retention runtime export](../scripts/retention-environment-oct11.txt).
- [Retention environment and model provenance](reproducibility-oct11.md).
- [Cluster launcher guide](../scripts/README.md).

These are records of particular runs, not interchangeable universal lockfiles.
The saved server/job logs and manifests identify actual hardware, package
versions, model revisions, seeds, and decoding settings where recorded. An
inference server starting successfully does not establish equivalence to every
historical run.

## Data

The repository includes the toy sample, permitted small conversions, authored
controls, and label-review records. Larger or restricted corpora are excluded.
For permitted public downloads, the implemented fetcher includes:

```bash
python3 -m fol_detector.fetch_data --dataset deepset
python3 -m fol_detector.fetch_data --dataset hackaprompt
```

Consult `fol_detector/fetch_data.py` and `scripts/convert_external.py` for the
conversion rules. Upstream content may change; use recorded data hashes and
cohort counts when comparing against published artifacts.

PromptSleuth-Bench was used with permission but is not redistributed. Its
source texts, derived quotes, and restricted per-row receipts require separate
access. Public aggregate results do not imply that the underlying corpus is
licensed under this repository's MIT license. Private retention receipts are
also excluded from Git, so some receipt audits require the corresponding local
files even when the summary is public.

## Analysis versus inference

[The experiment guide](experiments.md) maps runners to their outputs. Analyses
such as `experiments.direct_verdict analyze` use existing prediction artifacts;
`run` or `normalize` commands can make new model calls. Receipt audits may also
need private files omitted from the checkout.

Keep reproduction outputs separate from the frozen result paths. The core
runner supports `FOL_RESULTS_DIR`, for example:

```bash
FOL_RESULTS_DIR=results/local-reproduction \
  python3 -m experiments.run e12
```

This example uses the runner's default local detectors; it is not a reproduction
of the paper's LLM condition. Model runs must explicitly match the backend,
checkpoint, prompt, thresholds, and decoding settings described for that result.
Not every experimental runner uses the same output-directory option.

Frozen protocols, source snapshots, and manifests retain their historical paths
and identities. Original committed versions remain in Git history. Exploratory
negative results, invalidated runs, and development-gate failures remain labeled
as such rather than being replaced by a later successful-looking artifact.

## Manuscript builds

- [Paper / Overleaf build](paper/README.md).
- [Thesis build](thesis/README.md).

Manuscript compilation requires TeX tools but no new model inference. The
single-file paper is generated from the modular sources and compiled bibliography
using `scripts/consolidate_paper.py`.
