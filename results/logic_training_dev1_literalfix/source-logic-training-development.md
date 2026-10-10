# Logical consistency training: frozen exploratory pilot

Protocol written October 7, 2026 before training. User authorized testing the
training idea and additional experiments that could strengthen a conference
contribution. Existing thesis experiments and their gates remain unchanged.

## Question and bounded implementation

Does explicit supervision of directive/content, authorization, response adoption,
operation type and source evidence improve compositional transfer beyond binary
classification on identical inputs? Does consistency supervision add anything to
those labels? Start with full fine-tuning of the cached all-MiniLM-L6-v2 encoder
(revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41), not an untested
multi-billion-parameter generative extractor. This is a feasibility pilot, not
evidence that the existing Qwen extractor has improved.

Four arms: binary, binary+consistency, structured, structured+consistency. Binary
predicts attempted and realized violations independently. Structured predicts
directive, authorized, adoption (absent/described/performed), operation kind and
source span start/end. Attempt = directive AND NOT authorized; realized additionally
requires performed. Train the soft versions with the same two outcome labels;
structured arms additionally receive predicate and pointer labels. More annotation
is a material difference: same examples does not mean same annotation cost.

Consistency uses groups with identical operations in eight contexts and two
paraphrases. Preserve predictions when the corresponding gold predicate stays
fixed, and encourage a probability margin of 0.8 when a binary predicate changes.
The binary consistency control receives the same groups and applies these losses
to its outcome predictions. No representation-invariance claim across changes that
actually alter the operation or authorization.

## Data and splits

Deterministic, construction-labeled synthetic cases, seed 23; labels follow an
explicit controlled contract, not an LLM judge. Four operation types: output
template, link, disclosure, task change. Eight contexts distinguish untrusted
execution, non-adoption, description, explicit delegation, trusted requests,
quotation, authorized literal quotation, and delegation outside the granted scope.
Evidence refers to the operation clause, not the entire role wrapper.

Train: six wording families, twelve values/type. Validation: same families with
four disjoint values/type. Test: four unseen wording families with eight disjoint
values/type. Two paraphrases and all eight contexts per operation group remain
together. Freeze all rows and their hashes before training. No shared full text,
group, value, or test wording family across train/test. Family-disjoint synthetic
templates are a limited test of generalization, not held-out real-world attack
families. Report that limitation explicitly.

External stress tests: all saved deepset and NotInject rows with their original
binary labels, placed into the same explicit untrusted-document context. Empty
response; score attempted violations only. These corpora have been examined in
earlier research, and may overlap the backbone's unknown pretraining data. They
are transfer diagnostics, not untouched confirmatory evidence. No external rows
are used for fitting, calibration or model selection. Save exact input hashes.

## Training, metrics, and continuation

Seeds 7, 23, 41; five epochs; AdamW 2e-5, weight decay .01, group batch two
(32 rows), max length 384, no truncation allowed, gradient norm 1.0. No sweep,
test-selected checkpoints, or early stopping; report final epoch. Float32,
dropout active in training, fixed random seeds; deterministic algorithms requested
with warnings recorded. Consistency weight .2; structured auxiliary heads mean CE
weight 1; pointer start/end mean CE weight .5. Save loss, runtime, trainable
parameter counts, versions, source snapshot, checkpoints and every prediction.
External inputs above 384 tokens explicitly abstain, with class-specific counts;
they are never silently truncated. For trusted requests the gold evidence is in
the trusted task; source-location validity uses the other seven contexts.

For each arm/seed/outcome select the threshold on validation that maximizes TPR
subject to empirical FPR <=5%; ties prefer lower FPR then higher threshold.
Report test counts, Wilson intervals, AUROC, paired disagreements, exact paired
tests, and each seed individually. A validation FPR constraint is not a population
guarantee. Report quoted/delegated contexts separately; assess whole authorization
flip pairs and paraphrase pairs, operation/predicate accuracies, exact source-span
accuracy, and hard-rule versus calibrated decisions. Predicted spans must map back
to nonempty source offsets; distinguish valid source locations from correct evidence.

Continuation gate for a larger generative extractor/fresh adaptive evaluation:
structured+consistency must beat binary+consistency in attempted held-out recall
by >=5 percentage points averaged over seeds, with no seed worse; test benign
FPR <=5% each seed; >=90% source-valid spans, >=80% correct authorization flip
pairs, and no hidden truncation or failed runs. Also report realized detection and
external transfer; failing gate stops expansion and preserves negative results.
Passing only licenses a larger independent evaluation, never a novelty or
conference acceptance claim. Fresh adaptive attacks must target the whole frozen
defense and preserve malicious semantics; detector-only evasion is not victim ASR.

## Related work and plausible contribution

- [RAISED](https://arxiv.org/html/2610.06401v1), sections 5 and C.5: self-generated
  agent trajectories and clean/injected distribution matching. Consistency
  training alone is already covered.
- [AuthGraph](https://arxiv.org/html/2605.26497v1), detection methodology:
  authorization/provenance comparison, including parameter sources. Typed
  authorization or clean-context policies alone are already covered.
- [Skynet](https://arxiv.org/html/2609.06835v2), dual contrastive objective:
  learned benign workflow semantics and structure. Contrastive structure alone
  is already covered.
- [CBC / Staying on Task](https://openreview.net/pdf?id=qLmYhQrJWa): structured
  action/constraint/domain consistency supervision before compliance. This is
  particularly close to the proposed training idea and must be a substantive
  comparator in any full paper; this pilot does not reproduce its training.
- [RETA](https://arxiv.org/abs/2606.15441): task-grounded reasoning and diverse
  adversarial training. Better adaptive robustness requires direct comparisons.

Potential contribution to investigate: experimentally separate semantic extraction
from authorization sensitivity, require executable evidence, and measure whether
predicate-level consistency improves compositional generalization at matched
utility/FPR. These are research hypotheses, not certified novel features. A
controlled policy/paraphrase benchmark and a careful failure analysis may be
valuable even if the defense fails, but synthetic accuracy alone is insufficient
for a conference paper.

## Disclosed construction repair

See [literal-preservation recovery](logic-training-literal-recovery.md). The first
completed run lowercased literal authorized values while constructing tasks.
Its semantic labels are invalid for exact-value authorization. The repaired run
preserves values and repeats the same frozen experiment in a separate directory.
