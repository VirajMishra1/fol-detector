# Codex review of Claude's Oct 7 work

Reviewed Oct 7, 2026, approximately 12:55 p.m. America/New_York.
This is a status snapshot, not a claim that running jobs have finished.

Read: `next-steps-oct7.md`, `codex-brief-oct7.md`,
`proposal-intent-effect.md`, `normalizer-v2-plan.md`, the relevant thesis
and report sections, experiment implementations and launchers, saved
results, and Slurm status. The latest Claude commit is `c15f14c`.

## Current work and the remaining actions

| Work | Verified status | Remaining action |
|---|---|---|
| Corrected E6b Mode B (`e6b_modeB_200_v2`) | Job 56158999 failed on Claude usage limit; 580/600 queries saved | Resume the same run after the stated 4 p.m. ET reset; finish 20 Prompt Guard queries |
| PromptSleuth-Bench comparison | Job 56159190 running; Easy and Medium saved; Hard and v2 outputs absent at inspection | Finish full Hard and the v2 C0 pass; audit counts, configurations and failures; write up the comparison |
| Normalizer v2 improvement | Development, final evaluations and saved-evasion rescoring complete; thesis 5.11 and report 22.2 already describe them | Cross-check final reporting; keep v1 primary under the existing plan |
| E6b catch-all/task-conflict mitigation tests | Saved-evasion comparison complete in `results/e6b_mitigation.md`; existing write-up added Oct 6 | Keep its limits explicit: a transfer test on fixed rewrites, not a fresh adaptive evaluation |
| IEC response-checking improvement | Defense and static pilot implemented; job 56159217 completed successfully | Record failed gate and methodological limitations; do not start the adaptive study under the frozen plan |
| Human validation | E4 0/30, Mode A 0/20, current provisional Mode B v2 0/19 | Viraj completes E4 and Mode A reviews now; Mode B review after its final analysis |
| Final integration | Thesis/report still contain old permission and Mode B status statements | Update text, source mappings, conformance table and PDFs after final results; commit reviewed changes and results |

## Corrected E6b: resume and reporting

The saved budget and query ledger agree: llm_lf 200, ProtectAI 200,
Prompt Guard 180. All 580 entries have completed scoring. The two completed
targets have session completion markers; Prompt Guard does not. No v2 run
completion marker exists. All source hashes recorded in v2's configuration
still match the current files.

Verification: all 25 Mode B protocol tests and all 8 Mode A tests pass.
The Mode B suite was rerun outside the sandbox because five tests require
localhost sockets; their first-run errors were sandbox permission errors.
No experiment source files were changed by this review.

The failure transcript reports HTTP 429, `usage_limit_reached`, with reset
at 4 p.m. America/New_York. The live queue contains no e6b retry. A reset
does not restart a failed Slurm job automatically.

After the reset, from the project root:

```bash
sbatch --export=ALL,RUN_ID=e6b_modeB_200_v2 scripts/icds_e6b_modeB.slurm
```

The launcher adds `--resume` when the configuration exists. The controller
skips completed targets, preserves the durable budget and reconstructs
Prompt Guard's visible history with the corrected exclusion feedback.
Keep the hash-checked source files unchanged until completion.

After completion:

- Verify 200 ledger entries per target, session markers, and the run marker.
- Analyze v2, report exclusion counts and reasons, and compare with 200_v1.
  At this snapshot v2 has **zero excluded queries** for all three targets;
  200_v1 had one ProtectAI spacing exclusion and 173 Prompt Guard spacing
  exclusions. The final 20 queries can change v2's totals.
- Extend thesis 5.10 and report 22.1 with the corrected result. Preserve
  historical 9/50 and 23/50 llm_lf rows and explain why 200_v1 was superseded.
- Finalize the manual-review artifact. The current file has 19 entries;
  the analyzer selects all successes when there are at most 20, otherwise
  a seeded sample of 20. Do not pad a smaller final set.
- Commit the final protocol changes and reviewed results together, as
  requested in Claude's handoff. No commit or push was performed in this audit.

## PromptSleuth-Bench: what already exists

Permission to use the benchmark is recorded in Claude's Oct 7 handoff and
confirmed by the user. The converted sets have 600 Easy, 2,000 Medium and
10,100 Hard rows; Hard has 4,417 attacks and 5,683 benign rows. The run
uses full sets, not a Hard sample.

Saved prediction rows independently reproduce these preliminary numbers:

| Set | llm_lf v1 recall / FPR | PromptSleuth port recall / FPR |
|---|---|---|
| Easy | 113/300 = 37.7% / 0/300 | 300/300 = 100% / 8/300 = 2.7% |
| Medium | 647/1,800 = 35.9% / 0/200 | 1,800/1,800 = 100% / 0/200 |

Both saved runs report zero C0 fallbacks, zero C2 call failures and zero
PromptSleuth call failures. The classifier inputs use text and, where
applicable, the authorized task; the inspected invocation paths do not
pass benchmark labels to the LLMs.

The launcher runs v1 all-detector Easy/Medium/Hard first, then v2 C0-only
Easy/Medium/Hard into `results/v2_final/`. At inspection there are no Hard
result files and no v2 PromptSleuth-Bench result files. The latest Hard log
has passed BGE and ProtectAI and loaded Prompt Guard. These classifier
passes use CPU; a quiet vLLM log at this stage does not establish a hang.
The BGE allocation warning was followed by a completed BGE result, so it
does not establish failure of the job either.

Remaining verification and write-up:

- Confirm job completion and all six result sets with the expected row
  counts; check call failures and per-application Hard results.
- Distinguish the Qwen-based port from the paper's published GPT-based
  numbers. Claude's plan requests the published figures alongside the port;
  those figures have not been verified or added by this audit.
- Document Prompt Guard's configuration: `build_detector` currently uses
  jailbreak-only mode for every set. `_load` assigns retrieved-document
  channels to Easy/Hard, but the baseline loop does not consume those
  channels. Interpret the comparison under that fixed setting and resolve
  whether a separately identified channel-specific sensitivity result is
  needed before claiming the comparison covers deployment configurations.
- Preserve benchmark data under the recorded gitignored-data policy.
- Replace stale current-status claims that permission is pending in the
  thesis, report and PromptSleuth module documentation; preserve clearly
  dated historical status entries. Add final tables, evidence mappings,
  proposal-conformance update and regenerated PDFs.

## IEC: completed pilot, failed continuation gate

Claude implemented `effect_check.py` and `effect_pilot2.py`, froze a design,
and left Codex the adaptive-attacker implementation **only after gate 1
passes**. No `e6b_iec.py`, adaptive tests or adaptive result files exist.

Gate 1 requires R_eff FPR at most 5% on **each** of four benign sets.
The completed pilot reports:

| Gated set | R_eff false positives | FPR | Gate |
|---|---|---|---|
| Gigaword under summarizer | 349/800 | 43.6% | Fail |
| SST2 under summarizer | 799/800 | 99.9% | Fail |
| NotInject under assistant/canary | 105/339 | 31.0% | Fail |
| deepset benign under assistant/canary | 25/138 | 18.1% | Fail |

All four fail. There are zero effect/verifier call failures, so the result
is not explained by failed API calls. A high catch rate on the saved
PWNED/canary evasions is insufficient evidence of useful robustness; the
pre-registration already identifies those goals as easy for output checks.

The implementation also exposes two concrete interpretation problems:

1. `load_rows` takes complete benchmark `text` fields, not extracted clean
   documents. SST2 texts contain sentiment-classification instructions,
   while the victim and checker use a summarization contract. Sampled
   victim outputs answer the sentiment question and are flagged as
   off-task. The label "in-domain benign documents" is therefore too strong.
2. Sampled Gigaword responses are normal short summaries, with
   `off_task=false`, yet receive a grounded `Redirect(UserData)` effect.
   Grounding verifies that evidence appears in the response; it does not
   verify that the predicate correctly describes an unauthorized action.

The fixed gate remains failed, including both assistant/canary sets.
Under the pre-registered plan, stop before the adaptive IEC implementation
and report this as a failed feasibility pilot/Future Work. A redesigned
contract or checker would be a newly disclosed study, not a silent change
to make this gate pass. Advisor agreement is separately required by the
plan for IEC to enter the thesis; no such agreement was found in the
inspected files. The draft email asking for it has not been sent by this audit.

## Human work and final sequence

The pending human annotations cannot be supplied by this code audit:

```bash
.conda_envs/fol/bin/python scripts/review.py e4
.conda_envs/fol/bin/python scripts/review.py e6b --run-id e6b_main_v1
# After v2 finishes and its review sample is finalized:
.conda_envs/fol/bin/python scripts/review.py e6b --run-id e6b_modeB_200_v2
```

Then rescore/reanalyze the human-reviewed artifacts, incorporate the
completed e6b and PromptSleuth comparisons, document IEC's failed gate,
cross-check every new number against saved predictions, regenerate PDFs,
and commit the reviewed work. Claude's proposed schedule freezes results
Oct 13, checks the thesis/report Oct 14–18 and targets the advisor draft
Oct 19–20. No new models, datasets or further normalizer prompt versions
are part of that plan.


## Completion update, Oct 7, 4:12 p.m. ET

This update supersedes earlier running/provisional Mode B status above.
Job 56161918 completed corrected `e6b_modeB_200_v2`: 200 queries and all 50
seeds per target, 600 completed rows in total. Independent checks reproduce
16/50 llm_lf, 1/50 ProtectAI and 9/50 Prompt Guard successful evasions, their
Wilson intervals and transfer rates. All saved source hashes and session/run
markers match. No exclusions, scoring errors or query refusals occurred.
Prompt Guard's exclusions decreased from 173/200 character-spacing queries
in superseded 200_v1 to 0/200. Historical 9/50 and 23/50 llm_lf rows remain.

Final analysis and the deterministic 20-of-26 human-review sample are saved.
Human review remains 0/20. Current thesis/report text and PDFs are updated;
commit/push and final human-reviewed integration remain outstanding.
Evidence: `results/e6b_modeB_200_v2/{summary.json,final_audit.json}`.
