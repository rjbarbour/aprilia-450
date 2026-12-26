#!/usr/bin/env python3
"""Two checks of the method: a plain bar with known frequencies, and the engine as one rigid body on its mounts.

    python3 tools/resonance/check.py WORK

WORK is the folder that engine.py filled. The bar is 300 x 40 x 10 mm of aluminium, free at both ends.
"""
import math
import pathlib
import sys

import gmsh
import numpy as np
import scipy.linalg as la
import scipy.sparse.linalg as sl

import engine as en
import fem
import report

work = pathlib.Path(sys.argv[1]).resolve()
fem.same_inputs(work)
gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 0)
gmsh.model.occ.addBox(0, 0, 0, 300, 40, 10)
gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", 14)
gmsh.model.mesh.generate(3)
gmsh.model.mesh.setOrder(2)
gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
gmsh.write(str(work / "bar.msh"))
gmsh.finalize()
x, t = fem.read(work / "bar.msh")
e, nu, density = 72000, 0.33, 2.7e-9
k, m, _ = fem.matrices(x, t, e, nu, density)
f = np.sqrt(np.abs(np.sort(sl.eigsh(k, 12, m, sigma=-1e5, return_eigenvectors=False)))) / 2 / math.pi
thin = math.sqrt(e / density) * 10 / 300 ** 2 / math.sqrt(12) / 2 / math.pi
known = [thin * b ** 2 for b in (4.73004, 7.85320, 10.99561)]
for want in known:      # slender-bar formula, which leaves out shear and so reads slightly high for the higher shapes
    got = f[np.argmin(abs(f - want))]
    print(f"bar: formula {want:.0f} Hz, this method {got:.0f} Hz, {100 * (got / want - 1):+.1f}%")
    assert abs(got / want - 1) < 0.02

# the repeated stress, on 40 stress histories whose signs and timing differ, against trying every pair of moments
rng, turn = np.random.default_rng(1), np.exp(1j * np.outer(np.arange(1, 6), np.linspace(0, 2 * math.pi, 96, False)))
six = ((rng.normal(size=(40, 6, 5)) + 1j * rng.normal(size=(40, 6, 5))) @ turn).real


def von_mises(s):
    return math.sqrt(((s[0] - s[1]) ** 2 + (s[1] - s[2]) ** 2 + (s[0] - s[2]) ** 2) / 2 + 3 * (s[3:] ** 2).sum())


slow = [max(von_mises(s[:, i] - s[:, j]) for i in range(96) for j in range(i)) / 2 for s in six]
quick, _ = report.half_range(report.five(six), np.ones(40), leave=0.5)
print(f"repeated stress: every pair {max(slow):.3f}, this method {quick:.3f}")
assert abs(quick / max(slow) - 1) < 1e-6
push_pull = np.zeros((1, 6, 96))       # equal and opposite stresses in two directions: the answer is the square root of 3
push_pull[0, 0], push_pull[0, 1] = np.cos(np.linspace(0, 2 * math.pi, 96, False)), -np.cos(np.linspace(0, 2 * math.pi, 96, False))
quick, _ = report.half_range(report.five(push_pull), np.ones(1), leave=0.5)
assert abs(quick / math.sqrt(3) - 1) < 1e-6

# a force of constant size that turns once in a cycle: half its largest change is that size
angle = np.linspace(0, 2 * math.pi, 96, False)
assert abs(report.half_change(np.array([[np.cos(angle), np.sin(angle)]]))[0] - 1) < 1e-9

text = (work / "bodies.txt").read_text(encoding="utf-8")
bodies = {k: v for k, v in en.body_list(text).items() if not en.ON_RUBBER.fullmatch(k)}        # what engine.py counts
sides = en.body_list(text, sizes=True)
total = sum(g for _, g in bodies.values()) * 1e-6
centre = sum(p * g for p, g in bodies.values()) * 1e-6 / total
turning = np.zeros((3, 3))
for name, (p, g) in bodies.items():      # each body as a solid box of its own size and mass
    r, b = p - centre, sides[name] ** 2
    turning += g * 1e-6 * ((r @ r) * np.eye(3) - np.outer(r, r) + np.diag(b.sum() - b) / 12)
small = dict(np.load(en.HERE / "engine-modes.npz"))
for stiffness in (5000, 10000):
    spring = np.zeros((6, 6))
    for n in report.LUGS:
        r = small["places"][list(small["names"]).index(n)] - centre
        a = np.hstack([np.eye(3), -np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])])
        spring += stiffness * a.T @ a
    rigid = np.sqrt(la.eigh(spring, la.block_diag(total * np.eye(3), turning), eigvals_only=True)) / 2 / math.pi
    print(f"{stiffness / 1e3:g} kN/mm at each lug, Hz: one rigid body", rigid.round(), "; this method", report.Mounted(small, stiffness).f[:6].round())
