import pathlib
import tempfile
import unittest

import numpy as np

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

    def test_array_files(self):
        curve = np.linspace(0, 100, 50)
        with tempfile.TemporaryDirectory() as folder:
            old, new = pathlib.Path(folder, "old.npz"), pathlib.Path(folder, "new.npz")
            np.savez(old, curve=curve, names=["a"])
            for arrays, same in (({"curve": curve + 0.04, "names": ["a"]}, True), ({"curve": curve + 0.06, "names": ["a"]}, False), ({"curve": curve[1:], "names": ["a"]}, False),
                                 ({"curve": curve, "names": ["b"]}, False), ({"curve": curve}, False), ({"curve": curve, "names": ["a"], "more": curve}, False),
                                 ({"curve": np.where(curve > 99, np.nan, curve), "names": ["a"]}, False)):
                np.savez(new, **arrays)
                self.assertEqual(c.arrays(old, new) is None, same, arrays.keys())

    def test_a_changed_array_file_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            before, after = pathlib.Path(folder, "a"), pathlib.Path(folder, "b")
            for place, value in ((before, 1.0), (after, 2.0)):
                place.mkdir()
                np.savez(place / "p.npz", peak=np.array([value]))
            self.assertEqual(c.compare(before, after), (["p.npz: peak: values differ"], []))


if __name__ == "__main__":
    unittest.main()
