#!/usr/bin/env python3
"""Stress and fatigue in the modified engine's piston and original rod, beside the original engine's (issue #178).

    python3 tools/modified/crank_parts_fem.py [--fine]     writes crank_parts_fem.md beside this script, without --fine

Needs the 3D Builds command in ENGINE_CAD (model/README.md, "Set up the build tool") and pip install gmsh pypardiso meshio
scipy, so tools/checks.sh does not run it. Parts come from model/original and loads from crank_parts.py. --fine repeats the
sums on a finer mesh and only prints them. Every result is calculated from mostly assumed inputs. Nothing has been built or tested.
"""
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "model"), str(ROOT / "model/checks"), str(ROOT / "tools/strength"), str(ROOT / "tools/strength/crank")]
import crank_parts as cp  # noqa: E402
import original  # noqa: E402
import paths  # noqa: E402
from fem import Fem  # noqa: E402
from small_solve import Solid  # noqa: E402

lc, D, get = cp.lc, cp.D, cp.get
FINE = "--fine" in sys.argv
STEEL, POISSON, HEAVY = 205000.0, 0.3, 0.00785      # MPa and g/mm3, recalled
RADIUS = 3                                          # mm, assumed: the model leaves the corner between boss and crown sharp, which no maker would
STRIPS = 4                                          # lengths of the pin bore, each with its own share of the load
INNER, END, BORE = cp.BOSS, 25.5, D["gudgeon_d"] / 2       # the skirt is cut away 25.5 mm from the middle
CROWN = D["comp_h"]
FLOOR = CROWN - 8.2                                 # underside of the crown, as drawn


def step(folder, variant, part, change=lambda text: text, name=None):
    """A STEP file of one drawn part. The part is built alone, because the case halves of the assembly are not in the repository."""
    rows = original.generate.register(variant)
    d = original.generate.names(rows)
    alone, whole, out = (folder / f"{name or part}{end}" for end in ("", "-all", ".step"))
    alone.mkdir()
    whole.mkdir()
    original.generate.write_parts(whole, d, rows)
    text = (whole / f"{part}.part.txt").read_text(encoding="utf-8")
    new = change(text)
    if new == text and name:
        raise SystemExit(f"{part}: nothing to change")
    (alone / f"{part}.part.txt").write_text(new, encoding="utf-8")
    paths.cad(alone, "--only", f"{part}.part", "--step", out)
    return out


MARK = "  boss_left = mirror(boss_right, across: yz)\n"


def corners(radius, places):
    return "".join(f"  corner_{i} = fillet(edges(near: [{', '.join(f'{v:g}' for v in p)}]), {radius})\n" for i, p in enumerate(places)) + MARK


def rounded(text):
    """The drawn piston with its bosses' sharp corners under the crown rounded."""
    return text.replace(MARK, corners(RADIUS, [(INNER, 0, FLOOR), (20, 11, FLOOR), (20, -11, FLOOR)]))


def trial(text):
    """A piston whose bosses are 12.5 mm in radius in place of 11 and widen to 42 mm where they meet the crown."""
    top, wide = CROWN - 4.9, FLOOR + 0.1
    text = re.sub(r"boss = circle\(r: 11\) \+ rect\(.*?\) \}", f"boss = circle(r: 12.5) + polygon([[-12.5, 0], [12.5, 0], [12.5, 5], [21, {wide:g}], [21, {top:g}], [-21, {top:g}], [-21, {wide:g}], [-12.5, 5]], "
                  "corner: [0, 0, 8, 0, 0, 0, 0, 8]) }", text)
    return text.replace(MARK, corners(4, [(INNER, 0, FLOOR)]))


class Piston:
    def __init__(self, path):
        near = [(INNER + 1, y, FLOOR, 5, 0.5 if FINE else 0.8) for y in (-8, 0, 8)] + [(INNER + 2, 0, BORE, 5, 0.5 if FINE else 0.8)]
        s = self.solid = Solid(path, get("piston", "modulus"), 0.33, size=2.4, per_turn=36, finest=0.4, half="x", fine_at=near)
        c, n = s.centres, s.units
        top = (c[:, 2] > D["ring_list"][0][1] + 0.4) & ((n[:, 2] > 0.05) | ((np.hypot(c[:, 0], c[:, 1]) > D["bore"] / 2 - 0.5) & (np.abs(n[:, 2]) < 0.3)))
        gas = s.pressure(np.where(top, 1.0, 0))
        area = -gas[2::3].sum()
        if abs(area / (math.pi / 8 * (D["bore"] - 0.06) ** 2) - 1) > 0.02:
            raise SystemExit(f"the crown's faces were not all found: {area:.0f} mm2")
        for z in (-10, CROWN - 2):
            s.hold((0, D["bore"] / 2, z), "y")
        s.hold((0, 0, CROWN - 4), "z")
        wall = np.abs(np.hypot(c[:, 1], c[:, 2]) - BORE) < 0.08
        self.edges = np.linspace(INNER, END, STRIPS + 1)
        self.sums = [-area, s.volume.sum() * 0.0027 * 1e-6]                  # upward force of each of the first two cases, N
        cases, self.measure = [gas, s.body(0.0027, (0, 0, 1.0))], {}
        for up in (True, False):
            for a, b in zip(self.edges, self.edges[1:]):
                on = wall & (c[:, 0] > a) & (c[:, 0] < b) & ((c[:, 2] > 0) == up)
                push = s.pressure(np.where(on, np.abs(c[:, 2]) / BORE, 0))
                push /= abs(push[2::3].sum())
                self.measure[up, len(cases)] = push                       # the same weights read the movement of the bore
                cases.append(push)
        solved = [s.solve(f) for f in cases]
        s.solver.free_memory(everything=True)
        s.solver = s.stiffness = s.matrix = None                            # most of the memory, wanted by the next piston
        self.moved, self.tensor = [m.ravel() for m, *_ in solved], np.stack([t for _, t, _ in solved])
        self.mass = 2 * s.volume.sum() * 0.0027
        z = np.clip((s.points[:, 2] - BORE) / (CROWN - BORE), 0, 1)
        self.hot = get("piston", "zone_boss") + z * (get("piston", "zone_crown") - get("piston", "zone_boss"))

    def seat(self, gas, acceleration):
        """The pin's load on each strip of one boss, N, for a gas pressure in MPa and a piston acceleration along the bore in mm/s2.

        The pin is a hollow beam that the rod loads evenly over its small end. A strip that would have to pull lets go."""
        outside = [gas, -acceleration]                                     # the body force is the mass times minus the acceleration
        total = float(np.dot(outside, self.sums))
        up, need = total < 0, abs(total)
        members = [k for (u, k) in self.measure if u == up]
        at = (self.edges[:-1] + self.edges[1:]) / 2
        bend = beam(at)
        read = lambda k, j: float(self.measure[up, k] @ self.moved[j])  # noqa: E731  movement of the bore the way the pin pushes it
        give = np.array([[read(k, j) for j in members] for k in members]) + bend
        start = np.array([sum(o * read(k, j) for j, o in enumerate(outside)) for k in members])
        on = np.ones(len(members), bool)
        for _ in range(30):
            n = on.sum()
            a = np.block([[give[np.ix_(on, on)], -np.ones((n, 1))], [np.ones((1, n)), np.zeros((1, 1))]])
            x = np.linalg.solve(a, np.r_[-start[on], need])
            load = np.zeros(len(members))
            load[on] = x[:-1]
            if load.min() >= 0:
                break
            on &= load >= 0
        return outside, members, load, at

    def stress(self, gas, acceleration):
        outside, members, load, at = self.seat(gas, acceleration)
        arm = float(load @ at / load.sum()) - D["rod_w"] / 4                # the rod's half load acts at the middle of half its width
        bending = load.sum() * arm / (math.pi / 32 * ((2 * BORE) ** 4 - cp.PIN_BORE ** 4) / (2 * BORE))
        return np.tensordot(np.r_[outside, load], self.tensor[[0, 1, *members]], 1), bending, load / load.sum()

    def factors(self, states, limit):
        """Fatigue factor at each node over the states and rest, on the strength at its temperature, with the mean stress set against the yield strength.

        Planes that are squeezed all the time are left out, as in the head's sums on issue #14: a crack should not open there."""
        fatigue, still = (np.interp(self.hot, *zip(*get("piston", k)))[:, None] for k in ("fatigue", limit))
        i = np.arange(300) + 0.5
        tilt, turn = np.arccos(1 - i / 300), math.pi * (1 + 5 ** 0.5) * i   # planes spread evenly over half a sphere
        n = np.c_[np.cos(turn) * np.sin(tilt), np.sin(turn) * np.sin(tilt), np.cos(tilt)]
        pulls = np.stack([np.zeros((len(self.hot), 300)), *(np.einsum("nab,da,db->nd", t, n, n, optimize=True) for t in states)])
        top, bottom = pulls.max(0), pulls.min(0)
        used = np.where(top > 1, (top - bottom) / 2 / fatigue + np.maximum((top + bottom) / 2, 0) / still, 0).max(1)
        return 1 / np.maximum(used, 1e-3)


def beam(at):
    """How far the hollow pin gives at each place in at, mm, for 1 N at each other: bending and shear from the middle, one half."""
    d, b = 2 * BORE, cp.PIN_BORE
    i, area = math.pi / 64 * (d ** 4 - b ** 4), math.pi / 4 * (d ** 2 - b ** 2)
    stiff, shear = STEEL * i, STEEL / 2 / (1 + POISSON) * area / 2          # half the area carries the shear of a thin tube (recalled)
    x = np.linspace(0, at[-1], 2001)
    half = D["rod_w"] / 2
    out = np.zeros((len(at),) * 2)
    for j, place in enumerate(at):
        v = np.where(x < half, x / half, 1.0) * (x < place)                 # the rod's push grows evenly over its half width
        m = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(x))]
        m = np.where(x < place, m[np.searchsorted(x, place) - 1] - m, 0)
        turn = np.r_[0, np.cumsum((m[1:] + m[:-1]) / 2 * np.diff(x))] / stiff
        rate = turn + v / shear
        out[:, j] = np.interp(at, x, np.r_[0, np.cumsum((rate[1:] + rate[:-1]) / 2 * np.diff(x))])
    return out


def piston_loads(t, pressure, rpm):
    """Gas pressure (MPa) and acceleration (mm/s2) when the push on the pin is greatest, and at the greatest pull."""
    push = cp.pin_force(t, pressure, rpm)
    c = t.cyl[0]
    speed = (rpm * math.pi / 30) ** 2
    return [((pressure[k] - lc.bl.AMBIENT) / 1e6, float(c["a_piston"][k]) * speed * 1e3) for k in (int(push.argmax()), int(push.argmin()))]


def main():
    builds, shared, *_ = lc.engine_builds()
    strong = shared["single_cycle_peak"]
    speeds = {"Original": [2000, 7000, cp.NOW], "Modified original": [2000, 7000, cp.NEW]}
    histories = {b: cp.curves(builds, b, s) for b, s in speeds.items()}
    out = ["# Stress in the piston and the rod of the modified engine", "",
           "Written by `crank_parts_fem.py`; do not edit by hand. Every figure is calculated, from uncalibrated pressures and mostly assumed inputs (`crank-parts-inputs.json`). The shapes are those drawn in `model/original`, most of them assumed. Nothing has been built or tested.", "",
           f"The target for a fatigue factor is {cp.TARGET:g} (assumed). The original engine is worked out the same way, on the same assumed shape and alloy, as a yardstick.", ""]
    with tempfile.TemporaryDirectory(dir=paths.SCRATCH) as tmp:
        folder = Path(tmp)
        shapes = {"Original, 13:1": ("unmodified", rounded, "Original"), "Modified, 12:1": ("modified", rounded, "Modified original"), "Modified, 12:1, trial shape": ("modified", trial, "Modified original")}
        rows, places, pins = [], [], []
        for name, (variant, change, build) in shapes.items():
            p = Piston(step(folder, variant, "piston", change, f"piston{len(rows)}"))
            t = cp.train(variant)
            print(name, p.solid.count, "nodes,", round(p.mass, 1), "g", flush=True)
            at_bore = (np.hypot(p.solid.points[:, 1], p.solid.points[:, 2]) < BORE + 0.6) & (p.solid.points[:, 0] < END + 0.5)
            zones = {"pin bore": at_bore, "elsewhere": ~at_bore}
            lowest = {}                                                     # the worst case of each zone, strength and the pin, each found on its own

            def keep(key, factor, *case):
                if key not in lowest or factor < lowest[key][0]:
                    lowest[key] = factor, *case

            for (curve, rpm), history in histories[build].items():
                case = f"{rpm:,} rpm, {curve}"
                for label, k in (("average", 1.0), ("strongest", strong)):
                    done = [p.stress(*state) for state in piston_loads(t, lc.strongest(history, k), rpm)]
                    keep((label, "pin"), cp.goodman(-done[1][1], done[0][1], get("pin", "fatigue"), get("pin", "tensile")), case, done)
                    for limit in ("yield_aged", "yield_new"):
                        f = p.factors([d[0] for d in done], limit)
                        for title, zone in zones.items():
                            keep((label, title, limit), float(f[zone].min()), case, done, f)
            for label in ("average", "strongest"):
                cells = [lowest[label, title, limit] for limit in ("yield_aged", "yield_new") for title in zones]
                rows.append([name, f"{p.mass:.0f}", label, *(f"{low:.2f} ({case})" for low, case, *_ in cells)])
                bend, case, done = lowest[label, "pin"]
                pins.append([name, label, f"{done[0][1]:.0f}", f"{bend:.2f} ({case})", ", ".join(f"{v:.0%}" for v in done[0][2])])
            for title, zone in zones.items():
                _, _, done, f = lowest["average", title, "yield_aged"]
                high = np.linalg.eigvalsh(done[0][0])
                for v, where in p.solid.highest(np.where(zone, 1 / f, -1), 3):
                    n = int(np.argmin(np.linalg.norm(p.solid.points - where, axis=1)))
                    places.append([name, title, str(where), f"{1 / v:.2f}", f"{high[n, 2]:.0f}", f"{high[n, 0]:.0f}", f"{p.hot[n]:.0f}"])
        out += ["## Piston", "", f"Half the piston, with a {RADIUS} mm radius where the bosses meet the crown (assumed; the model draws a sharp corner). The pin is a beam that presses on {STRIPS} lengths of each boss, and the sum works out how the load divides between them. "
                f"The alloy is forged 2618-T6 (assumed), with its documented fatigue strength when hot. The metal is at {get('piston', 'zone_boss')} °C round the pin and {get('piston', 'zone_crown')} °C at the crown (assumed). The mean stress is set against the yield strength left after long heating. The stress from uneven heating is left out. "
                "Places that stay squeezed through the whole cycle are left out, because a crack should not open there. The trial shape has bosses of 12.5 mm radius round the pin in place of 11, which widen from 25 to 42 mm where they meet the crown, with a 4 mm radius on the inner face. It is not drawn in the model. Each factor is the lowest over the three speeds and the two torque curves, and the speed and curve that give it follow in brackets.", ""]
        out += cp.mod.table(["Piston", "Mass, g", "Cycle", "Lowest factor in the pin bore", "Lowest factor elsewhere", "Pin bore, strength as forged", "Elsewhere, strength as forged"], rows)
        out += ["Where the average cycle gives the lowest factors. Places are mm from the middle of the pin: along the pin, across it and up towards the crown.", ""]
        out += cp.mod.table(["Piston", "Zone", "Place", "Factor", "Highest pull at firing, MPa", "Highest squeeze at firing, MPa", "Temperature, °C"], places)
        out += ["## Piston pin", "", "Bending at the middle of the pin with the load where the piston sum puts it. The last column is the share of a boss's load on each length, from the rod outwards.", ""]
        out += cp.mod.table(["Piston", "Cycle", "Bending, MPa", "Fatigue factor", "Share of the load"], pins)

        cap = lambda text: text.replace("piece: count = 0", "piece: count = 1")  # noqa: E731
        import rod as rod_study
        out += ["## Rod", "", f"Half the original rod with its cap as one piece, over the whole cycle, by the method of `tools/strength/crank/rod.py`. The outline is assumed. The steel is taken at {get('rod', 'fatigue')} MPa reversed fatigue strength and {get('rod', 'tensile')} MPa tensile strength (assumed). The screws' clamp is left out.", ""]
        mesh = folder / "rod.msh"
        subprocess.run([sys.executable, str(ROOT / "tools/strength/crank/rod_mesh.py"), str(mesh), "3", "0.35" if FINE else "0.5", "24" if FINE else "18",
                        str(step(folder, "modified", "rod")), str(step(folder, "modified", "rod", cap, "cap"))], check=True)
        rows = []
        solver = Fem(str(mesh), STEEL, POISSON)
        unit = rod_study.unit_loads(solver, D["rod_bore"] / 2, D["gudgeon_d"] / 2 + 0.015, D["rod_shell_w"] / 2, D["rod_len"], HEAVY * 1e-6, held=75)
        z = unit["points"][:, 2]
        zones = {"small end and shank": z > 30, "big end above the joint": (z > 1) & (z <= 30), "cap and joint": z <= 1}
        for name, (build, variant, heavier) in cp.ENGINES.items():
            named = {f"{c}_{rpm}": h for (c, rpm), h in histories[build].items()}
            for label, k in (("average", 1.0), ("strongest", strong)):
                f = rod_study.over_cycle(unit, named, cp.group_mass(variant, heavier) / 1e6, D["stroke"] / 2, math.pi / 4 * D["bore"] ** 2, get("rod", "fatigue"), get("rod", "tensile"), k)
                cells = []
                for zone in zones.values():
                    low = {n: float(v[zone].min()) for n, v in f.items()}
                    worst = min(low, key=low.get)
                    cells.append(f"{low[worst]:.2f} ({int(worst.split('_')[1]):,} rpm, {worst.split('_')[0]})")
                rows.append([name, label, *cells])
        out += cp.mod.table(["Engine", "Cycle", *(f"Lowest factor, {n}" for n in zones)], rows)
    text = "\n".join(out).rstrip() + "\n"
    print(text)
    if not FINE:
        (HERE / "crank_parts_fem.md").write_text(text)


if __name__ == "__main__":
    main()
