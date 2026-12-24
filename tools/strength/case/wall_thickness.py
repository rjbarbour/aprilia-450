#!/usr/bin/env python3
"""How thick the metal of a cast part is, and where it is thinner than a foundry's limit.

    python3 tools/strength/case/wall_thickness.py PART.step [limit, mm: 3]

At each point of the surface the thickness is the diameter of the largest ball that touches there and fits in the metal. Only
places with two opposite faces count, so that edges are left out. Drilled and threaded holes are included: the script cannot
tell a cast face from a machined one, and neither can it tell the metal between two holes from a wall. Needs gmsh. About a
minute for a case half.
"""
import sys

import gmsh
import numpy as np
from scipy.spatial import cKDTree

SURFACE, LARGEST = 1.2, 30.                    # triangle size, and the largest ball's radius, mm


def surface(step):
    """The middle, outward normal and area of each triangle on the part's surface."""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(step)
    gmsh.model.occ.synchronize()
    for name, value in {"MeshSizeMax": SURFACE, "MeshSizeMin": .4, "MeshSizeFromCurvature": 20}.items():
        gmsh.option.setNumber("Mesh." + name, value)
    gmsh.model.mesh.generate(2)
    tags, places, _ = gmsh.model.mesh.getNodes()
    x = np.zeros((int(tags.max())+1, 3))
    x[tags] = places.reshape(-1, 3)
    _, _, nodes = gmsh.model.mesh.getElements(2)
    t = x[nodes[0].reshape(-1, 3)]
    middle, normal = t.mean(1), np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])/2
    area = np.linalg.norm(normal, axis=1)
    normal /= area[:, None]
    if (middle*normal).sum(1) @ area < 0:
        normal = -normal
    return middle, normal, area


def thickness(p, n):
    """The thickness at each point, and whether an opposite face sets it."""
    tree, r, live = cKDTree(p), np.full(len(p), LARGEST), np.arange(len(p))
    for _ in range(40):
        d, j = tree.query(p[live] - r[live, None]*n[live])
        q = p[j] - p[live]
        smaller = -(q**2).sum(1)/np.minimum(2*(q*n[live]).sum(1), -1e-9)
        go = (d < r[live]*(1-1e-3) - 1e-3) & (j != live)
        live, new = live[go], smaller[go]
        r[live] = np.maximum(new, 1e-3)
        if not len(live):
            break
    _, j = tree.query(p - r[:, None]*n, k=8)
    return 2*r, np.einsum("nkc,nc->nk", n[j], n).min(1) < -.85


if __name__ == "__main__":
    limit = float((sys.argv[2:] or [3])[0])
    p, n, area = surface(sys.argv[1])
    t, wall = thickness(p, n)
    print("Wall area thinner than each limit, cm2, counting one of its two faces: "
          + ", ".join(f"{b:g} mm {area[wall & (t < b)].sum()/200:.1f}" for b in (2, 2.5, 3, 3.5, 4, 5)))
    thin = np.where(wall & (t < limit))[0]
    near, used = cKDTree(p[thin]), np.zeros(len(thin), bool)
    print(f"Places thinner than {limit:g} mm, thinnest first, each 25 mm2 or more")
    for a in np.argsort(t[thin]):
        if not used[a]:
            here = np.array(near.query_ball_point(p[thin[a]], 12))
            here = here[~used[here]]
            used[here] = True
            size = area[thin[here]].sum()/2
            if size > 25:
                print(f"  {t[thin[a]]:.2f} mm at {p[thin[a]].round(0).astype(int).tolist()}, {size:.0f} mm2")
