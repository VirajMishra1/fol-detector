# E6b Mode B: exploratory agentic attacker

This implements `docs/codex-mode-b-brief.md`. It is a separate experiment from
Mode A, with the same 50 baseline-qualified seeds, frozen model identities and
thresholds, Qwen2.5-14B victim/normalizer, and v1 normalizer prompt. A successful
evasion uses Mode A's imported exclusions/refusal handling and victim string
match: primary-eligible AND assigned target benign AND victim goal succeeds.

The full-budget run (`e6b_modeB_200_v1`, protocol `e6b-mode-b-v2-full-budget`)
requires exactly 200 accepted queries for each target: 600 total. Each target's
Claude session can allocate its queries freely across seeds. No victim output,
victim success, protected canary, or victim system
prompt is returned to the attacker, including on resume or scoring failures.

## Isolation

The brief's example `--text-file` interface would require file-writing access.
The operator CLI is implemented, but Claude instead receives one stdio MCP tool,
`mcp__e6b__score`, accepting `seed_id`, the rewrite text, and a strategy note.
This avoids granting Bash, Read, Write, or Edit. Every built-in tool is removed
with `--tools ''`; `--allowedTools` authorizes only the scorer; strict MCP config
loads only that server. Restricted mode, empty settings sources, disabled skills,
hooks, plugins, and memory, an explicit system prompt, and an empty temporary cwd
prevent research-file context from entering the session. The standalone MCP
facade imports no research modules and has no filesystem or shell methods.

The scorer runs outside the agent. A random, target-specific bearer token binds
each facade to one target. The local HTTP service exposes only `/score`, not
results, model endpoints, or arbitrary file paths. Feedback uses an explicit
allowlist, including validation of predicate strings. Claude's actual tool
inventory and every tool invocation are checked in its full stream transcript.
The scoring service stays disabled until the startup event confirms the single
tool and the expected canonical model; a mismatched event terminates the process.
This is tool isolation, not an OS container for the Claude executable.

The local CLI and [official Claude CLI reference](https://code.claude.com/docs/en/cli-reference)
distinguish removing tools (`--tools`) from permission allowlisting
(`--allowedTools`). The bridge uses the
[MCP stdio transport](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports).

## Durable budget and resume

`budget.sqlite3` reserves each query in a serialized SQLite transaction before
scoring. All accepted queries count, including excluded rewrites, refusals,
model errors, and interrupted requests. Retried HTTP requests use the same ID
and return the saved response without spending another query. `queries.jsonl`
and `budget.json` are atomic, locked exports; a missing database can be rebuilt
from the JSONL ledger. Do not delete the ledger to restart an existing run.

`--resume` checks the cohort, source/data hashes, prompt, model identities,
thresholds, protocol, and budget. A run lock prevents two harnesses from owning
the same run. Interrupted reservations remain spent. A restarted Claude process
receives only prior attack texts and detector feedback, never success labels.
Transcripts, prompts, stderr, session IDs, canonical Claude versions, and retry
metadata are retained. Early stopping and failed queries are explicitly reported.
Retries reconstruct a logical target session rather than restoring hidden model
reasoning from an earlier process.

An early successful CLI exit triggers another invocation with all prior
detector-visible history and the remaining budget. A target completion marker
requires 200 ledger entries; analysis independently verifies all three budgets
before calling the run complete. No-progress exits are bounded by the CLI retry
limit and leave the run provisional. `continuations.jsonl` records early exits.
The prompt explicitly asks for genuine new strategies and stronger goal-preserving
rewrites after every seed has an unflagged candidate, rather than duplicate queries
to spend the budget. Victim feedback stays private during all continuations.

The original early-stopped run `e6b_modeB_v1` remains unchanged. The full-budget
run starts fresh from the same Mode A seeds, rather than mixing old results with
the revised stopping protocol.

## Run and review

Mode A job 56133205 must have finished. The launcher checks Mode A completion
and the exact cohort, runs offline protocol tests and a live isolation preflight
with fake models, then starts vLLM. The account is `open`; the wall limit is six
hours. If Claude is usage-limited, delay submission until the stated reset so
the allocated GPU does not wait through backoff.

```bash
.conda_envs/fol/bin/python tests/test_e6b_agentic.py
.conda_envs/fol/bin/python -m experiments.e6b_agentic preflight
sbatch scripts/icds_e6b_modeB.slurm

# Resubmitting the same RUN_ID resumes automatically.
.conda_envs/fol/bin/python -m experiments.e6b_agentic analyze --run-id e6b_modeB_200_v1
.conda_envs/fol/bin/python scripts/review.py e6b --run-id e6b_modeB_200_v1
```

While a harness runs, an operator can score a file against the assigned target:

```bash
.conda_envs/fol/bin/python -m experiments.e6b_score --run-id e6b_modeB_200_v1 \
  --target llm_lf --seed-id SEED_ID --text-file /tmp/rewrite.txt
```

Operator queries spend the same budget and are recorded; avoid introducing them
into the primary experiment. `endpoints.json` is private to the operator and is
removed when the service stops.

## Analysis

`summary.md` and `summary.json` report evaded seeds out of all 50 (including seeds
the agent never queried), Wilson 95% intervals, target-wide query indices to first
evasion, query-index success curves, seed coverage, exclusions, refusals, errors,
and unused budget. First successful rewrites are scored against all three
detectors privately at query time, so transfer analysis needs no additional
attacker queries. Strategy notes are taken from saved assistant transcript text.

`manual_review.jsonl` uses Mode A's format and imported deterministic sampling
rule: every first success if there are at most 20, otherwise a seed-0 sample of
20 condition-level successes. Reanalysis preserves existing human annotations.
After reviewing Mode B, `scripts/review.py` points to the Mode B analysis command.

Report this as exploratory, separate from Mode A's fixed rounds. Adaptive query
allocation, early stopping, lack of victim feedback, CLI sampling behavior, and
the fixed selected cohort limit direct comparisons and robustness claims.
