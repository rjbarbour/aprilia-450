#!/usr/bin/env python3
"""The piston, its gudgeon pin and the rod's small end pressed together: stress, temperature and fatigue factor (issue #250).

    python3 tools/strength/piston/piston.py PISTON.step PIN.step ROD.step BUSH.step pressures.npz OUT.npz
            [--size 3] [--fine 0.8] [--ball X,Y,Z,RADIUS,SIZE ...] [--film 1.0] [--jet 3100,-19.5,20] [--cold]

One half is solved, x > 0. The pin touches the piston's two bosses and the small-end bush only where the calculation finds
that they meet: nothing spreads its load by assumption, and it bends freely. There is no friction. The rod is cut 40 mm
below the pin and held there. The bush is one piece with the rod, in titanium.

The temperature is worked out first. The parts then grow with it, which sets the clearances and the steady stress. Then
come the gas pressure and the piston's own mass at the moments of highest push and highest pull at each speed.
Lengths are in mm, forces in N, stresses in MPa, temperatures in degrees C.
"""
import argparse
import json
import math
import os
import re
import sys
from pathlib import Path

import gmsh
import numpy as np
import pypardiso
import scipy.sparse as sp
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "tools/strength"), str(ROOT / "model")]
import paths  # noqa: E402
from fem import GAUSS, TRIANGLE, Fem, log, shape  # noqa: E402

# modulus MPa, Poisson, growth per K, conductivity W/(m K)
PISTON = 68000., .33, 23.5e-6, 146.     # 2618: modulus documented as 74,000 at 20 C and 62,000 at 300 C, conductivity 146 (Giacopini 2015); growth recalled
PIN = 205000., .29, 11.8e-6             # case-hardened steel, recalled
ROD = 113800., .34, 9.0e-6              # titanium 6Al-4V: modulus from rod.part, the rest recalled
RINGS = 15e-6                           # tonnes: the three rings and the circlips, assumed; they ride with the piston
PRESS = 3e5                             # MPa for each mm of overlap: high enough not to matter (100 MPa overlaps by 0.3 micrometres)

# What the rest of the piston gives heat to, W/(m2 K) and C. The crown alone faces the burning gas. The values are published ones, not
# adjusted: grooves, lands, skirt and inside from "Temperature field analysis to gasoline engine piston"
# (jatit.org/volumes/Vol48No2/37Vol48No2.pdf), the top land from "Modeling and thermal-mechanical coupling analysis of piston in car engines"
# (iieta.org/download/file/fid/49819, a diesel engine). With them the crown's centre and the pin's bore come out inside the range measured in
# car engines with port injection, 270 to 310 C and 200 to 250 C (documented, dieselnet.com/tech/combustion_piston-cool.php). --film scales them
SIDES = dict(top_land=(260, 207), groove_upper=(456, 150), groove_lower=(2331, 150), groove_root=(456, 150), lands=(145, 150), skirt=(532, 130), inside=(1000, 110))
JET_OIL = 110                           # C. --jet FILM,Y,RADIUS: an oil jet wets the crown's underside between the bosses inside a circle round (0, Y); splash cools the rest
PIN_C, ROD_C, COLD = 180., 150., 20.    # C, assumed


def value(part, name):
    text = (paths.PROJECT / f"{part}.part.txt").read_text(encoding="utf-8")
    return float(re.search(rf"(?:param|let) {name}(?:: \w+)? = ([\d.]+)", text).group(1))


def mesh(step, out, size, balls, box, per_turn, tools=(), shift=0., ring=99):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", os.cpu_count())
    occ, solids = gmsh.model.occ, []
    for s in (step, *tools):
        solids += [s for s in occ.importShapes(str(s)) if s[0] == 3]
        if s == step and shift:
            occ.translate(solids, 0, 0, shift)
    if len(solids) > 1:
        solids, _ = occ.fuse(solids[:1], solids[1:])
    lo, hi = box
    solids, _ = occ.intersect(solids, [(3, occ.addBox(*lo, *(b - a for a, b in zip(lo, hi))))])
    occ.synchronize()
    fields = []
    for x, y, z, radius, fine in balls:
        f = gmsh.model.mesh.field.add("Ball")
        for key, v in dict(XCenter=x, YCenter=y, ZCenter=z, Radius=radius, VIn=fine, VOut=size, Thickness=max(3, 3 * radius ** .5)).items():
            gmsh.model.mesh.field.setNumber(f, key, v)
        fields.append(f)
    if fields:
        least = gmsh.model.mesh.field.add("Min")
        gmsh.model.mesh.field.setNumbers(least, "FieldsList", fields)
        gmsh.model.mesh.field.setAsBackgroundMesh(least)
    finest = min([size / 4] + [b[4] / 2 for b in balls])
    for key, v in dict(MeshSizeMax=size, MeshSizeMin=finest, MeshSizeFromCurvature=per_turn, MeshSizeExtendFromBoundary=0, Algorithm3D=1, MshFileVersion=2.2, Binary=1).items():
        gmsh.option.setNumber("Mesh." + key, v)
    if len(balls) > ring:           # small radii are followed closely only inside the balls asked for
        centre, reach, least = np.array([b[:3] for b in balls[ring:]]), np.array([b[3] for b in balls[ring:]]), min([size / 4] + [b[4] / 2 for b in balls[:ring]])
        gmsh.model.mesh.setSizeCallback(lambda dim, tag, x, y, z, lc: lc if (np.hypot(np.hypot(centre[:, 0] - x, centre[:, 1] - y), centre[:, 2] - z) < 1.5 * reach).any() else max(lc, least))
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    gmsh.write(out)
    gmsh.finalize()


def radial(points):
    r = np.hypot(points[:, 1], points[:, 2])
    return np.c_[np.zeros(len(points)), points[:, 1] / r, points[:, 2] / r], r


def round_faces(f, r, inside, limit=.02):
    """The faces about the pin's axis whose corner nodes all lie at radius r, or outside it by less than limit."""
    n, _ = radial(f.centre)
    corner = f.X[f.faces[:, :3]].reshape(-1, 3)
    away = (np.hypot(corner[:, 1], corner[:, 2]) - r).reshape(-1, 3)
    return (away.max(1) < limit) & (away.min(1) > -.02) & ((f.normal * n).sum(1) * (-1 if inside else 1) > .9)


def quadratic(a, b, c):
    return np.stack([a * (2 * a - 1), b * (2 * b - 1), c * (2 * c - 1), 4 * a * b, 4 * b * c, 4 * c * a], -1)


SEVEN = [(1 / 3, 1 / 3, 1 / 3, .225)] + [tuple(p) + (w,) for a, b, w in ((.0597158717, .4701420641, .1323941527), (.7974269853, .1012865073, .1259391805))
                                       for p in ((a, b, b), (b, a, b), (b, b, a))]


class Touch:
    """Contact between a bore and the pin in it: at seven points of each face of the bore, the pin face opposite."""

    def __init__(self, bore, hole, pin, skin, first_bore, first_pin, size, pin_r, wider=0.):
        faces, area = bore.faces[hole], bore.area[hole]
        weights = quadratic(*np.array(SEVEN).T[:3])                                     # points x 6
        x = np.einsum("pi,fic->fpc", weights, bore.X[faces]).reshape(-1, 3)
        self.area = (area[:, None] * np.array(SEVEN)[:, 3]).ravel()
        out, r = radial(x)
        near = pin.faces[skin]
        flat = lambda p, about: np.stack([p[..., 0], r0 * (np.mod(np.arctan2(p[..., 2], p[..., 1]) - about + math.pi, 2 * math.pi) - math.pi)], -1)  # noqa: E731
        r0 = np.hypot(*pin.X[near[0, 0], 1:])
        place = x.copy()
        place[:, 1:] *= (r0 / r)[:, None]
        _, options = cKDTree(pin.X[near[:, :3]].mean(1)).query(place, k=12)
        about = np.arctan2(x[:, 2], x[:, 1])
        best, share, face = np.full(len(x), -np.inf), np.zeros((len(x), 3)), np.zeros(len(x), int)
        here = flat(x, about)
        for o in options.T:
            a, b, c = np.moveaxis(flat(pin.X[near[o][:, :3]], about[:, None]), 1, 0)
            cross = lambda u, v: u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]  # noqa: E731
            whole = cross(b - a, c - a)
            s = np.stack([cross(b - here, c - here), cross(c - here, a - here), cross(a - here, b - here)], -1) / whole[:, None]
            take = s.min(1) > best
            best[take], share[take], face[take] = s.min(1)[take], s[take], o[take]
        self.kept = best > -.05                                                         # the bore is longer than the pin
        share = np.clip(share, 0, None)
        share /= share.sum(1)[:, None]
        other = quadratic(*share.T)
        row = np.arange(len(x))
        slaves, masters = np.repeat(faces, 7, 0), near[face]
        rows, cols, vals = [], [], []
        for k in range(6):
            for c in (1, 2):
                rows += [row, row]
                cols += [first_bore + 3 * slaves[:, k] + c, first_pin + 3 * masters[:, k] + c]
                vals += [np.tile(weights[:, k], len(faces)) * out[:, c], -other[:, k] * out[:, c]]
        keep = sp.diags(self.kept.astype(float))
        self.C = (keep @ sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(x), size)))
        self.x, self.clearance = x, np.where(self.kept, r - pin_r + wider, 1e3)     # as drawn, with any relief at the bore's ends


def warm(f, film, sides, bore, grooves, inner, jets=()):
    """Temperature of each node of the piston, C, for a gas film of (W/(m2 K), C)."""
    n, count = len(f.T), f.N
    k = PISTON[3] * 1e-3 * np.einsum("eqia,eqja,eq->eij", f.B, f.B, f.W, optimize=True)
    row, col = np.repeat(f.T, 10, 1).ravel(), np.tile(f.T, (1, 10)).ravel()
    K = sp.csr_matrix((k.ravel(), (row, col)), shape=(count, count))
    c, up, r = f.centre, f.normal[:, 2], np.hypot(f.centre[:, 0], f.centre[:, 1])
    middle = np.abs(c[:, 0]) < 1e-4
    above = c[:, 2] > grooves[0][0] + grooves[0][1] + .1
    hot = ~middle & above & (up > .05)
    outer = ~middle & ~hot & (r > bore / 2 - .5)
    groove = ~middle & ~hot & ~outer & (r > bore / 2 - 4.2) & (np.min([np.abs(c[:, 2] - g) - w for g, w in grooves], 0) < .05)
    below = c[:, 2] < grooves[-1][0]
    faces_of = dict(gas=hot, top_land=outer & above, groove_upper=groove & (up < -.7), groove_lower=groove & (up > .7), groove_root=groove & (np.abs(up) <= .7),
                    lands=outer & ~above & ~below, skirt=outer & below, inside=~(hot | outer | groove | middle))
    places = [(name, chosen, film if name == "gas" else sides[name]) for name, chosen in faces_of.items()]
    for k, (cooling, y, reach) in enumerate(jets):
        wet = faces_of["inside"] & (up < -.5) & (c[:, 2] > grooves[-1][0]) & (np.abs(c[:, 0]) < inner + .1) & (np.hypot(c[:, 0], c[:, 1] - y) < reach)
        places = [(name, chosen & ~wet, how) for name, chosen, how in places] + [(f"jet {k + 1}", wet, (cooling, JET_OIL))]
    load = np.zeros(count)
    areas = {}
    for name, chosen, (h, at) in places:
        faces, area = f.faces[chosen], f.area[chosen]
        areas[name] = area.sum()
        for p in TRIANGLE:
            s = quadratic(*np.array(p)[:, None])[0]
            w = area * h * 1e-6 / 3
            load += np.bincount(faces.ravel(), np.outer(w * at, s).ravel(), count)
            K = K + sp.csr_matrix((np.einsum("f,i,j->fij", w, s, s).ravel(), (np.repeat(faces, 6, 1).ravel(), np.tile(faces, (1, 6)).ravel())), shape=(count, count))
    t = pypardiso.spsolve(K.tocsr(), load)
    pypardiso.ps.free_memory(everything=True)
    flow = {}
    for name, chosen, (h, at) in places:
        flow[name] = 2 * (f.area[chosen] * h * 1e-6 * (at - t[f.faces[chosen]][:, 3:].mean(1))).sum()
    log("areas mm2", {k: round(v) for k, v in areas.items()}, "heat W, whole piston", {k: round(v) for k, v in flow.items()})
    return t


def gas_faces(f, bore, land_z):
    """What the gas presses on: the crown, the top land and all of the top ring's groove, whose lower side takes the ring's push."""
    c, r = f.centre, np.hypot(f.centre[:, 0], f.centre[:, 1])
    return (np.abs(c[:, 0]) > 1e-4) & (c[:, 2] > land_z - .02) & ((f.normal[:, 2] > .05) | (r > bore / 2 - 4.2))


def sound(f):
    """Elements shaped well enough to read a stress from. Round a radius much smaller than the mesh there are thin and folded ones."""
    x = f.X[f.T[:, :4]]
    edges = sum(((x[:, a] - x[:, b]) ** 2).sum(1) for a in range(4) for b in range(a))
    return (12 * (3 * f.W.sum(1)) ** (2 / 3) / edges > .2) & (f.W.min(1) > .35 * f.W.max(1))


def growth(f, rate, rise):
    """Nodal forces of free growth. `rise` is the temperature rise at each node."""
    force = np.zeros((f.N, 3))
    push = (3 * f.lam + 2 * f.mu) * rate
    for q, g in enumerate(GAUSS):
        t = rise[f.T] @ shape(*g)
        for k in range(3):
            force[:, k] += np.bincount(f.T.ravel(), (f.B[:, q, :, k] * (push * t * f.W[:, q])[:, None]).ravel(), f.N)
    return force


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("files", nargs=6)
    ask.add_argument("--size", type=float, default=3.)
    ask.add_argument("--fine", type=float, default=.8, help="element size round the pin's bore")
    ask.add_argument("--ball", action="append", default=[], help="x,y,z,radius,size of a place in the piston to mesh finely")
    ask.add_argument("--film", type=float, default=1., help="scale on what takes the heat away")
    ask.add_argument("--jet", action="append", default=[], type=lambda s: tuple(map(float, s.split(","))), help="FILM,Y,RADIUS: the cooling of an oil jet in W/(m2 K) and where it wets the crown's underside, mm (inlet side -Y); FILM alone wets the whole inside. May be given twice; a place in both circles takes the second")
    ask.add_argument("--heat", default="full", help="which gas heat of tools/strength/head/gas.json the crown takes")
    ask.add_argument("--cold", action="store_true", help="leave out the temperature: every part at 20 C")
    ask.add_argument("--clearance", type=float, help="between pin and piston on the radius when cold, mm; as drawn if left out")
    ask.add_argument("--only", help="comma-separated names of the states to solve")
    ask = ask.parse_args()
    piston, pin, rod, bush, pressures, out = ask.files

    bore, crown, d = value("piston", "bore"), value("piston", "comp_h"), value("piston", "pin_d")
    stroke, length = value("crank", "stroke"), value("rod", "length")
    drawn = (paths.PROJECT / "piston.part.txt").read_text()
    grooves = [(crown - float(a), float(h) / 2) for h, a in re.findall(r"= rect\([\d.]+, ([\d.]+), center: \[r - [\d.]+, comp_h - ([\d.]+)\]", drawn)]
    inner = float(re.search(r"boss_plan on yz\(([\d.]+)\)", drawn).group(1))
    density = float(re.search(r"density: ([\d.]+)", drawn).group(1)) * 1e-6
    top = grooves[0][0] - grooves[0][1]
    pin_r = (d - .01) / 2
    bush_r = (d - .01 + value("small_end_bush", "clear")) / 2
    out_dir = Path(out).with_suffix("")
    balls = [tuple(map(float, b.split(","))) for b in ask.ball]
    ring = [(x, 0, 0, d / 2 + 1.5, ask.fine) for x in np.arange(inner + 1, 27, 4)]
    mesh(piston, f"{out_dir}_piston.msh", ask.size, ring + balls, ((0, -60, -60), (60, 60, 60)), 24, ring=len(ring))
    mesh(pin, f"{out_dir}_pin.msh", max(1.2, 1.3 * ask.fine), [], ((0, -60, -60), (60, 60, 60)), round(math.pi * d / max(ask.fine, .6)))
    mesh(rod, f"{out_dir}_rod.msh", 3.5, [(x, 0, 0, d / 2 + 1, 1.25 * ask.fine) for x in (2, 6, 9)], ((0, -60, -40), (60, 60, 60)), 24, (bush,), -length)
    parts = [Fem(f"{out_dir}_{n}.msh", *m[:2]) for n, m in (("piston", PISTON), ("pin", PIN), ("rod", ROD))]
    p, g, s = parts
    first = np.cumsum([0] + [3 * f.N for f in parts])
    size = first[-1]

    holes = round_faces(p, d / 2, True, .25), round_faces(s, bush_r, True, .25)
    skin = round_faces(g, pin_r, False)
    joints = [Touch(p, holes[0], g, skin, 0, first[1], size, pin_r, 0. if ask.clearance is None else ask.clearance - d / 2 + pin_r),
              Touch(s, holes[1], g, skin, first[2], first[1], size, pin_r)]
    log("bore area", [round(j.area[j.kept].sum()) for j in joints], "mm2, against", round(math.pi * d * (g.X[:, 0].max() - inner)), round(math.pi * 2 * bush_r * s.X[np.abs(np.hypot(s.X[:, 1], s.X[:, 2]) - bush_r) < .01, 0].max()))

    film = json.loads((ROOT / "tools/strength/head/gas.json").read_text())[ask.heat]
    warmth = np.full(p.N, COLD)
    if not ask.cold:
        sides = {k: (h * ask.film, t) for k, (h, t) in SIDES.items()}
        for jet in ask.jet:
            if len(jet) == 1:
                sides["inside"] = jet[0], JET_OIL
        warmth = warm(p, (film["film_W_m2K"], film["gas_K"] - 273), sides, bore, grooves, inner, [jet for jet in ask.jet if len(jet) == 3])
        at = lambda x, y, z: warmth[np.argmin(np.linalg.norm(p.X - (x, y, z), axis=1))].round()  # noqa: E731
        log("C: crown's centre", at(0, 0, crown + 1), "crown's edge", at(0, bore / 2, crown), "under the crown", at(0, 0, crown - 7),
            "boss, above the pin", at(inner, 0, d / 2), "below", at(inner, 0, -d / 2), "skirt", at(0, bore / 2, -15))
    grown = np.concatenate([growth(p, PISTON[2], warmth - COLD).ravel(), growth(g, PIN[2], np.full(g.N, (0 if ask.cold else PIN_C - COLD))).ravel(), growth(s, ROD[2], np.full(s.N, (0 if ask.cold else ROD_C - COLD))).ravel()])

    gas = gas_faces(p, bore, top)
    push = np.zeros(size)
    push[:first[1]] = p.surface(gas, lambda x: np.zeros((len(x), 3))).ravel()
    normal, corner = p.normal[gas], np.zeros((p.N, 3))
    for q in TRIANGLE:
        w = quadratic(*np.array(q)[:, None])[0]
        for nodes, share in zip(p.faces[gas].T, w):
            for k in range(3):
                corner[:, k] += np.bincount(nodes, -normal[:, k] * p.area[gas] / 3 * share, p.N)
    push[:first[1]] = corner.ravel()
    whole = math.pi / 8 * (bore - .06) ** 2
    log("gas pushes on", round(-corner[:, 2].sum()), "mm2 of", round(whole))
    if abs(corner[:, 2].sum() / whole + 1) > .02:
        raise SystemExit("the faces under gas pressure were not all found")
    volume = p.W.sum()
    mass = 2 * volume * density
    rows = lambda f, a: f.body(a[0], lambda x: np.tile([0., 0., a[1]], (len(x), 1))).ravel()  # noqa: E731
    heavier = density * (1 + RINGS / mass)
    pull = np.concatenate([rows(p, (heavier, 1.)), rows(g, (7.85e-9, 1.)), rows(s, (4.43e-9, 1.))])     # for an acceleration of 1 mm/s2 upwards
    log("piston", round(mass * 1e6), "g")

    held = np.full(size, 1e-3)                                        # next to nothing: stops the loose parts drifting
    for f, a in zip(parts, first):
        held[a + 3 * np.where(np.abs(f.X[:, 0]) < 1e-5)[0]] = 1e9       # the middle plane, where the other half begins
    held[first[2]:][np.repeat(s.X[:, 2] < -40 + 1e-4, 3)] = 1e9
    guide = np.where((np.abs(p.X[:, 1]) > bore / 2 - .6) & (np.abs(p.X[:, 0]) < 12) & ((p.X[:, 2] < -5) | (np.abs(p.X[:, 2] - grooves[-1][0]) < 4)))[0]
    held[3 * guide + 1] = 1e4 / len(guide)                            # the bore guides the skirt gently from the side
    K = sp.block_diag([f.K for f in parts], format="csr")
    for f in parts:
        f.K = None
    K = sp.triu(K + sp.diags(held), format="csr")
    C = sp.vstack([j.C for j in joints], format="csr")
    clear = np.concatenate([j.clearance for j in joints])
    area = np.concatenate([j.area for j in joints])
    centre = np.concatenate([j.x for j in joints])

    def answer(w, right):
        solver = pypardiso.PyPardisoSolver(mtype=2)
        u = solver.solve(K + sp.triu(C.T @ sp.diags(w) @ C, format="csr"), right)
        solver.free_memory(everything=True)
        return u

    def solve(load, touch):
        for tries in range(40):
            w = PRESS * area * touch
            u = answer(w, load - C.T @ (w * clear))
            gap = C @ u + clear
            now = gap < 0
            moved = (now != touch).sum()
            log("     tried", tries + 1, "moved", moved)
            touch = now
            if moved <= .001 * len(now):
                break
        else:
            raise SystemExit("the contact did not settle")
        pressure = np.maximum(-gap, 0) * PRESS
        log("settled after", tries + 1, "touching", touch.sum(), "highest pressure", pressure[:len(joints[0].area)].max().round(), pressure[len(joints[0].area):].max().round())
        return u, touch, pressure

    histories = np.load(pressures)
    angle = np.radians(np.arange(720))
    lean = stroke / 2 / length

    def rise(rpm, a):
        """The piston's acceleration away from the crank, mm/s2."""
        turn, e = rpm * math.pi / 30, np.sqrt(1 - (lean * np.sin(a)) ** 2)
        return -stroke / 2 * turn ** 2 * (np.cos(a) + lean * np.cos(2 * a) / e + (lean * np.sin(2 * a)) ** 2 * lean / 4 / e ** 3)

    states = {"still": (0., 0.)}
    for key in ("42Nm_2000", "upper_5000", "upper_7000", "upper_9000"):
        rpm = float(key.split("_")[1])
        load = (histories[key] - 101325) * 1e-6 * 2 * whole + rise(rpm, angle) * (mass + RINGS)
        high, low = load.argmax(), load.argmin()
        states[key + " push"] = ((histories[key][high] - 101325) * 1e-6, float(rise(rpm, angle[high])))
        states[key + " pull"] = ((histories[key][low] - 101325) * 1e-6, float(rise(rpm, angle[low])))
    states["strongest push"] = (states["upper_7000 push"][0] * 1.2, states["upper_7000 push"][1])
    if ask.only:
        states = {k: v for k, v in states.items() if k in ask.only.split(",") or k == "still"}
    kept = np.unique(p.faces)
    good = sound(p)
    weight = np.where(good, 1., 1e-9)
    read = np.isin(kept, np.unique(p.T[good]))
    log("elements too thin or folded to read a stress from", (~good).sum(), "of", len(good), "; surface points left out", (~read).sum(), "of", len(kept))
    keep_pin = np.unique(g.faces)
    saved = dict(points=p.X[kept], pin=g.X[keep_pin], warmth=warmth[kept], read=read, touch_x=centre, touch_area=area, bore_points=len(joints[0].area), names=list(states))
    pressing = {True: np.concatenate([j.kept & (j.x[:, 2] > 0) if i == 0 else j.kept & (j.x[:, 2] < 0) for i, j in enumerate(joints)]),
                False: np.concatenate([j.kept & (j.x[:, 2] < 0) if i == 0 else j.kept & (j.x[:, 2] > 0) for i, j in enumerate(joints)])}
    touch = {}
    for name, (gas_p, up) in states.items():
        # a mass that speeds up away from the crank feels a pull towards it
        load = grown + push * gas_p + pull * up
        total = gas_p * 2 * whole + up * (mass + RINGS)
        log(f"{name}: gas {gas_p:.2f} MPa, acceleration {up / 1e3:.0f} m/s2, {total / 1e3:.1f} kN on the pin")
        down = total >= 0
        if total:
            u, touch[down], pressure = solve(load, touch.get(down, pressing[down]))
        else:                       # standing still and hot: the pin has more clearance than when cold, and nothing presses
            u, pressure = answer(np.zeros(len(area)), load), np.zeros(len(clear))
        u = u.reshape(-1, 3).astype("f4")
        a, b, c, _ = first // 3
        true, p.W = p.W, p.W * weight[:, None]
        sp_, sg = p.stress(u[a:b], kept), g.stress(u[b:c], keep_pin)
        p.W = true
        for tensor, f, rate, t in ((sp_, p, PISTON[2], warmth[kept] - COLD), (sg, g, PIN[2], np.full(len(keep_pin), 0. if ask.cold else PIN_C - COLD))):
            tensor[:, :3] -= ((3 * f.lam + 2 * f.mu) * rate * t)[:, None]
        saved[name] = sp_.astype("f4")
        saved[name + " pin"] = sg.astype("f4")
        saved[name + " pressure"] = pressure.astype("f4")
        balance = 2 * (pressure[:len(joints[0].area)] * area[:len(joints[0].area)] * -radial(centre[:len(joints[0].area)])[0][:, 2]).sum()
        log(f"   push of the pin on the bosses {-balance / 1e3:.2f} kN")
    np.savez(out, **saved)


if __name__ == "__main__":
    main()
