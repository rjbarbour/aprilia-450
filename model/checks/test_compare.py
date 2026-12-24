"""Tests for compare.py that need no 3D Builds command. Run: python3 -m unittest discover model/checks"""
import copy
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import compare

BUILD = '''NOTE crank.part: separate solids have become one
2 bodies, 4.415 kg
"case_left": about x 0..95, y -150..228, z -100..186.76 mm, 1636228 mm3, 4.385 kg
"case_screw_2": about x -15..72, y -91.22..-76.75, z -19.24..-4.76 mm, 3883 mm3, 30.5 g
OVERLAP case_left and rear.barrel: about 2 mm thick at [49.9, 49.2, 54.8] mm
'''
GAPS = '''Gaps from crank_train.crank, in the design's axes. Negative is inside the other body.
GAP to case_left (body 0): 0.5 mm at [34.5, -14.27, 20.79] mm
GAP to case_right (body 1): -0.25 mm at [-34.5, 19.3, -18.84] mm
face 34: 0.5 to 23.558 mm, least at [34.5, 7.76, 23.99] mm to case_left face 269
'''


class Compare(unittest.TestCase):
    def setUp(self):
        self.record = {"bodies": compare.bodies(BUILD), "overlaps": compare.overlaps(BUILD), "sources": {},
                       "gaps": compare.gaps(GAPS, {"crank_train.crank": "case_left case_right"})}
        self.other = copy.deepcopy(self.record)

    def test_reads_what_the_command_prints(self):
        self.assertEqual(self.record["bodies"]["case_left"],
                         {"extents": [0, 95, -150, 228, -100, 186.76], "volume": 1636228, "mass": 4385})
        self.assertEqual(self.record["bodies"]["case_screw_2"]["mass"], 30.5)
        self.assertEqual(self.record["overlaps"], ["case_left and rear.barrel"])
        self.assertEqual(self.record["gaps"], {"crank_train.crank to case_left": 0.5, "crank_train.crank to case_right": -0.25})

    def test_a_written_record_reads_back_the_same(self):
        self.record["sources"] = {"crank.part.txt": "0f2ae5"}
        self.assertEqual(json.loads(compare.written(self.record)), self.record)

    def test_stops_when_a_measurement_is_missing(self):
        with self.assertRaises(compare.Problem):
            compare.bodies(BUILD.replace("2 bodies", "3 bodies"))
        with self.assertRaises(compare.Problem):
            compare.bodies("ERROR nothing was built")
        with self.assertRaises(compare.Problem):
            compare.gaps(GAPS, {"crank_train.crank": "case_left crank_train.front_piston"})

    def test_same_record_has_no_differences(self):
        self.assertEqual(compare.differences(self.record, self.other), [])

    def test_names_each_kind_of_difference(self):
        self.other["bodies"]["case_left"]["volume"] += 20
        self.other["bodies"]["case_left"]["extents"][5] += 0.02
        self.other["gaps"]["crank_train.crank to case_left"] = 0.48
        self.other["overlaps"] = []
        del self.other["bodies"]["case_screw_2"]
        found = "\n".join(compare.differences(self.record, self.other))
        for part in ("only before: body case_screw_2", "only before: overlap case_left and rear.barrel",
                     "case_left: extents differ by up to 0.02 mm", "case_left: volume 1.63623e+06 before",
                     "gap crank_train.crank to case_left: 0.5 before, 0.48 mm after"):
            self.assertIn(part, found)
        self.assertEqual(len(found.splitlines()), 5)

    def test_ignores_a_difference_in_the_last_printed_figure(self):
        self.other["bodies"]["case_left"]["extents"][5] += 0.01
        self.other["bodies"]["case_left"]["volume"] += 1
        self.other["gaps"]["crank_train.crank to case_left"] += 0.001
        self.assertEqual(compare.differences(self.record, self.other), [])


if __name__ == "__main__":
    unittest.main()
