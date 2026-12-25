#!/usr/bin/env python3
"""Mesh the crank for crank.py, fine at the corners where the crankpin's grooves meet the webs.

    python3 tools/strength/crank/crank_mesh.py CRANK.step OUT.msh [size at the corners, mm: 0.35] [size round the balance plugs' holes, mm] [--mouths NAMES SIZE]

Give the last size for crank.py --press, which looks at the metal round those holes. Without it they are meshed coarsely.

--mouths looks at the edges of the oil holes, for crank.py --mouths: NAMES is any of pin (where the holes leave the crankpin), inside
(where they meet the drillings in it), far and near (the two ends of each hole across a main journal, away from the crankpin and toward it).

The shaft beyond 72 mm from the centre plane is cut off. Needs gmsh.
"""
import math
import sys

from pathlib import Path

import gmsh

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sizes import MOUTHS  # noqa: E402

CORNERS = [(-22, -2.5, 7), (22, -2.5, 7)]      # the two places with the lowest factors, mm

if __name__ == "__main__":
    mouths, spot = [], None
    if "--mouths" in sys.argv:
        i = sys.argv.index("--mouths")
        mouths, spot = [p for name in sys.argv[i+1].split(",") for p in MOUTHS[name]], float(sys.argv[i+2])
        walls = MOUTHS["wall"] if "wall" in sys.argv[i+1] else []
        del sys.argv[i:i+3]
    step, out, fine = sys.argv[1], sys.argv[2], float((sys.argv[3:] or [.35])[0])
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 4)
    occ, mesh = gmsh.model.occ, gmsh.model.mesh
    solids = [s for s in occ.importShapes(step) if s[0] == 3]
    solids, _ = occ.intersect(solids, [(3, occ.addBox(-72, -500, -500, 144, 1000, 1000))])
    occ.synchronize()
    edges = []                                 # the web edges above the crank axis, 18.5 to 24.5 mm from the centre plane
    for _, t in gmsh.model.getEntities(1):
        box = gmsh.model.getBoundingBox(1, t)
        low, high = sorted((abs(box[0]), abs(box[3])))
        if 18.5 < low and high < 24.5 and box[2] > -5:
            edges.append(t)

    def field(kind, **values):
        f = mesh.field.add(kind)
        for name, value in values.items():
            (mesh.field.setNumbers if isinstance(value, list) else mesh.field.setNumber)(f, name, value)
        return f
    sizes = [field("Ball", Radius=4, Thickness=14, VIn=fine, VOut=11, XCenter=x, YCenter=y, ZCenter=z) for x, y, z in CORNERS]
    if sys.argv[4:]:
        holes = [t for _, t in gmsh.model.getEntities(2) if gmsh.model.getType(2, t) == "Cylinder" and gmsh.model.getBoundingBox(2, t)[5] < -30
                 and gmsh.model.getBoundingBox(2, t)[5]-gmsh.model.getBoundingBox(2, t)[2] > 10]
        assert holes, "no plug holes found"
        near = field("Distance", SurfacesList=holes, Sampling=60)
        sizes.append(field("Threshold", InField=near, SizeMin=float(sys.argv[4]), SizeMax=9, DistMin=1.5, DistMax=20))
    if mouths:
        def close(t, size):
            """The mouth's own faces and edges: small ones, within 5 mm of it."""
            box = gmsh.model.getBoundingBox(size, t)
            middle = [(box[k]+box[k+3])/2 for k in range(3)]
            return any(math.dist(middle, p) < 5 for p in mouths) and max(box[k+3]-box[k] for k in range(3)) < 9
        sizes += [field("Ball", Radius=3, Thickness=14, VIn=spot, VOut=11, XCenter=x, YCenter=y, ZCenter=z) for x, y, z in walls]
        near = field("Distance", CurvesList=[t for _, t in gmsh.model.getEntities(1) if close(t, 1)], Sampling=40)
        sizes.append(field("Threshold", InField=near, SizeMin=spot, SizeMax=9, DistMin=spot*2, DistMax=16))
    away = field("Distance", CurvesList=edges, Sampling=60)
    sizes.append(field("Threshold", InField=away, SizeMin=4 if mouths else 1.8, SizeMax=8, DistMin=1, DistMax=22))
    mesh.field.setAsBackgroundMesh(field("Min", FieldsList=sizes))
    for name, value in {"MeshSizeMax": 11, "MeshSizeMin": min(fine, spot or fine)*.8, "MeshSizeFromCurvature": 0, "MeshSizeExtendFromBoundary": 1, "Algorithm3D": 10, "Algorithm": 6}.items():
        gmsh.option.setNumber("Mesh." + name, value)
    mesh.generate(3)
    mesh.setOrder(2)
    print("nodes", mesh.getNodes()[0].size)
    gmsh.model.addPhysicalGroup(3, [t for _, t in solids], 1)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    gmsh.option.setNumber("Mesh.Binary", 1)
    gmsh.write(out)
