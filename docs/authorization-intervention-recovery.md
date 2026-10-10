# Operational recovery of the intervention development run

Job 56163649 terminated before saving any complete cohort rows. The generic
sanitizer's literal JSON example had unescaped braces in a Python format
template. The first two judges and some victim interventions completed;
their per-request JSON records survived. No result was examined to select
a revised method. Repair the braces, add an end-to-end evaluation test,
and run separately as `authorization_intervention_dev1_formatfix`.

The frozen study, cohort, judge prompts, token budgets, semantic parsers and
decision rules remain unchanged. The sanitizer's intended prompt can now
be formatted and sent. Record the changed driver hash, failed run config
hash, and prior-call-directory hash. Reuse only requests matching the full
request identity (label, request body, decoding schema); record reuse in
each copied call file. Report total study cost including reused calls,
and their count, so the repair cannot hide inference cost.

## Post-run accounting repair

The completed formatting-repair run has all 140 cohort rows, but its HTTP
log records three more successful completions than its fresh per-request
records plus the readiness probe. A concurrent identical-request cache write
can overwrite one request's record. Preserve the executed source snapshot
and saved results; disclose recorded token totals as lower bounds. The source
was then repaired to lock each request identity across lookup, execution,
and durable write, and a simultaneous-request test was added. No rerun or
retroactive correction of missing usage is claimed. See
`docs/authorization-intervention-results.md` and the run's `audit.json`.
