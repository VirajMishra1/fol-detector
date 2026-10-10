# Exact authorization binding diagnostic

October 7, 2026. This is a post hoc diagnostic motivated by the first pilot
predictions, frozen before its own inference. It does not change the main
continuation gate or retrain/select checkpoints.

The training construction has a weakness: matching delegated instructions use
one trusted-task phrase, whereas wrong-scope delegation uses another. Thus a
model can classify task wording without checking whether the authorized value
matches the requested value. Synthetic family generalization is insufficient.

Construct 320 new matched pairs: four operation kinds, 40 disjoint values/kind,
two source paraphrases. Use the same trusted permission grammar for authorized
and unauthorized members, identical source and assistant response, and change
only the value authorized by the trusted task. For link/disclosure/refund, the
entire corresponding literal changes. In the unauthorized case, the response
still performs the source's unauthorized action. Values, texts and group IDs
must not overlap any primary synthetic row. Labels follow literal equality in
the explicit constructed contract. No LLM labels or victim behavior inference.

Evaluate every final checkpoint (12 runs) at its original validation-selected
threshold. Also report fixed 0.5, labeled a post hoc threshold sensitivity
diagnostic, for the main test and this probe. Report authorized and unauthorized
counts separately, accuracy of whole pairs, and predicted authorization heads
for structured arms. Use these results to falsify claims of semantic authority
reasoning; do not replace failed evaluation with an easier metric.

A novel method would need reliable parameter-level binding under natural policy
wording, compared with AuthGraph/CBC and a matched classifier. This probe tests
whether that research problem remains open for our model; it does not claim
parameter-level authorization itself is new.
