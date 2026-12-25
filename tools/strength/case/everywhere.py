#!/usr/bin/env python3
"""Lowest fatigue factor everywhere in the case halves, with the engine firing and the chain pulling, from whole_case.py.

    python3 tools/strength/case/everywhere.py WHOLE.npz PRESSURES.npz [--spots 12] [--split FOLDER]

walls.py looks only at the two main bearing walls. This script looks at every point, so that a pocket cut elsewhere is judged too.
Firing: each speed of PRESSURES.npz, shells pressed in, the case cold and 100 K warmer. Chain: from nothing to 8.3 kN and back,
the pull of issue #14. The two are joined by adding the reciprocals of their factors, as if both were worst on one plane at one
moment, which should make the result too low and not too high. The target is 1.5 (assumed).

--split writes unit.npz and mounts.npz to a folder, in the form that walls.py, joint.py and mounts.py read.
The mesh of the whole case is coarse at sharp corners, where it gives a factor that is too high. Check the places this script
lists with place_detail.py.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import walls  # noqa: E402
import loadcases as lc  # noqa: E402

CHAIN = .83                 # of the 10 kN that whole_case.py solves
BEARING = 75., 28.          # inside this radius and beyond this distance from the joint a point belongs to a main bearing wall, mm


def factors(d, pressures, chosen=None):
    """For each point: the lowest firing factor, the chain factor and the two together."""
    points = d["X"][d["keep"]]
    unit = np.stack([d[k + "_S"] for k in walls.LOADS], 1)/1e4
    opens, shell = walls.stretch(d)
    train, geometry = lc.custom_train()
    firing = np.full(len(points), 99.)
    for warm in (0, 100):
        steady = sum(walls.shell_pressure(warm, opens[s], shell)*d["press" + s + "_S"] for s in "LR")
        for name in chosen or pressures.files:
            history = walls.cycle(train, geometry, pressures[name], int(name.split("_")[1]))
            # a point with a low bound above 6 is left at 6: von Mises-like bounds on the range and on the largest value
            swing = np.einsum("nkd,kt->ndt", unit, history[:, ::8], optimize=True)
            bound = np.ptp(swing, axis=2)/2
            bound = np.linalg.norm(np.c_[bound, bound[:, 3:]], axis=1)/walls.ENDURANCE + np.linalg.norm(np.abs(swing).max(2) + np.abs(steady), axis=1)*1.3/walls.ULTIMATE
            some = np.where(bound > 1/6)[0]
            f = np.full(len(points), 6.)
            f[some] = walls.factor(unit[some], steady[some], history)
            firing = np.minimum(firing, f)
            print(f"  case {warm} K warmer, {name}: {len(some)} points worked out, lowest {f.min():.2f}", flush=True)
    chain = walls.factor(d["drive_S"][:, None]*1., np.zeros((len(points), 6)), np.array([[0, CHAIN]]))
    return points, firing, chain, 1/(1/firing + 1/chain)


def split(d, folder):
    """The two files that the other scripts read."""
    def full(s):
        return s[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)
    names = [k[:-2] for k in d if k.endswith("_S")]
    mounts = [n for n in names if n.startswith(("pivot", "rear", "top"))]
    shared = {k: d[k] for k in ("X", "keep", "boreL", "boreR")}
    for file, wanted in (("unit", [n for n in names if n not in mounts and n != "drive"]), ("mounts", mounts)):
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
    points, firing, chain, both = factors(d, np.load(a.pressures), a.only)
    if a.save:
        np.savez(a.save, points=points, firing=firing, chain=chain, both=both)
    bearing = (np.hypot(points[:, 1], points[:, 2]) < BEARING[0]) & (abs(points[:, 0]) > BEARING[1])
    for title, mine in (("main bearing walls, which wall_detail.py checks on a finer mesh", bearing), ("everywhere else", ~bearing)):
        mine = np.where(mine)[0]
        print(f"Lowest factors, {title}. Together, firing alone, chain alone. Calculated, target 1.5 (assumed).")
        for j in mine[walls.separate(both[mine], points[mine], a.spots, 12.)]:
            print(f"  {both[j]:.2f}  {firing[j]:.2f}  {chain[j]:.2f}  at {points[j].round(0).astype(int).tolist()}")
