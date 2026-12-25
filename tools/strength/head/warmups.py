#!/usr/bin/env python3
"""How many full warm-ups the hottest metal of the cylinder head lasts, from the output of stress.py.

    python3 tools/strength/head/warmups.py STRESS.npz

Metal between the exhaust valves is squeezed by the cooler metal round it each time the head warms up, and is pulled when it
cools. The strain is taken from the elastic heat stress over the modulus, raised by a quarter for the yielding (assumed). It is
compared with tests that cool and heat a clamped specimen while they strain it. No such test was found for the head's own
alloy, AlSi7Cu0.5Mg0.3-T7. Each full warm-up is taken to run from cold to the steady state at 9,000 rpm and full throttle.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fatigue import DEGREES, HELD, YIELD, mises  # noqa: E402
from stress import MODULUS  # noqa: E402

YIELDING, TARGET = 1.25, 1000        # assumed; one full warm-up an hour for 1,000 hours, the longest interval in the design basis
# Highest temperature, C; half the strain range, %; cycles until the load first drops. From 50 C. Read from figure 7 of Azadi and
# Shirazabad 2013 (documented, https://doi.org/10.1016/j.matdes.2012.08.066), gravity cast
AS_CAST = [(275, .36, 2200), (250, .297, 2600), (225, .258, 4300), (200, .217, 6600)]
HEAT_TREATED = [(250, .305, 3200), (225, .248, 4900), (200, .228, 8800)]
# A356 from a cylinder head with 9.5% pores by area and voids up to 0.5 mm, 120 to 280 C. Read from figure 75 of Angeloni 2011
# (documented, https://theses.hal.science/tel-00661622)
POROUS = (280, .17, 350, 600)

if __name__ == "__main__":
    d = np.load(sys.argv[1])
    p = d["points"]
    away = np.min([np.linalg.norm(p-np.array(q), axis=1) for q in HELD], axis=0) > 12
    if "doubtful" in d.files:
        away &= ~d["doubtful"]
    amplitudes = {}
    for name, words in (("full", "9,000 rpm, full throttle"), ("cruise", "steady 70 mph")):
        s, t = mises(d["S_"+name].astype(float)), d["T_"+name]
        over = np.where(away, s/np.interp(t, DEGREES, YIELD), 0)
        j = over.argmax()
        half = YIELDING*s[j]/MODULUS*50
        most = np.where(away, s, 0).argmax()            # a cooler place can strain more and yet be further from yielding
        amplitudes[name] = YIELDING*s[most]/MODULUS*50
        print(f"{words}: heat stress {s[j]:.0f} MPa if the metal did not yield, {over[j]:.1f} times its yield strength, at "
              f"{p[j].round(0).astype(int).tolist()}, {t[j]:.0f} C; half the strain range {half:.2f}%")
        print(f"  largest half strain range anywhere: {amplitudes[name]:.2f}% at {p[most].round(0).astype(int).tolist()}, {t[most]:.0f} C")
    hot, half = d["T_full"][away].max(), amplitudes["full"]
    worse = [c for t, e, c in AS_CAST + HEAT_TREATED if t >= hot and e >= half]
    if not worse:
        raise SystemExit("no test is both hotter and more strained than this head")
    print(f"tests on sound A356 that were hotter and more strained than any place in the head lasted {min(worse)} cycles: "
          f"{min(worse)/TARGET:.1f} times the target of {TARGET} full warm-ups")
    print(f"a test on porous A356, up to {POROUS[0]} C and {POROUS[1]}%, lasted {POROUS[2]} to {POROUS[3]} cycles: below the target")
