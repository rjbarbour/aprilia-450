#!/usr/bin/env python3
"""Mesh the crank for crank.py, fine at the corners where the crankpin's grooves meet the webs, and along the drillings and grooves.

    python3 tools/strength/crank/crank_mesh.py CRANK.step OUT.msh [size at the corners, mm: 0.35] [size round the balance plugs' holes, mm] [--mouths NAMES SIZE] [--grooves SIZE]

Give the last size for crank.py --press, which looks at the metal round those holes. Without it they are meshed coarsely.

--mouths looks at the edges of the oil holes, for crank.py --mouths: NAMES is any of pin (where the holes leave the crankpin), inside
(where they meet the drillings in it), far and near (the two ends of each hole across a main journal, away from the crankpin and toward it),
and wall (the metal between each drilling and the crankpin's groove).
--grooves gives the element size where the grooves round the main journals have their lowest factors, on the side toward the crankpin.

The shaft beyond 72 mm from the centre plane is cut off. The script stops if the volume of the elements
is more than 0.1% off the part's. Until issue #299 the oil drillings and the grooves round the main journals had elements larger than
themselves, which put the volume 0.5% too high and the lowest fatigue factor about 0.2 too high. Needs gmsh.
"""
import math
import sys
from pathlib import Path

import gmsh
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sizes import MOUTHS  # noqa: E402

CORNERS = [(-22, -2.5, 7), (22, -2.5, 7)]      # the two places with the lowest factors, mm
MAIN = [(-33.5, 0, 19.4), (33.5, 0, 19.4)]      # the lowest places in the grooves round the main journals, mm
DRILLING, GROOVE, OFF = 1.2, 1.6, .001           # element size along the drillings and in the grooves, mm; most the volume may be off

if __name__ == "__main__":
    mouths, walls, spot = [], [], None
    if "--mouths" in sys.argv:
        i = sys.argv.index("--mouths")
        names, spot = sys.argv[i+1].split(","), float(sys.argv[i+2])
        mouths, walls = [p for name in names for p in MOUTHS[name]], MOUTHS["wall"] if "wall" in names else []
        del sys.argv[i:i+3]
    groove = None
    if "--grooves" in sys.argv:
        i = sys.argv.index("--grooves")
        groove = float(sys.argv[i+1])
        del sys.argv[i:i+2]
    step, out, fine = sys.argv[1], sys.argv[2], float((sys.argv[3:] or [.35])[0])
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 4)
    occ, mesh = gmsh.model.occ, gmsh.model.mesh
    solids = [s for s in occ.importShapes(step) if s[0] == 3]
    solids, _ = occ.intersect(solids, [(3, occ.addBox(-72, -500, -500, 144, 1000, 1000))])
    occ.synchronize()

    def field(kind, **values):
        f = mesh.field.add(kind)
        for name, value in values.items():
            (mesh.field.setNumbers if isinstance(value, list) else mesh.field.setNumber)(f, name, value)
        return f
    sizes = [field("Ball", Radius=1.5, Thickness=25, VIn=fine, VOut=9, XCenter=x, YCenter=y, ZCenter=z) for x, y, z in CORNERS]
    if groove:
        sizes += [field("Ball", Radius=3, Thickness=12, VIn=groove, VOut=9, XCenter=x, YCenter=y, ZCenter=z) for x, y, z in MAIN]
    box = {t: np.array(gmsh.model.getBoundingBox(2, t)) for _, t in gmsh.model.getEntities(2)}
    drillings = [t for t in box if gmsh.model.getType(2, t) == "Cylinder" and (box[t][3:]-box[t][:3]).min() < 5]
    grooves = [t for t in box if gmsh.model.getType(2, t) in ("Torus", "Surface of Revolution", "Unknown")]
    assert len(drillings) > 5 and len(grooves) > 3, "the drillings or the grooves were not found"
    for faces, size in ((drillings, DRILLING), (grooves, GROOVE)):
        near = field("Distance", SurfacesList=faces, Sampling=60)
        sizes.append(field("Threshold", InField=near, SizeMin=size, SizeMax=9, DistMin=.3, DistMax=22))
    if sys.argv[4:]:
        holes = [t for _, t in gmsh.model.getEntities(2) if gmsh.model.getType(2, t) != "Plane" and gmsh.model.getBoundingBox(2, t)[5] < -30
                 and gmsh.model.getBoundingBox(2, t)[5]-gmsh.model.getBoundingBox(2, t)[2] > 10]
        assert holes, "no plug holes found"
        near = field("Distance", SurfacesList=holes, Sampling=60)
        sizes.append(field("Threshold", InField=near, SizeMin=float(sys.argv[4]), SizeMax=9, DistMin=1.5, DistMax=20))
    if mouths:
        def close(t):
            """An edge of one of the mouths: a small one, within 5 mm of it."""
            low, high = np.split(np.array(gmsh.model.getBoundingBox(1, t)), 2)
            return any(math.dist((low+high)/2, p) < 5 for p in mouths) and (high-low).max() < 9
        sizes += [field("Ball", Radius=3, Thickness=14, VIn=spot, VOut=9, XCenter=x, YCenter=y, ZCenter=z) for x, y, z in walls]
        near = field("Distance", CurvesList=[t for _, t in gmsh.model.getEntities(1) if close(t)], Sampling=40)
        sizes.append(field("Threshold", InField=near, SizeMin=spot, SizeMax=9, DistMin=spot*2, DistMax=16))
    mesh.field.setAsBackgroundMesh(field("Min", FieldsList=sizes))
    for name, value in {"MeshSizeMax": 10, "MeshSizeMin": min(fine, spot or fine, groove or fine)*.7, "MeshSizeFromCurvature": 0, "MeshSizeExtendFromBoundary": 0, "MeshSizeFromPoints": 0, "Algorithm3D": 10, "Algorithm": 6}.items():
        gmsh.option.setNumber("Mesh." + name, value)
    mesh.generate(3)
    mesh.setOrder(2)
    drawn = sum(occ.getMass(*s) for s in solids)
    points, weights = mesh.getIntegrationPoints(11, "Gauss2")
    meshed = mesh.getJacobians(11, points)[1].reshape(-1, len(weights)) @ weights
    print(f"volume {meshed.sum():,.0f} mm3, {drawn:,.0f} drawn: {meshed.sum()/drawn-1:+.2%}")
    if abs(meshed.sum()/drawn-1) > OFF:
        sys.exit("The elements are too large for the part's shape")
    print("nodes", mesh.getNodes()[0].size)
    gmsh.model.addPhysicalGroup(3, [t for _, t in solids], 1)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    gmsh.option.setNumber("Mesh.Binary", 1)
    gmsh.write(out)
