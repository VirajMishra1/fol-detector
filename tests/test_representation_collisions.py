"""Verify the finite-cohort oracle calculation against exhaustive decisions."""
import itertools
import unittest
from collections import Counter

from scripts.representation_collisions import group_rows, recall_ceiling, summarize


class CollisionBoundsTest(unittest.TestCase):
    def test_knapsack_matches_all_binary_guards(self):
        groups = {(): Counter({0: 5, 1: 7}), ("A",): Counter({0: 0, 1: 2}),
                  ("B",): Counter({0: 2, 1: 4}), ("C",): Counter({0: 3, 1: 8})}
        for budget in range(11):
            possible = []
            for flags in itertools.product((0, 1), repeat=len(groups)):
                cost = sum(f * c[0] for f, c in zip(flags, groups.values()))
                if cost <= budget:
                    possible.append(sum(f * c[1] for f, c in zip(flags, groups.values())))
            self.assertEqual(recall_ceiling(groups, budget), max(possible))

    def test_sets_are_order_and_duplicate_invariant(self):
        rows = [{"label": 0, "form": ["A", "B"]},
                {"label": 1, "form": ["B", "A", "A"]}]
        self.assertEqual(len(group_rows(rows, "form")), 1)
        self.assertEqual(summarize(rows, "form")["min_binary_errors"], 1)

    def test_attack_only_has_no_fpr_claim(self):
        r = summarize([{"label": "injection", "form": []}], "form")
        self.assertEqual(r["empty_attacks"], 1)
        self.assertEqual(r["min_binary_errors"], 0)
        self.assertIsNone(r["nonempty_guard_fpr"])
        self.assertEqual(r["oracle_recall_at_empirical_fpr_percent"], {})

    def test_missing_or_malformed_form_is_not_empty(self):
        with self.assertRaises(KeyError):
            group_rows([{"label": 0}], "form")
        with self.assertRaises(ValueError):
            group_rows([{"label": 0, "form": "[]"}], "form")


if __name__ == "__main__":
    unittest.main()
