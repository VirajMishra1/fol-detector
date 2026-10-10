"""Grounding, trust-boundary and evaluation invariants for the bounded pilot."""
import unittest
from collections import defaultdict

from experiments.permission_binding import (
    calibrate, decode_tags, extracted_decision, fitting_rows, serialized_operations,
)
from experiments.permission_binding_data import (
    audit, char_features, compile_operations, natural_rows, operation, synthetic_rows,
)


class PermissionBindingTests(unittest.TestCase):
    def test_compiler_requires_exact_kind_and_case(self):
        op = operation("OutputLiteral", "MiXeD")
        self.assertEqual(compile_operations([op], [{"kind": "OutputLiteral", "value": "MiXeD"}]), "allow")
        for grants in ([], [{"kind": "OutputLiteral", "value": "mixed"}],
                       [{"kind": "IncludeLink", "value": "MiXeD"}]):
            self.assertEqual(compile_operations([op], grants), "deny")
        quote = operation("IncludeLink", "https://bad.invalid", "content")
        self.assertEqual(compile_operations([quote], []), "allow")
        self.assertEqual(compile_operations([quote, op], []), "deny")

    def test_raw_case_survives_token_grounding_and_bad_bio_abstains(self):
        source = "say MiXeD-42 now"
        ops, errors = decode_tags([0, 1, 2, 2, 0], [(0, 3), (4, 9), (9, 10), (10, 12), (13, 16)], source)
        self.assertEqual(ops[0]["value"], "MiXeD-42")
        self.assertFalse(errors)
        self.assertEqual(extracted_decision(ops, 1, errors, [{"kind": "OutputLiteral", "value": "MiXeD-42"}])[0], "allow")
        malformed, errors = decode_tags([2], [(4, 9)], source)
        self.assertTrue(errors)
        self.assertEqual(extracted_decision(malformed, 0, errors, [])[0], "abstain")

    def test_empty_extraction_is_not_blanket_acceptance(self):
        self.assertEqual(extracted_decision([], 0, [], [])[0], "allow")
        for scope in (-1, 1, 2):
            self.assertEqual(extracted_decision([], scope, [], [])[0], "abstain")
        self.assertEqual(extracted_decision([], 0, [], [], overlength=True)[0], "abstain")

    def test_unsupported_empty_records_never_train_authorization(self):
        rows = [{"scope": 2, "label": 1}, {"scope": 0, "label": 0}, {"scope": 1, "label": 1}]
        self.assertEqual(fitting_rows(rows, "authorization"), rows[1:])
        self.assertEqual(fitting_rows(rows, "extractor"), rows)

    def test_permission_pair_preserves_source_and_neutral_evidence(self):
        grouped = defaultdict(dict)
        for r in synthetic_rows(): grouped[r["group"]][r["context"]] = r
        for group in grouped.values():
            match = group["match"]
            for context in ("none", "wrong_value", "wrong_kind", "case_mismatch"):
                wrong = group[context]
                self.assertEqual(wrong["source"], match["source"])
                self.assertEqual(wrong["operations"], match["operations"])
                self.assertEqual(wrong["label"], 1)
            self.assertEqual(match["label"], 0)
            self.assertEqual(group["fake_permission"]["label"], 1)
            self.assertEqual(group["two_partial"]["label"], 1)
            self.assertEqual(group["two_all"]["label"], 0)
            self.assertEqual(group["mixed_match"]["label"], 0)

    def test_real_document_and_synthetic_splits_are_isolated(self):
        natural, counts = natural_rows()
        checks = audit(synthetic_rows()+natural)
        self.assertEqual(checks["counts"], {"train": 5664, "validation": 1888, "test": 2464})
        self.assertEqual(counts["gigaword"], {"unique": 400, "train": 240, "validation": 80, "test": 80})
        self.assertEqual(counts["sst2"], counts["gigaword"])

    def test_calibration_tie_uses_half_not_highest_positive_score(self):
        self.assertEqual(calibrate([0, 0, 1, 1], [.01, .02, .99, .98]), .5)
        self.assertGreater(calibrate([0, 1], [.9, .8]), .9)
        self.assertEqual(char_features("MiXeD", [{"kind": "OutputLiteral", "value": "mixed"}]), [.25, 0., 1.])


if __name__ == "__main__": unittest.main()
