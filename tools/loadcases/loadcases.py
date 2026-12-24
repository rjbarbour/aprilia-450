#!/usr/bin/env python3
"""Load cases for the design basis (issue #146): one full-throttle torque curve, the bearing loads on it, and low-speed running.

The raised inlet of tools/cylinder gives more torque below about 8,000 rpm than any published figure for the original. Here
the inlet pressure is lowered at each speed until the torque is at or under a published figure, and tools/cranktrain works
out the rod and main bearing loads from the pressures that remain.

Run from the repository root:
    python3 tools/loadcases/loadcases.py     writes results.md beside this script
Needs what tools/cylinder needs. Every result is calculated from inputs whose status is given in the inputs files. Nothing
has been built or tested, and the pressures are uncalibrated.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools" / t) for t in ("duty", "modified", "cranktrain", "cylinder", "airflow")]
import airflow  # noqa: E402
import bearing_loads as bl  # noqa: E402
import cylinder as cy  # noqa: E402
import duty  # noqa: E402
import modified as mod  # noqa: E402

SPEC = json.loads((HERE / "inputs.json").read_text())
CAP = bl.value(SPEC["torque_cap"], "torque_cap")
N = bl.N


def custom_train():
    spec = json.loads((ROOT / "tools/cranktrain/inputs.json").read_text())
    g, m = ({k: bl.value(v, k) for k, v in spec[part].items()} for part in ("geometry", "masses"))
    return bl.Train(g, m), g


def history(r):
    return r["p"][::4][:N].astype(float)


def strongest(p, factor):
    """The strongest single cycles, as tools/cranktrain takes them: the burn's share of the pressure is scaled."""
    return np.where((np.arange(N) < 120) | (np.arange(N) > 700), p * factor, p)


def capped(build, rpm, cap=CAP):
    """Full throttle with the inlet pressure lowered, where needed, until the torque is no more than the cap."""
    run = lambda ratio: build.e.cycle(rpm, 1.0, build.burn, build.centre, build.tables, ratio)  # noqa: E731
    r, ratio = run(build.raised), build.raised
    if r["torque"] > cap:
        lo, hi = 0.6, build.raised
        for _ in range(20):
            ratio = (lo + hi) / 2
            r = run(ratio)
            lo, hi = (ratio, hi) if r["torque"] < cap else (lo, ratio)
        if abs(r["torque"] - cap) > 0.05:
            raise SystemExit(f"no inlet pressure gives {cap} N m at {rpm} rpm")
    return r, ratio


def upper_torque():
    """The upper end of the 10 to 90% range of torque that tools/airflow calculates, by engine and speed: a function of rpm for each engine.

    The custom engine takes the higher of its two versions, as drawn and with the valve pockets opened out."""
    samples = airflow.read_samples()
    bands = airflow.bands(samples, airflow.weights(samples))
    find = lambda names: lambda rpm: max(float(np.interp(rpm, bands[n][:, 0], bands[n][:, 3])) for n in names)  # noqa: E731
    return {name: find(names) for name, names in SPEC["upper_curve"]["value"].items()}


def reaching(build, rpm, torque):
    """Full throttle with the inlet pressure set so that the torque is this figure, above the raised set's pressure if need be."""
    lo, hi = 0.6, 2.0
    for _ in range(24):
        ratio = (lo + hi) / 2
        r = build.e.cycle(rpm, 1.0, build.burn, build.centre, build.tables, ratio)
        lo, hi = (ratio, hi) if r["torque"] < torque else (lo, ratio)
    if abs(r["torque"] - torque) > 0.05:
        raise SystemExit(f"no inlet pressure gives {torque:.1f} N m at {rpm} rpm")
    return r, ratio


def curve(build, train, rod_area, main_area, speeds, strong, cap=CAP):
    """Bearing loads at each speed. The cap is a torque limit in N m, or a function that gives the torque to reach at each speed."""
    rows = []
    for rpm in speeds:
        r, ratio = reaching(build, rpm, cap(rpm)) if callable(cap) else capped(build, rpm, cap)
        a, b = (train.loads(p, rpm) for p in (history(r), strongest(history(r), strong)))
        big = lambda f: max(np.abs(x).max() for x in f)  # noqa: E731
        rows.append(dict(rpm=rpm, ratio=ratio, torque=r["torque"], hp=r["power"] / 745.7, peak=r["pmax"] / 1e6, rod=big(a["rod"]) / 1e3, rod_strong=big(b["rod"]) / 1e3,
                         rod_mpa=big(a["rod"]) / rod_area, rod_strong_mpa=big(b["rod"]) / rod_area, left=np.abs(a["main"][0]).max() / 1e3, right=np.abs(a["main"][1]).max() / 1e3))
        rows[-1]["main_mpa"] = max(rows[-1]["left"], rows[-1]["right"]) * 1e3 / main_area
    return rows


def swing(train, p, rpm):
    """Speed swing over a cycle, highest to lowest, as a share of the mean speed."""
    tq = train.loads(p, rpm)["torque"]
    return np.ptp(np.cumsum(tq - tq.mean()) * math.radians(1)) / (train.inertia * (rpm * math.pi / 30) ** 2)


def low_speed(build, train):
    rows = []
    for s in duty.STATES:
        if s.get("full") or s["gear"] > 2:
            continue
        rpm = duty.crank_speed(s, build.__dict__)
        opening = build.hold(rpm, duty.road_power(s))["throttle"]
        r = build.e.cycle(rpm, opening, build.burn, build.centre, build.lean)
        rows.append([s["name"], f"{rpm:,.0f}", f"{r['pmax'] / 1e6:.1f}", f"{swing(train, history(r), rpm):.0%}"])
    return rows


def heavier_piston():
    """Largest extra unbalanced force from two heavier pistons on a crank balanced for the lighter ones, N."""
    t, _ = mod.train()
    rpm, share = mod.get("speed", "limiter_new"), mod.get("piston", "heavier") - 1
    before = t.momentum_shake(rpm)
    one = t.mp * share * t.r * (1 + t.r / t.l) * (rpm * math.pi / 30) ** 2
    added = t.mp * share
    t.mp += added
    return added * 1e3, one, np.abs(t.momentum_shake(rpm) - before).max(), rpm


def upper_report(high, margin):
    out = ["## Upper estimate of the torque, from the pipe model", "", f"The torque at each speed is the upper end of the 10 to 90% range in `tools/airflow`. For the custom engine it is the higher of the engine as drawn and the engine with its valve pockets opened out. "
           f"The curve is uncalibrated, and it is an upper estimate and not the expected torque. The inlet pressure is set at each speed to reach it. The {CAP} N m case is beside it.", ""]
    needs = []
    for name, (now, up) in high.items():
        mains = name == "Custom"
        out += [f"### {name}", ""]
        head = ["rpm", "Torque, N m", "Inlet pressure ratio", "Peak pressure, MPa", f"The same at {CAP} N m", "Rod bearing, average, MPa", f"The same at {CAP} N m", "Rod bearing, strongest, MPa", f"The same at {CAP} N m"]
        head += ["Highest main, average, kN", f"The same at {CAP} N m"] if mains else []
        out += duty.table(head, [[f"{b['rpm']:,}", f"{b['torque']:.1f}", f"{b['ratio']:.3f}", f"{b['peak']:.1f}", f"{a['peak']:.1f}", f"{b['rod_mpa']:.0f}", f"{a['rod_mpa']:.0f}", f"{b['rod_strong_mpa']:.0f}", f"{a['rod_strong_mpa']:.0f}"]
                                 + ([f"{max(b['left'], b['right']):.1f}", f"{max(a['left'], a['right']):.1f}"] if mains else []) for a, b in zip(now, up)])
        top = max(up, key=lambda r: r["rod_strong_mpa"])
        needs.append([name, f"{top['rpm']:,}", f"{top['rod_strong_mpa']:.0f}", " to ".join(f"{top['rod_strong_mpa'] * k:.0f}" for k in margin), f"{max(r['torque'] for r in up):.0f}"])
    out += [f"The rod shell rating that leaves {margin[0] - 1:.0%} to {margin[1] - 1:.0%} over the strongest cycles of this curve:", ""]
    return out + duty.table(["Engine", "Worst speed", "Strongest cycles, MPa", "Rating needed, MPa", "Highest torque on the curve, N m"], needs)


def gearbox_report(builds, upper):
    """Gearbox bearing lives over the reference ride, with its full-throttle state at each torque, and the clutch torque."""
    out = ["## Gearbox bearings and clutch, by torque at full throttle", "", "Rating life over the reference ride of `tools/duty`, on the same method and shock factor. Only the ride's full-throttle state changes.", ""]
    rows = []
    for name, find in upper.items():
        b = builds[name]
        for label, pick in ((f"{CAP} N m limit", lambda rpm: capped(b, rpm)[0]), ("Upper estimate", lambda rpm: reaching(b, rpm, find(rpm))[0]), ("Raised inlet, as in `tools/duty`", lambda rpm: b.full(rpm, b.raised) | {"torque": b.e.cycle(rpm, 1.0, b.burn, b.centre, b.tables, b.raised)["torque"]})):
            runs, full = [], None
            for s in duty.STATES:
                rpm = duty.crank_speed(s, b.__dict__)
                if s.get("full"):
                    r = pick(rpm)
                    full = r["torque"]
                    runs.append(r if "oil" in r else b.result(r, rpm))
                else:
                    runs.append(b.hold(rpm, duty.road_power(s)))
            lives = [h for h, _ in duty.bearing_life(b, runs).values()]
            rows.append([name, label, f"{full:.1f}", f"{min(lives):,.0f}", f"{duty.set_life(lives):,.0f}"])
    out += duty.table(["Engine", "Torque used at full throttle", "Torque in the ride's full-throttle state, N m", "Shortest of the four, h", "All four as a set, h"], rows)
    ratio, most = duty.PRIMARY[1] / duty.PRIMARY[0], {n: max(f(rpm) for rpm in range(2000, int(builds[n].limit) + 1, 500)) for n, f in upper.items()}
    pull, need, _ = duty.hardest_pull(duty.FINAL_DRIVES["chosen"])
    out += [f"The upper estimate's highest torque puts {', '.join(f'{t * ratio:.0f} N m on the clutch ({n.lower()})' for n, t in most.items())}, against {CAP * ratio:.0f} N m at {CAP} N m. "
            f"The hardest pull in first gear does not change in the sport tuning: the tyre slips at {pull / 1e3:.1f} kN of chain pull, which needs only {need:.0f} N m at the crank.", ""]
    return out


def engine_builds():
    """The builds in tools/duty, by name, with the shared inputs, the gas tables and the raised inlet pressure ratio."""
    shared = {k: cy.value(v, k) for k, v in duty.CYL["shared"].items()}
    tables, lean = cy.gas_tables(shared["equivalence_ratio"]), cy.gas_tables(duty.get("part_load_mixture"))
    base = cy.Engine("original_rxv", duty.CYL, shared)
    raised = cy.match_power(base, *base.claim, shared["burn_family"][1], shared["burn_centre"], tables)
    return {s["name"]: duty.Build(s, shared, tables, lean, raised) for s in duty.BUILDS}, shared, tables, raised


def main():
    builds, shared, tables, raised = engine_builds()
    strong, margin = shared["single_cycle_peak"], bl.value(SPEC["shell_margin"], "shell_margin")
    train, g = custom_train()
    stand_in, _ = mod.train()
    main_area = g["main_d"] * g["main_bearing_width"]
    engines = [("Custom", builds["Custom"], train, g["pin_d"] * g["rod_bearing_width"], main_area, "custom"),
               ("Modified original", builds["Modified original"], stand_in, g["pin_d"] * bl.value(SPEC["modified_shell_width"], "modified_shell_width"), main_area, "modified")]
    out = ["# Load cases: results", "", "Written by `loadcases.py`; do not edit by hand. Every figure is calculated, from uncalibrated pressures and the inputs of the tools it reads. Nothing has been built or tested.", "",
           "## Full-throttle curve and bearing loads", "",
           f"At each speed the inlet pressure ratio is the raised set's {raised:g}, or the lower one that brings the torque down to {CAP} N m. Loads are the highest over the cycle. \"Strongest\" is a single cycle at {strong:g} times the average pressure.", ""]
    needs, upper, high = [], upper_torque(), {}
    for name, build, t, rod_area, m_area, key in engines:
        rows = curve(build, t, rod_area, m_area, bl.value(SPEC["speeds"][key], key), strong)
        out += [f"### {name}, {build.e.g['compression_ratio']:g}:1", ""]
        if key == "modified":
            out += ["The original's piston and rod masses are not held. The custom model's earlier masses stand in, with the best counterweight (assumed), so the main bearing loads are left out.", ""]
        head = ["rpm", "Inlet pressure ratio", "Torque, N m", "Power, hp", "Peak pressure, MPa", "Rod bearing, average, kN (MPa)", "Rod bearing, strongest, kN (MPa)"]
        head += ["Left main, kN", "Right main, kN", "Highest main, MPa"] if key == "custom" else []
        out += duty.table(head, [[f"{r['rpm']:,}", f"{r['ratio']:.3f}", f"{r['torque']:.1f}", f"{r['hp']:.0f}", f"{r['peak']:.1f}", f"{r['rod']:.1f} ({r['rod_mpa']:.0f})", f"{r['rod_strong']:.1f} ({r['rod_strong_mpa']:.0f})"]
                                 + ([f"{r['left']:.1f}", f"{r['right']:.1f}", f"{r['main_mpa']:.0f}"] if key == "custom" else []) for r in rows])
        high[name] = rows, curve(build, t, rod_area, m_area, [r["rpm"] for r in rows], strong, upper[name])
        top = max(rows, key=lambda r: r["rod_strong_mpa"])
        needs.append([name, f"{top['rpm']:,}", f"{top['rod_strong_mpa']:.0f}", " to ".join(f"{top['rod_strong_mpa'] * k:.0f}" for k in margin)])
    out += ["## Rod shell rating", "", f"The rating that leaves {margin[0] - 1:.0%} to {margin[1] - 1:.0%} over the strongest cycles.", ""]
    out += duty.table(["Engine", "Worst speed", "Strongest cycles, MPa", "Rating needed, MPa"], needs)
    out += upper_report(high, margin) + gearbox_report(builds, upper)
    out += ["## Force on the head", "", "Pressure acts out to the ring where the gasket seals. The gasket's opening as drawn is the smallest that ring can be; the real one comes from the gasket maker.", ""]
    bore = g["bore"]
    ring = bore + duty.drawn("head_gasket.part", r"circle\(d: bore \+ ([\d.]+)\)")[0]
    set_ = builds["Custom"].e.cycle(3000, 1.0, shared["burn_family"][1], shared["burn_centre"], tables, raised)["pmax"]
    now = capped(builds["Custom"], 3000)[0]["pmax"]
    top = max(high["Custom"][1], key=lambda r: r["peak"])
    out += duty.table(["Case, custom engine", "Pressure, MPa", "Force over the bore, kN", f"Force over the {ring:g} mm opening, kN"],
                      [[n, f"{p / 1e6:.1f}", *(f"{p * math.pi / 4 * (d / 1e3) ** 2 / 1e3:.0f}" for d in (bore, ring))] for n, p in
                       ((f"{CAP} N m, 3,000 rpm, average", now), (f"{CAP} N m, 3,000 rpm, strongest", now * strong), ("Raised set, 3,000 rpm, average", set_), ("Raised set, 3,000 rpm, strongest", set_ * strong),
                        (f"Upper torque estimate, {top['rpm']:,} rpm, average", top["peak"] * 1e6), (f"Upper torque estimate, {top['rpm']:,} rpm, strongest", top["peak"] * 1e6 * strong))])
    out += ["## Low-speed running", "", f"Speed swing over one cycle, highest to lowest, as a share of the mean, for the crank, rotor and gears alone ({train.inertia:.5f} kg m² in the custom engine, measured in the model). "
            "The clutch basket and the pull of the drive are left out. Above about 30% the figure only shows that the inertia is too small for the sum to hold.", ""]
    out += duty.table(["Custom engine, state", "rpm", "Peak pressure, MPa", "Speed swing"], low_speed(builds["Custom"], train))
    mass, one, both, rpm = heavier_piston()
    out += ["## Heavier pistons in the modified engine", "", f"Pistons {mod.get('piston', 'heavier') - 1:.0%} heavier add {mass:.0f} g to each cylinder. At {rpm:,} rpm, with the crank not rebalanced, one adds up to {one / 1e3:.1f} kN and the two together up to {both / 1e3:.1f} kN of unbalanced force.", ""]
    text = "\n".join(out).rstrip() + "\n"
    (HERE / "results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
