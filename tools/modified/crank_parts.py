#!/usr/bin/env python3
"""Loads on the modified original engine's piston, pin, rod, rod screws and rod shells, beside the original's (issue #178).

Hand formulas on the pressures of tools/loadcases and the masses of the parts drawn in model/original. crank_parts_fem.py takes
its loads from here and works out the stress in the piston and the rod.

Run from the repository root:
    python3 tools/modified/crank_parts.py     writes crank_parts.md beside this script
Needs what tools/cylinder needs. Every result is calculated from inputs whose status is in crank-parts-inputs.json, most of
them assumed, and from uncalibrated pressures. Nothing has been built or tested.
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), *(str(ROOT / "tools" / t) for t in ("loadcases", "rodfilm", "budgets"))]
import loadcases as lc  # noqa: E402
import original  # noqa: E402

bl, mod = lc.bl, lc.mod
SPEC = json.loads((HERE / "crank-parts-inputs.json").read_text())
get = lambda group, name: bl.value(SPEC[group][name], f"{group}.{name}")  # noqa: E731
TARGET = bl.value(SPEC["target"], "target")
D = original.D
PIN_BORE = float(original.drawn("gudgeon_pin", r"circle\(d: ([\d.]+)\)\s*\}"))
PIN_LENGTH = float(original.drawn("gudgeon_pin", r"extrude\(plan, ([\d.]+)\)"))
BOSS = float(original.drawn("piston", r"sketch boss_plan on yz\(([\d.]+)\)"))        # inner face of the pin boss from the middle
GROOVE = D["bore"] / 2 - 0.03 - float(re.search(r"top = rect\(([\d.]+), .*?center: \[([\d.]+)", D["ring_grooves"])[2]) + float(re.search(r"top = rect\(([\d.]+)", D["ring_grooves"])[1]) / 2
GRIP = -float(original.drawn("rod", r"let seat_z = (-?[\d.]+)"))
HEAVIER = mod.get("piston", "heavier")
NEW, NOW = mod.get("speed", "limiter_new"), mod.get("speed", "limiter_now")
OVER = mod.get("speed", "overspeed")
ENGINES = {"Original, 13:1": ("Original", "unmodified", 1.0), "Modified, 12:1": ("Modified original", "modified", 1.0),
           f"Modified, piston {HEAVIER - 1:.0%} heavier": ("Modified original", "modified", HEAVIER)}


def group_mass(variant, heavier=1.0):
    """Piston, pin and rings, g."""
    return (get("masses", "piston")[variant] + get("masses", "pin") + get("masses", "rings")) * heavier


def train(variant, heavier=1.0):
    """The crank mechanism with the parts drawn in model/original."""
    spec = json.loads((ROOT / "tools/cranktrain/inputs.json").read_text())
    g = {k: bl.value(v, k) for k, v in spec["geometry"].items()} | {"bore": D["bore"], "stroke": D["stroke"], "rod": D["rod_len"], "pin_d": D["pin_d"]}
    m = bl.original_masses(spec) | {"piston_group": group_mass(variant, heavier), "rod_parts": get("masses", "rod_parts")}
    return bl.Train(g, m)


def pin_force(t, pressure, rpm):
    """Force of the gas and the piston's own mass on the pin, N, down the bore, each degree after firing. The pin's mass is included."""
    c = t.cyl[0]
    gas = (pressure[(t.x - c["fired"]) % lc.N] - bl.AMBIENT) * t.area
    return gas + t.mp * c["a_piston"] * (rpm * math.pi / 30) ** 2


def curves(builds, name, speeds):
    """Pressure history at each speed on the 42 N m curve and on the upper torque estimate, which exists for the modified engine only."""
    upper, b = lc.upper_torque()["Modified original"], builds[name]
    return {(label, rpm): lc.history(run(rpm)[0]) for rpm in speeds for label, run in
            (("42 N m", lambda n: lc.capped(b, n)), ("upper", lambda n: lc.reaching(b, n, upper(n))))}


def at(pairs, celsius):
    return float(np.interp(celsius, *zip(*pairs)))


def goodman(low, high, fatigue, mean_limit):
    return 1 / ((high - low) / 2 / fatigue + max((high + low) / 2, 0) / mean_limit)


def pin_factor(push, pull):
    """Bending of the pin at its middle: the rod's load spread over the small end, the bosses' load over the first third or half of their length."""
    d, b, inner = D["gudgeon_d"], PIN_BORE, BOSS
    length, section = PIN_LENGTH / 2 - inner, math.pi / 32 * (d ** 4 - b ** 4) / d
    stress = [push / 2 * (inner + length * s - D["rod_w"] / 4) / section for s in (1 / 3, 1 / 2)]
    return stress, [goodman(-pull / push * s, s, get("pin", "fatigue"), get("pin", "tensile")) for s in stress]


def land(peak):
    """The metal between the two ring grooves, as a ledge that the gas over the top ring bends down. Returns its height, stress and factors."""
    (_, top, h1), (_, oil, h2) = D["ring_list"]
    high, deep = top - h1 / 2 - oil - h2 / 2, GROOVE
    stress = 3 * peak * (deep / high) ** 2 * get("piston", "groove_notch")
    hot = np.interp((top + oil) / 2, (D["gudgeon_d"] / 2, D["comp_h"]), (get("piston", "zone_boss"), get("piston", "zone_crown")))
    factor = lambda k: 1 / (stress * k / 2 / at(get("piston", "fatigue"), hot) + stress * k / 2 / at(get("piston", "yield_aged"), hot))  # noqa: E731
    return high, hot, stress, factor(1.0), high * math.sqrt(TARGET / factor(1.0))


def screws(t, rpm):
    """Pull that tries to open the rod's joint at top dead centre with no gas load, N, and the screw's factors."""
    half = next(p for p in get("masses", "rod_parts") if p[0] == "rod")
    w2, crank, ratio = (rpm * math.pi / 30) ** 2, D["stroke"] / 2e3, D["stroke"] / 2 / D["rod_len"]
    pull = w2 * crank * (t.mp * (1 + ratio) + half[1] / 1e3 * (1 + ratio * half[2] / D["rod_len"]))
    core = math.pi / 4 * (D["rod_bolt_d"] - 0.9382) ** 2                    # thread pitch 1 mm
    preload = get("screw", "tightened") * get("screw", "yield") * core
    each = pull / 2 * get("screw", "pry")
    share = get("screw", "share")
    return pull, preload, (preload - get("screw", "crush")) / ((1 - share) * each), get("screw", "swing") / (share * each / 2 / core)


def snug():
    """What the documented tightening does: pull from the torque alone, and the pull that the turn would add to a screw that never yielded, kN."""
    d = D["rod_bolt_d"]
    first = [get("screw", "torque") / (f * d / 1e3) / 1e3 for f in get("screw", "friction")]
    shank, core = math.pi / 4 * d ** 2, math.pi / 4 * (d - 0.9382) ** 2
    give = (GRIP / shank + 5 / core) / 205000               # a steel screw; about 5 mm of the thread stretches too
    clamp = GRIP / (205000 * D["rod_w"] * 10)               # the ear squeezed: about 10 mm wide
    return first, [turn / 360 / (give + clamp) / 1e3 for turn in get("screw", "turn")], get("screw", "yield") * core / 1e3


def film_rows(histories, trains, strong):
    import budgets
    import rodfilm
    rodfilm.budgets, rodfilm.HEAT_CAPACITY, rodfilm.HOLE = budgets, budgets.get("heat", "oil_heat") * 1000, budgets.get("oil", "pin_lead")
    rodfilm.CRUISE = lc.duty.crank_speed(lc.duty.STATES[0], {"sprockets": lc.duty.FINAL_DRIVES["standard"]})
    clearance = bl.value(rodfilm.SPEC["modified_clearance"], "modified_clearance")[1]
    rows = []
    for name, rpm in ((n, r) for n, (b, *_) in ENGINES.items() for r in (2000, NOW if b == "Original" else NEW)):
        rod = rodfilm.Rod(trains[name], {"pin_d": D["pin_d"]}, D["rod_shell_w"], clearance)
        p = histories[ENGINES[name][0]]["42 N m", rpm]
        a, b = (rod.solve(q, rpm, rodfilm.OIL["supply"][0]) for q in (p, lc.strongest(p, strong)))
        rows.append([name, f"{rpm:,}", f"{a['load']:.0f}", f"{b['load']:.0f}", f"{a['least']:.2f}", f"{b['least']:.2f}"])
    return rows


def main():
    builds, shared, *_ = lc.engine_builds()
    strong = shared["single_cycle_peak"]
    speeds = {"Original": [2000, 3000, 5000, 7000, 9000, NOW], "Modified original": [2000, 3000, 5000, 7000, 9000, NEW]}
    histories = {b: curves(builds, b, s) for b, s in speeds.items()}
    trains = {n: train(v, k) for n, (_, v, k) in ENGINES.items()}
    out = ["# Piston, pin, rod, rod screws and rod shells of the modified engine: hand sums", "",
           "Written by `crank_parts.py`; do not edit by hand. Every figure is calculated, from uncalibrated pressures and mostly assumed inputs (`crank-parts-inputs.json`). The shapes and masses are those drawn in `model/original`, most of them assumed. Nothing has been built or tested.", "",
           f"The target for a fatigue factor is {TARGET:g} (assumed). The original engine is worked out the same way, as a yardstick.", ""]

    out += ["## Loads", "", f"Piston, pin and rings: {group_mass('unmodified'):.0f} g in the original, {group_mass('modified'):.0f} g in the modified engine and {group_mass('modified', HEAVIER):.0f} g if {HEAVIER - 1:.0%} heavier, the most that D-15 allows. "
            f"The rod with cap, shells and screws is {trains['Modified, 12:1'].mr * 1e3:.0f} g. `tools/loadcases` uses heavier stand-ins, {mod.train()[1]['piston_group']:.0f} g and {mod.train()[0].mr * 1e3:.0f} g.", "",
            "Greatest force on the pin at full throttle, average cycle. \"Upper\" is the upper torque estimate of `tools/airflow`, made for the modified engine and used here for both.", ""]
    rows, worst = [], {}
    for name, (b, *_rest) in ENGINES.items():
        t = trains[name]
        for rpm in speeds[b]:
            f = [pin_force(t, histories[b][c, rpm], rpm) for c in ("42 N m", "upper")]
            peak = [histories[b][c, rpm].max() / 1e6 for c in ("42 N m", "upper")]
            big = [max(np.abs(x).max() for x in t.loads(histories[b][c, rpm], rpm)["rod"]) / (D["pin_d"] * D["rod_shell_w"]) for c in ("42 N m", "upper")]
            hard = max(max(np.abs(x).max() for x in t.loads(lc.strongest(histories[b][c, rpm], strong), rpm)["rod"]) for c in ("42 N m", "upper")) / (D["pin_d"] * D["rod_shell_w"])
            hard_push = max(pin_force(t, lc.strongest(histories[b][c, rpm], strong), rpm).max() for c in ("42 N m", "upper"))   # only the gas load is stronger, not the piston's inertia
            pull = -min(x.min() for x in f)
            w = worst.setdefault(name, dict(push=0, hard_push=0, pull=0, peak=0, shell=0, at=0))
            if hard > w["shell"]:
                w |= dict(shell=hard, at=rpm)
            w |= dict(push=max(w["push"], *(x.max() for x in f)), hard_push=max(w["hard_push"], hard_push), pull=max(w["pull"], pull), peak=max(w["peak"], *peak))
            rows.append([name, f"{rpm:,}", f"{peak[0]:.1f}", f"{peak[1]:.1f}", f"{f[0].max() / 1e3:.1f}", f"{f[1].max() / 1e3:.1f}", f"{pull / 1e3:.1f}", f"{big[0]:.0f}", f"{big[1]:.0f}", f"{hard:.0f}"])
    out += mod.table(["Engine", "rpm", "Peak pressure, MPa", "The same, upper", "Push on the pin, kN", "The same, upper", "Pull on the pin, kN", "Rod shells, MPa", "The same, upper", "Rod shells, strongest cycles, either curve, MPa"], rows)

    out += ["## Piston pin", "", f"A pin of {D['gudgeon_d']:g} mm with a {PIN_BORE:g} mm bore, {PIN_LENGTH:g} mm long, bent between the rod and the bosses. The higher stress is for bosses that press along half their length, the lower for a third.", ""]
    rows = []
    for name, w in worst.items():
        for label, push in (("average", w["push"]), ("strongest", w["hard_push"])):
            s, f = pin_factor(push, w["pull"])
            rows.append([name, label, f"{push / 1e3:.1f}", f"{push / 2 / D['gudgeon_d'] / (PIN_LENGTH / 2 - BOSS):.0f}", f"{push / D['gudgeon_d'] / D['rod_w']:.0f}", f"{s[0]:.0f} to {s[1]:.0f}", f"{f[1]:.2f} to {f[0]:.2f}"])
    out += mod.table(["Engine", "Cycle", "Push, kN", "Pressure on the bosses, MPa", "Pressure in the rod's small end, MPa", "Bending, MPa", "Fatigue factor"], rows)

    high, hot, *_ = land(1)
    out += ["## Land between the ring grooves", "", f"The original has one compression ring over one oil ring (documented). The gas over the top ring bends the {high:.1f} mm of metal below its groove (assumed, as drawn). The metal there is taken to be at {hot:.0f} °C (assumed), with the strength that is left after long heating. The full pressure is taken above the land and none below, which overstates the load.", ""]
    rows = []
    for name, w in worst.items():
        if "heavier" in name:
            continue
        for label, k in (("average", 1), ("strongest", strong)):
            _, _, s, f, need = land(w["peak"] * k)
            rows.append([name, label, f"{w['peak'] * k:.1f}", f"{s:.0f}", f"{f:.2f}", f"{need:.1f}"])
    out += mod.table(["Engine", "Cycle", "Peak pressure, MPa", "Stress at the groove's root, MPa", "Fatigue factor", f"Height for a factor of {TARGET:g}, mm"], rows)

    out += ["## Rod screws", ""]
    first, turn, limit = snug()
    out += [f"The documented tightening is {get('screw', 'torque'):g} N m and then {get('screw', 'turn')[0]} to {get('screw', 'turn')[1]}°. The torque alone gives a pull of about {first[1]:.0f} to {first[0]:.0f} kN. The turn would add about {turn[0]:.0f} kN if the screw stayed elastic, but a class 12.9 screw yields at about {limit:.0f} kN. "
            "The tightening should therefore stretch the screw past its yield point, so its strength sets the clamp and a used screw should not be used again (inferred from this sum).", ""]
    rows = []
    for name, (b, *_rest) in ENGINES.items():
        top = NOW if b == "Original" else NEW
        for rpm in (top, round(top * OVER)):
            pull, preload, opens, fatigue = screws(trains[name], rpm)
            rows.append([name, f"{rpm:,}", f"{pull / 1e3:.1f}", f"{preload / 1e3:.0f}", f"{opens:.1f}", f"{fatigue:.1f}"])
    out += mod.table(["Engine", "rpm", "Pull on the joint, kN", "Clamp of each screw, kN", "Factor against the joint opening", "Fatigue factor of the screw"], rows)

    margin = bl.value(lc.SPEC["shell_margin"], "shell_margin")
    out += ["## Rod shells", "", f"The bearing is {D['pin_d']:g} mm across and {D['rod_shell_w']:g} mm wide (documented). The rating is the one that leaves {margin[0] - 1:.0%} to {margin[1] - 1:.0%} over the strongest cycles, on whichever of the two torque curves is worse. The masses are those of the drawn parts, which are lighter than the stand-ins of `tools/loadcases`.", ""]
    out += mod.table(["Engine", "Worst speed", "Strongest cycles, MPa", "Rating needed, MPa"], [[n, f"{w['at']:,}", f"{w['shell']:.0f}", " to ".join(f"{w['shell'] * k:.0f}" for k in margin)] for n, w in worst.items()])
    out += ["Least oil film on the 42 N m curve, by the method of `tools/rodfilm`, with oil arriving at 120 °C and the middle of Aprilia's clearance range. The film wanted is 1.5 µm.", ""]
    out += mod.table(["Engine", "rpm", "Highest load, average cycle, MPa", "Strongest cycles, MPa", "Least film, average cycle, µm", "Strongest cycles, µm"], film_rows(histories, trains, strong))
    (HERE / "crank_parts.md").write_text("\n".join(out).rstrip() + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
