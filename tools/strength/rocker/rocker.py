"""The exhaust rocker turning loosely on its pin: the stress in its metal, and the factor on fatigue (issue #248).

    python3 tools/strength/rocker/rocker.py ROCKER.step [--finest 0.9] [--clearance 0.01] [--pin beam|rigid|held]

One half of the rocker is solved, because it is the same on both sides. The roller pushes up at one end and the valve at
the other, and the bore bears on the pin only where the two touch: the nodes that touch are found by trial. The pin
sticks out of the cam cap and bends as a beam. `rigid` keeps it straight. `held` fixes the whole bore, as the build
tool's stress test does, to show how much that hides. Under two minutes and about 6 GB at the default mesh.

The factor is the allowed stress over the highest tension at a place. The allowance is that of decision D-41: a yield
strength of 650 MPa times 0.33 for a load that comes and goes, both assumed.
"""
import argparse
import math
import os
import pathlib
import re
import sys

import gmsh
import numpy as np
import pypardiso
import scipy.sparse as sp

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "tools/strength"), str(ROOT / "model/generators")]
import camgeom
from fem import Fem

FORCE = 1400.0              # N at the roller: 1,367 N calculated in tools/valvetrain, rounded up as in decision D-41
ALLOWED = 650 * 0.33        # MPa
MODULUS, POISSON = 205000.0, 0.29
STIFF = 2e6                 # N/mm for each mm2 that touches, high enough not to matter


def number(part, pattern):
    return float(re.search(pattern, camgeom.read(part)).group(1))


def mesh(step, out, finest, centre):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", os.cpu_count())     # gmsh sets this for the solver too
    shape = gmsh.model.occ.importShapes(step)
    gmsh.model.occ.intersect(shape, [(3, gmsh.model.occ.addBox(0, -100, 0, 100, 200, 200))])
    gmsh.model.occ.synchronize()
    ball = gmsh.model.mesh.field.add("Ball")
    for name, value in dict(XCenter=14, YCenter=centre[0], ZCenter=centre[1], Radius=24, VIn=finest, VOut=2.5, Thickness=10).items():
        gmsh.model.mesh.field.setNumber(ball, name, value)
    gmsh.model.mesh.field.setAsBackgroundMesh(ball)
    for name, value in dict(MeshSizeMax=2.5, MeshSizeMin=finest / 2, MeshSizeFromCurvature=24, MeshSizeExtendFromBoundary=0,
                            ElementOrder=2, Algorithm3D=10, MshFileVersion=2.2, Binary=1).items():
        gmsh.option.setNumber("Mesh." + name, value)
    gmsh.model.mesh.generate(3)
    gmsh.write(out)
    gmsh.finalize()


def beam(ends, d, straight, count=24):
    """Stiffness of the pin from its inner end to the cap that holds it: movement and slope in y, then in z, at each station."""
    at = np.linspace(*ends, count)
    long, inertia = at[1] - at[0], math.pi * d ** 4 / 64
    shear = 12 * MODULUS * inertia / (MODULUS / 2 / (1 + POISSON) * 0.9 * math.pi * d * d / 4 * long ** 2)
    a, b, c = 6 * long, (4 + shear) * long ** 2, (2 - shear) * long ** 2
    piece = MODULUS * inertia / long ** 3 / (1 + shear) * np.array([[12, a, -12, a], [a, b, -a, c], [-12, -a, 12, -a], [a, c, -a, b]])
    k = np.zeros((4 * count, 4 * count))
    for way in range(2):
        for i in range(count - 1):
            here = 2 * way * count + 2 * i + np.arange(4)
            k[np.ix_(here, here)] += piece
        fixed = 2 * way * count + 2 * count - np.arange(1, 3)
        k[fixed, fixed] += 1e12
    return at, k + (1e10 * np.eye(4 * count) if straight else 0)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("step")
    ask.add_argument("--finest", type=float, default=0.9)
    ask.add_argument("--clearance", type=float, default=0.01, help="between the pin and the bore, on the radius, mm")
    ask.add_argument("--pin", choices=("beam", "rigid", "held"), default="beam")
    ask = ask.parse_args()

    geom, head = camgeom.rocker_geom(), camgeom.head_geom()
    pivot, roller = geom["pivot"], geom["pad"]
    tip = np.array([float(x) for x in re.search(r"circle\(r: 5, center: \[([\d.]+), ([\d.]+)\]\)", camgeom.read("rocker")).groups()])
    bore = number("rocker", r"pin_bore = .*d: ([\d.]+)\)") / 2
    hole = number("rocker", r"roller_bore = .*d: ([\d.]+)\)") / 2
    middle, length = number("rocker_pin", r"yz\(side \* ([\d.]+)\)"), number("rocker_pin", r"extrude\(plan, ([\d.]+), both: true\)")
    cap = number("cam_cap", r"yz\(side \* ([\d.]+)\)") - number("cam_cap", r"cap = extrude\(plan, ([\d.]+), both: true\)") / 2
    pin_d = number("rocker_pin", r"pin = circle\(d: ([\d.]+)")

    mesh(ask.step, ask.step + ".msh", ask.finest, pivot)
    f = Fem(ask.step + ".msh", MODULUS, POISSON)
    x, c = f.X, f.centre

    def round_face(centre, r):
        return np.abs(np.hypot(c[:, 1] - centre[0], c[:, 2] - centre[1]) - r) < 0.12

    def turning(force):
        return np.cross(x - [0, *pivot], force).sum(0)[0]

    push = f.bearing(round_face(roller, hole), (0, 0, 1), (0, *roller), (1, 0, 0))
    push *= FORCE / 2 / push[:, 2].sum()
    stem = np.array([0, head["su"], head["cu"]])          # along the exhaust valve; its spring pushes the rocker this way
    under = (c[:, 1:] - tip) / np.maximum(np.linalg.norm(c[:, 1:] - tip, axis=1), 1e-9)[:, None] @ stem[1:] < -0.93
    valve = f.surface(round_face(tip, 5) & under, lambda p: np.tile(stem, (len(p), 1)))
    valve *= -turning(push) / turning(valve)
    load = push + valve

    # the bore's nodes, the area that each stands for, and the way out from the pin's axis
    faces = f.faces[round_face(pivot, bore)]
    area = np.zeros(f.N)
    for k in range(3, 6):
        area += np.bincount(faces[:, k], f.area[round_face(pivot, bore)] / 3, f.N)
    nodes = np.where(area > 0)[0]
    area = area[nodes]
    out = x[nodes, 1:] - pivot
    out /= np.linalg.norm(out, axis=1)[:, None]

    at, pin = beam((middle - length / 2, cap), pin_d, ask.pin == "rigid")
    size, n = 3 * f.N, len(at)
    place = np.clip((x[nodes, 0] - at[0]) / (at[1] - at[0]), 0, n - 1.0001)
    i, part, row = place.astype(int), place % 1, np.arange(len(nodes))
    apart = sp.csr_matrix((np.r_[out[:, 0], out[:, 1], -out[:, 0] * (1 - part), -out[:, 0] * part, -out[:, 1] * (1 - part), -out[:, 1] * part],
                           (np.tile(row, 6), np.r_[3 * nodes + 1, 3 * nodes + 2, size + 2 * i, size + 2 * i + 2, size + 2 * n + 2 * i, size + 2 * n + 2 * i + 2])),
                          (len(nodes), size + 4 * n))
    held = np.zeros((f.N, 3))
    held[:, 1:] = 1e-4                                     # next to nothing: stops the rocker drifting before it touches the pin
    held[x[:, 0] < 1e-4, 0] = 1e9                          # the middle plane, where the other half begins
    if ask.pin == "held":
        held[nodes] = 1e7
    k = sp.block_diag((f.K, sp.csr_matrix(pin)), format="csr") + sp.diags(np.r_[held.ravel(), np.zeros(4 * n)])
    right = np.r_[load.ravel(), np.zeros(4 * n)]
    touch = out[:, 1] < -0.2 if ask.pin != "held" else np.zeros(len(nodes), bool)
    for tries in range(30):
        w = STIFF * area * touch
        solver = pypardiso.PyPardisoSolver(mtype=2)
        u = solver.solve(sp.triu(k + apart.T @ sp.diags(w) @ apart, format="csr"), right - apart.T @ (w * ask.clearance))
        solver.free_memory(everything=True)
        closed = apart @ u + ask.clearance
        now = closed < 0 if ask.pin != "held" else touch
        changed, touch = int((now != touch).sum()), now
        if changed <= 2:
            break
    else:
        raise SystemExit("the contact with the pin did not settle")

    moved = u[:size].reshape(-1, 3)
    s = f.stress(moved, f.skin)[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)
    tension, p = np.linalg.eigvalsh(s)[:, 2], x[f.skin]
    # the two places where the loads go in are left out: the stress there depends on how the load is spread
    seen = (np.hypot(*(p[:, 1:] - roller).T) > hole + 1) & (np.hypot(*(p[:, 1:] - tip).T) > 6)
    centre = x[f.T[:, :4]].mean(1)
    density = number("rocker", r"density: ([\d.]+) g/mm3")
    mass = 2 * density * f.W.sum(1)
    how = {"beam": "the pin bends", "rigid": "the pin is rigid", "held": "the whole bore is held still"}[ask.pin]
    print(f"Exhaust rocker, {FORCE:.0f} N at the roller, {2 * np.linalg.norm(valve.sum(0)):.0f} N at the two valves. {how[0].upper()}{how[1:]}; "
          f"elements {ask.finest:g} mm round the pin" + ("" if ask.pin == "held" else f"; clearance {ask.clearance:g} mm on the radius"))
    print(f"  mass {mass.sum():.0f} g, inertia about the pin {(mass * ((centre[:, 1:] - pivot) ** 2).sum(1)).sum() / 1000:.0f} kg mm2, "
          f"greatest movement {np.linalg.norm(moved, axis=1).max():.3f} mm")
    if ask.pin != "held":
        print(f"  force on each pin {np.linalg.norm((w * closed) @ out):.0f} N")
    chosen = []
    for j in np.argsort(-np.where(seen, tension, -1)):
        if all(np.linalg.norm(p[j] - p[q]) > 4 for q in chosen):
            chosen.append(j)
        if len(chosen) == 6:
            break
    for j in chosen:
        inside = "  in the bore" if abs(np.hypot(*(p[j, 1:] - pivot)) - bore) < 0.1 else ""
        print(f"  tension {tension[j]:4.0f} MPa, factor {ALLOWED / tension[j]:.2f}, at x {p[j, 0]:.1f}, y {p[j, 1]:.1f}, z {p[j, 2]:.1f}{inside}")


if __name__ == "__main__":
    main()
