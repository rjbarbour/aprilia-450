#!/usr/bin/env python3
"""Fatigue of one main bearing wall on a finer mesh, cut out of the whole-case solve.

    python3 tools/strength/case/wall_detail.py HALF.step left|right UNIT.npz PRESSURES.npz [--at X,Y,Z ...] [--finest 0.8] [--spots 8]

The mesh of the whole case is too coarse at a sharp inside corner, and there it gives a factor that is too high. This script
cuts out the block round one wall (one case half), meshes it finely round each --at point, and moves the cut faces as they
moved in UNIT.npz, the result of unit_loads.py. The bearing bore is a cut face too. It takes about a minute.

UNIT.npz may come from a slightly different shape of the same wall, for a quick comparison. The cut faces then move as they
did for the other shape, so solve the whole case again before the result is used.
"""
import argparse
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
import walls  # noqa: E402
from fem import Fem, log  # noqa: E402

YOUNG, POISSON = 72000., .33            # A356-T6: recalled, as unit_loads.py
INNER, OUTER, BORE = 30., 66., 26.5     # the block, from the centre plane, and the hole round the bearing, mm
BLOCK = {1: (-38, 64, 2, 70), -1: (-70, 38, -20, 71)}      # y and z limits, mm
CORNERS = {1: [(37, -24, 53), (38, 47, 27), (45, 33, 12), (45, 6, 36), (49, -3, 47), (53, 5, 58), (60, 22, 21), (50, 50, 31), (37, 53, 28)],
           -1: [(-37, -8, 58), (-38, -16, 52), (-49, -19, 55), (-49, -47, 7), (-44, -41, -14), (-39, -52, 6), (-45, -30, -3), (-37, 12, 59)]}


def mesh(step, side, places, finest, out):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    y0, y1, z0, z1 = BLOCK[side]
    half = occ.importShapes(step)
    box = occ.addBox(min(side*INNER, side*OUTER), y0, z0, OUTER - INNER, y1 - y0, z1 - z0)
    block, _ = occ.cut([(3, box)], [(3, occ.addCylinder(-80, 0, 0, 160, 0, 0, BORE))])
    pieces = [p for p in occ.intersect(half, block)[0] if p[0] == 3]
    keep = max(pieces, key=lambda p: occ.getMass(*p))
    occ.synchronize()
    rest = [v for v in gmsh.model.getEntities(3) if v != keep]
    if rest:
        occ.remove(rest, True)
        occ.synchronize()
    for name, value in (("MeshSizeMax", 7), ("MeshSizeMin", finest), ("MeshSizeFromCurvature", 12), ("Algorithm", 6), ("Algorithm3D", 1)):
        gmsh.option.setNumber("Mesh." + name, value)
    field, balls = gmsh.model.mesh.field, []
    for place in places:
        balls.append(field.add("Ball"))
        for name, value in dict(Radius=5, Thickness=14, VIn=max(finest, 1.), VOut=7, XCenter=place[0], YCenter=place[1], ZCenter=place[2]).items():
            field.setNumber(balls[-1], name, value)
    smallest = field.add("Min")
    field.setNumbers(smallest, "FieldsList", balls)
    field.setAsBackgroundMesh(smallest)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    gmsh.model.addPhysicalGroup(3, [keep[1]], 1)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    gmsh.option.setNumber("Mesh.Binary", 1)
    gmsh.write(out)
    gmsh.finalize()


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("step")
    ask.add_argument("half", choices=("left", "right"))
    ask.add_argument("unit")
    ask.add_argument("pressures")
    ask.add_argument("--at", action="append", help="a place to mesh finely, mm; the known weak places if none is given")
    ask.add_argument("--finest", type=float, default=.8)
    ask.add_argument("--spots", type=int, default=8)
    a = ask.parse_args()
    side = 1 if a.half == "left" else -1
    places = [tuple(map(float, p.split(","))) for p in a.at] if a.at else CORNERS[side]
    with tempfile.TemporaryDirectory() as folder:
        mesh(a.step, side, places, a.finest, folder + "/block.msh")
        part = Fem(folder + "/block.msh", YOUNG, POISSON)
    x, c = part.X, part.centre
    y0, y1, z0, z1 = BLOCK[side]
    on = [abs(c[:, 0] - side*INNER) < .02, abs(c[:, 0] - side*OUTER) < .02, abs(c[:, 1] - y0) < .02, abs(c[:, 1] - y1) < .02,
          abs(c[:, 2] - z0) < .02, abs(c[:, 2] - z1) < .02,
          (abs(np.hypot(c[:, 1], c[:, 2]) - BORE) < .1) & (abs(part.normal[:, 0]) < .05)]
    held = np.unique(part.faces[np.any(on, 0)])

    # The movement of each point on a cut face: a weighted straight-line fit through the 16 nearest points of the whole case
    d = np.load(a.unit)
    whole = d["X"].astype(float)
    mine = np.where(whole[:, 0]*side > 25)[0]
    away, near = cKDTree(whole[mine]).query(x[held], k=16)
    near = mine[near]
    fit = np.concatenate([np.ones(near.shape + (1,)), whole[near] - x[held][:, None]], 2)
    weight = 1/(away + .3)
    fit = np.linalg.pinv(fit*weight[:, :, None], rcond=1e-3)[:, 0, :] * weight
    del whole

    fixed = (3*held[:, None] + np.arange(3)).ravel()
    free = np.setdiff1d(np.arange(3*part.N), fixed)
    pull = part.K[free][:, fixed]
    upper = sp.triu(part.K[free][:, free], format="csr")
    part.K = None
    solver = pypardiso.PyPardisoSolver(mtype=2)
    solver.factorize(upper)
    log(f"{part.N:,} points in the block")

    radius = np.hypot(x[part.skin, 1], x[part.skin, 2])
    out = x[part.skin, 0]*side
    look = part.skin[(radius > 30) & (radius < 62) & (out > 34) & (out < 65.6)]
    look = look[cKDTree(x[held]).query(x[look])[0] > 4]     # stress close to a cut face is not good enough
    stress = {}
    for name in walls.LOADS + ["pressL", "pressR"]:
        moved = np.einsum("nk,nkj->nj", fit, d[name + "_u"][near].astype(float)).ravel()
        u = np.zeros(3*part.N)
        u[fixed], u[free] = moved, solver.solve(upper, -(pull @ moved))
        stress[name] = part.stress(u.reshape(-1, 3), look)
    unit = np.stack([stress[k] for k in walls.LOADS], 1) / 1e4

    pressures = np.load(a.pressures)
    train, geometry = walls.lc.custom_train()
    opens, shell = walls.stretch(d)
    print(f"{a.half} bearing wall, mesh down to {a.finest} mm. Lowest Goodman factor at separate places, target 1.5 (assumed). Calculated.")
    for warm in (0, 100):
        pressed = {s: walls.shell_pressure(warm, opens[s], shell) for s in "LR"}
        steady = sum(pressed[s]*stress["press" + s] for s in "LR")
        rough = np.abs(unit).max((1, 2))*25e3/walls.ENDURANCE + np.abs(steady).max(1)/walls.ULTIMATE
        some = np.argsort(-rough)[:12000]
        for name in pressures.files:
            f = walls.factor(unit[some], steady[some], walls.cycle(train, geometry, pressures[name], int(name.split("_")[1])))
            chosen = walls.separate(f, x[look][some], a.spots)
            print(f"  case {warm} K warmer, {name.replace('_', ', ')} rpm: " +
                  "; ".join(f"{f[j]:.2f} at {x[look][some][j].round(0).astype(int).tolist()}" for j in chosen), flush=True)
