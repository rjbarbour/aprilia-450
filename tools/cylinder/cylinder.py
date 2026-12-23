#!/usr/bin/env python3
"""Crank-angle cylinder model: pressure, temperature, wall heat and air flow over a full four-stroke cycle.

One zone per cylinder, fed from an inlet port behind a throttle. Volume comes from the crank mechanism, valve flow from lift and a flow
coefficient, burning from a prescribed Wiebe curve, wall heat from Woschni's correlation. Gas
properties are those of iso-octane, air and their equilibrium products. Pipe waves are outside the
model; a second set of runs raises the inlet pressure until the original makes its claimed power. It does not predict knock.

Run from the repository root:
    python3 tools/cylinder/cylinder.py            all cases, writes the results files beside this script
    python3 tools/cylinder/cylinder.py --check    the numerical checks only
Needs NumPy, Numba, Cantera and Matplotlib. Angles are crank degrees, 0 at firing top dead centre.
Every result is calculated from assumed inputs; nothing has been built or tested.
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

import numba as nb
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STEP = 0.25          # crank degrees
T_AX = np.linspace(250.0, 4000.0, 376)
P_AX = np.linspace(math.log(2e4), math.log(4e7), 24)


# ---------------------------------------------------------------- inputs
def value(entry, name):
    """A figure with its evidence status, or stop."""
    if not isinstance(entry, dict):
        raise SystemExit(f"inputs.json: '{name}' is missing or carries no evidence status")
    if "from" in entry:
        text = (ROOT / entry["from"]).read_text()
        if "key" in entry:      # an entry in another tool's inputs file, with its own evidence status
            return value(json.loads(text).get(entry["key"]), name)
        m = re.search(rf"^\s*param {entry['param']}: \w+ = ([\d.]+)", text, re.M)
        if not m:
            raise SystemExit(f"inputs.json: '{name}' not found as param {entry['param']} in {entry['from']}")
        return float(m.group(1))
    if entry.get("value") is None or not entry.get("status"):
        raise SystemExit(f"inputs.json: '{name}' has no value or no evidence status")
    return entry["value"]


def drawn_lobe(kind):
    """Valve lift in mm against cam degrees from full lift, less the valve clearance, for the lobe in the model source.

    The lift curve is the one model/generators/camlobes.py wrote beside the outline it drew. The outline in the part file is
    compared with it, so a camshaft changed without the generator stops the script instead of giving the old lift."""
    cam = (ROOT / "model/source/camshaft.part.txt").read_text()
    curve = json.loads((ROOT / "model/generators/camlobes.json").read_text())[kind]
    shape = re.search(rf"let {kind}_shape = (.*)", cam).group(1)
    if "spline(" not in shape:
        raise SystemExit(f"camshaft.part.txt: the {kind} lobe is not the spline outline that camlobes.py writes")
    drawn = np.array([tuple(map(float, m)) for m in re.findall(r"\[(-?[\d.]+), (-?[\d.]+)\]", shape)])
    drawn = np.delete(drawn, 2, axis=0)      # the third point is the far side of the base circle
    meant = np.array(curve["outline"])
    gap = np.sqrt(((drawn[:, None] - meant[None]) ** 2).sum(2)).min(1).max()
    if gap > 0.02:
        raise SystemExit(f"camshaft.part.txt: the {kind} lobe is {gap:.2f} mm off the one in camlobes.json; rerun model/generators/camlobes.py")
    angle, lift = ("theta_deg", "lift_curve") if kind == "inlet" else ("alpha_deg", "valve_lift_curve")
    shared = json.loads((HERE / "inputs.json").read_text())["shared"]
    clearance = value(shared[f"{kind}_clearance"], f"{kind}_clearance")
    centre = float(re.search(r"param centre: angle = ([\d.]+)", cam).group(1))
    return np.array(curve[angle]), np.maximum(np.array(curve[lift]) - clearance, 0.0), centre


def lift_tables(cam, grid):
    """Inlet and exhaust lift (m) on the crank grid (0 = firing TDC, gas-exchange TDC at 360)."""
    out = []
    for kind in ("inlet", "exhaust"):
        a, lift, centre = drawn_lobe(kind)
        crank = 2 * a
        if cam == "as drawn":
            mid = 360 + 2 * centre if kind == "inlet" else 360 - 2 * centre
            stretch = 1.0
        else:
            value(dict(value=1, status=cam.get("status")), "cam")
            if kind == "inlet":
                opens, shuts = 360 - cam["ivo_btdc"], 540 + cam["ivc_abdc"]
            else:
                opens, shuts = 180 - cam["evo_bbdc"], 360 + cam["evc_atdc"]
            over = crank[lift >= 1.0]
            mid, stretch = (opens + shuts) / 2, (shuts - opens) / (over[-1] - over[0])
        out.append(np.interp(grid, mid + crank * stretch, lift, left=0, right=0) / 1000)
    return out


# ---------------------------------------------------------------- gas properties
def gas_tables(phi):
    """Specific internal energy (J/kg, formation included) and gas constant, unburned and burned."""
    import cantera as ct
    names = {"C8H18,isooctane", "O2", "N2", "CO2", "H2O", "CO", "H2", "OH", "O", "H", "NO"}
    sp = [s for s in ct.Species.list_from_file("nasa_gas.yaml") if s.name in names]
    if len(sp) != len(names):
        raise SystemExit("Cantera's nasa_gas.yaml lacks a species this script needs")
    gas = ct.Solution(thermo="ideal-gas", species=sp)
    gas.set_equivalence_ratio(phi, "C8H18,isooctane", "O2:1, N2:3.76")
    y0 = gas.Y.copy()
    fuel = float(y0[gas.species_index("C8H18,isooctane")])
    uu = np.empty(len(T_AX))
    for i, t in enumerate(T_AX):
        gas.TPY = min(t, 3000.0), 1e5, y0
        uu[i] = gas.int_energy_mass + (gas.cv_mass * (t - 3000) if t > 3000 else 0)
    ru = ct.gas_constant / gas.mean_molecular_weight
    ub, rb = np.empty((len(T_AX), len(P_AX))), np.empty((len(T_AX), len(P_AX)))
    for j, lp in enumerate(P_AX):
        gas.TPY = 2000.0, math.exp(lp), y0
        for i, t in enumerate(T_AX):
            # below 1,200 K the composition is held at its 1,200 K equilibrium, as it freezes in practice
            gas.TPY = max(t, 1200.0), math.exp(lp), y0
            gas.equilibrate("TP")
            if t < 1200.0:
                gas.TP = t, math.exp(lp)
            ub[i, j], rb[i, j] = gas.int_energy_mass, ct.gas_constant / gas.mean_molecular_weight
    return uu, ru, ub, rb, fuel


LHV = 44.3e6         # J/kg, iso-octane, lower heating value (recalled); used only to express the heat budget


# ---------------------------------------------------------------- cycle
@nb.njit(cache=True)
def props(T, lp, y, uu, ru, ub, rb):
    ft = min(max((T - 250.0) / 10.0, 0.0), 374.999)
    i = int(ft); a = ft - i
    fp = min(max((lp - P_AX0) / P_STEP, 0.0), NP - 1.001)
    j = int(fp); b = fp - j
    u0 = uu[i] * (1 - a) + uu[i + 1] * a
    lo = ub[i, j] * (1 - b) + ub[i, j + 1] * b
    hi = ub[i + 1, j] * (1 - b) + ub[i + 1, j + 1] * b
    r1 = (rb[i, j] * (1 - b) + rb[i, j + 1] * b) * (1 - a) + (rb[i + 1, j] * (1 - b) + rb[i + 1, j + 1] * b) * a
    u = (1 - y) * u0 + y * (lo * (1 - a) + hi * a)
    cv = ((1 - y) * (uu[i + 1] - uu[i]) + y * (hi - lo)) / 10.0
    return u, cv, (1 - y) * ru + y * r1


P_AX0, P_STEP, NP = float(P_AX[0]), float(P_AX[1] - P_AX[0]), len(P_AX)


@nb.njit(cache=True)
def solve_state(m, y, U, V, T, uu, ru, ub, rb):
    p = m * 290.0 * T / V
    for _ in range(40):
        u, cv, R = props(T, math.log(p), y, uu, ru, ub, rb)
        dT = (U / m - u) / cv
        T = min(max(T + dT, 251.0), 3990.0)
        p = m * R * T / V
        if abs(dT) < 1e-5:
            break
    return T, p


@nb.njit(cache=True)
def nozzle(p1, T1, R, p2, area, g=1.33):
    """Mass flow from state 1 to pressure p2, isentropic, choked where it should be."""
    x = max(p2 / p1, (2 / (g + 1)) ** (g / (g - 1)))
    return area * p1 / math.sqrt(R * T1) * math.sqrt(max(2 * g / (g - 1) * (x ** (2 / g) - x ** ((g + 1) / g)), 0.0))


@nb.njit(cache=True)
def run(n, vol, dvol, ain, aex, burn, p_up, T_in, p_ex, port, geo, wall, wos, burned, uu, ru, ub, rb, cycles, heat_on):
    """March whole cycles from inlet closing until the cycle repeats. Returns histories of the last one."""
    N = len(vol) - 1
    bore, sp, a_head, a_piston, vd = geo
    dt = 720.0 / N / (6.0 * n)        # seconds a step
    v_port, a_thr = port
    m = p_up * vol[0] / (ru * T_in); y = 0.0
    T = T_in * 2; U = m * props(T, math.log(p_up), y, uu, ru, ub, rb)[0]
    h_ex = 0.0; h_ex_set = False
    u_in = props(T_in, math.log(p_up), 0.0, uu, ru, ub, rb)[0]; h_in = u_in + ru * T_in
    # inlet port between throttle and valve: mass, burned share, energy, state
    pm_ = p_up * v_port / (ru * T_in); py = 0.0; pU = pm_ * u_in; pT = T_in; pp = p_up
    P, TT, Q, M = np.zeros(N + 1), np.zeros(N + 1), np.zeros(N + 1), np.zeros(N + 1)
    acc = np.zeros(9); prev = 0.0; done = 0
    for c in range(cycles):
        acc[:] = 0; acc[8] = y; pr = 0.0; Tr = 1.0; Vr = 1.0; mf = 0.0
        T, p = solve_state(m, y, U, vol[0], T, uu, ru, ub, rb)
        U0 = U; ex_m = 0.0; ex_h = 0.0
        for k in range(N):
            P[k], TT[k], M[k] = p, T, m
            s0m, s0y, s0U = m, m * y, U
            q0m, q0y, q0U = pm_, pm_ * py, pU
            km = kb = kU = 0.0; qm = qb = qU = 0.0
            Tm, pm = T, p; Tq, pq, yq = pT, pp, py
            for stage in range(2):       # midpoint rule
                kk = k if stage == 0 else k + 0.5
                i = int(kk); f = kk - i
                V = vol[i] * (1 - f) + vol[i + 1] * f
                yy = min(max(kb_y(s0y, s0m, kb, km, stage), 0.0), 1.0)
                if stage == 1:
                    Tm, pm = solve_state(s0m + km / 2, yy, s0U + kU / 2, V, T, uu, ru, ub, rb)
                    yq = min(max((q0y + qb / 2) / (q0m + qm / 2), 0.0), 1.0)
                    Tq, pq = solve_state(q0m + qm / 2, yq, q0U + qU / 2, v_port, pT, uu, ru, ub, rb)
                u, cv, R = props(Tm, math.log(pm), yy, uu, ru, ub, rb)
                h = u + R * Tm
                Ai = ain[i] * (1 - f) + ain[i + 1] * f; Ae = aex[i] * (1 - f) + aex[i + 1] * f
                mi = me = hi = he = yi = ye = 0.0
                uq, cq, Rq = props(Tq, math.log(pq), yq, uu, ru, ub, rb)
                hq = uq + Rq * Tq
                if Ai > 0:
                    if pq >= pm: mi = nozzle(pq, Tq, Rq, pm, Ai) * dt; hi, yi = hq, yq
                    else: mi = -nozzle(pm, Tm, R, pq, Ai) * dt; hi, yi = h, yy
                if p_up >= pq: mt = nozzle(p_up, T_in, ru, pq, a_thr) * dt; ht, yt = h_in, 0.0
                else: mt = -nozzle(pq, Tq, Rq, p_up, a_thr) * dt; ht, yt = hq, yq
                if Ae > 0:
                    if pm >= p_ex:
                        me = -nozzle(pm, Tm, R, p_ex, Ae) * dt; he, ye = h, yy
                    else:
                        he, ye = (h_ex if h_ex_set else h), 1.0
                        me = nozzle(p_ex, 900.0, 290.0, pm, Ae) * dt
                # burning: fresh gas trapped at the start of the burn turns to products
                db = burn[2 * k + stage] * burned
                if db > 0 and mf == 0.0: mf = s0m - s0y
                mb = db * mf
                # Woschni
                closed = Ai == 0 and Ae == 0
                if k == 0 and stage == 0: pr, Tr, Vr = pm, Tm, V          # the march starts at inlet closing
                w = (wos[2] if closed else wos[1]) * sp
                if closed and mf > 0.0: w += wos[3] * vd * Tr / (pr * Vr) * max(pm - pr * (Vr / V) ** 1.32, 0.0)
                hc = heat_on * wos[0] * bore ** -0.2 * (pm / 1000) ** 0.8 * Tm ** -0.55 * w ** 0.8
                a_l = 4 * V / bore
                dq = hc * dt * (a_head * (Tm - wall[0]) + a_piston * (Tm - wall[1]) + a_l * (Tm - wall[2]))
                dV = dvol[2 * k + stage]
                km = mi + me; kb = mi * yi + me * ye + mb; kU = mi * hi + me * he - dq - pm * dV
                qm = mt - mi; qb = mt * yt - mi * yi; qU = mt * ht - mi * hi
            m = s0m + km; mbn = s0y + kb; U = s0U + kU
            y = min(max(mbn / m, 0.0), 1.0)
            T, p = solve_state(m, y, U, vol[k + 1], Tm, uu, ru, ub, rb)
            pm_ = q0m + qm; py = min(max((q0y + qb) / pm_, 0.0), 1.0); pU = q0U + qU
            pT, pp = solve_state(pm_, py, pU, v_port, Tq, uu, ru, ub, rb)
            if me < 0: ex_m -= me; ex_h -= me * he
            Q[k + 1] = Q[k] + dq
            acc[0] += pm * dV; acc[1] += dq; acc[2] += mi * hi; acc[3] += me * he
            acc[4] += mt * (1 - yt); acc[5] += me; acc[7] += mi
        P[N], TT[N], M[N] = p, T, m
        if ex_m > 0: h_ex = ex_h / ex_m; h_ex_set = True
        acc[6] = U - U0
        done = c + 1
        if c > 3 and abs(acc[0] - prev) < 1e-5 * abs(prev) and abs(acc[7] + acc[5]) < 1e-5 * m: break
        prev = acc[0]
    return P, TT, Q, M, acc, done


@nb.njit(cache=True)
def kb_y(b0, m0, kb, km, stage):
    return b0 / m0 if stage == 0 else (b0 + kb / 2) / (m0 + km / 2)


class Engine:
    def __init__(self, name, spec, shared, step=STEP):
        e = dict(spec["engines"][name])
        if "same_as" in e:
            e = {**spec["engines"][e["same_as"]], **e}
        self.label, self.cam, self.s = e["label"], e["cam"], shared
        g = {k: value(e.get(k), f"{name}.{k}") for k in ("bore", "stroke", "rod", "compression_ratio", "inlet_valve",
                                                         "exhaust_valve", "inlet_throat", "exhaust_throat", "throttle", "speeds")}
        self.g, self.step = g, step
        self.claim = value(e["claimed_power"], f"{name}.claimed_power") if "claimed_power" in e else None
        b, st, l = g["bore"] / 1000, g["stroke"] / 1000, g["rod"] / 1000
        self.area = math.pi / 4 * b * b
        self.vd = self.area * st
        self.deg = np.arange(0, 720 + step / 2, step)
        # the marching order starts at 0 = firing top dead centre; burning that starts before it is wrapped
        self.vol = self.volume(self.deg)
        li, le = lift_tables(self.cam, self.deg)
        cd = shared["flow_coefficient"]
        self.lift = li, le
        self.ain = self.flow_area(li, g["inlet_valve"], g["inlet_throat"], cd)
        self.aex = self.flow_area(le, g["exhaust_valve"], g["exhaust_throat"], cd)
        self.geo = (b, 0.0, 1.15 * self.area, 1.05 * self.area, self.vd)

    def volume(self, deg):
        r, l = self.g["stroke"] / 2000, self.g["rod"] / 1000
        a = np.radians(deg)
        x = r + l - r * np.cos(a) - np.sqrt(l * l - (r * np.sin(a)) ** 2)
        return self.vd / (self.g["compression_ratio"] - 1) + self.area * x

    @staticmethod
    def flow_area(lift, head, throat, cd):
        stem = 0.005
        d, t = head / 1000 - 0.003, throat / 1000      # seat's inner diameter is taken 3 mm under the head
        return 2 * cd * np.minimum(math.pi * d * lift, math.pi / 4 * (t * t - stem * stem))

    def cycle(self, rpm, throttle, duration, centre, tables, boost=1.0, heat=1.0, burned=None, cycles=150):
        s = self.s
        uu, ru, ub, rb, _ = tables
        m = s["wiebe_shape"]
        half = (math.log(2) / 6.908) ** (1 / (m + 1))
        start = centre - half * duration
        # The march begins at inlet closing so that a burn is never cut in two
        shift = int(round(self.first_closed() / self.step))
        roll = lambda a: np.append(np.roll(a[:-1], -shift), np.roll(a[:-1], -shift)[0])
        base = self.deg + shift * self.step
        frac = lambda d: np.where(d <= 0, 0.0, 1 - np.exp(-6.908 * np.clip(d, 0, duration) ** (m + 1) / duration ** (m + 1)))
        rel = base - 720 - start
        inc = np.diff(frac(rel))
        burn = np.repeat(inc, 2)
        sp = 2 * self.g["stroke"] / 1000 * rpm / 60
        geo = (self.geo[0], sp, *self.geo[2:])
        # run() measures its own angle from the start of the march; pass times relative to that
        P, T, Q, M, acc, done = march(rpm, roll(self.vol), np.repeat(np.diff(roll(self.vol)), 2), roll(self.ain),
                                      roll(self.aex), burn, boost * s["ambient_pressure"], s["inlet_temperature"],
                                      (1 + s["exhaust_rise"] * (rpm / 9000) ** 2) * s["ambient_pressure"],
                                      (s["port_volume"] * 1e-6, throttle * s["throttle_coefficient"] * math.pi / 4 * (self.g["throttle"] / 1000) ** 2), geo,
                                      (s["wall_head"], s["wall_piston"], s["wall_liner"]), tuple(map(float, s["woschni"])),
                                      s["burned_fraction"] if burned is None else burned, tables, cycles, heat)
        unroll = lambda a: np.append(np.roll(a[:-1], shift), np.roll(a[:-1], shift)[0])
        dq = np.diff(Q)
        fric = s["friction"]
        imep, pmax = acc[0] / self.vd, P.max()
        fmep = (fric[0] + fric[1] * pmax / 1e5 + fric[2] * sp + fric[3] * sp * sp) * 1e5
        fuel = acc[4] * tables[4] * LHV
        ambient = s["ambient_pressure"] / (tables[1] * 298.15) * self.vd
        return dict(p=unroll(P), T=unroll(T), imep=imep, fmep=fmep, bmep=imep - fmep, pmax=pmax,
                    pmax_deg=(self.deg[unroll(P)[:-1].argmax()] + 180) % 720 - 180, tmax=T.max(),
                    heat=acc[1], fuel=fuel, work=acc[0], fresh=acc[4], ve=acc[4] / ambient, cycles=done, burned_at_closing=acc[8],
                    torque=(imep - fmep) * 2 * self.vd / (4 * math.pi), dq=dq,
                    power=(imep - fmep) * 2 * self.vd * rpm / 120,
                    imbalance=(acc[2] + acc[3] - acc[1] - acc[0] - acc[6]) / fuel if fuel else 0.0,
                    drift=acc[6] / fuel if fuel else 0.0, heat_share=acc[1] / fuel if fuel else 0.0)

    def first_closed(self):
        d, li, le = self.deg, *self.lift
        open_ = (li > 0) & (d > 360)
        return min(float(d[open_][-1]) + self.step, 700.0)


def march(rpm, vol, dvol, ain, aex, burn, p_in, t_in, p_ex, port, geo, wall, wos, burned, tables, cycles, heat):
    uu, ru, ub, rb, _ = tables
    return run(rpm, vol, dvol, ain, aex, burn, p_in, t_in, p_ex, port, geo, wall, wos, burned, uu, ru, ub, rb, cycles, heat)


# ---------------------------------------------------------------- checks
def checks(spec, shared, tables):
    """Numerical checks that do not rest on the assumed inputs. Each returns text and pass or fail."""
    import cantera as ct
    out = []
    uu, ru, ub, rb, _ = tables
    # 1. Closed, unheated, unburned compression against an entropy integral done separately
    e = Engine("custom", spec, shared)
    v = e.vol[0:721][::-1]           # bottom to top dead centre
    n = len(v) - 1
    P, T, *_ = run(6000.0, v, np.repeat(np.diff(v), 2), np.zeros(n + 1), np.zeros(n + 1), np.zeros(2 * n), 1e5, 400.0, 1e5, (1e-4, 1e-3),
                   (0.076, 15.0, 0.0, 0.0, e.vd), (400.0,) * 3, tuple(map(float, shared["woschni"])), 0.0, uu, ru, ub, rb, 1, 0.0)
    lo, t0 = 0.0, T[0]
    cv = lambda t: (np.interp(t + 5, T_AX, uu) - np.interp(t - 5, T_AX, uu)) / 10
    t = t0
    lnv = np.linspace(0, math.log(v[0] / v[-1]), 20001)
    for d in np.diff(lnv):
        k1 = ru * t / cv(t); t += ru * (t + k1 * d / 2) / cv(t + k1 * d / 2) * d
    out.append(("Closed adiabatic compression, end temperature", f"{T[n]:.2f} K against {t:.2f} K by separate integration", abs(T[n] - t) < 0.5))
    # 2. Burning at constant volume from the tables against Cantera's own equilibrium at constant energy and volume
    names = {"C8H18,isooctane", "O2", "N2", "CO2", "H2O", "CO", "H2", "OH", "O", "H", "NO"}
    gas = ct.Solution(thermo="ideal-gas", species=[x for x in ct.Species.list_from_file("nasa_gas.yaml") if x.name in names])
    gas.set_equivalence_ratio(shared["equivalence_ratio"], "C8H18,isooctane", "O2:1, N2:3.76")
    gas.TP = 700.0, 2.0e6
    V, U = 1 / gas.density, gas.int_energy_mass
    T1, p1 = solve_state(1.0, 1.0, U, V, 2500.0, uu, ru, ub, rb)
    gas.equilibrate("UV")
    out.append(("Constant-volume burn from 700 K and 2 MPa", f"{T1:.0f} K, {p1 / 1e6:.2f} MPa against {gas.T:.0f} K, {gas.P / 1e6:.2f} MPa",
                abs(T1 / gas.T - 1) < 0.005 and abs(p1 / gas.P - 1) < 0.005))
    # 3. Step size
    fine = Engine("custom", spec, shared, STEP / 2)
    a, b = (x.cycle(9000, 1.0, 55, 8, tables) for x in (e, fine))
    out.append(("Halving the step at 9,000 rpm", f"peak pressure {a['pmax'] / 1e6:.3f} and {b['pmax'] / 1e6:.3f} MPa, work {a['work']:.2f} and {b['work']:.2f} J",
                abs(a["pmax"] / b["pmax"] - 1) < 0.005 and abs(a["work"] / b["work"] - 1) < 0.005))
    # 4. Energy over the cycle, with work taken again from the recorded pressure
    w = float(np.sum((a["p"][1:] + a["p"][:-1]) / 2 * np.diff(e.vol)))
    close = a["imbalance"] + (a["work"] - w) / a["fuel"]
    out.append(("Energy account, 9,000 rpm", f"closes to {100 * close:.2f}% of the fuel energy (tolerance 0.5%)", abs(close) < 0.005))
    return out


# ---------------------------------------------------------------- studies
def main():
    spec = json.loads((HERE / "inputs.json").read_text())
    shared = {k: value(v, k) for k, v in spec["shared"].items()}
    throttles = value(spec.get("throttle_openings"), "throttle_openings")
    tables = gas_tables(shared["equivalence_ratio"])
    res = checks(spec, shared, tables)
    lines = ["# Cylinder model results", "", "Written by `cylinder.py`. Do not edit by hand. Every figure below is calculated from assumed inputs "
             "(`inputs.json`), except where marked. Nothing has been built or tested.", "", "## Numerical checks", "", "| Check | Result | |", "|---|---|---|"]
    lines += [f"| {n} | {t} | {'pass' if ok else 'FAIL'} |" for n, t, ok in res]
    for n, t, ok in res:
        print("pass" if ok else "FAIL", n, t)
    if not all(ok for *_, ok in res):
        raise SystemExit("a numerical check failed; no results written")
    if "--check" in sys.argv:
        return
    durations, centre = shared["burn_family"], shared["burn_centre"]
    rows, hist, summary = [], {}, {}
    engines = {n: Engine(n, spec, shared) for n in spec["engines"]}
    raised = {}
    for name, e in engines.items():
        if e.claim:
            raised[name] = match_power(e, *e.claim, durations[1], centre, tables)
    raised = {n: raised.get(n, raised["original_rxv"]) for n in engines}      # the custom engine takes the RXV's
    for name, e in engines.items():
        for rpm in e.g["speeds"]:
            for thr, boost in [(t, 1.0) for t in throttles] + [(1.0, raised[name])]:
                cases = [(d, centre) for d in durations]
                if thr == 1.0:
                    cases.append((durations[0], shared["early_centre"]))
                for d, c in cases:
                    r = e.cycle(rpm, thr, d, c, tables, boost)
                    rows.append(dict(engine=name, rpm=rpm, throttle_area=thr, inlet_ratio=round(boost, 3), burn_deg=d, burn_centre_deg=c,
                                     peak_pressure_MPa=round(r["pmax"] / 1e6, 3), peak_angle_deg=round(float(r["pmax_deg"]), 2),
                                     peak_temperature_K=round(r["tmax"]), imep_MPa=round(r["imep"] / 1e6, 4), bmep_MPa=round(r["bmep"] / 1e6, 4),
                                     torque_Nm=round(r["torque"], 2), power_kW=round(r["power"] / 1000, 2),
                                     volumetric_efficiency=round(r["ve"], 3), wall_heat_kW=round(2 * r["heat"] * rpm / 120 / 1000, 2),
                                     wall_heat_share=round(r["heat_share"], 3), fuel_kW=round(2 * r["fuel"] * rpm / 120 / 1000, 1),
                                     # the second decimal of fuel_kW, and the sign of a vanishing error, differ between machines; + 0.0 turns a rounded -0.0 into 0.0
                                     energy_error=round(r["imbalance"], 5) + 0.0, cycle_drift=round(r["drift"], 5) + 0.0))
                    hist[f"{name}|{rpm}|{thr}|{boost:.3f}|{d}|{c}"] = r["p"][::4].astype("f4")
                    if thr == 1.0 and d == durations[1]:
                        summary[name, rpm, boost > 1] = r
        print("done", name, f"raised inlet ratio {raised[name]:.3f}", flush=True)
    with open(HERE / "cases.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    np.savez_compressed(HERE / "pressure-histories.npz", crank_deg=np.arange(0, 721, 1.0), **hist)
    report(lines, rows, spec, shared, summary, raised)


def match_power(e, hp, rpm, d, c, tables):
    """Inlet pressure ratio at which the engine makes the claimed power: a stand-in for pipe tuning."""
    lo, hi = 1.0, 2.0
    for _ in range(18):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if e.cycle(rpm, 1.0, d, c, tables, mid)["power"] < hp * 745.7 else (lo, mid)
    return round((lo + hi) / 2, 3)


def report(lines, rows, spec, shared, summary, raised):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    key = ("engine", "rpm", "throttle_area", "inlet_ratio", "burn_deg", "burn_centre_deg")
    index = {tuple(x[k] for k in key): x for x in rows}
    fast, mid, slow = shared["burn_family"]; cen, early = shared["burn_centre"], shared["early_centre"]
    lines += ["", "## How to read the pressures", "",
              "Two sets at full throttle. **Untuned** has atmospheric pressure at the throttle. **Raised inlet** lifts that pressure until the original "
              "makes its claimed power at 11,000 rpm, as a stand-in for the pipe tuning the model lacks. The raised set is applied at every speed, "
              "which overstates the pressure away from the tuned speed, so it is an upper estimate for loads. The custom engine uses the RXV's ratio.", "",
              "Each peak is for the average cycle with the middle burn, then the range from slow to fast burn, then the fast burn timed "
              f"{cen - early:.0f}° too early. Single cycles vary: multiply by {shared['single_cycle_peak']} (assumed) for the strongest."]
    for name, e in spec["engines"].items():
        speeds = (e if "speeds" in e else spec["engines"][e["same_as"]])["speeds"]["value"]
        lines += ["", f"## {e['label']}", ""]
        for boost, title in ((1.0, "Untuned"), (raised[name], f"Raised inlet, ratio {raised[name]:.3f}")):
            lines += [f"**{title}**", "",
                      "| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |", "|---|---|---|---|---|---|---|---|"]
            for r in speeds:
                a, b, c, d = (index[name, r, 1.0, boost, x, y] for x, y in ((mid, cen), (slow, cen), (fast, cen), (fast, early)))
                lines.append(f"| {r:,} | {a['peak_pressure_MPa']:.1f} | {b['peak_pressure_MPa']:.1f} to {c['peak_pressure_MPa']:.1f} | {d['peak_pressure_MPa']:.1f} | "
                             f"{a['torque_Nm']:.1f} | {a['power_kW']:.1f} ({a['power_kW'] / 0.7457:.0f}) | {a['volumetric_efficiency']:.2f} | {a['wall_heat_kW']:.1f} |")
            lines.append("")
    lines += ["", f"Worst energy error over all cases: {100 * max(abs(x['energy_error']) for x in rows):.2f}% of fuel energy; worst drift between cycles: "
              f"{100 * max(abs(x['cycle_drift']) for x in rows):.3f}%.", ""]
    (HERE / "results.md").write_text("\n".join(lines))
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
    col = {"custom": "#1f5fa8", "original_rxv": "#c2571a", "original_sxv": "#6b7a3a"}
    for n in spec["engines"]:
        sp = sorted(r for m, r, b in summary if m == n and b)
        lab = spec["engines"][n]["label"]
        ax[0].plot(sp, [summary[n, r, True]["power"] / 745.7 for r in sp], "-", color=col[n], label=lab)
        ax[0].plot(sp, [summary[n, r, False]["power"] / 745.7 for r in sp], "--", color=col[n], lw=1)
        p = summary[n, 7600, True]["p"]; d = np.linspace(0, 720, len(p)); k = np.where(d > 540, d - 720, d); o = np.argsort(k[:-1])
        ax[1].plot(k[:-1][o], p[:-1][o] / 1e6, color=col[n], label=lab)
    for n in ("original_rxv", "original_sxv"):
        hp, at = spec["engines"][n]["claimed_power"]["value"]
        ax[0].plot(at, hp, "x", color=col[n], ms=9, mew=2, label="Claimed, " + spec["engines"][n]["label"].split(", ")[1])
    ax[0].set(xlabel="Engine speed, rpm", ylabel="Brake power, hp", title="Full throttle. Solid: inlet raised to match the claim. Dashed: untuned"); ax[0].set_ylim(0)
    ax[1].set(xlabel="Crank angle, degrees after firing top dead centre", ylabel="Cylinder pressure, MPa", title="Average cycle, full throttle, 7,600 rpm, raised inlet", xlim=(-120, 150))
    for a in ax: a.grid(alpha=.3); a.legend(frameon=False, fontsize=9); a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(HERE / "cylinder-results.png", dpi=130)


if __name__ == "__main__":
    main()
