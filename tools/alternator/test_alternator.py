"""Checks of the alternator's field and circuit against cases that can be worked out by hand."""
import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import circuit  # noqa: E402
from field import MU0, Machine, Steel  # noqa: E402

EASY = [[1.0, 50.0], [1.8, 90.0], [3.0, 1e5]]          # a steel that needs almost no field
SHAPE = {"stator_bore": 40, "slot_bottom": 34, "tip_inner": 43, "stator_r": 45.5, "tooth_w": 7, "opening": 0, "slots": 18, "poles": 12, "magnet_r": 46.5, "shell_in": 49.5,
         "magnet_gap": 1.5, "shell_out": 54, "tooth_out": 57.4, "trigger_w": 10, "sensor_r": 58.2, "edge": 85, "tooth_turn": 0}


class Field(unittest.TestCase):
    def test_gap_field_of_an_ideal_circuit(self):
        """With closed slots and perfect steel, the middle of a magnet drives a flux set by the magnet and gap thicknesses alone."""
        m = Machine(SHAPE, {"stator": EASY, "rotor": EASY}, (1.0, 1.05))
        gap = m.solve(0).radial()[np.argmin(np.abs(m.r_mid - 0.0465 + 1e-4))]
        inner, face, outer = 45.5, 46.5, 49.5
        by_hand = 1.0 / 1.05 * math.log(outer / face) / (math.log(face / inner) + math.log(outer / face) / 1.05) * 48 / 46.4      # one-dimensional, along the radius
        middle = abs(gap[m.cells // 4])
        self.assertAlmostEqual(middle / by_hand, 1.0, delta=0.06)

    def test_no_current_and_no_magnets_give_no_field(self):
        m = Machine(SHAPE, {"stator": EASY, "rotor": EASY}, (1.0, 1.05))
        self.assertLess(np.abs(m.solve(0, magnets=False).a).max(), 1e-12)

    def test_steel_follows_its_table_and_then_air(self):
        steel = Steel([[1.0, 100.0], [2.0, 10000.0]])
        self.assertAlmostEqual(float(steel(np.array([1.0 + MU0 * 100]))[0][0]), 100.0, places=6)
        self.assertAlmostEqual(float(steel(np.array([3.0]))[1][0]) * MU0, 1.0, places=6)


class Circuit(unittest.TestCase):
    def test_power_balances(self):
        """What the magnets put in goes to the battery, the diodes and the copper, so the charge cannot exceed the shorted winding's."""
        flux, henry = 0.011, 100e-6
        amps, rms, _ = circuit.run({1: flux}, 6, [3000, 9000], henry, 1e-6, 14, 0.0)
        shorted = flux / henry / math.sqrt(2)
        self.assertTrue((rms < shorted).all())
        self.assertAlmostEqual(rms[1] / shorted, math.sqrt(1 - (0.45 * 14 / (flux / math.sqrt(2) * 5654.9)) ** 2), delta=0.03)
        self.assertAlmostEqual(amps[1] / rms[1], 3 * math.sqrt(2) / math.pi, delta=0.03)      # three-phase bridge with smooth current

    def test_nothing_flows_below_the_battery_voltage(self):
        amps, _, _ = circuit.run({1: 0.005}, 6, [1500], 100e-6, 0.1, 14, 0.9)       # line voltage peaks at 8.2 V
        self.assertLess(amps[0], 0.05)


if __name__ == "__main__":
    unittest.main()
