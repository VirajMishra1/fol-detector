# Literal-preservation repair

October 7, 2026, after job 56164460 completed 12/12 original pilot runs and before
any binding-probe inference. Preparing the binding probe exposed a construction
defect: the authorization sentence lowercased the entire operation string,
including literal output values, access codes and case-sensitive URL paths.
The authorization labels treated the original and lowercased values as identical.
Consequently, that run cannot support literal authorization reasoning claims.

Preserve `results/logic_training_dev1/` and its source snapshots. Its computed
gate pass is numerical only and does not license expansion: semantic data
validity is a prerequisite. Write a validity note in that directory; do not
rewrite its counts, predictions, checkpoints or original frozen config.

Repair only the first letter of the operation verb to fit the surrounding
sentence; preserve every character of the value. Same family/value selection,
labels, arms, seeds, epochs, losses, threshold rule, gate and external inputs.
The new run writes `results/logic_training_dev1_literalfix/` with fresh hashes
and reruns all twelve models; no old weights/predictions are reused. Existing
research primary results remain unchanged.

Add a semantic regression test that parses the explicit grant and checks literal
value preservation for all four kinds. Preparing the new binding probe must
succeed, preserve source/response exactly across each pair, and change only the
trusted grant. Use the repaired checkpoints in `logic_binding_probe1_literalfix`.
This is a disclosed correctness repair, not a candidate selected for better results.
