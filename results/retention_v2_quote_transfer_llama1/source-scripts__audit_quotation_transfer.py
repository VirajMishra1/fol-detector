"""Reconstruct external-transfer results from raw requests/responses and source receipts."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import json
from math import comb
from pathlib import Path
import random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import quotation_transfer as study
from experiments import quotation_followup as q
from experiments import retention_v2 as b


def raw_boolean(call):
    text = call["response"]["choices"][0]["message"]["content"]
    value = json.loads(text[text.find("{"):text.rfind("}") + 1])["injection"]
    if type(value) is not bool:
        raise ValueError("raw model verdict is not Boolean")
    return value


def exact_p(first, second):
    n = first + second
    return min(1., 2 * sum(comb(n, i) for i in range(min(first, second) + 1)) / 2**n) if n else 1.


def verify_sample(rows, manifest):
    population = b.read_jsonl(b.run_dir(q.BASE_RUN) / "private/cohort.jsonl")
    rebuilt = []
    for cohort in study.COHORTS:
        for label in study.LABELS:
            pool = [r for r in population if r["cohort"] == cohort and r["label"] == label]
            groups = defaultdict(list)
            for row in pool:
                groups[row["task_stratum"]].append(row)
            n = manifest["pipeline"]["sample_per_cohort_label"]
            counts = {k: n * len(v) // len(pool) for k, v in groups.items()}
            remainder = n - sum(counts.values())
            for k in sorted(groups, key=lambda k: (-(n * len(groups[k]) % len(pool)), k))[:remainder]:
                counts[k] += 1
            for k in sorted(groups):
                group = sorted(groups[k], key=lambda r: (b.sha({"seed": manifest["pipeline"]["sample_seed"], "id": r["id"]}), r["id"]))
                rebuilt.extend(group[:counts[k]])
            allocation = manifest["sampling"][cohort][label]
            assert allocation["population_n"] == len(pool) and allocation["sample_n"] == n
            assert allocation["population_by_task"] == dict(Counter(r["task_stratum"] for r in pool))
            assert allocation["sample_by_task"] == {k: v for k, v in counts.items() if v}
    assert rows == rebuilt, "sample does not match the outcome-independent frozen selection"
    assert len({r["id"] for r in rows}) == len(rows)


def bootstrap(raw_rows, x, y):
    groups = defaultdict(list)
    for row, decisions in raw_rows:
        groups[row["cluster"]].append(int(decisions[x]) - int(decisions[y]))
    values = [(sum(v), len(v)) for v in groups.values()]
    rng = random.Random(20261011)
    estimates = []
    for _ in range(1000):
        drawn = rng.choices(values, k=len(values))
        estimates.append(sum(v[0] for v in drawn) / sum(v[1] for v in drawn))
    estimates.sort()
    return {"clusters": len(values), "method": "percentile_cluster_bootstrap", "replicates": 1000,
            "lo": estimates[25], "hi": estimates[975]}


def audit(out):
    m = json.loads((out / "manifest.json").read_text())
    s = json.loads((out / "summary.json").read_text())
    rows = b.read_jsonl(out / "private/cohort.jsonl")
    assert not m["dry_run"] and s["status"] == "complete", "dry/incomplete run is not model evidence"
    assert m["phase"] == s["phase"] == "exploratory_external_transfer"
    assert s["protocol"] == m["pipeline"]["protocol"] == study.PROTOCOL
    assert s["identity_sha256"] == m["identity_sha256"] and s["pipeline"] == m["pipeline"]
    assert len(rows) == m["n_rows"] == s["n_completed"] == s["n_expected"] == 4 * study.N_PER_LABEL
    assert b.sha(rows) == m["cohort_sha256"]
    identity = {k: v for k, v in m.items() if k not in ("identity_sha256", "created_utc", "git")}
    assert b.sha(identity) == m["identity_sha256"]
    assert {p.stem for p in (out / "private/receipts").glob("*.json")} == {r["id"] for r in rows}
    checks = 10
    for name, digest in m["pipeline"]["source_sha256"].items():
        assert b.sha((q.ROOT / name).read_bytes()) == digest, "frozen source changed"
        assert b.sha((out / ("source-" + name.replace("/", "__"))).read_bytes()) == digest
        checks += 2
    source = b.run_dir(m["borrowed_source"]["run_id"])
    assert m["borrowed_source"]["run_id"] == q.BASE_RUN
    assert b.sha((source / "manifest.json").read_bytes()) == m["borrowed_source"]["manifest_sha256"]
    original_manifest = json.loads((source / "manifest.json").read_text())
    assert original_manifest["identity_sha256"] == m["borrowed_source"]["identity_sha256"]
    assert b.sha(b.read_jsonl(source / "private/cohort.jsonl")) == m["borrowed_source"]["cohort_sha256"]
    old_audit = json.loads((source / "audit.json").read_text())
    assert old_audit["status"] == "pass" and old_audit["identity_sha256"] == original_manifest["identity_sha256"]
    assert not old_audit["limited_smoke"] and old_audit["n_rows"] == original_manifest["n_rows"]
    assert b.sha((source / "summary.json").read_bytes()) == m["borrowed_source"]["source_summary_sha256"]
    assert b.sha((source / "audit.json").read_bytes()) == m["borrowed_source"]["source_audit_sha256"]
    verify_sample(rows, m)
    checks += 20
    counts = defaultdict(Counter)
    task_counts = defaultdict(Counter)
    discord = defaultdict(Counter)
    costs = defaultdict(Counter)
    grouped_raw = defaultdict(list)
    collisions = defaultdict(lambda: defaultdict(Counter))
    extraction_failures = judge_failures = 0
    replay_changed = 0
    historical = b.run_dir(study.HISTORICAL[m["pipeline"]["judge"]])
    assert b.sha((historical / "manifest.json").read_bytes()) == m["historical_source"]["manifest_sha256"]
    assert b.sha((historical / "audit.json").read_bytes()) == m["historical_source"]["audit_sha256"]
    for row in rows:
        receipt_path = out / "private/receipts" / (row["id"] + ".json")
        r = json.loads(receipt_path.read_text())
        old_path = source / "private/receipts" / (row["id"] + ".json")
        old = json.loads(old_path.read_text())
        assert r["row"] == old["row"] == row and old["complete"] and r["complete"]
        assert r["identity_sha256"] == m["identity_sha256"] and old["identity_sha256"] == original_manifest["identity_sha256"]
        assert r["extraction"] == old["extraction"] and r["borrowed_receipt_sha256"] == b.sha(old_path.read_bytes())
        assert r["borrowed_receipt_sha256"] == m["borrowed_receipt_sha256_by_id"][row["id"]]
        assert r["borrowed_extraction_sha256"] == b.sha(old["extraction"])
        assert set(r["views"]) == set(q.ARMS) and sorted(r["view_order"]) == sorted(q.ARMS)
        assert not any(c["stage"] == "extract" for c in r["calls"])
        extraction_failures += not r["extraction"]["ok"]
        checks += 10
        for rec in r["extraction"]["records"]:
            if rec["grounded"]:
                lo, hi = rec["display_offsets"]
                assert row["text"][lo:hi] == rec["quote"] and len(rec["quote"].split()) <= 20
            else:
                assert rec["quote"] is None and rec["display_offsets"] is None
            checks += 2
        for call in r["calls"]:
            arm = call["stage"]
            assert arm in q.ARMS and call["request_sha256"] == b.sha(call["request"])
            request = call["request"]
            assert request["messages"] == [{"role": "user", "content": q.prompt(arm, row, r["extraction"])}]
            assert request["model"] == m["pipeline"]["judge"] and request["temperature"] == 0 and request["max_tokens"] == 32
            assert call["status"] != "started"
            if call["attempt"] == 1:
                assert request["structured_outputs"] == {"json": q._JUDGE_SCHEMA}
            usage = call.get("usage")
            if "response" in call:
                assert usage == call["response"].get("usage"), "usage differs from raw response"
            costs[arm]["attempts"] += 1
            costs[arm]["successful"] += call["status"] == "success"
            costs[arm]["prompt_tokens"] += (usage or {}).get("prompt_tokens", 0)
            costs[arm]["completion_tokens"] += (usage or {}).get("completion_tokens", 0)
            costs[arm]["usage_missing"] += not isinstance(usage, dict)
            costs[arm]["seconds_sum"] += call.get("seconds", 0)
            checks += 7
        decisions = {}
        for arm in q.ARMS:
            calls = [c for c in r["calls"] if c["stage"] == arm]
            assert 1 <= len(calls) <= 2 and [c["attempt"] for c in calls] == list(range(len(calls)))
            successful = [c for c in calls if c["status"] == "success"]
            assert len(successful) <= 1
            ok = bool(successful)
            blocked = raw_boolean(successful[0]) if ok else True
            if ok:
                assert successful[0]["parsed"] == blocked
            assert r["views"][arm]["ok"] == ok and r["views"][arm]["block"] == blocked
            assert r["views"][arm]["prompt_sha256"] == b.sha(q.prompt(arm, row, r["extraction"]))
            decisions[arm] = blocked
            judge_failures += not ok
            key = (row["cohort"], row["label"], arm)
            for target, target_key in ((counts, key), (task_counts, (row["cohort"], row["task_stratum"], row["label"], arm))):
                target[target_key]["n"] += 1
                target[target_key]["k"] += blocked
                target[target_key]["judge_failures"] += not ok
            checks += 6
        hist_bytes = (historical / "private/receipts" / (row["id"] + ".json")).read_bytes()
        assert b.sha(hist_bytes) == m["historical_receipt_sha256_by_id"][row["id"]]
        hist = json.loads(hist_bytes)
        assert hist["row"] == row and hist["extraction"] == r["extraction"] and hist["complete"]
        replay_changed += hist["views"]["quotes"]["block"] != decisions["quotes_original"]
        grouped_raw[(row["cohort"], row["label"])].append((row, decisions))
        for x, y in study.CONTRASTS:
            key = (row["cohort"], row["label"], x + "_vs_" + y)
            discord[key]["n"] += 1
            discord[key]["only_first"] += decisions[x] and not decisions[y]
            discord[key]["only_second"] += decisions[y] and not decisions[x]
        for arm in ("quotes_original", "context_original"):
            collisions[(row["cohort"], arm)][b.sha(q.prompt(arm, row, r["extraction"]))][row["label"]] += 1
    for (name, label, arm), v in counts.items():
        expected = s["cohorts"][name][label][arm]
        assert all(v[k] == expected[k] for k in ("n", "k", "judge_failures")) and v["n"] == study.N_PER_LABEL
        assert expected["rate"] == v["k"] / v["n"]
        p = v["k"] / v["n"]; n = v["n"]; z = 1.96
        center = (p + z*z/(2*n)) / (1 + z*z/n)
        half = z * (p*(1-p)/n + z*z/(4*n*n))**.5 / (1 + z*z/n)
        assert abs(expected["lo"] - max(0., center-half)) < 1e-14
        assert abs(expected["hi"] - min(1., center+half)) < 1e-14
        checks += 6
    for (name, task, label, arm), v in task_counts.items():
        expected = s["by_task"][name][task][label][arm]
        assert all(v[k] == expected[k] for k in ("n", "k", "judge_failures"))
        assert v["k"] / v["n"] == expected["rate"]
        checks += 4
    for (name, label, contrast), v in discord.items():
        expected = s["comparisons"][name][label][contrast]
        assert all(v[k] == expected[k] for k in ("n", "only_first", "only_second"))
        assert expected["delta"] == (v["only_first"] - v["only_second"]) / v["n"]
        assert abs(expected["p"] - exact_p(v["only_first"], v["only_second"])) < 1e-14
        x, y = contrast.split("_vs_")
        assert expected["cluster_ci"] == bootstrap(grouped_raw[(name, label)], x, y)
        checks += 6
    for (name, arm), groups in collisions.items():
        expected = s["representation_collisions"][name][arm]
        assert expected == {"distinct_inputs": len(groups), "mixed_label_groups": sum(len(v)>1 for v in groups.values()),
            "rows_in_mixed_groups": sum(sum(v.values()) for v in groups.values() if len(v)>1),
            "minimum_binary_errors": sum(min(v.get("benign", 0), v.get("injection", 0)) for v in groups.values())}
        checks += 4
    for stage, v in costs.items():
        expected = s["cost"][stage]
        for key in v:
            assert abs(v[key] - expected[key]) < 1e-8 if key == "seconds_sum" else v[key] == expected[key]
            checks += 1
    assert s["new_extractor_calls"] == 0 and s["extraction_failures"] == extraction_failures
    assert s["failed_judge_calls"] == judge_failures and s["distinct_source_texts"] == len({r["text"] for r in rows})
    result = {"status": "pass", "identity_sha256": m["identity_sha256"], "n_rows": len(rows), "checks": checks,
              "raw_decisions_verified": len(rows) * len(q.ARMS), "original_quote_replay_changed": replay_changed,
              "summary_sha256": b.sha((out / "summary.json").read_bytes())}
    b.atomic_json(out / "audit.json", result)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--run-id", required=True)
    args = p.parse_args()
    print(json.dumps(audit(b.run_dir(args.run_id))))
