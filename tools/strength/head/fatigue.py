#!/usr/bin/env python3
"""Lowest fatigue factors of the cylinder head, from the output of stress.py.

    python3 tools/strength/head/fatigue.py STRESS.npz [--tension] [--even] [share of the clamping force at the bore's edge ...]

Each cycle runs from the clamped head to the clamped head with the cylinder's peak pressure in it. Goodman's line, on the
worst plane, at the strength for each point's own temperature. Only planes whose cycle reaches tension count, because a crack
should not open where the metal stays in compression. That argument fails if hot metal yields and is left in tension when it
cools; warmups.py works out how long such metal lasts. --tension uses the strengths from plain tension tests, which are lower
than those from bending tests. Heat stress above the yield strength is cut down to it, and the highest ratio of the two is
printed first. The force of the studs and its share at the bore's edge change with heat and gas: CLAMP holds them. A share
given on the command line replaces those of the table, before and with the gas. --even loads the bore's edge evenly.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sizes import SIZE  # noqa: E402

# AlSi7Cu0.5Mg0.3-T7. The cold figures are the lowest or middle ones measured on specimens cut from sand-cast cylinder heads
# (documented: Koutiri and others 2013, https://hal.science/hal-00809340): strength 318 to 330 and yield 250 to 260 MPa, and a
# fatigue limit of 83 MPa in bending at 2 million cycles, for half of the specimens. The hot figures keep the ratios to the
# cold ones that Natesan measured on A356 + 0.5% Cu, T7, up to 300 C for strength and 250 C for fatigue (documented:
# https://research.chalmers.se/publication/507834). The fatigue ratios come from the fitted life curves at 2 million cycles,
# which is longer than the tests lasted. Figures above those temperatures are assumed, and no metal here gets there
DEGREES = [20, 150, 200, 250, 300, 350]
ULTIMATE, YIELD, ENDURANCE = [318, 253, 210, 154, 98, 68], [250, 218, 187, 145, 87, 60], [83, 73, 69, 57, 41, 25]
# The same alloy in plain tension: 51 MPa repeated on a mean of 83, and 26 on 172 (documented, Koutiri). The straight line
# through the two reaches 265 MPa with nothing repeated and 74 MPa with no mean. It has no bending, so it is a lower estimate
TENSION = 265/318, 74/83
X, Y = SIZE["stud_x"], SIZE["stud_y"]
HELD = ((-X, Y, 45), (X, Y, 45), (-X, -Y, 49))          # where stress.py holds the head
# One stud's force without gas, N, and what the strongest gas force adds; the share of the clamp at the bore's edge without
# and with that gas. Calculated for studs with a 7.5 mm shank, tightened to 21 kN (issue #252). The head, barrel and case grow
# more than the steel studs, so the force rises with heat
CLAMP = {"9,000 rpm, full throttle": (29300., 1000., .58, .61), "the same, studs 15% tighter": (32400., 1000., .55, .58),
         "70 mph cruise": (28500., 1000., .54, .56),
         "all metal at 100 C": (27500., 1000., .45, .41), "cold, as tightened": (21000., 1000., .50, .48)}
HEAT = {"9,000 rpm, full throttle": "full", "the same, studs 15% tighter": "full", "70 mph cruise": "cruise"}
UNEVEN = .36                                            # the load at the bore's edge is this much above and below its mean (#252)
REGION = ["outside", "coolant wall", "exhaust port", "chamber"]


def mises(s):
    d = s - np.trace(s, axis1=1, axis2=2)[:, None, None]*np.eye(3)/3
    return np.sqrt(1.5*(d**2).sum((1, 2)))


def used(low, high, t):
    """The share of the fatigue strength used at each point on its worst plane, with the repeated and mean stress there."""
    n, out = 300, []
    i = np.arange(n)+.5
    down, turn = np.arccos(1-i/n), np.pi*(1+5**.5)*i
    planes = np.c_[np.cos(turn)*np.sin(down), np.sin(turn)*np.sin(down), np.cos(down)]
    for part in np.array_split(np.arange(len(t)), 20):
        a, b = (np.einsum("nab,da,db->nd", s[part], planes, planes, optimize=True) for s in (low, high))
        repeated, mean = abs(b-a)/2, (a+b)/2
        share = repeated/np.interp(t[part], DEGREES, ENDURANCE)[:, None] + np.maximum(mean, 0)/np.interp(t[part], DEGREES, ULTIMATE)[:, None]
        share = np.where(mean+repeated > 0, share, 0)
        j, k = share.argmax(1), np.arange(len(part))
        out.append(np.c_[share[k, j], repeated[k, j], mean[k, j]])
    return np.vstack(out)


if __name__ == "__main__":
    words = sys.argv[1:]
    if "--tension" in words:
        words.remove("--tension")
        ULTIMATE, ENDURANCE = (list(np.array(v)*k) for v, k in zip((ULTIMATE, ENDURANCE), TENSION))
    if "--even" in words:
        words.remove("--even")
        UNEVEN = 0.
    d = np.load(words[0])
    p = d["points"]
    away = np.min([np.linalg.norm(p-np.array(q), axis=1) for q in HELD], axis=0) > 12
    if "doubtful" in d.files:
        away &= ~d["doubtful"]
        print(f"{d['doubtful'].sum()} points beside nearly flat elements are left out")
    for k in ("full", "cruise"):
        ratio = np.where(away, mises(d["S_"+k].astype(float))/np.interp(d["T_"+k], DEGREES, YIELD), 0)
        j = ratio.argmax()
        print(f"{k}: heat stress up to {ratio[j]:.1f} times the yield strength at {p[j].round(0).astype(int).tolist()}, {d['T_'+k][j]:.0f} C")
    old = float(d["stud"]) if "stud" in d.files else 26500.
    push = float(d["push"])
    for share in list(map(float, words[1:])) or [None]:
        for name, (stud, more, before, after) in CLAMP.items():
            if share is not None:
                before = after = share

            def clamped(force, at_edge, gas):
                """Stress with this force in each stud, this share of what is left at the bore's edge, and this share of the full gas force."""
                left = at_edge*(4*force - gas*push)     # N on the bore's edge; the rest is on the pads round the studs
                edge = left/(4*old)
                total = edge*d["S_clamp_bead"].astype(float) + (force/old-edge)*d["S_clamp_pads"] + gas*d["S_gas_pads"]
                return total + UNEVEN*edge*d["S_clamp_uneven"]
            heat, t = 0, np.full(len(p), 100. if "100" in name else 20.)
            if name in HEAT:
                t = d["T_"+HEAT[name]]
                heat = d["S_"+HEAT[name]].astype(float)
                heat = heat*np.minimum(1, np.interp(t, DEGREES, YIELD)/np.maximum(mises(heat), 1e-9))[:, None, None]
            u = used(clamped(stud, before, 0)+heat, clamped(stud+more, after, 1)+heat, t)
            print(f"{name}: {stud/1e3:.1f} kN a stud, {before:.0%} at the bore's edge and {after:.0%} with the gas")
            chosen = []
            for j in np.argsort(-u[:, 0]):
                if away[j] and all(np.linalg.norm(p[j]-p[q]) > 6 for q in chosen):
                    chosen.append(j)
                    print(f"  {1/max(u[j, 0], .05):.2f} at {p[j].round(1).tolist()}, {REGION[d['region'][j]]}, {t[j]:.0f} C, repeated {u[j, 1]:.0f}, mean {u[j, 2]:.0f} MPa")
                if len(chosen) == 6:
                    break
