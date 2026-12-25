#!/usr/bin/env python3
"""Stress in the case round the mouth of the oil drilling under one barrel, with the barrel resting on its seat.

    python3 tools/strength/stud/seat.py front LEFT.step RIGHT.step BARREL.step WHOLE.npz JOINT.npz PRESSURES.npz [--finest 1]

The STEP files are case_left.part, case_right.part and barrel.part in their own axes, WHOLE.npz comes from case/whole_case.py,
JOINT.npz from stud/joint.py and PRESSURES.npz from pressures.py. Needs gmsh, meshio, numpy, scipy and pypardiso; about 4 minutes, 5 GB.

whole_case.py assumes that a barrel presses evenly on the case within 22 mm of each stud (FOOT in case/unit_loads.py). Here the
barrel is drawn above its spigot. The gasket pushes it down as clamp.py works out at full throttle, the stud threads pull the case
up, and the barrel can lift off its seat. The cut faces of the block of case metal move as they moved in the whole case.
Left out: the spigot, the O-rings, and the barrel growing more than the case when it is hotter.

--even-foot uses the push and the gas force of whole_case.py instead, for comparison. --friction holds the barrel and the seat together sideways
wherever they touch. --pull-top puts most of a stud's pull near the top of its thread. Units: mm, N, MPa.
"""
import argparse
import itertools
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
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "case")]
import clamp  # noqa: E402
import everywhere  # noqa: E402
import unit_loads as ul  # noqa: E402
import walls  # noqa: E402
from fem import TRIANGLE, Fem, log  # noqa: E402
from sizes import SIZE, parameter  # noqa: E402

MOUTH = np.array([parameter("barrel", "oil_x"), parameter("barrel", "oil_y"), 0.])      # in the barrel's own axes, z up from the seat
STUDS = list(itertools.product((SIZE["stud_x"], -SIZE["stud_x"]), (SIZE["stud_y"], -SIZE["stud_y"])))      # the order of joint.py
LOW, HIGH = np.array([-70., -66, -46]), np.array([84., 62, 12])         # the block of case metal
RING = 38.4, 44.6             # the bore wall's top face, which carries the gasket's inner patches: radii
UNIT = 1e4                    # N, the loads of whole_case.py
CLAMP = 21000.                # N in each stud, cold: decision D-53
SHARE = .5                    # of the cold clamp at the bore's edge: assumed, as in clamp.py
STIFF, STICK, SLIP = 2e5, 1e5, .5       # MPa/mm between the touching faces: into the seat, and along it with and without friction
PASSES = 30                   # tries at finding where the barrel touches
NEAR = 8.                     # results are read this close to the mouth
SHARED = .92                  # of the gas force, the part that unloads the seat; the studs take the rest (calculated by clamp.py: 0.9 kN a stud of 11)


def step_mesh(out, size, finest, shape, at=None):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ, field = gmsh.model.occ, gmsh.model.mesh.field
    shape(occ)
    occ.synchronize()
    if at is not None:
        ball = field.add("Ball")
        for name, value in dict(Radius=4, Thickness=14, VIn=finest, VOut=size, XCenter=at[0], YCenter=at[1], ZCenter=at[2] - 1).items():
            field.setNumber(ball, name, value)
        field.setAsBackgroundMesh(ball)
    for name, value in {"MeshSizeMax": size, "MeshSizeMin": finest, "MeshSizeFromCurvature": 8, "Algorithm3D": 1, "MshFileVersion": 2.2, "Binary": 1}.items():
        gmsh.option.setNumber("Mesh." + name, value)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    gmsh.write(out)
    gmsh.finalize()


def solids(found):
    return [v for v in found if v[0] == 3]


class Pair:
    """The block of case metal and the barrel as one set of equations. The case's nodes come first."""

    def __init__(self, case, barrel):
        self.case, self.barrel, self.first, self.N = case, barrel, case.N, case.N + barrel.N
        self.X, self.K = np.vstack([case.X, barrel.X]), sp.block_diag([case.K, barrel.K], format="csr")
        self.faces = np.vstack([case.faces, barrel.faces + case.N])
        self.centre, self.normal = np.vstack([case.centre, barrel.centre]), np.vstack([case.normal, barrel.normal])
        self.area, self.upper = np.r_[case.area, barrel.area], np.arange(len(self.faces)) >= len(case.faces)

    def push(self, chosen, size, weight=lambda y: np.ones(len(y))):
        """Forces along z on the chosen faces that add up to size."""
        n = len(self.case.faces)
        f = np.vstack([part.surface(on, lambda y: weight(y)[:, None]*np.array([0, 0, 1.])) for part, on in ((self.case, chosen[:n]), (self.barrel, chosen[n:]))])
        return f*size/f[:, 2].sum()


class Seat:
    """The touching faces. Each integration point on the case's seat is tied to the barrel's face above it."""

    def __init__(self, pair):
        flat = np.abs(pair.centre[:, 2]) < .01
        under = np.where(~pair.upper & flat & (pair.normal[:, 2] > .99))[0]
        over = np.where(pair.upper & flat & (pair.normal[:, 2] < -.99))[0]
        assert len(under) and len(over), "no faces at the seat"
        inner = np.array(TRIANGLE)
        nodes, corners = pair.faces[under], pair.X[pair.faces[over][:, :3]][..., :2]
        at = np.einsum("qi,eij->eqj", inner, pair.X[nodes[:, :3]])[..., :2].reshape(-1, 2)
        flatten = np.linalg.inv(np.stack([corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]], 2))
        _, close = cKDTree(corners.mean(1)).query(at, k=min(40, len(corners)))
        inside = np.einsum("pcij,pcj->pci", flatten[close], at[:, None] - corners[close][:, :, 0])
        good = (inside.min(2) > -1e-6) & (inside.sum(2) < 1 + 1e-6)
        hit, which, row = good.any(1), good.argmax(1), np.arange(len(at))
        inside = inside[row, which]
        weights = [np.tile(self.shape(*inner.T), (len(under), 1)), self.shape(1 - inside.sum(1), *inside.T)]
        self.nodes = np.hstack([np.repeat(nodes, 3, 0), pair.faces[over][close[row, which]]])[hit]
        self.weight = np.hstack([weights[0], -weights[1]])[hit]          # the case's movement less the barrel's
        self.area, self.at, self.size = np.repeat(pair.area[under], 3)[hit]/3, at[hit], 3*pair.N

    @staticmethod
    def shape(p, q, r):
        return np.stack([p*(2*p-1), q*(2*q-1), r*(2*r-1), 4*p*q, 4*q*r, 4*r*p], -1)

    def springs(self, shut, along):
        total = 0
        for axis, stiff in enumerate((along, along, STIFF)):
            k = np.einsum("e,ei,ej->eij", shut*self.area*stiff, self.weight, self.weight)
            dof = 3*self.nodes + axis
            total = total + sp.csr_matrix((k.ravel(), (np.repeat(dof, 12, 1).ravel(), np.tile(dof, (1, 12)).ravel())), shape=(self.size, self.size))
        return total

    def pressed(self, u):
        """How far the case stands into the barrel at each point; below 0 there is a gap."""
        return (self.weight*u[3*self.nodes + 2]).sum(1)


def gasket(joint_file, pair):
    """The push of each gasket patch on the barrel's top at full throttle, and the force in each stud."""
    joint = clamp.Joint(joint_file)
    height = joint.gasket(CLAMP, SHARE)
    drawn = joint.solve(height, first=CLAMP)[2]
    patch, stud, _ = joint.solve(height, drawn=drawn, heat="full")
    place, c = np.load(joint_file)["place"], pair.centre
    top = pair.upper & (np.abs(c[:, 2] - parameter("barrel", "height")) < 1e-3) & (pair.normal[:, 2] > .99)
    radius = np.hypot(c[:, 0], c[:, 1])
    owner = np.full(len(c), -1)
    for mine, faces in ((joint.ring, (radius > RING[0]) & (radius < RING[1])), (~joint.ring, (radius <= RING[0]) | (radius >= RING[1]))):
        owner[top & faces] = np.where(mine)[0][cKDTree(place[mine]).query(c[top & faces, :2])[1]]
    return sum(pair.push(owner == k, -force) for k, force in enumerate(patch) if force > 0), stud


def main(a):
    front = a.which == "front"
    turn, side = (-ul.FRONT, -1.) if front else (ul.REAR, 1.)
    up, across = np.array([0, math.sin(turn), math.cos(turn)]), np.array([side, 0, 0])
    axes, origin = np.array([across, np.cross(up, across), up]), np.array([side*SIZE["offset"], 0, 0]) + ul.DECK*up

    def case(occ):
        matrix = np.eye(4)
        matrix[:3, :3], matrix[:3, 3] = axes, -axes @ origin
        halves = [v for file in (a.left, a.right) for v in solids(occ.importShapes(file))]
        occ.affineTransform(halves, matrix.ravel().tolist())
        pieces = [w for v in halves for w in solids(occ.intersect([v], [(3, occ.addBox(*LOW, *(HIGH - LOW)))])[0])]
        pieces = solids(occ.fragment(pieces[:1], pieces[1:])[0])
        occ.synchronize()
        small = [v for v in set(pieces) if occ.getMass(*v) < 500]
        if small:
            occ.remove(small, True)

    def barrel(occ):
        occ.intersect(solids(occ.importShapes(a.barrel)), [(3, occ.addBox(-100, -100, 0, 200, 200, 60))])

    with tempfile.TemporaryDirectory() as folder:
        step_mesh(folder + "/case.msh", 6., a.finest, case, MOUTH)
        step_mesh(folder + "/barrel.msh", 4., 1.5, barrel)
        pair = Pair(Fem(folder + "/case.msh", ul.MODULUS, ul.POISSON), Fem(folder + "/barrel.msh", ul.MODULUS, ul.POISSON))
    seat, c = Seat(pair), pair.centre
    press, stud = gasket(a.joint, pair)

    pull = 0
    for (x, y), force in zip(STUDS, stud):
        wall = ~pair.upper & (np.hypot(c[:, 0] - x, c[:, 1] - y) < ul.THREAD) & (c[:, 2] < -ul.MOUTH) & (c[:, 2] > -SIZE["stud_depth"]) & (abs(pair.normal[:, 2]) < .3)
        pull = pull + pair.push(wall, force, (lambda p: np.exp(p[:, 2]/8)) if a.pull_top else (lambda p: np.ones(len(p))))
    if a.even_foot:
        from_stud = np.min([np.hypot(c[:, 0] - x, c[:, 1] - y) for x, y in STUDS], 0)
        press = pair.push(~pair.upper & (abs(c[:, 2]) < .01) & (pair.normal[:, 2] > .99) & (from_stud < ul.FOOT), -stud.sum())
    log("studs, N", stud.round(0), "seat under the barrel, mm2", seat.area.sum().round(0))

    # the cut faces move as in the whole case
    cut = ~pair.upper & ((abs(c - LOW) < .02) | (abs(c - HIGH) < .02)).any(1)
    held = np.unique(pair.faces[cut])
    whole = np.load(a.whole)
    there = (whole["X"].astype(float) - origin) @ axes.T
    close = ((there > LOW - 6) & (there < HIGH + 6)).all(1)
    there = there[close]
    away, near = cKDTree(there).query(pair.X[held], k=16)
    weight = 1/(away + .3)
    fit = np.concatenate([np.ones(near.shape + (1,)), there[near] - pair.X[held][:, None]], 2)
    fit = np.linalg.pinv(fit*weight[:, :, None], rcond=1e-3)[:, 0, :]*weight

    def moved(name):
        return (np.einsum("nk,nkj->nj", fit, whole[name + "_u"][close][near].astype(float)) @ axes.T).ravel()

    fixed = (3*held[:, None] + np.arange(3)).ravel()
    free = np.setdiff1d(np.arange(3*pair.N), fixed)
    hot = 4*everywhere.STUD[100]/UNIT
    edges = hot*(moved("clamp_front") + moved("clamp_rear"))
    shut, solver = np.full(len(seat.area), 0. if a.even_foot else 1.), pypardiso.PyPardisoSolver(mtype=2)

    def solve(load, given):
        u = np.zeros(3*pair.N)
        u[fixed], u[free] = given, solver.solve(inside, load.ravel()[free] - outside @ given)
        return u

    for _ in range(PASSES):
        k = (pair.K + seat.springs(shut, STICK if a.friction else SLIP) + 1e-3*sp.identity(3*pair.N, format="csr"))[free]
        inside, outside = sp.triu(k[:, free], format="csr"), k[:, fixed]
        solver.factorize(inside)
        u = solve(pull + press, edges)
        if a.even_foot:
            break
        now = (seat.pressed(u) > 0).astype(float)
        changed, before, shut = int((now != shut).sum()), shut, now
        log("points of the seat that opened or shut:", changed, "of", len(shut))
        if changed <= .0025*len(shut):
            shut = before                   # the springs that this answer was solved with
            break
    else:
        raise SystemExit("the seat did not settle")

    x, case_part = pair.X, pair.case
    look = case_part.skin[np.linalg.norm(x[case_part.skin] - MOUTH, axis=1) < NEAR]
    look = look[np.min([np.hypot(x[look, 0] - p, x[look, 1] - q) for p, q in STUDS], 0) > ul.THREAD + .5]
    if not a.even_foot:                     # points that the barrel presses on are left out: the springs' stress there is rough
        touching = np.unique(seat.nodes[shut > 0][:, :6])
        look = look[~np.isin(look, touching)]
        force = STIFF*seat.pressed(u)*shut*seat.area
        for said, mine in (("within 6 mm of the mouth", np.hypot(*(seat.at - MOUTH[:2]).T) < 6), ("within 9 mm of the nearest stud's axis", np.hypot(*(seat.at - [STUDS[1][0], STUDS[1][1]]).T) < 9)):
            print(f"  the barrel presses with {force[mine].sum()/seat.area[mine].sum():.0f} MPa on average {said}")

    def stress(movement):
        return case_part.stress(movement.reshape(-1, 3)[:pair.first], look)

    steady = stress(u)
    found = {"clamp_front": steady/hot, "clamp_rear": 0*steady}
    for name in walls.LOADS + [k[:-2] for k in whole.files if k.startswith(("press", "drive")) and k.endswith("_u")]:
        load = np.zeros((pair.N, 3))
        if name == "gas_" + a.which:
            unloads = 0. if a.even_foot else SHARED         # whole_case.py puts all of the gas force on the stud threads
            load = UNIT*(unloads*press/press[:, 2].sum() + (1 - unloads)*pull/pull[:, 2].sum())
        found[name] = stress(solve(load, moved(name)))
    shells = everywhere.pressures_on_shells({k: whole[k] for k in whole.files if k == "X" or k.startswith("bore") or k.endswith("_u")})
    _, _, factor = everywhere.factors(found, shells, np.load(a.pressures), loud=False)
    tensor = steady[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)
    tension = np.linalg.eigvalsh(tensor)[:, 2]
    print("Lowest factors within %g mm of the %s barrel's oil drilling, %g mm elements, in the barrel's axes. Calculated, target 1.5 (assumed)." % (NEAR, a.which, a.finest))
    for j in walls.separate(factor, x[look], 4, 2.):
        print(f"  {factor[j]:.2f} at {x[look][j].round(1).tolist()}, steady tension {tension[j]:.0f} MPa")


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("which", choices=("front", "rear"))
    for name in ("left", "right", "barrel", "whole", "joint", "pressures"):
        ask.add_argument(name)
    ask.add_argument("--finest", type=float, default=1.)
    for name in ("--even-foot", "--friction", "--pull-top"):
        ask.add_argument(name, action="store_true")
    main(ask.parse_args())
