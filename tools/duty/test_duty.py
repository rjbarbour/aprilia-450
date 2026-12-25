"""Tests of the gearbox shaft loads and bearing lives in duty.py. Run from the repository root:
    python3 -m unittest discover -s tools/duty
"""
import math
import types
import unittest

import numpy as np

import duty


class ShaftLoads(unittest.TestCase):
    def test_the_torques_on_each_shaft_cancel(self):
        for gear in range(1, 6):
            for shaft, forces in duty.shaft_forces(gear, 40, 15).items():
                torques = [y * fz - z * fy for (fy, fz), _, (y, z) in forces]
                self.assertAlmostEqual(sum(torques) / max(map(abs, torques)), 0, places=9, msg=f"{shaft}, gear {gear}")

    def test_the_torques_are_the_crank_torque_through_the_ratios(self):
        for gear, (a, b) in enumerate(duty.TEETH, 1):
            on = {shaft: [abs(y * fz - z * fy) / 1000 for (fy, fz), _, (y, z) in forces] for shaft, forces in duty.shaft_forces(gear, 40, 15).items()}
            main = 40 * duty.PRIMARY[1] / duty.PRIMARY[0]
            for got in on["main"]:
                self.assertAlmostEqual(got, main)
            for got in on["out"]:
                self.assertAlmostEqual(got, main * b / a)

    def test_gears_push_the_shafts_apart_and_the_chain_pulls_aft(self):
        forces = duty.shaft_forces(3, 40, 15)
        (from_output, *_), (from_primary, *_) = forces["main"]
        (from_main, *_), (chain, *_) = forces["out"]
        self.assertGreater(from_main @ duty.OUTPUT_FROM_MAIN, 0)
        self.assertLess(from_output @ duty.OUTPUT_FROM_MAIN, 0)
        self.assertGreater(from_primary @ duty.MAIN_FROM_CRANK, 0)
        np.testing.assert_allclose(from_main, -from_output)
        self.assertGreater(chain[0], 0)
        self.assertEqual(chain[1], 0)

    def test_the_pressure_angle_sets_the_force_that_parts_the_gears(self):
        force = duty.shaft_forces(2, 40, 15)["out"][0][0]
        along = duty.OUTPUT_FROM_MAIN / np.hypot(*duty.OUTPUT_FROM_MAIN)
        apart = force @ along
        self.assertAlmostEqual(math.degrees(math.atan2(apart, math.sqrt(force @ force - apart ** 2))), duty.BOX["pressure_angle"])

    def test_bearings_share_a_load_by_its_distance(self):
        up = np.array([0.0, 100.0])
        for x, left, right in ((0, 50, 50), (20, 100, 0), (-10, 25, 75), (40, 150, -50)):    # the last one overhangs the left bearing
            on_left, on_right = duty.reactions([(up, x, None)], (20, -20))
            self.assertAlmostEqual(on_left[1], left)
            self.assertAlmostEqual(on_right[1], right)


class BearingLife(unittest.TestCase):
    def life(self, engine, shock):
        build = types.SimpleNamespace(engine=engine, sprockets=(15, 44))
        state = {"gear": 5, "share": 1.0}
        return {k: h for k, (h, _) in duty.bearing_life(build, [{"rpm": 6000, "torque": 20.0}], [state], shock).items()}

    def test_one_steady_load_by_hand(self):
        load = duty.shaft_loads(5, 20.0, 15)["main"][1]
        rpm = 6000 * duty.PRIMARY[0] / duty.PRIMARY[1]
        hand = 1e6 / 60 / rpm * (duty.BOX["ratings"]["main"][1] * 1000 / load) ** 3
        self.assertAlmostEqual(self.life("modified_original", 1.0)["main", 1] / hand, 1)

    def test_shock_shortens_a_roller_bearings_life_by_its_own_exponent(self):
        smooth, shocked = self.life("custom", 1.0), self.life("custom", 1.5)
        for key in smooth:
            exponent = duty.BOX["custom_output"]["exponent"] if key == ("out", 0) else 3
            self.assertAlmostEqual(smooth[key] / shocked[key], 1.5 ** exponent)
        self.assertNotEqual(duty.BOX["custom_output"]["exponent"], 3)


if __name__ == "__main__":
    unittest.main()
