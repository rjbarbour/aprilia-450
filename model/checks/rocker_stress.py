"""Stress and stiffness of the exhaust rocker at full lift.

    python3 model/checks/rocker_stress.py [rocker.step]

With no file named, the 3D Builds command writes one. Needs the packages named in small_solve.py. Takes under a minute.
"""
import pathlib
import re
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths
from small_solve import Solid

ALLOWANCE = 1.15           # assumed: gas on the opening valve, inertia and friction, over the two springs' force
STRENGTH = 1100, 500       # MPa, recalled: tensile strength and reversed fatigue strength of 8620, case-hardened, before any allowance for a cast surface

text = (paths.PROJECT / "rocker.part.txt").read_text(encoding="utf-8")
pair = lambda pattern: [float(v) for v in re.search(pattern, text).groups()]
pivot = pair(r"frame pivot = place\(origin: \[0, ([\d.-]+), ([\d.-]+)\]")
pad, pad_r = pair(r"frame pad = place\(origin: \[0, ([\d.-]+), ([\d.-]+)\]"), pair(r"circle\(r: ([\d.]+), center: \[-42")[0]
tip, tip_r = pair(r"circle\(r: 5, center: \[([\d.]+), ([\d.]+)\]\)"), 5
springs = float(re.search(r"\| Force at full lift, N \| [\d.]+ \| ([\d.]+)", (paths.REPO / "tools/valvetrain/results.md").read_text(encoding="utf-8")).group(1))

step = sys.argv[1] if len(sys.argv) > 1 else paths.scratch("rocker.step")
if len(sys.argv) < 2:
    paths.cad(paths.PROJECT, "--only", "rocker.part", "--step", step)
solid = Solid(step, 205000, 0.3, size=1.6, per_turn=30, finest=0.35, half="x", fine_at=[(3, -17, 113, 8, 0.7), (3, -28, 117, 14, 0.8)])

stem = np.array([-np.sin(np.radians(16)), -np.cos(np.radians(16))])          # the way the rocker pushes the valves, in the head's own axes
c = solid.centres
# each valve holds the arm's rounded tip along its stem: take it as a reaction and hold the pivot bore, so the load comes in at the pad
near_pivot = np.abs(np.hypot(c[:, 1] - pivot[0], c[:, 2] - pivot[1]) - 6.01) < 0.05
arm = lambda point: np.array(point) - pivot
push = springs * ALLOWANCE                                                  # one valve, so also half of the pair
turn = lambda a, f: a[0] * f[1] - a[1] * f[0]
touch = arm(tip) + tip_r * stem
moment = turn(touch, -push * stem)                                          # what the valve does to the rocker about the pivot
pad_way = arm(pad) / np.linalg.norm(arm(pad)); pad_way = np.array([-pad_way[1], pad_way[0]])
if turn(arm(pad), pad_way) * moment > 0:
    pad_way = -pad_way
at_pad = -moment / turn(arm(pad), pad_way)                                  # half the cam's force, square to the arm


def spread(centre, radius, way, force):
    """A push of force along way on the rounded face about centre, over the faces that look against way."""
    r = np.hypot(c[:, 1] - centre[0], c[:, 2] - centre[1])
    facing = -(solid.units[:, 1:] @ way)
    chosen = (np.abs(r - radius) < 0.06) & (facing > 0.9)
    load = solid.pressure(np.where(chosen, 1.0, 0)).reshape(-1, 3)
    total = load[:, 1:].sum(0) @ way
    if total <= 0:
        raise SystemExit(f"no face found about {centre}")
    return (load * force / total).ravel()


force = spread(pad, pad_r, pad_way, at_pad) + spread(tip, tip_r, -stem, push)
solid.hold_faces(near_pivot & ((c[:, 1:] - pivot) @ (pad_way * at_pad - stem * push) > 4), "yz")
moved, tensor, _ = solid.solve(force)
stress = np.linalg.eigvalsh(tensor)
away = np.linalg.norm(solid.points[:, 1:] - pivot, axis=1) > 8.5              # leave out the edge of the held bore
print(f"{solid.count} nodes. Each valve {push:.0f} N; cam force on the pad {2 * at_pad:.0f} N; springs {springs:g} N each times {ALLOWANCE} (assumed)")
for value, place in solid.highest(np.where(away, stress[:, 2], -1e9), 4):
    print(f"  tension {value:.0f} MPa at {place}: factor {1 / (value / 2 / STRENGTH[1] + value / 2 / STRENGTH[0]):.2f} for a load that comes on and off, on recalled strengths")
middle = np.argmin(np.linalg.norm(solid.points - [0, pad[0], pad[1]], axis=1))
end = np.argmin(np.linalg.norm(solid.points - [16, tip[0], tip[1]], axis=1))
print(f"  pad moves {abs(moved[middle, 1:] @ pad_way):.3f} mm and the valve tip {abs(moved[end, 1:] @ stem):.3f} mm")
