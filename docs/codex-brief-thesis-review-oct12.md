# Codex brief: thorough review of the thesis (Oct 12, 2026)

The thesis is complete and about to go to the advisor (Dr. Suman Saha) for
review. Your job is a careful, thorough review pass before the student reads it
and sends it. Fix what is clearly wrong; list anything that needs the
student's decision instead of deciding it yourself.

## Where things are

- Source: `docs/thesis/parts/*.md` (01 front matter, objective, task and data;
  02 methods; 03 results; 05 limitations, literature, conclusions, references;
  06 appendices). **Edit only these.** `docs/thesis/thesis.md` is regenerated
  from them on every build.
- Build: `scripts/build_thesis_pdf.sh` -> `docs/thesis/thesis.pdf` (52 pages).
  It uses the pandoc inside `.venv-oct11` and `module load texlive/2024`.
- Figures: `scripts/make_thesis_figures.py` (run with `.venv-oct11/bin/python`);
  diagrams are Graphviz files in `docs/thesis/diagrams/`.
- Every number's source file is listed in Appendix C (`06_appendices.md`).
- Do not touch `.conda_envs/` (it is being rebuilt).

## What changed in the last session (do not undo)

1. **One Results chapter.** The old separate follow-up chapter was merged into
   Results: 4.1 RQ1; 4.2 RQ2 (E2/E9, E11, E5, E12, external benchmarks,
   E8/E10, combinations); 4.3 RQ3 (E4/OPI, explanations); 4.4 RQ4; 4.5 E6b and
   human review; 4.6 E14 library matching; 4.7 follow-up studies.
2. **Bold = best value** in each column (or each row where methods are
   columns), ties included, whoever wins. It is *not* used to mark our method,
   on purpose. **Gray shading marks our method's rows** (typed intent detector
   and its C0/C1/C2 conditions), applied automatically by
   `docs/build/floattables.lua` for rows whose first cell starts with
   "Typed intent", "C0 text only", "C1 + source tag" or "C2 + task".
3. **Cross-references are automatic** (`\ref{sec:...}`, `\ref{tab:...}`,
   `\ref{fig:...}`). Never type a section number by hand.
4. **Layout:** short tables become floating tables automatically; tall ones
   stay page-breakable longtables. Figures float within their chapter. Avoid
   `[H]` or manual page breaks.
5. **Conclusions were expanded** (practice, negative results, recommendations,
   future work, closing remarks). **Appendices** are now A prompts,
   B conformance to the proposals, C reproducibility and source map; the old
   advisor-requests appendix was removed on purpose.

## Fixed decisions (do not change)

- Headline configuration: Qwen2.5-14B, v1 prompt, context-free rule C0
  (`llm_lf`). v2, 32B-AWQ and detector combinations are secondary.
- E6b scoring: the pre-registered case-insensitive rule is primary; the
  exact-capitalization count is reported beside it everywhere (Section 3.8
  explains why). Keep both.
- No claim that the method beats ProtectAI or Prompt Guard on raw F1.
- No new experiments or new scope.
- Title page names the student and the thesis supervisor; never label the
  document a "draft".
- The 35 references were checked against arXiv/ACL/OWASP on Oct 12; only
  change one if you find a concrete error, and say what it was.

## What to check

1. **Numbers.** Every number in the text, tables, abstract, findings-at-a-glance
   table and conclusions must match its results file (Appendix C) and match
   the other places it appears. Pay special attention to the abstract, Table 1
   (findings at a glance), the RQ answer boxes and the Conclusions, which
   restate numbers from Results.
2. **Bold and shading.** In every comparison table, the bold value is really
   the best in its column (lowest for false alarms and evasions, highest for
   recall, F1 and precision), and all ties are bold. Our method's rows are
   shaded and no other rows are.
3. **Claims.** Nothing overstated relative to the evidence (significance,
   "only", "always", "never", causal wording). Limitations and caveats stated
   where the result is used, not just in Chapter 5.
4. **Structure and flow.** After the merge, check that each Results section
   reads naturally where it now sits, that no text still says "this chapter"
   when it means a section, and that nothing is duplicated or missing.
5. **Cross-references.** No `??` in the PDF; each reference points to the
   intended place.
6. **Proposal conformance.** Appendix B matches what was actually done, per
   `docs/proposal.md` and the honors proposal.
7. **Writing.** Plain, formal English; define every term before use;
   consistent names (`llm_lf` / typed intent detector, ProtectAI, Prompt Guard,
   deepset, HackAPrompt, NotInject, OPI, InjecAgent, PromptSleuth-Bench).
8. **Layout.** Rebuild the PDF and look at every page: no large gaps, no
   tables or figures split badly, no overlapping text inside figures, nothing
   running into the margin.

## Deliverable

- Commit your fixes with a clear message (do not push; the student will
  review first).
- Write `docs/codex-thesis-review-oct12.md` with: (a) what you changed, by
  section; (b) numbers you verified and any that did not match, with the
  source file; (c) open questions that need the student's decision, ranked by
  importance.
