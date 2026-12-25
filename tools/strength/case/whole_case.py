#!/usr/bin/env python3
"""Stress everywhere in the two case halves for a unit of each load, for finding metal that carries little.

    python3 tools/strength/case/whole_case.py CASE.msh OUT.npz

CASE.msh comes from mesh.py. unit_loads.py keeps the stress only near the bearings and the mounts; this script keeps it at the
corner of every element. Loads: those of unit_loads.py, both sets, the studs of each cylinder tightened with 10 kN in all, and the
gearbox with 10 kN of chain pull. A mesh of 700,000 nodes takes about 35 minutes on four cores and 8 GB. Each finished load is
kept in OUT.npz.<load>.npz, so a stopped run carries on from there; delete those files after changing the mesh. everywhere.py
reads the result.

Units: mm, N, MPa.
"""
import os
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from unit_loads import EDGES, GAUSS, MODULUS, POISSON, Loads, Solver, log, read, stiffness  # noqa: E402

# Gearbox bearings: y, z, radius and the x limits of each seat, from cases.py. The mainshaft is at (96.45, 14.24)
SEATS = {"outL": (150.2, 30.8, 26, 54, 71), "outR": (150.2, 30.8, 23.5, -54, -37),
         "shL": (96.45, 14.24, 20, 37, 53), "shR": (96.45, 14.24, 26, -56, -37)}
SPROCKET, PRIMARY, FIRST = 102.4, -84., 27.    # x of the output sprocket, the primary gears and first gear
CHAIN = 1e4
R_SPROCKET, R_PINION, R_WHEEL, R_CLUTCH = 38.2, 15.7, 40.55, 70.    # 15 teeth of 5/8 inch pitch; first gear; clutch gear: as the light metal survey of issue #185


def gearbox(loads):
    """The chain, first gear and primary gear pushing on the gearbox and main bearings with a chain pull of 10 kN. Assumes straight teeth, 20 degrees."""
    centre, radial = loads.centre, np.abs(loads.normal[:, 0]) < .3*loads.area
    seat = {}
    for name, (y, z, r, low, high) in SEATS.items():
        seat[name] = (np.abs(np.hypot(centre[:, 1]-y, centre[:, 2]-z) - r) < .4) & (centre[:, 0] > low) & (centre[:, 0] < high) & radial
        assert loads.area[seat[name]].sum() > 1000, name
    seat["mainL"], seat["mainR"] = loads.bore(1), loads.bore(-1)
    axis = {n: np.array([y, z]) for n, (y, z, *_) in SEATS.items()} | {"mainL": np.zeros(2), "mainR": np.zeros(2)}

    def push(name, force):
        def traction(p):
            r = p[:, 1:] - axis[name]
            r /= np.linalg.norm(r, axis=1)[:, None]
            return np.c_[np.zeros(len(p)), (r @ force)[:, None]*r]
        f = loads.surface(seat[name], traction)
        return f*np.linalg.norm(force)**2/(f.sum(0)[1:] @ force)

    def shaft(left, right, x_left, x_right, x, force):
        share = (x - x_right)/(x_left - x_right)
        force = np.array(force, float)
        return push(left, share*force) + push(right, (1-share)*force)
    torque, tan = CHAIN*R_SPROCKET, np.tan(np.radians(20))
    e = axis["shL"] - axis["outL"]
    e /= np.linalg.norm(e)
    first = torque/R_WHEEL*(np.array([-e[1], e[0]]) - e*tan)
    e = -axis["shL"]/np.linalg.norm(axis["shL"])
    primary = torque*R_PINION/R_WHEEL/R_CLUTCH*(np.array([e[1], -e[0]]) - e*tan)
    out, main, crank = ("outL", "outR", 62.5, -45.5), ("shL", "shR", 45, -46), ("mainL", "mainR", 47, -47)
    total = (shaft(*out, SPROCKET, (CHAIN, 0)) + shaft(*out, FIRST, first) + shaft(*main, FIRST, -first)
             + shaft(*main, PRIMARY, primary) + shaft(*crank, PRIMARY, -primary))
    return loads.balanced(total)


if __name__ == "__main__":
    mesh, out = sys.argv[1:3]
    lam, mu = MODULUS*POISSON/((1+POISSON)*(1-2*POISSON)), MODULUS/(2*(1+POISSON))
    x, tets, grad, weight = read(mesh)
    count, volume = len(x), weight.sum(1)
    starts, columns, data, unique = stiffness(tets, grad, weight, lam, mu, count)
    loads = Loads(x, tets, weight)
    forces = loads.all(1e4) | loads.mounts(1e4) | loads.clamp(1e4) | {"drive": gearbox(loads)}
    solver = Solver(x, tets, starts, columns, data, unique)
    corners = tets[:, :4]
    keep = np.unique(corners)
    total = np.bincount(corners.ravel(), np.repeat(volume, 4), count)[keep]
    at_corner = np.linalg.inv(np.array([[1-sum(g), *g] for g in GAUSS]))
    results = {}
    for name, f in forces.items():
        part = f"{out}.{name}.npz"
        if not os.path.exists(part):
            u, steps = solver.solve(f)
            log(name, "steps", steps, "largest movement, mm", np.abs(u).max().round(4), "on the pins, N", (solver.K @ u - f)[solver.pins].round(1))
            h = np.einsum("eqia,eib->eqab", grad, u.reshape(-1, 3)[tets])
            e = (h + h.transpose(0, 1, 3, 2))/2
            s = 2*mu*e
            for c in range(3):
                s[:, :, c, c] += lam*np.trace(e, axis1=2, axis2=3)
            s = np.einsum("iq,eqab->eiab", at_corner, s)
            six = np.stack([np.bincount(corners.ravel(), (s[:, :, a, b]*volume[:, None]).ravel(), count)[keep]/total
                            for a, b in ((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2))], 1).astype("f4")
            np.savez(part, **{name + "_S": six, name + "_u": u.reshape(-1, 3).astype("f4")})
        results.update(np.load(part))
    number = np.zeros(count, int)
    number[keep] = np.arange(len(keep))
    np.savez(out, X=x.astype("f4"), keep=keep, tets=number[corners].astype("i4"), volume=volume.astype("f4"), skin=np.isin(keep, loads.faces),
             **{"bore" + s: np.unique(loads.faces[loads.bore(side)]) for side, s in ((1, "L"), (-1, "R"))}, **results)
    log("written", out)
