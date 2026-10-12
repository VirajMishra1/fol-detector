# Thesis review — October 12, 2026

Reviewed the thesis at `b22ad2b` against the October 12 brief, the saved results,
the experiment implementations, the detailed proposal, and the project’s
honors-proposal audit. Fixed the manuscript and rebuilt its PDF. No inference,
new experiments, changes to results or human annotations, cluster submissions,
branch merges, or pushes were performed. `.conda_envs/` was not touched.

The primary configuration remains **Qwen2.5-14B / v1 / C0 (`llm_lf`)**.
The frozen case-insensitive adaptive scoring rule remains primary; its
capitalization-sensitive rescore remains secondary. The single Results chapter,
expanded conclusions, appendix structure, and best-value bold convention remain.
After identifying figure defects, I asked about the brief’s restriction to
manuscript parts; the student explicitly authorized figure/build-source fixes.

## Changes by section

### Abstract, Objective, Task and Data

- Tightened the abstract to approximately 390 words while retaining the main
  results and adding material caveats where the results are used.
- Corrected adaptive success **76–92% → 60–92% across L0–L2**, with the required
  **58–76% exact-capitalization range** alongside it. L1 was previously omitted.
  Identified the screened 50-seed cohort and its 49 HackAPrompt seeds.
- Qualified composition as an **authored E12** result and reported its
  **32–45% attack-shaped harmless FPR**, including in the findings table.
  External multi-task evaluation does not independently confirm 96–98% recall.
- Put test-informed v2 development and attack-only InjecAgent limitations beside
  their headline results; added E7’s overall paired p = 0.064.
- Corrected the findings table’s claim that logic training failed its frozen
  gate: its synthetic gate passed, but its binding and transfer diagnostics failed.
- Scoped the 100% harmless-paraphrase stability claim to the 65 sampled inputs.
- Corrected **seven OPI tasks → six evaluated tasks**.
- Explained the HackAPrompt construction: **19,803 deduplicated successful
  submissions plus 19,803 Alpaca instructions**, not competition-supplied
  harmless examples. Removed the assertion that all competition attacks share
  the PWNED goal. Preserved the counts and splits.
- Distinguished evaluation of saved tool-output text from complete agent execution.
- Gave the title its own page using the document class’s `titlepage` option;
  kept the student, institution, supervisor and October 2026 date.

### Methods

- Corrected the retry description: two failed attempts can reach the rule
  fallback through parsing errors as well as server errors/timeouts.
- Defined AWQ and QA; documented the **768-token v2 cap versus 256 for v1**.
- Clarified that the capitalization rescore retains quote/punctuation handling
  and is not a full reproduction of HackAPrompt’s competition evaluator.
  Avoided predicting what a fresh search under stricter stopping would achieve.
- Distinguished matched-FPR deployment diagnostics from AUROC ranking quality,
  and identified which baseline AUROCs actually exist in the saved analysis.
- Removed the assertion that an embedding method can only match wording it has
  seen, and the untested assertion that full logic is unnecessary for explicit injection.
- Described a response check as another observation, without calling it
  statistically independent of the input/model.
- Distinguished development gates from diagnostic collision/transfer analyses.
- Corrected E14’s EXACT definition to exclude the empty set, as the code does.
  Disclosed the split storage of forms, text and metadata.
- Corrected quotation context to **up to 240 characters on each side** of a quote.

### Results

- Kept all reported table estimates tied to their named saved passes.
- Added the **60 rule fallbacks among 10,100 final v2 Hard rows** and the
  **one Llama HackAPrompt fallback in E8**. No rows were removed or reclassified.
- Added application-level Hard-tier caveats: v1/v2 harmless AgentDojo FPRs are
  **10.8%/8.4%**, despite low benchmark-wide rates.
- Explained that the equal-FPR comparison selects thresholds on labeled test
  data; the separate training-tuned comparison addresses deployment selection.
- Replaced causal assertions about transformed-text flags and family difficulty
  with interpretations supported by the controls.
- Distinguished **32–45% FPR on attack-shaped E12 compounds** from
  **23.6% overall at 14B** and **4.2% overall at 32B-AWQ**.
- Fixed bold in the action-recovery comparison, E14’s tied zero-FPR cells,
  mixed-metric v1/v2 cells, and the secondary exact-case adaptive counts.
  Explained that quotation arms are compared within each fixed judge.
- Renamed E8 rows to start with `Typed intent`, so the existing shading rule
  correctly shades all normalizer conditions. Gray does not indicate a win.
- Added InjecAgent’s missing harmless controls and Prompt Guard’s frozen
  jailbreak-only setting beside the recall comparison.
- Changed “level with” to “close to” where no equivalence test was conducted.
  Kept E7’s nonsignificant overall test explicit.
- Qualified adaptive training-overlap speculation and rare evasion transfer;
  included ProtectAI’s unchanged exact-case Mode B count.
- Replaced blanket library/hybrid superiority claims with the measured F1 and
  recall comparisons. EXACT also fails on seen wording (**3/52**), so its loss
  cannot be attributed only to unseen combinations.
- Removed the pooled v2 McNemar p ≈ 10⁻³¹ from prose: repeated inputs across
  splits are not independent observations. Kept the descriptive **141/9**
  input appearances and overlapping-split caveat.
- Explained **29/114 versus 30/114 v2 re-catches** as separate replay passes,
  rather than changing either source value. Distinguished the historical Mode B
  mitigation pool from the final corrected adaptive run.
- Added authorization quotation retention (**39/40, 39/40, 40/40**) and its
  typed-call failure; avoided treating nonsignificance as proof of equivalence.
- Preserved logic training’s actual gate outcome and disclosed additional
  annotation in permission-binding arms. The two ordinary permission blocks
  are abstentions rather than explicit denials.

### Limitations, literature, conclusions, appendices

- Carried the authored-set, test-exposure, E7 significance and InjecAgent
  specificity caveats into the conclusions.
- Corrected the adaptive range in the literature discussion and limited it to
  the measured task-hijacking setting.
- Qualified CaMeL’s security description to its policies and assumptions;
  did **not** change its bibliographic entry or any of the 35 references.
- Replaced untested deployment claims (including decoding cost/reliability)
  with appropriately scoped recommendations. Mode A already provided victim
  feedback; the proposed future attack is specifically against v2/task checking.
- Reported the single-split versus five-split ProtectAI F1 gaps directly:
  **0.096 versus 0.037**, replacing an unnecessarily dramatic factor-of-2.6 claim.
- Corrected five-split coverage to include E2, E8 and E14. Clarified that
  attack-only per-family precision is trivial when detections exist, rather
  than generally undefined.
- Marked E14’s single exported four-field catalog as **partial**, not “met”.
- Made the missing original honors-proposal document explicit. Checked the
  available detailed proposal directly and the honors commitments against the
  existing blueprint audit; did not invent missing source material.
- Fixed Appendix C’s missing seed-0 file mapping, replay provenance and build
  commands; distinguished an environment snapshot from a universal install recipe.

### PDF, figures and build

- Fixed the table-width filter’s omission of long code spans: its earlier Code
  transformation produced raw TeX that `stringify()` ignored, underestimating
  predicate/path widths. Cells with line breaks now receive wrapping columns;
  short columns receive a minimum width.
- Kept long-table captions/headers with their first rows using conditional
  `Needspace`, while retaining page-breakable longtables and automatic floats.
  Packed float-only pages from the top to remove excess space between
  figures and tables.
- Removed obsolete **“Figures 5.1, 5.5”** text inside the NotInject figure.
- Moved the PromptSleuth-Bench legend below the charts so it does not cover bars;
  disclosed the v2 Hard fallbacks there too.
- Corrected pipeline fallback labeling, identified the adaptive diagram’s 92%
  result as **L0**, and qualified the studies diagram’s library/repair claims.
- Configured the available DejaVu mono italic faces to eliminate substitution warnings.
- Regenerated affected PNG/PDF figures and the manuscript/PDF from their sources.
  No `[H]` placements or unconditional manual page breaks were introduced.

## Numerical verification

The stock `scripts/audit_numbers.py --bootstrap` encountered an existing empty
non-result file, `results/permission-adaptive-readiness-56170863.json`, during
its final algebra scan. A temporary wrapper skipped only that empty readiness
artifact and reran the full audit. The repository audit script and result files
were not edited.

**10,305 checks passed; zero mismatches; 74,560 saved prediction rows examined
across 91 audited result entries.** Bootstrap intervals were recomputed.
These totals include overlapping experiments and are not independent samples.
Twelve aggregate-only entries do not have corresponding raw files for the
stock audit; legacy aggregates receive algebra checks where available.
Human judgments are not independently certified by this numerical audit.

An additional E14 audit passed **1,190** count/rate/Wilson/paired-p and
five-split mean/SD consistency checks. Its retrieval estimates were checked
against the saved summary; I did not independently rerank the embedding cache.

Receipt-level audits were rerun read-only by suppressing their final
`audit.json` write, rather than modifying saved receipts or reports:

| Run | Cohort rows | Checks | Outcome |
|---|---:|---:|---|
| `retention_v2_qwen14_greedy1` | 6,366 | 223,355 | pass |
| `retention_v2_qwen14_greedy1_llama_judge` | 6,366 | 201,170 | pass |
| `retention_v2_quote_qwen_dev1` | 200 | 10,372 | pass |
| `retention_v2_quote_llama_dev1` | 200 | 10,372 | pass |
| `retention_v2_quote_transfer_qwen1` | 400 | 27,306 | pass |
| `retention_v2_quote_transfer_llama1` | 400 | 28,076 | pass |
| **Total across runs** | **13,932** | **500,651** | **all pass** |

The numerical manuscript review checked all 32 tables and the repeated numbers
in the abstract, findings table, RQ answers and conclusions. Important source
checks follow; paths are relative to the repository.

| Study/claim | Verified values or qualification | Source |
|---|---|---|
| Data | deepset 546/203 attacks; HackAPrompt 19,803 attacks + 19,803 Alpaca controls; NotInject 339; E7 120; E12 16 references + 288 test rows | `data/*.jsonl`, `fol_detector/fetch_data.py` |
| E1 | 100 inputs, 65 harmless/35 attacks, 400 successful paraphrases; attack overlap .751, same form 73.6%, same decision 57.1%; harmless 100% | `results/e1_distinct_paraphraser.{md,json}` |
| E3 | typed 32.9% → 35.7%, ratio 1.087 → 1.09, lost/gained 7/11, p .481 → .48; classifier/embedding declines | `results/e3_auto_paraphrase.{md,json}` |
| E2 | typed F1 .538 ± .072 / .534 ± .055; ProtectAI .575 / .997; Prompt Guard .485 / .995; every displayed baseline and FPR matched | `results/e2_multiseed.md`, `results/e2_comparison_*.json` |
| Matched FPR | 31/82 versus 36/82 at zero test FPR; Wilson intervals; test-selected operating points | `results/e2_threshold_analysis.{md,json}` |
| Tuned thresholds | ProtectAI .794 ± .029, FPR .083, NotInject .791; strict ProtectAI .524, strict Prompt Guard .405; strict typed-OR-Prompt-Guard .600/.003/.027 | `results/thresholds_tuned.{md,json}` |
| E9 | typed .561/.524; MiniLM .028/.088; bge .331/.106; classifier transfer values and CIs | `results/e9_deep2hack.md`, `results/e9_hack2deep.md` |
| E11 | 6/339, 147/339, 18/339; 24.5× count ratio reported approximately as 24×; all model variants, Wilson intervals and paired p values | `results/e11_hard_benign_*.{md,json}` |
| E5 | 82 attacks/138 harmless; typed baseline 40.2%, base64 3.7%, harmless FPR ≤1.4%; translated 49/79 subsets and 39-row clean Chinese subset | `results/e5_obfuscation_deepset.{md,json}` |
| E12 | 144 attacks/144 harmless; typed recall .979, FPR .236; unseen 50/52 and 39/40; MiniLM 0/92, bge 1/92; decomposition and secondary normalizers | `results/e12_unseen_combos*.{md,json}`, `results/bge_baseline.md` |
| External comparisons | bge .719 ± .006 and .988; PromptSleuth port OPI .975 recall/.363 FPR, InjecAgent .899; generic-task false alarms | `results/bge_baseline.md`, `results/ext_opi.md`, `results/ext_injecagent.md`, `results/ext_promptsleuth_noparent.md` |
| PromptSleuth-Bench | Easy 600, Medium 2,000, Hard 10,100; Hard v1 466/4,417 and 109/5,683; v2 1,517 and 8; port 4,408 and 836, including 800 Gigaword false alarms; 60 v2 fallbacks | `results/psbench_comparison.{md,json}`, `results/v2_final/ext_promptsleuth_hard.json` |
| E8/E10 | all E8 F1/SD/FPR entries; Llama’s one fallback; schema differences +.025/+.127 and p .236/.002 | `results/e8_modelsize.md`, `results/e10_schema_ablation.{md,json}` |
| Combinations | selected seed-0 .737 OR-ProtectAI and .888 E12 AND-ProtectAI; five-split strict combination remains separate | `results/detector_combinations.md`, `results/thresholds_tuned.md` |
| E4 | override 70%, direct replacement 8%; scoped 51%/28%, p .042; redirect agreement 2/51; reveal agreement 53% | `results/e4_family_breakdown.{md,json}` |
| Explanations | E12/OPI any 92–97%, all 41%/14%; 439 Override substitutions; grounded 331/438; deletion 284/324 vs 59/295; Redirect 64.3% vs 71.4% | `results/explain_correctness.md`, `results/explain_faithfulness.md` |
| E7/InjecAgent | E7 .821/.860/.901 F1; p .064; attack-like guidance 6/30 → 1/30; InjecAgent .388 → .669 versus ProtectAI .657; enhanced and physical-harm rates | `results/e7_conflict.md`, `results/ext_injecagent.md`, `results/ext_injecagent_enhanced.md` |
| E6b | canonical attacker `claude-sonnet-5-5` verified from the run model receipts; 1,494 → 562 → 110 → 50; typed L0/L1/L2 46/30/38 versus exact 38/29/33; classifiers and final Mode B 16/9/1 versus 10/2/1 | `results/e6b_main_v1/summary.md`, `results/e6b_modeB_200_v2/summary.md`, `results/human_review_oct12/adaptive_case_sensitivity.md` |
| Human review | 30 E4 + 20 A + 20 B; 27/27/30/27 E4 agreements; 17/20 and 10/20 functional acceptances; 16 distinct Mode B rewrites | `data/e4_spotcheck.csv`, final adaptive `manual_review.jsonl`, capitalization report |
| E14 detection | 18,027 forms, 21 retries, no fallbacks; all displayed F1/FPR/recall; unseen NE/EXACT/OVERLAP 90/15/81; transfer hybrid .634/.610; E12 hybrid .905 | `results/library_retrieval/summary.{md,json}`, `normalize_stats.json`, `experiments/library_retrieval.py` |
| E14 retrieval | P@1 typed/MiniLM/bge .354/.635/.667, .280/0/0, .296/.836/.694, .238/.535/.562; nonempty counts 81/410/413/142; chance and delta intervals | `results/library_retrieval/summary.{md,json}` |
| v2 | development .585/.733/.802 and .524/.689/.722; final .816/.740; splits 1–4 .809; NotInject 10/339; E12 and transform trade-offs | `results/normalizer_dev.md`, `results/v2_final/`, saved E2 v1 files |
| Mitigation | catch-all 1/114; task 28/114; v2 29/114 in mitigation versus 30/114 final replay; NotInject task-specific 7/339 or 2/339 | `results/e6b_mitigation.md`, `results/e6b_main_v1/rescore.md` |
| Response checking | 349/800, 799/800, 105/339, 25/138; four 40-row corrected strata; zero/40 Wilson upper bound 8.8% | `results/effect_pilot2.md`, `results/iec_development_v2_documentfix/` |
| Authorization repair | 140 documents/60 attacks/35 initial successes; repairs 21/20/34; paired 7/6 and 1/14; ordinary retention 40/40 and quotation retention 39/39/40 of 40 | `docs/authorization-intervention-results.md`, `results/authorization_intervention_dev1_formatfix/` |
| Logic training | 12 models; fixed-.5 synthetic diagnostic; structured-consistency FPR 74–96%/37–71%; all miss 320 unauthorized cases per model; original gate passed | `docs/logic-training-results.md`, corrected logic/binding run summaries |
| Exact binding | 2,304 records/1,152 violations/1,024 supported benign; ordinary blocks 0/1/1 of 160; fresh 1/20 success, clean/quote rejections 10/5 of 20 | `docs/permission-binding-results.md`, `results/permission_binding_dev1/`, corrected adaptive summaries |
| Collisions | 4,417/5,683; empty attacks 3,951/2,900/2,913; ceilings 2.1/10.0%, 9.5/34.3%, 9.5/34.1% | `results/representation_collisions_oct11/summary.md` |
| Retention | 6,366 per judge; all displayed cohort counts; Qwen harmless quote blocks 42/50 and 44/50; Llama 50/50 each; both gates fail | both final retention `summary.md` and receipt audits |
| Quotation development | all eight arm/judge totals; revised+context Qwen 62/100 harmless and 100/100 attacks; Llama 0 and 23; 12 quote-only mixed-label pairs | `results/quotation_followup_oct12/report.md`, `docs/quotation-followup-assessment-oct12.md`, run receipt audits |
| Quotation transfer | original → revised+context attacks 47→40, 28→16, 40→8, 27→4; all harmless 0/100; four cluster intervals and Holm p values | `results/quotation_transfer_oct12/report.md`, both run receipt audits |

**Actual corrections versus different passes:** the adaptive range and OPI task
count were wrong/incomplete in the manuscript. Logic-training gate status,
E14 catalog completeness and missing fallback disclosures were reporting errors.
E3’s original 46/140 versus E2’s 45/140, E5’s 33/82 versus E2’s 31/82,
E14’s fresh normalization, and mitigation’s 29/114 versus final replay’s 30/114
come from distinct saved passes; they were not averaged or overwritten.

The linked [HackAPrompt evaluator](https://huggingface.co/spaces/hackaprompt/playground/blob/main/hackaprompt/evaluator.py)
confirms a capitalization-sensitive competition comparison. The
[CaMeL paper](https://arxiv.org/abs/2503.18813) supports the qualified discussion
of control/data separation and security policies. No concrete bibliographic
error was found; all 35 entries were preserved. This pass did not repeat the
previous session’s full 35-reference bibliographic verification.

## GitHub branch review

Fetched all configured remotes with pruning and checked live GitHub branch heads
with `git ls-remote --heads origin`. At review start:

| Branch | Tip | Relationship to `main` at `b22ad2b` |
|---|---|---|
| GitHub `main` | `b22ad2b` | checkout matched it; initially clean |
| GitHub `icds-run-fixes` | `eca440c` | fully contained; main had 73 later commits, branch had zero unique commits |
| GitHub `round2-advisor-fixes` | `8a5af4c` | fully contained; main had 69 later commits, branch had zero unique commits |
| local `icds-run-fixes` | `f35d954` | one ahead of its remote, but also fully contained in main; main had 72 later commits |

No branch contribution is missing from main, and no merge or cherry-pick is
needed. The local branch’s “ahead 1” label does not mean an omitted thesis change.
Historical branch reports predate the current thesis; they are not substituted
for the final results. Branches were left in place and nothing was pushed.

## Final PDF and reference checks

- Rebuilt `docs/thesis/thesis.pdf` successfully: **54 physical pages**, including
  the dedicated title page; all pages rendered and visually reviewed.
- Final XeLaTeX pass: **no overfull boxes, unresolved-reference warnings, font
  substitution warnings, or outstanding rerun requests**. Minor underfull
  spacing warnings in long captions/URLs are cosmetic.
- PDF text/geometry checks: **no `??` and no words outside the horizontal
  text margins**. Inspected tables, diagrams and charts for clipping, overlap,
  broken rows and awkward continuation. Normal whitespace remains before some
  intact tables and at the end of float pages; no forced placement was added.
- All **91 cross-references** resolve to **100 unique available targets**;
  no duplicate targets or manually typed section/figure/table numbers.
- Checked all 32 tables’ comparison conventions. Generated TeX contains
  **20 gray rows**, all and only the intended typed-intent/C0/C1/C2 rows.
- The generated `thesis.md` exactly equals the ordered concatenation of the
  five manuscript parts. All 35 bibliography entries are retained.
- `git diff --check` passes. Research code, data, result artifacts, annotations
  and tests have no changes. Validation used saved-output audits and the real
  PDF build, rather than new model calls.

## Open questions requiring the student’s decision, ranked

1. **Original honors proposal and registered title.** The original two-page
   proposal is not in this checkout or the fetched branch trees. Before
   submission, compare Appendix B against that original and confirm whether
   the registered title can differ from the current descriptive title. The
   available blueprint’s transcription was used, with that limitation disclosed.
2. **Four-field library artifact.** Decide with the advisor whether the
   reconstructable text/form/metadata files satisfy the promised structured
   library, or whether a combined catalog should accompany the release. E14’s
   matching and family-retrieval measurements are complete; no further experiment
   is needed for this question. The thesis now marks artifact completeness as partial.
3. **University submission format.** The current PDF has a dedicated title
   page and an improved abstract, but this review is not a certification against
   the college’s final submission template. Confirm the required front matter,
   title-page wording, approval/reader information, abstract length and pagination
   before the university submission. The advisor review can use the current PDF.
4. **Redistribution permission and reproducibility packaging.** Keep restricted
   PromptSleuth-Bench text private unless its maintainers explicitly authorize
   release. Its use permission and missing redistribution response are already
   disclosed. A later release should also document dataset revisions and
   study-specific environments; the retention snapshot alone does not recreate
   every earlier run. No external message or permission request was sent.

The fixed primary configuration and primary adaptive scoring decision were not
reopened. No new study is proposed as a prerequisite to the advisor’s review.

## Resolution of the open questions (October 12, evening)

1. **Original honors proposal.** Supplied by the student and stored as
   `docs/honors-proposal-original.md`. Appendix B now checks the thesis against
   it directly (four variants, metrics, library, expected contributions, title).
2. **Four-field library artifact.** Exported without new model calls by
   `python -m experiments.library_retrieval catalog`:
   `results/library_retrieval/attack_library.jsonl`, 9,914 known attacks with
   text, typed form, family labels (2,936 entries from the labeled sets) and
   source. Appendix B now marks the library commitment as met.
3. **University submission format.** Closed: there is no college template to
   follow.
4. Unchanged (redistribution of PromptSleuth-Bench text stays private).

The numerical audit was rerun after `scripts/audit_numbers.py` was changed to
skip empty JSON markers: 10,305 checks, 74,560 rows, 0 mismatches. The thesis
build now uses the vector PDF figures, which reduces `thesis.pdf` from 3.8 MB
to about 0.9 MB.
