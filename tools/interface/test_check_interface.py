"""Tests for check_interface.py. Each works on a temporary copy of the model."""
import contextlib
import io
import pathlib
import shutil
import tempfile
import unittest

import check_interface as check

FINDING = """The model uses engine version `{version}`.

**Clearances.** The mounts line up to about 4 mm.

| Where | Gap | Against |
|---|---|---|
| Lower beam | up to −8 mm | frame scan |
| Water pump | 2.6 mm | frame scan |
| Barrel | 5.9 mm | frame scan |
| Tyre | contact at about 265 mm of 298 mm travel; about −17 mm at full travel | calculated |
"""


class CheckTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)
        for name in ("model/source", "model/generators"):
            shutil.copytree(check.ROOT / name, self.root / name)
        for name in (check.REFERENCE, "model/README.md"):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(check.ROOT / name, self.root / name)

    def edit(self, name, old, new):
        path = self.root / name
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1, f"{old!r} in {name}")
        path.write_text(text.replace(old, new), encoding="utf-8")

    def run_check(self, *arguments):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check.main(list(arguments), self.root)
        return code, out.getvalue() + err.getvalue()

    def frame(self, text):
        path = self.root / "finding.md"
        path.write_text(text, encoding="utf-8")
        return self.run_check("--frame", str(path))

    def assertDiffers(self, output, *expected):
        lines = [line for line in output.splitlines() if line.endswith("DIFFERS")]
        self.assertEqual(len(lines), len(expected), output)
        for line, words in zip(lines, expected):
            for word in words:
                self.assertIn(word, line)

    def test_current_model_agrees(self):
        code, output = self.run_check()
        self.assertEqual(code, 0, output)

    def test_mount_moved_in_one_half(self):
        self.edit("model/source/case_right.part.txt", "rear_y: length = 185.4", "rear_y: length = 187.4")
        code, output = self.run_check()
        self.assertEqual(code, 1)
        self.assertDiffers(output, ("Lower rear mount", "right case", "aft", "+2.00"))
        self.assertIn("rear_y is 187.4", output)

    def test_mount_face_and_bore(self):
        self.edit("model/source/case_left.part.txt", "extrude(lug_plan, 10.6)", "extrude(lug_plan, 14)")
        self.edit("model/source/case_left.part.txt",
                  "[61, rear_y, rear_z]], d: 10.6", "[61, rear_y, rear_z]], d: 12")
        code, output = self.run_check()
        self.assertEqual(code, 1)
        self.assertDiffers(output, ("Lower rear mount", "hole", "+1.40"),
                           ("Upper mount", "left case", "across", "+3.40"))

    def test_output_shaft_and_port_moved(self):
        self.edit("model/source/output_shaft.part.txt", "extrude(left, 77.4)", "extrude(left, 80)")
        self.edit("model/source/barrel.part.txt", "height: length = 41", "height: length = 45")
        code, output = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("Output shaft end", output)
        moved = [line for line in output.splitlines() if line.endswith("DIFFERS")]
        self.assertEqual({line[:19].strip() for line in moved},
                         {"Output shaft end", "Front inlet face", "Front exhaust face",
                          "Rear inlet face", "Rear exhaust face"})

    def test_crank_moved_with_every_mount_is_not_a_difference(self):
        """Aft and up are from the pivot, so only the change relative to it counts."""
        reference = {"A": [54.6, 0, 0, 17.2], "B": [31.5, -26.1, -114.2, 10.6]}
        model = [("A", "left case", [54.6, 201.5, 45.5, 17.2]),
                 ("B", "right case", [-31.5, 175.4, -68.7, 10.6])]
        self.assertTrue(all(line[-1] for line in check.compare(reference, model)))

    def test_generator_copy_out_of_step(self):
        self.edit("model/generators/cases.py", "param top_z: length = 173.8", "param top_z: length = 175")
        code, output = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("cases.py: top_z is 175", output)

    def test_offset_in_a_placement_stops_the_check(self):
        self.edit("model/source/main.asm.txt", "gearbox.world, same_way: true)",
                  "gearbox.world, same_way: true, offset_a: place(origin: [5, 0, 0], z: [0, 0, 1]))")
        code, output = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("Cannot check: main.asm", output)

    def test_offset_on_the_output_shaft_stops_the_check(self):
        self.edit("model/source/gearbox.asm.txt",
                  "output_shaft.axis, same_way: true, follows: main_turn, ratio: -0.3870967, at: 0 deg)",
                  "output_shaft.axis, same_way: true, follows: main_turn, ratio: -0.3870967, at: 0 deg, "
                  "offset_a: place(origin: [0, 0, 5], z: [0, 0, 1]))")
        code, output = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("output shaft joint without an offset", output)

    def test_moved_attachment_frame_stops_the_check(self):
        self.edit("model/source/barrel.part.txt", "frame top = place(origin: [0, 0, height]",
                  "frame top = place(origin: [0, 0, height + 5]")
        code, output = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("Cannot check: barrel.part", output)

    def test_tilted_shaft_axis_stops_the_check(self):
        self.edit("model/source/gearbox.asm.txt",
                  "frame out_axis = place(origin: [0, out_y, out_z], z: [1, 0, 0]",
                  "frame out_axis = place(origin: [0, out_y, out_z], z: [1, 0, 0.1]")
        self.assertEqual(self.run_check()[0], 1)

    def test_shared_dimension_written_as_arithmetic(self):
        self.edit("model/generators/cases.py", "param top_z: length = 173.8", "param top_z: length = 173.8 + 5")
        code, output = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("cases.py: top_z is 178.8", output)

    def test_unreadable_shared_dimension(self):
        self.edit("model/generators/cases.py", "param top_z: length = 173.8", "param top_z: length = {TOP}")
        code, output = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("Cannot check: cases.py: top_z", output)

    def test_changed_reference_is_reported(self):
        self.edit(check.REFERENCE, "| ±31.5 | −26.1 |", "| ±31.5 | −30.1 |")
        self.assertEqual(self.run_check()[0], 1)

    def test_frame_overlaps(self):
        version = check.snapshot_version((self.root / "model/README.md").read_text(encoding="utf-8"))
        code, output = self.frame(FINDING.format(version=version))
        self.assertEqual(code, 2)
        for line in ("-8.0  OVERLAP    Lower beam", "2.6  UNSETTLED  Water pump",
                     "5.9  clear      Barrel", "-17.0  OVERLAP    Tyre"):
            self.assertIn(line, output)
        self.assertNotIn("may not describe this model", output)

    def test_frame_finding_on_another_version(self):
        text = "\n".join(line for line in FINDING.format(version="old-1").splitlines()
                         if not line.startswith(("| Lower", "| Water", "| Tyre")))
        code, output = self.frame(text)
        self.assertEqual(code, 2)
        self.assertIn("may not describe this model", output)

    def test_unreadable_frame_gap(self):
        code, output = self.frame(FINDING.format(version="x").replace("5.9 mm", "plenty"))
        self.assertEqual(code, 1)
        self.assertIn("cannot read the gap 'plenty'", output)


if __name__ == "__main__":
    unittest.main()
