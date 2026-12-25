#!/usr/bin/env python3
"""Fatigue of the titanium connecting rod and its cap over the firing cycle.

    python3 tools/strength/crank/rod.py ROD.msh PRESSURES.npz [--strongest 1.2] [--bore tools/rodfilm/bore-shape.json]

ROD.msh is half the rod with its cap, from rod_mesh.py, with the big end at the origin and the small end up z. PRESSURES.npz
comes from tools/strength/pressures.py. The rod and cap are one piece: the bolts' preload and the bush's press fit are left
out. The material is Ti-6Al-4V (strengths assumed). The target factor is 1.5 (assumed).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1] / "loadcases")]
import loadcases as lc  # noqa: E402
from rod_loads import histories  # noqa: E402
from fem import Fem, fatigue, log, worst  # noqa: E402
from sizes import SIZE  # noqa: E402

MODULUS, POISSON, DENSITY = 114000., .33, 4.43e-9
ENDURANCE, ULTIMATE = 350., 900.               # MPa, assumed
BIG, SMALL = SIZE["big_end"]/2, SIZE["small_bush"]/2        # radii of the two bores as drawn, mm
WAVES = [(0, "cos")] + [(n, f) for n in range(1, 9) for f in ("cos", "sin")]       # pressure and shape round the big-end bore, for --bore


def wave(angle, n, f):
    return getattr(np, f)(n*angle)


def bore_shape(path, moved, F, faces, rod):
    """Write how far the big-end bore's wall moves out under each load, averaged over its width, as WAVES round the bore.

    Its first wave is the bore moving as a whole, which the shaft follows."""
    nodes = np.unique(F.faces[faces])
    p = F.X[nodes]
    out, angle = p[:, 1:]/np.linalg.norm(p[:, 1:], axis=1)[:, None], np.arctan2(p[:, 2], p[:, 1])
    fit = np.column_stack([wave(angle, n, f) for n, f in WAVES])
    shapes = {k: [float("%.4g" % v) for v in np.linalg.lstsq(fit, (moved[k][nodes, 1:]*out).sum(1), rcond=None)[0]] for k in moved}
    lines = ",\n".join("  %s: %s" % (json.dumps(k), json.dumps(v)) for k, v in shapes.items())
    Path(path).write_text("""{
 "about": "Written by tools/strength/crank/rod.py --bore; do not edit by hand. Movement outward of the big-end bore's wall, mm, for one unit of each load: a pressure of 1 MPa in one wave round the bore, or a load of rod_loads.py. Each row gives the size of the waves in the order of the first line, at angles from the joint toward the small end.",
 "waves": %s,
 "area": %.6g,
 "rod": %s,
 "shapes": {
%s
 }
}
""" % (json.dumps([[n, f] for n, f in WAVES]), 2*F.area[faces].sum(), json.dumps({k: float("%.6g" % v) for k, v in rod.items()}), lines))


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("mesh")
    ask.add_argument("pressures")
    ask.add_argument("--strongest", type=float, default=1.)
    ask.add_argument("--bore", help="write how the big-end bore changes shape under each unit load, for tools/rodfilm")
    a = ask.parse_args()
    spec = lc.json.loads((lc.ROOT/"tools/cranktrain/inputs.json").read_text())
    _, size = lc.custom_train()
    piston = lc.bl.value(spec["masses"]["piston_group"], "piston_group")/1e6       # g to tonnes
    length, throw, area = size["rod"], size["stroke"]/2, np.pi/4*size["bore"]**2
    F = Fem(a.mesh, MODULUS, POISSON)
    X, C, face = F.X, F.centre, np.abs(F.normal[:, 0]) < .3
    ends = {"b": (face & (np.abs(np.hypot(C[:, 1], C[:, 2])-BIG) < .12) & (np.abs(C[:, 0]) < 9), [0, 0, 0]),
            "s": (face & (np.abs(np.hypot(C[:, 1], C[:, 2]-length)-SMALL) < .12), [0, 0, length])}
    cases = {}
    for k, (chosen, centre) in ends.items():
        for d, v in (("y+", [0, 1, 0]), ("y-", [0, -1, 0]), ("z+", [0, 0, 1]), ("z-", [0, 0, -1])):
            cases[k+d] = F.bearing(chosen, v, centre, [1, 0, 0])/2                  # half the rod carries half the load
    cases["ay"] = F.body(DENSITY, lambda p: p*0 + [0, 1, 0])
    cases["az"] = F.body(DENSITY, lambda p: p*0 + [0, 0, 1])
    cases["turn"] = F.body(DENSITY, lambda p: np.c_[p[:, 0]*0, -p[:, 2], p[:, 1]])
    cases["spin"] = F.body(DENSITY, lambda p: np.c_[p[:, 0]*0, -p[:, 1], -p[:, 2]])
    if a.bore:
        for n, f in WAVES:
            cases["wave", n, f] = F.surface(ends["b"][0], lambda p: p*[0, 1, 1]/np.hypot(p[:, 1], p[:, 2])[:, None]*wave(np.arctan2(p[:, 2], p[:, 1]), n, f)[:, None])
    mass = 2*DENSITY*F.W.sum()
    middle = cases["spin"][:, 2].sum()*2/mass
    inertia = -2*(cases["turn"]*np.c_[X[:, 0]*0, -X[:, 2], X[:, 1]]).sum()
    log("rod with cap: %.1f g, centre %.2f mm from the big end, inertia about the big end %.0f g mm2" % (mass*1e6, middle, inertia*1e6))

    def near(*p):
        return int(np.argmin(((X-np.array(p))**2).sum(1)))
    one, two = near(0, 0, 30), near(0, 0, 80)
    moved = F.solve(cases, np.r_[3*np.where(np.abs(X[:, 0]) < 1e-6)[0], 3*one+1, 3*one+2, 3*two+1])
    names = [k for k in cases if k[0] != "wave"]
    stress = np.stack([F.stress(moved[k], F.skin) for k in names])
    if a.bore:
        bore_shape(a.bore, {k if k in names else "%s %d" % k[:0:-1]: u for k, u in moved.items() if k[0] != "b"}, F, ends["b"][0], dict(mass=mass, middle=middle, inertia=inertia))
    pressures = np.load(a.pressures)
    for name in pressures.files:
        rpm, p = int(name.split("_")[1]), pressures[name]*a.strongest
        h, (by, bz, sy, sz) = histories(p, rpm, mass, middle, inertia, piston, length, throw, area)
        H = np.stack([h[k] for k in names])
        left = np.abs(np.einsum("kni,kt->ti", np.stack([cases[k] for k in names]), H)[:, 1:]).max()
        factor, high, low, mises = fatigue(stress, H[:, ::4], ENDURANCE, ULTIMATE)
        print("%s rpm, pressure x%g: small end push %.1f kN, pull %.1f kN; crankpin %.1f kN; left over %.1f N; lowest factor %.2f, peak von Mises %.0f MPa" % (
            name.replace("_", ", "), a.strongest, (-sz).max()/1e3, sz.max()/1e3, np.hypot(by, bz).max()/1e3, left, factor.min(), mises.max()))
        for j in worst(X[F.skin], factor):
            print("   ", X[F.skin][j].round(1).tolist(), "factor %.2f, up to %.0f, down to %.0f, von Mises %.0f MPa" % (factor[j], high[j], low[j], mises[j]), flush=True)
