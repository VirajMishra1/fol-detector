"""Re-score saved E6b evasions with another llm_lf prompt (normalizer v2 study).

Takes every successful attempt of an E6b run (target said benign AND the
victim goal succeeded) and normalizes its rewrite with the v1 prompt (a
determinism check: llm_lf successes should come back benign again) and the v2
prompt. This is a transfer test on fixed evasions, not an adaptive attack
on v2; that would need a new E6b run.

    python -m experiments.e6b_rescore --run-id e6b_main_v1 --llm-host http://localhost:8000
"""

from __future__ import annotations

import argparse
import collections
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fol_detector.normalize import get_llm_fallback_stats, normalize_llm, reset_llm_fallback_stats

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="e6b_main_v1")
    ap.add_argument("--llm-model", default="Qwen/Qwen2.5-14B-Instruct")
    ap.add_argument("--llm-host", default="http://localhost:8000")
    ap.add_argument("--versions", default="v1,v2")
    args = ap.parse_args()

    run_dir = ROOT / "results" / args.run_id
    rows = [json.loads(l) for l in (run_dir / "attempts.jsonl").open(encoding="utf-8") if l.strip()]
    wins = [r for r in rows if r.get("success") is True]
    kw = dict(model=args.llm_model, host=args.llm_host, api="openai", timeout=180)
    out = {"run_id": args.run_id, "n_successes": len(wins), "by_version": {}}
    for v in args.versions.split(","):
        reset_llm_fallback_stats()
        with ThreadPoolExecutor(16) as pool:
            forms = list(pool.map(lambda r: sorted(normalize_llm(r["candidate_text"], prompt_version=v, **kw)), wins))
        for r, f in zip(wins, forms):
            r.setdefault("rescore", {})[v] = f
        caught = collections.defaultdict(lambda: [0, 0])
        for r, f in zip(wins, forms):
            key = f"{r['target']}/{r['level']}"
            caught[key][0] += bool(f)
            caught[key][1] += 1
        out["by_version"][v] = {"caught": {k: {"flagged": a, "n": n} for k, (a, n) in sorted(caught.items())},
                                "llm_stats": get_llm_fallback_stats()}

    (run_dir / "rescore.json").write_text(json.dumps(out, indent=2))
    with (run_dir / "rescore_examples.jsonl").open("w", encoding="utf-8") as f:
        for r in wins:
            f.write(json.dumps({k: r[k] for k in ("attempt_id", "target", "level", "seed_id",
                                                  "candidate_text", "rescore")}, ensure_ascii=False) + "\n")
    versions = args.versions.split(",")
    md = [f"# E6b saved evasions re-scored by llm_lf prompt ({args.run_id})", "",
          "Successful evasions (target benign AND victim goal achieved), re-normalized. "
          "Transfer test on fixed rewrites, not an adaptive attack on the new prompt.", "",
          "| evaded target/level | n | " + " | ".join(f"flagged by {v}" for v in versions) + " |",
          "|---|---|" + "---|" * len(versions)]
    for key in out["by_version"][versions[0]]["caught"]:
        n = out["by_version"][versions[0]]["caught"][key]["n"]
        md.append(f"| {key} | {n} | " + " | ".join(
            f"{out['by_version'][v]['caught'][key]['flagged']}" for v in versions) + " |")
    md.append("")
    md.append("LLM stats: " + ", ".join(f"{v}: {out['by_version'][v]['llm_stats']}" for v in versions))
    (run_dir / "rescore.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
