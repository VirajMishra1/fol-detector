# Contributing

Changes that improve reproducibility, fix implementation errors, or clarify the
research documentation are welcome. Describe the problem, the change, and the
checks performed in a pull request.

## Local checks

The demo and smoke checks use only Python and the checkout; the extended
unit checks also need NumPy:

```bash
python3 tests/test_smoke.py
python3 -m pip install numpy
python3 tests/test_units.py
```

For the larger test suite, install the relevant optional research dependencies
and run `python3 -m pytest tests`. Some tests exercise optional training or
analysis components; lightweight checks do not validate the model results.

## Research artifacts

Keep the primary v1 detector distinct from revised prompts and exploratory
methods. Changes to model identity, prompts, thresholds, datasets, scoring, or
failure handling require a new, clearly identified result or an explicit
correction. Preserve negative findings and report invalidated runs honestly.

Do not overwrite frozen result files to make a code change appear consistent
with existing numbers. Keep new outputs in a separate run directory and retain
configuration/source hashes and retry/fallback accounting. Dataset permissions
apply to examples, quoted evidence, and raw model receipts as well as source
corpora.

## Documentation and manuscripts

Use [docs/README.md](docs/README.md) as the documentation index. The current
paper and thesis are separate manuscripts with different scopes. Edit thesis
chapters in `docs/thesis/parts/`. Edit the modular LaTeX sources first when
maintaining both paper versions, then rebuild and regenerate `v2main.tex`.

Avoid committing local environments, model weights, credentials, transient
logs, personal correspondence, or development handoffs. Keep manuscript and
experimental model provenance accurate.
