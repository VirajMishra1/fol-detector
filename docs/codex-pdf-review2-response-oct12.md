# Response to the second Codex PDF review (64 items), October 12, 2026

All items were addressed in `docs/thesis/parts/*.md` except 50 and 51
(Schreyer front matter, Times New Roman and title page), which the student
deferred. New computations, each committed with code before or alongside its
results:

- **E15 matched direct verdict (item 1).** Plan and code `60c4ace`, results
  `a2cf622`, `results/direct_verdict/`. Same Qwen2.5-14B asked for a yes/no
  verdict. Matched prompt: no more false alarms than the typed detector but
  lower recall on every attack set. Plain prompt: equally specific on
  deepset/NotInject and higher recall on deepset, HackAPrompt and OPI, but
  1.4% on InjecAgent (typed 39.2%) and 40% false alarms on plain E12
  compounds. Specificity belongs to the model; typing adds explanations and
  tool-output recall. Abstract, RQ2, takeaways 1, 6 and 7, the conclusion's
  "Why the trade-off arises", limitations and positioning were revised.
- **Figure 8 (items 18, 19).** NotInject is now evaluated under all five
  tuned thresholds (`results/thesis_review_oct12/notinject_all_thresholds.json`).
  The seed-0 values reproduce exactly; averaged, Prompt Guard strict is 3.5%
  (1.5–11.5%), so the typed detector is the only useful configuration under
  3% on both maps. Typed OR strict Prompt Guard: 4.6% (2.7–12.4%).
- **Prompt Guard third-party score (item 9).** The injection-or-jailbreak score
  flags 89–100% of harmless OPI, PS-Bench and E7 data and reaches 13.4% on
  InjecAgent (`prompt_guard_modes.json`).
- **Faithfulness per input (item 15).** 175 of 234 inputs favor evidence
  deletion, 3 the reverse; input bootstrap difference 67 points [62, 73].
- **Retention union view (item 55):** two full four-view tables.
- **Figures (items 52, 53, 56):** every chart redrawn at printed size (no text
  below 8 pt), file paths moved from figure captions to Appendix C, v2 drawn
  as open markers and labeled exploratory; two diagrams enlarged.

Text-only items: framing of direct vs indirect channels (3), task consistency
vs authorization (2, 24), FOL as controlled schema (4), narrower recognition,
composition, unseen, false-alarm and adaptive claims (5–8, 10, 11, 46),
incomplete vs unsupported explanations (12, 13, 14), raw-text retention and
exact checker conditions (16, 17), per-split paired E2 comparison (20), E9 vs
E14 cohorts and E9 classifiers (21, 22), C1/C2 content (23), v1 asymmetry and
v1d/v2 confounds (25, 26), v2 as exploratory (27), empty-set conventions (28),
E4 multi-label caption (29), family definitions (30), external quotation as
detection-cost check and 0/100 bound (31, 32), units table (33), committed
plans with commit IDs and the three protocols committed with their results
(34), failure handling (35), normalizer attacks (36), training settings (37),
repository tag and environment history (38), one-paragraph abstract (39),
opening and OWASP wording (40), PromptSleuth task graph and positioning table
moved to Chapter 1 (41, 42), follow-up purpose table (43), conclusion
synthesis (44), proposal references reduced (45), "no supported typed
explanation" (47), terminology (48), float order (54), figure provenance
(57), parameter counts (59), references and card revisions (60, 63), narrower
literature claims (61, 62), assisted review scope (64).

Checks after editing: number audit 10,305 checks, 74,560 rows, 0 mismatches;
PDF builds with no undefined references or placeholders (75 pages).
