#!/usr/bin/env python3
"""How readily heat passes from each piece of the head's coolant wall into the coolant, from the finished flow simulation.

    python3 tools/strength/head/wall_film.py FLOW_FOLDER TIME OUT.npz        for example: ... flow 800 wall_film.npz

Uses the turbulence beside the wall and Jayatilleke's wall function. OUT.npz holds, for each wall face: its place in mm in the
head's axes, its outward normal, the film in W/m2K and its area in mm2. FLOW_FOLDER must hold ASCII files.
"""
import re
import sys

import numpy as np

DENSITY, HEAT, VISCOSITY, PR = 1010., 3700., .78e-6, 7.   # coolant at about 95 C: recalled
PR_TURBULENT, KAPPA, E, C_MU = .85, .41, 9.8, .09
AWAY, CONDUCTIVITY = 3e-3, .6                             # the film is taken against the coolant 3 mm from the wall


def numbers(text):
    return np.array(re.sub(r"[()]", " ", text).split(), float)


def listed(path):
    """The text of the one list in a mesh file."""
    text = open(path).read()
    text = text[text.index("}")+1:]
    return text[re.search(r"\n(\d+)\s*\n?\(", text).end():text.rindex("\n)")]


if __name__ == "__main__":
    case, when, out = sys.argv[1:4]
    mesh = case + "/constant/polyMesh/"

    def field(name, size=1):
        text = open(f"{case}/{when}/{name}").read()
        text = text[text.index("internalField"):]
        text = text[re.search(r"\n(\d+)\s*\n\(", text).end():]
        values = numbers(text[:text.index("\n)")])
        return values.reshape(-1, size) if size > 1 else values

    points = numbers(listed(mesh+"points")).reshape(-1, 3)
    faces = [np.array(a.split(), int) for a in re.findall(r"\d+\(([^)]*)\)", listed(mesh+"faces"))]
    owner, neighbour = (numbers(listed(mesh+n)).astype(int) for n in ("owner", "neighbour"))
    middle = np.array([points[f].mean(0) for f in faces])
    cell, share = np.zeros((owner.max()+1, 3)), np.zeros(owner.max()+1)
    for cells, at in ((owner, middle), (neighbour, middle[:len(neighbour)])):
        np.add.at(cell, cells, at)
        np.add.at(share, cells, 1)
    cell /= share[:, None]

    def area(face):
        p = points[face]
        return sum((np.cross(p[i]-p[0], p[i+1]-p[0]) for i in range(1, len(p)-1)), np.zeros(3))/2
    patches = re.findall(r"(\w+)\s*\{[^}]*?nFaces\s+(\d+);\s*startFace\s+(\d+);", open(mesh+"boundary").read())
    k, u, p = field("k"), field("U", 3), field("p")
    jump = 9.24*((PR/PR_TURBULENT)**.75 - 1)*(1 + .28*np.exp(-.007*PR/PR_TURBULENT))
    for name, count, start in patches:
        some = slice(int(start), int(start)+int(count))
        vector, own = np.array([area(f) for f in faces[some]]).reshape(-1, 3), owner[some]
        size = np.linalg.norm(vector, axis=1)
        if not name.endswith("walls"):
            if len(size):
                flow = (u[own]*vector).sum()
                print(name, "%.1f mm2, flow %.2f l/min, pressure %.2f kPa" % (size.sum()*1e6, flow*6e4, (p[own]*size).sum()/size.sum()*DENSITY/1e3))
            continue
        normal = vector/size[:, None]
        friction = C_MU**.25*np.sqrt(k[own])
        y = np.maximum(AWAY*friction/VISCOSITY, 1)
        drop = np.minimum(PR*y, PR_TURBULENT*(np.log(E*y)/KAPPA + jump))
        film = np.maximum(DENSITY*HEAT*friction/drop, CONDUCTIVITY/AWAY)       # never below conduction through still coolant
        print(name, "%.0f cm2, film mean %.0f, 10/50/90%% %s W/m2K" % (size.sum()*1e4, (film*size).sum()/size.sum(), np.percentile(film, [10, 50, 90]).round(-2)))
        np.savez_compressed(out, at=(middle[some]*1000).round(2).astype("f4"), out=normal.round(2).astype("f4"), h=film.round(0).astype("f4"), area=(size*1e6).round(4).astype("f4"))
