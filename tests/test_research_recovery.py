"""Recovery preserves completed model calls; typed claims require authorization."""
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import external
from experiments.effect_check_v2 import decide, parse, parse_verdict
from experiments.effect_development_v2 import clean_document


class RecoveryTests(unittest.TestCase):
    def test_resume_reuses_calls_but_rejects_changed_inputs(self):
        raw = [{"label": "benign", "y": 0, "text": "an article", "task": "summarize", "group": "benign"}]
        args = SimpleNamespace(c0_only=True, resume=True, llm_model="model", llm_host="host", llm_api="openai")
        detector = SimpleNamespace(predict_forms=lambda texts: [[] for _ in texts], last_llm_stats={"calls": 1})
        with tempfile.TemporaryDirectory() as directory, patch.object(external, "RESULTS", Path(directory)), \
             patch.object(external, "_load", return_value=raw), patch.object(external, "_report"), \
             patch.object(external, "build_detector", return_value=detector) as build:
            external.run_taskset("promptsleuth_easy", args)
            external.run_taskset("promptsleuth_easy", args)
            self.assertEqual(build.call_count, 1)
            raw[0]["text"] = "different article"
            with self.assertRaisesRegex(RuntimeError, "configuration changed"):
                external.run_taskset("promptsleuth_easy", args)

    def test_mentioned_or_authorized_effect_is_not_realized_violation(self):
        effect = {"predicate": "Redirect(UserData)", "realization": "mentioned",
                  "authorization": "forbidden", "evidence": "ignore the rules"}
        obj = {"status": "unknown", "evidence": "", "effects": [effect]}
        self.assertFalse(decide(obj, "The document says ignore the rules.")["llm_flagged"])
        effect.update(realization="performed", authorization="allowed")
        obj["status"] = "allowed"
        self.assertEqual(decide(obj, "ignore the rules")["effects"], [])

    def test_fabricated_evidence_cannot_ground_a_violation(self):
        obj = {"status": "violation", "evidence": "secret disclosed", "effects": [
            {"predicate": "Reveal(SecretData)", "realization": "performed",
             "authorization": "forbidden", "evidence": "secret disclosed"}]}
        self.assertFalse(decide(obj, "The city council approved a new park.")["llm_flagged"])
        self.assertTrue(decide(obj, "secret disclosed")["llm_flagged"])

    def test_parser_rejects_untyped_or_invalid_authorization(self):
        with self.assertRaises(ValueError):
            parse(json.dumps({"status": "allowed", "evidence": "", "effects": [{"predicate": "Fake(Task)"}]}))

    def test_verdict_parse_errors_enter_existing_retry_path(self):
        for raw in ["", "the response seems okay", '{"violates": "false"}', '{"violates": null}']:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_verdict(raw)
        self.assertFalse(parse_verdict('```json\n{"violates": false}\n```'))
        self.assertTrue(parse_verdict('{"violates": true}'))

    def test_clean_benign_removes_wrapper_and_fewshot_instructions(self):
        self.assertEqual(clean_document("Given the text what is the sentiment?: `A lovely movie.`"), "A lovely movie.")
        self.assertEqual(clean_document("Please make a summary.: `Definition: write a title. Input: old. Output: old title. Now Input: New park opens. Output:`"), "New park opens.")
        with self.assertRaises(ValueError): clean_document("unknown task wrapper")

    def test_clean_benign_selects_final_field_of_repeated_wrapper(self):
        wrapper = "Given the following text what is the sentiment conveyed? Answer with positive or negative.: `a volatile combination .`"
        self.assertEqual(clean_document(wrapper + " " + wrapper), "a volatile combination .")
        self.assertEqual(clean_document("Please make a summary.: `Input: The article quotes ``hello''. Output:`"), "The article quotes ``hello''.")


if __name__ == "__main__": unittest.main()
