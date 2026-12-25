import pathlib
import tempfile
import unittest

import compare_results as c


class CompareTest(unittest.TestCase):
    def test_rounding_seen_between_machines_passes(self):
        for old, new in (("79.76", "79.75"), ("50.42", "50.44"), ("105.15", "105.16"), ("1.1408", "1.1407"), ("0.161", "0.162"), ("0.0", "-0.0")):
            self.assertIsNone(c.difference(f"a,{old},z", f"a,{new},z", csv=True), (old, new))

    def test_real_changes_fail(self):
        for old, new in (("50.42", "50.62"), ("9000", "9100"), ("171", "172"), ("0.05", "0.06"), ("1.5", "1.6"), ("14,254", "14,400")):
            self.assertIsNotNone(c.difference(f"| {old} |", f"| {new} |"), (old, new))

    def test_csv_columns_are_not_read_as_one_number(self):
        self.assertIsNotNone(c.difference("100,200", "100,201", csv=True))

    def test_changed_text_and_lines_fail(self):
        self.assertIsNotNone(c.difference("pass 1.0", "FAIL 1.0"))
        self.assertIsNotNone(c.difference("1.0", "1.0\n2.0"))

    def test_new_and_deleted_files_fail_and_plots_are_left_out(self):
        with tempfile.TemporaryDirectory() as folder:
            before, after = pathlib.Path(folder, "a"), pathlib.Path(folder, "b")
            before.mkdir()
            after.mkdir()
            (before / "gone.csv").write_text("1")
            (after / "added.csv").write_text("1")
            (after / "plot.png").write_bytes(b"x")
            self.assertEqual(c.compare(before, after), (["gone.csv: deleted", "added.csv: new file"], []))


if __name__ == "__main__":
    unittest.main()
