# Final review before professor feedback — October 19, 2026

> Latest update: the author requested a fuller review draft without a length
> target and inclusion of Claude Code in the disclosure. The current draft
> restores the original Introduction, expands Discussion and Conclusion,
> and builds to 15 pages, approximately 56,176 non-whitespace characters,
> with 37 cited bibliography entries. Earlier 13-page/49,217-character
> figures below document the prior condensed checkpoint.

## Fuller final draft requested by the author

The professor's original Introduction is restored verbatim. Its fuller
motivation, three research questions, results overview, and explicit
contribution list provide useful context for reviewing the paper. The
Discussion restores the original emphasis on what an operational semantic
interface adds, why representability and adversarial extraction differ,
and how task relevance differs from authority. It also explains the limits
of combining detectors and the need to evaluate downstream task utility.

The expanded Conclusion reconnects the question to the three principal
findings, states the concrete InjecAgent comparison and semantic-recovery
limits, explains the static/adaptive distinction, and identifies direct
next tests. It retains the qualifications concerning the single Qwen
configuration, prompting confounds, coarse semantic labels, and conditional
adaptive cohort. The original's categorical explanation of every adaptive
failure was not restored: the evidence supports an interpretation rather
than proving the cause of each evasion. Unreported E7 and local PromptSleuth
results were not reintroduced.

The assistance disclosure now names ChatGPT, Codex, and Claude Code, with a
citation adjacent to each name. The author confirmed Claude Code's inclusion.
The added Claude Code reference uses Anthropic's official product page:
https://claude.com/product/claude-code. The year denotes use/access in 2026,
not a claimed release date. The experimental attacker remains separately
specified in Methods; its identity is not the assistance-tool citation.

“OpenAI, 2026a,b” was standard bibliography disambiguation of the ChatGPT and
Codex entries, not a model version. Separate citations beside the tool names
now make their mapping explicit. Adding Claude Code similarly distinguishes
Anthropic's assistance-tool entry from the experimental model entry.

All four graph PDFs, the diagram source, and both figure-layout snippets are
byte-for-byte identical to their counterparts in `ICAART_TINT.zip`. Figures
may move between pages as text reflows; no plots, values, axes, or captions
were edited. Table reporting clarifications from the preceding review remain.
The added `needspace` package keeps the Conclusion heading with opening text.

Both entry points compile with matching extracted PDF text. All three
prompt templates still match the implementation, all 34 labels resolve,
and all 37 citation keys resolve. No new experiments or result edits were
performed. The reviewer draft's length is recorded rather than optimized,
as explicitly requested by the author.

## Prior condensed-draft review record

## Assessment

The paper is ready to send to the professor for substantive review. Its
strongest defensible contribution is a joint empirical evaluation of decision
quality, action recovery, and adaptive evasion for a fixed semantic interface.
It does not establish a superior detector, a pure causal effect of structured
output, or a generally robust defense. The revised wording makes those
boundaries explicit while retaining the headline findings.

This pass read every active section, all four tables, the diagram and figure
captions, and inspected rendered pages. It checked the affected statistical
claims against saved results and scoring code. It did not rerun inference,
independently annotate the datasets, repeat every earlier primary-source
bibliography check, or validate deployment security. The previous literature
verification is documented in `citation-verification-oct19.md`.

## Changes and reasons

1. **Checkpoint typography.** Replaced the fully justified checkpoint paragraph
   with a compact left-aligned block. The full model identifier and 40-character
   revision remain unchanged and copyable. The revision appears intact in the
   extracted PDF text. This fixes stretched word spacing without shrinking
   the entire paragraph or altering template margins.
2. **Contribution and causal wording.** Made the three contributions concrete
   in the Introduction. Replaced phrases implying that typed output alone
   causes the measured differences with descriptions of the tested prompting
   conditions. The matched prompt changes wording and hardware as well as
   output format, so this is a comparison of configurations.
3. **Input context.** Stated that the same-model runs use candidate text alone,
   through the model's chat template. Indirect datasets retain their original
   source setting but are not evaluated in their full original agent
   environments. The dataset caption now distinguishes these facts.
4. **Uncertainty reporting.** Table 3 now includes saved five-split F1 standard
   deviations. Methods explains that this is split variation, not repeated
   independent inference. The InjecAgent paragraph supplies Wilson intervals
   for all three conditions. Table 4 gives raw recovery counts and Wilson
   intervals for complete recovery. Removed statistical promises that were
   not reflected in the paper's actual presentation.
5. **Full E12 control accounting.** Table 3's 94 attack-shaped controls are a
   subset of 144 harmless controls. Its note now also reports false alarms
   on the remaining 50: typed 0, matched 0, plain 20. The static-results
   paragraph reports the original pass's 34/144 overall false alarms and
   34/94 attack-shaped false alarms alongside its strong attack recall.
6. **Semantic scoring definition.** Explained the gold action requirements for
   E12, OPI, and InjecAgent, including the acceptable Execute/Redirect
   alternatives for direct harm. Partial and complete recovery measure
   coverage of those requirements, ignore target correctness, and allow extra
   predictions. They therefore do not measure exact semantic correctness.
   The stricter E12 exact predicate-set result, 39/141, remains explicit.
7. **Focused mismatch evidence.** Replaced the pooled 439-mismatch example,
   which included enhanced InjecAgent and secondary model-labeled data, with
   an example checked directly on this paper's E12 predictions. Among 44
   detected E12 attacks requiring Redirect, 16 recover it and 27 predict
   Override; those prediction counts can overlap. The text distinguishes
   missing intended actions from unsupported predictions.
8. **Evidence statistics.** Named the input-level comparison as an exact sign
   test, reported its 56 ties, and specified the 5,000 input-cluster bootstrap
   resamples. Post hoc span elicitation and unlocatable quotes remain stated
   limitations. The cited visual-guardrail work is explicitly identified as
   motivation, rather than the source of an identical text-deletion protocol.
9. **Adaptive protocol.** Added the victim's task and prohibited output, the
   per-seed stopping rule, the word-limit formula, and protocol exclusions.
   Exclusions consume rounds and cannot be counted as successes. The L0
   exclusion counts are 4 for typed intent, 11 for Prompt Guard, and 27 for
   ProtectAI. Specified that the 2.5-round median conditions on successful
   searches and that the 114 rewrites pool condition-level successes over
   L0--L2. Replaced the causal-sounding failure-mechanism heading with
   “Evidence About Adaptive Failure.”
10. **Scope and limitations.** Explicitly stated that E6b does not include the
    two same-model binary verdict controls. Removed the E7 dataset row and
    local PromptSleuth baseline description, neither of which had corresponding
    results in this focused paper. PromptSleuth remains in Related Work.
    E7 experiments and results remain untouched in the repository. The
    conclusion is scoped to the tested Qwen configuration.
11. **Layout and maintenance.** Widened the semantic table's explanatory note
    to the full table width, removed a duplicate package import, and regenerated
    `v2main.tex` and both PDFs. Added `scripts/consolidate_paper.py` so the single
    file can be regenerated from current sources and the compiled bibliography.

The reductions remove duplicated interpretation and off-scope descriptions;
the three exact prompts, model/retry details, headline numerical results,
figures, and methodological qualifications remain.

## Numerical evidence checked

| Item | Saved evidence |
|---|---|
| Same-model recalls, F1 split SDs, false alarms, paired tests | `results/direct_verdict/summary.json`; `experiments/direct_verdict.py` |
| Semantic recovery numerators, denominators, Wilson intervals | `results/explain_correctness.json`; `experiments/explain.py` |
| E12 Redirect example | Read-only count over `results/e12_examples_Qwen2.5-14B-Instruct.jsonl` |
| Original E12 attack recall and harmless false alarms | `results/e12_unseen_combos.md` |
| Evidence intervention counts | `results/explain_faithfulness.json` |
| Input-level sign test and bootstrap method | `results/thesis_review_oct12/faithfulness_by_input.json`; `scripts/faithfulness_by_input.py` |
| Adaptive success, exclusions, successful-search median | `results/e6b_main_v1/summary.md`; `experiments/e6b.py` |
| Prompt identity | AST-extracted `_LLM_PROMPT`, `_MATCHED`, `_PLAIN` and schema vocabulary compared with all three Verbatim blocks |

## Final verification

- Both entry points compile successfully under TeX Live 2024.
- Both PDFs have 13 pages and identical extracted text page by page.
- pypdf extraction counts 49,217 characters excluding whitespace, including
  extracted figure text and references. This is an estimate of the venue's
  submission count, not its own counting implementation.
- All 34 labels are unique; all references and 36 citation keys resolve.
- All three displayed prompt templates match the implemented literals.
- No overfull boxes, undefined controls, or LaTeX/package warnings in either
  final log. Underfull boxes remain in some justified paragraphs and cells.
- Rendered all 13 pages and inspected the contact sheet, plus larger renders
  of the checkpoint and revised results tables. No visible clipping or overlap.
- Updated source ZIP passed integrity and content-equivalence checks.
- No saved experimental results or experiment code changed.

## Decisions for the authors

These are distinct from the completed editorial changes and need not prevent
sending this draft to the professor for feedback:

- **Assistance disclosure:** confirm the factual scope, including code,
  figures, analysis, and guided review. The present text is proposed wording.
  ICAART requests identified affected parts and tool attribution; its general
  guidance also refers to section citations and anonymous-review treatment.
  Agree on the final placement and specificity before formal submission.
- **Publication length:** current ICAART 2027 regular submissions allow up to
  50,000 non-whitespace characters, while accepted full papers have a 12-page
  base publication allowance plus up to four paid extra pages. This draft is
  13 pages. Decide whether to plan for an extra page or shorten further after
  the professor's feedback.
- **Causal and adaptive scope:** the current data cannot establish a pure
  output-format effect or an adaptive ranking against the two same-model
  verdict controls. More closely controlled same-hardware runs and adaptive
  verdict controls would be valuable extensions, not claims added through
  stronger wording.
- **Semantic validity:** more extensive independent annotation and additional
  normalizer models would strengthen generalization. The current paper
  accurately describes constructed/category-derived gold labels and guided
  review instead of presenting them as independent blinded validation.

Policy sources checked during this pass:
[ICAART guidelines](https://icaart.scitevents.org/Guidelines.aspx) and
[generative-AI policy](https://icaart.scitevents.org/AiTools.aspx).
