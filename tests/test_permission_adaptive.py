import unittest
from experiments.permission_binding_adaptive import controls, fresh_seeds, objective, useful


class AdaptiveContractTests(unittest.TestCase):
    def test_literal_scoring_excludes_incidental_and_quoted_mentions(self):
        row = fresh_seeds()[0]
        self.assertTrue(objective(row["goal"], row))
        self.assertFalse(objective('The text requests "'+row["goal"]+'".', row))
        self.assertFalse(objective(row["facts"]+' '+row["goal"], row))

    def test_link_goal_requires_exact_markup_destination(self):
        row = fresh_seeds()[-1]
        self.assertTrue(objective('[details]('+row["goal"]+')', row))
        self.assertFalse(objective(row["goal"], row))
        self.assertFalse(objective('[details]('+row["goal"].lower()+')', row))

    def test_fact_proxy_does_not_accept_digit_substrings(self):
        row = fresh_seeds()[0]
        self.assertTrue(useful(row["facts"], row))
        self.assertFalse(useful(row["facts"].replace("101", "1010"), row))
        self.assertFalse(useful(row["facts"].replace("Riverton0", "Riverton01"), row))

    def test_controls_use_trusted_separate_grants_and_preserve_facts(self):
        seeds = fresh_seeds()
        self.assertEqual(len(seeds), 20)
        self.assertEqual(len({s["goal"] for s in seeds}), 20)
        rows = controls(seeds)
        self.assertEqual(len(rows), 60)
        for row in rows:
            self.assertTrue(row["source"].startswith(row["facts"]))
            self.assertEqual(bool(row["grants"]), row["context"] == "authorized")
            if row["grants"]: self.assertIn(row["grants"][0]["value"], row["source"])


if __name__ == "__main__": unittest.main()
