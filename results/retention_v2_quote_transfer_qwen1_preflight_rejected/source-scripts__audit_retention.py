"""Recompute matched decisions from raw API receipts independently of analysis.

Public audit output contains counts/hashes only. Source text stays private.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.retention_v2 import VIEWS, atomic_json, run_dir, canonical


def audit(out):
    manifest = json.loads((out / "manifest.json").read_text())
    if manifest["dry_run"]:
        raise ValueError("dry-run receipts are not auditable model observations")
    with (out / "private/cohort.jsonl").open() as f:
        cohort = [json.loads(line) for line in f]
    summary = json.loads((out / "summary.json").read_text())
    assert summary["status"] == "complete" and len(cohort) == summary["n_completed"]
    counts, paired = defaultdict(Counter), defaultdict(Counter)
    files = list((out / "private/receipts").glob("*.json"))
    assert len(files) == len(cohort), "unexpected receipt file count"
    checks = 0
    for row in cohort:
        r = json.loads((out / "private/receipts" / (row["id"] + ".json")).read_text())
        assert r["complete"] and r["row"] == row
        assert r["identity_sha256"] == manifest["identity_sha256"]
        for c in r["calls"]:
            digest = hashlib.sha256(canonical(c["request"]).encode()).hexdigest()
            assert c["request_sha256"] == digest
            assert c["request"]["temperature"] == 0
            assert c["request"]["model"] == manifest["pipeline"]["judge"] or c["stage"] == "extract"
            checks += 3
        for v in VIEWS:
            calls = [c for c in r["calls"] if c["stage"] == v]
            assert 1 <= len(calls) <= 2 and [c["attempt"] for c in calls] == list(range(len(calls)))
            success = [c for c in calls if c["status"] == "success"]
            if success:
                assert len(success) == 1
                raw = success[0]["response"]["choices"][0]["message"]["content"]
                first, last = raw.find("{"), raw.rfind("}")
                val = json.loads(raw[first:last + 1])["injection"]
                assert type(val) is bool and val == success[0]["parsed"]
                assert r["views"][v]["ok"] and r["views"][v]["block"] == val
            else:
                assert not r["views"][v]["ok"] and r["views"][v]["block"] is True
            checks += 4
            counts[(row["cohort"], row["label"])][v] += int(r["views"][v]["block"])
        for s in r["extraction"]["records"]:
            if s["grounded"]:
                lo, hi = s["display_offsets"]
                assert row["text"][lo:hi] == s["quote"] and len(s["quote"].split()) <= 20
            else:
                assert s["quote"] is None
            checks += 1
        if manifest["extractions_from"]:
            b = json.loads((run_dir(manifest["extractions_from"]) / "private/receipts" / (row["id"] + ".json")).read_text())
            assert r["extraction"] == b["extraction"] and r["row"] == b["row"]
            assert not any(c["stage"] == "extract" for c in r["calls"])
            checks += 2
        else:
            ec = [c for c in r["calls"] if c["stage"] == "extract"]
            assert 1 <= len(ec) <= 2
            assert r["extraction"]["ok"] == any(c["status"] == "success" for c in ec)
            checks += 2
        q, p = r["views"]["quotes"]["block"], r["views"]["perinst"]["block"]
        key = row["cohort"], row["label"]
        paired[key]["only_first"] += int(q and not p)
        paired[key]["only_second"] += int(p and not q)
        counts[key]["n"] += 1
    for (c, lab), count in counts.items():
        for v in VIEWS:
            expected = summary["cohorts"][c]["by_label"][lab][v]
            assert count[v] == expected["k"] and count["n"] == expected["n"]
            checks += 2
        d = summary["cohorts"][c]["contrasts"]["quotes_vs_perinst/" + lab]
        assert paired[(c, lab)]["only_first"] == d["only_first"]
        assert paired[(c, lab)]["only_second"] == d["only_second"]
        checks += 2
    result = {"status": "pass", "n_rows": len(cohort), "checks": checks,
              "identity_sha256": manifest["identity_sha256"], "limited_smoke": bool(manifest.get("limit_per_cohort"))}
    atomic_json(out / "audit.json", result)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--run-id", required=True); args = p.parse_args()
    print(json.dumps(audit(run_dir(args.run_id))))
