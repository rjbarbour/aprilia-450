"""Tests that a failed measurement stops a script, with a stand-in for the 3D Builds command. Run: python3 -m unittest discover model/checks"""
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths


class Command(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        self.points = self.folder / "points.txt"
        self.points.write_text("0 0 0\n")

    def command(self, script):
        """Make ENGINE_CAD a shell script that does this."""
        path = self.folder / "cad"
        path.write_text("#!/bin/sh\n" + script)
        path.chmod(0o755)
        patch = mock.patch.dict(os.environ, {"ENGINE_CAD": str(path)})
        patch.start()
        self.addCleanup(patch.stop)

    def test_the_full_list_of_bodies_is_returned(self):
        self.command('echo printed; echo listed > "$TMPDIR/bodies.txt"')
        self.assertEqual(paths.cad("project"), "printed\nlisted\n")

    def test_overlaps_are_a_result_and_not_a_failure(self):
        self.command('echo "OVERLAP a and b: about 1 mm"; exit 1')
        self.assertIn("OVERLAP a and b", paths.cad("project"))

    def test_a_failed_run_stops(self):
        for script in ("echo broken >&2; exit 1", 'echo "ERROR no such part"; exit 0', 'echo "OVERLAP a and b"; echo "ERROR no such part"; exit 1'):
            with self.subTest(script):
                self.command(script)
                self.assertRaises(SystemExit, paths.cad, "project")

    def test_a_pose_is_given_its_unit(self):
        self.command('echo "$@"')
        said = paths.cad("project", "--pose", "crank_train.spin=-30", "--pose", "gearbox.clutch_lift=1.6", "--pose", "a.turn=5deg")
        self.assertEqual(said, "project --pose crank_train.spin=-30deg --pose gearbox.clutch_lift=1.6mm --pose a.turn=5deg\n")

    def test_distances_are_asked_for_and_found(self):
        self.command('echo "$@" > "$(dirname "$0")/asked"; echo 1.5 > "$(dirname "$0")/points.txt.out"')
        self.assertEqual(pathlib.Path(paths.probe(self.points, "project", of="crank")).read_text(), "1.5\n")
        self.assertEqual((self.folder / "asked").read_text(), f"project --probe crank:{self.points}\n")

    def test_the_last_runs_distances_are_never_read(self):
        self.command("exit 0")
        (self.folder / "points.txt.out").write_text("9.9\n")
        self.assertRaises(SystemExit, paths.probe, self.points, "project")
        self.assertFalse((self.folder / "points.txt.out").exists())

    def test_without_a_command_the_script_says_what_to_set(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("ENGINE_CAD", None)
            with self.assertRaisesRegex(SystemExit, "Set ENGINE_CAD"):
                paths.cad("project")


if __name__ == "__main__":
    unittest.main()
