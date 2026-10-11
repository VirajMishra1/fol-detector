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
