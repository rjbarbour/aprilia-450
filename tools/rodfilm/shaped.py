"""Least oil film in a rod bearing whose bore bends under the film's own pressure and the rod's own mass.

film.py takes the bore as round and rigid, which lets it use the mobility method. Here Reynolds' equation is solved at every step for a
round shaft in a bore of any shape. The bore's shape is a sum of waves round it. How far each wave of pressure bends the bore comes
from the finite element sum of the rod (bore-shape.json, written by tools/strength/crank/rod.py --bore). At each step the shaft and the bore move at
the speeds that make the film's pressure carry the load and match the bore's shape. Oil is at ambient pressure at both edges, negative
pressure is set to zero, the oil's viscosity does not rise with pressure, the bore keeps one shape across its width, and the shaft is
round and stays parallel to the bore. With a stiff bore the answer has to agree with film.py. Written from published theory.
"""
import math

import numba as nb
import numpy as np

AROUND, MODES, ACROSS = 360, 5, 12


@nb.njit(cache=True)
def pressures(h, sources, half):
    """Pressure for each column of `sources`, on a grid round the bearing and across half its width, before negative values are cut off."""
    step = 2*math.pi/AROUND
    ahead = np.empty(AROUND)
    for i in range(AROUND):
        ahead[i] = ((h[i] + h[(i+1) % AROUND])/2)**3/step**2
    many = sources.shape[1]
    out = np.zeros((many, AROUND, ACROSS))
    d, x, u = np.empty(AROUND), np.empty((AROUND, many)), np.empty(AROUND)
    for k in range(MODES):
        wave, share = (2*k + 1)*math.pi/(2*half), 4/((2*k + 1)*math.pi)*(-1)**k
        for i in range(AROUND):
            d[i] = -(ahead[i] + ahead[i-1]) - wave**2*h[i]**3
            for q in range(many):
                x[i, q] = share*sources[i, q]
            u[i] = 0.
        corner = ahead[-1]                              # joins the last point to the first
        gamma = -d[0]
        d[0] -= gamma
        d[-1] -= corner*corner/gamma
        u[0], u[-1] = gamma, corner
        for i in range(1, AROUND):
            w = ahead[i-1]/d[i-1]
            d[i] -= w*ahead[i-1]
            u[i] -= w*u[i-1]
            for q in range(many):
                x[i, q] -= w*x[i-1, q]
        u[-1] /= d[-1]
        for q in range(many):
            x[-1, q] /= d[-1]
        for i in range(AROUND-2, -1, -1):
            u[i] = (u[i] - ahead[i]*u[i+1])/d[i]
            for q in range(many):
                x[i, q] = (x[i, q] - ahead[i]*x[i+1, q])/d[i]
        ratio = corner/gamma
        for q in range(many):
            f = (x[0, q] + ratio*x[-1, q])/(1 + u[0] + ratio*u[-1])
            for j in range(ACROSS):
                c = math.cos(wave*(j + .5)*half/ACROSS)
                for i in range(AROUND):
                    out[q, i, j] += (x[i, q] - u[i]*f)*c
    return out


@nb.njit(cache=True)
def follow(load, spin, own, stiff, waves, degree, radius, width, clearance, viscosity, steps=10, cycles=2):
    """The film and its pressure through the cycle.

    load    (720, 2), on the shaft, N, in the bore's own axes
    spin    (720), the shaft's turning speed against the bore, rad/s
    own     (720, waves), the shape that the rod's other loads give the bore, with the load itself spread as one wave of pressure; over the clearance
    stiff   (waves, waves), force in each wave of pressure, N, for a shape of one clearance in each wave
    waves   (waves, AROUND), the waves round the bore
    degree  seconds that one degree takes

    Returns the film round the bore over the clearance, and the pressure at the middle of its width, both (720, AROUND)."""
    a = np.arange(AROUND)*2*math.pi/AROUND
    count = len(waves)
    parts = np.empty((count + 2, AROUND))               # how the film grows for a unit speed of each unknown
    parts[0], parts[1] = -np.cos(a), -np.sin(a)
    parts[2:] = waves
    unit = 12*viscosity*(radius/clearance)**2           # pressure for a film speed of one clearance a second
    half, cell = width/2/radius, 2*(width/2/ACROSS)*radius*2*math.pi/AROUND
    dt, turn = degree/steps, 2*math.pi/AROUND
    place, shape, speed = np.zeros(2), own[0].copy(), np.zeros(count + 2)
    films, middle = np.zeros((720, AROUND)), np.zeros((720, AROUND))
    source, line = np.empty((AROUND, count + 3)), np.empty(count + 3)
    for t in range(720*cycles*steps):
        i, part = (t//steps) % 720, (t % steps + 1)/steps
        j = (i + 1) % 720
        push, turning = load[i]*(1-part) + load[j]*part, spin[i]*(1-part) + spin[j]*part
        aim = own[i]*(1-part) + own[j]*part
        h = 1 + shape @ waves + place[0]*parts[0] + place[1]*parts[1]
        for q in range(AROUND):
            h[q] = max(h[q], 2e-3)
            source[q, 1:] = parts[:, q]
        for q in range(AROUND):
            source[q, 0] = turning/2*(h[(q+1) % AROUND] - h[q-1])/2/turn
        p = pressures(h, source, half)
        aimed = np.zeros(count + 2)
        aimed[:2] = -push/(unit*cell)
        bend = np.zeros((count + 2, count + 2))
        bend[2:, 2:] = stiff/(unit*cell)
        aimed[2:] = stiff @ (shape - aim)/(unit*cell)
        bend *= dt
        for attempt in range(40):
            miss, slope = -aimed - bend @ speed, -bend.copy()
            for q in range(AROUND):
                line[:] = 0.
                for z in range(ACROSS):
                    v = p[0, q, z]
                    for r in range(count + 2):
                        v += speed[r]*p[r+1, q, z]
                    if v > 0:
                        line[0] += v
                        for r in range(count + 2):
                            line[r+1] += p[r+1, q, z]
                if line[0] > 0:
                    for r in range(count + 2):
                        miss[r] += line[0]*parts[r, q]
                        for m in range(count + 2):
                            slope[r, m] += line[m+1]*parts[r, q]
            if slope[0, 0]*slope[1, 1] - slope[0, 1]*slope[1, 0] < 1e-30:       # no pressure anywhere yet: start by moving with the load
                speed[:2] = push/np.sqrt((push**2).sum())*10*2.**attempt
                continue
            change = np.linalg.solve(slope, miss)
            speed = speed - change
            if np.abs(change).max() < 1e-5*(1 + np.abs(speed).max()):
                break
        if t % steps == 0:
            films[i] = h
            for q in range(AROUND):
                middle[i, q] = max(p[0, q, 0] + (speed*p[1:, q, 0]).sum(), 0.)*unit
        place, shape = place + speed[:2]*dt, shape + speed[2:]*dt
    return films, middle


class Bore:
    """The rod's big-end bore from bore-shape.json, and the film in it."""

    def __init__(self, spec, stiffer=1.):
        a = np.arange(AROUND)*2*math.pi/AROUND
        order = [tuple(w) for w in spec["waves"]]
        self.rod, self.stiffer = spec["rod"], stiffer
        self.kept = [i for i, (n, _) in enumerate(order) if n != 1]             # the first wave is the shaft's place
        self.waves = np.array([getattr(np, f)(n*a) for n, f in order])[self.kept]
        shape = lambda k: np.array(spec["shapes"][k])[self.kept]/stiffer  # noqa: E731
        gives = np.column_stack([shape("%s %d" % (f, n)) for n, f in order])    # shape for a pressure of 1 MPa in each wave
        # a wave of pressure of 1 MPa pushes with half the bore's area against that wave; the even pressure with all of it
        self.push = np.array([spec["area"]/(1 if n == 0 else 2) for n, _ in order])
        self.first = gives[:, [order.index((1, "cos")), order.index((1, "sin"))]]/(spec["area"]/2)
        self.stiff = np.linalg.inv(gives[:, self.kept]/self.push[self.kept])     # N in each wave for a shape of 1 mm
        self.others = {k: shape(k) for k in spec["shapes"] if k[:3] not in ("cos", "sin")}

    def film(self, loads, force, spin, rpm, radius, width, clearance, viscosity, **how):
        """mm, N, MPa s. `loads` are the histories of rod_loads.py. Returns the film round the bore, mm, and the pressure at the middle of its width, MPa,
        and the shape that the loads alone would give the bore, mm, with the load spread as one wave of pressure."""
        own = sum(np.outer(loads[k], v) for k, v in self.others.items()) + force @ self.first.T
        films, middle = follow(force, spin, own/clearance, self.stiff*clearance, self.waves, 1/(6*rpm), radius, width, clearance, viscosity, **how)
        return films*clearance, middle, own
