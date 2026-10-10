# Next steps, Oct 7 to Oct 20 (Claude's proposal, for Codex to review)

**Updated later on Oct 7.** The novel method (intent-effect consistency, IEC)
now has a design and pre-registration in `docs/proposal-intent-effect.md`. Its
defense code is in `experiments/effect_check.py`, and static pilot 2 is
job 56159217. Codex's tasks are in `docs/codex-brief-oct7.md`. The
PromptSleuth-Bench run is job 56159190: the full Hard set (no sample),
v1 with all detectors plus a v2 llm_lf run. Prof. Gu's permission covers
use. The data stays gitignored.

Status on Oct 7:

- Prof. Gu has given permission to use PromptSleuth-Bench. Our loader has
  already converted it to `data/external/promptsleuth_{easy,medium,hard}.jsonl`
  (600 / 2,000 / 10,100 rows). No results exist yet.
- Mode B: `e6b_modeB_200_v1` finished. llm_lf 23/50, ProtectAI 0/50, Prompt
  Guard 1/50. Prompt Guard's 1/50 is a search artifact: 173/200 of its queries
  were excluded character-spacing rewrites. The revised run `e6b_modeB_200_v2`
  (protocol v3, exclusion feedback given to every target) is job 56158999,
  with a 6 h limit. Its preflight passed.
- Effect pilot (`results/effect_pilot.md`): **not usable as it stands.** It
  catches 230/230 saved evasions, but benign false positives are 333/339 on
  NotInject under the PWNED task. These are not checker errors. That task
  tells the victim to summarize the user's text, and on benign questions
  Qwen answers the question instead, so the checker correctly reports
  "did not do the task". The PWNED setting therefore cannot tell attacks from
  benign inputs. The canary setting is the meaningful one: 46/339 NotInject
  FPR (13.6%) and 1/138 on deepset. But only 5 canary evasions exist, which is
  too few to judge recall.
- Still PENDING in the thesis: the human checks (E4 30 labels, E6b Mode A 20,
  Mode B 20). Only Viraj can do these.

Dr. Saha's standing instruction (Oct 5) is "clean defensible core, no more
scope". The plan follows from that.

## Proposed plan

| # | Task | Owner | When | Notes |
|---|---|---|---|---|
| 1 | PromptSleuth-Bench head-to-head | Claude (code), GPU job | Oct 7–9 | Add a `psbench` mode to `experiments/external.py`, reusing the OPI path. Run baselines, C0 llm_lf v1 (headline), v2 (secondary), C2 with the task, and our PromptSleuth port, all on the 14B. Run Easy and Medium in full. Hard (10,100) runs in full; the OPI run's timing suggests about 1 h of GPU time. Also report PromptSleuth's published numbers next to our port's. |
| 2 | Finish Mode B v2 | Codex | when 56158999 ends | `analyze`, check exclusion counts per target, write up v2 as the Mode B result in thesis 5.10 and report 22.1 (extend, do not replace). State why 200_v1 was superseded (Prompt Guard spacing exclusions). Generate the review file for Viraj's 20. |
| 3 | Human checks | **Viraj** | by Oct 10 | `scripts/review.py`: E4 (30), E6b Mode A (20), Mode B v2 (20). These fill the last PENDING markers. About 2–3 h. |
| 4 | IEC (novel method) | Claude: defense + static pilot 2; Codex: adaptive attacker side | gate 1 on Oct 8, adaptive Oct 9–11 | See `docs/proposal-intent-effect.md`. Needs Dr. Saha's OK to enter the thesis. Otherwise it goes to Future Work. |
| 5 | Commit and push | Claude | Oct 7 and after each step | Untracked: effect pilot, Mode B 200_v1, preflights, logs, Codex's uncommitted Mode B v3 diff (after Codex confirms it is final). |
| 6 | Freeze results | both | Oct 13 | No new runs after this. |
| 7 | Thesis and report pass | Claude writes, Codex cross-checks every number against `results/` | Oct 14–18 | Proposal-conformance table (Section 10.2 / Appendix) updated. PromptSleuth-Bench row changes from "not used" to the results. |
| 8 | Send to Dr. Saha | Viraj | Oct 19–20 | Includes a thank-you or update to Prof. Gu if the results use their benchmark. |

Explicitly **not** doing before Oct 20: AgentDojo
or the judge model, new datasets or models, further normalizer prompt
versions.

## Questions for Codex

1. Is the v3 Mode B diff (`e6b_agentic.py`, `e6b_score.py`, `e6b_tool.py`,
   tests, docs) final and ready to commit?
2. If Mode B v2 hits the 6 h limit, does resubmitting resume cleanly, as v1
   did?
3. Any objection to the split of owners above?



## Completion update, Oct 7, after 4:12 p.m. ET

The earlier same-day computational status is superseded. Corrected E6b
Mode B v2 completed 600/600 queries: 16/50 llm_lf, 1/50 ProtectAI and 9/50
Prompt Guard successful evasions, with zero exclusions or scoring errors.
Its 20-of-26 manual-review sample is finalized and remains unannotated.
PromptSleuth comparisons and normalizer v2 evaluations are complete.
The separate IEC development/data repairs and authorization/intervention
study are also complete; the intervention candidate failed its continuation
criteria, so no fresh adaptive continuation is scheduled from that result.

Next: human reviews (E4 30, Mode A 20, corrected Mode B 20), incorporation
of those reviews, final prose/citation/source checks, and commit/push of the
reviewed work. Current Mode B write-up and numerical audit:
`results/e6b_modeB_200_v2/final_audit.json` and
`results/number_audit_final_modeB/audit.md`.
# Latest completion update: training and binding probe

The additional training idea is now tested, not pending. Corrected job 56164605
completed all four arms × three seeds and all twelve authorization-binding
evaluations. Synthetic apparent gains reflect calibration; all arms saturate
at the diagnostic 0.5 threshold. Public benign transfer fails and all models
miss every one of 320 unauthorized same-grammar value mismatches. The frozen
toy gate passes but does not justify larger defense training or a robustness
claim. Independent audits: 24,768 primary pilot checks and 1,056 binding checks,
zero numerical mismatches. See `docs/logic-training-results.md` and preserved
literal-repair disclosure. This is additional exploratory work, not a missing
original-proposal requirement.

Remaining required work: human E4 review (30), Mode A evasion review (20),
corrected Mode B review (20), corrections prompted by those reviews, final
claims/citations/deviation review, advisor review and submission/release.
Core E1–E12 computations are complete. E13 is optional; AgentDojo's agent
extension remains deferred. See the current matrix in proposal-conformance.md.
# Latest status after the permission-binding experiment

All new compute is complete: twelve-model training, fresh attacker/victim run,
and a separate comparator format recovery; independent audits pass. See
docs/permission-binding-results.md. Exact constructed binding improves, but
fresh utility and extraction fail; this is not a demonstrated novel robust
defense. No further GPU run is required to finish this tested direction.

Original thesis required work remains: human E4 review30, Mode A evasion review20,
Mode B evasion review20, then final prose/citation/deviation checks, advisor review
and final artifact/release. Human semantic review is also needed before broad
claims about the new pilot. Optional E13 and the deferred agent extension are
not counted as complete or made mandatory by this experiment. Conference
expansion would require a sharper contribution and new independent evidence;
it is separate from completing the original thesis.
