#!/usr/bin/env python3
"""Sums behind the draft specification of the modified original engine (issues #73 to #77).

Rev limit, piston, valve springs, final drive, flywheel and oil, each compared with the original as
Aprilia built it. It uses the pressures of tools/cylinder and the crank mechanism of tools/cranktrain.

Run from the repository root:
    python3 tools/modified/modified.py              writes results.md beside this script
    python3 tools/modified/modified.py --pressures  first runs the cylinder model again for pressures.npz and performance.csv
Needs NumPy; --pressures also needs what tools/cylinder needs. Every result is calculated from inputs with the
status given in inputs.json. Nothing has been built or measured.
"""
import copy
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools/cranktrain"), str(ROOT / "tools/cylinder")]
import bearing_loads as bl  # noqa: E402
import original  # noqa: E402

SPEEDS = (3000, 5000, 7600, 9000, 9500, 10000, 10500, 11000, 11500)
ENGINE = "original_rxv"


def read(path):
    return json.loads((ROOT / path).read_text())


SPEC = json.loads((HERE / "inputs.json").read_text())
CYL = read("tools/cylinder/inputs.json")
RATIO_NOW = bl.value(CYL["engines"][ENGINE]["compression_ratio"], "compression_ratio")


# Figures that another tool's inputs already define.
SHARED = {
    ("speed", "limiter_now"): read("tools/cam/inputs.json")["speed_standard_limiter_rpm"],
    ("flywheel", "strong_cycle"): CYL["shared"]["single_cycle_peak"],
}


def get(group, name):
    if (group, name) in SHARED:
        return bl.value(SHARED[group, name], f"{group}.{name}")
    return bl.value(SPEC[group].get(name), f"{group}.{name}")


def pressures():
    """Pressure histories and full-throttle performance at both compression ratios, and at a no-load idle."""
    import cylinder as cy
    shared = {k: cy.value(v, k) for k, v in CYL["shared"].items()}
    tables = cy.gas_tables(shared["equivalence_ratio"])
    if not all(ok for *_, ok in cy.checks(CYL, shared, tables)):
        raise SystemExit("a check of the cylinder model failed; nothing written")
    burn, centre = shared["burn_family"][1], shared["burn_centre"]
    base = cy.Engine(ENGINE, CYL, shared)
    raised = cy.match_power(base, *base.claim, burn, centre, tables)
    hist, rows = {}, []
    for ratio in (RATIO_NOW, get("piston", "new_ratio")):
        spec = copy.deepcopy(CYL)
        spec["engines"][ENGINE]["compression_ratio"]["value"] = ratio
        e = cy.Engine(ENGINE, spec, shared)
        for boost, name in ((1.0, "untuned"), (raised, "raised inlet")):
            for rpm in SPEEDS:
                r = e.cycle(rpm, 1.0, burn, centre, tables, boost)
                hist[f"{ratio:g}|{name}|{rpm}"] = r["p"][::4].astype("f4")
                rows.append(dict(ratio=ratio, inlet=name, rpm=rpm, peak_MPa=round(r["pmax"] / 1e6, 2), torque_Nm=round(r["torque"], 1), power_hp=round(r["power"] / 745.7, 1)))
    idle, lo, hi = get("flywheel", "idle_now"), 1e-4, 0.3
    for _ in range(30):                                   # throttle at which the engine only turns itself
        mid = math.sqrt(lo * hi)
        r = base.cycle(idle, mid, burn, centre, tables)
        lo, hi = (mid, hi) if r["power"] < 0 else (lo, mid)
    hist["idle"] = r["p"][::4].astype("f4")
    print(f"idle: throttle area {mid:.4f}, brake power {r['power']:.1f} W, peak {r['pmax'] / 1e6:.2f} MPa")
    np.savez_compressed(HERE / "pressures.npz", **hist)
    with open(HERE / "performance.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def train(piston=1.0):
    """The original's crank mechanism on masses that stand in for unmeasured ones."""
    spec = read("tools/cranktrain/inputs.json")
    g = {k: bl.value(v, k) for k, v in spec["geometry"].items()}
    e = CYL["engines"][ENGINE]
    g |= {k: bl.value(e[k], k) for k in ("bore", "stroke", "rod")}
    m = bl.original_masses(spec)
    m["piston_group"] *= piston
    t = bl.Train(g, m)
    t.unbalance = t.best_unbalance() / 1e6
    return t, m


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(str(c) for c in r) + " |" for r in rows), ""]


def limiter(out, perf):
    now, new, race = (get("speed", k) for k in ("limiter_now", "limiter_new", "limiter_race"))
    stroke = bl.value(CYL["engines"][ENGINE]["stroke"], "stroke") / 1000
    (t, _), rows = train(), []
    p = np.load(HERE / "pressures.npz")
    pull = lambda tr, n: max(np.abs(f[357:364]).max() for f in tr.loads(np.full(bl.N, bl.AMBIENT), n)["rod"][:1])
    for n in get("speed", "candidates"):
        a = perf[RATIO_NOW, "untuned", n]["power_hp"], perf[RATIO_NOW, "raised inlet", n]["power_hp"]
        rows.append([f"{n:,}", f"{2 * stroke * n / 60:.1f}", f"{100 * (n / now) ** 2:.0f}%", f"{pull(t, n) / 1e3:.1f}", f"{a[0]:.0f} to {a[1]:.0f}"])
    out += ["## Rev limit", ""] + table(["Limiter, rpm", "Mean piston speed, m/s", "Inertia load against 11,500 rpm", "Pull on the crankpin at overlap dead centre, kN", "Power there, hp"], rows)
    hp, at = bl.value(CYL["engines"][ENGINE]["claimed_power"], "claimed_power")
    out += [f"Power at {new:,} rpm if the engine only held the torque of its claimed peak ({hp} hp at {at:,} rpm): {hp * new / at:.0f} hp. The low end of the range has no pipe tuning in it; the high end matches the claim. No dyno curve of an RXV 450 is held.", ""]
    rows = []
    for n in (3000, 5000, 7600, new, now):
        cells = []
        for ratio in (RATIO_NOW, get("piston", "new_ratio")):
            load = max(np.abs(f).max() for f in t.loads(p[f"{ratio:g}|raised inlet|{n}"][:bl.N].astype(float), n)["rod"])
            cells += [f"{perf[ratio, 'raised inlet', n]['peak_MPa']:.1f}", f"{load / 1e3:.1f}"]
        rows.append([f"{n:,}", *cells])
    c = f"{get('piston', 'new_ratio'):g}"
    out += ["Firing loads, full throttle, raised inlet, average cycle:", ""] + table(["rpm", f"Peak pressure at {RATIO_NOW:g}:1, MPa", "Rod bearing, kN", f"Peak pressure at {c}:1, MPa", "Rod bearing, kN"], rows)
    out += ["A lower limiter cuts the inertia load only. The largest rod bearing load comes from firing at low speed and full throttle, and the limiter does not change it.", ""]


def piston(out, perf):
    bore, stroke = (bl.value(CYL["engines"][ENGINE][k], k) / 10 for k in ("bore", "stroke"))
    area = math.pi / 4 * bore ** 2
    swept, new = area * stroke, get("piston", "new_ratio")
    extra = swept / (new - 1) - swept / (RATIO_NOW - 1)
    drop = extra / area * 10
    t, m = train()
    ends = t.mr * t.c / t.l
    ln, l0, heavy = get("speed", "limiter_new"), get("speed", "limiter_now"), get("piston", "heavier")
    rec = lambda k: t.mp * k + ends
    same = ((l0 / ln) ** 2 * rec(1) - ends) / t.mp
    lag = math.degrees(drop / get("piston", "sprocket_radius"))
    n = 10000
    a, b = perf[RATIO_NOW, "raised inlet", n], perf[new, "raised inlet", n]
    out += ["## Piston and compression", ""] + table(["Item", "Value"], [
        [f"Clearance volume at {RATIO_NOW:g}:1", f"{swept / (RATIO_NOW - 1):.2f} cm³ a cylinder"],
        [f"Extra volume for {new:g}:1", f"{extra:.2f} cm³ a cylinder"],
        ["Same change as a drop in crown height over the whole bore", f"{drop:.2f} mm"],
        [f"Peak pressure at {n:,} rpm, raised inlet", f"{a['peak_MPa']} to {b['peak_MPa']} MPa ({100 * (b['peak_MPa'] / a['peak_MPa'] - 1):.0f}%)"],
        [f"Power at {n:,} rpm, raised inlet", f"{a['power_hp']} to {b['power_hp']} hp"],
        ["If a thicker gasket gave the drop instead: delay of the camshafts", f"about {lag:.1f}° at the cam, {2 * lag:.1f}° at the crank"],
        [f"Reciprocating load at {ln:,} rpm with a piston {100 * (heavy - 1):.0f}% heavier, against the original at {l0:,}", f"{100 * (ln / l0) ** 2 * rec(heavy) / rec(1):.0f}%"],
        [f"Piston mass that would bring the load at {ln:,} rpm back to the original's at {l0:,}", f"{same:.2f} times the original"]])
    out += [f"The shares use the custom model's piston ({m['piston_group']:.0f} g with pin and rings) and its earlier steel rod in place of the original's, which have not been weighed.", ""]


def springs(out):
    race, now, new, over = (get("speed", k) for k in ("limiter_race", "limiter_now", "limiter_new", "overspeed"))
    rows = [[f"{n:,}", f"{100 * (n / race) ** 2:.0f}%", f"{100 * (n / now) ** 2:.0f}%", why] for n, why in
            ((new, "new limiter, no margin"), (round(new * over), f"new limiter with {100 * (over - 1):.0f}% overspeed"), (now, "standard limiter"), (round(now * over), f"standard limiter with {100 * (over - 1):.0f}% overspeed"), (race, "race-map limiter"))]
    out += ["## Valve springs", "", "Spring force needed over the cam nose, which follows speed squared whatever the valve weighs:", ""]
    out += table(["Speed, rpm", "Share of the force needed at 13,000", "Share of the force needed at 11,500", "Case"], rows)
    k = (new * over / race) ** 2
    out += [f"The parts catalogue lists one inlet and one exhaust spring for every version, the race version included. If those springs control the valves at the {race:,} rpm of Aprilia's race map (inferred, and Aprilia warns against that map), {100 * k:.0f}% of their force would do so at {new * over:,.0f} rpm. Contact stress on the cam nose at idle would fall to {100 * math.sqrt(k):.0f}%, as it follows the square root of force.", ""]
    dp = get("valves", "port_difference")
    f = {s: math.pi / 4 * bl.value(CYL["engines"][ENGINE][f"{s}_valve"], f"{s}_valve") ** 2 * dp / 1000 for s in ("inlet", "exhaust")}
    out += [f"Floor for the force with the valve shut: {f['inlet']:.0f} N on an inlet valve and {f['exhaust']:.0f} N on an exhaust valve, to resist {dp} kPa. The original's fitted force is not known.", ""]


def gearing(out):
    primary, first, fifth = ((lambda a: a[1] / a[0])(get("gearing", k)) for k in ("primary", "first", "fifth"))
    c, v, idle = get("gearing", "circumference"), get("gearing", "cruise") * 0.44704, get("flywheel", "idle_now")
    lim = get("speed", "limiter_new")
    rows = []
    for a, b in get("gearing", "pairs"):
        f = b / a
        cruise = v / c * 60 * f * fifth * primary
        mph = lambda rpm, gear: rpm / 60 * c / (f * gear * primary) / 0.44704
        rows.append([f"{a}/{b}", f"{f:.3f}", f"{cruise:,.0f}", f"{100 * cruise / lim:.0f}%", f"{mph(idle, first):.1f}", f"{mph(lim, fifth):.0f}", f"{1000 / c * f * fifth * primary:,.0f}"])
    out += ["## Final drive", ""] + table(["Sprockets", "Ratio", "rpm at 70 mph in fifth", f"Share of {lim:,}", f"mph in first at {idle:,} rpm", f"mph in fifth at {lim:,} rpm", "Crank turns a km in fifth"], rows)
    std, new = 48 / 15, (lambda p: p[1] / p[0])(get("gearing", "chosen"))
    keep = idle * new / std
    out += [f"To keep the standard slow speed in first gear with {'/'.join(map(str, get('gearing', 'chosen')))}, the engine would have to idle at {keep:,.0f} rpm in place of {idle:,}.", ""]
    return keep


def taper_capacity():
    """Lowest and highest torque in N m that friction in the crank taper can hold, without the key."""
    radius, a, _ = original.taper()
    cap = []
    for k, mu in zip(sorted(get("flywheel", "nut_factor"), reverse=True), sorted(get("flywheel", "taper_friction"))):
        clamp = get("flywheel", "nut_torque") / (k * get("flywheel", "nut_thread") / 1000)
        cap.append(mu * clamp * radius / 1000 / (math.sin(a) + mu * math.cos(a)))
    return cap


def flywheel(out, idle_wanted):
    t, m = train()
    p = np.load(HERE / "pressures.npz")
    rpm = get("flywheel", "idle_now")
    own, rotor = (m["crank_inertia"] + m["attached_inertia"]) / 1e6, 1991e-6
    tq = t.loads(p["idle"][:bl.N].astype(float), rpm)["torque"]
    e = np.ptp(np.cumsum(tq - tq.mean()) * math.radians(1))
    out += ["## Flywheel", "", f"Criterion: the energy taken from and given back to the crank within one idle cycle, {e:.0f} J at {rpm:,} rpm with no load, should be no larger a share of the stored energy than it is now. The inertia has to rise as the idle speed falls, by one over speed squared. The custom model's crank, rotor and gears ({own:.5f} kg m²) stand in for the original's.", ""]
    r = get("flywheel", "ring_radius") / 1000
    cap = taper_capacity()
    strong = get("flywheel", "strong_cycle")
    peak = 0
    for n in (3000, 5000, 7600, 10000):
        h = p[f"{RATIO_NOW:g}|raised inlet|{n}"][:bl.N].astype(float)
        h = np.where((np.arange(bl.N) < 120) | (np.arange(bl.N) > 700), h * strong, h)
        peak = max(peak, np.abs(t.loads(h, n)["torque"]).max())
    rows = []
    for g in [0, *get("flywheel", "ring_masses")]:
        add = g / 1000 * r * r
        rows.append([f"{g} g", f"{add:.5f}", f"+{100 * add / own:.0f}%", f"{rpm / math.sqrt(1 + add / own):,.0f}", f"{peak * (rotor + add) / (own + add):.0f}"])
    out += table([f"Ring at {r * 1000:.0f} mm radius", "Added inertia, kg m²", "Change", "Idle with the same steadiness, rpm", "Peak torque through the rotor's taper, N m"], rows)
    need = own * ((rpm / idle_wanted) ** 2 - 1)
    out += [f"The idle that offsets the taller gearing ({idle_wanted:,.0f} rpm) needs {need:.5f} kg m² more, a ring of {need / r / r * 1000:.0f} g at that radius. An idle of 1,400 rpm needs {own * ((rpm / 1400) ** 2 - 1) / r / r * 1000:,.0f} g.", "",
            f"The taper can pass about {cap[0]:.0f} to {cap[1]:.0f} N m at the documented {get('flywheel', 'nut_torque')} N m on the nut, if the taper is as the model of the original engine draws it, which is assumed. The peak crank torque used is {peak:.0f} N m, a strong cycle at full throttle, shared by inertia with no load taken off by the clutch, which overstates it.", ""]


def oil(out):
    v, extra = get("oil", "change_now"), get("oil", "extra")
    total = v + extra
    road, sport, literal = (get("oil", k) for k in ("road_interval", "sport_interval", "sport_interval_literal"))
    rows = [["RXV and SXV, restricted road version", f"{road:,}", v, f"{road / v:,.0f}"]] + [[n, f"{k:,}", l, f"{k / l:,.0f}"] for n, k, l in get("oil", "others")]
    out += ["## Oil", ""] + table(["Engine", "Oil change, km", "Oil, litres", "km a litre"], rows)
    out += table(["Item", "Value"], [
        ["New oil volume at a change", f"{total:.1f} litres"],
        ["Added oil mass", f"{extra * get('oil', 'density'):.1f} kg, before the larger tank"],
        ["Road interval at Aprilia's own km a litre", f"{road * total / v:,.0f} km"],
        ["The same, halved for dust, wet or off-road use as Aprilia asks", f"{road * total / v / 2:,.0f} km"],
        [f"Sport chart, scaled the same way, if {sport} hours is the repeat change (assumed)", f"{sport * total / v:.0f} hours"],
        [f"The same, if its \"every {literal} hours\" heading is meant literally", f"{literal * total / v:.0f} hours"],
        [f"Oil volume that {get('oil', 'half_way'):,} km would need at Aprilia's km a litre", f"{get('oil', 'half_way') * v / road:.1f} litres"],
        ["Scavenge pump size against feed pump", f"{(lambda h: h[1] / h[0])(get('oil', 'rotor_heights')):.1f} to 1"]])
    (c, d), (a, b) = get("gearing", "pairs")[0], get("gearing", "chosen")
    out += [f"Aprilia replaces pistons at {get('oil', 'piston_interval'):,} km on the road chart. The same number of crank turns in fifth with {a}/{b} is {get('oil', 'piston_interval') * (d / c) / (b / a):,.0f} km.", ""]


def main():
    if "--pressures" in sys.argv:
        pressures()
    perf = {}
    for r in csv.DictReader(open(HERE / "performance.csv")):
        perf[float(r["ratio"]), r["inlet"], int(r["rpm"])] = {k: float(r[k]) for k in ("peak_MPa", "torque_Nm", "power_hp")}
    out = ["# Modified original engine: results", "", "Written by `modified.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json`, `tools/cylinder/inputs.json`, `tools/cranktrain/inputs.json` and `tools/cam/inputs.json`, whose evidence status is given there. Nothing has been built or tested. The pressures are uncalibrated.", ""]
    limiter(out, perf)
    piston(out, perf)
    springs(out)
    keep = gearing(out)
    flywheel(out, keep)
    oil(out)
    (HERE / "results.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
