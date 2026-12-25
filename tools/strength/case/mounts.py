#!/usr/bin/env python3
"""The rear wheel force that the case can carry at the swingarm pivot and at the frame mounts, on a landing.

    python3 tools/strength/case/mounts.py UNIT.npz

UNIT.npz comes from unit_loads.py --mounts. No measured landing load was found for this kind of motorcycle, so the result is
the rear wheel force at which each place reaches its limit, and not a factor at one chosen force.

How a wheel force reaches the case (all assumed). The shock pushes the swingarm down with RATIO times the wheel's force, and
leans up to LEAN degrees from the vertical. The pivot shaft takes the difference. The frame's side plates hold the same shaft
and take part of the force, but here the case takes all of it, which should overstate the stress. The case passes it to the
frame at the lower rear mount and the upper mounts, which are springs. ONE_SIDE is the share of a crooked landing on one half.

Fatigue: the load goes from nothing to its full value each time, at a factor of 1.5 (assumed). Once: von Mises stress at the
yield strength. The mesh is coarse at the mounts, so mounts_detail.py checks the weakest place on finer ones. The halves are one
solid body, no bolt is tightened, and the engine's own weight and the chain's pull are left out.
"""
import itertools
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import walls  # noqa: E402
from unit_loads import MOUNT, RADIUS  # noqa: E402

YIELD, TARGET = 165., 1.5                      # A356-T6, MPa: recalled; the factor: assumed
RATIO, LEAN = (2.5, 3., 3.5), (0, 20)          # shock force over wheel force; degrees, pushing the pivot forward
SPRING = (50e3, 300e3)                         # frame at each mount of each half, N/mm
ONE_SIDE = (.5, .75)
UNIT = 1e4                                     # N, the unit loads


def direction(name):
    v = np.array({"y": [1., 0], "z": [0., 1]}[name.rstrip("+-")[-1]])
    return -v if name.endswith("-") else v


def place(name):
    return np.array(MOUNT[next(k for k in MOUNT if name.startswith(k))])


def balance(name, x):
    """A unit load's share in the two forces and three moments that must balance. x is how far its hole is from the centre plane."""
    (fy, fz), (y, z) = direction(name), place(name)
    return [fy, fz, y*fz - z*fy, -x*fz, x*fy]


def reactions(d, push, spring):
    """The force at each frame mount of each half, that holds the case still against the push with the least energy."""
    ends = [n for n in d["names"] if not n.startswith("pivot")]
    at = {n: i for i, n in enumerate(d["names"])}
    C, B = d["C"], d["balance"]
    held, pushed, force = [at[n] for n in ends], [at[n] for n in push], np.array(list(push.values()))
    soft, sums = C[np.ix_(held, held)] + np.eye(len(ends))/spring, B[held].T
    whole = np.block([[soft, sums.T], [sums, np.zeros((5, 5))]])
    r = np.linalg.solve(whole, np.r_[-C[np.ix_(held, pushed)] @ force, -B[pushed].T @ force])
    return dict(zip(ends, r))


def movements(raw):
    """For each unit load: the mean movement of every hole along every load's direction, mm for 1 N, and its share in the balance."""
    names = [k[:-2] for k in raw if k.endswith("_u")]
    C, B, x, across = np.empty((len(names), len(names))), [], raw["X"][:, 0], raw["X"][:, 1:]
    for i, a in enumerate(names):
        kind = next(k for k in MOUNT if a.startswith(k))
        at = (abs(np.hypot(*(across - place(a)).T) - RADIUS[kind]) < .05) & ((x > 0) == (a[len(kind)] == "L"))
        B.append(balance(a, x[at].mean()))
        for j, b in enumerate(names):
            C[i, j] = (raw[b + "_u"][at][:, 1:] @ direction(a)).mean()/UNIT
    return {"names": names, "C": C, "balance": np.array(B)}


def landings(d):
    """Each assumed landing: a description, the force of every load of UNIT.npz for 1 N at the wheel, and the forces at the mounts."""
    for ratio, lean, one, spring in itertools.product(RATIO, LEAN, ONE_SIDE, SPRING):
        for heavy in ("L", "R") if one != .5 else ("L",):
            forward, down = ratio*np.sin(np.radians(lean)), ratio*np.cos(np.radians(lean)) - 1       # for 1 N at the wheel
            push = {}
            for s in "LR":
                share = one if s == heavy else 1-one
                push[f"pivot{s}y-"], push[f"pivot{s}z-"] = share*forward, share*down
            held = reactions(d, push, spring)
            what = f"shock {ratio:g} times, lean {lean}, heavier side {one:.0%} {heavy if one != .5 else ''}, frame {spring/1e3:.0f} kN/mm"
            yield what, np.array([{**push, **held}.get(n, 0.) for n in d["names"]]), held


def main(path):
    file = np.load(path)
    raw = {k: file[k] for k in file.files}
    points = raw["X"][raw["keep"]]
    d = movements(raw)
    names, C = d["names"], d["C"]
    # Each column holds a free movement of the whole case, which the balance of forces cancels. For loads that balance, C is symmetric
    free = np.linalg.svd(d["balance"].T)[2][5:]
    c = free @ C @ free.T
    print("two loads that should move each other equally differ by up to %.1f%% of the largest movement" % (100*abs(c - c.T).max()/abs(c).max()))
    unit = np.stack([walls.six(raw[n + "_S"]) for n in names], 1)/UNIT
    region = np.argmin([np.hypot(points[:, 1]-y, points[:, 2]-z) for y, z in MOUNT.values()], axis=0)
    lowest, wrong = {}, 9.
    for what, force, held in landings(d):
        stress = np.einsum("nkd,k->nd", unit, force)
        x, y, z, xy, yz, xz = stress.T
        mises = np.sqrt(((x-y)**2 + (y-z)**2 + (z-x)**2)/2 + 3*(xy**2 + yz**2 + xz**2))
        some = np.argsort(-mises)[:4000]
        f = np.full(len(points), 1e9)
        f[some] = walls.factor(unit[some], np.zeros((len(some), 6)), np.c_[force*0, force])
        rear, top = (max(np.hypot(*(v for n, v in held.items() if n.startswith(k + h))) for h in "LR") for k in ("rear", "top"))
        wrong = min(wrong, min(v for n, v in held.items() if n.endswith("+")))
        for k, name in enumerate(MOUNT):
            for side, sign in (("left", 1), ("right", -1)):
                mine = np.where((region == k) & (points[:, 0]*sign > 0))[0]
                a, b = mine[np.argmin(f[mine])], mine[np.argmax(mises[mine])]
                here = (f[a]/TARGET/1e3, YIELD/mises[b]/1e3)
                for n, (value, j) in enumerate(((here[0], a), (here[1], b))):
                    if (name, side, n) not in lowest or value < lowest[name, side, n][0]:
                        lowest[name, side, n] = (value, points[j].round(0).astype(int).tolist(), what, rear, top)
    print("Rear wheel force at which each place reaches its limit, kN, worst of the assumed cases. Calculated.")
    for (name, side, n), (value, at, what, rear, top) in sorted(lowest.items(), key=lambda t: (t[0][2], t[0][0], t[0][1])):
        print(f"  {'once, at yield' if n else 'repeated, factor 1.5'}: {name} {side} {value:.1f} at {at}; {what}; the fuller half carries {rear:.2f} at the rear mount and {top:.2f} at the upper mount, times the wheel force")
    print(f"  smallest push on a lower rear mount {wrong:.2f} times the wheel force; below zero, it would be on the hole's other side")


if __name__ == "__main__":
    main(sys.argv[1])
