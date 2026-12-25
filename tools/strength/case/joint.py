#!/usr/bin/env python3
"""Whether the screws of the joint between the case halves hold it, from the unit loads of unit_loads.py.

    python3 tools/strength/case/joint.py CASE.msh UNIT.npz PRESSURES.npz [MOUNTS.npz]

The two halves were solved as one solid body, so the stress on the plane between them (x = 0) is the load that the joint has
to pass on. Each small piece of that plane is counted with its nearest screw. The report gives, for each screw, the largest
pull that tries to open the joint there and the largest force that tries to slide it, over the cycle and the speeds in
PRESSURES.npz, and the friction that the clamp has left while it is pulled. With MOUNTS.npz, from unit_loads.py --mounts, it gives
the same for the landings of mounts.py with LANDING at the rear wheel. The stress on one screw's area is taken as even.
A real joint slides and opens a little before that, so these are loads and not a proof that the joint stays shut.

The clamp follows from the torque and the friction, which is known only within a range. The lowest clamp has to stop the joint
from sliding, and the highest one, with the case hot, must not strip the thread or stretch the screw.
"""
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import mounts  # noqa: E402
import walls  # noqa: E402
from unit_loads import MODULUS, POISSON, read  # noqa: E402

SOURCE = HERE.parents[2] / "model/source"
FRICTION = .12                  # aluminium on aluminium with sealant: assumed
TORQUE = {"m6": 9., "m7": 15.}         # N m: chosen here
THREAD = .10, .14               # friction in the thread and under the head, for screws with a friction coating: to be asked of the maker. Within class B
#                                 of VDI 2230, 0.08 to 0.16 (documented: https://media.bossard.com/-/media/bossard-group/website/documents/technical-resources/en/f-045-en.pdf)
LANDING = 6500.                 # N at the rear wheel, assumed (docs/design-basis.md)
PITCH, WASHER = 1., {"m6": (12., 10.), "m7": (14.5, 14.5)}      # mm: outside of the washer or flange, and of the face that turns
SETTLE = .008                   # mm that the joint's four faces and the thread settle by after tightening: recalled
HOT, GROW, STEEL = 100., 9e-6, 205e3            # K; aluminium's growth over steel's for each K, recalled; N/mm2
SCREW_YIELD, CASE_YIELD = 940., 165.            # MPa: class 10.9 (documented, ISO 898-1); A356-T6 (recalled)
DOWEL_DEEP = 6.                 # mm of a ring dowel in each half


def screws():
    """Number, place (y, z), size, length, thread engaged and dowel's outside diameter of each joint screw, from the model's source."""
    left, right, whole = ((SOURCE / f).read_text() for f in ("case_left.part.txt", "case_right.part.txt", "main.asm.txt"))
    at = {int(n): (float(y), float(z)) for n, y, z in re.findall(r"frame joint_screw_(\d+) = place\(origin: \[[-\d.]+, ([-\d.]+), ([-\d.]+)\]", left)}
    size = {int(n): (s, float(l)) for n, s, l in re.findall(r"use case_screw_(\d+) = part\(\"case_screw_(m\d)\.part\", length: ([\d.]+)", whole)}
    seat = {int(n): float(x) for n, x in re.findall(r"frame joint_screw_(\d+) = place\(origin: \[([-\d.]+),", left)}
    dowel = {}
    for places, d in re.findall(r"case_dowels\w* = hole\(joint_taps, at: \[(.*?)\], d: ([\d.]+)", right):
        dowel.update({(float(y), float(z)): float(d) for y, z in re.findall(r"\[([-\d.]+), ([-\d.]+)\]", places + "]")})
    return [(n, at[n], size[n][0], size[n][1], size[n][1] - seat[n] - (6.3 if at[n] in dowel else 0), dowel.get(at[n])) for n in sorted(at)]


def cut_area(corners):
    """Area and middle of the piece of the plane x = 0 inside each tetrahedron."""
    area, middle = np.zeros(len(corners)), np.zeros((len(corners), 2))
    for e, c in enumerate(corners):
        points = []
        for i in range(4):
            for j in range(i):
                a, b = c[i, 0], c[j, 0]
                if (a > 0) != (b > 0):
                    points.append((c[i] + (c[j] - c[i])*a/(a - b))[1:])
        p = np.array(points)
        middle[e] = p.mean(0)
        q = p[np.argsort(np.arctan2(*(p - middle[e]).T))]
        r = np.roll(q, 1, 0)
        area[e] = abs((q[:, 0]*r[:, 1] - q[:, 1]*r[:, 0]).sum())/2
    return area, middle


def tighten(size, length, engaged, friction):
    """Clamp in N at the chosen torque, what it loses as the faces settle, what it gains when hot, and the factors of screw, thread and seat."""
    d = float(size[1:])
    pitch_d, root, area = d - .6495*PITCH, d - .9382*PITCH, math.pi/4*(d - .9382*PITCH)**2
    out, turning = WASHER[size]
    hole = d + .6
    clamp = TORQUE[size]*1e3/(.159*PITCH + .577*pitch_d*friction + (turning + hole)/4*friction)
    twist = clamp*(.159*PITCH + .577*pitch_d*friction)/(math.pi/16*root**3)
    grip = length - engaged
    screw = STEEL/(.9*d/area + grip/area)                       # half a diameter of give at the head and .4 in the thread
    metal = MODULUS*math.pi/4*((out + .15*grip)**2 - hole**2)/grip
    both = 1/(1/screw + 1/metal)
    hot = clamp + GROW*HOT*grip*both
    return {"clamp": clamp, "settle": SETTLE*both, "hot": hot,
            "screw": SCREW_YIELD/max(math.hypot(clamp/area, 3**.5*twist), math.hypot(hot/area, 3**.5*twist/2)),
            "thread": .58*CASE_YIELD*.7*math.pi*d*engaged/hot, "seat": hot/(math.pi/4*(out**2 - hole**2))}


def shares(mesh, unit, names, screw):
    """The force that each unit load passes through the joint at each screw, N, and the area of the joint there."""
    x, tets, grad, _ = read(mesh)
    side = x[tets[:, :4], 0]
    some = np.where((side.max(1) > 0) & (side.min(1) <= 0))[0]
    area, middle = cut_area(x[tets[some, :4]])
    grad, tets = grad[some].mean(1), tets[some]
    lam, mu = MODULUS*POISSON/((1 + POISSON)*(1 - 2*POISSON)), MODULUS/(2*(1 + POISSON))
    nearest = np.argmin(np.linalg.norm(middle[:, None] - np.array([s[1] for s in screw])[None], axis=2), 1)
    force = {}
    for name in names:
        h = np.einsum("eia,eib->eab", grad, unit[name + "_u"][tets].astype(float))     # h[a, b] = du_b/dx_a
        pull = lam*np.trace(h, axis1=1, axis2=2) + 2*mu*h[:, 0, 0]
        traction = np.stack([pull, mu*(h[:, 0, 1] + h[:, 1, 0]), mu*(h[:, 0, 2] + h[:, 2, 0])], 1)*area[:, None]
        force[name] = np.stack([np.bincount(nearest, traction[:, k], len(screw)) for k in range(3)], 1)
    return force, np.bincount(nearest, area, len(screw))


class Worst:
    """The largest pull and slide at each screw, and the least friction over slide, over all the load cases added."""

    def __init__(self, clamp):
        self.clamp, self.pull, self.slide, self.ratio = clamp, 0., 0., np.full(len(clamp), 9e9)

    def add(self, f):
        """f: load case, screw, (pull, slide y, slide z)."""
        slide = np.linalg.norm(f[:, :, 1:], axis=2)
        self.pull, self.slide = np.maximum(self.pull, f[:, :, 0].max(0)), np.maximum(self.slide, slide.max(0))
        self.ratio = np.minimum(self.ratio, (FRICTION*(self.clamp - f[:, :, 0])/slide).min(0))

    def table(self, screw, area):
        print("screw  size  place y, z        joint area  largest pull  largest slide  least clamp  friction over slide, least")
        for i, (n, at, size, *_, dowel) in enumerate(screw):
            ring = f"  ring dowel {dowel:g} mm, {self.slide[i]/dowel/DOWEL_DEEP:.0f} MPa if it carries all of the slide" if dowel else ""
            print(f"{n:5}  {size.upper():4}  {at[0]:7.1f} {at[1]:7.1f}  {area[i]:8.0f} mm2  {self.pull[i]/1e3:8.2f} kN  {self.slide[i]/1e3:9.2f} kN  "
                  f"{self.clamp[i]/1e3:8.1f} kN  {self.ratio[i]:8.2f}{ring}")


def main(mesh, unit, pressures, landing=None):
    screw = screws()
    print(f"Tightening torque {TORQUE['m6']:g} N m for M6 and {TORQUE['m7']:g} N m for M7, friction {THREAD[0]} to {THREAD[1]}. Calculated.")
    low = []
    for size in TORQUE:
        those = [s for s in screw if s[2] == size]
        for friction in THREAD:
            t = [tighten(size, *s[3:5], friction) for s in those]
            show = {k: (min if k in ("screw", "thread") else max)(v[k] for v in t) for k in t[0]}
            print(f"  {size.upper()} friction {friction}: clamp {show['clamp']/1e3:.1f} kN, less {show['settle']/1e3:.1f} as the faces settle; "
                  f"{show['hot']/1e3:.1f} kN with the case {HOT:g} K warmer; factor on yield {show['screw']:.2f} for the screw, {show['thread']:.2f} for the "
                  f"thread in the case; {show['seat']:.0f} MPa under the head")
    for s in screw:
        t = tighten(s[2], *s[3:5], THREAD[1])
        low.append(t["clamp"] - t["settle"])
    d = np.load(unit)
    force, area = shares(mesh, d, walls.LOADS + ["pressL", "pressR"], screw)
    opens, shell = walls.stretch(d)
    train, geometry = walls.lc.custom_train()
    p = np.load(pressures)
    worst, sums = Worst(np.array(low)), {}
    for warm in (0, 100):
        steady = sum(walls.shell_pressure(warm, opens[s], shell)*force["press" + s] for s in "LR")
        for name in p.files:
            history = walls.cycle(train, geometry, p[name], int(name.split("_")[1]))/1e4
            f = np.einsum("lsk,lt->tsk", np.stack([force[k] for k in walls.LOADS]), history) + steady
            worst.add(f)
            sums[warm, name] = np.linalg.norm(f.sum(1)[:, 1:], axis=1).max()
    slid = max(sums, key=sums.get)
    print(f"\nRunning. Joint area {area.sum():.0f} mm2; least clamp {sum(low)/1e3:.0f} kN in all; friction {FRICTION} (assumed). Calculated.")
    print(f"Largest sliding force on the whole joint {sums[slid]/1e3:.1f} kN ({slid[1]}, case {slid[0]} K warmer), against {FRICTION*sum(low)/1e3:.1f} kN of friction")
    worst.table(screw, area)
    if landing:
        file = np.load(landing)
        raw = {k: file[k] for k in file.files if k.endswith("_u") or k == "X"}
        moves = mounts.movements(raw)
        force, area = shares(mesh, raw, moves["names"], screw)
        each = np.stack([force[n] for n in moves["names"]])/mounts.UNIT
        f = np.stack([np.einsum("lsk,l->sk", each, one) for _, one, _ in mounts.landings(moves)])*LANDING
        worst = Worst(np.array(low))
        worst.add(f)
        print(f"\nLanding with {LANDING/1e3:g} kN at the rear wheel (assumed), the worst of {len(f)} cases, without the running loads. Calculated.")
        whole = np.linalg.norm(f.sum(1)[:, 1:], axis=1).max()
        print(f"Largest sliding force on the whole joint {whole/1e3:.1f} kN")
        worst.table(screw, area)


if __name__ == "__main__":
    main(*sys.argv[1:])
