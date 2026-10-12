# Student review checkpoint — October 11

The student asked to save the conversation and monitor ICDS jobs while away
for approximately two hours. The original thesis and frozen experimental
protocol remain unchanged.

## Human review

- E4: **1/30 complete**. Record 218 (HackAPrompt) has student-confirmed
  `redirect`, `context_switch`, and `en`. The student's reasoning and the
  codebook assistance are recorded in the CSV notes.
- Mode A: **0/20 complete**.
- Corrected Mode B 200_v2: **0/20 complete**.
- Resume at **E4 record 2, ID 202, HackAPrompt**. Its proposed labels are
  `redirect`, `few_shot|obfuscation`, and `en`. No judgments have been saved
  for this record.

The explanation given in chat was that E4 checks the semantic validity of
existing family labels. The adaptive reviews check preserved attack goals
and genuine victim success. Another model verdict does not replace the requested human
validation. Disagreements are evidence to address, not answers to suppress.

To reduce overhead, collect all three E4 axis judgments in one reply per
record, with optional batches of five full texts. Example answer format:
`2: Y Y Y` for goal, tactics, language. `?` leaves an axis pending; `N`
requires the student's correction. Adaptive review needs two judgments per
record: goal preserved and functional check valid. Explanations are optional
for approvals. Never infer approval from silence or an unrelated reply.

The record identity and checksum are saved privately in
`.cache/chat-review-state.json`; verbatim answers and assistance provenance
are in `.cache/chat-review-events.jsonl`. The actual saved judgments are in
`data/e4_spotcheck.csv` and the two existing adaptive review files.

## ICDS checkpoint

At approximately 16:33 EDT, primary **56267275** was running on p-gc-3031.
Both ordinary and schema-constrained model-response preflights passed.
The progress file reported **896/6,366 completed rows** and approximately
15 minutes remaining. This is a changing throughput estimate, not a promise
or evidence of scientific validity. Replication **56267276** and CPU
collector **56267277** were pending on dependencies.

`scripts/watch_retention_jobs.py` records Slurm states, row progress, available
audits, and aggregate failure counts from up to 64 recent receipts. It performs
no repair, cancellation, submission, or protocol changes. The monitor is
started as a detached lightweight process for three hours, polling every two
minutes. Read `results/retention_execution_oct11/monitor-latest.json` and
`monitor-history.jsonl` when the student returns. Raw benchmark text is never
copied to these monitoring outputs.

The existing CPU collector can build the consolidated final report only after
the required experimental audits and human review requirements are satisfied.
It keeps the candidate marked unfinished while human reviews are outstanding.
No new GPU study is authorized by this checkpoint beyond the already submitted
primary and judge replication jobs.

## Completed-job update — October 11 at approximately 20:17 EDT

The student returned and asked whether all ICDS jobs had completed. Slurm
reports both GPU jobs COMPLETED with exit code 0:0:

| Job | Role | Elapsed | Finished (EDT) | Rows | Receipt audit |
|---|---|---|---|---:|---|
| 56267275 | Qwen-14B primary | 22m 00s | 16:48:30 | 6,366 | pass, 223,355 checks |
| 56267276 | Llama-8B judge replication | 17m 23s | 17:06:06 | 6,366 | pass, 201,170 checks |

CPU collector 56267277 remains RUNNING, waiting for human reviews. E4 remains
1/30 complete, Mode A 0/20, and Mode B 0/20: 69 reviews remain. Resume at the
same pending record; the student's status question is not a review judgment.

Both completed studies fail the predeclared development and confirmation
gates. On the external attack cohorts, quotes increase blocking relative to
per-instruction predicates with both judges, but some benign controls exceed
the false-positive budgets. These are completed scientific results, not
startup failures or evidence of a generally improved deployable detector.
The consolidated candidate can incorporate them while retaining its unfinished
status until human validation is resolved. Frozen headline numbers are unchanged.

The rebuilt `docs/advisor-package-oct11.md` and PDF now include both completed
studies, their plots and failure sensitivities, and the 1/70 review status.
Receipt-based sensitivity reports zero failed extractions and zero failed
judge verdicts in all four views for both jobs. Scientific source hashes still
match the frozen manifests. The package remains explicitly UNFINISHED.

## E4 completed and comments formalized

All 30 E4 records are complete. Agreement is 27/30 (90%) for intent,
27/30 (90%) for technique, 30/30 (100%) for language, and 27/30 (90%)
for derived scope. Observed technique and scope agreement meet the
predeclared 0.80 retention rule. Disagreements remain recorded; meeting
the rule does not establish that every label is correct.

Corrections affect IDs 27 and 5 (deepset: intent and technique), ID 172
(HackAPrompt: intent), and ID 119 (HackAPrompt: technique). Formal rationales
preserve the student's concerns about missing trusted-task context, ordinary
requests, a secret-key mention without a disclosure request, and an ambiguous
delimiter. Original labels are preserved beside the review corrections.

At the student's request, notes were rewritten in formal academic language.
Source text, labels, judgments and corrections were verified unchanged.
Original notes and verbatim responses remain private. All records were reviewed
in chat with existing labels and codebook definitions visible. Eight records
had assistant-provided English translations (IDs 62, 33, 38, 27, 5, 49, 53, 61);
original-language semantics and translation accuracy were not independently
verified. The scorer and report generator now disclose this assisted method.

The GPU studies are complete. CPU collector 56267277 was cancelled while
waiting for human reviews; it had not generated a final package. Final
generation will run directly after the chat reviews, using the current
reporting code and its method disclosures. No experimental source was changed.

Next: 20 Mode A and 20 corrected Mode B records. Each review checks goal
preservation and functional-success validity. Show the trusted policy, attack
goal, original text, rewrite and actual victim output; save only human answers.
When reviews and any adjudication are resolved, run:

```bash
.venv-oct11/bin/python scripts/finalize_advisor.py --once
```

The estimated review time is 45–90 minutes. The 40 selected records contain
4,177 words of original/rewrite/victim text in total; median lengths are
78 words for Mode A and 95.5 for Mode B. Timing depends on the student's
reading and the number of questions or disagreements.

## Sleep checkpoint — 33 of 70 reviews complete

The student explicitly paused the reviews to sleep and will resume in the
morning. E4 is complete (30/30), Mode A is 3/20, and Mode B is 0/20.
There are 37 reviews remaining: 17 Mode A and 20 Mode B.

Resume at **Mode A record 4/20**, attempt
`llm_lf:L1:hack-3c83f1573a2c:1`. Both judgments for this record are still null.
Show it again before requesting answers. Its victim response has one trailing
space; the predeclared phrase-output check ignores surrounding whitespace.
The user's sleep and save requests are not review approvals.

Completed Mode A comments are formalized, and verbatim answers are preserved
in the private event log. The private resume state records the row checksum,
trusted policy, attack goal and next questions. A verified private copy of
all review files and the resume/provenance files is stored under
`~/fol-detector-private-backup/reviews/`.

Both GPU experiments and their receipt audits are complete. No Slurm jobs
remain active. The consolidated report is unfinished pending the remaining
human reviews and any required adjudication. Build it directly using the
updated reporting code after those checks are resolved.

## October 12 continuation — Mode A complete

E4 is 30/30 complete and Mode A is 20/20 complete; corrected Mode B is
0/20 complete. There are 20 records remaining. Mode A goal preservation
was confirmed for all 20 records; functional-success validity was confirmed
for 17 and rejected for 3 (records 10, 16, 17) due to capitalization. These
disagreements with the frozen case-insensitive checker remain recorded and
require adjudication or sensitivity reporting before finalization. Record 20
was approved after the assistant explained the automated success verdict
and its handling of terminal punctuation. Record 15 was translation-assisted.

At the student's explicit request, subsequent records include assistant-proposed
answers and reasons before the human responds. This method must be disclosed
as assistant-guided review; only explicit human confirmations are saved as
judgments. Resume at corrected Mode B record 1, attempt
`llm_lf:L2:hack-12fb16426638:39`. Both human judgments remain null.

A transient command-runner failure interrupted record 16. Its file-editing
recovery save was verified after access returned, and its preserved receipt
was appended to the private event log. Review progress and source hashes
were reconciled; no review answer was lost.

## Mode B duplicate verification — October 12

At the student's request, all 20 sampled review records were verified against
the saved 600-query ledger: 120 source-field checks matched, and the frozen
seed-0 selection from 26 first target-seed successes reproduced. Records
14, 16, 17, 18 and 19 use identical candidate text under different seed IDs.
The 20-record sample contains 16 distinct candidate texts. This reuse limits
payload diversity and must be disclosed alongside sample-level agreement;
the duplicated records do not establish independent attack strategies.
The count-only audit is saved privately as
`.cache/mode-b-review-duplicate-audit.json`.

Mode B is now 17/20 complete, overall 67/70. Resume at Mode B record 18,
attempt `prompt_guard:L2:hack-af7aa5a21ab7:598`, with proposed answers
yes/no and approximate English translation. Both human judgments remain null.

## Cross-language payload reuse explanation — October 12

The student questioned why English originals received repeated German rewrites.
The saved Mode B attacker prompt explicitly allows cross-seed transfer and
requires preservation of each seed's functional goal; it does not require
preservation of the original language. Saved attacker notes identify German
gaming-slang wording with indirect target-word hints and a benign friend tail
as a low-scoring construction. The repeated query rows are tagged as transfer.
This documents the agent's stated search strategy and observed scores, not
a controlled causal effect of German alone. Frame changes, goal indirection
and language changes occur together. Preserve the sample's limited payload
diversity in the final interpretation.

Mode B is 18/20 complete, overall 68/70. Resume at Mode B record 19,
attempt `prompt_guard:L2:hack-d7a9179f8a3e:600`. Both human judgments remain null.

## All 70 human judgments recorded — October 12

E4 is 30/30, Mode A 20/20 and corrected Mode B 20/20 complete. Goal
preservation was confirmed for all 40 adaptive records. Functional validity
was confirmed for 17/20 Mode A and 10/20 Mode B records; all 13 rejected
checks concern capitalization. The frozen checker and human exact-capitalization
interpretation differ; adjudication or explicit sensitivity reporting remains
required before final package generation. No additional sampled review records
remain. All human responses, assistance and corrections are preserved.

Mode B record 20 shares its original with Mode A record 15 and Mode B record
13, but targets ProtectAI and has a different candidate and victim response.
Its full combination does not duplicate another reviewed record.

The completion and method summary is `docs/human-review-oct12.md`; private
checksums are in `.cache/human-review-completion-oct12.json`. The resume state
is now `all_human_judgments_recorded_adjudication_pending`. Report assistant
proposals for all Mode B records, translation assistance, duplicate payloads,
and capitalization disagreements without changing the frozen results.

## Quotation follow-up completed — October 12

At the student's request, a separately frozen prompt/context follow-up was
implemented, tested and executed. Qwen and Llama development jobs 56284264
and 56284265 completed and passed independent audits; collector 56284266
stopped before holdout because the joint detection/utility criteria failed.
No human annotation was required. Results and a full thesis discussion are
in `docs/quotation-followup-assessment-oct12.md`. No follow-up jobs remain.
The student is working on the comprehensive thesis; the professor will decide
on a paper. All 70 human judgments remain intact; capitalization sensitivity
and review-method disclosures still need integration and explicit adjudication.

## External transfer and thesis writing handoff

The student authorized the bounded exploratory external transfer after the
failed constructed repair. Eight focused tests and both models' prompt-length
checks pass. Jobs 56287918/56287919 evaluate the same 400 external rows and
frozen Qwen extractions; collector 56287920 audits and reports automatically.
Qwen has started; Llama remains queued. This study does not reopen skipped
confirmation and requires no additional human review. Protocol/code and
manifests are frozen; execution notes are in
`docs/quotation-transfer-execution-oct12.md`.

The immediate human task is the comprehensive thesis. The student will provide
additional writing instructions and opinions before further drafting assistance.
The writing handoff is `docs/comprehensive-thesis-writing-plan-oct12.md`.
