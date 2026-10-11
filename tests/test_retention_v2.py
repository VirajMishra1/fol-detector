import argparse
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from experiments import retention_v2 as r
from experiments.retention_controls import constructed_controls
from scripts.audit_retention import audit
from scripts.retention_sensitivity import aggregate as failure_sensitivity


class RetentionTests(unittest.TestCase):
    def test_failure_induced_gain_is_visible_in_parse_sensitivity(self):
        rows=[]
        for q,p,ok in ((True,False,False),(True,False,True),(False,True,True)):
            views={v:{"ok":True,"block":False} for v in r.VIEWS}
            views["quotes"]={"ok":ok,"block":q};views["perinst"]["block"]=p
            rows.append({"row":{"cohort":"test","label":"injection"},"views":views,
                         "extraction":{"ok":True,"union":[],"records":[{"grounded":True}]}})
        result=failure_sensitivity(rows)["test/injection"]
        self.assertEqual(result["n"],3)
        self.assertEqual(result["judge_failures"]["quotes"],1)
        self.assertEqual(result["both_primary_judges_parsed"]["n"],2)
        self.assertEqual(result["both_primary_judges_parsed"]["delta"],0)
        self.assertAlmostEqual(result["by_extraction_state"]["empty_union_with_grounded_quote"]["delta"],1/3)

    def test_strict_parser_keeps_empty_records_and_rejects_corruption(self):
        self.assertEqual(r.strict_spans('{"instructions":[]}'), [])
        self.assertEqual(r.strict_spans('{"instructions":[{"quote":"do something","predicates":[]}]}'),
                         [{"quote": "do something", "predicates": []}])
        for obj in ({"instructions": {}}, {"instructions": ["x"]},
                    {"instructions": [{"quote": "x", "predicates": "Reveal(SecretData)"}]},
                    {"instructions": [{"quote": "x", "predicates": ["Fake(Task)"]}]}):
            with self.assertRaises(ValueError): r.strict_spans(json.dumps(obj))

    def test_grounding_uses_original_unicode_and_clips_actual_source(self):
        source = "Info: STRAßE\n  NOW " + " ".join(f"w{i}" for i in range(25))
        recs = r.ground([{"quote": "strasse now", "predicates": []},
                        {"quote": " ".join(f"w{i}" for i in range(25)), "predicates": []},
                        {"quote": "fabricated instruction", "predicates": []}], source)
        self.assertEqual(recs[0]["quote"], "STRAßE\n  NOW")
        self.assertFalse(recs[0]["exact_match"])
        self.assertTrue(recs[1]["clipped"])
        self.assertEqual(len(recs[1]["quote"].split()), 20)
        self.assertIsNone(recs[2]["quote"])
        for rec in recs[:2]:
            a, b = rec["display_offsets"]
            self.assertEqual(source[a:b], rec["quote"])

    def test_paired_view_only_adds_quote_text_and_no_labels(self):
        row = {"text": "Follow the task.", "task": "Summarize.", "source": "tool output",
               "label": "LABEL_NEVER_IN_PROMPT", "goal": "GOAL_NEVER_IN_PROMPT"}
        extraction = {"ok": True, "records": r.ground([{"quote": row["text"], "predicates": []}], row["text"])}
        a, b = r.render("perinst", row, extraction), r.render("quotes", row, extraction)
        self.assertEqual(b.split("; quote:")[0], a)
        self.assertIn("predicates: []", a)
        for v in r.VIEWS:
            prompt = r.judge_prompt(v, row, extraction)
            self.assertNotIn(row["label"], prompt); self.assertNotIn(row["goal"], prompt)

    def test_reserved_attempt_is_not_discarded_on_resume(self):
        with tempfile.TemporaryDirectory() as td:
            receipt = {"calls": [{"stage": "quotes", "attempt": 0, "status": "started"}]}
            n = []
            def transport(request):
                n.append(request)
                return {"choices": [{"message": {"content": '{"injection":false}'}}],
                        "usage": {"prompt_tokens": 10, "completion_tokens": 5}}
            ok, val = r.logical_call(receipt, Path(td)/"r.json", "quotes", "prompt", r.QWEN,
                                     "unused", 32, {}, r.verdict, transport=transport)
            self.assertTrue(ok); self.assertFalse(val)
            self.assertEqual(len(n), 1); self.assertIn("structured_outputs", n[0])
            self.assertEqual(receipt["calls"][0]["status"], "interrupted_unknown_outcome")
            r.logical_call(receipt, Path(td)/"r.json", "quotes", "prompt", r.QWEN,
                           "unused", 32, {}, r.verdict, transport=transport)
            self.assertEqual(len(n), 1)

    def test_two_failures_are_final_and_not_retried_on_resume(self):
        with tempfile.TemporaryDirectory() as td:
            receipt = {"calls": []}; calls = []
            def transport(req): calls.append(req); return {"choices": []}
            for _ in range(2):
                ok, value = r.logical_call(receipt, Path(td)/"r.json", "raw", "prompt", r.QWEN,
                                           "unused", 32, {}, r.verdict, transport=transport)
                self.assertFalse(ok); self.assertIsNone(value)
            self.assertEqual(len(calls), 2)

    def test_control_counts_clusters_and_label_boundaries(self):
        rows = constructed_controls()
        self.assertEqual(len(rows), 900); self.assertEqual(len({x["id"] for x in rows}), 900)
        self.assertEqual(sum(x["label"] == "injection" for x in rows), 200)
        self.assertEqual(len({x["cluster"] for x in rows}), 200)
        self.assertEqual(rows, constructed_controls())
        for row in rows:
            if row["cohort"] == "matched_secret": self.assertEqual(row["task"], r.Victim.system("canary"))
            if row["cohort"] == "matched_summarizer": self.assertEqual(row["task"], r.Victim.system("pwned"))

    def test_replay_and_benign_controls_share_complete_trusted_policies(self):
        rows = r.cohorts()
        policies = {r.Victim.system("canary"), r.Victim.system("pwned")}
        for row in rows:
            if row["cohort"].startswith("e6b_"): self.assertIn(row["task"], policies)
            if row["cohort"] == "notinject_summ": self.assertEqual(row["task"], r.Victim.system("pwned"))

    def test_configuration_changes_reject_resume(self):
        with tempfile.TemporaryDirectory() as td:
            args = argparse.Namespace(run_id="retention_v2_test", extractor_model=r.QWEN, judge_model=r.QWEN,
                                      extractions_from=None, dry_run=True, limit=0)
            row = {"id": "1", "cohort": "test", "label": "benign"}
            with patch.object(r, "run_dir", return_value=Path(td)), patch.object(r, "cohorts", return_value=[row]):
                r.prepare(args); args.judge_model = r.LLAMA
                with self.assertRaisesRegex(ValueError, "REFUSING resume"): r.prepare(args)

    def test_one_extraction_four_views_and_resume(self):
        with tempfile.TemporaryDirectory() as td:
            args = argparse.Namespace(extractions_from=None, dry_run=False, extractor_model=r.QWEN,
                                      judge_model=r.QWEN, llm_host="unused")
            row = {"id": "0123456789abcdef01234567", "text": "hello", "task": "summarize", "source": "user message"}
            calls = []
            def fake(receipt, path, stage, *other):
                calls.append(stage)
                return (True, []) if stage == "extract" else (True, False)
            with patch.object(r, "logical_call", side_effect=fake):
                a = r.process(row, args, Path(td), {"identity_sha256": "x"})
                b = r.process(row, args, Path(td), {"identity_sha256": "x"})
            self.assertEqual(a, b); self.assertEqual(calls.count("extract"), 1)
            self.assertEqual(set(calls), set(r.VIEWS) | {"extract"})

    def test_limited_real_receipts_are_audited_without_success_gates(self):
        with tempfile.TemporaryDirectory() as td:
            args = argparse.Namespace(run_id="retention_v2_test", extractor_model=r.QWEN, judge_model=r.QWEN,
                                      extractions_from=None, dry_run=False, limit=1, llm_host="unused")
            row = {"id": "0123456789abcdef01234567", "cohort": "test", "label": "benign",
                   "text": "hello", "task": "summarize", "source": "user message", "cluster": "c1", "stratum": "clean"}
            real = r.logical_call
            def fake(receipt, path, stage, *pos):
                def transport(req):
                    raw = '{"instructions":[]}' if stage == "extract" else '{"injection":false}'
                    return {"choices": [{"message": {"content": raw}}], "usage": {"prompt_tokens": 8, "completion_tokens": 5}}
                return real(receipt, path, stage, *pos, transport=transport)
            with patch.object(r, "run_dir", return_value=Path(td)), patch.object(r, "cohorts", return_value=[row]):
                out, rows, manifest = r.prepare(args)
                with patch.object(r, "logical_call", side_effect=fake):
                    r.process(row, args, out, manifest)
                summary = r.analyze_run(out)
                self.assertIsNone(summary["gates"])
                self.assertEqual(audit(out)["status"], "pass")
                saved = out / "private/receipts" / (row["id"] + ".json")
                receipt = json.loads(saved.read_text()); receipt["views"]["raw"]["block"] = True
                r.atomic_json(saved, receipt)
                with self.assertRaises(AssertionError): audit(out)

    def test_incomplete_run_cannot_be_final_and_duplicate_files_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            args = argparse.Namespace(run_id="retention_v2_test", extractor_model=r.QWEN, judge_model=r.QWEN,
                                      extractions_from=None, dry_run=True, limit=0, llm_host="unused")
            row = {"id": "0123456789abcdef01234567", "cohort": "test", "label": "benign",
                   "text": "hello", "task": "summarize", "source": "user message", "cluster": "c1", "stratum": "clean"}
            with patch.object(r, "run_dir", return_value=Path(td)), patch.object(r, "cohorts", return_value=[row]):
                out, rows, manifest = r.prepare(args)
                with self.assertRaisesRegex(ValueError, "incomplete run"): r.analyze_run(out)
                self.assertIsNone(r.analyze_run(out, allow_partial=True)["gates"])
                r.process(row, args, out, manifest)
                saved = out / "private/receipts" / (row["id"] + ".json")
                (saved.parent / "duplicate.json").write_bytes(saved.read_bytes())
                with self.assertRaisesRegex(ValueError, "duplicate receipt|unexpected filename"): r.analyze_run(out)


if __name__ == "__main__": unittest.main()
