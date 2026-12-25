#!/usr/bin/env python3
"""How the head, gasket, barrel, case and studs of one cylinder share the clamp, cold and hot, and with the gas pushing.

    python3 tools/strength/stud/joint.py HEAD.step BARREL.step OUT.npz [--size 7]

HEAD.step is head.part and BARREL.step is barrel.part, each in its own axes. Needs gmsh, numpy, scipy and pypardiso; about
3 minutes and 6 GB. Then run clamp.py on OUT.npz, which adds the studs and the gasket and prints the forces.

This script solves the head, and the barrel on a plain block of case metal, for one unit of each load: a push on each patch of
the gasket, a pull at each stud, the gas, and the heat. It saves how far each patch and each stud's ends move.
What is left out: the case's real shape, which is stiffer or softer than the block; friction in the gasket; the gas on the
barrel's wall. The barrel's temperature is assumed to fall in a straight line from the head's face to 100 C at the case.
"""
import argparse
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
import pypardiso
import scipy.sparse as sparse
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "head"), str(HERE.parents[2] / "model/checks")]
from sizes import SIZE, parameter  # noqa: E402
from small_solve import EDGES, Solid  # noqa: E402
import stress as head_stress  # noqa: E402

EXPANSION = 21.5e-6                            # for each K, cast aluminium: recalled
BLOCK = 45.                                    # mm, depth of the block of case metal under the barrel: a stand-in for the case
RING = SIZE["bore"]/2 + .5, SIZE["bore"]/2 + 6.5   # mm: the strip of gasket on the barrel's bore wall, where the bead lies
SECTORS, REST = 24, 36                         # patches round the bore, and over the rest of the gasket
STUDS = [(x, y) for x in (SIZE["stud_x"], -SIZE["stud_x"]) for y in (SIZE["stud_y"], -SIZE["stud_y"])]
SEATS = [parameter("head", "ex_nut_seat" if y > 0 else "in_nut_seat") for _, y in STUDS]


def lower_step(barrel, out):
    """The barrel joined to a plain block of case metal that has the four stud holes, as a STEP file."""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    shape = [v for v in occ.importShapes(str(barrel)) if v[0] == 3]
    occ.synchronize()
    top = gmsh.model.getBoundingBox(*shape[0])[5]
    block = [(3, occ.addBox(-75, -85, -BLOCK, 160, 155, BLOCK))]
    holes = [(3, occ.addCylinder(0, 0, -BLOCK-1, 0, 0, BLOCK+2, 44.5)), (3, occ.addBox(64, -80, -BLOCK-1, 17, 66, BLOCK+2))]
    holes += [(3, occ.addCylinder(x, y, -SIZE["stud_depth"], 0, 0, SIZE["stud_depth"]+1, SIZE["stud_end_d"]/2)) for x, y in STUDS]
    block, _ = occ.cut(block, holes)
    occ.fuse(shape, block)
    occ.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1, "the barrel and the block did not join"
    gmsh.write(str(out))
    gmsh.finalize()
    return top


def heat_load(s, t):
    """Nodal forces that stand for free expansion from 20 C."""
    beta = s.elastic[0, :3].sum()*EXPANSION
    force = np.zeros(3*s.count)
    for at in head_stress.GAUSS:
        b = s._strain(at)
        np.add.at(force, s.dof, (b[:, 0]+b[:, 1]+b[:, 2])*(beta*(t[s.tets] @ head_stress.shape(at) - 20)*s.volume/4)[:, None])
    return force


def along(s, weight):
    """A unit force along +z spread over the outer faces in proportion to weight."""
    force = np.zeros(3*s.count)
    for j in range(3, 6):
        np.add.at(force, 3*s.faces[:, j]+2, weight/weight.sum()/3)
    return force


def solve(s, loads):
    free = ~s.held
    matrix = sparse.triu(s._assemble()[free][:, free], format="csr")
    matrix.sort_indices()
    solver = pypardiso.PyPardisoSolver(mtype=2)
    solver.factorize(matrix)
    moved = np.zeros((3*s.count, len(loads)))
    moved[free] = solver.solve(matrix, np.asfortranarray(np.array(loads)[:, free].T))
    solver.free_memory(everything=True)
    return moved


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("head")
    ask.add_argument("barrel")
    ask.add_argument("out", type=Path)
    ask.add_argument("--size", type=float, default=7.)
    a = ask.parse_args()
    top = lower_step(a.barrel, a.out.with_suffix(".step"))
    gas = json.loads((HERE.parent/"head/gas.json").read_text())
    head = head_stress.Head(a.head, np.load(HERE.parent/"head/wall_film.npz"), a.size)
    upper = head.solid
    warm = {}
    for k in ("full", "cruise"):
        warm[k], said = head.temperature((gas[k]["film_W_m2K"], gas[k]["gas_K"]), head_stress.PORT[k], (head_stress.PUMP[k]/head_stress.PUMP["full"])**.8)
        head_stress.log(k, said)
    lower = Solid(a.out.with_suffix(".step"), head_stress.MODULUS, head_stress.POISSON, size=a.size, per_turn=8, finest=1.5)
    lower.soften_flat()
    head_stress.log("nodes in the barrel and block", lower.count)

    # patches of the gasket: where both the barrel's top and the head's face are metal
    def facing(s, z):
        return abs(s.centres[:, 2]-z) < .02
    low, high = facing(lower, top), facing(upper, 0)
    area_low, area_high = (np.linalg.norm(s.normals, axis=1) for s in (lower, upper))
    r = np.hypot(*lower.centres[:, :2].T)
    inside = (abs(lower.centres[:, 0]) < SIZE["stud_x"]+9.5) & (abs(lower.centres[:, 1]) < SIZE["stud_y"]+9.5) | (lower.centres[:, 0] > SIZE["stud_x"])
    ring = low & (r < RING[1]+.01)
    rest = low & ~ring & inside
    np.random.seed(1)
    middle, which = kmeans2(lower.centres[rest, :2], REST, minit="++", seed=1)
    patch_low = np.full(len(low), -1)
    patch_low[rest] = SECTORS + which

    def sector(c):
        return (np.degrees(np.arctan2(c[:, 1], c[:, 0])) % 360 // (360/SECTORS)).astype(int)
    patch_low[ring] = sector(lower.centres[ring])
    patch_high = np.full(len(high), -1)
    rh = np.hypot(*upper.centres[:, :2].T)
    m = high & (rh > RING[0]) & (rh < RING[1])
    patch_high[m] = sector(upper.centres[m])
    far, near = cKDTree(lower.centres[rest, :2]).query(upper.centres[:, :2])
    m = high & (rh >= RING[1]) & (far < 2.5)
    patch_high[m] = SECTORS + which[near[m]]
    count = SECTORS + REST
    size = np.array([[(area*(p == k)).sum() for k in range(count)] for area, p in ((area_low, patch_low), (area_high, patch_high))])
    keep = [k for k in range(count) if size.min(0)[k] > 5]
    assert len([k for k in keep if k < SECTORS]) == SECTORS, "a part of the bore's ring has no metal"
    print("gasket on metal, cm2: ring %.1f barrel %.1f head; rest %.1f and %.1f; patches %d" % (*size[:, :SECTORS].sum(1)/100, *size[:, SECTORS:].sum(1)/100, len(keep)))

    # unit loads, each along +z
    up = [along(upper, area_high*(patch_high == k)) for k in keep]
    down = [along(lower, area_low*(patch_low == k)) for k in keep]
    nut, thread, column = [], [], {k: [] for k in warm}
    grown = {}
    for (x, y), seat in zip(STUDS, SEATS):
        d = np.hypot(upper.centres[:, 0]-x, upper.centres[:, 1]-y)
        on = (d < 11) & (abs(upper.centres[:, 2]-seat) < .02) & (upper.units[:, 2] > .9)
        assert on.sum() > 3, "a stud's nut has no seat"
        nut.append(along(upper, area_high*on))
        d = np.hypot(lower.centres[:, 0]-x, lower.centres[:, 1]-y)
        z = lower.centres[:, 2]
        on = (d < SIZE["stud_end_d"]/2+.1) & (z < -SIZE["stud_mouth"]) & (z > -SIZE["stud_depth"]+.1)
        thread.append(along(lower, area_low*on*np.exp(z/8)))        # the first threads carry most: assumed fall of 1/e in 8 mm
    chamber = np.where(head.chamber, -upper.normals[:, 2], 0)
    gas_up = along(upper, chamber)
    face = {k: float(np.median(t[np.unique(upper.faces[patch_high >= 0])])) for k, t in warm.items()}
    heat_up = {k: heat_load(upper, t) for k, t in warm.items()}
    heat_up["even"] = heat_load(upper, np.full(upper.count, 120.))
    rise = np.clip(lower.points[:, 2]/top, 0, 1)
    heat_low = {k: heat_load(lower, 100+(face[k]-100)*rise) for k in warm}
    heat_low["even"] = heat_load(lower, np.full(lower.count, 120.))
    for x, y in STUDS:
        near = np.hypot(upper.points[:, 0]-x, upper.points[:, 1]-y) < 9
        for k, t in warm.items():
            column[k].append(float((t[near].mean()*max(SEATS)+(100+(face[k]-100)*.5)*top)/(max(SEATS)+top)))
    print("gasket face, C, median", {k: round(v) for k, v in face.items()}, "metal beside the studs", {k: np.round(v).tolist() for k, v in column.items()})

    # the head floats; three points hold it, and clamp.py adds its free movement
    for at, axes in (((-60, 0, 45), "xyz"), ((60, 0, 45), "yz"), ((0, 50, 45), "z")):
        upper.hold(at, axes)
    held_up = [np.argmin(np.linalg.norm(upper.points-p, axis=1)) for p in ((-60, 0, 45), (60, 0, 45), (0, 50, 45))]
    bottom = np.where(abs(lower.points[:, 2]+BLOCK) < .01)[0]
    lower.held[3*bottom+2] = True
    corner = bottom[np.argmin(lower.points[bottom, 0]+lower.points[bottom, 1])]
    other = bottom[np.argmax(lower.points[bottom, 0]-lower.points[bottom, 1])]
    lower.held[[3*corner, 3*corner+1, 3*other+1]] = True
    names = list(heat_up)
    move_up = solve(upper, up+nut+[gas_up]+[heat_up[k] for k in names])
    head_stress.log("head solved")
    move_low = solve(lower, down+thread+[heat_low[k] for k in names])
    head_stress.log("barrel and block solved")
    read_up, read_low = np.array(up+nut), np.array(down+thread)
    n, s4 = len(keep), 4
    rigid = np.array([[f[2::3].sum(), f[2::3] @ upper.points[:, 0], f[2::3] @ upper.points[:, 1]] for f in up+nut+[gas_up]])
    np.savez(a.out, up=read_up @ move_up, low=read_low @ move_low, rigid=rigid, sectors=SECTORS, patches=n, names=names,
             area=np.array([size.mean(0)[k] for k in keep]), column=np.array([column[k] for k in ("full", "cruise")]),
             grip=np.array(SEATS)+top, place=np.array([np.average(lower.centres[patch_low == k, :2], axis=0, weights=area_low[patch_low == k]) for k in keep]))
