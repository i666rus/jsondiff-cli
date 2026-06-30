import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import jsondiff


class DiffDocumentsTest(unittest.TestCase):
    def test_identical_documents_have_no_changes(self):
        self.assertEqual(jsondiff.diff_documents({"a": 1}, {"a": 1}), [])

    def test_reports_added_and_removed_keys(self):
        changes = jsondiff.diff_documents({"a": 1}, {"b": 2})
        kinds = {(item.path, item.kind) for item in changes}
        self.assertIn(("$.a", "removed"), kinds)
        self.assertIn(("$.b", "added"), kinds)

    def test_reports_changed_scalar(self):
        changes = jsondiff.diff_documents({"a": 1}, {"a": 2})
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0].kind, "changed")

    def test_reports_type_change(self):
        changes = jsondiff.diff_documents({"a": 1}, {"a": "1"})
        self.assertEqual(changes[0].kind, "type")
        self.assertEqual(changes[0].path, "$.a")

    def test_ignores_nested_keys(self):
        left = {"user": {"name": "Ada", "ts": 1}}
        right = {"user": {"name": "Grace", "ts": 2}}
        changes = jsondiff.diff_documents(left, right, ["ts"])
        self.assertEqual([item.path for item in changes], ["$.user.name"])

    def test_walks_arrays_by_index(self):
        changes = jsondiff.diff_documents([1, 2], [1, 2, 3])
        self.assertEqual(changes[0].path, "$[2]")
        self.assertEqual(changes[0].kind, "added")


class RenderTest(unittest.TestCase):
    def test_render_uses_path_prefixes(self):
        change = jsondiff.Difference("$.a", "removed", 1, None)
        self.assertEqual(change.render(), "- $.a = 1")


if __name__ == "__main__":
    unittest.main()
