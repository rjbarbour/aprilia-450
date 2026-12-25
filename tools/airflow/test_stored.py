"""Tests that the stored results still belong to the model and the inputs as they are now. Run from the repository root:

    python3 -m unittest discover -s tools/airflow

The port flow takes hours to solve and the tables of samples take minutes, so tools/checks.sh does not rebuild them. These tests compare
what the port flow was solved on with the model, and work out a few rows of each table again. About a minute on four cores.
"""
import csv
import json
import os
import sys
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import airflow as af
import knock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "cfd"))
import port_flow  # noqa: E402

ADVICE = "an input has changed since this file was written: README.md says how to rebuild it"


def rows(name):
    return list(csv.DictReader((HERE / name).read_text().splitlines()))


def spread(table, count):
    """Rows spread evenly through a table, the first and the last included."""
    return [table[round(i)] for i in np.linspace(0, len(table) - 1, count)]


class Stored(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pool = ProcessPoolExecutor(os.cpu_count())
        cls.addClassCleanup(cls.pool.shutdown)

    def same(self, stored, fresh, file):
        """Every figure agrees to 0.1% or two in its last place, whichever is wider."""
        self.assertEqual(list(stored), [str(k) for k in fresh])
        for key, old in stored.items():
            new = str(fresh[key])
            if old == new: continue
            last = 10.0 ** -len(old.partition(".")[2])
            self.assertAlmostEqual(float(old), float(new), delta=max(2.01 * last, 1e-3 * abs(float(old))), msg=f"{file}, {key}: {ADVICE}")

    def test_the_ports_are_the_ones_that_were_solved(self):
        solved = json.loads((HERE / "cfd/solved-from.json").read_text())
        now = json.loads(port_flow.solved_from(json.loads((HERE / "cfd/cases.json").read_text())["cases"]))
        for part in now: self.assertEqual(solved[part], now[part], f"cfd/port_flow.csv: {ADVICE}")
        self.assertEqual([r["case"] for r in rows("cfd/port_flow.csv")], list(now["cases"]))

    def test_samples(self):
        table = rows("samples.csv")
        some = [r for name in af.SPEC["engines"] for r in spread([r for r in table if r["engine"] == name], 3)]
        for old, new in zip(some, self.pool.map(af.one, [(int(r["sample"]), r["engine"], int(r["rpm"])) for r in some])): self.same(old, new, "samples.csv")

    def test_the_samples_are_complete(self):
        self.assertEqual({(r["engine"], int(r["sample"]), int(r["rpm"])) for r in rows("samples.csv")},
                         {(n, i, rpm) for n in af.SPEC["engines"] for i in range(af.SPEC["samples"]) for rpm in af.SPEC["speeds"] if rpm <= af.LIMIT[n]})

    def test_inlet_length(self):
        some = spread(rows("inlet-length.csv"), 4)
        for old, new in zip(some, self.pool.map(af.one_length, [(int(r["sample"]), int(r["length_mm"]), int(r["rpm"])) for r in some])): self.same(old, new, "inlet-length.csv")

    def test_knock(self):
        S = {k: v["value"] for k, v in knock.K["engine_cases"].items()}; centres = S["burn_centres"]; best = knock.best_sets(S["sets"])
        old = next(r for r in rows("knock.csv") if (r["engine"], r["rpm"], r["load"], float(r["hotter_K"])) == ("custom", "7000", "full throttle", 0.0))
        got = list(self.pool.map(knock.cycle_need, [("custom", i, 7000, 0.0, c, None) for i in best for c in centres]))
        self.same(old, knock.full_throttle("custom", 7000, 0.0, centres, np.reshape(got, (len(best), len(centres), 2))), "knock.csv")


class Recording(unittest.TestCase):
    def test_a_recording_that_is_cut_short_is_an_error(self):
        q, joined = af.sample_sets()[0]
        with self.assertRaisesRegex(ValueError, "allow more rows"): af.run("custom", q, 7000, joined, record=100)


if __name__ == "__main__":
    unittest.main()
