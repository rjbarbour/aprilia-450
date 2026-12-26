"""The alternator's magnetic field in one plane across the crank's axis, by finite elements.

The grid is polar and covers two poles of the rotor and three teeth of the stator, which repeat round the machine. The rotor turns
by whole steps of the grid, so the grid itself never changes. The steel saturates: each solution is found by Newton's method.
Lengths are in metres, angles in radians, flux densities in tesla, and results are for one metre of length along the axis.
"""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

MU0 = 4e-7 * math.pi


class Steel:
    """Field strength against flux density, from a table of polarisation (T) and field strength (A/m)."""

    def __init__(self, table):
        j, h = np.array(table, float).T
        b = j + MU0 * h
        self.top, self.h_top = b[-1], h[-1]
        self.curve = PchipInterpolator(np.r_[0, b], np.r_[0, h])
        self.slope = self.curve.derivative()

    def __call__(self, b):
        """Field strength and its slope at each flux density. Past the table the steel adds nothing more."""
        inside = b < self.top
        low = np.minimum(b, self.top)
        return (np.where(inside, self.curve(low), self.h_top + (b - self.top) / MU0), np.where(inside, self.slope(low), 1 / MU0))


class Machine:
    def __init__(self, shape, steels, magnet, cells=240):
        """shape: sizes in mm. steels: tables for "stator" and "rotor". magnet: (remanence T, relative permeability)."""
        self.s, self.cells = shape, cells
        self.steel = {k: Steel(v) for k, v in steels.items()}
        self.br, self.mu_r = magnet
        s = shape
        stops = [(s["stator_bore"] / 2, 5), (s["slot_bottom"], 9), (s["tip_inner"], 4), (s["stator_r"], 4), (s["magnet_r"], 5), (s["shell_in"], 6),
                 (s["shell_out"], 5), (s["tooth_out"], 3), (s["sensor_r"], 8), (s["sensor_r"] + 7, 4), (s["edge"], 0)]
        self.radii = np.concatenate([np.linspace(a[0], b[0], a[1], endpoint=False) for a, b in zip(stops, stops[1:])] + [[stops[-1][0]]]) / 1e3
        self.step = math.radians(60) / cells
        rows = len(self.radii)
        self.rows = rows
        self.r_mid = (self.radii[1:] + self.radii[:-1]) / 2
        self.t_mid = (np.arange(cells) + 0.5) * self.step
        i, k = np.meshgrid(np.arange(rows - 1), np.arange(cells), indexing="ij")
        n = lambda a, b: a * cells + b % cells
        # two triangles in each cell; the corner angles are kept unwrapped so that the last cell closes the ring
        corners = [((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 1), (0, 1))]
        self.tri = np.concatenate([np.stack([n(i + a, k + b).ravel() for a, b in c], 1) for c in corners])
        x = np.concatenate([np.stack([(self.radii[i + a] * np.cos((k + b) * self.step)).ravel() for a, b in c], 1) for c in corners])
        y = np.concatenate([np.stack([(self.radii[i + a] * np.sin((k + b) * self.step)).ravel() for a, b in c], 1) for c in corners])
        # The sector repeats after 60 degrees, so every triangle uses the axes of its own place and the pattern joins up
        self.area = ((x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0])) / 2
        nxt, prv = [1, 2, 0], [2, 0, 1]
        self.gx = (y[:, nxt] - y[:, prv]) / (2 * self.area[:, None])
        self.gy = (x[:, prv] - x[:, nxt]) / (2 * self.area[:, None])
        self.angle = np.concatenate([self.t_mid[k.ravel()]] * 2)
        fixed = np.zeros(rows * cells, bool)
        fixed[:cells] = fixed[-cells:] = True
        self.free = np.flatnonzero(~fixed)
        self.at = np.full(rows * cells, -1)
        self.at[self.free] = np.arange(len(self.free))
        self.last = None
        self._stator()

    # ---- where each material is
    def _stator(self):
        s, r, t = self.s, self.r_mid[:, None] * 1e3, self.t_mid[None, :]
        pitch = 2 * math.pi / s["slots"]
        off = (t % pitch) - pitch / 2                            # from the middle of a tooth
        across = r * np.sin(off)
        ring = r < s["slot_bottom"]
        stem = (r < s["tip_inner"]) & (np.abs(across) < s["tooth_w"] / 2)
        tip = (r > s["tip_inner"]) & (r < s["stator_r"]) & (np.abs(off) < pitch / 2 - s["opening"] / 2 / s["stator_r"])
        self.iron = np.broadcast_to(ring, off.shape if ring.shape == off.shape else (len(self.r_mid), self.cells)) | stem | tip
        self.slot = (r > s["slot_bottom"]) & (r < s["tip_inner"]) & ~self.iron
        self.side = np.where(self.slot, np.sign(off), 0)          # which side of its tooth a piece of winding is on
        self.tooth = np.broadcast_to((t // pitch).astype(int), self.slot.shape)
        self.tooth_iron = self.iron & (r > s["slot_bottom"]) & (r < s["tip_inner"])
        self.pin = np.zeros_like(self.iron)
        self.pin_magnet = np.zeros_like(self.iron)

    def add_sensor(self, angle, wide, br):
        """A crank position sensor: a steel pin 7 mm long pointing at the rotor's teeth, with a small magnet behind it."""
        r, t = self.r_mid[:, None] * 1e3, self.t_mid[None, :]
        near = np.abs(r * np.sin(t - angle)) < wide / 2
        self.pin = near & (r > self.s["sensor_r"]) & (r < self.s["sensor_r"] + 7)
        self.pin_magnet = near & (r > self.s["sensor_r"] + 7) & (r < self.s["sensor_r"] + 17)
        self.pin_br, self.pin_angle = br, angle
        self.last = None

    def _rotor(self, turned, teeth):
        """Steel and magnets of the rotor, turned by a whole number of grid steps."""
        s, r = self.s, self.r_mid[:, None] * 1e3
        t = ((np.arange(self.cells) - turned) % self.cells + 0.5) * self.step
        pole = 2 * math.pi / s["poles"]
        off = (t % pole) - pole / 2
        clear = np.abs(r * np.sin(pole / 2 - np.abs(off))) > s["magnet_gap"] / 2
        magnet = (r > s["magnet_r"]) & (r < s["shell_in"]) & clear
        sign = np.where((t // pole).astype(int) % 2, -1.0, 1.0)
        tooth_off = ((t - s["tooth_turn"]) % pole) - pole / 2
        tooth = teeth & (np.abs(r * np.sin(tooth_off)) < s["trigger_w"] / 2)
        steel = ((r > s["shell_in"]) & (r < s["shell_out"])) | ((r > s["shell_out"]) & (r < s["tooth_out"]) & tooth)
        return np.broadcast_to(steel, self.iron.shape), magnet, np.broadcast_to(sign, magnet.shape)

    def solve(self, turned=0, ampere_turns=(0, 0, 0), teeth=False, magnets=True, tolerance=1e-7):
        """Vector potential with the rotor turned and the ampere-turns of each of the three teeth given."""
        rotor, magnet, sign = self._rotor(turned, teeth)
        self.magnet = magnet
        twice = lambda a: np.concatenate([np.asarray(a).ravel()] * 2)
        stator, rotor = twice(self.iron), twice(rotor) | twice(self.pin)
        mx = np.zeros(len(self.tri))
        mag, back = twice(magnet), twice(self.pin_magnet)
        mx[mag] = (self.br if magnets else 0) * twice(sign)[mag] / (MU0 * self.mu_r)
        lean = self.angle.copy()                                  # magnets are magnetised along the radius
        if back.any():
            mx[back], lean[back] = self.pin_br / (MU0 * 1.05), self.pin_angle
        nu0 = np.where(mag | back, 1 / (MU0 * self.mu_r), 1 / MU0)
        slot_area = np.array([(self._cell_area() * (self.slot & (self.tooth == k) & (self.side > 0))).sum() for k in range(3)])
        dens = twice(self.side * np.asarray(ampere_turns)[self.tooth] / slot_area[self.tooth])
        n = len(self.at)
        hx, hy = mx * np.cos(lean), mx * np.sin(lean)
        # weak form: integral of H . curl(w) = integral of J w, with B = (dA/dy, -dA/dx) and H = nu B - M
        load = np.zeros(n)
        np.add.at(load, self.tri, self.area[:, None] * (dens[:, None] / 3 + hx[:, None] * self.gy - hy[:, None] * self.gx))
        a = np.zeros(n) if self.last is None else self.last.copy()

        def fields(a):
            bx, by = (a[self.tri] * self.gy).sum(1), -(a[self.tri] * self.gx).sum(1)
            b = np.hypot(bx, by)
            nu, dnu = nu0.copy(), np.zeros(len(b))
            for part, steel in ((stator, self.steel["stator"]), (rotor, self.steel["rotor"])):
                bb = np.maximum(b[part], 1e-6)
                h, dh = steel(bb)
                nu[part], dnu[part] = h / bb, (dh - h / bb) / bb ** 2
            return bx, by, b, nu, dnu

        def residual(a, f):
            bx, by, _, nu, _ = f
            out = -load
            np.add.at(out, self.tri, self.area[:, None] * nu[:, None] * (bx[:, None] * self.gy - by[:, None] * self.gx))
            return out[self.free]

        f = fields(a)
        res = residual(a, f)
        size = np.linalg.norm(load[self.free])
        for _ in range(60):
            if np.linalg.norm(res) <= tolerance * size:
                break
            bx, by, _, nu, dnu = f
            flow = bx[:, None] * self.gy - by[:, None] * self.gx
            k = self.area[:, None, None] * (nu[:, None, None] * (self.gx[:, :, None] * self.gx[:, None, :] + self.gy[:, :, None] * self.gy[:, None, :])
                                            + dnu[:, None, None] * flow[:, :, None] * flow[:, None, :])
            rows, cols = np.repeat(self.at[self.tri], 3, axis=1).ravel(), np.tile(self.at[self.tri], (1, 3)).ravel()
            keep = (rows >= 0) & (cols >= 0)
            m = coo_matrix((k.ravel()[keep], (rows[keep], cols[keep])), shape=(len(self.free),) * 2).tocsc()
            move = splu(m, permc_spec="MMD_AT_PLUS_A", options={"SymmetricMode": True}, diag_pivot_thresh=0.0).solve(-res)
            part = 1.0
            while True:
                b2 = a.copy()
                b2[self.free] += part * move
                f2 = fields(b2)
                r2 = residual(b2, f2)
                if np.linalg.norm(r2) < np.linalg.norm(res) * (1 - 0.1 * part) or part < 0.02:
                    break
                part /= 2
            a, f, res = b2, f2, r2
        else:
            raise RuntimeError("the field did not settle")
        self.last = a
        return Field(self, a, f)

    def _cell_area(self):
        half = len(self.area) // 2
        return (self.area[:half] + self.area[half:]).reshape(self.slot.shape)


class Field:
    """One solution, and what is read from it."""

    def __init__(self, machine, a, f):
        self.m, self.a = machine, a
        self.bx, self.by, self.b = f[:3]

    def linkage(self):
        """Flux through one turn round each of the three teeth, averaged over the winding, Wb for each metre of length."""
        m = self.m
        node = self.a[m.tri].mean(1)
        weight = np.tile((m.side * 1.0).ravel(), 2) * m.area
        tooth = np.tile(m.tooth.ravel(), 2)
        out = []
        for k in range(3):
            here = tooth == k
            plus, minus = here & (weight > 0), here & (weight < 0)
            out.append((node[plus] * weight[plus]).sum() / weight[plus].sum() - (node[minus] * weight[minus]).sum() / weight[minus].sum())
        return np.array(out)

    def cells(self, values):
        half = len(values) // 2
        return ((values[:half] * self.m.area[:half] + values[half:] * self.m.area[half:]) / (self.m.area[:half] + self.m.area[half:])).reshape(self.m.slot.shape)

    def radial(self):
        c, s = np.cos(self.m.angle), np.sin(self.m.angle)
        return self.cells(self.bx * c + self.by * s)

    def pin_flux(self):
        """Mean flux density along the sensor's pin, T."""
        m = self.m
        return (self.radial() * m.pin * m._cell_area()).sum() / (m.pin * m._cell_area()).sum()
