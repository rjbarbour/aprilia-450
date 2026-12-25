"""Pressure waves in inlet and exhaust pipes, joined to the cylinder model in tools/cylinder (level 3 of docs/simulation-fidelity.md).

Each pipe is a row of cells holding density, speed, pressure and the share of burned gas. The equations are those of unsteady,
compressible, one-dimensional flow with changing area, wall friction and wall heat. The scheme is second order (MUSCL-Hancock with an
HLLC flux). Pipe ends meet still air, a volume (airbox, junction, silencer) or a valve; each end is solved with the wave that reaches
it from inside the pipe. Gas in a pipe is a perfect gas with a fixed ratio of specific heats. The cylinder uses the gas tables, burn
curve, wall heat and friction formula of tools/cylinder/cylinder.py unchanged.
"""
import math
import sys
from pathlib import Path

import numba as nb
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cylinder"))
import cylinder as cyl  # noqa: E402

AIR, VOLUME, INLET, EXHAUST, WALL = range(5)


@nb.njit(cache=True)
def wave_speed_change(p, r0, p0, g):
    """Toro's function: how much a wave that changes the pressure from p0 to p slows the outward flow."""
    a = math.sqrt(g * p0 / r0)
    if p > p0:
        return (p - p0) * math.sqrt(2 / ((g + 1) * r0) / (p + (g - 1) / (g + 1) * p0))
    return 2 * a / (g - 1) * ((p / p0) ** ((g - 1) / (2 * g)) - 1)


@nb.njit(cache=True)
def wave_density(p, r0, p0, g):
    if p > p0:
        q = (g - 1) / (g + 1)
        return r0 * (p / p0 + q) / (q * p / p0 + 1)
    return r0 * (p / p0) ** (1 / g)


@nb.njit(cache=True)
def orifice(p0, T0, R, g, p):
    """Mass flow per unit of effective area from still gas at p0, T0 to the pressure p."""
    x = max(p / p0, (2 / (g + 1)) ** (g / (g - 1)))
    return p0 / math.sqrt(R * T0) * math.sqrt(max(2 * g / (g - 1) * (x ** (2 / g) - x ** ((g + 1) / g)), 0.0))


@nb.njit(cache=True)
def pipe_end(r, un, p, g, R, A, kind, pr, Tr, area, loss):
    """Flow out of a pipe end. un is the speed out of the pipe in the end cell; pr, Tr the state beyond it.
    area is the valve's effective area. Returns mass flow, momentum flux (per area), enthalpy flow, stagnation temperature."""
    cp = g * R / (g - 1)
    # pressure at which the end would be still
    lo, hi = 0.02 * p, 20 * p
    for _ in range(40):
        q = math.sqrt(lo * hi)
        if un - wave_speed_change(q, r, p, g) > 0: lo = q
        else: hi = q
        if hi / lo < 1 + 1e-9: break
    still = math.sqrt(lo * hi)
    if kind == WALL or (kind != AIR and kind != VOLUME and area <= 0):
        return 0.0, still, 0.0, 300.0
    if kind == AIR or kind == VOLUME:
        if still > pr:                       # outward: the jet leaves at the pressure outside, plus any loss
            lo, hi = pr, still
            for _ in range(40):
                q = (lo + hi) / 2; u = un - wave_speed_change(q, r, p, g); d = wave_density(q, r, p, g)
                want = pr + loss * 0.5 * d * u * u
                if q < want: lo = q
                else: hi = q
            q = hi; u = un - wave_speed_change(q, r, p, g); d = wave_density(q, r, p, g)
            a = math.sqrt(g * q / d)
            if u > a:                        # cannot leave faster than sound
                lo, hi = q, still
                for _ in range(40):
                    q = (lo + hi) / 2; u = un - wave_speed_change(q, r, p, g); d = wave_density(q, r, p, g)
                    if u > math.sqrt(g * q / d): lo = q
                    else: hi = q
            m = d * u * A
            T0 = q / (d * R) + u * u / (2 * cp)
            return m, q + d * u * u, m * cp * T0, T0
        lo, hi = 0.53 * pr, pr               # inward from still gas, with a share of the speed head lost
        for _ in range(40):
            q = (lo + hi) / 2
            w = math.sqrt(max(2 * cp * Tr * (1 - (q / pr) ** ((g - 1) / g)) / (1 + loss), 0.0))
            if un - wave_speed_change(q, r, p, g) + w > 0: lo = q
            else: hi = q
        T = Tr - w * w / (2 * cp); d = q / (R * T)
        return -d * w * A, q + d * w * w, -d * w * A * cp * Tr, Tr
    if pr > still:                           # valve, cylinder to pipe
        lo, hi = still, pr
        for _ in range(40):
            q = (lo + hi) / 2; w = -(un - wave_speed_change(q, r, p, g))
            T = max(Tr - w * w / (2 * cp), 0.4 * Tr); d = q / (R * T)
            if d * w * A > orifice(pr, Tr, R, g, q) * area: hi = q
            else: lo = q
        w = min(w, math.sqrt(g * R * T))
        m = d * w * A
        return -m, q + d * w * w, -m * cp * Tr, Tr
    lo, hi = max(pr, 0.2 * still), still     # valve, pipe to cylinder
    for _ in range(40):
        q = (lo + hi) / 2; u = max(un - wave_speed_change(q, r, p, g), 0.0); d = wave_density(q, r, p, g)
        T = q / (d * R); T0 = T + u * u / (2 * cp); p0 = q * (T0 / T) ** (g / (g - 1))
        if d * u * A > orifice(p0, T0, R, g, pr) * area: lo = q
        else: hi = q
    m = d * u * A
    return m, q + d * u * u, m * cp * T0, T0


@nb.njit(cache=True)
def limited(a, b):
    return 2 * a * b / (a + b) if a * b > 0 else 0.0


@nb.njit(cache=True)
def hllc(rl, ul, pl, rr, ur, pr, g):
    al, ar = math.sqrt(g * pl / rl), math.sqrt(g * pr / rr)
    sl, sr = min(ul - al, ur - ar), max(ul + al, ur + ar)
    el, er = pl / (g - 1) + 0.5 * rl * ul * ul, pr / (g - 1) + 0.5 * rr * ur * ur
    if sl >= 0: return rl * ul, rl * ul * ul + pl, ul * (el + pl)
    if sr <= 0: return rr * ur, rr * ur * ur + pr, ur * (er + pr)
    s = (pr - pl + rl * ul * (sl - ul) - rr * ur * (sr - ur)) / (rl * (sl - ul) - rr * (sr - ur))
    if s >= 0:
        k = rl * (sl - ul) / (sl - s)
        return (rl * ul + sl * (k - rl), rl * ul * ul + pl + sl * (k * s - rl * ul),
                ul * (el + pl) + sl * (k * (el / rl + (s - ul) * (s + pl / (rl * (sl - ul)))) - el))
    k = rr * (sr - ur) / (sr - s)
    return (rr * ur + sr * (k - rr), rr * ur * ur + pr + sr * (k * s - rr * ur),
            ur * (er + pr) + sr * (k * (er / rr + (s - ur) * (s + pr / (rr * (sr - ur)))) - er))


@nb.njit(cache=True)
def march(rpm, state, first, Ac, Af, dx, dia, gam, Rg, Tw, rough, enhance, ends, end_loss, vol_size, vol_state, vol_gas,
          cyl_state, phase, deg, vol, ain, aex, burn, burned, geo, wall, wos, tables, air, cycles, tol, cfl, record, t_stop):
    """March the network. With no cylinders it stops at t_stop seconds; otherwise when the work of a cycle repeats."""
    uu, ru, ub, rb = tables
    np_, nv, nc = len(first) - 1, len(vol_size), len(phase)
    r, u, p, y = state
    n = len(r)
    Fm, Fu, Fe, Fy = np.zeros(n + np_), np.zeros(n + np_), np.zeros(n + np_), np.zeros(n + np_)
    lr, ll = np.zeros((4, n)), np.zeros((4, n))
    pa, Ta = air
    theta = 0.0; t = 0.0; cycle = 0
    res = np.zeros((nc, 10)); last = np.zeros((nc, 10)); prev = np.zeros(nc)
    work_c = np.zeros((nc, 10))
    fresh_at_burn = np.zeros(nc); ref = np.ones((nc, 3)); pmax = np.zeros(nc)
    kept = np.zeros((record, 2 + 3 * nc + np_ * 2)); nk = 0
    steps = 0
    while True:
        dt = 1.0
        for k in range(np_):
            for i in range(first[k], first[k + 1]):
                dt = min(dt, dx[k] / (abs(u[i]) + math.sqrt(gam[k] * p[i] / r[i])))
        dt *= cfl
        if nc:
            dt = min(dt, 1.0 / (6 * rpm))                       # at most one crank degree
        elif t + dt > t_stop:
            dt = t_stop - t
        # slopes and half step
        for k in range(np_):
            g = gam[k]; a, b = first[k], first[k + 1]
            for i in range(a, b):
                if i == a or i == b - 1:
                    s0 = s1 = s2 = s3 = 0.0
                else:
                    s0 = limited(r[i] - r[i - 1], r[i + 1] - r[i]); s1 = limited(u[i] - u[i - 1], u[i + 1] - u[i])
                    s2 = limited(p[i] - p[i - 1], p[i + 1] - p[i]); s3 = limited(y[i] - y[i - 1], y[i + 1] - y[i])
                h = dt / (2 * dx[k]); da = (Af[i + k + 1] - Af[i + k]) / Ac[i]
                rh = r[i] - h * (u[i] * s0 + r[i] * s1 + r[i] * u[i] * da)
                uh = u[i] - h * (u[i] * s1 + s2 / r[i])
                ph = p[i] - h * (u[i] * s2 + g * p[i] * s1 + g * p[i] * u[i] * da)
                yh = y[i] - h * u[i] * s3
                if rh - abs(s0) / 2 < 0.05 * r[i] or ph - abs(s2) / 2 < 0.05 * p[i]:
                    rh, uh, ph, yh, s0, s1, s2, s3 = r[i], u[i], p[i], y[i], 0.0, 0.0, 0.0, 0.0
                ll[0, i], ll[1, i], ll[2, i], ll[3, i] = rh - s0 / 2, uh - s1 / 2, ph - s2 / 2, yh - s3 / 2
                lr[0, i], lr[1, i], lr[2, i], lr[3, i] = rh + s0 / 2, uh + s1 / 2, ph + s2 / 2, yh + s3 / 2
            for i in range(a, b - 1):
                f = i + k + 1
                m, mu, e = hllc(lr[0, i], lr[1, i], lr[2, i], ll[0, i + 1], ll[1, i + 1], ll[2, i + 1], g)
                Fm[f], Fu[f], Fe[f] = m * Af[f], mu * Af[f], e * Af[f]
                Fy[f] = Fm[f] * (lr[3, i] if m > 0 else ll[3, i + 1])
        # ends
        dvol = np.zeros((nv, 3)); dcyl = np.zeros((nc, 5))
        th_mid = theta + 3 * rpm * dt
        for k in range(np_):
            g, R = gam[k], Rg[k]
            for s in range(2):
                i = first[k] if s == 0 else first[k + 1] - 1
                f = i + k if s == 0 else i + k + 1
                sign = -1.0 if s == 0 else 1.0
                kind, j = ends[k, s, 0], ends[k, s, 1]
                area = 0.0; pr, Tr, yr = pa, Ta, 0.0
                if kind == VOLUME:
                    m, e, my = vol_state[0, j], vol_state[1, j], vol_state[2, j]
                    gv, Rv = vol_gas[0, j], vol_gas[1, j]
                    Tr = e * (gv - 1) / (m * Rv); pr = m * Rv * Tr / vol_size[j]; yr = my / m
                elif kind == INLET or kind == EXHAUST:
                    Tr, pr, yr = cyl_state[3, j], cyl_state[4, j], cyl_state[1, j] / cyl_state[0, j]
                    q = ((th_mid + phase[j]) % 720.0) / (deg[1] - deg[0]); iq = int(q); w = q - iq
                    tab = ain if kind == INLET else aex
                    area = tab[iq] * (1 - w) + tab[iq + 1] * w
                m, mom, H, T0 = pipe_end(r[i], sign * u[i], p[i], g, R, Af[f], kind, pr, Tr, area, end_loss[k, s])
                yy = y[i] if m > 0 else yr
                Fm[f], Fu[f], Fe[f], Fy[f] = sign * m, mom * Af[f], sign * H, sign * m * yy
                if kind == VOLUME:
                    dvol[j, 0] += m * dt; dvol[j, 1] += H * dt; dvol[j, 2] += m * yy * dt
                elif kind == INLET or kind == EXHAUST:
                    lp = math.log(pr)
                    uc, cv, Rc = cyl.props(T0 if m > 0 else Tr, lp, yy, uu, ru, ub, rb)
                    dcyl[j, 0] += m * dt; dcyl[j, 1] += m * yy * dt; dcyl[j, 2] += m * (uc + Rc * (T0 if m > 0 else Tr)) * dt
                    if kind == INLET: dcyl[j, 3] += m * (1 - yy) * dt
                    else: dcyl[j, 4] += m * (1 - yy) * dt
        # pipes
        for k in range(np_):
            g, R = gam[k], Rg[k]; cp = g * R / (g - 1)
            for i in range(first[k], first[k + 1]):
                f = i + k; h = dt / (Ac[i] * dx[k])
                m = r[i]; mu = m * u[i]; e = p[i] / (g - 1) + 0.5 * mu * u[i]; my = m * y[i]
                pm = 0.5 * (lr[2, i] + ll[2, i])
                m2 = m - h * (Fm[f + 1] - Fm[f]); mu -= h * (Fu[f + 1] - Fu[f] - pm * (Af[f + 1] - Af[f]))
                e -= h * (Fe[f + 1] - Fe[f]); my -= h * (Fy[f + 1] - Fy[f])
                v = mu / m2; T = (e - 0.5 * mu * v) * (g - 1) / (m2 * R)
                visc = 1.8e-5 * (T / 300) ** 0.7
                Re = max(m2 * abs(v) * dia[i] / visc, 1000.0); cf = 0.079 * Re ** -0.25 * rough[k]
                fac = 2 * cf / dia[i] * abs(v) * dt
                e += 4 / dia[i] * (0.5 * cf / rough[k] * enhance[k] * m2 * abs(v) * cp * 1.27) * (Tw[k] - T) * dt      # Pr^(-2/3) = 1.27
                v /= 1 + fac; mu = m2 * v
                r[i], u[i], p[i], y[i] = m2, v, (e - 0.5 * mu * v) * (g - 1), min(max(my / m2, 0.0), 1.0)
        for j in range(nv):
            for q in range(3): vol_state[q, j] += dvol[j, q]
        # cylinders
        for j in range(nc):
            bore, sp, a_head, a_piston, vd = geo
            sub = max(1, int(math.ceil(6 * rpm * dt / 0.25))); hs = dt / sub
            for b in range(sub):
                a0 = (theta + phase[j] + 6 * rpm * hs * b) % 720.0
                m0, mb0, U0, T, pp = cyl_state[0, j], cyl_state[1, j], cyl_state[2, j], cyl_state[3, j], cyl_state[4, j]
                d1 = 6 * rpm * hs; sd = deg[1] - deg[0]
                V0, Vm, V1 = look(vol, a0 / sd), look(vol, (a0 + d1 / 2) / sd), look(vol, (a0 + d1) / sd)
                x0, xm, x1 = look(burn, a0 / sd), look(burn, (a0 + d1 / 2) / sd), look(burn, (a0 + d1) / sd)
                closed = look(ain, a0 / sd) <= 0 and look(aex, a0 / sd) <= 0
                if x1 > 0 and x0 <= 0: fresh_at_burn[j] = m0 - mb0
                if closed and not work_c[j, 9]:
                    ref[j, 0], ref[j, 1], ref[j, 2] = pp, T, V0; work_c[j, 9] = 1
                if not closed: work_c[j, 9] = 0
                Tm, pm = T, pp; dq = 0.0
                for stage in range(2):
                    V = V0 if stage == 0 else Vm
                    yy = min(max(mb0 / m0, 0.0), 1.0)
                    w = (wos[2] if closed else wos[1]) * sp
                    if closed and x0 > 0: w += wos[3] * vd * ref[j, 1] / (ref[j, 0] * ref[j, 2]) * max(pm - ref[j, 0] * (ref[j, 2] / V) ** 1.32, 0.0)
                    hc = wos[0] * bore ** -0.2 * (pm / 1000) ** 0.8 * Tm ** -0.55 * w ** 0.8
                    dq = hc * hs * (a_head * (Tm - wall[0]) + a_piston * (Tm - wall[1]) + 4 * V / bore * (Tm - wall[2]))
                    if stage == 0:
                        hb = max(xm - x0, 0.0) * burned * fresh_at_burn[j]
                        mm = m0 + dcyl[j, 0] / sub / 2; mb = mb0 + dcyl[j, 1] / sub / 2 + hb
                        Um = U0 + dcyl[j, 2] / sub / 2 - dq / 2 - pp * (Vm - V0)
                        Tm, pm = cyl.solve_state(mm, min(max(mb / mm, 0.0), 1.0), Um, Vm, T, uu, ru, ub, rb)
                m1 = m0 + dcyl[j, 0] / sub
                mb1 = min(max(mb0 + dcyl[j, 1] / sub + max(x1 - x0, 0.0) * burned * fresh_at_burn[j], 0.0), m1)
                U1 = U0 + dcyl[j, 2] / sub - dq - pm * (V1 - V0)
                T1, p1 = cyl.solve_state(m1, mb1 / m1, U1, V1, Tm, uu, ru, ub, rb)
                cyl_state[0, j], cyl_state[1, j], cyl_state[2, j], cyl_state[3, j], cyl_state[4, j] = m1, mb1, U1, T1, p1
                work_c[j, 0] += pm * (V1 - V0); work_c[j, 1] += dq
                pmax[j] = max(pmax[j], p1)
                if closed and x0 <= 0: work_c[j, 5], work_c[j, 6] = m0, mb0 / m0       # trapped mass and burned share
            work_c[j, 2] += dcyl[j, 3]; work_c[j, 3] += dcyl[j, 4]; work_c[j, 7] += dcyl[j, 2]
        theta += 6 * rpm * dt; t += dt; steps += 1
        if record and nc and nk < record:
            row = kept[nk]; row[0] = theta; row[1] = t
            for j in range(nc): row[2 + 3 * j], row[3 + 3 * j], row[4 + 3 * j] = cyl_state[4, j], cyl_state[3, j], cyl_state[1, j] / cyl_state[0, j]
            for k in range(np_): row[2 + 3 * nc + 2 * k], row[3 + 3 * nc + 2 * k] = p[first[k]], p[first[k + 1] - 1]
            nk += 1
        if nc == 0:
            if t >= t_stop * (1 - 1e-12): break
            continue
        if theta >= 720.0:
            theta -= 720.0; cycle += 1
            settled = cycle > 4
            for j in range(nc):
                work_c[j, 4] = pmax[j]; pmax[j] = 0
                if abs(work_c[j, 0] - prev[j]) > tol * abs(work_c[j, 0]): settled = False
                prev[j] = work_c[j, 0]
                flag = work_c[j, 9]
                res[j] = work_c[j]; work_c[j] = 0; work_c[j, 9] = flag
            if settled or cycle >= cycles: break
            nk = 0
    return res, cycle, kept[:nk], steps


@nb.njit(cache=True)
def look(tab, q):
    n = len(tab) - 1
    q = q % n; i = int(q); w = q - i
    return tab[i] * (1 - w) + tab[i + 1] * w


class Network:
    """Pipes, volumes and their ends. Lengths in mm, volumes in litres."""

    def __init__(self, spec, tables, cell=8.0):
        self.names = list(spec["pipes"]); vols = list(spec.get("volumes", {}))
        first, Ac, Af, dx, dia, ends, loss = [0], [], [], [], [], [], []
        kinds = {"air": AIR, "volume": VOLUME, "inlet": INLET, "exhaust": EXHAUST, "wall": WALL}
        T0 = []
        for name in self.names:
            q = spec["pipes"][name]
            seg = np.array(q["segments"], float)                      # rows of length, first diameter, last diameter
            L = seg[:, 0].sum(); n = max(4, int(round(L / cell)))
            stations = np.r_[0, np.repeat(np.cumsum(seg[:, 0]), 2)[:-1]]; d = seg[:, 1:].ravel()
            x = np.linspace(0, L, n + 1); stations = stations + np.arange(len(stations)) * 1e-9
            face = np.interp(x, stations, d); mid = np.interp((x[1:] + x[:-1]) / 2, stations, d)
            Af += list(math.pi / 4e6 * face ** 2); Ac += list(math.pi / 4e6 * mid ** 2)
            dia += list(np.maximum(mid / math.sqrt(q.get("side_by_side", 1)), 1) / 1000)
            first.append(first[-1] + n); dx.append(L / n / 1000)
            row = []
            for e in q["ends"]:
                kind, _, ref = e.partition(":")
                row.append((kinds[kind], vols.index(ref) if kind == "volume" else int(ref or 0)))
            ends.append(row); loss.append(q.get("loss", [0.0, 0.0])); T0.append(q["start_temperature"])
        P = [spec["pipes"][k] for k in self.names]
        R = np.array([tables[1] if q["gas"] == "fresh" else 288.0 for q in P])
        g = np.array([q["gamma"] for q in P])
        pa = spec["pressure"]
        self.first = np.array(first); cells = np.diff(self.first)
        T = np.repeat(T0, cells); self.y0 = np.repeat([0.0 if q["gas"] == "fresh" else 1.0 for q in P], cells)
        self.start = np.stack([pa / (np.repeat(R, cells) * T), np.zeros(first[-1]), np.full(first[-1], float(pa)), self.y0])
        self.geom = [np.array(v, float) for v in (Ac, Af, dx, dia)]
        self.gas = [g, R, np.array([q["wall"] for q in P], float), np.array([q.get("rough", 1.0) for q in P], float), np.array([q.get("heat", 1.0) for q in P], float)]
        self.ends = np.array(ends, int); self.loss = np.array(loss, float)
        V = [spec["volumes"][k] for k in vols]
        self.vol_size = np.array([v["litres"] / 1000 for v in V], float)
        gv = np.array([v["gamma"] for v in V], float); Rv = np.array([tables[1] if v["gas"] == "fresh" else 288.0 for v in V], float)
        Tv = np.array([v["start_temperature"] for v in V], float)
        m = pa * self.vol_size / (Rv * Tv) if len(V) else np.zeros(0)
        self.vol_start = np.stack([m, m * Rv * Tv / (gv - 1), m * np.array([v["gas"] != "fresh" for v in V], float)]) if len(V) else np.zeros((3, 0))
        self.vol_gas = np.stack([gv, Rv]) if len(V) else np.zeros((2, 0))
        self.air = (pa, float(spec["temperature"]))
        self.tables = tables


def run(net, rpm, engine, shared, phases, duration, centre, cycles=40, tol=2e-3, cfl=0.8, record=0):
    """engine: dict with deg, vol, ain, aex (effective areas, m2), geo, vd. phases: crank angle of each cylinder at the start."""
    m = shared["wiebe_shape"]; deg = engine["deg"]
    half = (math.log(2) / 6.908) ** (1 / (m + 1)); start = centre - half * duration
    rel = (deg - start + 360) % 720 - 360                      # angle since the burn began
    done = np.where(rel < 0, 0.0, 1 - np.exp(-6.908 * np.clip(rel, 0, duration) ** (m + 1) / duration ** (m + 1)))
    done = np.where(rel >= 180, 0.0, done)
    nc = len(phases); uu, ru, ub, rb, fuel = net.tables
    pa = net.air[0]; st = np.zeros((5, nc))
    for j, a in enumerate(phases):
        V = np.interp(a % 720, deg, engine["vol"]); T = 900.0 if (a % 720) < 540 else 400.0
        mass = pa * V / (290.0 * T); y = 1.0
        st[:, j] = mass, mass * y, mass * cyl.props(T, math.log(pa), y, uu, ru, ub, rb)[0], T, pa
    sp = 2 * engine["stroke"] * rpm / 60
    b, _, ah, ap, vd = engine["geo"]
    state = net.start.copy()
    res, n, kept, steps = march(float(rpm), state, net.first, *net.geom, *net.gas, net.ends, net.loss, net.vol_size, net.vol_start.copy(), net.vol_gas, st,
                                np.array(phases, float), deg, engine["vol"], engine["ain"], engine["aex"], done, shared["burned_fraction"], (b, sp, ah, ap, vd),
                                (float(shared["wall_head"]), float(shared["wall_piston"]), float(shared["wall_liner"])), tuple(map(float, shared["woschni"])),
                                (uu, ru, ub, rb), net.air, cycles, tol, cfl, record, 0.0)
    if record and len(kept) == record: raise ValueError(f"the last cycle at {rpm:g} rpm fills all {record} rows of the recording, so its end may be missing: allow more rows")
    fr = shared["friction"]; out = []
    for w in res:
        imep = w[0] / vd; fmep = (fr[0] + fr[1] * w[4] / 1e5 + fr[2] * sp + fr[3] * sp * sp) * 1e5
        out.append(dict(imep=imep, fmep=fmep, bmep=imep - fmep, pmax=w[4], heat=w[1], fresh=w[2] + min(w[3], 0.0), trapped=w[5], residual=w[6],
                        ve=(w[2]) / (pa * vd / (ru * net.air[1])), energy=(w[7] - w[1] - w[0]) / (max(w[2], 1e-9) * fuel * cyl.LHV)))
    torque = sum(o["bmep"] for o in out) * vd / (4 * math.pi)
    return dict(cylinders=out, torque=torque, power=torque * rpm * math.pi / 30, cycles=n, steps=steps, kept=kept, imep=np.mean([o["imep"] for o in out]), ve=np.mean([o["ve"] for o in out]))
