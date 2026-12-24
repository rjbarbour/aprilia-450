#!/usr/bin/env python3
"""Mesh the two case halves as one body, finer round the crank.

    python3 tools/strength/case/mesh.py LEFT.step RIGHT.step OUT.msh [--size 9] [--fine 2] [--per-turn 8] [--finest 1]

--size is the element size away from the crank and --fine the size within 36 mm of its axis, in mm. --per-turn is the number
of elements in a full circle of a curved face, which sets the size at fillets; --finest is the least size allowed there.
The joint between the halves is meshed as solid metal. Needs gmsh.
"""
import argparse

import gmsh

if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    for name in ("left", "right", "out"):
        ask.add_argument(name)
    for name, default in (("--size", 9.), ("--fine", 2.), ("--per-turn", 8.), ("--finest", 1.)):
        ask.add_argument(name, type=float, default=default)
    a = ask.parse_args()
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 4)
    occ = gmsh.model.occ
    halves = [occ.importShapes(f) for f in (a.left, a.right)]
    _, parts = occ.fragment(*halves)
    occ.synchronize()
    for group, tags in enumerate(parts, 1):
        gmsh.model.addPhysicalGroup(3, [t for d, t in tags if d == 3], group)
    for name, value in {"MeshSizeMax": a.size, "MeshSizeMin": a.finest, "MeshSizeFromCurvature": a.per_turn, "Algorithm3D": 10, "Algorithm": 6}.items():
        gmsh.option.setNumber("Mesh." + name, value)
    near = gmsh.model.mesh.field.add("Cylinder")
    for name, value in dict(Radius=36, VIn=a.fine, VOut=a.size, XAxis=70, YAxis=0, ZAxis=0, XCenter=0, YCenter=0, ZCenter=0).items():
        gmsh.model.mesh.field.setNumber(near, name, value)
    gmsh.model.mesh.field.setAsBackgroundMesh(near)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    print("nodes", gmsh.model.mesh.getNodes()[0].size)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    gmsh.option.setNumber("Mesh.Binary", 1)
    gmsh.write(a.out)
