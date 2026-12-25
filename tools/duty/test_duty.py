"""Tests of the gearbox shaft loads and bearing lives in duty.py. Run from the repository root:
    python3 -m unittest discover -s tools/duty
"""
import math
import types
import unittest

import numpy as np

import duty


def turning(gear, torque=40, sprocket=15):
    """Torque in N m of each force about its own shaft, from where the gears and the chain touch it."""
    forces, moment = duty.shaft_forces(gear, torque, sprocket), lambda f, at: (at[0] * f[1] - at[1] * f[0]) / 1000
    a, b = duty.TEETH[gear - 1]
    first, second = duty.PRIMARY
    (from_output, _), (from_crank, _) = forces["main"][0]
    (from_main, _), (chain, _) = forces["out"][0]
    return dict(main=[moment(from_output, duty.OUTPUT_FROM_MAIN * a / (a + b)), moment(from_crank, -duty.MAIN_FROM_CRANK * second / (first + second))],
                out=[moment(from_main, -duty.OUTPUT_FROM_MAIN * b / (a + b)), moment(chain, (0, duty.BOX["chain_pitch"] / 2 / math.sin(math.pi / sprocket)))])


class ShaftLoads(unittest.TestCase):
    def test_the_torques_cancel_and_follow_the_ratios(self):
        for gear, (a, b) in enumerate(duty.TEETH, 1):
            main = 40 * duty.PRIMARY[1] / duty.PRIMARY[0]
            for shaft, want in (("main", main), ("out", main * b / a)):
                one, other = turning(gear)[shaft]
                self.assertAlmostEqual(one, -other, msg=f"{shaft}, gear {gear}")
                self.assertAlmostEqual(abs(one), want, msg=f"{shaft}, gear {gear}")

    def test_gears_push_the_shafts_apart_and_the_chain_pulls_aft(self):
        forces = duty.shaft_forces(3, 40, 15)
        (from_output, _), (from_crank, _) = forces["main"][0]
        (from_main, _), (chain, _) = forces["out"][0]
        self.assertGreater(from_main @ duty.OUTPUT_FROM_MAIN, 0)
        self.assertGreater(from_crank @ duty.MAIN_FROM_CRANK, 0)
        np.testing.assert_allclose(from_main, -from_output)
        self.assertGreater(chain[0], 0)
        self.assertEqual(chain[1], 0)

    def test_the_pressure_angle_sets_the_force_that_parts_the_gears(self):
        force = duty.shaft_forces(2, 40, 15)["out"][0][0][0]
        apart = force @ duty.OUTPUT_FROM_MAIN / np.hypot(*duty.OUTPUT_FROM_MAIN)
        self.assertAlmostEqual(math.degrees(math.atan2(apart, math.sqrt(force @ force - apart ** 2))), duty.BOX["pressure_angle"])

    def test_the_bearings_share_the_forces_by_their_distances(self):
        """Moments about each bearing in turn. The sprocket stands outside its bearing, so the two carry more than the chain's pull."""
        for gear in range(1, 6):
            loads = duty.shaft_loads(gear, 40, 15)
            for shaft, (forces, (left, right)) in duty.shaft_forces(gear, 40, 15).items():
                on_left = sum(f * (x - right) / (left - right) for f, x in forces)
                on_right = sum(f * (left - x) / (left - right) for f, x in forces)
                np.testing.assert_allclose(loads[shaft], [np.hypot(*on_left), np.hypot(*on_right)])


class BearingLife(unittest.TestCase):
    def life(self, rollers, shock):
        build = types.SimpleNamespace(rollers=rollers, sprockets=(15, 44), planes=duty.PLANES)
        return {k: h for k, (h, _) in duty.bearing_life(build, [{"rpm": 6000, "torque": 20.0}], [{"gear": 5, "share": 1.0}], shock).items()}

    def test_one_steady_load_by_hand(self):
        load = duty.shaft_loads(5, 20.0, 15)["main"][1]
        rpm = 6000 * duty.PRIMARY[0] / duty.PRIMARY[1]
        hand = 1e6 / 60 / rpm * (duty.BOX["ratings"]["main"][1] * 1000 / load) ** 3
        self.assertAlmostEqual(self.life([], 1.0)["main", 1] / hand, 1)

    def test_shock_shortens_a_roller_bearings_life_by_its_own_exponent(self):
        smooth, shocked = self.life([["out", 0]], 1.0), self.life([["out", 0]], 1.5)
        for key in smooth:
            self.assertAlmostEqual(smooth[key] / shocked[key], 1.5 ** (duty.BOX["roller"]["exponent"] if key == ("out", 0) else 3))
        self.assertGreater(duty.BOX["roller"]["exponent"], 3.3)

    def test_the_shock_factor_of_the_inputs_is_used_when_none_is_given(self):
        self.assertEqual(self.life([], None), self.life([], duty.BOX["shock"]))


if __name__ == "__main__":
    unittest.main()
