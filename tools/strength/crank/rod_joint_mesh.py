#!/usr/bin/env python3
"""Mesh half the rod and half its cap, x > 0, as two bodies that touch at the joint but share no nodes, for rod_joint.py.

    python3 tools/strength/crank/rod_joint_mesh.py ROD.step CAP.step OUT.msh [largest element, mm: 3.5] [at every edge: 1.2] [at the bolt pockets' corners: 0.25]

The nodes on the two sides of the joint lie at the same points. Needs gmsh.
"""
import sys
from pathlib import Path

import gmsh
import meshio
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sizes import parameter  # noqa: E402

# the middle of the round corner between each bolt pocket and its seat, nearest the big-end bore, mm
CORNERS = [(0, s*(parameter("rod", "bolt_y")-parameter("rod", "pocket_r")+.3*parameter("rod", "pocket_corner")), parameter("rod", "seat_z")-.3*parameter("rod", "pocket_corner")) for s in (1, -1)]

if __name__ == "__main__":
    size, edge, corner = [float(v) for v in sys.argv[4:]] + [3.5, 1.2, .25][len(sys.argv)-4:]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 4)
    occ, mesh = gmsh.model.occ, gmsh.model.mesh
    halves = [occ.intersect([s for s in occ.importShapes(step) if s[0] == 3], [(3, occ.addBox(0, -500, -500, 500, 1000, 1000))])[0] for step in sys.argv[1:3]]
    solids = [s for s in occ.fragment(*halves)[0] if s[0] == 3]
    occ.synchronize()
    assert len(solids) == 2, "expected the rod and the cap"

    def field(kind, **values):
        f = mesh.field.add(kind)
        for name, value in values.items():
            (mesh.field.setNumbers if isinstance(value, list) else mesh.field.setNumber)(f, name, value)
        return f
    near = field("Distance", CurvesList=[t for _, t in gmsh.model.getEntities(1)], Sampling=60)
    sizes = [field("Threshold", InField=near, SizeMin=edge, SizeMax=size, DistMin=edge, DistMax=3.5*size)]
    sizes += [field("Ball", Radius=8*corner, Thickness=6, VIn=corner, VOut=size, XCenter=x, YCenter=y, ZCenter=z) for x, y, z in CORNERS]
    mesh.field.setAsBackgroundMesh(field("Min", FieldsList=sizes))
    for name, value in {"MeshSizeMax": size, "MeshSizeMin": corner, "MeshSizeFromCurvature": 24, "MeshSizeExtendFromBoundary": 0, "MeshSizeFromPoints": 0, "Algorithm3D": 10}.items():
        gmsh.option.setNumber("Mesh." + name, value)
    mesh.generate(3)
    mesh.setOrder(2)
    gmsh.model.addPhysicalGroup(3, [t for _, t in solids], 1)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    gmsh.option.setNumber("Mesh.Binary", 1)
    gmsh.write(sys.argv[3])

    # Give the cap its own nodes on the joint
    read = meshio.read(sys.argv[3])
    points, tets = read.points, np.vstack([b.data for b in read.cells if b.type == "tetra10"])
    in_cap = points[tets[:, :4]].mean(1)[:, 2] < 0
    shared = np.intersect1d(tets[in_cap], tets[~in_cap])
    own = np.arange(len(points))
    own[shared] = len(points) + np.arange(len(shared))
    tets[in_cap] = own[tets[in_cap]]
    points = np.vstack([points, points[shared]])
    meshio.write(sys.argv[3], meshio.Mesh(points, [("tetra10", tets)]), file_format="gmsh22")
    print("nodes", len(points), "of which on the joint", 2*len(shared))
