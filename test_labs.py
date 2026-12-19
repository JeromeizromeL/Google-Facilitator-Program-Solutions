import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import labs


class LabTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=Path(__file__).parent)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.notes = "setup\nBq.ML\nbq.ml example\nfinish\nskip\nextra\nbq.ml"
        (self.root / "BigQuery Lab").write_text(self.notes, encoding="utf-8")
        (self.root / "another lab").write_text("bqXml\n", encoding="utf-8")
        (self.root / "README.md").touch()
        (self.root / ".hidden").touch()
        (self.root / "nested").mkdir()

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                result = labs.main(args, root=self.root)
            except SystemExit as exc:
                result = exc.code
        return result, out.getvalue(), err.getvalue()

    def test_list_and_show(self):
        self.assertEqual(self.run_cli("list"), (0, "[1] another lab\n[2] BigQuery Lab\n", ""))
        for query in ("2", "bigQUery"):
            self.assertEqual(self.run_cli("show", query), (0, self.notes, ""))

    def test_reject_invalid_selections(self):
        for query in ("lab", "0", "5", "../README.md", " "):
            self.assertEqual(self.run_cli("show", query)[0], 2)

    def test_search_literal_and_merge_context(self):
        status, output, _ = self.run_cli("search", "bq.ml")
        self.assertEqual(status, 0)
        self.assertEqual(output.splitlines(), [
            "[2] BigQuery Lab", "     1  setup", ">    2  Bq.ML",
            ">    3  bq.ml example", "     4  finish", "  ...",
            "     6  extra", ">    7  bq.ml",
        ])

    def test_no_context(self):
        self.assertEqual(self.run_cli("search", "-C", "0", "example"),
                         (0, "[2] BigQuery Lab\n>    3  bq.ml example\n", ""))

    def test_no_results_and_invalid_queries(self):
        self.assertEqual(self.run_cli("search", "missing"), (1, "", "No matches.\n"))
        self.assertEqual(self.run_cli("search", " ")[0], 2)
        self.assertEqual(self.run_cli("search", "test", "-C", "-1")[0], 2)
