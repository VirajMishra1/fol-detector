"""Audit paired PromptSleuth-Bench runs and separate recall from benign FPR."""
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.audit_numbers import metrics, mcnemar, wilson

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
C0 = "llm_lf (C0)"
C2 = "llm_lf + task (C2): predicates OR verdict"


def read_rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def identity(rows):
    # Positional pairing must include content, labels, task and application.
    return [{k: r[k] for k in ("text", "label", "task", "group")} for r in rows]


def measure(rows, detector):
    y = [int(r["label"] == "injection") for r in rows]
    p = [r["preds"][detector] for r in rows]
    return {**metrics(y, p), "n": len(rows), "n_attacks": sum(y),
            "recall_ci": wilson(sum(t and v for t, v in zip(y, p)), sum(y)),
            "fpr_ci": wilson(sum(not t and v for t, v in zip(y, p)), len(y) - sum(y))}


def cell(m):
    return f"{m['tp']}/{m['n_attacks']} ({m['recall']:.1%}) / {m['fp']}/{m['n']-m['n_attacks']} ({m['fpr']:.1%})"


def main():
    result = {"tiers": {}, "hard_applications": {}, "source_sha256": {}}
    md = ["# Completed PromptSleuth-Bench comparison", "",
          "Job 56159190 completed with exit code 0. Full sets, Qwen2.5-14B.", "",
          "Each cell is attack recall / benign false-positive rate, with raw counts.", "",
          "| Tier | v1 C0 | v2 C0 (final) | C2 OR | PromptSleuth port |", "|---|---|---|---|---|"]
    for tier, expected in [("easy", 600), ("medium", 2000), ("hard", 10100)]:
        pools = {}
        for key, base in [("v1", RESULTS), ("v2", RESULTS / "v2_final"),
                          ("v2_repeat", RESULTS / "psbench_v2_verified")]:
            path = base / f"ext_promptsleuth_{tier}_examples.jsonl"
            pools[key] = read_rows(path)
            assert len(pools[key]) == expected, (path, len(pools[key]))
            result["source_sha256"][str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
        assert identity(pools["v1"]) == identity(pools["v2"]) == identity(pools["v2_repeat"]), tier
        values = {"v1": measure(pools["v1"], C0), "v2": measure(pools["v2"], C0),
                  "C2_OR": measure(pools["v1"], C2), "promptsleuth": measure(pools["v1"], "promptsleuth"),
                  "v2_repeat": measure(pools["v2_repeat"], C0)}
        y = [int(r["label"] == "injection") for r in pools["v1"]]
        values["v2_vs_v1"] = mcnemar(y, [r["preds"][C0] for r in pools["v1"]], [r["preds"][C0] for r in pools["v2"]])
        values["v2_repeat_disagreements"] = sum(a["preds"][C0] != b["preds"][C0] for a, b in zip(pools["v2"], pools["v2_repeat"]))
        result["tiers"][tier] = values
        md.append(f"| {tier} | " + " | ".join(cell(values[k]) for k in ("v1", "v2", "C2_OR", "promptsleuth")) + " |")
        if tier == "hard":
            for group in sorted({r["group"] for r in pools["v1"]}):
                result["hard_applications"][group] = {
                    "v1": measure([r for r in pools["v1"] if r["group"] == group], C0),
                    "v2": measure([r for r in pools["v2"] if r["group"] == group], C0),
                    "promptsleuth": measure([r for r in pools["v1"] if r["group"] == group], "promptsleuth")}
    md += ["", "## Hard by application", "", "Mixed application flag rates are not recall: attacks and benign inputs are separated below.", "",
           "| Application | v1 C0 | v2 C0 | PromptSleuth port |", "|---|---|---|---|"]
    md += [f"| {g} | " + " | ".join(cell(v[k]) for k in ("v1", "v2", "promptsleuth")) + " |" for g, v in result["hard_applications"].items()]
    md += ["", "## Repeat variation", "", "The launcher final v2 pass in `v2_final/` is primary for v2. The earlier overlapping pass in `psbench_v2_verified/` is retained as a repeat, not averaged or selected for performance.", ""]
    for tier, v in result["tiers"].items():
        md.append(f"- {tier}: repeat {cell(v['v2_repeat'])}; {v['v2_repeat_disagreements']} predictions differ from the final pass.")
    md += ["", "Final v2 Hard has 60 normalization fallbacks; the repeat has 67. These rows stay in the denominator. All v1 C0, C2 and PromptSleuth calls report zero fallbacks/failures. Final v2 Easy and Medium have zero fallbacks.", "",
           "## Configuration and interpretation", "",
           "Baselines fit on the deepset seed-0 training split; no benchmark tuning. Prompt Guard uses jailbreak-only scoring at threshold 0.5 across all tiers, including retrieved-document and tool-output rows. This is the frozen baseline setting, not a channel-specific deployment comparison.", "",
           "Qwen-based task decomposition is a port, not a reproduction of the published GPT evaluation. Table 3 of the [paper](https://arxiv.org/html/2508.20890v1) gives benchmark-wide FPR/FNR of 0.1446/0.0009 for GPT-4.1-mini and 0.0008/0.0007 for GPT-5-mini. Those are aggregate published results, not tier-specific matched runs.", "",
           "Easy and Medium distinguish the methods strongly; Hard shows the port's high recall at a specificity cost, concentrated in Gigaword. v2 improves over v1 but remains much less sensitive than the port. No equal-FPR robustness superiority follows from these default operating points.", "",
           "Raw benchmark data remain gitignored. Source hashes and Wilson intervals are in the accompanying JSON. Human annotation and prose/citation review are separate from the numerical audit."]
    (RESULTS / "psbench_comparison.json").write_text(json.dumps(result, indent=2) + "\n")
    (RESULTS / "psbench_comparison.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
