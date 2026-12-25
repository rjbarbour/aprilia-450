#!/usr/bin/env python3
"""Temperature of one cylinder head, and its stress from the studs, the gas and the heat.

    python3 tools/strength/head/stress.py HEAD.step OUT.npz [--film wall_film.npz] [--size 6]

HEAD.step is head.part in its own axes, with the gasket face at z = 0 and the exhaust towards +y. Needs gas.json from gas.py
and the coolant's film from wall_film.py. Then run fatigue.py on OUT.npz. Needs gmsh, numpy, scipy and pypardiso; about 5
minutes and 6 GB.

What is left out: valves, seats, guides and any test. The coolant film carries over to a changed head from the nearest wall
of the simulated one. The exhaust port's film, the coolant's boiling point and the strengths are assumed or recalled.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pypardiso
import scipy.sparse as sp
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "case"), str(HERE.parents[2] / "model/checks")]
from small_solve import EDGES, Solid  # noqa: E402
from sizes import SIZE, parameter  # noqa: E402
import unit_loads  # noqa: E402

MODULUS, POISSON, EXPANSION, CONDUCTIVITY = 70000., .33, 22.5e-6, 150.
COOLANT, BOILS, BOILING = 95., 129., 20.       # C; at 1.1 bar gauge; K over boiling that carries 1 MW/m2 (recalled)
PORT = {"full": (400., 1150.), "cruise": (200., 1000.)}     # exhaust port film W/m2K and gas K: assumed
PUMP = {"full": 9000, "cruise": 6994}          # rpm; the coolant's film follows its flow to the power 0.8
STUD, STUD_X, STUD_Y = 21000., SIZE["stud_x"], SIZE["stud_y"]         # N a stud (model/checks/studwall.py)
NUTS = [(-STUD_Y, parameter("head", "in_nut_seat")), (STUD_Y, parameter("head", "ex_nut_seat"))]         # y and seat height
HIGHEST = np.radians(104.5)      # where the load at the bore's edge is highest, from +x, and again opposite (#252)
SEAL, PRESSURE = SIZE["bore"]/2, 7.3           # the radius over which the gas pushes, mm; peak of the average cycle, MPa
# The exhaust port's middle lines, for telling its wall from the rest: x, y, z in mm, as model/generators/ports.py wrote them
PORT_LINES = json.loads((HERE.parents[2]/"model/generators/ports.json").read_text())["exhaust"]
LINES = [np.array(PORT_LINES[k])[::step] for k, step in (("a", 20), ("b", 20), ("fork", 20), ("bore", 1))]
START = time.time()


def log(*words):
    print("%4.0fs" % (time.time()-START), *words, flush=True)


def shape(at):
    return np.array([at[a]*(2*at[a]-1) for a in range(4)] + [4*at[a]*at[b] for a, b in EDGES])


GAUSS = [[.5854102 if a == b else .1381966 for a in range(4)] for b in range(4)]


class Head:
    def __init__(self, step, film, size, fine=(), edges=()):
        s = self.solid = Solid(step, MODULUS, POISSON, size=size, per_turn=8, finest=.8*min([f[-1] for f in fine] + [e[-1] for e in edges]) if fine or edges else 1.5,
                               fine_at=[(0, 0, 10, 24, 2.), *fine], fine_edges=edges)
        log("nodes", s.count, "tetrahedra", len(s.tets))
        log("nearly flat elements made softer: %d, %.0f mm3 in all" % s.soften_flat())
        c, n = s.centres, s.units
        self.area = np.linalg.norm(s.normals, axis=1)
        r = np.hypot(c[:, 0], c[:, 1])
        near = cKDTree(film["at"])
        far, i = near.query(c)
        wet = (far < 2.2) & ((film["out"][i]*n).sum(1) < -.6)
        _, some = near.query(c, k=8)
        weight = film["area"][some]
        self.film = (film["h"][some]*weight).sum(1)/weight.sum(1)
        face = (r > 43) & (r < 48) & (c[:, 1] > abs(c[:, 0])*1.28) & (abs(c[:, 2]) < .05)
        self.film[face] = 2000.                     # the gasket is open here to the barrel's jacket: film assumed
        self.wet = wet | face
        self.port = np.any([self.beside(line) for line in LINES], 0) & ~self.wet & (c[:, 1] < 62)
        other = ~self.wet & ~self.port
        roof = (r < 38.4) & (c[:, 2] < 14) & (n[:, 2] < -.05) & (c[:, 2] > .05)
        rim = (r < 37.9) & (c[:, 2] < 8) & ((abs(n[:, 2]) <= .05) | (c[:, 2] < .05))
        self.chamber = (roof | rim) & other
        log("areas, cm2: coolant %.0f of the simulated %.0f, exhaust ports %.0f, chamber %.0f" % (*(self.area[m].sum()/100 for m in (self.wet,)), film["area"].sum()/100, self.area[self.port].sum()/100, self.area[self.chamber].sum()/100))
        k = 0
        for at in GAUSS:
            d = np.zeros((10, 4))
            for a in range(4):
                d[a, a] = 4*at[a]-1
            for j, (a, b) in enumerate(EDGES):
                d[4+j, a], d[4+j, b] = 4*at[b], 4*at[a]
            g = np.einsum("eij,nj->eni", s.gradient, d)
            k = k + np.einsum("eni,emi,e->enm", g, g, s.volume/4)*CONDUCTIVITY*1e-3
        self.conduction = sp.csr_matrix((k.ravel(), (np.repeat(s.tets, 10, 1).ravel(), np.tile(s.tets, (1, 10)).ravel())), shape=(s.count,)*2)

    def beside(self, line):
        """Faces that look towards a port's middle line from within its radius."""
        c, n = self.solid.centres, self.solid.units
        best, inward = np.full(len(c), 9e9), np.zeros(len(c), bool)
        for a, b in zip(line[:-1], line[1:]):
            u = b-a
            to = a + np.clip((c-a) @ u/(u @ u), 0, 1)[:, None]*u - c
            d = np.linalg.norm(to, axis=1)
            m = d < best
            best[m] = d[m]
            inward[m] = ((to*n).sum(1)/np.maximum(d, 1e-9) > .5)[m]
        return (best < np.where(c[:, 1] > 36, 18.5, 12.4)) & inward

    def surface(self, h):
        """The matrix and the unit load of a film, W/m2K, one figure for each outer face."""
        s, m = self.solid, h > 0
        faces, a = s.faces[m], self.area[m]*h[m]*1e-6/3
        matrix = load = 0
        for x, y, z in ((4/6, 1/6, 1/6), (1/6, 4/6, 1/6), (1/6, 1/6, 4/6)):
            at = np.array([x*(2*x-1), y*(2*y-1), z*(2*z-1), 4*x*y, 4*y*z, 4*x*z])
            matrix, load = matrix + np.einsum("i,j,e->eij", at, at, a), load + np.einsum("i,e->ei", at, a)
        place = np.repeat(faces, 6, 1).ravel(), np.tile(faces, (1, 6)).ravel()
        return sp.csr_matrix((matrix.ravel(), place), shape=(s.count,)*2), np.bincount(faces.ravel(), load.ravel(), s.count)

    def temperature(self, gas, port, flow, start=None):
        """Steady temperature in C, for (film, gas temperature) in the chamber and the port, and the coolant film's share of full flow."""
        s, zero = self.solid, 273.15
        chamber, ports = self.surface(np.where(self.chamber, gas[0], 0)), self.surface(np.where(self.port, port[0], 0))
        t, extra = np.full(s.count, 120.) if start is None else start, np.zeros(len(self.film))
        for _ in range(8):
            cool = self.surface(np.where(self.wet, self.film*flow + extra, 0))
            upper = sp.triu(self.conduction + chamber[0] + ports[0] + cool[0], format="csr")
            upper.sort_indices()
            solver = pypardiso.PyPardisoSolver(mtype=2)
            solver.factorize(upper)
            new = solver.solve(upper, chamber[1]*(gas[1]-zero) + ports[1]*(port[1]-zero) + cool[1]*COOLANT)
            solver.free_memory(everything=True)
            change, t = abs(new-t).max(), new
            face = t[s.faces[:, :3]].mean(1)
            over = np.maximum(face-BOILS, 0)        # boiling at the wall carries more heat where the metal is hotter
            extra = .5*extra + .5*(over/BOILING)**3*1e6/np.maximum(face-COOLANT, 1)
            if change < .3:
                break
        c = s.centres
        between = self.chamber & (abs(c[:, 0]) < 4) & (c[:, 1] > 4)
        mean = (face*self.area)[self.chamber].sum()/self.area[self.chamber].sum()
        return t, "between the exhaust valves %.0f C, chamber mean %.0f, coolant wall highest %.0f; heat from the chamber %.0f W, from the ports %.0f W" % (
            face[between].max(), mean, face[self.wet].max(), (chamber[1]*(gas[1]-zero-t)).sum(), (ports[1]*(port[1]-zero-t)).sum())

    def expansion(self, t):
        """Nodal forces that stand for free expansion from 20 C, and the stress to take off afterwards."""
        s = self.solid
        beta = MODULUS/(1-2*POISSON)*EXPANSION
        force = np.zeros(3*s.count)
        for at in GAUSS:
            b = s._strain(at)
            np.add.at(force, s.dof, (b[:, 0]+b[:, 1]+b[:, 2])*(beta*(t[s.tets] @ shape(at) - 20)*s.volume/4)[:, None])
        return force, beta*(t-20)


def solver_for(s, pins):
    """The case's solver by repeated steps, for the head: it needs far less memory than a direct one."""
    grad = np.empty((len(s.tets), 4, 10, 3))
    for q, at in enumerate(GAUSS):
        d = np.zeros((10, 4))
        d[range(4), range(4)] = 4*np.array(at)-1
        for j, (a, b) in enumerate(EDGES):
            d[4+j, a], d[4+j, b] = 4*at[b], 4*at[a]
        grad[:, q] = np.einsum("eij,nj->eni", s.gradient, d)
    lam, mu = MODULUS*POISSON/((1+POISSON)*(1-2*POISSON)), MODULUS/2/(1+POISSON)
    made = unit_loads.stiffness(s.tets, grad, np.repeat(s.volume[:, None]/4, 4, 1), lam, mu, s.count)
    return unit_loads.Solver(s.points, s.tets, *made, pins=pins)


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("step")
    ask.add_argument("out")
    ask.add_argument("--film", default=str(HERE/"wall_film.npz"))
    ask.add_argument("--size", type=float, default=6.)
    ask.add_argument("--fine", action="append", default=[], metavar="X,Y,Z,RADIUS,SIZE", help="a place to mesh finely, mm; give it again for another place")
    ask.add_argument("--edges", action="append", default=[], metavar="X0,Y0,Z0,X1,Y1,Z1,SIZE", help="a box, mm: every edge that lies inside it is meshed at this size; give it again for another box")
    a = ask.parse_args()
    gas = json.loads((HERE/"gas.json").read_text())
    head = Head(a.step, np.load(a.film), a.size, [tuple(map(float, f.split(","))) for f in a.fine], [tuple(map(float, e.split(","))) for e in a.edges])
    s = head.solid
    c, n, z, r = s.centres, s.units, s.centres[:, 2], np.hypot(s.centres[:, 0], s.centres[:, 1])
    heat = {}
    for k in ("full", "cruise"):
        heat[k], said = head.temperature((gas[k]["film_W_m2K"], gas[k]["gas_K"]), PORT[k], (PUMP[k]/PUMP["full"])**.8)
        log(k, said)
    clamp = np.zeros(len(c))
    studs = [np.hypot(c[:, 0]-x, c[:, 1]-y) for x in (STUD_X, -STUD_X) for y, _ in NUTS]
    for d, height in zip(studs, [h for _ in range(2) for _, h in NUTS]):
        seat = (d < 10) & (abs(z-height) < .02) & (n[:, 2] > .9)
        assert seat.sum() > 3, "a stud's nut has no seat at the height given"
        clamp[seat] = STUD/s.normals[seat, 2].sum()
    # The gasket carries the clamping force on the bore's bead, on the pads round the studs, or on both: fatigue.py shares it
    below = {"bead": (abs(z) < .01) & (r > 38.4) & (r < 43.5), "pads": (abs(z) < .01) & (np.min(studs, axis=0) < 9.5)}
    push = np.pi*SEAL**2*PRESSURE
    chamber = np.where(head.chamber, push/-s.normals[head.chamber, 2].sum(), 0)     # raised a little to push on the whole bore

    def on(where, force):
        return s.pressure(np.where(where, force/-s.normals[where, 2].sum(), 0))
    loads, taken = {}, {}
    for k, where in below.items():
        loads["clamp_"+k] = s.pressure(clamp) + on(where, 4*STUD)
        loads["gas_"+k] = s.pressure(chamber) - on(where, push)
    # The load at the bore's edge is highest towards +y and -y and lowest between: a pattern that adds nothing in all
    turn = np.arctan2(c[:, 1], c[:, 0])
    swing = np.where(below["bead"], np.cos(2*(turn-HIGHEST)), 0)
    loads["clamp_uneven"] = s.pressure(swing*4*STUD/-s.normals[below["bead"], 2].sum())
    for k, t in heat.items():
        loads[k], taken[k] = head.expansion(t)
    # Three points that only stop the head drifting
    solver = solver_for(s, (((-STUD_X, STUD_Y, 45), "xyz"), ((STUD_X, STUD_Y, 45), "yz"), ((-STUD_X, -STUD_Y, 49), "z")))
    result = {}
    for k, force in loads.items():
        moved, steps = solver.solve(force)
        stress, left = s.stress(moved), (solver.K @ moved - force)[solver.pins]
        if k in taken:
            stress = stress - taken[k][:, None, None]*np.eye(3)
        result["S_"+k] = stress.astype("f4")
        log(k, "solved in", steps, "steps; force on the held points, N", np.round(left, 1))
    corner, skin, region = np.zeros(s.count, bool), np.zeros(s.count, bool), np.zeros(s.count, int)
    corner[s.tets[:, :4]] = True
    skin[s.faces] = True
    for i, m in enumerate((head.wet, head.port, head.chamber), 1):
        region[np.unique(s.faces[m])] = i
    use = corner & skin                             # stress exists at corner nodes only
    doubtful = np.zeros(s.count, bool)
    doubtful[s.beside_flat] = True
    np.savez(a.out, stud=STUD, push=push, points=s.points[use], doubtful=doubtful[use], region=region[use], **{"T_"+k: t[use] for k, t in heat.items()}, **{k: v[use] for k, v in result.items()})
