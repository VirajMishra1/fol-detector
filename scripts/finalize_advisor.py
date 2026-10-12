"""Wait for frozen jobs and human reviews; build a final package only if ready."""
import argparse
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build_advisor_package import ROOT, RUNS, human_status


def gpu_finished():
    for run in RUNS:
        path = ROOT / "results" / run / "summary.json"
        if not path.exists(): return False
        try:
            s = json.loads(path.read_text())
            if s["status"] != "complete" or s["n_completed"] != 6366 or not s["gates"]: return False
        except (ValueError, KeyError): return False
    return True


def render_pdf():
    subprocess.run(["bash", "-l", "scripts/build_advisor_pdf.sh"], cwd=ROOT, check=True)


def figures():
    subprocess.run([sys.executable, "scripts/plot_retention.py"], cwd=ROOT, check=True)


def build_current(require_final=False):
    # Read the current reporting code after a long wait for annotation.
    command = [sys.executable, "scripts/build_advisor_package.py"]
    if require_final:
        command.append("--require-final")
    subprocess.run(command, cwd=ROOT, check=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--hours", type=float, default=6)
    p.add_argument("--once", action="store_true"); args = p.parse_args()
    deadline = time.monotonic() + args.hours * 3600
    last = None
    while True:
        try:
            humans = human_status(); finished = gpu_finished()
            state = {"human": humans, "experiments_complete": finished}
            if state != last:
                print(json.dumps({"time": dt.datetime.now(dt.timezone.utc).isoformat(), **state}), flush=True)
                last = state
            if finished and all(v["ready"] for v in humans.values()):
                figures(); build_current(require_final=True); render_pdf()
                print("FINAL advisor package generated; no email sent", flush=True)
                break
            reviewed = all(v["done"] == v["total"] for v in humans.values())
            if finished and reviewed:
                figures(); build_current(); render_pdf()
                raise SystemExit("Human corrections/adjudication required; candidate remains UNFINISHED")
            if args.once or time.monotonic() >= deadline:
                build_current(); render_pdf()
                raise SystemExit("Candidate rebuilt; required evidence still incomplete")
            jobs_path = ROOT / "results/retention_execution_oct11/jobs.json"
            if jobs_path.exists():
                jobs = json.loads(jobs_path.read_text())
                for key in ("primary_job", "replication_job"):
                    state_text = subprocess.check_output(["sacct", "-X", "-j", str(jobs[key]),
                        "--format=State", "-P", "-n"], text=True).strip()
                    failed = ("FAILED", "CANCELLED", "TIMEOUT", "NODE_FAIL", "OUT_OF_MEMORY", "BOOT_FAIL")
                    if any(state_text.startswith(s) for s in failed):
                        build_current(); render_pdf()
                        raise SystemExit(f"{key} {jobs[key]} {state_text}: candidate remains unfinished; runtime repair required")
        except (ValueError, OSError) as e:
            print(f"Input not ready: {type(e).__name__}: {e}", flush=True)
            if args.once or time.monotonic() >= deadline: raise
        time.sleep(60)
