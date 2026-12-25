#!/usr/bin/env python3
"""Mesh half the rod and its cap, x > 0, as one piece for rod.py.

    python3 tools/strength/crank/rod_mesh.py OUT.msh SIZE FINEST PER_TURN ROD.step CAP.step

SIZE is the largest element and FINEST the smallest, in mm; PER_TURN is the number of elements in a full circle. Needs gmsh.
"""
import sys

import gmsh

if __name__ == "__main__":
    out, size, finest, per_turn = sys.argv[1], *map(float, sys.argv[2:5])
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 4)
    occ, solids = gmsh.model.occ, []
    for step in sys.argv[5:]:
        # each part is halved before they are joined: halving the joined body lost the original engine's rod altogether
        solids += occ.intersect([s for s in occ.importShapes(step) if s[0] == 3], [(3, occ.addBox(0, -500, -500, 500, 1000, 1000))])[0]
    if len(solids) > 1:
        solids, _ = occ.fuse(solids[:1], solids[1:])
    occ.synchronize()
    if not [t for d, t in solids if d == 3]:
        raise SystemExit("no solid is left to mesh")
    gmsh.model.addPhysicalGroup(3, [t for d, t in solids if d == 3], 1)
    for name, value in {"MeshSizeMax": size, "MeshSizeMin": finest, "MeshSizeFromCurvature": per_turn, "Algorithm3D": 10}.items():
        gmsh.option.setNumber("Mesh." + name, value)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    print(len(solids), "solids, nodes", gmsh.model.mesh.getNodes()[0].size)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    gmsh.option.setNumber("Mesh.Binary", 1)
    gmsh.write(out)
