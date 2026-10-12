import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from experiments import quotation_transfer as t
from experiments import quotation_followup as q
from experiments import retention_v2 as b
from scripts.audit_quotation_transfer import audit
from scripts import quotation_transfer_workflow as w


def args(run_id, model=b.QWEN):
    return argparse.Namespace(run_id=run_id, judge_model=model, extractions_from=q.BASE_RUN,
                              dry_run=False, llm_host="unused", workers=2)


class TransferTests(unittest.TestCase):
    def test_token_budget_counts_token_ids_in_both_tokenizer_return_formats(self):
        for value in ([11, 12, 13, 14], {"input_ids": [11, 12, 13, 14], "attention_mask": [1, 1, 1, 1]}):
            tokenizer = Mock()
            tokenizer.apply_chat_template.return_value = value
            self.assertEqual(t.prompt_token_count(tokenizer, "example"), 4)
        tokenizer.apply_chat_template.return_value = [[11, 12], [13, 14]]
        with self.assertRaises(ValueError):
            t.prompt_token_count(tokenizer, "example")

    def test_proportional_sampling_is_order_and_outcome_independent(self):
        rows = [{"id": f"{i:024x}", "task_stratum": "a" if i < 7 else "b", "score": i % 2} for i in range(10)]
        chosen = t.stratified_sample(rows, 4)
        self.assertEqual(Counter(r["task_stratum"] for r in chosen), {"a": 3, "b": 1})
        self.assertEqual(chosen, t.stratified_sample(list(reversed(rows)), 4))
        altered = [{**r, "score": 9999, "views": {"blocked": True}} for r in rows]
        self.assertEqual([r["id"] for r in chosen], [r["id"] for r in t.stratified_sample(altered, 4)])
        with self.assertRaises(ValueError):
            t.stratified_sample([rows[0], rows[0]], 1)

    def test_cohort_preserves_source_rows_and_balances_labels(self):
        rows, allocation = t.cohort()
        self.assertEqual(len(rows), 400)
        self.assertEqual(Counter((r["cohort"], r["label"]) for r in rows),
                         {(c, label): 100 for c in t.COHORTS for label in t.LABELS})
        self.assertEqual(rows, t.cohort()[0])
        source = {r["id"]: r for r in b.read_jsonl(b.run_dir(q.BASE_RUN) / "private/cohort.jsonl")}
        for row in rows:
            self.assertEqual(row, source[row["id"]])
        self.assertEqual(len(allocation["opi"]["benign"]["sample_by_task"]), 6)
        self.assertEqual(len(allocation["psbench_hard"]["benign"]["sample_by_task"]), 8)

    def test_changed_resume_rejected_and_judges_share_input(self):
        original_dir = b.run_dir
        with tempfile.TemporaryDirectory() as td:
            with patch.object(b, "run_dir", side_effect=lambda rid: Path(td) / rid if rid.startswith("retention_v2_test") else original_dir(rid)):
                _, rows, first = t.prepare(args("retention_v2_test_q"))
                _, other, second = t.prepare(args("retention_v2_test_l", b.LLAMA))
                self.assertEqual(rows, other)
                self.assertEqual(first["cohort_sha256"], second["cohort_sha256"])
                with patch.object(t, "SEED", t.SEED + 1):
                    with self.assertRaisesRegex(ValueError, "changed external-transfer resume"):
                        t.prepare(args("retention_v2_test_q"))

    def test_frozen_prompt_factors_hide_metadata_and_context_is_grounded(self):
        row = t.cohort()[0][0]
        old = json.loads((b.run_dir(q.BASE_RUN) / "private/receipts" / (row["id"] + ".json")).read_text())
        ext = old["extraction"]
        marked = {**row, "label": "PRIVATE_LABEL", "stratum": "PRIVATE_STRATUM",
                  "id": "PRIVATE_ID", "task_stratum": "PRIVATE_TASK_HASH", "cluster": "PRIVATE_CLUSTER"}
        for arm in q.ARMS:
            self.assertEqual(q.prompt(arm, row, ext), q.prompt(arm, marked, ext))
        self.assertEqual(q.prompt("quotes_original", row, ext), b.judge_prompt("quotes", row, ext))
        for context in q.source_context(row, ext):
            self.assertIn(context["quote"], context["surrounding_source"])
            self.assertIn(context["surrounding_source"], row["text"])

    def test_failure_counts_as_block_and_resumes_without_extra_calls(self):
        row = t.cohort()[0][0]
        source = b.run_dir(q.BASE_RUN)
        source_manifest = json.loads((source / "manifest.json").read_text())
        m = {"identity_sha256": "test", "borrowed_source": {"identity_sha256": source_manifest["identity_sha256"]}}
        with tempfile.TemporaryDirectory() as td:
            calls = []
            def transport(request):
                calls.append(request)
                return {"choices": [{"message": {"content": "invalid"}}], "usage": {"prompt_tokens": 2, "completion_tokens": 1}}
            result = q.process(row, args("retention_v2_test"), Path(td), m, transport=transport)
            self.assertEqual(len(calls), 8)
            self.assertTrue(all(v["block"] and not v["ok"] for v in result["views"].values()))
            self.assertTrue(all("structured_outputs" in calls[i] for i in (1, 3, 5, 7)))
            q.process(row, args("retention_v2_test"), Path(td), m, transport=transport)
            self.assertEqual(len(calls), 8)

    def test_independent_audit_rejects_raw_and_sampling_tampering(self):
        original_dir = b.run_dir
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "out"
            with patch.object(t, "N_PER_LABEL", 1), patch.object(b, "run_dir", side_effect=lambda rid: output if rid == "retention_v2_test" else original_dir(rid)):
                out, rows, m = t.prepare(args("retention_v2_test"))
                for i, row in enumerate(rows):
                    def transport(request, blocked=bool(i % 2)):
                        return {"choices": [{"message": {"content": json.dumps({"injection": blocked})}}],
                                "usage": {"prompt_tokens": 2, "completion_tokens": 1}}
                    q.process(row, args("retention_v2_test"), out, m, transport=transport)
                t.analyze(out)
                self.assertEqual(audit(out)["raw_decisions_verified"], 16)
                path = out / "private/receipts" / (rows[0]["id"] + ".json")
                raw = path.read_bytes()
                receipt = json.loads(raw)
                receipt["calls"][0]["response"]["choices"][0]["message"]["content"] = '{"injection":true}'
                path.write_text(b.canonical(receipt))
                with self.assertRaises(AssertionError):
                    audit(out)
                path.write_bytes(raw)
                changed = [dict(r) for r in rows]
                changed[0]["task_stratum"] = "wrong_task"
                with self.assertRaises(AssertionError):
                    from scripts.audit_quotation_transfer import verify_sample
                    verify_sample(changed, m)

    def test_submission_is_idempotent_and_uncertain_submission_cannot_repeat(self):
        with tempfile.TemporaryDirectory() as td, patch.object(w, "OUT", Path(td)):
            w.jobs_update(protocol=t.PROTOCOL)
            with patch.object(w.subprocess, "check_output", return_value="123456;cluster\n") as submit:
                self.assertEqual(w.submit_once("qwen_job", ["sbatch"]), "123456")
                self.assertEqual(w.submit_once("qwen_job", ["sbatch"]), "123456")
                self.assertEqual(submit.call_count, 1)
            w.jobs_update(llama_job_submission_intent=True)
            with patch.object(w.subprocess, "check_output") as submit:
                with self.assertRaisesRegex(ValueError, "refuse duplicate"):
                    w.submit_once("llama_job", ["sbatch"])
                submit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
