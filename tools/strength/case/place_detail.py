#!/usr/bin/env python3
"""One place on a case half on finer meshes, under every load of whole_case.py: firing, chain and landing.

    python3 tools/strength/case/place_detail.py HALF.step WHOLE.npz PRESSURES.npz X,Y,Z [X,Y,Z ...] [--finest 2 1 0.6]

A block round the place is cut out of the half and meshed finely. Its cut faces, the joint face and any face that carries a load
move as they moved in the whole case. If the factor keeps falling as the elements get smaller, the corner is sharp and needs a
radius. Two sizes that agree give the figure to use. The engine's own weight inside the block is left out. About 20 s for each size.
"""
import argparse
import math
import sys
import tempfile
from pathlib import Path

import gmsh
import numpy as np
import pypardiso
import scipy.sparse as sp
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import everywhere  # noqa: E402
import unit_loads as ul  # noqa: E402
import walls  # noqa: E402
from fem import Fem  # noqa: E402
from whole_case import SEATS  # noqa: E402

HALF, NEAR = 17., 9.          # half the width of the block, and how far from the place results are read, mm


def mesh(step, place, finest, out):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ, field = gmsh.model.occ, gmsh.model.mesh.field
    half = occ.importShapes(step)
    box = occ.addBox(*(v - HALF for v in place), *[2*HALF]*3)
    pieces = [p for p in occ.intersect(half, [(3, box)])[0] if p[0] == 3]
    occ.synchronize()

    spot = occ.addPoint(*place)
    occ.synchronize()
    keep = min(pieces, key=lambda p: (round(occ.getDistance(0, spot, *p)[0], 1), -occ.getMass(*p)))          # the piece that holds the place
    occ.remove([(0, spot)])
    occ.synchronize()
    rest = [v for v in gmsh.model.getEntities(3) if v != keep]
    if rest:
        occ.remove(rest, True)
        occ.synchronize()
    ball = field.add("Ball")
    for name, value in dict(Radius=5, Thickness=10, VIn=finest, VOut=4.5, XCenter=place[0], YCenter=place[1], ZCenter=place[2]).items():
        field.setNumber(ball, name, value)
    field.setAsBackgroundMesh(ball)
    for name, value in {"MeshSizeMax": 4.5, "MeshSizeMin": finest, "MeshSizeFromCurvature": 14, "Algorithm3D": 1, "MshFileVersion": 2.2, "Binary": 1}.items():
        gmsh.option.setNumber("Mesh." + name, value)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    gmsh.model.addPhysicalGroup(3, [keep[1]], 1)
    gmsh.write(out)
    gmsh.finalize()


def loaded(c, normal):
    """Faces that a bearing, a stud, a bolt or the swingarm's shaft pushes on in whole_case.py."""
    across = abs(normal[:, 0]) < .3
    on = across & (abs(np.hypot(c[:, 1], c[:, 2]) - ul.SIZE["main_housing"]/2) < .3)
    for y, z, r, low, high in SEATS.values():
        on |= across & (abs(np.hypot(c[:, 1]-y, c[:, 2]-z) - r) < .3) & (c[:, 0] > low) & (c[:, 0] < high)
    for name, (y, z) in ul.MOUNT.items():
        on |= across & (np.hypot(c[:, 1]-y, c[:, 2]-z) < ul.RADIUS[name] + .3)
    for turn, middle in ((-ul.FRONT, -ul.SIZE["offset"]), (ul.REAR, ul.SIZE["offset"])):
        up = np.array([0, math.sin(turn), math.cos(turn)])
        on |= (abs(normal @ up) > .99) & (abs(c @ up - ul.DECK) < .05)          # the deck that the barrel stands on
        for sx in (1, -1):
            for sy in (1, -1):
                q = c - (np.array([middle + sx*ul.SIZE["stud_x"], 0, 0]) + sy*ul.SIZE["stud_y"]*np.cross(up, [1, 0, 0]))
                height = q @ up
                on |= (np.linalg.norm(q - height[:, None]*up, axis=1) < ul.THREAD) & (height > ul.DECK - ul.DEPTH - 2)
    return on


def solve(step, place, finest, d, tree, names):
    """Points near the place, on the surface, and the six stress components there for each unit load."""
    with tempfile.TemporaryDirectory() as folder:
        mesh(step, place, finest, folder + "/block.msh")
        part = Fem(folder + "/block.msh", 72000., .33)
    x, c = part.X, part.centre
    on = (abs(abs(c - place) - HALF) < .02).any(1) | (abs(c[:, 0]) < .01) | loaded(c, part.normal)
    held = np.unique(part.faces[on])
    away, near = tree.query(x[held], k=16)
    fit, weight = np.concatenate([np.ones(near.shape + (1,)), d["X"][near] - x[held][:, None]], 2), 1/(away + .3)
    fit = np.linalg.pinv(fit*weight[:, :, None], rcond=1e-3)[:, 0, :]*weight
    fixed = (3*held[:, None] + np.arange(3)).ravel()
    free = np.setdiff1d(np.arange(3*part.N), fixed)
    pull, upper = part.K[free][:, fixed], sp.triu(part.K[free][:, free], format="csr")
    solver = pypardiso.PyPardisoSolver(mtype=2)
    solver.factorize(upper)
    look = part.skin[np.linalg.norm(x[part.skin] - place, axis=1) < NEAR]
    look = look[(cKDTree(x[held]).query(x[look])[0] > 2.5) & ~everywhere.by_thread(x[look])]
    stress = {}
    for name in names:
        given = np.einsum("nk,nkj->nj", fit, d[name + "_u"][near].astype(float)).ravel()
        u = np.zeros(3*part.N)
        u[fixed], u[free] = given, solver.solve(upper, -(pull @ given))
        stress[name] = part.stress(u.reshape(-1, 3), look)
    solver.free_memory(everything=True)
    return x[look], stress


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("step")
    ask.add_argument("whole")
    ask.add_argument("pressures")
    ask.add_argument("place", nargs="+")
    ask.add_argument("--finest", type=float, nargs="+", default=[2., 1., .6])
    ask.add_argument("--only", action="append")
    a = ask.parse_args()
    file = np.load(a.whole)
    d = {k: file[k] for k in file.files if not k.endswith("_S")}
    d["X"] = d["X"].astype(float)
    names = [k[:-2] for k in d if k.endswith("_u")]
    tree, pressures, pressed, cases = cKDTree(d["X"]), np.load(a.pressures), everywhere.pressures_on_shells(d), None
    if any(n.startswith("pivot") for n in names):          # a file solved for firing and the gears alone has no landing loads
        cases = everywhere.landings(d)
    print("Lowest factor with firing and chain together, and rear wheel force again and again at 1.5 and once at yield. Calculated, target 1.5 (assumed).")
    for place in a.place:
        place = np.array([float(v) for v in place.split(",")])
        for finest in a.finest:
            points, stress = solve(a.step, place, finest, d, tree, names)
            _, _, both = everywhere.factors(stress, pressed, pressures, a.only, loud=False)
            j, wheel = both.argmin(), "no landing loads in this file"
            if cases:
                often, once = everywhere.landing(stress, *cases)
                k = often.argmin()
                wheel = f"{often[k]/1e3:.1f} kN and {once.min()/1e3:.1f} kN at {points[k].round(1).tolist()}"
            print(f"{place.round(0).astype(int).tolist()}, elements down to {finest:g} mm: {both[j]:.2f} at {points[j].round(1).tolist()}; {wheel}", flush=True)
