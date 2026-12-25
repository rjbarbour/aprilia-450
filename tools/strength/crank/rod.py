#!/usr/bin/env python3
"""Fatigue of the titanium connecting rod and its cap over the firing cycle.

    python3 tools/strength/crank/rod.py ROD.msh PRESSURES.npz [--strongest 1.2]

ROD.msh is half the rod with its cap, from rod_mesh.py, with the big end at the origin and the small end up z. PRESSURES.npz
comes from tools/strength/pressures.py. The rod and cap are one piece: the bolts' preload and the bush's press fit are left
out. The material is Ti-6Al-4V (strengths assumed). The target factor is 1.5 (assumed).
"""
import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "loadcases")]
import loadcases as lc  # noqa: E402
from fem import Fem, fatigue, log, worst  # noqa: E402
from sizes import SIZE  # noqa: E402

MODULUS, POISSON, DENSITY = 114000., .33, 4.43e-9
ENDURANCE, ULTIMATE = 350., 900.               # MPa, assumed
BIG, SMALL = SIZE["big_end"]/2, SIZE["small_bush"]/2        # radii of the two bores as drawn, mm


def rate(f):
    """The change per radian of a repeating 720-degree history."""
    return np.fft.ifft(np.fft.fft(f)*(1j*np.fft.fftfreq(720, 1/720)/2)).real


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("mesh")
    ask.add_argument("pressures")
    ask.add_argument("--strongest", type=float, default=1.)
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
    mass = 2*DENSITY*F.W.sum()
    middle = cases["spin"][:, 2].sum()*2/mass
    inertia = -2*(cases["turn"]*np.c_[X[:, 0]*0, -X[:, 2], X[:, 1]]).sum()
    log("rod with cap: %.1f g, centre %.2f mm from the big end, inertia about the big end %.0f g mm2" % (mass*1e6, middle, inertia*1e6))

    def near(*p):
        return int(np.argmin(((X-np.array(p))**2).sum(1)))
    one, two = near(0, 0, 30), near(0, 0, 80)
    moved = F.solve(cases, np.r_[3*np.where(np.abs(X[:, 0]) < 1e-6)[0], 3*one+1, 3*one+2, 3*two+1])
    names, stress = list(cases), np.stack([F.stress(moved[k], F.skin) for k in cases])
    pressures, t = np.load(a.pressures), np.radians(np.arange(720))
    lean = np.arcsin(throw*np.sin(t)/length)
    for name in pressures.files:
        rpm, p = int(name.split("_")[1]), pressures[name]*a.strongest
        w, gas = rpm*np.pi/30, (p-101325)*1e-6*area
        travel = throw*np.cos(t) + length*np.cos(lean)
        up, along, speed, turning = rate(rate(travel))*w*w, np.c_[-np.sin(lean), np.cos(lean)], rate(lean)*w, rate(rate(lean))*w*w
        side = np.c_[np.cos(lean), np.sin(lean)]
        big = np.c_[-throw*w*w*np.sin(t), -throw*w*w*np.cos(t)]                    # the crankpin's acceleration, cylinder's axes
        ay, az = (big*side).sum(1), (big*along).sum(1)                              # the same in the rod's axes
        bore = -(piston*up + gas)                                                   # on the small end, along the bore
        sy = -(inertia*turning - mass*middle*ay)/length                             # from moments about the big end
        sz = (bore - sy*side[:, 1])/along[:, 1]
        by, bz = mass*(ay - middle*turning) - sy, mass*(az - middle*speed**2) - sz
        h = {"ay": ay, "az": az, "turn": turning, "spin": speed**2}
        for k, v in (("by", by), ("bz", bz), ("sy", sy), ("sz", sz)):
            h[k+"+"], h[k+"-"] = v.clip(0), (-v).clip(0)
        H = np.stack([h[k] for k in names])
        left = np.abs(np.einsum("kni,kt->ti", np.stack([cases[k] for k in names]), H)[:, 1:]).max()
        factor, high, low, mises = fatigue(stress, H[:, ::4], ENDURANCE, ULTIMATE)
        print("%s rpm, pressure x%g: small end push %.1f kN, pull %.1f kN; crankpin %.1f kN; left over %.1f N; lowest factor %.2f, peak von Mises %.0f MPa" % (
            name.replace("_", ", "), a.strongest, (-sz).max()/1e3, sz.max()/1e3, np.hypot(by, bz).max()/1e3, left, factor.min(), mises.max()))
        for j in worst(X[F.skin], factor):
            print("   ", X[F.skin][j].round(1).tolist(), "factor %.2f, up to %.0f, down to %.0f, von Mises %.0f MPa" % (factor[j], high[j], low[j], mises[j]), flush=True)
