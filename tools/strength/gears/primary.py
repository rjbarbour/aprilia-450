#!/usr/bin/env python3
"""Bending at the tooth roots and contact pressure of the custom engine's primary gears (issue #251).

    python3 tools/strength/gears/primary.py [--fine 0.06] [--load-only]

The drawn teeth have sharp roots, because the drawing tool leaves the root curve out. This script therefore makes the
teeth as a hob cuts them, with the root curve of the ISO 53 basic rack A, and solves each gear's section by finite elements at two
element sizes. The load is the torque between crank and clutch on the upper torque estimate, from tools/cranktrain
and tools/loadcases, with the twisting vibration in it. The strengths are those of ISO 6336-5.
Lengths are in mm, forces in N, stresses in MPa. Takes about a minute and a half.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

import gmsh
import numpy as np
import pypardiso
import scipy.sparse as sp

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "model"), str(ROOT / "tools/cranktrain")]
import paths  # noqa: E402

E, NU = 206000., .3                              # steel, recalled
ALPHA = math.radians(20)                         # pressure angle, as the drawing tool's `gear` makes it
RACK = 1.25, .38                                 # tooth depth below the pitch line and root radius, in modules: ISO 53 rack A, recalled
DYNAMIC = 1.25                                   # assumed, as in model/checks/hand_stress.py: tooth errors; the shaft's own vibration is already in the torque
MISALIGNED = .020                                # mm across the face, assumed: tooth direction errors and bending of the shafts together
STIFF = 1000 * json.loads((ROOT / "tools/cranktrain/inputs.json").read_text())["twist"]["mesh_stiffness"]["value"]  # N/mm for each mm of movement and of face width, recalled
SURFACE = .95                                    # assumed: oil film, speed and roughness together, on the contact strength
HOURS, FULL = 500, .03                           # life wanted and share of it at full throttle (design basis, section 2)
FAST = 6000, 9000                                # rpm between which the time at full throttle is spread evenly, assumed
WEAR = math.log(500) / math.log(1.6)             # contact strength is 1.6 times higher at 1e5 loads than at 5e7: ISO 6336-2, recalled
# ISO 6336-5:2016, table 1, case-hardened wrought steel: nominal stress numbers for bending and contact, MPa (documented)
GRADES = {"ML": (312, 1300), "MQ, core at least 25 HRC, lower": (425, 1500), "MQ, core at least 25 HRC, upper": (461, 1500),
          "MQ, core at least 30 HRC": (500, 1500), "ME": (525, 1650)}
TEST_GEAR = 2.0                                  # recalled, ISO 6336-3: the root of the standard's test gears carried twice the nominal stress number
CHOSEN, TARGET = "MQ, core at least 25 HRC, lower", 1.5
SPEEDS = 2000, 4000, 6000, 7000, 7500, 8000, 8200, 8300, 8400, 8500, 8700, 9000


def read(part, pattern):
    return float(re.search(pattern, (paths.PROJECT / f"{part}.part.txt").read_text(encoding="utf-8")).group(1))


def involute(a):
    return math.tan(a) - a


class Gear:
    def __init__(self, teeth, module):
        self.z, self.m = int(teeth), module
        self.r = teeth * module / 2
        self.base, self.tip, self.root = self.r * math.cos(ALPHA), self.r + module, self.r - RACK[0] * module
        self.half = math.pi / 2 / teeth + involute(ALPHA)

    def angle(self, radius):
        """From the tooth's centre line to its flank."""
        return self.half - involute(math.acos(min(1., self.base / radius)))

    def outline(self, n=60, flank=40):
        """Radius and angle from the tooth's centre line, from the middle of the space to the tip. The first n points are the root curve."""
        depth, rho = RACK[0] * self.m, RACK[1] * self.m
        a = depth - rho
        e = math.pi * self.m / 4 - depth * math.tan(ALPHA) - rho * (1 - math.sin(ALPHA)) / math.cos(ALPHA)
        out = []
        for t in np.linspace(math.pi / 2, ALPHA, n):         # t: slope of the line from the hob's corner through the pitch point
            turn = (e - a / math.tan(t)) / self.r
            x, y = a / math.tan(t) + rho * math.cos(t), self.r - a - rho * math.sin(t)
            x, y = x * math.cos(turn) + y * math.sin(turn), -x * math.sin(turn) + y * math.cos(turn)
            out.append((math.hypot(x, y), math.pi / self.z - math.atan2(x, y)))
        start = out[-1][0]
        if abs(out[-1][1] - self.angle(start)) * start > 1e-6:
            raise SystemExit("the root curve does not meet the flank")
        return out + [(r, self.angle(r)) for r in np.linspace(start, self.tip, flank)[1:]], n


def section(g, bore, fine, contacts, slot=None, slot_at=0., coarse=2.):
    """Highest tension at the roots of the loaded tooth, for 1 N on each mm of face at each radius in `contacts`.

    Plane strain. The bore is held, except in the key's slot (width, distance of its floor from the centre)."""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    geo = gmsh.model.geo
    half, n = g.outline()
    at = lambda r, t: (r * math.sin(t), r * math.cos(t), 0)  # noqa: E731
    middle = geo.addPoint(0, 0, 0, coarse)
    lines, roots, first, last = [], [], None, None
    for k in range(g.z):
        turn, near = 2 * math.pi * k / g.z, k in (0, 1, g.z - 1)
        size = [(fine if i < n else 3 * fine) if near else .7 * coarse for i in range(len(half))]
        left = [geo.addPoint(*at(r, turn - t), s) for (r, t), s in zip(half, size)]
        right = [geo.addPoint(*at(r, turn + t), s) for (r, t), s in zip(half, size)][::-1]
        if last:
            lines.append(geo.addCircleArc(last, middle, left[0]))
        first = first or left[0]
        one = [geo.addSpline(left[:n]), geo.addSpline(left[n - 1:]), geo.addLine(left[-1], right[0]), geo.addSpline(right[:1 - n]), geo.addSpline(right[-n:])]
        lines += one
        roots += [one[0], one[-1]] if near else []
        last = right[-1]
    lines.append(geo.addCircleArc(last, middle, first))
    r = bore / 2
    around = [geo.addPoint(*at(r, slot_at + k * math.pi / 2), coarse) for k in ((1, 2, 3) if slot else range(4))]
    if slot:
        out = math.asin(slot[0] / 2 / r)
        floor = math.atan2(slot[0] / 2, slot[1]), math.hypot(slot[0] / 2, slot[1])
        p = [geo.addPoint(*at(*q), .4) for q in ((r, slot_at - out), (floor[1], slot_at - floor[0]), (floor[1], slot_at + floor[0]), (r, slot_at + out))]
        free = [geo.addLine(a, b) for a, b in zip(p, p[1:])]
        around = [p[-1], *around, p[0]]
        held = [geo.addCircleArc(a, middle, b) for a, b in zip(around, around[1:])]
    else:
        free, held = [], [geo.addCircleArc(a, middle, b) for a, b in zip(around, around[1:] + around[:1])]
    geo.addPlaneSurface([geo.addCurveLoop(lines), geo.addCurveLoop(free + held)])
    geo.synchronize()
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.generate(2)
    gmsh.model.mesh.setOrder(2)
    tags, x, _ = gmsh.model.mesh.getNodes()
    x = x.reshape(-1, 3)[:, :2]
    number = np.zeros(int(tags.max()) + 1, int)
    number[tags.astype(int)] = np.arange(len(tags))
    T = number[gmsh.model.mesh.getElements(2)[2][0].astype(int)].reshape(-1, 6)
    on = lambda chosen: np.unique(np.concatenate([number[gmsh.model.mesh.getNodes(1, c, includeBoundary=True)[0].astype(int)] for c in chosen]))  # noqa: E731
    held, roots = on(held), on(roots)
    gmsh.finalize()
    used = np.unique(T)                          # the centre point belongs to no element
    new = np.full(len(x), -1)
    new[used] = np.arange(len(used))
    x, T, held, roots = x[used], new[T], new[held], new[roots]

    c = E / ((1 + NU) * (1 - 2 * NU))
    D = np.array([[c * (1 - NU), c * NU, 0], [c * NU, c * (1 - NU), 0], [0, 0, c * (1 - 2 * NU) / 2]])

    def strain(a, b):
        q = 1 - a - b
        d = np.array([[1 - 4 * q] * 2, [4 * a - 1, 0], [0, 4 * b - 1], [4 * (q - a), -4 * a], [4 * b, 4 * a], [-4 * b, 4 * (q - b)]])
        J = np.einsum("eia,ib->eab", x[T], d)
        s = np.einsum("ib,ebc->eic", d, np.linalg.inv(J))
        B = np.zeros((len(T), 3, 12))
        B[:, 0, 0::2] = B[:, 2, 1::2] = s[:, :, 0]
        B[:, 1, 1::2] = B[:, 2, 0::2] = s[:, :, 1]
        return B, np.abs(np.linalg.det(J)) / 2

    K = 0
    for a, b in ((1 / 6, 1 / 6), (2 / 3, 1 / 6), (1 / 6, 2 / 3)):
        B, w = strain(a, b)
        K = K + np.einsum("eki,kl,elj,e->eij", B, D, B, w / 3, optimize=True)
    dof, size = (2 * T[:, :, None] + np.arange(2)).reshape(-1, 12), 2 * len(x)
    K = sp.csr_matrix((K.ravel(), (np.repeat(dof, 12, 1).ravel(), np.tile(dof, (1, 12)).ravel())), shape=(size, size))
    stop = np.zeros(size)
    stop[2 * held] = stop[2 * held + 1] = 1e10
    F = np.zeros((size, len(contacts)))
    radius, turn = np.hypot(*x.T), np.arctan2(x[:, 0], x[:, 1])
    flank = np.array([g.angle(min(max(q, g.base * 1.0000001), g.tip)) for q in radius])
    for j, q in enumerate(contacts):             # on the right flank of the first tooth, along the line of action, spread over 0.7 mm
        chosen = np.where((np.abs(turn - flank) * radius < 2e-4) & (np.abs(radius - q) < .35) & (turn > 0))[0]
        w = .36 - np.abs(radius[chosen] - q)
        w /= w.sum()
        t, press = g.angle(q), math.acos(g.base / q)
        F[2 * chosen, j] = w * (-math.cos(t) * math.cos(press) - math.sin(t) * math.sin(press))
        F[2 * chosen + 1, j] = w * (math.sin(t) * math.cos(press) - math.cos(t) * math.sin(press))
    u = np.asarray(pypardiso.spsolve((K + sp.diags(stop)).tocsr(), F)).reshape(size, -1)
    pypardiso.ps.free_memory(everything=True)
    S = np.zeros((len(x), 3, len(contacts)))
    for i, corner in enumerate(((0, 0), (1, 0), (0, 1), (.5, 0), (.5, .5), (0, .5))):
        np.add.at(S, T[:, i], np.einsum("kl,eli,eij->ekj", D, strain(*corner)[0], u[dof], optimize=True))
    S = S[roots] / np.bincount(T.ravel(), minlength=len(x))[roots, None, None]
    return ((S[:, 0] + S[:, 1]) / 2 + np.hypot((S[:, 0] - S[:, 1]) / 2, S[:, 2])).max(0)


def torques():
    """Highest and lowest torque between crank and clutch over a cycle at each speed, N m at the crank, on the upper torque estimate."""
    import twist
    lc = twist.cases()
    upper = lc.upper_torque()["Custom"]
    shapes = {"as drawn": twist.model()[:2], "clutch basket twice as heavy": twist.model(basket=2.)[:2]}
    out = {}
    for rpm in SPEEDS:
        p = lc.history(lc.reaching(lc.custom, rpm, upper(rpm))[0])
        F, strong = twist.harmonics(p, rpm), twist.harmonics(lc.strongest(p, twist.STRONG), rpm)
        for name, (J, K), h, damping in [("1% damping", shapes["as drawn"], F, .01), ("2% damping", shapes["as drawn"], F, .02), ("4% damping", shapes["as drawn"], F, .04),
                                         ("strongest single cycles, 1% damping", shapes["as drawn"], strong, .01), ("clutch basket twice as heavy, 2% damping", shapes["clutch basket twice as heavy"], F, .02)]:
            out.setdefault(name, []).append(twist.response(J, K, None, rpm, damping, h)[1])
    print("Torque between crank and clutch on the upper torque estimate, N m at the crank (calculated; the damping is assumed)")
    print("  rpm                                       " + "".join(f"{r:6d}" for r in SPEEDS))
    for name, row in out.items():
        print(f"  {name:42s}" + "".join(f"{v:6.0f}" for v in row))
    return {name: np.array(row) for name, row in out.items()}


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--fine", type=float, default=.06, help="element size at the tooth roots; twice this is solved too")
    ask = ask.parse_args()
    module = read("primary_pinion", r"gear\(\d+, module: ([\d.]+)")
    pinion, wheel = Gear(read("primary_pinion", r"gear\((\d+),"), module), Gear(read("clutch_basket", r"gear\((\d+),"), module)
    face = min(read("primary_pinion", r"= extrude\(plan, ([\d.]+)"), read("clutch_basket", r"primary_gear = extrude\(gear_plan, ([\d.]+)"))
    bore = read("primary_pinion", r"circle\(d: ([\d.]+)")
    wide, tall, middle = (float(v) for v in re.search(r"rect\(([\d.]+), ([\d.]+), center: \[0, ([\d.]+)\]", (paths.PROJECT / "primary_pinion.part.txt").read_text()).groups())
    slot = wide, middle + tall / 2

    line = (pinion.r + wheel.r) * math.sin(ALPHA)                                # between the two base circles, along the line of action
    reach = [math.sqrt(g.tip ** 2 - g.base ** 2) for g in (pinion, wheel)]
    pitch = math.pi * module * math.cos(ALPHA)
    print(f"Teeth {pinion.z} and {wheel.z}, module {module:g}, face {face:g} mm. Contact ratio {(sum(reach) - line) / pitch:.2f}\n")
    alone = [math.hypot(g.base, line - other + pitch) for g, other in ((pinion, reach[1]), (wheel, reach[0]))]
    print(f"Highest root stress for 1 N on each mm of face, with a hobbed root of {RACK[1] * module:.2f} mm radius on the hob")
    print("                                  element size   load at the tip   where one pair carries it all")
    worst = {}
    for name, g, hole, cases in (("pinion", pinion, bore, [(None, 0., ""), (slot, 0., ", slot under the tooth"), (slot, math.pi / pinion.z, ", slot under the space")]), ("wheel", wheel, 2 * wheel.root - 25, [(None, 0., "")])):
        found = []
        for key, turn, note in cases:
            for size in ((2 * ask.fine, ask.fine) if key is None else (ask.fine,)):
                found.append(section(g, hole, size, [g.tip - .3, alone[g is wheel]], key, turn))
                print(f"  {name + note:32s}{size:8.2f}{found[-1][0]:18.3f}{found[-1][1]:18.3f}")
        if np.abs(found[0] / found[1] - 1).max() > .02:
            raise SystemExit("the two element sizes do not agree")
        worst[name] = np.max(found[1:], 0)

    print()
    torque = torques()
    b_h = face / (module * (1 + RACK[0]))
    power = b_h ** 2 / (1 + b_h + b_h ** 2)
    speeds = np.linspace(*FAST, 61)
    loads = HOURS * FULL * 60 * speeds.mean() / 2                                 # a tooth meets the highest torque once in the two turns of a cycle
    one = reach[0] - pitch                                                        # radius of the pinion's flank where one pair begins to carry the load
    radius = one * (line - one) / line

    def uneven(w):
        return 1 + MISALIGNED * STIFF / (2 * w * DYNAMIC)

    def pressure(value):
        w = value * 1e3 / pinion.base / face                                      # N on each mm of face
        return np.sqrt(w * DYNAMIC * uneven(w) * E / (2 * (1 - NU ** 2)) / math.pi / radius)

    def pitting(row, strength):
        """Factor on the contact stress at which the full-throttle running would use up the life."""
        used = loads / 5e7 * np.mean((pressure(np.interp(speeds, SPEEDS, row)) / (strength * SURFACE)) ** WEAR)
        return used ** (-1 / WEAR)

    print(f"\nIn {HOURS} hours each tooth takes about {loads / 1e6:.1f} million loads at full throttle, past the 3 million at which the bending strength levels out (recalled)")
    print(f"The load is multiplied by {DYNAMIC} for tooth errors and by the factors below for {MISALIGNED * 1e3:.0f} micrometres of misalignment across the face (assumed)\n")
    print("                                           highest  uneven load       root stress, MPa  lowest factor   highest contact  factor")
    print("                                           torque   bending contact   pinion   wheel    in bending      stress, MPa      in contact")
    bend, contact = GRADES[CHOSEN]
    root = {}
    for name, row in torque.items():
        w = row.max() * 1e3 / pinion.base / face
        stress = [w * DYNAMIC * uneven(w) ** power * worst[g][1] for g in ("pinion", "wheel")]
        root[name] = max(stress)
        print(f"  {name:42s}{row.max():4.0f}{uneven(w) ** power:9.2f}{uneven(w):8.2f}{stress[0]:11.0f}{stress[1]:8.0f}{TEST_GEAR * bend / max(stress):13.2f}{pressure(row.max()):16.0f}{pitting(row, contact):14.2f}")
    print(f"\nThese factors are for case-hardened steel of grade {CHOSEN}")
    print(f"The target in bending is {TARGET} on the average cycle at 1% damping (chosen for this project). In contact it is 1.0 over the life, on a strength that 99 in 100 gears reach")
    print("\nFactors for each grade in ISO 6336-5, average cycle at 1% damping")
    print("                                      allowed root stress, MPa   factor   contact strength, MPa   factor")
    for grade, (bend, contact) in GRADES.items():
        print(f"  {grade:36s}{TEST_GEAR * bend:12.0f}{TEST_GEAR * bend / root['1% damping']:18.2f}{contact:16.0f}{pitting(torque['1% damping'], contact):16.2f}")
    need = TARGET * root['1% damping'] / TEST_GEAR
    print(f"\nLowest nominal bending stress number that meets the target: {need:.0f} MPa")


if __name__ == "__main__":
    main()
