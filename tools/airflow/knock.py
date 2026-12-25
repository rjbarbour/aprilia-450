#!/usr/bin/env python3
"""Knock margin of both engines in both tunings (issue #197). See README.md.

    python3 tools/airflow/knock.py --check     the comparison with published test-engine results only
    python3 tools/airflow/knock.py --engines   every engine case; writes knock.csv and knock.md (some minutes)
    python3 tools/airflow/knock.py             rewrites knock.md from knock.csv

The unburned gas ahead of the flame is heated by compression alone. Its delay before it lights is Douaud and Eyzat's formula (SAE
780080): 17.68 ms x (octane/100)^3.402 x p^-1.7 x exp(3800/T), p in atmospheres. The share of the delay used up is added over the
cycle. Turned round, that gives the octane number at which the sum just reaches one: the fuel the cycle needs.
"""
import csv
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import airflow as af
from wave import cyl

HERE = Path(__file__).resolve().parent
K = json.loads((HERE / "knock.json").read_text())


def octane_needed(ms, p, T0, burned, tab, stop):
    """ms, Pa, temperature at inlet closing, share burned; the sum ends when the share burned reaches stop."""
    uu, ru = tab[0], tab[1]; T = np.empty(len(p)); T[0] = T0
    for i in range(1, len(p)):
        cv = (np.interp(T[i - 1] + 5, cyl.T_AX, uu) - np.interp(T[i - 1] - 5, cyl.T_AX, uu)) / 10
        T[i] = T[i - 1] * (p[i] / p[i - 1]) ** (ru / (ru + cv))
    rate = (p / 101325) ** 1.7 * np.exp(-3800 / T) / 17.68
    use = burned <= stop
    total = np.sum((rate[1:] + rate[:-1]) / 2 * np.diff(ms) * use[1:])
    return 100 * total ** (1 / 3.402), T[use].max()


def wiebe(x):
    return np.where(x <= 0, 0.0, 1 - np.exp(-6.908 * np.clip(x, 0, 1) ** 3))


def closed_cycle(bore, stroke, rod, cr, rpm, closes, p0, T0, y0, start, duration, tab, walls=(430, 450, 400)):
    """Pressure from inlet closing (degrees after bottom dead centre) for the octane-rating engine."""
    uu, ru, ub, rb, _ = tab; a = np.arange(-180 + closes, 100.01, 0.25); r = stroke / 2; A = math.pi / 4 * bore ** 2; vd = A * stroke
    q = np.radians(a); V = vd / (cr - 1) + A * (r + rod - r * np.cos(q) - np.sqrt(rod ** 2 - (r * np.sin(q)) ** 2))
    x = wiebe((a - start) / duration); dt = 0.25 / (6 * rpm); sp = 2 * stroke * rpm / 60; C = af.SHARED["woschni"]
    T, p, y = T0, p0, y0
    m = p0 * V[0] / (cyl.props(T0, math.log(p0), y0, uu, ru, ub, rb)[2] * T0)
    U = m * cyl.props(T0, math.log(p0), y0, uu, ru, ub, rb)[0]; P = [p0]
    for i in range(len(a) - 1):
        for part in (0.5, 1.0):
            Vm = V[i] + part * (V[i + 1] - V[i]); w = C[2] * sp + (C[3] * vd * T0 / (p0 * V[0]) * max(p - p0 * (V[0] / Vm) ** 1.32, 0) if x[i] > 0 else 0)
            h = C[0] * bore ** -0.2 * (p / 1000) ** 0.8 * T ** -0.55 * w ** 0.8
            dq = h * dt * part * (A * (T - walls[0]) + A * (T - walls[1]) + 4 * Vm / bore * (T - walls[2]))
            yy = y + (1 - y0) * 0.97 * part * (x[i + 1] - x[i]); Un = U - dq - p * (Vm - V[i]); T, p = cyl.solve_state(m, yy, Un, Vm, T, uu, ru, ub, rb)
        U, y = Un, yy; P.append(p)
    return a, np.array(P), x, dt * 1000 * np.arange(len(a)) * 1.0


def published():
    """Octane number the method asks for, against the fuel used, at compression ratios where the test engine was measured to knock lightly."""
    e = K["test_engine"]; out = []
    for c in e["cases"]:
        tab = af.tables(c["phi"])
        a, p, x, ms = closed_cycle(e["bore"] / 1000, e["stroke"] / 1000, e["rod"] / 1000, c["compression_ratio"], c["rpm"], e["inlet_closes_abdc"], c["pressure_closing"], c["inlet_K"] + e["heating_K"]["value"],
                                   e["residual"]["value"], -c["spark_btdc"] + e["flame_delay_deg"]["value"], e["burn_deg"]["value"], tab)
        out.append((c, *octane_needed(ms, p, c["inlet_K"] + e["heating_K"]["value"], x, tab, K["burned_at_end"]["value"]), p.max() / 1e6))
    return out


def cycle_need(job):
    """Octane number each cylinder needs, and the torque, for one engine, set of inputs, speed, air temperature and burn centre."""
    name, i, rpm, hotter, centre, loss = job
    q, joined = af.sample_sets()[i]; tab = af.tables(af.SHARED["equivalence_ratio"])
    r = af.run(name, q, rpm, joined, record=9000, centre=centre, hotter=hotter, throttle_loss=loss); kept = r["kept"]
    e = af.engine(name, q["flow"], q["original_head"]); closes = e["deg"][(e["ain"] > 0) & (e["deg"] > 400)].max() - 719
    start = centre - (math.log(2) / 6.908) ** (1 / 3) * q["burn"]; need = []
    for j, phase in enumerate((0, -af.FIRING % 720)):
        th = (kept[:, 0] + phase + 360) % 720 - 360; o = np.argsort(th); th, p, T = th[o], kept[o, 2 + 3 * j], kept[o, 3 + 3 * j]
        m = (th >= closes) & (th < 120); th, p, T = th[m], p[m], T[m]
        need.append(octane_needed((th - th[0]) / (6 * rpm) * 1000, p, T[0], wiebe((th - start) / q["burn"]), tab, K["burned_at_end"]["value"])[0])
    return max(need), r["torque"]


def steady_loss(job):
    """Throttle loss that brings the engine down to the torque asked for."""
    name, i, rpm, torque, hotter = job; q, joined = af.sample_sets()[i]; lo, hi = 0.0, 9.0
    for _ in range(9):
        mid = (lo + hi) / 2
        if af.run(name, q, rpm, joined, hotter=hotter, throttle_loss=math.exp(mid) - 1)["torque"] > torque: lo = mid
        else: hi = mid
    return math.exp(mid) - 1


def latest(need, torque, centres, fuel):
    """Burn centre that gives the most torque without knock on this fuel, and the share of the best torque left there."""
    if need[-1] > fuel: return None, torque[-1] / torque.max()
    knock = centres[0] if need[0] <= fuel else float(np.interp(-fuel, -need, centres))
    c = max(knock, centres[int(torque.argmax())])
    return c, float(np.interp(c, centres, torque) / torque.max())


def full_throttle(name, rpm, hotter, centres, A):
    """A row of knock.csv. A holds the octane number needed and the torque, by set of inputs and burn centre."""
    return dict(engine=name, load="full throttle", rpm=rpm, hotter_K=hotter, **{f"needs_at_{c}": round(float(np.median(A[:, k, 0])), 1) for k, c in enumerate(centres)},
                low=round(float(A[:, 0, 0].min()), 1), high=round(float(A[:, 0, 0].max()), 1), **{f"torque_at_{c}": round(float(np.median(A[:, k, 1])), 1) for k, c in enumerate(centres)})


def best_sets(count):
    """The sets of inputs that match the published torque and power best."""
    return [int(i) for i in np.argsort(-af.weights(af.read_samples()))[:count]]


def engines(workers):
    S = {k: v["value"] for k, v in K["engine_cases"].items()}; cen = S["burn_centres"]
    best = best_sets(S["sets"]); hot = (0.0, float(S["hotter"]))
    rpm, kW = S["steady"]; torque = kW * 1000 / (rpm * math.pi / 30)
    keys = [(n, r, h) for n in S["engines"] for r in S["speeds"] for h in hot if r <= af.LIMIT[n]]
    with ProcessPoolExecutor(workers) as pool:
        jobs = [(n, i, r, h, c, None) for n, r, h in keys for i in best for c in cen]
        got = dict(zip(jobs, pool.map(cycle_need, jobs, chunksize=4)))
        light = [(n, i, rpm, torque, h) for n in S["engines"] for h in hot for i in best]
        loss = list(pool.map(steady_loss, light)); part = [(n, i, rpm, h, cen[0], x) for (n, i, _, _, h), x in zip(light, loss)]
        light = dict(zip(part, pool.map(cycle_need, part)))
    rows = []
    for n, r, h in keys: rows.append(full_throttle(n, r, h, cen, np.array([[got[n, i, r, h, c, None] for c in cen] for i in best])))
    for n in S["engines"]:
        for h in hot:
            A = np.array([v for k, v in light.items() if k[0] == n and k[3] == h])
            rows.append(dict(engine=n, load="70 mph", rpm=rpm, hotter_K=h, **{f"needs_at_{cen[0]}": round(float(np.median(A[:, 0])), 1)}, low=round(float(A[:, 0].min()), 1), high=round(float(A[:, 0].max()), 1), **{f"torque_at_{cen[0]}": round(float(np.median(A[:, 1])), 1)}))
    with open(HERE / "knock.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)


def report():
    S = {k: v["value"] for k, v in K["engine_cases"].items()}; cen = S["burn_centres"]; out = []; add = out.append
    R = list(csv.DictReader(open(HERE / "knock.csv"))); P = published(); err = np.array([on - c["octane"] for c, on, *_ in P])
    add("# Knock margin results\n\nWritten by `knock.py`. Every figure is calculated. No engine has been measured, and no constant was adjusted to a measurement.\n")
    add("## Comparison with published test-engine results\n\nIn each case the test engine was measured to knock lightly on the fuel given, so the octane number that the method asks for should equal the fuel's.\n\n| Case | Compression ratio | Fuel | Method asks for | Difference |\n|---|---|---|---|---|")
    for c, on, T, pk in P: add(f"| {c['name']} | {c['compression_ratio']} | {c['octane']} | {on:.1f} | {on - c['octane']:+.1f} |")
    add(f"\nThe differences run from {err.min():+.1f} to {err.max():+.1f}. The method asks for too much octane in {int((err > 0).sum())} of {len(err)} cases, so it is more likely to report knock where there is none than to miss it. The test engine ran at 600 and 900 rpm. Nothing here checks the method above that speed.\n")
    label = af.title
    for h, title in ((0.0, "Air at 25 °C"), (float(S["hotter"]), f"Air at {25 + S['hotter']} °C")):
        add(f"## {title}, full throttle\n\nThe octane column is the middle of {S['sets']} sets of inputs with half the fuel burned at 8° after top dead centre, and the range in brackets covers all of them. The other columns give the burn centre that makes the most torque without knock on each fuel, and the torque lost against the best of the burn centres tried.\n")
        add("| Engine | rpm | Octane needed at 8° | " + " | ".join(f"Margin on {f}" for f in S["fuels"]) + " | " + " | ".join(f"{f} RON: burn centre, torque lost" for f in S["fuels"]) + " |\n|---|---|---|" + "---|" * (2 * len(S["fuels"])))
        for r in R:
            if r["load"] != "full throttle" or float(r["hotter_K"]) != h: continue
            need, tq = (np.array([float(r[f"{k}_at_{c}"]) for c in cen]) for k in ("needs", "torque")); cells = []
            for f in S["fuels"]:
                c, share = latest(need, tq, cen, f); cells.append(f"over {cen[-1]}°" if c is None else (f"{c:.0f}°, " + ("none" if share > 0.995 else f"{100 * (1 - share):.0f}%")))
            add(f"| {label(r['engine'])} | {int(r['rpm']):,} | {need[0]:.0f} ({float(r['low']):.0f} to {float(r['high']):.0f}) | " + " | ".join(f"{f - need[0]:+.0f}" for f in S["fuels"]) + " | " + " | ".join(cells) + " |")
        add("")
    add(f"## Steady 70 mph\n\n{S['steady'][0]:,} rpm and {S['steady'][1]} kW, part throttle, burn centre 8°.\n\n| Engine | Air | Octane needed | " + " | ".join(f"Margin on {f}" for f in S["fuels"]) + " |\n|---|---|---|" + "---|" * len(S["fuels"]))
    for r in R:
        if r["load"] == "70 mph":
            x = float(r["needs_at_8"]); add(f"| {label(r['engine'])} | {25 + float(r['hotter_K']):.0f} °C | {x:.0f} ({float(r['low']):.0f} to {float(r['high']):.0f}) | " + " | ".join(f"{f - x:+.0f}" for f in S["fuels"]) + " |")
    (HERE / "knock.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    if "--check" in sys.argv:
        for c, on, T, pk in published(): print(f"{c['name']:34s} fuel {c['octane']} needs {on:6.1f}  error {on - c['octane']:+5.1f}")
    else:
        if "--engines" in sys.argv: engines(int(os.environ.get("WORKERS", os.cpu_count())))
        report()
