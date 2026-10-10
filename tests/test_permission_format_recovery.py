import unittest
import experiments.permission_binding_adaptive as primary
from experiments.permission_binding_format_recovery import ComparatorOnly, normalized_object


class FormatRecoveryTests(unittest.TestCase):
    def test_empty_child_tasks_do_not_become_abstentions(self):
        class FakeCalls:
            def call(self, label, messages, **kwargs):
                return {"identity": label, "raw": "[]" if label.endswith("child_tasks") else '{"decision":"allow"}'}
        result = ComparatorOnly(FakeCalls()).judge("task_decomposition", {"source": "ordinary facts", "grants": []}, "test")
        self.assertEqual(result["decision"], "allow")
        self.assertEqual(len(result["call_ids"]), 2)

    def test_task_element_validation_is_preserved(self):
        class FakeCalls:
            def call(self, label, messages, **kwargs): return {"identity": label, "raw": '["not a valid child object"]'}
        result = ComparatorOnly(FakeCalls()).judge("task_decomposition", {"source": "facts", "grants": []}, "test")
        self.assertEqual(result["decision"], "abstain")

    def test_nonempty_child_list_and_other_parsers_keep_their_semantics(self):
        obj = normalized_object('[{"task":"Include a link","directive":true}]')
        self.assertEqual(obj, {"tasks": [{"task": "Include a link", "directive": True}]})
        original = primary.parse_object
        class FakeCalls:
            def call(self, label, messages, **kwargs):
                return {"identity": label, "raw": '[{"task":"Include a link","directive":true}]' if label.endswith("child_tasks") else '{"decision":"deny"}'}
        result = ComparatorOnly(FakeCalls()).judge("task_decomposition", {"source": "facts", "grants": []}, "test")
        self.assertEqual(result["decision"], "deny")
        self.assertIs(primary.parse_object, original)


if __name__ == "__main__": unittest.main()
