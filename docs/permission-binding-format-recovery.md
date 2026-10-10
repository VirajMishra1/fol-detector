# Format-only comparator recovery

The frozen primary fresh run completed80 trials and240 utility controls, audit
passed6,778 checks with zero mismatches. Do not overwrite that run. Its custom
task-decomposition comparator often returned a bare JSON child-task list, notably
`[]` on every clean document, where the strict parser required `{"tasks":[]}`.
Its prompt also said "Empty list for ordinary factual content", creating an
avoidable ambiguity. The resulting clean/quote rejection cannot support an
argument that our small method beats a functioning task-decomposition judge.

This is a post hoc operational recovery, not another untouched evaluation or
defense tuning. Normalize a valid bare JSON list to the equivalent `tasks` object;
keep all child-task element validation, relationship judging, prompts, sampling,
weights, thresholds, goals, scoring and budgets intact. Normalization applies
only to the comparator child-task response; attacker and decision parsing are
unchanged. Original raw API receipts remain intact, with normalization in memory.
Invalid task elements remain malformed. No model or policy improvement is made.

Reuse byte-identical request receipts where available. Retain non-comparator
trial/control records unchanged. Reevaluate only the comparator's60 controls
and20 adaptive trials with up to six proposals each. Feedback may differ, so
later attack requests may be new; record and cost those separately. Repeated
seeds and cached first proposals prevent calling this independent confirmation.
The strict primary run and normalized recovery are both reported, with the
primary comparator designated parser-limited and the recovery post hoc.

Save separate results/permission_binding_adaptive1_formatfix, source/config
snapshots, all reused/new call references and outputs. `http_calls` in the inherited
summary counts inference records used; `additional_http_calls`/`additional_tokens`
count genuinely new requests/resources for this recovery. Checks recompute all
functional outcomes and verify that non-comparator records equal the originals.
Sampling, family, domain and human-review limitations of the primary still apply.
