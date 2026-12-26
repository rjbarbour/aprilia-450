#!/usr/bin/env python3
"""The gearbox part of one case half in first and second gear, with bearings that can only push on their seats.

    python3 tools/strength/case/gearbox_wall.py HALF.step left|right [--size 2 1.5]

A warm aluminium seat grows away from the bearing's steel ring, so the ring pushes on the loaded half of its seat and cannot pull on
the other half (issue #207). The half is cut at y = CUT, clear of the gearbox, and is held there and on the joint face. The
loads are the forces of tools/duty on that half's two gearbox bearings at FULL. Three cycles are judged: from nothing to FULL and back;
the swing of the primary gears' torque at each firing, with the other gears held at FULL; and from nothing to that swing's peak and
back, which happens only when the throttle is opened near 8,300 rpm in that gear. --size gives the element size
round the bearings, mm. Two sizes that agree give the figure to use. About two minutes and up to 11 GB for each size.

The front of the case is not there, so whole_case.py can give a lower factor in the walls near the cut and the joint.
Left out: firing, the other half's push on the joint, the clutch release's push, and the stress left by casting.
Units: mm, N, MPa.
"""
import argparse
import sys
import tempfile
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1] / "duty")]
import duty  # noqa: E402
import walls  # noqa: E402
from fem import Fem  # noqa: E402
from unit_loads import MODULUS, POISSON  # noqa: E402
from whole_case import FULL, GEARS, MAIN, OUT, SEATS  # noqa: E402

SWING = 10., 107.             # least and greatest torque between crank and clutch over a cycle at 8,300 rpm, N m at the crank: tools/strength/gears/primary.py, 1% damping (assumed)
CUT, REST = 65., 8.           # where the half is cut, and the element size away from the bearings, mm


def mesh(step, side, near, out):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ, field = gmsh.model.occ, gmsh.model.mesh.field
    half = [s for s in occ.importShapes(step) if s[0] == 3]
    pieces = [p for p in occ.intersect(half, [(3, occ.addBox(-5 if side > 0 else -145, CUT, -150, 150, 250, 400))])[0] if p[0] == 3]
    keep = max(pieces, key=lambda p: occ.getMass(*p))
    occ.remove([p for p in pieces if p != keep], True)
    occ.synchronize()
    fields = []
    for (y, z), radius, size in ((OUT, 50, 1.6*near), (OUT, 34, near), (MAIN, 36, near)):
        fields.append(field.add("Cylinder"))
        for name, value in dict(Radius=radius, VIn=size, VOut=REST, XCenter=58 if side > 0 else -47, YCenter=y, ZCenter=z, XAxis=9, YAxis=0, ZAxis=0).items():
            field.setNumber(fields[-1], name, value)
    least = field.add("Min")
    field.setNumbers(least, "FieldsList", fields)
    field.setAsBackgroundMesh(least)
    for name, value in {"MeshSizeMax": REST, "MeshSizeMin": .7, "MeshSizeFromCurvature": 16 if near > 1.7 else 18, "MeshSizeExtendFromBoundary": 0,
                        "MeshSizeFromPoints": 0, "Algorithm3D": 1, "MshFileVersion": 2.2, "Binary": 1}.items():
        gmsh.option.setNumber("Mesh." + name, value)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    gmsh.model.addPhysicalGroup(3, [keep[1]], 1)
    gmsh.write(out)
    gmsh.finalize()


def share(forces, bearings, side):
    """The force of a shaft on its bearing in this half, N in y and z."""
    here, other = bearings if side > 0 else bearings[::-1]
    return sum(force*(x - other) for force, x in forces)/(here - other)


def seat(m, name):
    y, z, radius, low, high = SEATS[name]
    c = m.centre
    faces = (abs(np.hypot(c[:, 1]-y, c[:, 2]-z) - radius) < .5) & (c[:, 0] > low) & (c[:, 0] < high) & (abs(m.normal[:, 0]) < .3)
    if m.area[faces].sum() < 1000:
        raise SystemExit(f"the seat {name} was not found: do SEATS in whole_case.py and the part agree?")
    return faces


def solve(step, side, near):
    with tempfile.TemporaryDirectory() as folder:
        mesh(step, side, near, folder + "/wall.msh")
        m = Fem(folder + "/wall.msh", MODULUS, POISSON)
    loads = {}
    for gear in GEARS:
        for primary in (FULL, *SWING):
            held = duty.shaft_forces(gear, FULL, duty.FINAL_DRIVES["chosen"][0])
            gears, (force, at) = held["main"][0]
            held["main"][0][:] = [gears, (force*primary/FULL, at)]
            total, shown = 0, []
            for shaft, name in (("out", "outL" if side > 0 else "outR"), ("main", "shL" if side > 0 else "shR")):
                force = np.r_[0, share(*held[shaft], side)]
                size = np.linalg.norm(force)
                total = total + m.bearing(seat(m, name), force/size, (0, *SEATS[name][:2]), (1, 0, 0))*size
                shown.append(f"{name} {size/1000:.1f} kN")
            loads[gear, primary] = total
            print(f"  gear {gear}, primary gears at {primary:g} N m: {', '.join(shown)}")
    x = m.X
    pins = np.where((x[:, 1] < CUT + .05) | (x[:, 0]*side < .05))[0]
    moves = m.solve(loads, np.concatenate([3*pins + i for i in range(3)]))
    skin = np.array(m.skin)
    away = (x[skin, 1] > CUT + 5) & (x[skin, 0]*side > 4)
    points = x[skin][away]
    for gear in GEARS:
        stress = np.stack([m.stress(moves[gear, primary], skin)[away].astype(float) for primary in (FULL, *SWING)], 1)
        for title, cycle in ((f"from nothing to {FULL:g} N m", [[0, 1], [0, 0], [0, 0]]), (f"at each firing, {SWING[0]:g} to {SWING[1]:g} N m at the primary gears", [[0, 0], [1, 0], [0, 1]]),
                             (f"from nothing to {SWING[1]:g} N m at the primary gears", [[0, 0], [0, 0], [0, 1]])):
            lowest = walls.factor(stress, np.zeros((len(points), 6)), np.array(cycle, float))       # a push earns no credit for closing a crack
            print(f"gear {gear}, {title}, elements of {near:g} mm, {len(x)} nodes: the lowest fatigue factors")
            for i in walls.separate(lowest, points, 8, 8.):
                print(f"  {lowest[i]:.2f}  at {points[i].round(0).astype(int).tolist()}", flush=True)


if __name__ == "__main__":
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("step")
    ask.add_argument("half", choices=["left", "right"])
    ask.add_argument("--size", type=float, nargs="+", default=[2., 1.5])
    a = ask.parse_args()
    for near in a.size:
        solve(a.step, 1 if a.half == "left" else -1, near)
