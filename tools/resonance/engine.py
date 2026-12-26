#!/usr/bin/env python3
"""Natural frequencies of the custom engine: cases, barrels, heads, covers and the masses they carry.

    python3 tools/resonance/engine.py WORK          every joint face held all over
    python3 tools/resonance/engine.py WORK --screws joints held only near their screws

Needs ENGINE_CAD (see model/README.md), 16 GB of memory and about 8 minutes. Reads model/source and never changes it.
WORK is a folder outside the repository for the geometry, meshes and full shapes. Use a new, empty one when the model
or inputs.json has changed; the script stops if the folder was filled from others. Writes engine-modes.npz (or
engine-modes-screws.npz) beside this script: a small model that report.py uses.
"""
import gc
import json
import math
import pathlib
import re
import subprocess
import sys

import numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "model"))
import fem  # noqa: E402

INPUTS = json.loads((HERE / "inputs.json").read_text())
SHARED = json.loads((ROOT / "model/shared.json").read_text())["dimensions"]
# short name: name of the solid in the STEP file, body in the build's list, material, mesh setting
PARTS = {
    "L": ("Crankcase, left half", "case_left", "cast aluminium", "cases"), "R": ("Crankcase, right half", "case_right", "cast aluminium", "cases"),
    "Bf": ("Cylinder barrel", "front.barrel", "cast aluminium", "others"), "Br": ("Cylinder barrel", "rear.barrel", "cast aluminium", "others"),
    "Hf": ("Cylinder head", "front.head", "cast aluminium", "heads"), "Hr": ("Cylinder head", "rear.head", "cast aluminium", "heads"),
    "CR": ("Clutch cover", "covers.right_cover", "AZ91", "others"), "CL": ("Alternator cover", "covers.left_cover", "AZ91", "alternator cover"),
    "VCf": ("Valve cover", "front.cover", "AZ91", "others"), "VCr": ("Valve cover", "rear.cover", "AZ91", "others"),
    "SP": ("Upper mount spacer", "covers.mount_spacer", "7075", "others")}
ON_RUBBER = re.compile(r"lube\.cooler(_guard|_shield|_elbow_\w+|_hose_\w+|_front_nut_\d)?")


def number(part, pattern):
    return float(re.search(pattern, (ROOT / f"model/source/{part}.txt").read_text(encoding="utf-8")).group(1))


def shared(name):
    return SHARED[name]["value"]


FINE = 2        # mm, the elements where two faces meet that the mesher finds overlapping
FACE = number("left_cover.part", r"let face = ([\d.]+)")
ANGLES = {"f": -number("crank_train.asm", r"let af = ([\d.]+) deg"), "r": number("crank_train.asm", r"let ar = ([\d.]+) deg")}
MOUNTS = {k: [number("case_left.part", rf"param {k}_{a}: \w+ = (-?[\d.]+)") for a in "yz"] for k in ("top", "rear", "pivot")}


def along(cylinder):
    a = math.radians(ANGLES[cylinder])
    return np.array([0, math.sin(a), math.cos(a)])


def foot(cylinder):
    return np.array([-shared("offset") if cylinder == "f" else shared("offset"), 0, 0])


def body_list(printed, sizes=False):
    """Middle and mass (g) of every body that the build tool lists, or the length of its three sides."""
    found = {}
    for m in re.finditer(r'^"([^"]+)": about x (\S+?)\.\.(\S+?), y (\S+?)\.\.(\S+?), z (\S+?)\.\.(\S+?) mm, \S+ mm3, ([\d.]+) (k?g)', printed, re.M):
        v = [float(x) for x in m.groups()[1:8]]
        if sizes:
            found[m[1]] = np.array([v[1] - v[0], v[3] - v[2], v[5] - v[4]])
            continue
        found[m[1]] = (np.array([v[0] + v[1], v[2] + v[3], v[4] + v[5]]) / 2, v[6] * (1000 if m[9] == "kg" else 1))
    return found


def geometry(work):
    """Export the engine, and write each part that is meshed to its own file."""
    import paths
    printed = paths.cad(paths.PROJECT, "--step", work / "engine.step")
    (work / "bodies.txt").write_text(printed, encoding="utf-8")
    from OCP.BRepGProp import BRepGProp
    from OCP.BRepTools import BRepTools
    from OCP.GProp import GProp_GProps
    from OCP.STEPControl import STEPControl_Reader
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    want = {k: body_list(printed)[v[1]] for k, v in PARTS.items()}
    lines = {k: re.search(rf'^"{re.escape(v[1])}": .*, ([\d.]+) mm3', printed, re.M) for k, v in PARTS.items()}
    volume = {k: float(m.group(1)) for k, m in lines.items()}
    reader = STEPControl_Reader()
    reader.ReadFile(str(work / "engine.step"))
    reader.TransferRoots()
    walk, left = TopExp_Explorer(reader.OneShape(), TopAbs_SOLID), set(PARTS)
    while walk.More():
        solid, g = walk.Current(), GProp_GProps()
        BRepGProp.VolumeProperties_s(solid, g)
        c = g.CentreOfMass()
        for k in sorted(left):    # the same volume, and on the same side of the crank as the body in the list
            if abs(g.Mass() / volume[k] - 1) < 2e-3 and (len(k) < 2 or k[-1] not in "fr" or (c.Y() < 0) == (k[-1] == "f")):
                BRepTools.Write_s(solid, str(work / f"{k}.brep"))
                left.discard(k)
                break
        walk.Next()
    if left:
        raise SystemExit(f"not found in the STEP file: {sorted(left)}")


def mesh(work, part, setting):
    """Mesh one part in a process of its own, because gmsh keeps its memory, and after a failure fails again in the same process."""
    big, small, circle = setting
    method = 6      # gmsh's own number for its way of meshing the faces
    boxes = {}      # places where two faces meet at so shallow an angle that they need smaller elements, and the size there in mm
    for attempt in range(12):
        code = f"""
import json, re, gmsh
boxes, new = {boxes}, []
def size(dim, tag, x, y, z, given):     # elements grow by 0.4 mm for each mm away from such a place
    return min([max(given, {small})] + [s + .4*max(a - x, x - d, b - y, y - e, c - z, z - f, 0) for (a, b, c, d, e, f), s in boxes.items()])
gmsh.initialize(); s = gmsh.option.setNumber
s('General.Terminal', 0); gmsh.model.occ.importShapes(r'{work / (part + ".brep")}'); gmsh.model.occ.synchronize()
s('Mesh.MeshSizeMax', {big}); s('Mesh.MeshSizeMin', {min([FINE, small, *boxes.values()])}); s('Mesh.MeshSizeFromCurvature', {circle}); s('Mesh.Algorithm', {method}); s('Mesh.Algorithm3D', 1)
gmsh.model.mesh.setSizeCallback(size)
try:
    gmsh.model.mesh.generate(3)
except Exception as fault:
    faces = [int(f) for f in re.findall(r'surface ([0-9]+)', str(fault))]
    if faces:
        edges = [set(abs(t) for _, t in gmsh.model.getBoundary([(2, f)], oriented=False)) for f in faces]
        found = [gmsh.model.getBoundingBox(1, t) for t in set.intersection(*edges)] or [gmsh.model.getBoundingBox(2, f) for f in faces]
        new = [[v - 1 for v in b[:3]] + [v + 1 for v in b[3:]] for b in found]        # round the edges they share
    elif 'intersect at point' not in str(fault):
        raise
    print(json.dumps(new))
    raise SystemExit(3)
assert gmsh.model.mesh.getElements(3)[0].size, 'no solid elements in {part}'
gmsh.model.mesh.setOrder(2); s('Mesh.MshFileVersion', 2.2); s('Mesh.Binary', 1); gmsh.write(r'{work / (part + ".msh")}')
"""
        run = subprocess.run([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True)
        if run.returncode != 3:
            break
        new = [tuple(round(v, 3) for v in b) for b in json.loads(run.stdout.splitlines()[-1])]
        if new:
            boxes.update({b: boxes.get(b, 2*FINE)/2 for b in new})
            print(f"{part}: elements of", [boxes[b] for b in new], "mm where two faces meet", flush=True)
        else:       # the coarse surface mesh crossed itself near a small round feature
            method, circle = (1, circle) if method == 6 else (6, circle + 1)
            print(f"{part}: meshing method {method}, {circle} elements round a full circle", flush=True)
    run.check_returncode()


def stator_seats(x):
    """Points on the alternator cover's pads that carry the stator."""
    face = FACE + number("left_cover.part", r"sketch stator_pad_plan on yz\(face \+ ([\d.]+)\)")
    wide, out, count = (number("left_cover.part", rf"sketch stator_pad_plan .*{p}") for p in (r"circle\(d: ([\d.]+)", r"center: \[([\d.]+), 0\]", r"count: (\d+)"))
    turn = 2 * math.pi * np.arange(int(count)) / count
    away = np.hypot(x[:, 1:2] - out * np.cos(turn), x[:, 2:3] - out * np.sin(turn)).min(1)
    found = np.where((np.abs(x[:, 0] - face) < 0.05) & (away < wide / 2 + 0.05))[0]
    assert len(found) >= 3 * count, "the stator's pads were not found on the cover"
    return found


def screws():
    """Places of the screws in the joint between the case halves, across the crank and up."""
    text = (ROOT / "model/generators/screws.json").read_text()
    return np.array([s[:2] if isinstance(s, list) else [s["y"], s["z"]] for s in json.loads(text)], float)


class Engine:
    def __init__(self, work, only_screws):
        x, t, f, first, stiff, mass, n = {}, {}, {}, {}, [], [], 0
        self.bodies = body_list((work / "bodies.txt").read_text(encoding="utf-8"))
        for k, (_, body, material, _) in PARTS.items():
            x[k], t[k] = fem.read(work / f"{k}.msh")
            e, nu = INPUTS["materials"][material]["value"]
            _, w = fem.grads(x[k], t[k])
            # the density makes the meshed part weigh what the model's part weighs
            a, b, _ = fem.matrices(x[k], t[k], e, nu, self.bodies[body][1] * 1e-6 / w.sum())
            f[k], first[k] = fem.surface(t[k]), n
            n += len(x[k])
            stiff.append(a)
            mass.append(b)
        self.x, self.t, self.f, self.first, self.only_screws = x, t, f, first, only_screws
        self.all = np.vstack(list(x.values()))
        self.part = np.concatenate([np.full(len(x[k]), i) for i, k in enumerate(PARTS)])
        self.ties()
        self.points()
        self.stiff, self.mass = sp.block_diag(stiff, "csr"), sp.block_diag(mass, "csr")
        del stiff, mass
        carry, m = self.carried()
        self.mass = self.mass + carry.T @ sp.diags(m) @ carry
        self.stiff = (self.free.T @ self.stiff @ self.free).tocsr()
        self.mass = (self.free.T @ self.mass @ self.free).tocsr()
        gc.collect()

    def ties(self):
        """Make each joint face move with the face it sits on."""
        n, x, f, sets = len(self.all), self.x, self.f, []
        tied, sideways = np.zeros(n, bool), np.array([1.0, 0, 0])
        near = INPUTS["held_radius"]["value"]

        def rim(k):     # one screw about every screw_spacing round the cover's joint face
            face = x[k][f[k][:, :3]]
            q = face[(np.abs(np.abs(face[:, :, 0]) - FACE) < 0.01).all(1)].mean(1)[:, 1:]
            q = q[np.argsort(np.arctan2(*(q - q.mean(0)).T))]
            chosen = [q[0]]
            for z in q:
                if min(np.linalg.norm(z - y) for y in chosen) > INPUTS["screw_spacing"]["value"]:
                    chosen.append(z)
            return np.array(chosen)

        def tie(a, b, gap, normal, at=None):
            u = np.unique(f[a])
            if self.only_screws and at is not None:
                u = u[np.sqrt(((x[a][u][:, None, 1:] - at[None]) ** 2).sum(2)).min(1) < near]
            if a == "L":
                u = u[np.abs(x[a][u, 0]) < 1e-3]
            if a in ("CL", "CR"):
                u = u[np.abs(np.abs(x[a][u, 0]) - FACE) < 1e-3]
            nodes, faces, weights = fem.tie(x[a], u, x[b], f[b], gap, normal)
            g = nodes + self.first[a]
            k = ~tied[g]
            tied[g[k]] = True
            sets.append((g[k], faces[k] + self.first[b], weights[k]))
            print(f"joint {a} to {b}: {k.sum()} points")

        tie("L", "R", 0.02, sideways, screws())
        for c in "fr":
            axis = along(c)
            tie("B" + c, "R", 0.05, axis)
            tie("B" + c, "L", 0.05, axis)
            tie("H" + c, "B" + c, shared("gasket") + 0.15, axis)     # across the gasket, which is not meshed
            tie("VC" + c, "H" + c, 0.05, None)
        tie("CL", "L", 0.05, sideways, rim("CL"))
        tie("CR", "R", 0.05, sideways, rim("CR"))
        tie("SP", "L", 0.6, sideways)
        tie("SP", "R", 0.6, sideways)
        free = np.where(~tied)[0]
        row = [free] + [np.repeat(g, 6) for g, _, _ in sets]
        col = [free] + [a.ravel() for _, a, _ in sets]
        val = [np.ones(len(free))] + [w.ravel() for _, _, w in sets]
        c = sp.coo_matrix((np.concatenate(val), (np.concatenate(row), np.concatenate(col))), shape=(n, n)).tocsr()
        c = (c @ c @ c)[:, free]                       # a face can sit on a face that itself sits on another
        assert np.allclose(np.asarray(c.sum(1)).ravel(), 1), "a joint leads to a point that is itself tied"
        self.free = sp.kron(c, sp.eye(3), format="csr")

    def bore(self, part, y, z, hole, near=None, far=None):
        """Points on the wall of a bore: its name in the case half's file, or its radius and reach."""
        if isinstance(hole, str):
            file, cut = "case_left.part" if part == "L" else "case_right.part", rf"(?m)^  {hole} = cut\(along: \[\["
            near, far = 0, number(file, cut + r".*?\], \[-?([\d.]+)")
            hole = number(file, cut + r".*d: ([\d.]+)\)") / 2
        radius = hole
        p, u = self.x[part], np.unique(self.f[part])
        side = 1 if part == "L" else -1
        s = u[(np.abs(np.hypot(p[u, 1] - y, p[u, 2] - z) - radius) < 0.3) & (side * p[u, 0] > near) & (side * p[u, 0] < far)]
        assert len(s) >= 6, f"no bore found at {y}, {z} in {part}"
        return s + self.first[part]

    def rows(self, nodes, point, turns=False):
        """The matrix that gives the average movement of some points, taken to one place."""
        a = fem.spread(self.all, nodes, np.asarray(point))[:6 if turns else 3]
        ix = (3 * nodes[:, None] + np.arange(3)).ravel()
        return sp.csr_matrix((a.ravel(), (np.repeat(np.arange(len(a)), len(ix)), np.tile(ix, len(a)))), shape=(len(a), 3 * len(self.all)))

    def points(self):
        """Bearings, frame lugs, combustion chamber roofs and cylinder bores, where forces act."""
        main = shared("main_housing") / 2
        out = [number("gearbox.asm", rf"let out_{a} = (-?[\d.]+)") for a in "yz"]
        shaft = [shared("main_y"), shared("main_z")]
        self.sets = {
            "mainL": self.bore("L", 0, 0, main, 34, 60), "mainR": self.bore("R", 0, 0, main, 34, 60),
            "shaftL": self.bore("L", *shaft, "mainshaft_bore"), "shaftR": self.bore("R", *shaft, "mainshaft_bore"),
            "outL": self.bore("L", *out, "output_bore"), "outR": self.bore("R", *out, "output_bore")}
        for k in ("top", "rear", "pivot"):
            for s in "LR":
                self.sets[k + s] = self.bore(s, *MOUNTS[k], k + "_bore")
        bore = shared("bore") / 2
        for c in "fr":
            for name, part, reach, pick in (("roof", "H" + c, bore - 2, lambda h: h < h.min() + 14), ("bore", "B" + c, bore + 2, lambda h: (h > 110) & (h < 150))):
                u = np.unique(self.f[part])
                d = self.x[part][u] - foot(c)
                h = d @ along(c)
                self.sets[name + c] = u[(np.linalg.norm(d - np.outer(h, along(c)), axis=1) < reach) & pick(h)] + self.first[part]
        self.places = {k: self.all[s].mean(0) for k, s in self.sets.items()}
        self.at = {k: self.rows(s, self.places[k]) for k, s in self.sets.items()}

    def carried(self):
        """Every body that is not meshed, as a mass. Shafts share theirs between two bearings; the rest go to the nearest metal.

        The oil cooler and what is fixed to it stand on rubber mounts, so they are left out: as a mass fixed to the nearest
        metal they would add shapes that the engine does not have.
        """
        parts, trees, rows, m, total, left_out = list(PARTS), {}, [], [], 0, 0
        surface = np.concatenate([np.unique(self.f[k]) + self.first[k] for k in PARTS])
        meshed = {v[1] for v in PARTS.values()}

        def between(p, right, left):
            a, b = self.places[right][0], self.places[left][0]
            w = (p[0] - a) / (b - a)
            return (1 - w) * self.at[right] + w * self.at[left]

        for name, (p, g) in self.bodies.items():
            if name in meshed:
                continue
            if ON_RUBBER.fullmatch(name):
                left_out += g
                continue
            total += g
            group = name.split(".")[0]
            if name.startswith("crank_train") or name in ("starting.rotor", "starting.rotor_nut") or "sprag" in name:
                r = between(p, "mainR", "mainL")
            elif name in ("gearbox.mainshaft", "gearbox.clutch_basket", "gearbox.clutch_hub", "gearbox.clutch_pack", "gearbox.pressure_plate"):
                r = between(p, "shaftR", "shaftL")
            elif name.startswith("gearbox.output"):
                r = between(p, "outR", "outL")
            elif name in ("starting.stator", "starting.stator_winding"):
                q = stator_seats(self.x["CL"]) + self.first["CL"]
                rows.append(self.rows(q, p, turns=True))
                big, small, deep = (number("stator.part", s) for s in (r"circle\(d: ([\d.]+)\) -", r"- circle\(d: ([\d.]+)\)", r"extrude\(plan, ([\d.]+)\)"))
                round_, tilt = ((big ** 2 + small ** 2) / 8, (3 * (big ** 2 + small ** 2) / 4 + deep ** 2) / 12)
                m += [g * 1e-6 * k for k in (1, 1, 1, round_, tilt, tilt)]
                continue
            else:
                c = {"front": "f", "rear": "r"}.get(group)
                to = ("H" + c, "B" + c) if c else ("CL",) if group == "cooling" else ("L", "R", "CL", "CR") if name.startswith(("timing.lay", "starting")) else ("L", "R")
                metal = surface[np.isin(self.part[surface], [parts.index(k) for k in to])]
                tree = trees.setdefault(to, cKDTree(self.all[metal]))
                q = metal[np.array(tree.query_ball_point(p, tree.query(p)[0] + 12))]
                q = q[np.linspace(0, len(q) - 1, min(40, len(q))).astype(int)] if len(q) > 5 else metal[tree.query(p, 6)[1]]
                r = self.rows(q, p)
            rows.append(r)
            m += [g * 1e-6] * 3
        print(f"carried as masses {total / 1e3:.2f} kg of {sum(g for _, g in self.bodies.values()) / 1e3:.2f} kg; on rubber and left out {left_out / 1e3:.2f} kg")
        return sp.vstack(rows).tocsr(), m


def solve(engine, work, tag, blocks=4):
    """A small set of shapes that holds the lowest natural shapes and the give at every point where a force acts.

    Each round solves the shifted stiffness for the last round's inertia forces. The full matrices and the shapes are
    kept on disk, because the factors of the stiffness need most of the memory.
    """
    import pypardiso
    names = list(engine.at)
    points = sp.vstack([engine.at[k] for k in names]) @ engine.free
    mass, shift = engine.mass, (2 * math.pi * 200) ** 2
    matrix = sp.triu(engine.stiff + shift * mass, format="csr")
    matrix.sort_indices()
    sp.save_npz(work / "stiff.npz", engine.stiff, compressed=False)
    n = mass.shape[0]
    engine.stiff = None
    gc.collect()
    solver = pypardiso.PyPardisoSolver(mtype=2)
    solver.factorize(matrix)
    solver.set_phase(33)
    z, kept = np.column_stack([points.toarray().T, np.random.default_rng(0).standard_normal((n, 10))]), []
    for i in range(blocks):
        z = np.column_stack([solver._call_pardiso(matrix, np.asfortranarray(z[:, j:j + 8])) for j in range(0, z.shape[1], 8)])
        for _ in range(2):
            mz = mass @ z
            for q in kept:
                z = z - q @ (q.T @ mz)
            e, u = np.linalg.eigh(z.T @ (mass @ z))
            k = e > e.max() * 1e-12
            z = z @ (u[:, k] / np.sqrt(e[k]))
        store = np.memmap(work / f"{tag}.{i}.dat", float, "w+", shape=z.shape, order="F")
        store[:] = z
        store.flush()
        kept.append(store)
        z = mass @ z
    shapes = [store.shape for store in kept]
    solver.free_memory()        # first, because the shapes and the stiffness need the room
    del solver, matrix, kept, store, q, mz, z
    gc.collect()
    return combine(engine, work, tag, shapes)


def combine(engine, work, tag, shapes):
    """The natural shapes that the blocks on disk can make, and how well each one satisfies the full matrices."""
    names, mass = list(engine.at), engine.mass
    points = sp.vstack([engine.at[k] for k in names]) @ engine.free
    basis = np.column_stack([np.memmap(work / f"{tag}.{i}.dat", float, "r", shape=s, order="F") for i, s in enumerate(shapes)])
    stiff = sp.load_npz(work / "stiff.npz")
    w, u = np.linalg.eigh(basis.T @ (stiff @ basis))
    basis = basis @ u
    small = {"stiff": np.diag(w), "mass": basis.T @ (mass @ basis), "points": points @ basis}
    left = stiff @ basis[:, 6:50] - (mass @ basis[:, 6:50]) * w[6:50]
    residual = np.linalg.norm(left, axis=0) / np.linalg.norm(stiff @ basis[:, 6:50], axis=0)
    return names, small, (engine.free @ basis).astype("f4"), residual


def main():
    work, only = pathlib.Path(sys.argv[1]).resolve(), "--screws" in sys.argv
    work.mkdir(parents=True, exist_ok=True)
    if ROOT in work.parents:
        raise SystemExit("Give a folder outside the repository: these files are large")
    if not any(work.iterdir()):
        (work / "inputs.sha256").write_text(fem.inputs_mark() + "\n")
    fem.same_inputs(work)       # never mix files of an older model with this one
    if not (work / "engine.step").exists():
        geometry(work)
    for k, v in PARTS.items():
        if not (work / f"{k}.msh").exists():
            mesh(work, k, INPUTS["mesh"][v[3]]["value"])
    engine, tag = Engine(work, only), "engine-modes-screws" if only else "engine-modes"
    names, small, full, residual = solve(engine, work, tag)
    print("points", len(engine.all), "; largest leftover in the first 20 shapes that are not rigid", residual[:20].max().round(3))
    opening = (ROOT / "model/README.md").read_text(encoding="utf-8").split(" Version `")[0]       # names the version, and any file from another
    version = " and ".join(dict.fromkeys(re.findall(r"`(\d{10}-\w{4})`", opening))) if ", except " in opening else re.search(r"at version `(\d{10}-\w{4})`", opening)[1]
    np.savez_compressed(HERE / f"{tag}.npz", names=names, places=np.array([engine.places[k] for k in names]), model=version, size=len(engine.all), **small)
    elements = np.vstack([engine.t[k] + engine.first[k] for k in PARTS])
    np.savez(work / f"{tag}-full.npz", x=engine.all, elements=elements, full=full, parts=list(PARTS), part=engine.part,
             element_part=np.concatenate([np.full(len(engine.t[k]), i) for i, k in enumerate(PARTS)]))


if __name__ == "__main__":
    main()
