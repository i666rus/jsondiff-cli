import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import jsondiff


class CliTest(unittest.TestCase):
    def write(self, directory, name, payload):
        path = Path(directory) / name
        path.write_text(payload, encoding="utf-8")
        return path

    def run_cli(self, argv):
        buffer = StringIO()
        with redirect_stdout(buffer):
            code = jsondiff.main(argv)
        return code, buffer.getvalue()

    def test_equal_documents_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = self.write(tmp, "a.json", '{"a": 1}')
            right = self.write(tmp, "b.json", '{"a": 1}')
            code, output = self.run_cli([str(left), str(right)])
            self.assertEqual(code, 0)
            self.assertIn("no differences", output)

    def test_differences_exit_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = self.write(tmp, "a.json", '{"a": 1}')
            right = self.write(tmp, "b.json", '{"a": 2}')
            code, output = self.run_cli([str(left), str(right)])
            self.assertEqual(code, 1)
            self.assertIn("$.a", output)

    def test_ignore_keys_flag_skips_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = self.write(tmp, "a.json", '{"a": 1, "ts": 1}')
            right = self.write(tmp, "b.json", '{"a": 2, "ts": 2}')
            code, output = self.run_cli([str(left), str(right), "--ignore-keys", "ts"])
            self.assertEqual(code, 1)
            self.assertNotIn("$.ts", output)

    def test_missing_file_exits(self):
        with self.assertRaises(SystemExit):
            jsondiff.main(["missing-a.json", "missing-b.json"])


if __name__ == "__main__":
    unittest.main()
