"""Tests for matrix.py. Each works on a temporary copy of the records."""
import contextlib
import io
import pathlib
import shutil
import subprocess
import tempfile
import unittest

import matrix


class MatrixTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name).resolve() / "copy"
        shutil.copytree(matrix.ROOT, self.root, ignore=shutil.ignore_patterns(".git", "*.png", "*.npz"))
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)   # Doorstop finds the top of the project by this

    def run_matrix(self, *arguments):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = matrix.main(list(arguments), self.root)
        return code, out.getvalue()

    def edit(self, name, old, new):
        path = self.root / name
        content = path.read_text(encoding="utf-8")
        self.assertIn(old, content)
        path.write_text(content.replace(old, new), encoding="utf-8")

    def summary(self, uid):
        table = (self.root / "requirements/matrix.md").read_text(encoding="utf-8")
        return next(line for line in table.splitlines() if line.startswith(f"| {uid} |"))

    def test_committed_table_is_current(self):
        self.assertEqual(self.run_matrix("--check")[0], 0)

    def test_requirement_changed_in_intent(self):
        self.edit("INTENT.md", "It starts and runs dependably.", "It always starts.")
        code, output = self.run_matrix()
        self.assertEqual(code, 1)
        self.assertIn("REQ006", output)

    def test_changed_requirement_makes_its_evidence_suspect(self):
        self.edit("requirements/needs/REQ009.yml", "but not by much.\n", "but by no more than 2 kg.\n")
        code, output = self.run_matrix()
        self.assertEqual(code, 1)
        self.assertIn("EVD014: suspect link: REQ009", output)

    def test_changed_result_needs_review(self):
        self.edit("requirements/evidence/EVD002.yml", "result: against", "result: supports")
        code, output = self.run_matrix()
        self.assertEqual(code, 1)
        self.assertIn("EVD002: unreviewed changes", output)

    def test_unknown_result(self):
        self.edit("requirements/evidence/EVD002.yml", "result: against", "result: fine")
        self.assertIn("EVD002: result should be one of", self.run_matrix()[1])

    def test_requirement_that_loses_its_evidence_shows_as_a_gap(self):
        self.assertIn("Evidence against", self.summary("REQ005"))
        (self.root / "requirements/evidence/EVD007.yml").unlink()
        self.assertEqual(self.run_matrix("--check")[0], 1)
        self.assertEqual(self.run_matrix()[0], 0)
        self.assertEqual(self.summary("REQ005").count("No evidence"), 2)

    def test_verdicts(self):
        def verdict(*results):
            return matrix.verdict([{"result": result} for result in results])
        self.assertEqual(verdict(), "**No evidence**")
        self.assertEqual(verdict("supports"), "Supported so far")
        self.assertEqual(verdict("supports", "partial"), "Partial")
        self.assertEqual(verdict("supports", "unclear"), "Unclear")
        self.assertEqual(verdict("supports", "against"), "Mixed: some against")
        self.assertEqual(verdict("against"), "Evidence against")


if __name__ == "__main__":
    unittest.main()
