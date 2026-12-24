#!/usr/bin/env python3
"""Fatigue of the crank over the firing cycle, from the bearing loads of tools/cranktrain.

    python3 tools/strength/crank/crank.py CRANK.msh PRESSURES.npz [--strongest 1.2]

CRANK.msh comes from crank_mesh.py and PRESSURES.npz from tools/strength/pressures.py. The crank turns freely: its bearing
loads, its own mass turning and the torque taken off at the right end balance, and the force left over is printed. The four
balance plugs pull on the outer half of their holes; their press fit is left out. --strongest scales the pressure, for the
strongest single cycles. The material is nitrided 32CrMoV13 (strengths assumed). The target factor is 1.5 (assumed).
"""
import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "loadcases")]
import loadcases as lc  # noqa: E402
from fem import Fem, fatigue, log, worst  # noqa: E402
from sizes import SIZE, parameter  # noqa: E402

ENDURANCE, ULTIMATE = 780., 1300.              # MPa, assumed
DENSITY = 7.85e-9
PLUG_Y, PLUG_Z, PLUG_D = parameter("crank", "plug_y"), parameter("crank", "plug_z"), SIZE["plug_d"]
PLUG_LENGTH, PLUG_DENSITY = SIZE["web_t"], 17e-9      # tungsten alloy, recalled
PIN, JOURNAL, OFFSET = SIZE["crankpin"]/2, SIZE["journal"]/2, SIZE["offset"]
SIDES = {"y+": [0, 1, 0], "y-": [0, -1, 0], "z+": [0, 0, 1], "z-": [0, 0, -1]}

if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("mesh")
    ask.add_argument("pressures")
    ask.add_argument("--strongest", type=float, default=1.)
    a = ask.parse_args()
    _, size = lc.custom_train()
    throw = size["stroke"]/2
    F = Fem(a.mesh, 205000., .29)
    X, C = F.X, F.centre
    x, round_face = C[:, 0], np.abs(F.normal[:, 0]) < .25
    from_pin, from_axis = np.hypot(C[:, 1], C[:, 2]-throw), np.hypot(C[:, 1], C[:, 2])
    pin, journal = np.abs(from_pin-PIN) < .45, np.abs(from_axis-JOURNAL) < .45
    # f and r: front and rear rod on the crankpin. L and R: main journals
    faces = {"f": pin & (np.abs(x+OFFSET) < 8.5), "r": pin & (np.abs(x-OFFSET) < 8.5), "L": journal & (np.abs(x-47) < 12), "R": journal & (np.abs(x+47) < 12)}
    F.sign, cases = -1, {}
    for k, chosen in faces.items():
        for d, v in SIDES.items():
            cases[k+d] = F.bearing(round_face & chosen, v, [0, 0, throw if k in "fr" else 0], [1, 0, 0])
    end = round_face & (np.abs(from_axis-17.5) < .45) & (x < -60) & (x > -66.5)
    twist = F.surface(end, lambda p: np.c_[p[:, 0]*0, -p[:, 2], p[:, 1]])
    even = F.surface(end, lambda p: np.ones((len(p), 1))*[0, 1, 1])
    twist[:, 1:] -= even[:, 1:]*twist.sum(0)[1:]/even.sum(0)[1:]
    cases["torque"] = twist/(X[:, 1]*twist[:, 2] - X[:, 2]*twist[:, 1]).sum()
    # The crank's own mass and the plugs, for a turning speed of 1 rad/s
    spin = F.body(DENSITY, lambda p: np.c_[p[:, 0]*0, -p[:, 1], -p[:, 2]])
    F.sign, out = 1, np.hypot(PLUG_Y, PLUG_Z)
    for ys in (1, -1):
        for xs in (1, -1):
            hole = round_face & (np.abs(np.hypot(C[:, 1]-ys*PLUG_Y, C[:, 2]+PLUG_Z)-PLUG_D/2) < .8) & (xs*x > 0)
            pull = F.bearing(hole, [0, ys*PLUG_Y/out, -PLUG_Z/out], [0, ys*PLUG_Y, -PLUG_Z], [1, 0, 0])
            spin += pull*np.pi/4*PLUG_D**2*PLUG_LENGTH*PLUG_DENSITY*out
    cases["spin"] = spin
    unbalance = -spin[:, 2].sum()*1e6
    log("unbalance of the meshed part and its plugs %.0f g mm away from the pin" % unbalance)

    def near(*p):
        return int(np.argmin(((X-np.array(p))**2).sum(1)))
    one, two, three = near(-70, 0, 0), near(70, 0, 0), near(-70, 12, 0)
    moved = F.solve(cases, [3*one, 3*one+1, 3*one+2, 3*two+1, 3*two+2, 3*three+2])
    keep, names = F.skin[np.abs(X[F.skin, 0]) < 62], list(cases)
    stress = np.stack([F.stress(moved[k], keep) for k in names]).astype("f4")

    # The bearing loads must belong to this crank's own unbalance, or they would not balance
    spec = lc.json.loads((lc.ROOT/"tools/cranktrain/inputs.json").read_text())
    train = lc.bl.Train(size, {k: lc.bl.value(v, k) for k, v in spec["masses"].items()}, unbalance=unbalance)
    turned, pressures = 1j/train.pin, np.load(a.pressures)
    for name in pressures.files:
        rpm, p = int(name.split("_")[1]), pressures[name]*a.strongest
        load = train.loads(p, rpm)
        forces = {"f": load["rod"][0]*turned, "r": load["rod"][1]*turned, "L": -load["main"][0]*turned, "R": -load["main"][1]*turned}
        h = {"spin": np.full(720, (rpm*np.pi/30)**2), "torque": throw*(forces["f"].real + forces["r"].real)}
        for k, z in forces.items():
            h[k+"y+"], h[k+"y-"], h[k+"z+"], h[k+"z-"] = z.real.clip(0), (-z.real).clip(0), z.imag.clip(0), (-z.imag).clip(0)
        H = np.stack([h[n] for n in names])
        left = np.einsum("kni,kt->ti", np.stack([cases[n] for n in names]), H)
        factor, high, low, mises = fatigue(stress, H[:, ::5], ENDURANCE, ULTIMATE)
        print("%s rpm, pressure x%g, peak %.1f MPa: rod %.1f kN, main %.1f kN, torque up to %.0f N m, left over %.0f N; lowest factor %.2f, peak von Mises %.0f MPa" % (
            name.replace("_", ", "), a.strongest, p.max()/1e6, max(abs(z).max() for z in load["rod"])/1e3, max(abs(z).max() for z in load["main"])/1e3,
            np.abs(h["torque"]).max()/1e3, np.abs(left).max(), factor.min(), mises.max()))
        for j in worst(X[keep], factor, 5, 5):
            print("   ", X[keep][j].round(1).tolist(), "factor %.2f, up to %.0f, down to %.0f, von Mises %.0f MPa" % (factor[j], high[j], low[j], mises[j]), flush=True)
