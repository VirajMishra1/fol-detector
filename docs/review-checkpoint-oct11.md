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
