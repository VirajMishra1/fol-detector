# Resume checkpoint — October 12, 2026 (evening)

## User decisions (this session)
- Close the honors-proposal gap with E14 (attack library + family retrieval). ICDS is fine.
- Title now: "Typed Intent Normalization for Prompt-Injection Detection: Specificity,
  Composition, and the Limits of a Closed Vocabulary". Open to a better, simpler one.
- Keep the Markdown → PDF build (`scripts/build_thesis_pdf.sh`).
- Exploratory studies (IEC, authorization/intervention, logic training, permission binding,
  retention x2, quotation follow-up, quotation transfer, v2) get proper Methods + Results
  coverage, possibly their own section, each with WHY it was run. Do not hide them at the end.
- Abstract: follow the advisor's framing (specificity / composition / explanations / task awareness /
  honest limits). Do NOT lead with or compare against tuned ProtectAI raw F1.
- Simple English, no jargon. Many figures, tables and flowcharts. Verify every number against `results/`.
- Structure: docs/thesis/thesis-blueprint-oct12.md (Abstract, Objective, Task & Data, Methods,
  Results, Limitations, Supporting Literature, Conclusions, References, Appendices).

## In flight
- E14 job 56294298 (`scripts/icds_library_retrieval.slurm`): plan `docs/library-retrieval-plan-oct12.md`
  and code `experiments/library_retrieval.py` committed before running (resumable).
  Output: `results/library_retrieval/summary.md`. Log: `results/slurm-library-retrieval-56294298.out`.
  If it failed, resubmit: `sbatch scripts/icds_library_retrieval.slurm` (normalize appends; resumes).

## Number verification done so far (all match results/ files)
E1, E2 five-split, matched FPR, E3 auto, E3 human, E4, E5, E7, E8, E9, E10, E11, E12, bge, OPI,
InjecAgent (+enhanced), PromptSleuth no-parent, PS-Bench, explanation correctness/faithfulness,
combinations, E6b Mode A/B summaries, mitigations, capitalization sensitivity, collisions, v2 dev.
New facts the old draft missed: on OPI the keyword list (40.0%) beats llm_lf (27.3%) at 0% FPR;
llm_lf catches only 7.6% of InjecAgent "Physical Harm" attacks.
Still to verify: Mode A transfer (1/114 ProtectAI, 6 Prompt Guard) and strategy counts
(61/27/25) from `results/e6b_main_v1/attempts.jsonl`; v2_final table; exploratory study numbers.

## Next steps
1. Read E14 summary; add to Results (RQ2/RQ3) and Appendix B conformance.
2. Build figures (scripts/make_thesis_figures.py) from saved results.
3. Write the new thesis as docs/thesis/thesis.md (keep thesis-draft.md and advisor package untouched).
4. Python: use `.venv-oct11/bin/python` (conda env `.conda_envs/fol` destroyed by scratch purge).
