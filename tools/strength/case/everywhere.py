#!/usr/bin/env python3
"""Lowest fatigue factor everywhere in the case halves, with the engine firing and the chain pulling, from whole_case.py.

    python3 tools/strength/case/everywhere.py WHOLE.npz PRESSURES.npz [--spots 12] [--split FOLDER]

walls.py looks only at the two main bearing walls. This script looks at every point, so that a pocket cut elsewhere is judged too.
Firing: each speed of PRESSURES.npz, shells pressed in and cylinder studs tightened, the case cold and 100 K warmer. Chain and
gears: from nothing to full torque and back, in first and in second gear, although the rear tyre should slip before that in first
(tools/duty). The engine also fires while a gear holds its full load, which adds a steady stress. The target is 1.5 (assumed).
Landing: the cases of mounts.py.

--split writes unit.npz and mounts.npz to a folder, in the form that walls.py, joint.py and mounts.py read.
Points within 9 mm of a stud's axis, beside its thread, are left out: tools/strength/stud works those out. The studs are left out
of the landing, as in mounts.py. The mesh of the whole case is coarse at sharp corners, where it gives a factor that is too high.
Check the places this script lists with place_detail.py.
"""
import argparse
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import mounts  # noqa: E402
import unit_loads as ul  # noqa: E402
import walls  # noqa: E402
import loadcases as lc  # noqa: E402

STUD = {0: 21e3, 100: 29.3e3}      # N, pull of each cylinder stud with the case cold, and warm at full throttle: calculated, decision D-53
BEARING = 75., 28.          # inside this radius and beyond this distance from the joint a point belongs to a main bearing wall, mm


def pressures_on_shells(d):
    """What a shell presses with, MPa, for the case cold and 100 K warmer."""
    opens, shell = walls.stretch(d)
    return {warm: {s: walls.shell_pressure(warm, opens[s], shell) for s in "LR"} for warm in (0, 100)}


def factors(stress, pressed, pressures, chosen=None, loud=True):
    """For each point: the lowest firing factor, the factor for the gears' load coming and going, and the lowest with both.

    With both, the engine fires while a gear holds its full load, so the gear's stress is a steady one. stress: the six components for each load."""
    unit = np.stack([stress[k] for k in walls.LOADS], 1)/1e4
    train, geometry = lc.custom_train()
    gears = [s.astype(float) for k, s in stress.items() if k.startswith("drive")]
    lowest = np.full((1 + len(gears), len(unit)), 6.)
    for warm, push in pressed.items():
        steady = sum(push[s]*stress["press" + s] for s in "LR")
        if "clamp_front" in stress:
            steady = steady + 4*STUD[warm]/1e4*(stress["clamp_front"] + stress["clamp_rear"])
        for name in chosen or pressures.files:
            history = walls.cycle(train, geometry, pressures[name], int(name.split("_")[1]))
            # only the points whose share of the strength could pass a sixth are worked out in full; the rest stay at 6
            swing = np.einsum("nkd,kt->ndt", unit, history[:, ::8], optimize=True)
            repeated, most = np.ptp(swing, axis=2)/2, np.abs(swing).max(2)
            for row, gear in zip(lowest, [0*steady, *gears]):
                held = steady + gear
                bound = (np.linalg.norm(np.c_[repeated, repeated[:, 3:]], axis=1)/walls.ENDURANCE
                         + 1.3*np.linalg.norm(most + np.abs(held), axis=1)/walls.ULTIMATE)
                some = np.where(bound > 1/6)[0]
                row[some] = np.minimum(row[some], walls.factor(unit[some], held[some], history))
            if loud:
                print(f"  case {warm} K warmer, {name}: lowest so far {lowest[0].min():.2f} firing, {lowest.min():.2f} with a gear's load", flush=True)
    gear = np.min([walls.factor(s[:, None], np.zeros((len(unit), 6)), np.array([[0, 1.]])) for s in gears], 0)
    return lowest[0], gear, np.minimum(lowest.min(0), gear)


def by_thread(points):
    """Which points lie in the metal round a cylinder stud's thread."""
    out = np.zeros(len(points), bool)
    for turn, middle in ((-ul.FRONT, -ul.SIZE["offset"]), (ul.REAR, ul.SIZE["offset"])):
        up = np.array([0, np.sin(turn), np.cos(turn)])
        for sx, sy in itertools.product((1, -1), repeat=2):
            q = points - (np.array([middle + sx*ul.SIZE["stud_x"], 0, 0]) + sy*ul.SIZE["stud_y"]*np.cross(up, [1, 0, 0]))
            height = q @ up
            out |= (np.linalg.norm(q - height[:, None]*up, axis=1) < 9) & (height > ul.DECK - ul.DEPTH - 6)
    return out


def landings(d):
    """The forces on the pivot and the mounts for a rear wheel force of 1 N, for every case that mounts.py assumes."""
    names = [k[:-2] for k in d if k.endswith("_u") and k.startswith(("pivot", "rear", "top"))]
    free = mounts.movements({"X": d["X"], **{n + "_u": d[n + "_u"] for n in names}})
    out = []
    for ratio, lean, one, spring in itertools.product(mounts.RATIO, mounts.LEAN, mounts.ONE_SIDE, mounts.SPRING):
        for heavy in ("L", "R") if one != .5 else ("L",):
            forward, down = ratio*np.sin(np.radians(lean)), ratio*np.cos(np.radians(lean)) - 1
            push = {f"pivot{s}{a}-": v*(one if s == heavy else 1-one) for s in "LR" for a, v in (("y", forward), ("z", down))}
            force = {**push, **mounts.reactions(free, push, spring)}
            out.append([force.get(n, 0.) for n in names])
    return names, np.array(out)


def landing(stress, names, forces, some=5000):
    """At each point: the rear wheel force, N, that it carries again and again at the target factor, and once at yield."""
    unit = np.stack([stress[n] for n in names], 1)/mounts.UNIT
    often, once = np.full(len(unit), 1e6), np.full(len(unit), 1e6)
    for force in forces:
        x, y, z, xy, yz, xz = np.einsum("nkd,k->nd", unit, force).T
        mises = np.sqrt(((x-y)**2 + (y-z)**2 + (z-x)**2)/2 + 3*(xy**2 + yz**2 + xz**2))
        once = np.minimum(once, mounts.YIELD/np.maximum(mises, 1e-9))
        worst = np.argsort(-mises)[:some]
        often[worst] = np.minimum(often[worst], walls.factor(unit[worst], np.zeros((len(worst), 6)), np.c_[force*0, force])/mounts.TARGET)
    return often, once


def split(d, folder):
    """The two files that the other scripts read."""
    def full(s):
        return s[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)
    names = [k[:-2] for k in d if k.endswith("_S")]
    mounts = [n for n in names if n.startswith(("pivot", "rear", "top"))]
    shared = {k: d[k] for k in ("X", "keep", "boreL", "boreR")}
    for file, wanted in (("unit", [n for n in names if n not in mounts and not n.startswith("drive") and not n.startswith("clamp")]), ("mounts", mounts)):
        np.savez(Path(folder)/f"{file}.npz", **shared, **{n + "_S": full(d[n + "_S"]) for n in wanted}, **{n + "_u": d[n + "_u"] for n in wanted})


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("whole")
    ask.add_argument("pressures")
    ask.add_argument("--spots", type=int, default=12)
    ask.add_argument("--split")
    ask.add_argument("--only", action="append", help="work out only this pressure curve, such as upper_8000")
    ask.add_argument("--save", help="write the factor at every point to this file")
    a = ask.parse_args()
    file = np.load(a.whole)
    d = {k: file[k] for k in file.files}
    if a.split:
        split(d, a.split)
    use = ~by_thread(d["X"][d["keep"]].astype(float))
    points = d["X"][d["keep"]][use]
    stress = {k[:-2]: d[k][use] for k in d if k.endswith("_S")}
    firing, gear, both = factors(stress, pressures_on_shells(d), np.load(a.pressures), a.only)
    often, once = landing(stress, *landings(d))
    if a.save:
        np.savez(a.save, points=points, firing=firing, chain=gear, both=both, often=often, once=once)
    bearing = (np.hypot(points[:, 1], points[:, 2]) < BEARING[0]) & (abs(points[:, 0]) > BEARING[1])
    for title, mine in (("main bearing walls, which wall_detail.py checks on a finer mesh", bearing), ("everywhere else", ~bearing)):
        mine = np.where(mine)[0]
        print(f"Lowest factors, {title}. The lowest of all, firing alone, the gears' load coming and going. Calculated, target 1.5 (assumed).")
        for j in mine[walls.separate(both[mine], points[mine], a.spots, 12.)]:
            print(f"  {both[j]:.2f}  {firing[j]:.2f}  {gear[j]:.2f}  at {points[j].round(0).astype(int).tolist()}")
    print("Rear wheel force on a landing, kN: again and again at a factor of 1.5, and once at yield. Calculated, worst of the assumed cases of mounts.py.")
    for j in walls.separate(often, points, a.spots, 12.):
        print(f"  {often[j]/1e3:.1f}  {once[j]/1e3:.1f}  at {points[j].round(0).astype(int).tolist()}")
