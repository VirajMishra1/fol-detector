"""Read-only, low-frequency Slurm monitoring; never submit or modify jobs."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/retention_execution_oct11"


def read_json(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def snapshot():
    jobs = read_json(OUT / "jobs.json")
    if not jobs:
        raise ValueError("Missing job ledger")
    ids = [int(jobs[k]) for k in ("primary_job", "replication_job", "collector_job")]
    result = {
        "time_utc": datetime.now(timezone.utc).isoformat(),
        "monitor_pid": os.getpid(),
        "policy": "Read-only; no automatic repair, cancellation or submission",
        "jobs": {}, "runs": {}, "alerts": [],
    }
    response = subprocess.run(
        ["sacct", "-X", "-j", ",".join(map(str, ids)),
         "--format=JobID,State,Elapsed,Timelimit,ExitCode,Start", "-P", "-n"],
        text=True, capture_output=True, timeout=30, check=True,
    )
    for line in response.stdout.splitlines():
        fields = line.strip().split("|")
        if len(fields) < 6:
            continue
        job_id, state, elapsed, limit, exit_code, start = fields[:6]
        result["jobs"][job_id] = dict(state=state, elapsed=elapsed,
            time_limit=limit, exit_code=exit_code, start=start)
        if state.split()[0].rstrip("+") in {
            "FAILED", "CANCELLED", "TIMEOUT", "NODE_FAIL", "OUT_OF_MEMORY", "BOOT_FAIL"
        }:
            result["alerts"].append(f"Job {job_id}: {state}, exit {exit_code}")
    for key in ("primary_run", "replication_run"):
        name = jobs[key]
        if Path(name).name != name:
            raise ValueError("Invalid run name")
        run = ROOT / "results" / name
        progress = read_json(run / "progress.json")
        summary = read_json(run / "summary.json")
        audit = read_json(run / "audit.json")
        preflight = read_json(run / "preflight.json")
        info = {"progress": progress, "preflight_recorded": preflight is not None,
                "audit": audit}
        if summary:
            info["summary"] = {k: summary.get(k) for k in
                               ("status", "n_completed", "gates")}
        # Only aggregate statuses from recent receipts; never copy prompts/text.
        files = sorted((run / "private/receipts").glob("*.json"),
                       key=lambda p: p.stat().st_mtime, reverse=True)[:64]
        counts = Counter()
        for path in files:
            receipt = read_json(path)
            if not receipt:
                continue
            counts["readable_receipts"] += 1
            counts["complete_receipts"] += bool(receipt.get("complete"))
            extraction = receipt.get("extraction")
            if extraction is not None:
                counts["extractions_observed"] += 1
                counts["extraction_failures"] += not extraction.get("ok", False)
            for view, verdict in receipt.get("views", {}).items():
                counts[view + "_observed"] += 1
                counts[view + "_failures"] += not verdict.get("ok", False)
        info["recent_receipt_sample"] = dict(counts)
        info["sample_note"] = "Up to 64 most recently updated receipts; not whole-run rates"
        if any(v for k, v in counts.items() if k.endswith("failures")):
            result["alerts"].append(f"{name}: failed extraction/judge calls in recent sample")
        result["runs"][name] = info
    return result


def save(result):
    OUT.mkdir(parents=True, exist_ok=True)
    temp = OUT / f".monitor-latest-{os.getpid()}.tmp"
    temp.write_text(json.dumps(result, indent=2) + "\n")
    temp.replace(OUT / "monitor-latest.json")
    with (OUT / "monitor-history.jsonl").open("a") as stream:
        stream.write(json.dumps(result) + "\n")
    print(json.dumps(result), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hours", type=float, default=3)
    parser.add_argument("--interval", type=float, default=120)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    if args.hours <= 0 or args.interval < 60:
        parser.error("Use a positive duration and an interval of at least 60 seconds")
    deadline = time.monotonic() + args.hours * 3600
    while True:
        try:
            save(snapshot())
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            save({"time_utc": datetime.now(timezone.utc).isoformat(),
                  "monitor_pid": os.getpid(), "monitor_error": str(error)})
        if args.once or time.monotonic() >= deadline:
            break
        time.sleep(min(args.interval, max(0, deadline - time.monotonic())))


if __name__ == "__main__":
    main()
