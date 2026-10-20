# Operational recovery of the intervention development run

Job 56163649 terminated before saving any complete cohort rows. The generic
sanitizer's literal JSON example had unescaped braces in a Python format
template. The first two judges and some victim interventions completed;
their per-request JSON records survived. No result was examined to select
a revised method. The formatting defect was repaired and the separate
`authorization_intervention_dev1_formatfix` run completed.

The repair preserved the frozen study, cohort, intended judge prompts, token
budgets, semantic parsers, and decision rules. Its recovery protocol required
recording the changed driver hash, failed-run configuration hash, and prior-call
directory hash; reusing requests only when their full request identity matched;
and reporting reused calls alongside fresh calls in total study cost.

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
