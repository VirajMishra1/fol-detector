# Experiment guide

Experiment identifiers are retained from the thesis. The focused paper uses a
subset of these studies; an experiment's presence in the repository does not
make it part of the paper's headline evidence.

## Core detection experiments

`experiments/run.py` implements the main benchmark runner. Its command help
lists model, backend, seed, dataset, detector, and split options:

```bash
python3 -m experiments.run --help
python3 -m experiments.run e2 --help
```

| ID | Question | Principal artifacts |
|---|---|---|
| E1 | Predicate consistency across paraphrases | `results/e1_distinct_paraphraser.*`, `results/e1_self_paraphraser.*` |
| E2 | Detector comparisons and operating points | `results/e2_*`, `results/e2_multiseed.*`, `results/e2_threshold_analysis.*` |
| E3 | Detection under paraphrasing | `results/e3_*` |
| E4 | Attack-family coverage and label review | `results/e4_family_breakdown.*`, `data/e4_spotcheck.csv` |
| E5 | Obfuscation and translation sensitivity | `results/e5_*` |
| E6 / E6b | Adaptive rewriting with functional success checks | `experiments/adaptive.py`, `experiments/e6b.py`, `results/e6b_main_v1/` |
| E7 | Task-consistency and contextual detection | `results/e7_conflict.*`, `results/ext_e7.*` |
| E8 | Normalizer model-size comparisons | `results/e8_modelsize.*` |
| E9 | Cross-dataset transfer | `results/e9_deep2hack.*`, `results/e9_hack2deep.*` |
| E10 | Schema ablation | `results/e10_schema_ablation.*` |
| E11 | Hard harmless inputs and over-defense | `results/e11_hard_benign_*` |
| E12 | Controlled combinations and harmless compounds | `results/e12_unseen_combos_*` |
| E14 | Library matching and attack-family retrieval | `experiments/library_retrieval.py`, `results/library_retrieval/` |
| E15 | Same-model typed / matched / plain verdicts | `experiments/direct_verdict.py`, `results/direct_verdict/` |

The original E6 pilot is superseded by the function-preserving E6b evaluation.
The principal scripted adaptive run is `e6b_main_v1`; the separately reported
agentic run is `e6b_modeB_200_v2`. Earlier pilot and superseded directories remain
for provenance and should not be pooled with the final runs.

External benchmark results use the `ext_*` naming convention. Trained classifier
thresholds, Prompt Guard score selection, truncation, and model quantization must
be matched to the particular analysis. A model name alone is insufficient to
reproduce an operating point.

## Semantic-output analysis

`experiments/explain.py` measures action recovery and span-deletion sensitivity.
[Recovery results](../results/explain_correctness.md) use constructed or
category-derived gold requirements; they are not exhaustive independent human
annotations. Complete action coverage permits extra predictions and ignores
target correctness. E12 additionally supports exact action–target set agreement.

[Evidence results](../results/explain_faithfulness.md) use spans elicited in a
separate post hoc call. `scripts/faithfulness_by_input.py` accounts for multiple
predicates from one input in the input-level analysis. Evidence sensitivity is
not a general proof of causal faithfulness.

## Exploratory studies

| Study | Implementation | Documentation |
|---|---|---|
| Representation retention and quote grounding | `experiments/retention.py`, `experiments/retention_v2.py` | [Protocol](retention-plan.md), [amendment](retention-amendment-oct11.md) |
| Quotation prompt and source context | `experiments/quotation_followup.py`, `experiments/quotation_transfer.py` | [Development results](quotation-followup-results-oct12.md), [transfer results](quotation-transfer-results-oct12.md) |
| Logical consistency training | `experiments/logic_training.py` | [Results](logic-training-results.md) |
| Permission binding | `experiments/permission_binding.py` and related runners | [Results](permission-binding-results.md) |
| Authorization / intervention | `experiments/authorization_intervention.py` | [Results](authorization-intervention-results.md) |
| Intent–effect checks | `experiments/effect_check.py`, `experiments/effect_pilot2.py` | [Design](proposal-intent-effect.md) |

These studies retain their development selection rules, failure accounting, and
negative findings. They do not replace the frozen v1 detector or establish
broad deployment security. See the [results index](../results/README.md) for
specific run directories and audit outputs.
