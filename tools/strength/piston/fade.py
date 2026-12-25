#!/usr/bin/env python3
"""How fast the steady heat stress at the root of a ring groove fades by creep, and what the fatigue factor becomes.

    python3 tools/strength/piston/fade.py STILL HIGHEST CELSIUS

STILL and HIGHEST are the two stresses that fatigue.py prints for the place, in MPa, and CELSIUS its temperature.
The strain that comes from uneven heat is held, so creep turns part of it into lasting strain and the stress falls. The part of the
mean stress that comes from the gas and the piston's own mass does not fade.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fatigue import FATIGUE, TENSILE  # noqa: E402

# Creep of forged 2618A-T61 at 230 C: strain in % = a t^n after t hours. Fitted from 0.3 to 100 hours (at 140 MPa to 46 hours) to the tests of
# the German Federal Institute for Materials Research and Testing (documented data, doi.org/10.5281/zenodo.15864549). A groove hotter than 230 C fades faster
STRESS, A, N = [40, 70, 100, 140], [.0065, .0076, .0176, .0605], [.27, .43, .46, .60]
MODULUS = 65000.                                        # MPa at 230 C, between the documented 74,000 at 20 C and 62,000 at 300 C


def fade(heat, load, hours):
    """The heat stress left after each number of hours, under a steady load stress."""
    strain, t, step, left = 1e-4, 0., 1e-3, []
    for end in hours:
        while t < end:
            d = min(step, end - t)
            a, n = math.exp(np.interp(heat + load, STRESS, np.log(A))), np.interp(heat + load, STRESS, N)
            grown = a * n * max((strain / a) ** (1 / n), 1e-3) ** (n - 1) * d       # the rate depends on the strain so far, not on the time
            strain, heat, t, step = strain + grown, max(heat - MODULUS * grown / 100, 0), t + d, min(step * 1.03, .05)
        left.append(heat)
    return left


if __name__ == "__main__":
    still, highest, celsius = map(float, sys.argv[1:4])
    swing = (highest - still) / 2
    strength, tensile = np.interp(celsius, *FATIGUE["1e7"]), np.interp(celsius, *TENSILE)
    hours = 0, 1, 5, 15, 50                              # full throttle takes about 15 of 500 hours (assumed, design basis section 2)
    for h, heat in zip(hours, fade(still, swing, hours)):
        print(f"after {h:2d} hours at full throttle: heat stress {heat:.0f} MPa, factor {1 / (swing / strength + (heat + swing) / tensile):.2f}")
