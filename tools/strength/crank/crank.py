#!/usr/bin/env python3
"""Fatigue of the crank over the firing cycle, from the bearing loads of tools/cranktrain.

    python3 tools/strength/crank/crank.py CRANK.msh PRESSURES.npz [--strongest 1.2] [--press 0.020 0.035] [--mouths]

CRANK.msh comes from crank_mesh.py and PRESSURES.npz from tools/strength/pressures.py. The crank turns freely: its bearing
loads, its own mass turning and the torque taken off at the right end balance, and the force left over is printed. The four
balance plugs pull on the outer half of their holes. --strongest scales the pressure, for the strongest single cycles.
--press adds the plugs' press fit, given as one or more interferences on the diameter in mm, and reports the metal within 6 mm of
their holes. The pressure round each hole is a sum of waves, up to six round the hole and even along it, and is worked out so that the
hole and the plug, as both give, meet without friction. The material is nitrided 32CrMoV13 (strengths assumed). At the plug holes half its endurance is used, because a press fit
rubs (fretting) and the holes are ground.
--mouths reports the lowest factor at the edges of each oil hole, for a mesh made with crank_mesh.py --mouths. The holes are taken as smooth and
nitrided like the outside, and the oil's own pressure is left out. The target factor is 1.5 (assumed).
"""
import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "loadcases")]
import loadcases as lc  # noqa: E402
from fem import Fem, fatigue, log, worst  # noqa: E402
from sizes import MOUTHS, SIZE, parameter  # noqa: E402

ENDURANCE, ULTIMATE = 780., 1300.              # MPa, assumed
HOLE_ENDURANCE = ENDURANCE/2                   # at a press fit, assumed
DENSITY = 7.85e-9
PLUG_Y, PLUG_Z, PLUG_D = parameter("crank", "plug_y"), parameter("crank", "plug_z"), SIZE["plug_d"]
PLUG_LENGTH, PLUG_DENSITY = SIZE["web_t"], 17e-9      # tungsten alloy, recalled
PLUG_MODULUS, PLUG_POISSON = 330000., .28            # recalled
PIN, JOURNAL, OFFSET = SIZE["crankpin"]/2, SIZE["journal"]/2, SIZE["offset"]
SIDES = {"y+": [0, 1, 0], "y-": [0, -1, 0], "z+": [0, 0, 1], "z-": [0, 0, -1]}


WAVES = [(0, np.cos)] + [(n, turn) for n in range(2, 7) for turn in (np.cos, np.sin)]    # one wave would only push the plug sideways


def plug_gives(n):
    """How far a plug's surface moves in under a pressure of 1 MPa with n waves round it, mm: a disc in plane stress."""
    if n == 0:
        return (1-PLUG_POISSON)*PLUG_D/2/PLUG_MODULUS
    kappa = (3-PLUG_POISSON)/(1+PLUG_POISSON)
    return (n/(n-1) + (kappa-1-n)/(n+1))/2*PLUG_D/2*(1+PLUG_POISSON)/PLUG_MODULUS


def wave(p, y, n, turn):
    return turn(n*np.arctan2(p[:, 2]+PLUG_Z, p[:, 1]-y))


def across(p, y):
    """Unit vectors straight out from the axis of the plug hole at y."""
    v = np.c_[p[:, 0]*0, p[:, 1]-y, p[:, 2]+PLUG_Z]
    return v/np.linalg.norm(v, axis=1)[:, None]


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("mesh")
    ask.add_argument("pressures")
    ask.add_argument("--strongest", type=float, default=1.)
    ask.add_argument("--press", type=float, nargs="+", default=[], help="interferences of the balance plugs on the diameter, mm")
    ask.add_argument("--mouths", action="store_true", help="report the edges of the oil holes")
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
    F.sign, out, bores = 1, np.hypot(PLUG_Y, PLUG_Z), []
    for ys in (1, -1):
        for xs in (1, -1):
            hole = round_face & (np.abs(np.hypot(C[:, 1]-ys*PLUG_Y, C[:, 2]+PLUG_Z)-PLUG_D/2) < .8) & (xs*x > 0)
            pull = F.bearing(hole, [0, ys*PLUG_Y/out, -PLUG_Z/out], [0, ys*PLUG_Y, -PLUG_Z], [1, 0, 0])
            bores.append((hole, ys*PLUG_Y))
            spin += pull*np.pi/4*PLUG_D**2*PLUG_LENGTH*PLUG_DENSITY*out
    cases["spin"] = spin
    if a.press:
        for b, (hole, y) in enumerate(bores):
            for w, (n, turn) in enumerate(WAVES):
                cases["press", b, w] = F.surface(hole, lambda p: across(p, y)*wave(p, y, n, turn)[:, None])
    unbalance = -spin[:, 2].sum()*1e6
    log("unbalance of the meshed part and its plugs %.0f g mm away from the pin" % unbalance)

    def near(*p):
        return int(np.argmin(((X-np.array(p))**2).sum(1)))
    one, two, three = near(-70, 0, 0), near(70, 0, 0), near(-70, 12, 0)
    moved = F.solve(cases, [3*one, 3*one+1, 3*one+2, 3*two+1, 3*two+2, 3*three+2])
    keep = F.skin[np.abs(X[F.skin, 0]) < 62]
    names, waves = [k for k in cases if k[0] != "press"], [k for k in cases if k[0] == "press"]
    stress = np.stack([F.stress(moved[k], keep) for k in names]).astype("f4")
    fits, round_hole = {}, None
    if a.press:
        # The hole's movement out plus the plug's movement in equals the interference, wave by wave
        gives = np.array([[np.sum(cases[i]*moved[j]) for j in waves] for i in waves])
        fit_by = np.zeros(len(waves))
        for i, (_, b, w) in enumerate(waves):
            (hole, y), (n, turn) = bores[b], WAVES[w]
            area, wavy = F.area[hole], wave(C[hole], y, n, turn)
            gives[i, i] += plug_gives(n)*(area*wavy**2).sum()
            fit_by[i] = area.sum()/2 if n == 0 else 0           # for an interference of 1 mm on the diameter
        size_of = np.linalg.solve(gives, fit_by)
        p = X[keep]
        unit = F.stress(sum(moved[k]*v for k, v in zip(waves, size_of)), keep)
        round_hole = np.min([np.abs(np.hypot(p[:, 1]-y, p[:, 2]+PLUG_Z) - PLUG_D/2) for y in (PLUG_Y, -PLUG_Y)], 0) < 6
        level = np.linalg.eigvalsh(unit[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3))[:, 2]
        j, angle = level.argmax(), np.radians(np.arange(360))
        around = [sum(size_of[waves.index(("press", b, w))]*turn(n*angle) for w, (n, turn) in enumerate(WAVES)) for b in range(len(bores))]
        for fit in a.press:
            fits[fit] = unit*fit
            log("press fit %.3f mm: pressure %.0f MPa on average, %.0f to %.0f round the holes; highest pull %.0f MPa at %s" % (
                fit, np.mean(around)*fit, np.min(around)*fit, np.max(around)*fit, level[j]*fit, p[j].round(1).tolist()))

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
        for fit, steady in ({0: None, **fits} if fits else {}).items():
            some = fatigue(stress[:, round_hole], H[:, ::5], HOLE_ENDURANCE, ULTIMATE, None if steady is None else steady[round_hole])
            j = some[0].argmin()
            print("    round the plug holes, press fit %.3f mm: factor %.2f at %s, up to %.0f, down to %.0f, von Mises %.0f MPa" % (
                fit, some[0][j], X[keep][round_hole][j].round(1).tolist(), some[1][j], some[2][j], some[3].max()))
        for name, places in (MOUTHS if a.mouths else {}).items():
            for place in places:
                close = np.where(np.linalg.norm(X[keep]-place, axis=1) < 5)[0]
                j = close[factor[close].argmin()]
                print("    oil hole", name, "at", np.round(place, 1).tolist(), "factor %.2f at %s, up to %.0f, down to %.0f, von Mises %.0f MPa" % (factor[j], X[keep][j].round(1).tolist(), high[j], low[j], mises[j]))
        for j in worst(X[keep], factor, 5, 5):
            print("   ", X[keep][j].round(1).tolist(), "factor %.2f, up to %.0f, down to %.0f, von Mises %.0f MPa" % (factor[j], high[j], low[j], mises[j]), flush=True)
