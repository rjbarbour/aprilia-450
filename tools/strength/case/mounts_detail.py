#!/usr/bin/env python3
"""The weakest place of mounts.py, the inside corner beside the left lower rear mount, on finer meshes.

    python3 tools/strength/case/mounts_detail.py LEFT.step UNIT.npz

UNIT.npz comes from unit_loads.py --mounts. A block round the corner is cut out of the left half and meshed more finely, and its
cut faces move as they moved in the whole case, under the worst of the load cases that mounts.py tries. The bolt hole is a cut
face too. If the force keeps falling as the elements get smaller, the corner is sharp and needs a radius. About a minute.
"""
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
import mounts  # noqa: E402
import walls  # noqa: E402
from fem import Fem  # noqa: E402

BLOCK, ROUND = ((4, 56), (168, 212), (-98, -45)), 9.5      # x, y and z limits, and the hole round the bolt, mm
CORNER = (30, 195, -65)
RATIO, HEAVY, SPRING = 3.5, .75, 300e3                     # the worst case in mounts.py, with the shock upright


def mesh(step, finest, out):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ, field = gmsh.model.occ, gmsh.model.mesh.field
    half = occ.importShapes(step)
    box = occ.addBox(*(low for low, _ in BLOCK), *(high-low for low, high in BLOCK))
    block, _ = occ.cut([(3, box)], [(3, occ.addCylinder(-5, *mounts.MOUNT["rear"], 80, 0, 0, ROUND))])
    keep = max((p for p in occ.intersect(half, block)[0] if p[0] == 3), key=lambda p: occ.getMass(*p))
    occ.synchronize()
    rest = [v for v in gmsh.model.getEntities(3) if v != keep]
    if rest:
        occ.remove(rest, True)
        occ.synchronize()
    ball = field.add("Ball")
    for name, value in dict(Radius=6, Thickness=10, VIn=finest, VOut=5, XCenter=CORNER[0], YCenter=CORNER[1], ZCenter=CORNER[2]).items():
        field.setNumber(ball, name, value)
    field.setAsBackgroundMesh(ball)
    for name, value in {"MeshSizeMax": 5, "MeshSizeMin": finest, "MeshSizeFromCurvature": 14, "Algorithm3D": 1, "MshFileVersion": 2.2, "Binary": 1}.items():
        gmsh.option.setNumber("Mesh." + name, value)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    gmsh.model.addPhysicalGroup(3, [keep[1]], 1)
    gmsh.write(out)
    gmsh.finalize()


if __name__ == "__main__":
    step, unit = sys.argv[1:3]
    file = np.load(unit)
    raw = {k: file[k] for k in file.files if not k.endswith("_S")}
    names = [k[:-2] for k in raw if k.endswith("_u")]
    push = {"pivotLy-": 0., "pivotRy-": 0., "pivotLz-": HEAVY*(RATIO-1), "pivotRz-": (1-HEAVY)*(RATIO-1)}
    force = {**push, **mounts.reactions({"C": mounts.movements(raw, names), "index": {n: i for i, n in enumerate(names)}}, push, SPRING)}
    whole = raw["X"].astype(float)
    moved = sum(force.get(n, 0.)*raw[n + "_u"].astype(float) for n in names)*1000/mounts.UNIT      # for 1 kN at the wheel
    for finest in (2., 1., .6):
        with tempfile.TemporaryDirectory() as folder:
            mesh(step, finest, folder + "/block.msh")
            part = Fem(folder + "/block.msh", 72000., .33)
        x, c = part.X, part.centre
        on = [abs(c[:, i]-v) < .02 for i, limits in enumerate(BLOCK) for v in limits]
        y, z = mounts.MOUNT["rear"]
        on.append((abs(np.hypot(c[:, 1]-y, c[:, 2]-z) - ROUND) < .1) & (abs(part.normal[:, 0]) < .05))
        held = np.unique(part.faces[np.any(on, 0)])
        away, near = cKDTree(whole).query(x[held], k=16)
        fit, weight = np.concatenate([np.ones(near.shape + (1,)), whole[near] - x[held][:, None]], 2), 1/(away + .3)
        fit = np.linalg.pinv(fit*weight[:, :, None], rcond=1e-3)[:, 0, :]*weight
        given = np.einsum("nk,nkj->nj", fit, moved[near]).ravel()
        fixed = (3*held[:, None] + np.arange(3)).ravel()
        free = np.setdiff1d(np.arange(3*part.N), fixed)
        upper = sp.triu(part.K[free][:, free], format="csr")
        solver = pypardiso.PyPardisoSolver(mtype=2)
        solver.factorize(upper)
        u = np.zeros(3*part.N)
        u[fixed], u[free] = given, solver.solve(upper, -(part.K[free][:, fixed] @ given))
        look = part.skin[cKDTree(x[held]).query(x[part.skin])[0] > 4]
        s = part.stress(u.reshape(-1, 3), look)
        f = walls.factor(s[:, None], np.zeros_like(s), np.array([[0, 1.]]))
        m = np.sqrt(((s[:, 0]-s[:, 1])**2 + (s[:, 1]-s[:, 2])**2 + (s[:, 2]-s[:, 0])**2)/2 + 3*(s[:, 3:]**2).sum(1))
        print(f"elements down to {finest:g} mm: rear wheel force {f.min()/mounts.TARGET:.1f} kN repeated at a factor of 1.5, "
              f"{mounts.YIELD/m.max():.1f} kN once at yield; at {x[look][f.argmin()].round(1).tolist()}", flush=True)
