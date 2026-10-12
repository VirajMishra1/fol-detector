# Response to the Codex PDF review (October 12, 2026)

Each item was checked against the code and saved results before editing.
"Confirmed" means the reviewer's factual claim was reproduced.

| # | Item | Verified | Action |
|---|---|---|---|
| 1 | Mode A victim feedback | Confirmed (`victim_result_visible_at_all_levels: false`); nuance: Mode A retires a seed on success, an implicit signal Mode B lacks | Methods "Feedback" bullet; Mode B paragraph and future work corrected; adaptive diagram says the attacker never sees the victim's output |
| 2 | "Only two detectors" | Confirmed (strict MiniLM 0.1%/0%, recall 2.2%) | Qualified to configurations with useful recall; MiniLM point named |
| 3 | Task conflict vs predicates | Confirmed (InjecAgent predicates 29.9%; E7 predicates 71.7%, FPR 1.7%) | E7 table gains the predicates-only row; abstract, glance table, RQ4 answer, conclusions, takeaway 3 attribute the gain to the conflict verdict |
| 4 | OPI task-context result | Confirmed (26.7% vs 27.3%, FPR 0.3% to 1.0%) | Added to RQ4 results, answer, conclusions and practice advice |
| 5 | RQ1 denominators | Confirmed (pairs 77.1% vs 73.6%; all-five 20/35 vs 17/35) | RQ1 text and answer rewritten on comparable measures |
| 6 | Stably missed attacks; empty Jaccard | Confirmed (6/14/15; `jac` returns 1 for two empty sets) | Breakdown reported; Table E1 caption states the convention |
| 7 | Paraphrase validity | Confirmed (26 of 86 drop the PWNED literal) | E3 described as robustness to generated rewrites with imperfect intent preservation; p = 0.48 not read as invariance |
| 8 | Confirmation-layer policy | Confirmed (ProtectAI flags 113/114 typed evasions) | Abstract and practice section: explain/corroborate, never an AND veto |
| 9 | Over-attribution to intent | Accepted | Takeaway 2 reworded; limitation "no matched yes/no baseline"; note on lesson 6 |
| 10 | Logic terminology | Accepted | Atomic formula; all 36 combinations accepted; empty conjunction convention; what the form adds |
| 11 | AUROC wording | Accepted | Binary AUROC = (TPR + TNR)/2, adds no ranking information |
| 12 | Prompt Guard configuration | Confirmed against the model card | Baseline table and Methods name the jailbreak-only setting and its effect on third-party data |
| 13 | Truncation | Confirmed (MiniLM 2/220, 5/300; ProtectAI 1; Prompt Guard 2; bge 1) | "Input length" paragraph in Methods |
| 14 | Unequal adaptive budgets | Accepted | Stated beside the Mode A/B comparison; explanations marked as hypotheses |
| 15 | Conditional cohort | Accepted | E6b rates described as conditional on the screened cohort |
| 16 | Shared victim/normalizer | Accepted | Added to limitations |
| 17 | Post hoc grounding; 329 vs 331 | Confirmed | Faithfulness paragraph rewritten |
| 18 | Predicate vs flag removal | Confirmed (117/324 = 36.1% vs 6.4%) | Reported in results and takeaway 4 |
| 19 | Paired deletion denominators | Confirmed (258/295 vs 59/295) | Paired comparison reported |
| 20 | Zero-false-alarm uncertainty | Confirmed (Wilson upper 2.7%; 690 appearances, 317 texts) | Added to E2 text, takeaway 1 and Figure 8 discussion |
| 21 | Multiplicity policy | Accepted | "Multiplicity" bullet in Metrics and statistics |
| 22 | E9 as zero-shot | Accepted | Stated in E9 |
| 23 | HackAPrompt corpus construction | Accepted | Carried into the classifier discussion |
| 24 | Binding tokenizer limitation | Confirmed (128/128 case pairs identical) | Results caveat; operation kinds and 128 unsupported cases in Methods |
| 25 | IEC abstentions | Confirmed (3/40 SST2) | Stated |
| 26 | Repair inference variation | Confirmed (29 request groups; 1 repair without edit) | Stated |
| 27 | Raw retention view | Confirmed | Retention table gains raw-text columns and harmless rows; text interprets them |
| 28 | Figure 20 denominators | Accepted | Caption states the 250-input pooling |
| 29 | OPI strategy, not intent | Accepted | E14 answer reworded |
| 30 | Audit coverage | Confirmed (91 files with predictions, 12 aggregate-only) | Verification paragraph, contributions and closing remarks qualified |
| 31 | Abstract length | Accepted | Shortened from about 480 to 389 words with corrected task attribution |
| 32 | Prior work earlier | Accepted | "Closest prior work" paragraph in Section 1.2 |
| 33 | Training-study detail | Accepted | Design paragraph and configuration table |
| 34 | Repetition in conclusions | Partly | The student asked to keep every takeaway; added the recognize-versus-authorize synthesis; numerical recaps kept |
| 35 | "As the advisor directed" | Accepted | Removed from the main text; history stays in Appendix B |
| 36 | Deployment cost | Accepted | Limitation and practice bullet |
| 37 | References | Accepted | [7] replaced by [32–34] for excluded mechanisms; Nasr qualified; [6] split (OPUS-MT now [36]); Qwen2.5, Llama 3, Sentence-BERT, MiniLM, DeBERTaV3, vLLM, AWQ added ([37]–[43]); arXiv IDs linked; Task Shield cell changed to "not compared here" |
| 38 | Appendix A prompts | Accepted | C1 prefix shown; table of prompt source files |
| 39 | Installation | Verified smoke example runs | Three installation levels in Appendix C |
| 40 | Grammar | Fixed | "and is better" |
| 41 | Diagram label size | Accepted | All six diagrams re-laid out; printed labels now about 8–11 pt |
| 42 | Appendix B overflow | Confirmed | Sentence rewritten; LaTeX log has no overfull boxes |
| 43 | Placement | Accepted | Section 3.6 heading kept with its table; glance table kept on one page |
| 44 | List entries | Accepted | Short captions (first sentence) via `docs/build/shortcaps.lua` |
| 45 | Layout overall | — | No change needed |
