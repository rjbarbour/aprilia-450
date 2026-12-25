#!/usr/bin/env python3
"""Load that each screw of the joint between the case halves has to clamp, from the unit loads of unit_loads.py.

    python3 tools/strength/case/joint.py CASE.msh UNIT.npz PRESSURES.npz

The two halves were solved as one solid body, so the stress on the plane between them (x = 0) is the load that the joint has
to pass on. Each small piece of that plane is counted with its nearest screw. The report gives, for each screw, the largest
pull that tries to open the joint there and the largest force that tries to slide it, over the cycle and the speeds in
PRESSURES.npz, and the friction that the clamp has left while it is pulled. The stress on one screw's area is taken as even.
A real joint slides and opens a little before that, so these are loads and not a proof that the joint stays shut.
"""
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import walls  # noqa: E402
from unit_loads import MODULUS, POISSON, read  # noqa: E402

SOURCE = HERE.parents[2] / "model/source"
FRICTION = .12                  # aluminium on aluminium with sealant: assumed
CLAMP = {"m6": 8300., "m7": 10700.}     # N, for 10 and 15 N m at a torque factor of 0.2: assumed


def screws():
    """Place (y, z) and size of each joint screw, from the model's source."""
    half, whole = (SOURCE / "case_left.part.txt").read_text(), (SOURCE / "main.asm.txt").read_text()
    at = {int(n): (float(y), float(z)) for n, y, z in re.findall(r"frame joint_screw_(\d+) = place\(origin: \[[-\d.]+, ([-\d.]+), ([-\d.]+)\]", half)}
    size = {int(n): s for n, s in re.findall(r"use case_screw_(\d+) = part\(\"case_screw_(m\d)\.part", whole)}
    return [(n, at[n], size[n]) for n in sorted(at)]


def cut_area(corners):
    """Area and middle of the piece of the plane x = 0 inside each tetrahedron."""
    area, middle = np.zeros(len(corners)), np.zeros((len(corners), 2))
    for e, c in enumerate(corners):
        points = []
        for i in range(4):
            for j in range(i):
                a, b = c[i, 0], c[j, 0]
                if (a > 0) != (b > 0):
                    points.append((c[i] + (c[j] - c[i])*a/(a - b))[1:])
        p = np.array(points)
        middle[e] = p.mean(0)
        q = p[np.argsort(np.arctan2(*(p - middle[e]).T))]
        r = np.roll(q, 1, 0)
        area[e] = abs((q[:, 0]*r[:, 1] - q[:, 1]*r[:, 0]).sum())/2
    return area, middle


if __name__ == "__main__":
    mesh, unit, pressures = sys.argv[1:4]
    x, tets, grad, _ = read(mesh)
    side = x[tets[:, :4], 0]
    some = np.where((side.max(1) > 0) & (side.min(1) <= 0))[0]
    area, middle = cut_area(x[tets[some, :4]])
    grad, tets = grad[some].mean(1), tets[some]
    lam, mu = MODULUS*POISSON/((1 + POISSON)*(1 - 2*POISSON)), MODULUS/(2*(1 + POISSON))
    d, screw = np.load(unit), screws()
    nearest = np.argmin(np.linalg.norm(middle[:, None] - np.array([s[1] for s in screw])[None], axis=2), 1)
    force = {}
    for name in walls.LOADS + ["pressL", "pressR"]:
        h = np.einsum("eia,eib->eab", grad, d[name + "_u"][tets].astype(float))     # h[a, b] = du_b/dx_a
        pull = lam*np.trace(h, axis1=1, axis2=2) + 2*mu*h[:, 0, 0]
        traction = np.stack([pull, mu*(h[:, 0, 1] + h[:, 1, 0]), mu*(h[:, 0, 2] + h[:, 2, 0])], 1)*area[:, None]
        force[name] = np.stack([np.bincount(nearest, traction[:, k], len(screw)) for k in range(3)], 1)
    opens, shell = walls.stretch(d)
    train, geometry = walls.lc.custom_train()
    p = np.load(pressures)
    worst = np.zeros((len(screw), 3))
    worst[:, 2] = 9e9
    sums = {}
    clamp = np.array([CLAMP[s[2]] for s in screw])
    for warm in (0, 100):
        steady = sum(walls.shell_pressure(warm, opens[s], shell)*force["press" + s] for s in "LR")
        for name in p.files:
            history = walls.cycle(train, geometry, p[name], int(name.split("_")[1]))/1e4
            f = np.einsum("lsk,lt->tsk", np.stack([force[k] for k in walls.LOADS]), history) + steady
            slide = np.linalg.norm(f[:, :, 1:], axis=2)
            worst[:, 0] = np.maximum(worst[:, 0], f[:, :, 0].max(0))
            worst[:, 1] = np.maximum(worst[:, 1], slide.max(0))
            worst[:, 2] = np.minimum(worst[:, 2], (FRICTION*(clamp - f[:, :, 0])/slide).min(0))
            sums[warm, name] = np.linalg.norm(f.sum(1)[:, 1:], axis=1).max(), f.sum(1)[:, 0].max()
    slid = max(sums, key=lambda k: sums[k][0])
    print(f"Joint area {area.sum():.0f} mm2; clamp {clamp.sum()/1e3:.0f} kN in all; friction {FRICTION} (assumed). Calculated.")
    print(f"Largest sliding force on the whole joint {sums[slid][0]/1e3:.1f} kN ({slid[1]}, case {slid[0]} K warmer), against {FRICTION*clamp.sum()/1e3:.1f} kN of friction")
    print("screw  size  place y, z        joint area  largest pull  largest slide  clamp    friction over slide, least")
    for i, (n, at, size) in enumerate(screw):
        print(f"{n:5}  {size.upper():4}  {at[0]:7.1f} {at[1]:7.1f}  {area[nearest == i].sum():8.0f} mm2  {worst[i, 0]/1e3:8.2f} kN  {worst[i, 1]/1e3:9.2f} kN  "
              f"{clamp[i]/1e3:5.1f} kN  {worst[i, 2]:8.2f}")
