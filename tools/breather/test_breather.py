import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import breather  # noqa: E402
import gas  # noqa: E402
import petal  # noqa: E402


class Petal(unittest.TestCase):
    def test_a_plain_strip_matches_the_formulas(self):
        """A strip of one width: first frequency 0.1615 t / L2 sqrt(E / density). The rounded tip is lighter, so it is a little higher."""
        strip = {"length": 0.02, "arm": 0.009, "thick": 2e-4, "modulus": 210e9, "density": 7700}
        found = petal.study({**strip, "head": 0.0002, "port": 0.0002})
        self.assertAlmostEqual(found["f"][0] / (0.16154 * 2e-4 / 0.02 ** 2 * math.sqrt(210e9 / 7700)), 1, delta=0.02)

    def test_a_load_at_the_tip_bends_as_the_formula_says(self):
        """A small port at the tip acts as a point load: stiffness 3 E I / L3, and curvature at the clamp 3 / L2 for each metre of tip lift."""
        found = petal.study({"length": 0.02, "arm": 0.009, "head": 0.0002, "port": 0.0002, "thick": 2e-4, "modulus": 210e9, "density": 7700})
        self.assertAlmostEqual(found["k"] / (3 * 210e9 * 0.009 * 2e-4 ** 3 / 12 / 0.0199 ** 3), 1, delta=0.03)
        self.assertAlmostEqual(found["curve_per_tip"] * 0.02 ** 2 / 3, 1, delta=0.03)


class Gas(unittest.TestCase):
    def test_nozzle_chokes_and_reverses(self):
        self.assertEqual(gas.nozzle(1e5, 1e5, 1e-4, 300.0), 0)
        self.assertAlmostEqual(gas.nozzle(1e5, 2e4, 1e-4, 300.0), gas.nozzle(1e5, 5e4, 1e-4, 300.0))
        self.assertAlmostEqual(gas.nozzle(1e5, 9e4, 1e-4, 300.0), -gas.nozzle(9e4, 1e5, 1e-4, 300.0))
        self.assertAlmostEqual(gas.nozzle(1e5, 5e4, 1e-4, 300.0), 0.6847 * 1e5 * 1e-4 / math.sqrt(gas.R_AIR * 300), delta=3e-6)

    def test_passage_flow_settles_and_restrains_the_valve(self):
        """Started from rest, the flow settles where the push equals the loss, and a narrower passage raises the chamber's pressure."""
        flow = 0.0
        for _ in range(2000):
            flow = gas.through(5000.0, flow, 1 / (2 * 0.97 * 2e-5 ** 2), 1000 / 1e-6)
        self.assertAlmostEqual(flow / (2e-5 * math.sqrt(2 * 0.97 * 5000)), 1, delta=0.01)
        wide = breather.OIL["vent_d"]
        usual = breather.case(5000, 38.0)["mean"]
        try:
            breather.OIL["vent_d"] = 4
            self.assertGreater(breather.case(5000, 38.0)["mean"], usual + 0.03)
        finally:
            breather.OIL["vent_d"] = wide

    def test_volume_changes_at_its_own_rate(self):
        size = (0.001, 0.076, 0.0495, 0.104, 2.4, 1.1)
        for angle in np.linspace(0, 6, 7):
            step = (gas.volume(angle + 1e-6, *size)[0] - gas.volume(angle - 1e-6, *size)[0]) / 2e-6
            self.assertAlmostEqual(step * 1e6, gas.volume(angle, *size)[1] * 1e6, places=3)

    def test_what_enters_leaves(self):
        """In a steady state the outlet carries the blow-by, and the separator carries that, the tank's gas and nothing else."""
        found = breather.case(5000, 38.0)
        self.assertAlmostEqual(found["out"], 38.0, delta=0.5)
        self.assertLess(found["mean"], 1.0)


if __name__ == "__main__":
    unittest.main()
