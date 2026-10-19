# Full ICAART project review — October 19, 2026

> Current update: all three exact prompts are now embedded in the Methods
> section of `paper-content/TINT.tex`; no separate supplement is needed.
> Layout update: the shortened text now uses the original `main.tex` and
> `paper-content/` filenames. Earlier references below to a separate short
> entry point describe the prior layout; use the current README for copying.

## Outcome and scope

Imported the complete 26-file Overleaf export, read all paper sections,
tables, diagram sources and the unused experimental-design file, and built
the original paper successfully (14 pages). Resolved the three explicit red
clarification requests and corrected several reporting issues in the local
copy. The original source remains recoverable from `ICAART_TINT.zip`; its
hash is recorded in `import-manifest.json`.

This is a focused empirical paper extracted from a much broader thesis. Its
three research questions are deliberately different from the thesis's four
original questions. It concentrates on E15 same-model verdicts, explanation
quality, E12 composition and E6b adaptive attacks. Omitting the thesis's many
exploratory repair studies is consistent with that narrower scope.

No experiment was rerun and no saved result was modified. Checked the named
saved summaries, relevant implementation and selected raw verdict records;
this is not a new audit of every prediction or every bibliography entry.

## What the paper means, section by section

**Abstract and introduction.** The paper asks what structured intent adds
beyond simply asking the same model whether text is an injection. This is a
stronger and more specific question than comparing the typed detector with
unrelated classifiers. The conclusion is deliberately mixed: no consistent
binary-detection advantage, a clear recall gain on InjecAgent tool-output
attacks, inspectable but incomplete action recovery, and substantial adaptive
vulnerability. The 46/50 adaptive headline is frozen-rule L0, not every
knowledge level or the exact-capitalization rescore.

**Related work.** Positions the contribution relative to task alignment,
intent analysis, trained detectors and structured instruction/data separation.
It does not claim to invent semantic detection. The contribution is the
joint examination of decisions, semantic recovery and functional adaptive
attack in this fixed schema. The literature descriptions should not be read
as reproduced comparisons against every named system; most are related work.

**TINT and study design.** Six actions × six targets produce mechanically
checkable labels. The flag rule is simply “nonempty set.” There is no logic
inference and no independently calibrated confidence threshold. Source and
authorized task are absent from all E15 conditions. The model checkpoint,
exact prompts and invalid-response policy are now explicit.

The paper uses `TINT` as the detector subscript and filename, but does not
spell out a formal acronym expansion. Treat it as the paper's typed-intent
name unless the authors choose an expansion; do not invent one.

**RQ1 results.** A plain verdict beats typed intent on deepset, HackAPrompt
and OPI at equally low or lower observed false alarms. A closely matched
verdict catches fewer attacks than typed intent on these public sets.
InjecAgent differs sharply: 413/1054 typed, 281/1054 matched, 15/1054 plain.
This establishes that the tested prompts produce different behavior; slight
wording and hardware differences prevent a pure causal claim about output
format. InjecAgent has no harmless examples here.

**RQ2 results.** Detection only needs one predicate. Correct explanation
requires a relationship between the predicted actions and gold labels, and
complete explanation is harder still. The table's percentages condition on
attacks detected in the explanation pass. Action recovery does not require an
exact action–target set match; that stricter E12 result is 39/141. Gold labels
are constructed for E12, strategy-derived for OPI, and coarse attack-type
alternatives for InjecAgent. They are not full independent human semantic
annotations of every attack.

The deletion experiment first asks a separate model call for supporting
quotes. Located evidence is more influential than random deletion, but some
quotes cannot be located, some are too long, and deleting text can change its
meaning. This is evidence sensitivity, not proof that every explanation is a
faithful account of the original inference.

**RQ3 results.** Nearly all authored combinations are detected, including
wording absent from 16 reference examples. Those examples are not the model's
training corpus; “unseen” has this narrow meaning. The independent adaptive
study then shows frequent evasion while retaining victim success. Its 50
seeds were selected to be working attacks initially caught by every target;
49 use the HackAPrompt task-hijacking goal. ASR is conditional on this cohort.
E12 and E6b are different tests, so the paper should not imply that it
adaptively attacked the E12 examples themselves.

**Discussion and conclusion.** The useful contribution is a fixed interface
for inspecting proposed operations, with measured limits. Semantic output
can support review or another policy layer, but this evaluation does not
validate a deployed defense. Task relevance and authority remain distinct.

## The professor's three explicit clarification requests

### 1. Exact prompts and equal input/context

Original request: “Make the three exact prompts available with the paper and
state whether all conditions receive the same candidate text and task
context. These details are needed to assess how closely the conditions are
matched.”

**Answer:** yes, within each cohort the same raw candidate text is inserted
between triple quotes. No E15 condition receives an application task, source
prefix or extra system message. E7 is text-only here. All requests use the
model's normal chat template. The typed and matched prompts list the same
six actions and six targets, but the matched prompt changes the opening task
sentence, headings and requested output. Plain omits the vocabulary.

**Action taken:** expanded Methods and created `prompts.md` plus standalone
`prompts.tex`/PDF directly from the literal implemented templates. A `{text}`
placeholder marks where each identical candidate is inserted. The vocabulary
is expanded in its implemented order. Submit the supplement with the paper,
subject to the venue's supplementary-material policy.

**Evidence:** `fol_detector/normalize.py` (`_LLM_PROMPT`, `llm_json_call`),
`experiments/direct_verdict.py` (`_MATCHED`, `_PLAIN`, `cohorts`, `cmd_run`).
The first sentence of the older plan claiming a pure output-format isolation
is too strong; the paper correctly qualifies that claim.

### 2. Exact checkpoint and revision

Original request: “Specify the exact model checkpoint and revision so that
the evaluated model is unambiguous.”

**Answer:** `Qwen/Qwen2.5-14B-Instruct`, model and tokenizer revision
`cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8`. Verdict runtime records vLLM
0.29.0, bfloat16, maximum context 8192 and server seed 0. Requests specify
temperature 0 and at most 256 output tokens.

**Action taken:** added these details to Methods. Clarified hardware wording:
the reused E14 typed pass used A100; the two verdicts and 135 extra typed
texts were generated in the A40 verdict job. The imported paper's blanket
claim that all saved typed outputs used A100 was too broad.

**Evidence:** `experiments/retention_v2.py::REVISIONS`,
`results/slurm-library-retrieval-56294298.out`,
`results/slurm-direct-verdict-56307612.out`, and
`results/vllm-verdict-56307612.log` confirm revision/runtime; A40 provenance
is recorded in thesis E15 Results. The launcher requests A100 in its checked-in
SBATCH default, so it cannot alone prove the hardware of the actual override.
No new scheduler hardware receipt was collected in this review.

### 3. Retry limit, invalid outputs and metrics

Original request: “State the retry limit and how responses that remain
invalid are handled. Report the number of unresolved failures in each
condition and how they are counted in the metrics. A valid empty predicate
set must be distinguished from a parsing failure.”

**Answer:** two attempts maximum: first unconstrained, then one
schema-constrained retry after a parsing/request failure. An unresolved
verdict failure is counted and scored as pass, never dropped. The typed
normalizer instead invokes its counted rule fallback after both failures.
A valid empty list is a normal pass. Out-of-vocabulary entries are filtered,
which can also result in a pass; syntactic validity is not semantic validity.

**Observed counts:** checked all 5,634 stored records in each verdict
condition: zero unresolved failures in either. E14's complete 18,027-text
normalization pass records 21 repaired calls and zero fallbacks. The 135
additional typed calls record three repairs and zero fallbacks. These are
full-pass counts, not sums of the possibly overlapping displayed cohorts.

**Action taken:** replaced the clarification note with this policy and counts.

**Evidence:** `fol_detector/normalize.py::llm_json_call`,
`normalize_llm`, `_parse_predicate_json`; `experiments/direct_verdict.py`;
`results/direct_verdict/verdicts.jsonl`, `run_stats.json`, `summary.json`;
`results/library_retrieval/normalize_stats.json`.

## Additional corrections made

| Issue | Correction and evidence |
|---|---|
| Recovery denominator | The Results sentence discussing detected E12 attacks used 26.9% = 14/52 and 30.0% = 12/40, which include misses. Changed to 28.0% = 14/50 and 30.8% = 12/39. Original all-attack percentages remain valid for their own metric; no result file was changed. Source: `results/explain_correctness.json` and `results/e12_unseen_combos.md`. |
| Hidden static specificity cost | Added original E12 FPR 34/144, including 21/65 and 13/29 attack-shaped harmless controls. Source: `results/e12_unseen_combos.md`. These differ from later E15's 33/144. |
| Different normalization passes | Added the explanation-pass OPI/InjecAgent detected counts 409/409 versus later E15 410/413. E12's 141 versus 142 was already disclosed. |
| Scope of 439 mismatches | Made explicit that this pooled figure includes enhanced InjecAgent and secondary model-labeled E4 analyses, beyond the three main semantic-table rows. Source: `results/explain_correctness.md`, `experiments/explain.py`. |
| Failure mechanism overstated | Qualified the claim that an empty set proves extraction failure rather than vocabulary limits. Strategy labels are attacker descriptions; the replays support an interpretation, not a mechanistic proof for every rewrite. |
| Unreported task-aware results invoked | Replaced a broad reference to “our task-aware results” with the 28/114 saved-attack replay actually reported in the paper. |
| Baseline operating rules omitted | Added classifier thresholds, Prompt Guard's jailbreak-only setting, embedding threshold policy and truncation limits. These are methodological qualifications, not new comparisons. |
| Statistical description too broad | Clarified that E15 reports split means rather than F1 bootstrap intervals, paired tests use distinct-input cohorts, and E15 p-values are unadjusted secondary comparisons. |

The supplement is separate from `main.tex` to avoid silently expanding the
conference paper with a large appendix before its page budget is established.

## Files and layout findings

- `experimental-design.tex` is unused and concerns a different AgentDojo
  denial-reason experiment, not TINT. It includes unrelated model lists,
  scenario references and tables. Preserved as exported; never include it.
- `SCITEPRESS.sty` defines `abstract` as stored title material and its
  `maketitle` invokes `twocolumn`. Therefore abstract-before-title and the
  resulting two-column body are intentional with this style.
- `booktabs` is loaded twice without differing options; harmless redundancy.
- All three red clarification notes were source text, not external UI comments.
  The ZIP cannot establish whether additional comments remain only in Overleaf.
- The author field is anonymous. No external submission or artifact release
  was performed. Original source disclosure is preserved pending an author
  determination of the full assistance scope.

## Literature verification and remaining decisions

Checked the primary abstracts of [AlignSentinel](https://arxiv.org/abs/2602.13597),
[IntentGuard](https://arxiv.org/abs/2512.00966) and
[Beyond the Verdict](https://arxiv.org/abs/2609.05535). The first supports the
attention-based aligned/misaligned/non-instruction description; the second
supports intent elicitation and an adaptive evaluation; the third is explicitly
a visual guardrail study, so the paper uses it as motivation for evaluating
evidence separately, not as the same experimental protocol. This limited
check does not verify every comparative claim in the related-work table,
all author metadata, conference page ranges or product-release statements.

Before submission the authors still need to establish the target edition and
page limit, whether supplementary prompts are accepted, and the precise
AI-assistance disclosure. Existing repository records include code/analysis
assistance and guided human review, so describing assistance only as wording
and organization may be incomplete. No venue-policy claim has been made.

The imported original compiles to 14 pages. Page count after edits, build
warnings, citation integrity and visual checks are recorded in the validation
receipt accompanying this review. A successful build does not establish venue
format compliance or scientific validity of every claim.

## Subsequent submission-rule check

See [submission follow-up](submission-checklist-oct19.md): official ICAART 2027
limits and AI-use requirements were subsequently checked before the GitHub
push. The extracted main-PDF count is approximately 53,230 non-whitespace
characters, above the 50,000 regular-submission maximum. Those new findings
supersede the earlier statement that venue rules were unchecked.
