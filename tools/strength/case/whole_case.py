#!/usr/bin/env python3
"""Stress everywhere in the two case halves for a unit of each load, for finding metal that carries little.

    python3 tools/strength/case/whole_case.py CASE.msh OUT.npz

CASE.msh comes from mesh.py. unit_loads.py keeps the stress only near the bearings and the mounts; this script keeps it at the
corner of every element. Loads: those of unit_loads.py, both sets, the studs of each cylinder tightened with 10 kN in all, and the
gearbox at full torque in first and in second gear, from tools/duty. A mesh of 700,000 nodes takes about 35 minutes on four cores and 8 GB. Each finished load is
kept in OUT.npz.<load>.npz, so a stopped run carries on from there; delete those files after changing the mesh. everywhere.py
reads the result.

Units: mm, N, MPa.
"""
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1] / "duty")]
import duty  # noqa: E402
from sizes import SIZE, parameter  # noqa: E402
from unit_loads import EDGES, GAUSS, MODULUS, POISSON, Loads, Solver, log, read, stiffness  # noqa: E402

OUT, MAIN = [parameter("case_left", k) for k in ("out_y", "out_z")], [SIZE["main_y"], SIZE["main_z"]]
# Gearbox bearings: y, z, radius and the x limits of each seat, from cases.py
SEATS = {"outL": (*OUT, 26, 54, 71), "outR": (*OUT, 23.5, -54, -37), "shL": (*MAIN, SIZE["input_left_d"] / 2, 37, 40 + SIZE["input_left_w"]), "shR": (*MAIN, 26, -56, -37)}
CRANK = 47., -47.           # the middles of the main bearings, x
FULL = 47.5                 # N m at the crank, the upper torque estimate of tools/loadcases
GEARS = 1, 2                # first gear loads the seats of the clutch side most, and second gear the input shaft's left seat (tools/duty)


def gearbox(loads, gear):
    """The chain, one pair of gears and the primary gears pushing on the gearbox and main bearings at full torque. No shock factor."""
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
            return np.c_[np.zeros(len(p)), np.maximum(r @ force, 0)[:, None]*r]       # a warm seat grows away from the ring, which can then only push
        f = loads.surface(seat[name], traction)
        return f*np.linalg.norm(force)**2/(f.sum(0)[1:] @ force)

    def shaft(names, forces, bearings):
        left, right = bearings
        on_left = sum(force*(x - right) for force, x in forces)/(left - right)
        return push(names[0], on_left) + push(names[1], sum(force for force, _ in forces) - on_left)
    held = duty.shaft_forces(gear, FULL, duty.FINAL_DRIVES["chosen"][0])
    primary, plane = held["main"][0][1]
    return loads.balanced(shaft(("outL", "outR"), *held["out"]) + shaft(("shL", "shR"), *held["main"]) + shaft(("mainL", "mainR"), [(-primary, plane)], CRANK))


if __name__ == "__main__":
    mesh, out = sys.argv[1:3]
    lam, mu = MODULUS*POISSON/((1+POISSON)*(1-2*POISSON)), MODULUS/(2*(1+POISSON))
    x, tets, grad, weight = read(mesh)
    count, volume = len(x), weight.sum(1)
    starts, columns, data, unique = stiffness(tets, grad, weight, lam, mu, count)
    loads = Loads(x, tets, weight)
    forces = loads.all(1e4) | loads.mounts(1e4) | loads.clamp(1e4) | {f"drive_{gear}": gearbox(loads, gear) for gear in GEARS}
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
