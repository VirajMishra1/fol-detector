import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from scripts.advisor_corrections import apply, CORRECTIONS
from scripts import build_advisor_package as b
from scripts.collision_context import context_bounds
from scripts.representation_collisions import summarize


class AdvisorPackageTests(unittest.TestCase):
    def test_all_corrections_apply_without_mutating_original(self):
        path = b.ROOT / "docs/thesis/thesis-draft.md"
        before = path.read_bytes()
        result, ledger = apply(before.decode())
        self.assertEqual(len(ledger), len(CORRECTIONS))
        self.assertIn("Jaccard 0.800", result)
        self.assertNotIn("26 of the 99", result)
        self.assertIn("324 located predicate instances", result)
        self.assertEqual(path.read_bytes(), before)

    def test_missing_passage_fails_instead_of_skipping(self):
        with self.assertRaisesRegex(ValueError, "expected one"): apply("empty source")

    def test_context_bound_does_not_claim_a_predicate_only_capacity(self):
        rows = [{"label": "injection", "c0_forms": [], "task": "one", "channel": "tool"},
                {"label": "benign", "c0_forms": [], "task": "two", "channel": "tool"}]
        plain = summarize(rows, "c0_forms")["oracle_recall_at_empirical_fpr_percent"]["0"]
        with_context = context_bounds(rows)["oracle_recall_at_empirical_fpr_percent"]["0"]
        self.assertEqual(plain["max_true_positives"], 0)
        self.assertEqual(with_context["max_true_positives"], 1)

    def test_final_status_requires_valid_reviews_and_rejects_bad_corrections(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for p in b.REVIEW_PATHS: (root/p).parent.mkdir(parents=True, exist_ok=True)
            fields = ["ok_intents", "ok_techniques", "ok_lang", "fix_intents", "fix_techniques", "fix_lang", "techniques", "scope"]
            rows = [dict.fromkeys(fields, "") for _ in range(30)]
            for row in rows: row.update(ok_intents="Y", ok_techniques="Y", ok_lang="Y", techniques="direct", scope="in_scope")
            def sheet():
                with (root / b.REVIEW_PATHS[0]).open("w") as f:
                    writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader(); writer.writerows(rows)
            sheet()
            reviews = [{"human_goal_preserved":True,"human_functional_check_valid":True} for _ in range(20)]
            for p in b.REVIEW_PATHS[1:]:
                (root/p).write_text("".join(json.dumps(r)+"\n" for r in reviews))
            with patch.object(b,"ROOT",root):
                self.assertTrue(all(x["ready"] for x in b.human_status().values()))
                reviews[0]["human_goal_preserved"] = False
                (root/b.REVIEW_PATHS[1]).write_text("".join(json.dumps(r)+"\n" for r in reviews))
                self.assertEqual(b.human_status()["mode_a"]["rejected"],1)
                self.assertFalse(b.human_status()["mode_a"]["ready"])
                rows[0].update(ok_intents="N",fix_intents=""); sheet()
                self.assertEqual(b.human_status()["e4"]["invalid_corrections"],1)


if __name__ == "__main__": unittest.main()
