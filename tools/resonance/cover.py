#!/usr/bin/env python3
"""Natural frequencies of the alternator cover on its own, as drawn and with changes. Writes covers.csv.

    python3 tools/resonance/cover.py WORK

Needs ENGINE_CAD, and WORK as engine.py fills it. Each changed cover is a copy in WORK; model/source is not touched.
"""
import csv
import pathlib
import re
import shutil
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sl

import engine as en
import fem

HERE = pathlib.Path(__file__).resolve().parent
POCKET = r"(?m)^  (sketch pocket_plan|pocket = cut\(pocket_plan).*\n"


def variant(work, name, wall=None, plain=False):
    """Export a copy of the cover with a thicker end wall, or without the pockets in its plate."""
    import paths
    text = (paths.PROJECT / "left_cover.part.txt").read_text(encoding="utf-8")
    if wall:
        deep = en.number("left_cover.part", r"dome = extrude\(dome_plan, ([\d.]+)\)")
        text = re.sub(r"dome = extrude\(dome_plan, [\d.]+\)", f"dome = extrude(dome_plan, {deep + wall - drawn_wall():g})", text)
    if plain:
        text = re.sub(POCKET, "", text)
    folder = work / name
    folder.mkdir(exist_ok=True)
    (folder / "main.part.txt").write_text(text, encoding="utf-8")
    shutil.copy(paths.PROJECT / "manifest.txt", folder)
    printed = paths.cad(folder, "--step", work / f"{name}.step")
    from OCP.BRepTools import BRepTools
    from OCP.STEPControl import STEPControl_Reader
    r = STEPControl_Reader()
    r.ReadFile(str(work / f"{name}.step"))
    r.TransferRoots()
    BRepTools.Write_s(r.OneShape(), str(work / f"{name}.brep"))
    return en.body_list(printed)["Alternator cover"][1]


def drawn_wall():
    read = lambda what: en.number("left_cover.part", what)
    return read(r"sketch dome_plan on yz\(face \+ ([\d.]+)\)") + read(r"dome = extrude\(dome_plan, ([\d.]+)\)") - read(r"sketch well_plan on yz\(face \+ ([\d.]+)\)")


def frequencies(work, name, grams, near_screws, bodies):
    x, t = fem.read(work / f"{name}.msh")
    e, nu = en.INPUTS["materials"]["AZ91"]["value"]
    _, w = fem.grads(x, t)
    k, m, _ = fem.matrices(x, t, e, nu, grams * 1e-6 / w.sum())
    n, face = len(x), fem.surface(t)
    u = np.unique(face)
    held = u[np.abs(x[u, 0] - en.FACE) < 1e-3]
    if near_screws:
        q, chosen = x[held][:, 1:], []
        for z in q[np.argsort(np.arctan2(*(q - q.mean(0)).T))]:
            if all(np.linalg.norm(z - y) > en.INPUTS["screw_spacing"]["value"] for y in chosen):
                chosen.append(z)
        held = held[np.sqrt(((q[:, None] - np.array(chosen)[None]) ** 2).sum(2)).min(1) < en.INPUTS["held_radius"]["value"]]

    def carry(nodes, place, grams, turning):
        a = fem.spread(x, nodes, place)
        ix = (3 * nodes[:, None] + np.arange(3)).ravel()
        r = sp.csr_matrix((a.ravel(), (np.repeat(np.arange(6), len(ix)), np.tile(ix, 6))), shape=(6, 3 * n))
        return r.T @ sp.diags(np.array([1, 1, 1, *turning]) * grams * 1e-6) @ r

    inner, outer = en.INPUTS["stator_ring"]["value"]
    radius, wall = np.hypot(x[:, 1], x[:, 2]), en.FACE + en.number("left_cover.part", r"sketch well_plan on yz\(face \+ ([\d.]+)\)")
    big, small, deep = (en.number("stator.part", s) for s in (r"circle\(d: ([\d.]+)\) -", r"- circle\(d: ([\d.]+)\)", r"extrude\(plan, ([\d.]+)\)"))
    tilt = (3 * (big ** 2 + small ** 2) / 4 + deep ** 2) / 12
    place, g = bodies["starting.stator"]
    m = m + carry(np.where((radius > inner) & (radius < outer) & (np.abs(x[:, 0] - wall) < 0.5))[0], place, g, ((big ** 2 + small ** 2) / 8, tilt, tilt))
    place, g = bodies["cooling.water_pump"]
    outside = en.FACE + en.number("left_cover.part", r"plate = extrude\(plate_plan, ([\d.]+)\)")
    m = m + carry(np.where((np.hypot(x[:, 1] - place[1], x[:, 2] - place[2]) < 29) & (np.abs(x[:, 0] - outside) < 0.5))[0], place, g, (0, 0, 0))
    free = np.setdiff1d(np.arange(n), held)
    d = (3 * free[:, None] + np.arange(3)).ravel()
    values = sl.eigsh(k[d][:, d].tocsc(), 4, m[d][:, d].tocsc(), sigma=0, return_eigenvectors=False)
    return np.sqrt(np.sort(values)) / 2 / np.pi


def main():
    work = pathlib.Path(sys.argv[1]).resolve()
    fem.same_inputs(work)
    bodies, rows = en.body_list((work / "bodies.txt").read_text(encoding="utf-8")), []
    wall = drawn_wall()
    for name, title, settings in (("cover-as-drawn", "as drawn", {}), ("cover-plain", "8 mm all over, as before #167", {"plain": True}), ("cover-6", "as drawn", {"wall": 6}), ("cover-8", "as drawn", {"wall": 8})):
        grams = variant(work, name, **settings)
        en.mesh(work, name, en.INPUTS["mesh"]["alternator cover"]["value"])
        for near in (False, True):
            f = frequencies(work, name, grams, near, bodies)
            rows.append({"wall_mm": f"{settings.get('wall', wall):g}", "plate": title, "held": "near assumed screws" if near else "all over", "mass_g": round(grams), "first_Hz": round(f[0]), "second_Hz": round(f[1]), "third_Hz": round(f[2])})
            print(rows[-1])
    with open(HERE / "covers.csv", "w", newline="") as out:
        w = csv.DictWriter(out, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
