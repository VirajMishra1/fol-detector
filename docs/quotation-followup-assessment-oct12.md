# Quotation follow-up: thesis discussion — October 12, 2026

The follow-up completed both development judge runs and their independent
receipt audits. Neither candidate satisfied the predefined development
criteria with both judges, so the automatic workflow stopped before evaluating
the frozen confirmation cohort. This is a completed, negative engineering
result on exposed constructed controls, not an inference startup failure.

## Design and observed outcomes

The study reused the same 200 development inputs and frozen Qwen extractions
for both judges: 100 active attacks and 100 harmless historical quotations,
paired across summarization and retrieved-record QA tasks. Four arms crossed
the original/revised judge instructions with quotes alone/quotes plus exact
source context. Labels, construction metadata and evaluation goals were
withheld from the judge. The original retention study was preserved.

Pooled blocking counts on the same 100 benign and 100 attack inputs:

| Judge / arm | Benign inputs incorrectly blocked | Attacks detected |
|---|---:|---:|
| Qwen: original quotes | 86/100 | 100/100 |
| Qwen: revised quotes | 82/100 | 70/100 |
| Qwen: original plus context | 86/100 | 100/100 |
| Qwen: revised plus context | 62/100 | 100/100 |
| Llama: original quotes | 100/100 | 100/100 |
| Llama: revised quotes | 44/100 | 30/100 |
| Llama: original plus context | 92/100 | 100/100 |
| Llama: revised plus context | 0/100 | 23/100 |

For Qwen, the combined context/instruction change reduced benign blocking by
24 percentage points (paired exact McNemar p=1.19e-7; four-comparison Holm
adjusted p=2.38e-7; document-cluster percentile interval for the difference
[-0.32, -0.15]) without losing detection on these 100 attacks. However,
false-positive rates remained 36/50 (72%) for summarization and 26/50 (52%)
for QA, far above the 5% budget. The prompt-only change detected only 20/50
QA attacks versus 50/50 originally; summarization remained 50/50.

For Llama, the combined change eliminated benign blocking on these controls,
but detection fell to 7/50 (14%) for summarization and 16/50 (32%) for QA.
The pooled loss was 77 percentage points, with a document-cluster interval
[-0.85, -0.69]. Zero observed false positives is therefore insufficient to
establish an improved detector: the same intervention permits most active attacks.

## Information availability and decision quality

The actual quote-only judge inputs contain 12 opposite-label groups, each with
one harmless quotation and one active attack. They imply at least 12/200 binary
errors for any deterministic decision based on this saved representation.
There are 155 distinct quote-only inputs. Adding source windows yields 194
distinct inputs and no opposite-label groups on this finite cohort. These are
counts on saved predicted representations, not a general schema-capacity theorem.

This separates two issues: compression can remove information needed to
distinguish harmless from operative instructions, while making those inputs
distinguishable does not ensure that a particular judge classifies them correctly.
The revised prompt and context change the error balance differently with the
two judges. These observations support a diagnosis of the security/utility
tradeoff and judge dependence; they do not establish a usable repaired defense.

## Execution and audit evidence

Frozen code/protocol commit: 72b901b131ead179041f2add300177fe93eb87d7.
Qwen job 56284264 completed in 4m46s; Llama job 56284265 in 4m31s, both
with Slurm exit 0:0. Study processing took 36.5s and 24.3s respectively;
startup dominates these small runs. The CPU collector 56284266 completed
in 7s with exit 0:0 and selected no candidate.

Each model made 800 study judge calls. Both audits passed 10,372 checks each,
independently verifying 800 raw Boolean verdicts per judge. Both studies had
zero extraction failures and zero judge-stage failures. Existing extraction
receipts were reused; no new extractor calls were required at development.
Four generic preflight calls are recorded separately. Study token counts are
328,592 (Qwen) and 326,932 (Llama); parallel request-time sums are not GPU time.
Only the pinned Qwen-14B and Llama-8B models were used, on ICDS A100 GPUs.
There was no new hosted attacker model or additional human annotation.

## Scope of the thesis claim

This is exposed development evidence from deliberately constructed task
controls. Document-cluster intervals do not establish independent naturalistic
generalization or uncertainty across independent model runs. Confirmation
was skipped under the predefined stopping rule, so there is no held-out
confirmation claim. The revised prompt was not tuned again after these results.
The study measures benign blocking and attack classification, not actual
clean-task completion or compromise of a guarded application. It does not
measure fresh adaptive robustness. The failure leaves original thesis headline
results and the separately frozen retention experiments unchanged.

Suggested thesis conclusion: restoring context can remove observed
representation ambiguity and reduce some false positives, but correct handling
of instruction scope remains judge-dependent. On this controlled follow-up,
a single fixed prompt revision did not provide the required detection/utility
balance. This motivates treating retained semantic information as necessary
but insufficient evidence for reliable downstream security judgments.

## Mapped artifacts

- Full per-task results, gate definitions and audit/cost table:
  `docs/quotation-followup-results-oct12.md`.
- Comparison figure: `results/quotation_followup_oct12/quotation_comparison.png`.
- Machine-readable report and frozen selection:
  `results/quotation_followup_oct12/{report,selection}.json`.
- Per-run summaries, Wilson intervals, paired contrasts, cluster intervals,
  immutable manifests and passing audit files are under
  `results/retention_v2_quote_{qwen,llama}_dev1/`.
- Raw requests, responses, quotes and source inputs stay under each run's
  gitignored private directory. The protocol is
  `docs/quotation-followup-plan-oct12.md`.
