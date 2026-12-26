"""Tests of the oil sums. Run: python3 -m unittest discover -s tools/budgets"""
import unittest

import budgets


class PistonJets(unittest.TestCase):
    def test_pressures_add_up_in_hot_and_cold_oil(self):
        """The pressure before each valve is used up by the ball, the seat, the ways and the jet, or no oil flows."""
        for viscosity, bearing, head in ((7, 1.4, 1.05), (100, 0.3, 0.4), (1500, 0.05, 0.1)):
            for supply in (200, 250, 255, 300, 450, 600):
                for which, (before, *lost, at_jet, flow) in budgets.jet_valves(supply, viscosity, bearing, head)[0].items():
                    with self.subTest(valve=which, viscosity=viscosity, supply=supply):
                        if flow > 1e-6:
                            self.assertAlmostEqual(before - sum(lost), at_jet, delta=0.05)
                            self.assertAlmostEqual(budgets.jet_flow(budgets.get("oil", "piston_jet"), at_jet), flow, delta=1e-4)
                        else:
                            self.assertLess(before - sum(lost), 0.05)

    def test_springs_open_their_valves_at_the_set_pressure(self):
        for which in budgets.get("oil", "valve_jets"):
            force, stiffness, _, free, _, _ = budgets.valve_spring(which)
            shut = budgets.get("oil", "valve_spring")[which][2]
            self.assertAlmostEqual(stiffness * (free - shut), force)


if __name__ == "__main__":
    unittest.main()
