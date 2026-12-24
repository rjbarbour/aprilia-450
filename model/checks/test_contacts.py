"""Tests for contacts.py that need no 3D Builds command. Run: python3 -m unittest discover model/checks"""
import copy
import pathlib
import sys
import tempfile
import unittest

import numpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import contacts

FILES = {"case.part.txt": "0f2ae5"}


def cube(name, x, size=10.0, material="Steel"):
    """A cube with its near corner at x, as contacts.meshes gives it."""
    points = numpy.array([[x + a * size, b * size, c * size] for a in (0, 1) for b in (0, 1) for c in (0, 1)], float)
    triangles = numpy.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1],
                             [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
    return name, material, points, triangles


def model(*bodies):
    gaps, nearest = contacts.distances(bodies)
    return {"project": "model/source", "touch": contacts.TOUCH, "parts": {body[0]: body[1] for body in bodies},
            "gaps": gaps, "nearest": nearest, "sources": FILES}


class Contacts(unittest.TestCase):
    def setUp(self):
        # Case and cover touch; the throttle is joined to the case by a rubber sleeve; the stator stands 3 mm off the throttle.
        self.found = model(cube("cover", -10), cube("case", 0), cube("sleeve", 10, material="Nitrile rubber"),
                           cube("throttle", 20.02), cube("stator", 33.02))
        self.expected = {"loose": [{"parts": ["throttle"], "joined_by": "seals only", "reason": "Fault, issue #173."},
                                   {"parts": ["stator"], "joined_by": "nothing", "reason": "Fault, issue #173."}],
                         "must_touch": [{"parts": ["case", "cover"], "reason": "They bolt together."}]}

    def faults(self, now=FILES):
        return contacts.judge(self.found, self.expected, now)[0]

    def test_measures_gaps_and_the_nearest_part_of_one_that_touches_nothing(self):
        self.assertEqual(self.found["gaps"], {"case | cover": 0, "case | sleeve": 0, "sleeve | throttle": 0.02})
        self.assertEqual(self.found["nearest"], {"stator": ["throttle", 3.0]})

    def test_the_nearest_part_is_not_always_the_one_whose_box_is_nearest(self):
        # The pin stands inside the box round the plate, a triangle, but 42 mm from its long edge.
        plate = ("plate", "Steel", numpy.array([[0, 0, 5], [100, 0, 5], [0, 100, 5]], float), numpy.array([[0, 1, 2]]))
        away = numpy.array([0, 80, 0])
        pin, block = cube("pin", 80), cube("block", 93)
        found = model(plate, (*pin[:2], pin[2] + away, pin[3]), (*block[:2], block[2] + away, block[3]))
        self.assertEqual(found["nearest"]["pin"], ["block", 3.0])

    def test_finds_a_part_that_touches_nothing_and_one_held_by_rubber(self):
        self.assertEqual(contacts.loose(self.found), [("nothing", ["stator"]), ("seals only", ["throttle"])])

    def test_listed_exceptions_are_not_faults(self):
        faults, known = contacts.judge(self.found, self.expected, FILES)
        self.assertEqual(faults, [])
        self.assertEqual(len(known), 2)

    def test_a_new_loose_part_is_a_fault(self):
        self.expected["loose"].pop()
        self.assertEqual(self.faults(), ["stator touches nothing; the nearest part is throttle, 3 mm away"])

    def test_two_parts_that_touch_only_each_other_are_a_fault(self):
        self.found = model(cube("cover", -10), cube("case", 0), cube("gear", 9.5), cube("pin", 50), cube("clip", 60))
        self.expected["loose"] = []
        self.assertEqual(self.faults(), ["clip, pin: joined to the rest of the engine by nothing"])

    def test_an_exception_that_no_longer_applies_is_a_fault(self):
        self.found["gaps"]["case | stator"] = 0.0
        self.assertEqual(self.faults(), ["the exception for stator (joined by nothing) no longer applies: remove it"])

    def test_a_worse_joint_is_not_covered_by_the_exception_for_a_better_one(self):
        self.found["gaps"]["case | sleeve"] = 0.5
        self.assertIn("sleeve, throttle: joined to the rest of the engine by nothing", self.faults())

    def test_a_required_contact(self):
        self.found["gaps"]["case | cover"] = 0.07
        self.found["gaps"]["cover | sleeve"] = 0.0
        self.found["gaps"]["cover | stator"] = 0.0
        self.assertIn("case should touch cover: the gap is 0.07 mm", self.faults())
        self.expected["must_touch"][0]["fault"] = "Fault, issue #1."
        self.assertNotIn("case should touch cover: the gap is 0.07 mm", self.faults())
        self.found["gaps"]["case | cover"] = 0.0
        self.assertIn('case and cover now touch: remove the "fault" from their entry', self.faults())

    def test_a_moving_part_keeps_clear_of_parts_that_are_not_listed(self):
        self.expected["keep_clear"] = [{"part": "cover", "may_near": ["case"], "reason": "It turns."}]
        self.assertEqual(self.faults(), [])
        self.expected["keep_clear"][0]["may_near"] = []
        self.assertEqual(len(self.faults()), 1)
        self.assertIn("a moving part should clear it", self.faults()[0])

    def test_a_record_out_of_date_is_a_fault(self):
        for now in ({"case.part.txt": "ffffff"}, {}, {**FILES, "new.part.txt": "1"}):
            self.assertTrue(self.faults(now)[0].startswith("the model has changed since it was measured"))

    def test_a_name_that_is_not_in_the_model_is_a_fault(self):
        self.expected["must_touch"][0]["parts"] = ["case", "covr"]
        self.assertIn("the exceptions file names covr, which is not in the model", self.faults())

    def test_an_exception_needs_a_reason(self):
        self.expected["loose"][0]["reason"] = " "
        with self.assertRaises(contacts.Problem):
            self.faults()

    def test_a_comment_does_not_make_a_record_out_of_date(self):
        with tempfile.TemporaryDirectory() as folder:
            part = pathlib.Path(folder) / "case.part.txt"
            part.write_text("partdown 2\n  // why\n  bought\n", encoding="utf-8")
            first = contacts.sources(pathlib.Path(folder))
            part.write_text("partdown 2\n\n  // another reason\n  bought\n", encoding="utf-8")
            self.assertEqual(contacts.sources(pathlib.Path(folder)), first)
            part.write_text("partdown 2\n  //bought\n", encoding="utf-8")
            self.assertNotEqual(contacts.sources(pathlib.Path(folder)), first)


if __name__ == "__main__":
    unittest.main()
