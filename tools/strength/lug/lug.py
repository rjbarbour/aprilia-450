#!/usr/bin/env python3
"""The load that an upper frame mount lug carries at a fatigue factor of 1.5, in each direction.

    python3 tools/strength/lug/lug.py CASE_HALF.step left|right [element size at the lug, mm: 1.6]

The piece of the case half round the lug is cut out and held where it was cut. A load of 1 kN is on the bolt hole. The load is
taken to reverse fully, against an assumed fatigue strength. Solve every shape on several element sizes, because the highest
stress is at a corner and depends on the mesh. Needs gmsh, numpy, scipy and pypardiso.
"""
import re
import sys
from pathlib import Path

import gmsh
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "model/checks"))
import small_solve  # noqa: E402

ALLOWED = 52.5/1.5                             # A356-T6 fatigue strength (assumed) over the target factor (assumed), MPa
CUT = dict(x=8, front=-100, rear=25, low=85)   # the piece kept, mm in the engine's axes
AROUND = 11                                    # stress within this of the hole's centre is left out, mm


def mount(name):
    """The hole's place, from the case half's own source."""
    text = (ROOT / "model/source/case_left.part.txt").read_text()
    return float(re.search(rf"param {name}: length = ([-\d.]+)", text).group(1))


if __name__ == "__main__":
    step, side = sys.argv[1], {"left": 1, "right": -1}[sys.argv[2]]
    fine = float((sys.argv[3:] or [1.6])[0])
    y0, z0 = mount("top_y"), mount("top_z")
    read, occ = gmsh.model.occ.importShapes, gmsh.model.occ

    def cut(path):
        box = occ.addBox(CUT["x"] if side > 0 else -100, CUT["front"], CUT["low"], 92, CUT["rear"]-CUT["front"], 120)
        return occ.intersect(read(path), [(3, box)])[0]
    occ.importShapes = cut                     # small_solve.Solid reads the STEP file through this
    s = small_solve.Solid(step, 72000., .33, size=6, per_turn=12, finest=min(1., fine),
                          fine_at=[(side*70, -30, 138, 24, fine), (side*73, y0, z0, 12, 2.), (side*60, -35, 130, 22, fine*1.3)])
    p, c, n = s.points, s.centres, s.units
    at = lambda axis, value: abs(c[:, axis]-value) < 1e-3  # noqa: E731
    s.hold_faces(at(0, side*CUT["x"]) | at(0, -100) | at(1, CUT["front"]) | at(1, CUT["rear"]) | at(2, CUT["low"]), "xyz")
    hole = (np.hypot(c[:, 1]-y0, c[:, 2]-z0) < 7) & (abs(n[:, 0]) < .3) & (side*c[:, 0] > 60)
    assert hole.sum() > 10, "the mount hole was not found"
    print(f"{sys.argv[2]} lug, {fine:g} mm elements, {s.count} nodes")
    corner, skin = np.zeros(s.count, bool), np.zeros(s.count, bool)
    corner[s.tets[:, :4]] = True
    skin[s.faces] = True
    use = np.where(corner & skin & (np.hypot(p[:, 1]-y0, p[:, 2]-z0) > AROUND) & (p[:, 2] > 95) & (side*p[:, 0] > 25) & (p[:, 1] > -90) & (p[:, 1] < 17))[0]
    area = np.linalg.norm(s.normals, axis=1)
    for axis, name in enumerate(("sideways", "fore and aft", "up and down")):
        force = np.zeros(3*s.count)
        for j in range(3, 6):
            np.add.at(force, 3*s.faces[hole, j]+axis, area[hole]/3)
        u, stress, _ = s.solve(force*1000/force.sum())
        most = np.abs(np.linalg.eigvalsh(stress[use])).max(1)
        chosen = []
        for j in np.argsort(-most):
            if all(np.linalg.norm(p[use][j]-p[use][q]) > 5 for q in chosen):
                chosen.append(j)
            if len(chosen) == 4:
                break
        moved = abs(u[np.unique(s.faces[hole])][:, axis]).mean()
        print(f"  {name}: {ALLOWED/most.max():.1f} kN at a factor of 1.5; moves {moved:.4f} mm for 1 kN; highest stresses, MPa for 1 kN: "
              + "; ".join(f"{most[j]:.1f} at {p[use][j].round(0).astype(int).tolist()}" for j in chosen), flush=True)
