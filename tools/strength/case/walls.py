#!/usr/bin/env python3
"""Fatigue of the two main bearing walls, with the main bearing shells pressed in, from the unit loads of unit_loads.py.

    python3 tools/strength/case/walls.py UNIT.npz PRESSURES.npz [--spots N]

PRESSURES.npz comes from tools/strength/pressures.py. The report gives the lowest Goodman factor in each wall at each speed,
with the case cold and with it 100 K warmer than when the shells were pressed in, against a target of 1.5 (assumed).
--spots also lists the N weakest separate places in each wall at the speed with the lowest factor.

The pressing is worked out from thick-ring formulas for the shell and the case's own calculated flexibility. The bearing
clearance is not checked here.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "loadcases")]
import loadcases as lc  # noqa: E402
from fem import directions  # noqa: E402
from sizes import SIZE, parameter  # noqa: E402

ULTIMATE, ENDURANCE = 234., 52.5          # A356-T6, MPa: documented, assumed
SHELL_IN, SHELL_OUT = SIZE["journal"]/2, SIZE["main_housing"]/2          # main shell radii, mm
STEEL, STEEL_POISSON = 206e3, .3
EXPANSION = (22 - 11.5) * 1e-6            # aluminium less steel, per K: recalled
PRESS = parameter("main_shell", "press")  # interference on the diameter, mm: assumed
LOADS = ["mainLy", "mainLz", "mainRy", "mainRz", "gas_front", "gas_rear"]
PLANES = directions(300)


def six(s):
    return np.stack([s[:, 0, 0], s[:, 1, 1], s[:, 2, 2], s[:, 0, 1], s[:, 1, 2], s[:, 0, 2]], 1)


def factor(unit, steady, history):
    """Goodman factor on the worst plane at each point. Mean compression earns no credit."""
    out = np.empty(len(steady))
    for c in range(0, len(out), 1500):
        part = slice(c, c + 1500)
        s = np.einsum("nkd,kt->ndt", unit[part] @ PLANES.T, history, optimize=True) + (steady[part] @ PLANES.T)[:, :, None]
        high, low = s.max(2), s.min(2)
        out[part] = (1 / ((high - low)/2/ENDURANCE + np.maximum((high + low)/2, 0)/ULTIMATE)).min(1)
    return out


def cycle(train, geometry, pressure, rpm):
    """The six loads over the cycle: both main bearings, across and up, and the gas force on each cylinder, N."""
    x = np.arange(720)
    gas = (pressure - 101325) * np.pi/4 * (geometry["bore"]/1e3)**2
    left, right = train.loads(pressure, rpm)["main"][:2]
    return np.stack([left.real, left.imag, right.real, right.imag, gas, gas[(x - round(geometry["firing_interval"])) % 720]])[:, ::3]


def stretch(d):
    """How far each bearing bore, and a shell, gives for 1 MPa between them, mm: the case solved, the shell as a thick ring."""
    shell = SHELL_OUT/STEEL * ((SHELL_OUT**2 + SHELL_IN**2)/(SHELL_OUT**2 - SHELL_IN**2) - STEEL_POISSON)
    opens = {}
    for s in "LR":
        n = d["bore" + s]
        x, u = d["X"][n], d["press" + s + "_u"][n]
        opens[s] = float(((u[:, 1]*x[:, 1] + u[:, 2]*x[:, 2])/np.hypot(x[:, 1], x[:, 2])).mean())
    return opens, shell


def shell_pressure(warm, opens, shell):
    """Pressure between a shell and the case, MPa, with the case this much warmer than when the shell was pressed in."""
    return (PRESS/2 - EXPANSION*warm*SHELL_OUT) / (opens + shell)


def separate(f, points, count, apart=6.):
    """The places with the lowest factors, at least 6 mm from each other."""
    chosen = []
    for j in np.argsort(f):
        if all(np.linalg.norm(points[j] - points[q]) > apart for q in chosen):
            chosen.append(j)
        if len(chosen) == count:
            break
    return chosen


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("unit")
    ask.add_argument("pressures")
    ask.add_argument("--spots", type=int, default=0)
    a = ask.parse_args()
    d, pressures = np.load(a.unit), np.load(a.pressures)
    points = d["X"][d["keep"]]
    radius = np.hypot(points[:, 1], points[:, 2])
    wall = (radius > 30) & (radius < 62) & (abs(points[:, 0]) > 34) & (abs(points[:, 0]) < 65.6)
    unit = np.stack([six(d[k + "_S"][wall]) for k in LOADS], 1) / 1e4       # the unit loads are 10 kN
    points = points[wall]
    press = {s: six(d["press" + s + "_S"][wall]) for s in "LR"}             # for 1 MPa on the bore
    opens, shell = stretch(d)
    train, geometry = lc.custom_train()
    print(f"Lowest Goodman factor of each bearing wall, shells pressed in by {PRESS:.3f} mm, target 1.5 (assumed). Calculated.")
    lowest = (9., None)
    for warm in (0, 100):
        pressed = {s: shell_pressure(warm, opens[s], shell) for s in "LR"}
        steady = sum(pressed[s]*press[s] for s in "LR")
        # only the points that a quick estimate puts among the worst are worked out in full
        rough = np.abs(unit).max((1, 2))*25e3/ENDURANCE + np.abs(steady).max(1)/ULTIMATE
        some = np.argsort(-rough)[:25000]
        print(f"case {warm} K warmer; pressure on the shells {', '.join(f'{pressed[s]:.1f}' for s in 'LR')} MPa (left, right)")
        for name in pressures.files:
            f = factor(unit[some], steady[some], cycle(train, geometry, pressures[name], int(name.split("_")[1])))
            text = []
            for side, sign in (("left", 1), ("right", -1)):
                mine = np.where(points[some, 0]*sign > 0)[0]
                j = mine[np.argmin(f[mine])]
                text.append(f"{side} {f[j]:.2f} at {points[some][j].round(0).astype(int).tolist()}")
            print(f"  {name.replace('_', ', ')} rpm: " + "; ".join(text), flush=True)
            if f.min() < lowest[0]:
                lowest = f.min(), (warm, name, f, points[some])
    if a.spots:
        warm, name, f, p = lowest[1]
        print(f"Weakest places, case {warm} K warmer, {name.replace('_', ', ')} rpm")
        for side, sign in (("left", 1), ("right", -1)):
            mine = np.where(p[:, 0]*sign > 0)[0]
            for j in mine[separate(f[mine], p[mine], a.spots)]:
                print(f"  {side} {f[j]:.2f} at {p[j].round(1).tolist()}")
