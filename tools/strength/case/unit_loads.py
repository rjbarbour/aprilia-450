#!/usr/bin/env python3
"""Stress in the two case halves, joined as one body, for a unit of each load on the crank chamber.

    python3 tools/strength/case/unit_loads.py CASE.msh OUT.npz [--mounts]

Loads: 10 kN across and up on each main bearing, 10 kN pulling on the head studs of each cylinder, and 1 MPa inside each
main bearing bore, for the pressed-in shell. With --mounts they are 10 kN on the swingarm pivot and on the frame mounts, for
mounts.py. The case is not held by its mounts: each load is balanced by the acceleration
of the case's own mass. Second-order tetrahedra, conjugate gradients with a direct solve on the corner nodes as the coarse
level. A mesh of 1.2 million nodes takes about 45 minutes on four cores, and 11 GB. Each finished load is kept in OUT.npz.<load>.npz, so a
stopped run carries on from there; delete those files after changing the mesh.

Needs numpy, scipy, numba, meshio and pypardiso. Units: mm, N, MPa.
"""
import json
import math
import os
import sys
from pathlib import Path

import meshio
import numba
import numpy as np
import pypardiso
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "cranktrain")]
from bearing_loads import value  # noqa: E402
from fem import EDGES, GAUSS, TRIANGLE, log, slope  # noqa: E402
from sizes import SIZE, bore, parameter  # noqa: E402

MODULUS, POISSON = 72000., .33            # A356-T6
MID, HALF = 47., 12.                      # main bearing bore: its middle from the centre plane, and half its length
THREAD, DEPTH, MOUTH = 6.1, 32., 2.       # a stud's hole in the case: radius that takes in its wall, and where its thread ends and starts below the deck
FOOT = 22.                                # assumed: the barrel presses the deck evenly within this distance of each stud's axis, mm. Close to the seat this gives too much stress: stud/seat.py draws the barrel
TRAIN = json.loads((HERE.parents[1] / "cranktrain/inputs.json").read_text())["geometry"]
FRONT, REAR = (math.radians(value(TRAIN[k], k)) for k in ("front_axis", "rear_axis"))
MOUNT = {k: (parameter("case_left", k + "_y"), parameter("case_left", k + "_z")) for k in ("pivot", "rear", "top")}
RADIUS = {k: bore("case_left", k + "_bore")/2 for k in MOUNT}
DECK = parameter("case_left", "deck")     # crank axis to the barrel's seat


@numba.njit(parallel=True, fastmath=True, cache=True)
def product(p, i, d, x, y):
    """y = the matrix, in 3 by 3 blocks (row starts p, columns i, blocks d), times x."""
    for r in numba.prange(len(p)-1):
        a = b = c = 0.
        for k in range(p[r], p[r+1]):
            j = 3*i[k]
            u, v, w = x[j], x[j+1], x[j+2]
            m = d[k]
            a += m[0, 0]*u + m[0, 1]*v + m[0, 2]*w
            b += m[1, 0]*u + m[1, 1]*v + m[1, 2]*w
            c += m[2, 0]*u + m[2, 1]*v + m[2, 2]*w
        y[3*r], y[3*r+1], y[3*r+2] = a, b, c
    return y


class Matrix:
    def __init__(self, starts, columns, blocks):
        self.of = starts, columns, blocks

    def __matmul__(self, x):
        return product(*self.of, x, np.empty_like(x))


def read(mesh):
    """The points and tetrahedra, with folded or nearly flat elements given straight edges."""
    m = meshio.read(mesh)
    x = m.points
    tets = np.vstack([b.data for b in m.cells if b.type == "tetra10"]).astype(np.int64)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
    middle = (x[tets[:, [a for a, _ in EDGES]]] + x[tets[:, [b for _, b in EDGES]]]) / 2
    if np.abs(x[tets[:, 4:]] - middle).mean() > .5:
        tets = tets[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
    used = np.unique(tets)
    number = -np.ones(len(x), int)
    number[used] = np.arange(len(used))
    x, tets = x[used], number[tets]
    grad, weight = np.empty((len(tets), 4, 10, 3)), np.empty((len(tets), 4))
    for _ in range(15):
        xt = x[tets]
        for q, g in enumerate(GAUSS):
            d = slope(*g)
            j = np.einsum("eia,ib->eab", xt, d)
            weight[:, q] = np.linalg.det(j) / 24
            grad[:, q] = np.einsum("ib,ebc->eic", d, np.linalg.inv(j))
        bad = weight.min(1) <= .15*weight.max(1)
        if not bad.any():
            break
        for a, (i, j) in enumerate(EDGES):
            x[tets[bad][:, 4+a]] = (x[tets[bad][:, i]] + x[tets[bad][:, j]]) / 2
    assert weight.min() > 0
    log("nodes", len(x), "tets", len(tets), "volume", weight.sum())
    return x, tets, grad, weight


def stiffness(tets, grad, weight, lam, mu, count):
    """The stiffness matrix in blocks: row starts, columns, blocks, and row*count+column of each block."""
    key = (np.repeat(tets, 10, 1)*count + np.tile(tets, (1, 10))).ravel()
    unique, place = np.unique(key, return_inverse=True)
    del key
    data = np.zeros((len(unique), 3, 3))
    pair = lambda a, b: np.matmul((grad[:, :, :, a]*weight[:, :, None]).transpose(0, 2, 1), grad[:, :, :, b])  # noqa: E731
    trace = pair(0, 0) + pair(1, 1) + pair(2, 2)
    for a in range(3):
        for b in range(a, 3):
            g = pair(a, b)
            h = g if a == b else pair(b, a)
            k = lam*g + mu*h
            if a == b:
                k += mu*trace
            data[:, a, b] = np.bincount(place, k.ravel(), len(unique))
            if a != b:
                data[:, b, a] = np.bincount(place, (lam*h + mu*g).ravel(), len(unique))
    return np.searchsorted(unique//count, np.arange(count+1)).astype(np.int32), (unique % count).astype(np.int32), data, unique


class Loads:
    """Nodal forces, each balanced by the acceleration of the case's own mass."""

    def __init__(self, x, tets, weight):
        self.x = x
        faces = tets[:, np.array([[0, 2, 1, 6, 5, 4], [0, 1, 3, 4, 9, 7], [0, 3, 2, 7, 8, 6], [1, 2, 3, 5, 8, 9]])].reshape(-1, 6)
        _, first, times = np.unique(np.sort(faces[:, :3], 1), axis=0, return_index=True, return_counts=True)
        self.faces = faces[first[times == 1]]
        p = x[self.faces[:, :3]]
        self.centre = p.mean(1)
        self.normal = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]) / 2
        self.area = np.linalg.norm(self.normal, axis=1)
        self.radius = np.hypot(self.centre[:, 1], self.centre[:, 2])
        volume = weight.sum(1)
        self.mass = sum(np.bincount(tets[:, k], volume*(-.05 if k < 4 else .2), len(x)) for k in range(10))
        self.from_cg = x - (self.mass[:, None]*x).sum(0)/self.mass.sum()
        j = np.einsum("i,ij,ik->jk", self.mass, self.from_cg, self.from_cg)
        self.inertia = np.trace(j)*np.eye(3) - j

    def surface(self, chosen, traction):
        assert chosen.sum() > 4
        f, faces, area = np.zeros(self.x.shape), self.faces[chosen], self.area[chosen]
        p = self.x[faces[:, :3]]
        for a, b, c in TRIANGLE:
            at = [a*(2*a-1), b*(2*b-1), c*(2*c-1), 4*a*b, 4*b*c, 4*c*a]
            t = traction(np.einsum("i,eic->ec", np.array((a, b, c)), p)) * area[:, None] / 3
            for nodes, value in zip(faces.T, at):
                for k in range(3):
                    f[:, k] += np.bincount(nodes, t[:, k]*value, len(self.x))
        return f

    def balanced(self, f):
        turn = np.linalg.solve(self.inertia, np.cross(self.from_cg, f).sum(0))
        return (f - self.mass[:, None]*(f.sum(0)/self.mass.sum() + np.cross(turn, self.from_cg))).ravel()

    def bore(self, side):
        return (np.abs(self.radius - SIZE["main_housing"]/2) < .4) & (np.abs(side*self.centre[:, 0] - MID) < HALF)

    def studs(self, size):
        """For each cylinder: a pull on its four stud threads, size N in all, and the barrel's equal push on the deck round them."""
        out = {}
        for name, turn, middle in (("front", -FRONT, -SIZE["offset"]), ("rear", REAR, SIZE["offset"])):
            up = np.array([0, math.sin(turn), math.cos(turn)])
            across, pull, away = np.cross(up, [1, 0, 0]), np.zeros(self.x.shape), []
            flat = np.abs(self.normal @ up) / self.area
            for sx in (1, -1):
                for sy in (1, -1):
                    q = self.centre - (np.array([middle + sx*SIZE["stud_x"], 0, 0]) + sy*SIZE["stud_y"]*across)
                    height = q @ up
                    away.append(np.linalg.norm(q - height[:, None]*up, axis=1))
                    f = self.surface((away[-1] < THREAD) & (height < DECK - MOUTH) & (height > DECK - DEPTH) & (flat < .3), lambda p: np.ones((len(p), 1))*up)
                    pull += f*size/4/(f.sum(0) @ up)
            push = self.surface((np.min(away, 0) < FOOT) & (np.abs(self.centre @ up - DECK) < .05) & (flat > .99), lambda p: -np.ones((len(p), 1))*up)
            out[name] = pull, push*size/-(push.sum(0) @ up)
        return out

    def clamp(self, size):
        """The studs of each cylinder tightened: size N in all from its four studs, with nothing left over to hold."""
        return {"clamp_" + name: self.balanced(pull + push) for name, (pull, push) in self.studs(size).items()}

    def all(self, size):
        def outward(p):
            r = p*[0, 1, 1]
            return r / np.linalg.norm(r, axis=1)[:, None]
        out = {}
        for side, s in ((1, "L"), (-1, "R")):
            for u, name in ((np.array([0, 1., 0]), "y"), (np.array([0, 0, 1.]), "z")):
                # push and pull shared round the whole bore: no gap opens on the unloaded side, because the shell is pressed in
                f = self.surface(self.bore(side), lambda p, u=u: (outward(p) @ u)[:, None]*outward(p))
                out["main" + s + name] = self.balanced(f*size/(f.sum(0) @ u))
        for name, (pull, _) in self.studs(size).items():
            out["gas_" + name] = self.balanced(pull)
        for side, s in ((1, "L"), (-1, "R")):
            out["press" + s] = self.balanced(self.surface(self.bore(side), outward))
        return out


    def mounts(self, size):
        """A shaft or bolt pushing on the hole of each half alone. The swingarm's push on the pivot is down and forward, and the
        frame's push on the lower rear mount is up and backward, each on one side of the hole. The push on an upper mount is
        shared round its hole, so that it serves both ways."""
        out = {}
        for name, ways in (("pivot", ("y-", "z-")), ("rear", ("y+", "z+")), ("top", ("y", "z"))):
            to = self.centre - [0, *MOUNT[name]]
            hole = (np.hypot(to[:, 1], to[:, 2]) < RADIUS[name] + .5) & (np.abs(self.normal[:, 0]) < .3*self.area)
            for half, side in (("L", 1), ("R", -1)):
                for way in ways:
                    v = np.array({"y": [0., 1, 0], "z": [0., 0, 1]}[way[0]]) * (-1 if way.endswith("-") else 1)

                    def push(p, v=v, name=name, both=len(way) == 1):
                        n = (p - [0, *MOUNT[name]])*[0, 1, 1]
                        n /= np.linalg.norm(n, axis=1)[:, None]
                        along = n @ v
                        return (along if both else along.clip(0))[:, None]*n
                    f = self.surface(hole & (side*self.centre[:, 0] > 0), push)
                    out[name + half + way] = self.balanced(f*size/(f.sum(0) @ v))
        return out


class Solver:
    def __init__(self, x, tets, starts, columns, data, unique, pins=(((0, -20, -98), "xyz"), ((0, 170, -98), "xz"), ((-60, 60, -98), "z"))):
        n = self.n = len(x)
        self.K, self.K32 = Matrix(starts, columns, data), Matrix(starts, columns, data.astype(np.float32))
        corner = np.zeros(n, bool)
        corner[tets[:, :4]] = True
        ci = np.where(corner)[0]
        near = lambda p: ci[np.argmin(((x[ci]-p)**2).sum(1))]  # noqa: E731
        # Six pins stop the part drifting. The loads balance, so the pins carry nothing
        self.pins = np.array([3*near(np.array(p)) + "xyz".index(axis) for p, axes in pins for axis in axes])
        self.free = np.ones(3*n)
        self.free[self.pins] = 0
        number = -np.ones(n, int)
        number[ci] = np.arange(len(ci))
        rows, cols, vals, seen = [ci], [np.arange(len(ci))], [np.ones(len(ci))], np.zeros(n, bool)
        for k, (i, j) in enumerate(EDGES):
            u, first = np.unique(tets[:, 4+k], return_index=True)
            first, u = first[~seen[u]], u[~seen[u]]
            seen[u] = True
            rows, cols, vals = rows + [u, u], cols + [number[tets[first, i]], number[tets[first, j]]], vals + [np.full(len(u), .5)]*2
        self.P = sp.kron(sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, len(ci))), sp.eye(3), format="csr")
        coarse = (self.P.T @ (sp.bsr_matrix((data, columns, starts), shape=(3*n, 3*n)) @ self.P)).tocsr()
        self.D = np.ones(3*len(ci))
        self.D[3*number[self.pins//3] + self.pins % 3] = 0
        keep = sp.diags(self.D)
        coarse = (keep @ coarse @ keep + sp.diags(1-self.D)*coarse.diagonal().mean()).tocsr()
        coarse.sort_indices()
        self.upper = sp.triu(coarse, format="csr")
        self.direct = pypardiso.PyPardisoSolver(mtype=2)
        self.direct.factorize(self.upper)
        diagonal = np.arange(n)
        self.inverse = Matrix(np.arange(n+1, dtype=np.int32), np.arange(n, dtype=np.int32), np.linalg.inv(data[np.searchsorted(unique, diagonal*n + diagonal)]))
        v = np.random.default_rng(0).random(3*n)
        for _ in range(12):
            v = self.inverse @ (self.K @ v)
            most = np.linalg.norm(v)
            v /= most
        self.span = 1.1*most/8, 1.1*most
        log("coarse level", 3*len(ci))

    def smooth(self, r, x=None):
        """Three steps of Chebyshev smoothing."""
        low, high = self.span
        middle, half = (low+high)/2, (high-low)/2
        left = r if x is None else r - self.K32 @ x
        x = np.zeros_like(r) if x is None else x
        ratio, d = half/middle, self.inverse @ left / middle
        x = x + d
        for _ in range(2):
            left = left - self.K32 @ d
            following = 1/(2*middle/half - ratio)
            d = following*ratio*d + 2*following/half*(self.inverse @ left)
            ratio, x = following, x + d
        return x

    def approximate(self, r):
        x = self.smooth(r)*self.free
        x = x + (self.P @ (self.D*self.direct.solve(self.upper, self.D*(self.P.T @ (self.free*(r - self.K32 @ x))))))*self.free
        return self.smooth(r, x)*self.free

    def solve(self, b):
        """Movement of every node. Stops when the force left over is a ten-thousandth of the load."""
        b = b*self.free
        x, r = np.zeros_like(b), b.copy()
        z = self.approximate(r)
        p, rz, size = z, r @ z, np.linalg.norm(b)
        for step in range(1, 601):
            q = (self.K @ p)*self.free
            a = rz/(p @ q)
            x += a*p
            r -= a*q
            if np.linalg.norm(r) < 1e-4*size:
                return x, step
            z = self.approximate(r)
            before, rz = rz, r @ z
            p = z + rz/before*p
        raise SystemExit("no convergence in 600 steps")


def main(mesh, out, mounts=False):
    lam, mu = MODULUS*POISSON/((1+POISSON)*(1-2*POISSON)), MODULUS/(2*(1+POISSON))
    x, tets, grad, weight = read(mesh)
    starts, columns, data, unique = stiffness(tets, grad, weight, lam, mu, len(x))
    loads = Loads(x, tets, weight)
    forces = loads.mounts(1e4) if mounts else loads.all(1e4)
    solver = Solver(x, tets, starts, columns, data, unique)
    skin = np.unique(loads.faces)
    r, across = np.hypot(x[skin, 1], x[skin, 2]), np.abs(x[skin, 0])
    keep = skin[(r < 62) & (np.abs(across - 50) < 17) & (r > 21)]     # the walls round the bearings; stress is kept only here
    if mounts:
        keep = skin[np.min([np.hypot(x[skin, 1]-y, x[skin, 2]-z) for y, z in MOUNT.values()], axis=0) < 70]
    volume = weight.sum(1)
    total = np.bincount(tets.ravel(), np.repeat(volume, 10), len(x))
    out_of = np.linalg.inv(np.array([[1-sum(g), *g] for g in GAUSS]))
    nodes = np.array(np.eye(4).tolist() + [[.5 if k in e else 0 for k in range(4)] for e in EDGES]) @ out_of
    results = {}
    for name, f in forces.items():
        part = f"{out}.{name}.npz"
        if os.path.exists(part):
            results.update(np.load(part))
            log(name, "read from", part)
            continue
        u, steps = solver.solve(f)
        log(name, "steps", steps, "largest movement, mm", np.abs(u).max().round(4), "on the pins, N", (solver.K @ u - f)[solver.pins].round(1))
        u = u.reshape(-1, 3)
        h = np.einsum("eqia,eib->eqab", grad, u[tets])
        e = (h + h.transpose(0, 1, 3, 2))/2
        s = 2*mu*e
        for c in range(3):
            s[:, :, c, c] += lam*np.trace(e, axis1=2, axis2=3)
        at = np.einsum("iq,eqab->eiab", nodes, s)
        stress = np.empty((len(keep), 3, 3), "f4")
        for c in range(3):
            for d in range(3):
                stress[:, c, d] = (np.bincount(tets.ravel(), (at[:, :, c, d]*volume[:, None]).ravel(), len(x))/total)[keep]
        mine = {name + "_S": stress, name + "_u": u.astype("f4")}
        np.savez(part, **mine)
        results.update(mine)
    np.savez(out, X=x.astype("f4"), keep=keep, **{"bore" + s: np.unique(loads.faces[loads.bore(side)]) for side, s in ((1, "L"), (-1, "R"))}, **results)


if __name__ == "__main__":
    main(*sys.argv[1:3], "--mounts" in sys.argv)
