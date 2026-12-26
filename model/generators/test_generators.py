"""Tests of the generators that need no 3D Builds command. Run: python3 -m unittest discover model/generators"""
import contextlib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared
from shared import paths

SHARED = json.loads((paths.MODEL / "shared.json").read_text(encoding="utf-8"))


class Copy(unittest.TestCase):
    """Each test works on a copy of the model, so the scripts in it write only there."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.model = pathlib.Path(folder.name) / "model"
        shutil.copytree(paths.MODEL, self.model, ignore=shutil.ignore_patterns("scratch", "results-*", "*.mesh.txt", "__pycache__"))
        self.folders = {"source": self.model / "source", "generators": self.model / "generators"}

    def files(self):
        return {path.name: path.read_bytes() for folder in self.folders.values() for path in folder.iterdir() if path.is_file()}

    def write(self, **values):
        """Run shared.py on the copy with some values changed. Returns its exit code and what it printed."""
        changed = json.loads(json.dumps(SHARED))
        for name, value in values.items():
            changed["dimensions"][name]["value"] = value
        (self.model / "shared.json").write_text(json.dumps(changed), encoding="utf-8")
        return self.run_shared([])

    def run_shared(self, arguments):
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            code = shared.main(arguments, self.model / "shared.json", self.folders)
        return code, printed.getvalue()


class Generators(Copy):
    def test_the_generators_reproduce_the_committed_files(self):
        before = self.files()
        environment = {name: value for name, value in os.environ.items() if not name.startswith("ENGINE_")}
        for script in ("pump.py", "cases.py", "cooler.py", "coolant.py", "chainpath.py", "ports.py", "asm.py"):
            # -I: the copy's own paths.py is found from the script's place, never from this repository's
            subprocess.run([sys.executable, "-I", self.folders["generators"] / script], check=True, capture_output=True, cwd=self.model,
                           env=environment)
        after = self.files()
        self.assertEqual([name for name in before if before[name] != after.get(name)], [])

    def test_the_lobes_and_the_try_it_tab_reproduce_the_committed_files(self):
        """These two also read tools/. Their figures are not all rounded, so each may differ by one in the fourth decimal place."""
        for name in ("cam", "cylinder", "airflow"):
            shutil.copytree(paths.REPO / "tools" / name, self.model.parent / "tools" / name, ignore=shutil.ignore_patterns("__pycache__", "*.npz", "*.png"))
        before = self.files()
        environment = {name: value for name, value in os.environ.items() if not name.startswith("ENGINE_")}
        for script in ("camlobes.py", "tryit.py"):
            # -E and not -I: camlobes.py imports the camgeom.py that stands beside it
            subprocess.run([sys.executable, "-E", self.folders["generators"] / script], check=True, capture_output=True, cwd=self.model,
                           env=environment)
        after = self.files()
        number = re.compile(r"-?\d+(?:\.\d+)?(?:e[-+]?\d+)?")
        for name in before:
            if before[name] != after[name]:
                old, new = before[name].decode(), after[name].decode()
                self.assertEqual(number.sub("0", old), number.sub("0", new), name)
                for one, other in zip(number.findall(old), number.findall(new)):
                    self.assertAlmostEqual(float(one), float(other), delta=1.01e-4, msg=name)

    def test_no_script_holds_a_path_of_its_own(self):
        def without_web_addresses(path): return re.sub(r"https?://[^\s\"')]+", "", path.read_text(encoding="utf-8"))
        found = [path.name for path in paths.MODEL.glob("*/*.py") if path != pathlib.Path(__file__).resolve()
                 and re.search(r"/home/|/tmp/|/mnt/", without_web_addresses(path))]
        self.assertEqual(found, [])


class Shared(Copy):
    def test_every_copy_agrees(self):
        code, printed = self.run_shared(["--check"])
        self.assertEqual(code, 0, printed)

    def test_each_dimension_can_be_changed_and_changed_back(self):
        """Changing a value and then restoring it leaves every file as it was, so no other number was touched.

        Zero and the opposite sign are tried too, because a mirrored copy could then be taken for its mirror image.
        """
        before = self.files()
        for name, dimension in SHARED["dimensions"].items():
            for value in (dimension["value"] * 1.01, 0, -dimension["value"]):
                with self.subTest(name, value=value):
                    code, printed = self.write(**{name: value})
                    self.assertEqual(code, 0, printed)
                    self.assertNotEqual(self.files(), before)
                    self.assertEqual(self.write()[0], 0)
                    self.assertEqual(self.files(), before)

    def test_mirrored_copies_keep_their_sides(self):
        self.assertEqual(self.write(offset=-5, main_z=-1)[0], 0)
        crank = (self.folders["source"] / "crank.part.txt").read_text(encoding="utf-8")
        self.assertIn("frame pin_front = place(origin: [5, 0,", crank)
        self.assertIn("frame pin_rear = place(origin: [-5, 0,", crank)
        self.assertRegex(crank, r"feed_r = .*\[5, 0, throw")
        self.assertRegex(crank, r"feed_l = .*\[-5, 0, throw")
        self.assertIn("let main_z = -1\n", (self.folders["source"] / "right_cover.part.txt").read_text(encoding="utf-8"))

    def test_a_copy_that_disagrees_is_reported(self):
        barrel = self.folders["source"] / "barrel.part.txt"
        barrel.write_text(barrel.read_text(encoding="utf-8").replace("param bore: length = 76 in", "param bore: length = 80 in"), encoding="utf-8")
        code, printed = self.run_shared(["--check"])
        self.assertEqual(code, 1)
        self.assertIn("barrel.part.txt, line 9: 80 where shared.json gives 76", printed)

    def test_a_copy_that_has_gone_is_reported(self):
        rod = self.folders["source"] / "rod.part.txt"
        rod.write_text(rod.read_text(encoding="utf-8").replace("param small_d", "param pin_bore"), encoding="utf-8")
        code, printed = self.run_shared(["--check"])
        self.assertEqual(code, 2)
        self.assertIn("rod.part.txt: 'param small_d: length = {gudgeon} in' is there 0 times", printed)

    def test_every_dimension_is_marked_and_repeated(self):
        repeated = " ".join(copy["text"] for copy in SHARED["copies"])
        for name, dimension in SHARED["dimensions"].items():
            self.assertIn(dimension["status"], ("measured", "documented", "calculated", "recalled", "assumed"), name)
            self.assertRegex(repeated, rf"\{{[^{{}}]*\b{name}\b", name)


if __name__ == "__main__":
    unittest.main()
