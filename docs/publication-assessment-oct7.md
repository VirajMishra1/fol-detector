# Publication and novelty assessment — October 7, 2026

This is an assessment of the available evidence, not an acceptance prediction.

The thesis is a substantial empirical project. The strongest defensible paper
direction currently concerns the limits of typed LLM normalization for prompt
injection detection: strong specificity in some settings, missed instructions
under adaptive attack, and the benefit of supplying the authorized task to a
task-relation baseline. A new robust defense has not been established. The
earlier consistency-training study failed exact permission-binding diagnostics;
its apparent advantage also depended on calibration and synthetic evaluation.

## What is established prior work

- [CaMeL](https://arxiv.org/abs/2503.18813) separates trusted control flow and
  enforces capabilities on data flows when tools are called.
- [AuthGraph](https://arxiv.org/abs/2605.26497) aligns authorization with execution
  provenance. Its stated framework is closely related to reasoning about whether
  a requested action is permitted.
- [ROPE](https://arxiv.org/abs/2608.27496) deterministically checks the origins of
  sensitive tool parameters and limits model reasoning to the trusted request.

These papers mean that "extract structure, then enforce permissions" is not a
new architectural idea. Our bounded pilot is our own implementation of familiar
components. It does not reproduce those systems or inherit their guarantees:
our learned extractor reads untrusted text and can omit or misclassify requests.
An exact compiler is correct for the operations it receives, not necessarily
for the operations that the source actually requests. A missed operation may
still be accepted. Structured trusted grants are assumed, not inferred safely
from a natural-language task.

## What this new experiment could contribute

The candidate question is whether a small, source-only extractor combined with
exact argument checking improves permission decisions compared with a learned
checker consuming the same operations, while preserving benign utility. A
classifier with raw character features addresses the uncased-tokenizer control.
The study separately measures extraction, permission binding and abstention.

The architecture alone is not the contribution. A possible empirical
contribution needs convincing generalization, fresh adaptive attacker/victim
results, utility and cost, and a careful comparison to the closest work. High
accuracy on the constructed grammar alone does not establish novelty. Failure
can inform an analysis paper, but a synthetic failure alone is also insufficient
for a major novelty claim. The protocol was frozen before this candidate ran;
the broader research direction remains exploratory and informed by earlier
negative results.

## Readiness judgment

A focused workshop or short-paper submission is plausible after completing the
outstanding human reviews, narrowing the claim, checking literature coverage,
and making the artifact and evaluation reproducible. This is a judgment, not a
guarantee or a statement about a particular venue's criteria.

The current evidence does not support presenting the work as a novel,
state-of-the-art robust defense at a strong main conference. More experiments
alone will not repair an unclear contribution. The paper needs one central
question, evidence that changes what readers know, and comparisons that isolate
the claimed reason for an improvement. The new permission-binding pilot tests
one candidate mechanism and may rule it out.

Outstanding original-project human checks remain: 30 E4 labels, 20 Mode A
evasions, and 20 Mode B evasions. Automated numerical audits do not substitute
for these checks or for advisor review. Optional E13 and the deferred agent
extension are not silently counted as complete.
