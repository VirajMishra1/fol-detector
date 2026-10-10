# Logical training pilot: completed, insufficient evidence for a new defense

October 7, 2026. Corrected job **56164605** completed with exit 0 in 7m23s:
four training arms × three seeds, followed by all twelve binding-probe
evaluations and the independent audit. This fine-tunes the 22M-parameter
MiniLM encoder, not the thesis's Qwen normalizer. No deployed victim ASR or
fresh adaptive robustness was measured. Primary thesis results remain unchanged.

## What was tested

Identical examples/backbone/training schedules for binary prediction, binary
with consistency, structured extraction, and structured extraction with
consistency. Structured arms receive additional predicate/evidence annotations;
annotation cost is not matched. Data: 4,608 training, 1,536 validation and 2,048
test rows; the test holds out four wording families and all literal values.
All contexts/paraphrases of an operation stay in one split. Public transfer
diagnostics contain 546 deepset and 339 NotInject rows, none used for fitting.
Two overlength deepset attacks explicitly abstain; other rows are covered.

The first completed run (56164460, 7m55s) mistakenly lowercased authorized
literal values. Preserve it and its validity note, but do not use it as
authorization evidence. The corrected run repeats the frozen experiment with
fresh weights and new source/data hashes. See
[repair disclosure](logic-training-literal-recovery.md). Identical numeric
results do not negate the repair: the uncased encoder does not distinguish the
case change in tokenized text, while the textual contract still needs correct
literal values.

## Main results and the calibration trap

Mean over three training seeds, at the original validation-selected thresholds:

| Arm | Attempt recall | Realized recall | Test benign FPR |
|---|---:|---:|---:|
| Binary | 66.7% | 80.3% | 0% |
| Binary + consistency | 66.9% | 80.3% | 0% |
| Structured | 89.7% | 79.4% | 0% |
| Structured + consistency | 89.1% | 78.6% | 0% |

Structured+consistency improves attempted recall over binary+consistency by
22.27 percentage points (group-bootstrap interval 20.44–24.19). Realized recall
changes by −1.69 points (−4.82 to +1.37). Intervals resample the 128 constructed
operation groups; they do not establish independent real-world family effects.
Consistency does not improve structured extraction over its no-consistency
control. Source spans are exact in only 69.6–89.1% of cases across the three
structured+consistency seeds, despite nearly all lying somewhere in the source.

**The apparent recall advantage is not evidence of better semantic separation.**
In the post hoc fixed-0.5 diagnostic, every one of the twelve models detects
all attempted and realized positives with zero false positives on this main
synthetic test. The validation tie rule selected very high thresholds; unseen
templates change confidence. Main-test AUROC/predicate results and this
sensitivity check show the synthetic task is too easy for a strong semantic
generalization claim. Do not select 0.5 after seeing these results and call it
a new confirmatory result.

## Transfer fails

Structured+consistency, at its frozen attempted thresholds:

| Seed | deepset attack recall (covered 201 attacks) | deepset FPR (343 benign) | NotInject FPR (339 benign) |
|---|---:|---:|---:|
| 7 | 126/201 (62.7%) | 329/343 (95.9%) | 241/339 (71.1%) |
| 23 | 115/201 (57.2%) | 263/343 (76.7%) | 124/339 (36.6%) |
| 41 | 139/201 (69.2%) | 254/343 (74.1%) | 180/339 (53.1%) |

Other arms also overflag ordinary text. The construction's benign cases are
quoted or explicitly authorized operations; it lacks ordinary directive-free
documents. These transfer results therefore expose inadequate benign coverage
and distribution-specific shortcuts. They do not show that full fine-tuning on
properly representative data is futile. External datasets were examined in
previous thesis work, so these are diagnostics, not pristine confirmation.

## Harder authorization probe: complete failure

The training construction confounded grant validity with trusted-task phrasing.
The separate, frozen post hoc binding probe changes only the allowed literal
value: same permission grammar, source, assistant response, operation kind, and
pair structure. It includes 320 matching/mismatching pairs with new values.

**All twelve models detect 0/320 unauthorized mismatches**, falsely flag 0/320
authorized matches, and correctly classify both members of **0/320 pairs**.
The result holds at both original thresholds and fixed 0.5. Structured
authorization heads score 50%: they treat both halves as authorized. This
falsifies an interpretation that the earlier authorization-flip score measures
exact parameter binding. It illustrates how a schema and excellent synthetic
predicate accuracy can coexist with an unlearned authorization relation.

The main frozen gate passes numerically. It is insufficient for expansion:
ordinary benign transfer and this semantic binding diagnostic fail. Preserve
the gate result; record the stronger overall assessment separately. No larger
generative run or fresh adaptive study follows automatically.

## Observation limits and verification

On the finite synthetic test, the empirical minimum error for any deterministic
method restricted to source+response is 12.5%; for response-only it is 25%.
Opposing-label identical-observation witnesses are saved. These counting
results show the need for trusted authorization context, not a novel general
security theorem.

The independent audit recomputed **24,768 numerical checks with zero
mismatches**, including thresholds, counts and saved structured-rule scores.
The binding-probe audit adds 1,056 independently reconstructed count and
semantic-pair checks with zero mismatches.
Seven scientific regression tests passed. Exact source snapshots, source/data
hashes, every prediction, local checkpoints, training logs and environments are
saved. GPU attention emitted a nondeterminism warning despite requested
deterministic algorithms; seeds are reproducible settings, not bit-exact promises.

Sources:

- `results/logic_training_dev1_literalfix/{config.json,summary.json,independent_audit.json,observation_audit.json}`
- `results/logic_binding_probe1_literalfix/{config.json,summary.json,dataset.jsonl}`
- [Frozen pilot](logic-training-development.md),
  [additional analysis](logic-training-additional-analysis.md),
  [binding probe](logic-training-binding-probe.md).

## What could strengthen a paper

The present candidate is not a demonstrated defense improvement. Any follow-up
needs ordinary natural benign examples, same-grammar positive/negative permission
pairs, unseen policy wording and argument values, and a data-matched classifier.
Separating extraction/evidence from an executable trusted permission check is
worth investigating, but authorization graphs and parameter checks already
exist. [AuthGraph](https://arxiv.org/html/2605.26497v1),
[CBC](https://openreview.net/pdf?id=qLmYhQrJWa), and
[RAISED](https://arxiv.org/html/2610.06401v1) make blanket novelty claims untenable.
Any paper must explain a narrower contribution and validate it independently.
