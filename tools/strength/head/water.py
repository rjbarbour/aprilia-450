#!/usr/bin/env python3
"""The coolant inside one head and its gasket openings, as a closed surface for the flow simulation.

    python3 tools/strength/head/water.py HEAD.step DRY.step water.stl

HEAD.step is the head as drawn. DRY.step is the same head without its coolant space: model/checks/headwater.py makes that
copy as model/scratch/headwater_dry, and the 3D Builds command exports it. The coolant is the difference between them. The
openings are those of model/source/head_gasket.part: two slots on one side and three vents on the other. Needs gmsh.
"""
import math
import sys
from pathlib import Path

import gmsh

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sizes import SIZE  # noqa: E402

THICK = SIZE["gasket"]
SLOTS = ([(0, 0), (70, -30), (70, -2)], [(0, 0), (70, 2), (70, 45)])       # each cut from the ring from 44.5 to 48 mm radius. wall_film.npz was made
# with the slots of version 1798156838-e9d7, 1% larger in all and up to 3 mm nearer the inlet side
VENTS, VENT_RADIUS, VENT_AT = ((-15, 1), (-15, -1), (-66, -1)), 1.5, 46.25  # degrees from the -x side, and which side

if __name__ == "__main__":
    head, dry, out = sys.argv[1:4]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    water, _ = occ.cut(occ.importShapes(dry), occ.importShapes(head))
    water = sorted(water, key=lambda s: -occ.getMass(*s))
    print("coolant, mm3:", round(occ.getMass(*water[0])), "; other scraps left out:", [round(occ.getMass(*s)) for s in water[1:8]])
    occ.remove(water[1:], True)
    openings = []
    for corners in SLOTS:
        ring, _ = occ.cut([(3, occ.addCylinder(0, 0, -THICK, 0, 0, THICK, 48))], [(3, occ.addCylinder(0, 0, -THICK, 0, 0, THICK, 44.5))])
        points = [occ.addPoint(x, y, -THICK) for x, y in corners]
        lines = [occ.addLine(p, points[(i+1) % len(points)]) for i, p in enumerate(points)]
        wedge = [s for s in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(lines)]))], 0, 0, THICK) if s[0] == 3]
        openings += occ.intersect(ring, wedge)[0]
    for angle, side in VENTS:
        a = math.radians(abs(angle))
        openings.append((3, occ.addCylinder(-VENT_AT*math.cos(a), side*VENT_AT*math.sin(a), -THICK, 0, 0, THICK, VENT_RADIUS)))
    print("gasket openings, mm2:", [round(occ.getMass(*s)/THICK, 1) for s in openings])
    whole, _ = occ.fuse(water[:1], openings)
    occ.synchronize()
    whole = [s for s in whole if s[0] == 3]
    patches = {"inlet_slots": [], "inlet_vents": [], "outlet": [], "walls": []}
    for _, face in gmsh.model.getBoundary(whole[:1], oriented=False):
        low_x, _, _, high_x, _, high_z = gmsh.model.getBoundingBox(2, face)
        if high_z < -THICK + .05:
            patches["inlet_slots" if low_x > 0 else "inlet_vents"].append(face)
        else:
            patches["outlet" if high_x < -75.9 else "walls"].append(face)
    for name, faces in patches.items():
        gmsh.model.setPhysicalName(2, gmsh.model.addPhysicalGroup(2, faces), name)
        print(name, len(faces), "faces,", round(sum(occ.getMass(2, f) for f in faces), 1), "mm2")
    for name, value in {"MeshSizeMax": 2, "MeshSizeMin": .3, "MeshSizeFromCurvature": 24, "StlOneSolidPerSurface": 2}.items():
        gmsh.option.setNumber("Mesh." + name, value)
    gmsh.model.mesh.generate(2)
    gmsh.write(out)
