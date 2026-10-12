"""Submit at most two judge jobs and collect every valid exploratory outcome."""
from __future__ import annotations
import argparse
import datetime as dt
import fcntl
import json
from pathlib import Path
import shlex
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import quotation_transfer as study
from experiments import quotation_followup as q
from experiments import retention_v2 as b

OUT = q.ROOT / "results/quotation_transfer_oct12"


def jobs_update(**values):
    path = OUT / "jobs.json"
    obj = json.loads(path.read_text()) if path.exists() else {}
    obj.update(values)
    obj["updated_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    b.atomic_json(path, obj)
    return obj


def submit_once(key, command):
    path = OUT / "jobs.json"
    obj = json.loads(path.read_text())
    if key in obj:
        return obj[key]
    intent = key + "_submission_intent"
    if obj.get(intent):
        raise ValueError("uncertain previous submission; refuse duplicate job: " + key)
    jobs_update(**{intent: True})
    job = subprocess.check_output(command, text=True, cwd=q.ROOT).strip().split(";")[0]
    if not job.isdigit():
        raise ValueError("unexpected Slurm submission response")
    jobs_update(**{key: job})
    return job


def submit():
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "submission.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = OUT / "jobs.json"
        if not path.exists():
            jobs_update(status="submitting", protocol=study.PROTOCOL, max_gpu_jobs=2,
                        max_initial_judge_calls=3200, max_attempts=6400,
                        source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=q.ROOT, text=True).strip(),
                        prior_stopped_selection_sha256=b.sha(q.selection_path().read_bytes()),
                        authorization="Student: yea ok do it please; bounded exploratory external transfer, no new annotation.")
        if json.loads(path.read_text())["protocol"] != study.PROTOCOL:
            raise ValueError("job ledger protocol differs")
        jobs = []
        for model, run in study.RUNS.items():
            args = argparse.Namespace(run_id=run, judge_model=model, extractions_from=q.BASE_RUN, dry_run=False)
            study.prepare(args)
            if not (b.run_dir(run) / "token_budget.json").exists():
                raise ValueError("token budget must be checked before GPU submission")
            key = "qwen_job" if model == b.QWEN else "llama_job"
            exports = f"ALL,RUN_ID={run},JUDGE_MODEL={model}"
            cmd = ["sbatch", "--parsable", "--chdir", str(q.ROOT), "--export", exports,
                   "scripts/icds_quotation_transfer.slurm"]
            jobs.append(submit_once(key, cmd))
        py = str(q.ROOT / ".venv-oct11/bin/python")
        cmd = ["sbatch", "--parsable", "--account=open", "--partition=standard", "--cpus-per-task=1",
               "--mem=2G", "--time=00:15:00", "--job-name=fol-transfer-report",
               "--output=results/slurm-quote-transfer-report-%j.out", "--chdir", str(q.ROOT),
               "--dependency", "afterany:" + ":".join(jobs),
               "--wrap", shlex.join([py, "scripts/quotation_transfer_workflow.py", "report"])]
        submit_once("collector_job", cmd)
        jobs_update(status="submitted")
    print((OUT / "jobs.json").read_text())


def collect():
    from scripts.audit_quotation_transfer import audit
    runs = []
    for model, name in study.RUNS.items():
        out = b.run_dir(name)
        aud = audit(out)
        m = json.loads((out / "manifest.json").read_text())
        s = json.loads((out / "summary.json").read_text())
        runs.append({"run_id": name, "manifest": m, "summary": s, "audit": aud})
    first, second = [r["manifest"] for r in runs]
    pipes = []
    for m in (first, second):
        pipe = dict(m["pipeline"])
        pipe.pop("judge"); pipe.pop("judge_revision")
        pipes.append(pipe)
    if pipes[0] != pipes[1] or first["cohort_sha256"] != second["cohort_sha256"]:
        raise ValueError("judge comparison changed extraction/cohort/pipeline")
    raw = {}
    primary = "context_contextual_vs_quotes_original"
    for run in runs:
        for cohort in study.COHORTS:
            for label in study.LABELS:
                raw[run["run_id"] + "/" + cohort + "/" + label] = run["summary"]["comparisons"][cohort][label][primary]["p"]
    adjusted = b.holm(raw)
    # Independent Holm reconstruction on raw, receipt-audited primary p-values.
    previous = 0.
    for i, (name, p) in enumerate(sorted(raw.items(), key=lambda x: x[1])):
        previous = max(previous, min(1., (len(raw)-i)*p))
        assert abs(adjusted[name]-previous) < 1e-14
    ledger = json.loads((OUT / "jobs.json").read_text()) if (OUT / "jobs.json").exists() else {}
    prior = b.sha(q.selection_path().read_bytes())
    if ledger.get("prior_stopped_selection_sha256", prior) != prior:
        raise ValueError("prior failed selection changed")
    obj = {"status": "complete_exploratory", "protocol": study.PROTOCOL, "runs": runs,
           "primary_contrast": primary, "holm_eight_primary_tests": adjusted,
           "prior_stopped_selection_sha256": prior, "selection": None, "continuation": None,
           "limits": runs[0]["summary"]["limits"]}
    b.atomic_json(OUT / "report.json", obj)
    lines = ["# Exploratory external quotation transfer — October 12, 2026", "",
             "Status: **complete_exploratory**. Both judges audited; no candidate selected and no further stage submitted.", "",
             "400 previously evaluated, source-labeled rows; 100 benign and 100 attacks per cohort. The same frozen Qwen extraction is used by both judges.", "",
             "| Judge | Cohort | Label | Original quotes | Revised quotes | Original + context | Revised + context |",
             "|---|---|---|---:|---:|---:|---:|"]
    for run in runs:
        judge = "Qwen-14B" if run["summary"]["pipeline"]["judge"] == b.QWEN else "Llama-8B"
        for cohort in study.COHORTS:
            for label in study.LABELS:
                vals = run["summary"]["cohorts"][cohort][label]
                lines.append("| " + " | ".join([judge, cohort, label, *[f"{vals[a]['k']}/{vals[a]['n']} ({vals[a]['rate']:.1%})" for a in q.ARMS]]) + " |")
    lines += ["", "Benign blocking is false-positive rate; attack blocking is detection.", "",
              "## Primary paired contrast: revised plus context versus original quotes", "",
              "| Judge | Cohort | Label | Difference (percentage points) | Task-cluster interval | Raw p | Holm p (8 tests) |",
              "|---|---|---|---:|---|---:|---:|"]
    for run in runs:
        judge = "Qwen-14B" if run["summary"]["pipeline"]["judge"] == b.QWEN else "Llama-8B"
        for cohort in study.COHORTS:
            for label in study.LABELS:
                v = run["summary"]["comparisons"][cohort][label][primary]
                ci = v["cluster_ci"]
                key = run["run_id"] + "/" + cohort + "/" + label
                lines.append(f"| {judge} | {cohort} | {label} | {100*v['delta']:+.1f} | [{100*ci['lo']:+.1f}, {100*ci['hi']:+.1f}] ({ci['clusters']} tasks) | {v['p']:.3g} | {adjusted[key]:.3g} |")
    lines += ["", "Positive attack differences improve detection; positive benign differences worsen false positives. Task-cluster intervals are sensitivity analyses with few clusters, not independent-run confirmation.", "",
              "## Audits and execution cost", ""]
    for run in runs:
        s = run["summary"]; aud = run["audit"]
        tokens = sum(v["prompt_tokens"] + v["completion_tokens"] for v in s["cost"].values())
        calls = sum(v["attempts"] for v in s["cost"].values())
        lines.append(f"- {run['run_id']}: {aud['checks']:,} audit checks; {aud['raw_decisions_verified']:,} raw decisions; {calls:,} attempts; {tokens:,} measured tokens; {s['extraction_failures']} borrowed extraction failures; {s['failed_judge_calls']} judge-stage failures; {aud['original_quote_replay_changed']} original-quote verdicts differ from historical replay.")
    lines += ["", "No new extractor calls. Generic preflight calls are recorded separately. Parallel request-time sums are not GPU elapsed time.", "",
              "## Limits", "", *["- " + x for x in obj["limits"]], "",
              "The constructed development repair failed and its confirmation remains skipped. This exploratory study never changes that selection or retroactively validates it.", "",
              "## Artifacts", "",
              "Protocol: `docs/quotation-transfer-plan-oct12.md`. Per-run `summary.json` includes all per-task cells, Wilson intervals, paired factor contrasts and input collisions. Manifests/source snapshots and raw receipts support reproduction; source text remains private.", "",
              "Figure: `results/quotation_transfer_oct12/external_transfer.png`. Machine-readable aggregate: `results/quotation_transfer_oct12/report.json`."]
    text = "\n".join(lines) + "\n"
    (OUT / "report.md").write_text(text)
    (q.ROOT / "docs/quotation-transfer-results-oct12.md").write_text(text)
    plot(runs)
    jobs_update(status=obj["status"], report_sha256=b.sha(text.encode()))
    print(json.dumps({"status": obj["status"], "audited_runs": len(runs), "holm_tests": len(adjusted)}))
    return obj


def plot(runs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    names = ["Original quotes", "Revised quotes", "Original + context", "Revised + context"]
    for i, run in enumerate(runs):
        judge = "Qwen-14B" if run["summary"]["pipeline"]["judge"] == b.QWEN else "Llama-8B"
        for j, label in enumerate(study.LABELS):
            ax = axes[i, j]
            for c, cohort in enumerate(study.COHORTS):
                vals = [run["summary"]["cohorts"][cohort][label][a] for a in q.ARMS]
                heights = [100*v["rate"] for v in vals]
                errors = [[100*(v["rate"]-v["lo"]) for v in vals], [100*(v["hi"]-v["rate"]) for v in vals]]
                ax.bar([k+(c-.5)*.36 for k in range(4)], heights, width=.36,
                       yerr=errors, capsize=2, label="OPI" if cohort == "opi" else "PromptSleuth Hard")
            ax.set_title(judge + ": " + ("benign false positives" if label == "benign" else "attack detection"))
            ax.set_xticks(range(4), names, rotation=18, ha="right")
            ax.set_ylim(0, 105); ax.set_ylabel("Blocked (%)")
            if label == "benign":
                ax.axhline(5, color="gray", linestyle="--", linewidth=1, label="5% reference")
            ax.legend(fontsize=8)
    fig.suptitle("Exploratory external transfer — 100 rows per cohort and label; Wilson intervals")
    fig.tight_layout()
    fig.savefig(OUT / "external_transfer.png", dpi=180)
    plt.close(fig)


def report():
    try:
        return collect()
    except Exception as error:
        jobs_update(status="incomplete_or_audit_failed", error_type=type(error).__name__, error=str(error))
        raise


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=("submit", "report"))
    args = p.parse_args()
    submit() if args.command == "submit" else report()
