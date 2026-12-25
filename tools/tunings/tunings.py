#!/usr/bin/env python3
"""Two draft tunings of either engine, sport and adventure (issue #166): what each asks of the parts, and hours of motorway at 70 mph.

Run from the repository root:
    python3 tools/tunings/tunings.py     writes results.md beside this script
Needs what tools/cylinder needs. Every result is calculated from inputs whose status is given in the inputs files, most of
them assumed. The pressures are uncalibrated. Nothing has been built or tested.
"""
import copy
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools" / t) for t in ("loadcases", "duty", "modified", "cranktrain", "cylinder")]
import bearing_loads as bl  # noqa: E402
import cylinder as cy  # noqa: E402
import duty  # noqa: E402
import loadcases as lc  # noqa: E402
import modified as mod  # noqa: E402
import twist  # noqa: E402

SPEC = json.loads((HERE / "inputs.json").read_text())
ADV = {k: bl.value(v, k) for k, v in SPEC["adventure"].items()}
LIFE = bl.value(SPEC["life"], "life")
CHART = bl.value(SPEC["chart"], "chart")
LOWER = f"Adventure at {ADV['torque_cap_lower']:g} N m"
WALLS = "model/checks/results-1798137135-009c/case_strength.txt"
HEAT = {k: bl.value(duty.BUD["heat"][k], k) for k in ("case_area", "tank_area", "air_film", "oil_to_air")}
MOTORWAY = duty.STATES[0]
BEARINGS = {("main", 0): "input, left", ("main", 1): "input, clutch side", ("out", 0): "output, sprocket side", ("out", 1): "output, right"}
STROKE = bl.value(json.loads((ROOT / "tools/cranktrain/inputs.json").read_text())["geometry"]["stroke"], "stroke")


class Tuning:
    """One engine in one tuning: a duty.Build with its limiter, torque limit, sprockets, ride and road load."""

    def __init__(self, name, engine, build, train, rod_area):
        self.name, self.engine, self.train, self.rod_area = name, engine, train, rod_area
        self.build = copy.copy(build)
        self.road, self.states, self.cap = duty.ROAD, duty.STATES, lc.CAP
        self.life = LIFE["Sport" if name == "Sport" else "Adventure"]
        if name != "Sport":
            self.build.limit, self.build.sprockets = ADV["limiter"], ADV["sprockets"]
            self.cap = ADV["torque_cap"] if name == "Adventure" else ADV["torque_cap_lower"]
            self.road = duty.ROAD | {"mass": duty.ROAD["mass"] + ADV["luggage"], "drag_area": ADV["drag_area"]}
            self.states = [s | {"kmh": MOTORWAY["kmh"]} if "speed_from" in s else s for s in ADV["states"]]
        if abs(sum(s["share"] for s in self.states) - 1) > 1e-9:
            raise SystemExit(f"{name}: the shares of the ride do not add up to one")

    def at_most(self, rpm):
        """Full throttle within the torque limit."""
        return self.build.result(lc.capped(self.build, rpm, self.cap)[0], rpm)

    def run(self, state):
        rpm = duty.crank_speed(state, self.build.__dict__)
        return self.at_most(rpm) if state.get("full") else self.build.hold(rpm, duty.road_power(state, self.road))

    def ride(self):
        runs = [self.run(s) for s in self.states]
        mean = lambda key: sum(s["share"] * r[key] for s, r in zip(self.states, runs))  # noqa: E731
        speed = sum(s["share"] * s["kmh"] for s in self.states)
        fuel = mean("fuel") * 3600 / (cy.LHV / 1e3) / duty.get("fuel", "density", src=duty.BUD)     # litres an hour
        lives = {k: h for k, (h, _) in duty.bearing_life(self.build, runs, self.states).items()}
        return dict(runs=runs, speed=speed, rpm=mean("rpm"), oil=mean("oil"), coolant=mean("coolant"), litres=fuel / speed * 100,
                    lives=lives, set=duty.set_life(list(lives.values())))

    def bearings(self):
        """Loads over the full-throttle range, 2,000 rpm to the limiter."""
        speeds = [*range(2000, int(self.build.limit), 1000), int(self.build.limit)]
        rows = lc.curve(self.build, self.train, self.rod_area, 1.0, speeds, STRONG, self.cap)
        return max(rows, key=lambda r: r["rod_strong_mpa"]), max(r["hp"] for r in rows), max(r["left"] for r in rows)


def walls(tuning):
    """The bearing walls' lowest fatigue factors on the 42 N m curve up to a tuning's limiter, with the case as cold as the crank or 100 K warmer.

    A tuning with a lower torque limit has not been solved. Its factors are higher, and the text says so."""
    factors = []
    for side in ("left", "right"):
        _, found, rest = (ROOT / WALLS).read_text().partition(f"{side} bearing wall, mesh")
        lines = re.findall(r"^  case (\d+) K warmer, (\w+), (\d+) rpm: ([\d.]+) at", rest.partition("bearing wall, mesh")[0], re.M)
        solved = {(int(warmer), int(rpm)): float(factor) for warmer, curve, rpm, factor in lines if curve == f"{lc.CAP:g}Nm"}
        speeds = range(2000, int(tuning.build.limit) + 1, 1000)
        if not found or any((warmer, rpm) not in solved for warmer in (0, 100) for rpm in speeds):
            raise SystemExit(f"{WALLS} lacks the {side} wall's factors on the {lc.CAP:g} N m curve for every speed up to {tuning.build.limit:,.0f} rpm")
        factors.append(min(f for (_, rpm), f in solved.items() if rpm in speeds))
    if tuning.cap > lc.CAP:
        raise SystemExit(f"{tuning.name}: the bearing walls have not been solved above {lc.CAP:g} N m")
    return ("more than " if tuning.cap < lc.CAP else "") + "{:.2f} and {:.2f}".format(*factors)


def motorway(tuning, drive, kmh, title):
    """A steady speed in fifth, held for hours. Where the untuned engine cannot make the power, the raised inlet is used."""
    t = copy.copy(tuning)
    t.build = copy.copy(tuning.build)
    t.build.sprockets = drive
    s = MOTORWAY | {"kmh": kmh, "share": 1.0}
    rpm, watts = duty.crank_speed(s, t.build.__dict__), duty.road_power(s, t.road)
    boost = 1.0 if t.build.e.cycle(rpm, 1.0, t.build.burn, t.build.centre, t.build.lean)["power"] > 1.02 * watts else t.build.raised
    r, most = t.build.hold(rpm, watts, boost), t.at_most(rpm)
    v = kmh / 3.6
    lives, smooth = ({k: h for k, (h, _) in duty.bearing_life(t.build, [r], [s], shock).items()} for shock in (duty.BOX["shock"], 1.0))
    torque = t.train.loads(lc.history(t.build.e.cycle(r["rpm"], r["throttle"], t.build.burn, t.build.centre, t.build.lean, boost)), r["rpm"])
    shed = [h * (HEAT["case_area"] + HEAT["tank_area"]) * HEAT["oil_to_air"] / 1e3 for h in HEAT["air_film"]]
    return dict(title=title, r=r, share=r["rpm"] / t.build.limit, spare=(most["power"] - r["power"]) * 1e3 * t.road["efficiency"] / v / t.road["mass"], most=most["power"],
                rod=max(np.abs(x).max() for x in torque["rod"]) / t.rod_area, piston=2 * STROKE / 1e3 * r["rpm"] / 60, left=r["oil"] - shed[1], range=(r["oil"] - shed[2], r["oil"] - shed[0]),
                need=duty.conductance(r["coolant"]), litres=r["fuel"] * 3600 / (cy.LHV / 1e3) / duty.get("fuel", "density", src=duty.BUD) / kmh * 100,
                set=duty.set_life(list(lives.values())), worst=min(lives.values()), which=BEARINGS[min(lives, key=lives.get)],
                set_smooth=duty.set_life(list(smooth.values())), worst_smooth=min(smooth.values()), which_smooth=BEARINGS[min(smooth, key=smooth.get)], turns=r["rpm"] * 60 / kmh)


def main():
    global STRONG
    shared = {k: cy.value(v, k) for k, v in duty.CYL["shared"].items()}
    STRONG = shared["single_cycle_peak"]
    tables, lean = cy.gas_tables(shared["equivalence_ratio"]), cy.gas_tables(duty.get("part_load_mixture"))
    base = cy.Engine("original_rxv", duty.CYL, shared)
    raised = cy.match_power(base, *base.claim, shared["burn_family"][1], shared["burn_centre"], tables)
    specs = {s["name"]: s for s in duty.BUILDS}
    train, g = lc.custom_train()
    stand_in, _ = mod.train()
    engines = {"Modified original": (stand_in, g["pin_d"] * bl.value(lc.SPEC["modified_shell_width"], "modified_shell_width")), "Custom": (train, g["pin_d"] * g["rod_bearing_width"])}
    tunings = [Tuning(name, e, duty.Build(specs[e], shared, tables, lean, raised), *engines[e]) for e in engines for name in ("Sport", "Adventure", LOWER)]
    custom = {t.name: t for t in tunings if t.engine == "Custom"}
    label = [f"{t.engine}, {t.name[0].lower() + t.name[1:]}" for t in tunings]
    rides = [t.ride() for t in tunings]
    out = ["# Sport and adventure tunings: results", "", "Written by `tunings.py`; do not edit by hand. Every figure is calculated, from the uncalibrated cylinder model and inputs that are mostly assumed. "
           "The adventure tuning is a proposal that the owner has not confirmed. It is shown with its working torque limit and with a lower one. Nothing has been built or tested.", ""]
    out += ["## Settings", ""]
    out += duty.table(["", *label], [["Limiter, rpm", *(f"{t.build.limit:,.0f}" for t in tunings)], ["Torque limit, N m", *(f"{t.cap:g}" for t in tunings)],
                                     ["Final drive", *("/".join(map(str, t.build.sprockets)) for t in tunings)], ["Compression ratio", *(f"{t.build.e.g['compression_ratio']:g}" for t in tunings)],
                                     ["Motorcycle, rider and luggage, kg", *(f"{t.road['mass']:g}" for t in tunings)], ["Drag area, m²", *(f"{t.road['drag_area']:g}" for t in tunings)]])
    a, r = custom["Adventure"], rides[label.index("Custom, adventure")]
    out += ["## Adventure ride, custom engine", "", f"Average speed {r['speed']:.0f} km/h.", ""]
    out += duty.table(["State", "Share of time", "Speed, km/h", "Gear", "rpm", "Crank power, kW", "Heat to coolant, kW", "Heat to oil, kW"],
                      [[s["name"], f"{s['share']:.0%}", f"{s['kmh']:.0f}", s["gear"] or "none", f"{x['rpm']:,.0f}", f"{abs(x['power']):.1f}", f"{x['coolant']:.1f}", f"{x['oil']:.1f}"] for s, x in zip(a.states, r["runs"])])
    out += ["## What each tuning asks of the engine", "", "Over the whole ride of that tuning. The gearbox figures carry the shock factor of `tools/duty`.", ""]
    fuel_tank = bl.value(SPEC["tank"], "tank")
    out += duty.table(["", *label], [["Average speed, km/h", *(f"{r['speed']:.0f}" for r in rides)], ["Average rpm", *(f"{r['rpm']:,.0f}" for r in rides)],
                                     ["Crank turns for each km", *(f"{r['rpm'] * 60 / r['speed']:,.0f}" for r in rides)],
                                     ["Working life, h", *(f"{t.life:,}" for t in tunings)], ["The same, km", *(f"{t.life * r['speed']:,.0f}" for t, r in zip(tunings, rides))],
                                     ["Firings of each cylinder in that life, millions", *(f"{t.life * r['rpm'] * 30 / 1e6:.0f}" for t, r in zip(tunings, rides))],
                                     ["Gearbox bearings as a set, h", *(f"{r['set']:,.0f}" for r in rides)], ["Shortest of the four, h", *(f"{min(r['lives'].values()):,.0f}" for r in rides)],
                                     ["Mean heat to oil, kW", *(f"{r['oil']:.1f}" for r in rides)], ["Mean heat to coolant, kW", *(f"{r['coolant']:.1f}" for r in rides)],
                                     ["Fuel, l/100 km", *(f"{r['litres']:.1f}" for r in rides)], [f"Distance on {fuel_tank:g} litres, km", *(f"{fuel_tank / r['litres'] * 100:.0f}" for r in rides)]])
    pulls = [duty.hardest_pull(t.build.sprockets, t.build.planes, mass=t.road["mass"], most=t.cap) for t in tunings]
    grips = [duty.hardest_pull(t.build.sprockets, t.build.planes, mass=t.road["mass"]) for t in tunings]
    loads = [t.bearings() for t in tunings]
    wall = {t.name: walls(t) for t in custom.values()}
    twisted = {n: max(twist.response(*twist.model()[:2], twist.LEVELS[-1], rpm, twist.T["damping"][1])[0] for rpm in range(2000, int(t.build.limit) + 1, 50)) for n, t in custom.items()}
    only = lambda t, text: text if t.engine == "Custom" else "not worked out"  # noqa: E731
    out += ["## Highest loads in each tuning", "", f"Full throttle from 2,000 rpm to the limiter, unless the row says otherwise. The bearing walls' factors are the lowest of the present case halves on the {lc.CAP:g} N m curve, from `{WALLS}`.", ""]
    out += duty.table(["", *label], [["Highest power, hp", *(f"{p:.0f}" for _, p, _ in loads)], ["Rod bearing, strongest cycles, MPa", *(f"{w['rod_strong_mpa']:.0f}" for w, *_ in loads)],
                                     ["Rod shell rating with 10 to 15% in hand, MPa", *(" to ".join(f"{w['rod_strong_mpa'] * k:.0f}" for k in bl.value(lc.SPEC["shell_margin"], "shell_margin")) for w, *_ in loads)],
                                     ["Main bearing, highest, kN", *(only(t, f"{m:.1f}") for t, (*_, m) in zip(tunings, loads))],
                                     ["Bearing wall fatigue factor, left and right", *(only(t, wall[t.name]) for t in tunings)],
                                     ["Inertia load at the limiter, against sport", *(f"{(t.build.limit / s.build.limit) ** 2:.0%}" for t in tunings for s in tunings if s.engine == t.engine and s.name == "Sport")],
                                     ["Rotor to crank torque, 2% damping, raised inlet, N m", *(only(t, f"{twisted[t.name]:.0f}") for t in tunings)],
                                     ["Chain pull, hardest in first gear, kN", *(f"{p / 1e3:.1f}" for p, *_ in pulls)], ["Crank torque for it, N m", *(f"{q:.0f}" for _, q, _ in pulls)],
                                     ["The same if only the tyre limited it, kN", *(f"{p / 1e3:.1f} at {q:.0f} N m" for p, q, _ in grips)],
                                     ["Output bearing beside the sprocket, kN", *(f"{b['Output shaft, sprocket side'] / 1e3:.1f}" for *_, b in pulls)]])
    slow = []
    for t in custom.values():
        for s in t.states:
            if not s.get("full") and s["gear"] <= 2:
                x = t.run(s)
                h = lc.history(t.build.e.cycle(x["rpm"], x["throttle"], t.build.burn, t.build.centre, t.build.lean))
                slow.append([t.name, s["name"], f"{x['rpm']:,.0f}", f"{lc.swing(t.train, h, x['rpm']):.0%}"])
    out += ["## Speed swing at low speed, custom engine", "", "As in `tools/loadcases`: crank, rotor and gears alone, without the clutch basket.", ""]
    out += duty.table(["Tuning", "State", "rpm", "Swing within one cycle"], slow)

    kmh, faster = MOTORWAY["kmh"], bl.value(SPEC["faster"], "faster")
    adventure = [t for t in tunings if t.name == "Adventure"]
    runs = [(t.engine, motorway(t, d, v, f"{d[0]}/{d[1]}, {v:.0f} km/h")) for t in adventure for d in bl.value(SPEC["motorway_drives"], "drives") for v in (kmh,)]
    chosen = next(m for e, m in runs if e == "Custom" and m["title"].startswith("/".join(map(str, a.build.sprockets))))
    cooler = [x * 1e3 / HEAT["oil_to_air"] for x in (chosen["range"][0], chosen["left"], chosen["range"][1])]
    runs += [(t.engine, motorway(t, t.build.sprockets, faster, f"{t.build.sprockets[0]}/{t.build.sprockets[1]}, {faster:.0f} km/h")) for t in adventure]
    out += ["## Motorway held for hours, adventure tuning", "", f"With luggage, in fifth gear. The spare acceleration is full throttle within the {ADV['torque_cap']:g} N m limit. The oil's heat is what is left after the cases, covers and tank have shed their share, by the film figures of `tools/budgets`.", ""]
    out += duty.table(["Engine", "Final drive and speed", "rpm", "Share of limiter", "Power needed, kW", "Spare acceleration, m/s²", "Mean piston speed, m/s", "Rod bearing, MPa", "Heat to coolant, kW", "Radiators needed, W/K",
                       "Heat to oil, kW", "Left for an oil cooler, kW (range)", "Fuel, l/100 km"],
                      [[e, m["title"], f"{m['r']['rpm']:,.0f}", f"{m['share']:.0%}", f"{m['r']['power']:.1f}", f"{m['spare']:.1f}", f"{m['piston']:.1f}", f"{m['rod']:.0f}", f"{m['r']['coolant']:.1f}", f"{m['need']:.0f}", f"{m['r']['oil']:.1f}",
                        f"{m['left']:.1f} ({m['range'][0]:.1f} to {m['range'][1]:.1f})", f"{m['litres']:.1f}"] for e, m in runs])
    shock = duty.BOX["shock"]
    out += [f"An oil cooler would have to pass {', '.join(f'{x:.0f}' for x in cooler)} W/K at {kmh:.0f} km/h on {'/'.join(map(str, a.build.sprockets))}, for the low, middle and high share left over in the custom engine, with the oil {HEAT['oil_to_air']:g} K hotter than the air.", "",
            f"Life if the motorcycle did nothing else. The gearbox figures are ISO 281 rating lives. `tools/duty` raises every load by {shock:g} for shock, which is harsh for steady running, so the life without it is given beside it. Life falls as the third power of the load in a ball bearing and as the 10/3 power in a roller bearing.", ""]
    # Aprilia's road intervals as crank turns, at the fewest turns a km the original can make: fifth gear on the standard sprockets
    standard = duty.crank_speed(MOTORWAY, {"sprockets": duty.FINAL_DRIVES["standard"]}) * 60 / kmh
    out += duty.table(["Engine", "Final drive and speed", "Crank turns for each km", "Gearbox bearings as a set, h, with and without shock", "Shortest of the four, h, the same way", f"km for the crank turns of Aprilia's {CHART['oil']:,} km oil interval", f"km for the crank turns of its {CHART['pistons']:,} km piston interval"],
                      [[e, m["title"], f"{m['turns']:,.0f}", f"{m['set']:,.0f} and {m['set_smooth']:,.0f}", f"{m['worst']:,.0f} and {m['worst_smooth']:,.0f} ({' and '.join(dict.fromkeys((m['which'], m['which_smooth'])))})", f"{CHART['oil'] * standard / m['turns']:,.0f}", f"{CHART['pistons'] * standard / m['turns']:,.0f}"] for e, m in runs])
    out += [f"Aprilia's intervals are taken as the crank turns of the same distance in fifth gear on the standard sprockets, {standard:,.0f} a km. Lower gears make more turns, so this is the least the chart can stand for.", ""]
    out += duty.table(["Whole adventure ride", "Crank turns for each km", f"km for the crank turns of the {CHART['oil']:,} km oil interval", f"km for the crank turns of the {CHART['pistons']:,} km piston interval"],
                      [[t.engine, f"{r['rpm'] * 60 / r['speed']:,.0f}", *(f"{CHART[k] * standard / (r['rpm'] * 60 / r['speed']):,.0f}" for k in ("oil", "pistons"))] for t, r in zip(tunings, rides) if t.name == "Adventure"])
    litres_now, litres_new = duty.get("oil", "change_now", src=duty.MOD), duty.get("oil", "change_now", src=duty.MOD) + duty.get("oil", "extra", src=duty.MOD)
    by_turns = CHART["oil"] * standard / (r["rpm"] * 60 / r["speed"]) / litres_now
    goal = duty.get("oil", "half_way", src=duty.MOD)
    out += [f"With {litres_new:g} litres of oil in place of {litres_now:g}, and the interval taken in proportion to the oil, the adventure ride gives {by_turns * litres_new:,.0f} km, or {by_turns * litres_new / 2:,.0f} km if halved for dust, wet or off-road use as Aprilia asks. "
            f"{goal:,} km would need {goal / by_turns:.1f} litres, or {2 * goal / by_turns:.1f} if halved.", ""]

    lower = copy.copy(a)
    lower.build = copy.copy(a.build)
    cyl = copy.deepcopy(duty.CYL)
    cyl["engines"]["custom"]["compression_ratio"]["value"] = bl.value(SPEC["ratio_trial"], "ratio_trial")
    lower.build.e = cy.Engine("custom", cyl, shared)
    out += ["## Lower compression in the custom engine", "", f"Adventure tuning, at the same {ADV['torque_cap']:g} N m.", ""]
    rows = []
    for t in (a, lower):
        m = motorway(t, t.build.sprockets, kmh, "")
        w = t.bearings()[0]
        rows.append([f"{t.build.e.g['compression_ratio']:g}:1", f"{t.at_most(3000)['peak']:.1f}", f"{w['rod_strong_mpa']:.0f}", f"{m['litres']:.2f}", f"{m['r']['coolant']:.1f}"])
    out += duty.table(["Compression ratio", "Peak pressure at 3,000 rpm, full throttle, MPa", "Rod bearing, strongest cycles, MPa", "Fuel on the motorway, l/100 km", "Heat to coolant there, kW"], rows)
    speed = (a.build.limit / custom["Sport"].build.limit) ** 2
    out += ["## Valve springs in the custom engine", "", f"The force a spring needs follows speed squared, so a spring made for {a.build.limit:,.0f} rpm needs {speed:.0%} of the force. Contact stress on the cam follows the square root of force: {math.sqrt(speed):.0%}.", ""]
    (HERE / "results.md").write_text("\n".join(out).rstrip() + "\n")
    print("written", (HERE / "results.md").relative_to(ROOT))


if __name__ == "__main__":
    main()
