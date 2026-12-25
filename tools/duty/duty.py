#!/usr/bin/env python3
"""Reference ride for the design basis (issue #8): engine speed, load, heat and gearbox bearing life.

A ride is split into a few steady states. For each one the road load gives the crank power, tools/cylinder finds the
throttle that makes it, and the heat to coolant and oil follows. The same states load the gearbox shafts. Both engine
options carry over the gearbox, but the gears stand in a different order along the shafts drawn in the custom engine.

Run from the repository root:
    python3 tools/duty/duty.py          writes results.md beside this script
Needs what tools/cylinder needs. Every result is calculated from inputs with the status given in inputs.json, most of them
assumed. Nothing has been built or tested.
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
sys.path.insert(0, str(ROOT / "tools/cylinder"))
import cylinder as cy  # noqa: E402
sys.path.insert(0, str(ROOT / "tools/interface"))
from check_interface import REFERENCE, agreed  # noqa: E402
sys.path.insert(0, str(ROOT / "tools/modified"))
import original  # noqa: E402

SPEC = json.loads((HERE / "inputs.json").read_text())
CYL = json.loads((ROOT / "tools/cylinder/inputs.json").read_text())
MOD = json.loads((ROOT / "tools/modified/inputs.json").read_text())
BUD = json.loads((ROOT / "tools/budgets/inputs.json").read_text())
REFERENCE_DATA = (ROOT / REFERENCE).read_text(encoding="utf-8")
G = 9.81


def get(*path, src=SPEC):
    """A figure with its evidence status, or stop."""
    entry = src
    for key in path:
        entry = entry.get(key) if isinstance(entry, dict) else None
    return cy.value(entry, ".".join(path))


def drawn(part, pattern):
    """Numbers as drawn, read from the model source so that they are defined once."""
    found = re.search(pattern, (ROOT / "model/source" / f"{part}.txt").read_text())
    if not found:
        raise SystemExit(f"model/source/{part}.txt no longer holds {pattern}")
    return [float(x) for x in found.groups()]


def scanned(feature):
    """A position along the end of the output shaft, mm from the centre plane, from the reference data's table."""
    found = re.findall(rf"^\| {feature} \| ([\d.]+) \| measured", REFERENCE_DATA, re.M)
    if len(found) != 1:
        raise SystemExit(f"{REFERENCE}: expected one measured row {feature!r}, found {len(found)}")
    return float(found[0])


def shaft_planes():
    """Middle planes along the gearbox shafts, mm from the centre plane, left positive. The bearings are drawn about their frames."""
    box, num = "gearbox.asm", r"(-?[\d.]+)"
    at = lambda name: drawn(box, rf"frame {name} = place\(origin: \[{num},")[0]  # noqa: E731
    start, = drawn("clutch_basket.part", rf"sketch gear_plan on yz\({num}\)")
    width, = drawn("clutch_basket.part", rf"primary_gear = extrude\(gear_plan, {num}\)")
    thick, = drawn("output_sprocket.part", rf"sprocket = extrude\(plan, {num}\)")
    return dict(gears=[drawn(box, rf"joint output_gear_{i}_turn = .*offset_a: place\(origin: \[0, 0, {num}(?: \+ \w+)?\]")[0] for i in range(1, 6)],
                main=(at("left_main_bearing"), at("right_main_bearing")), out=(at("left_out_bearing"), at("right_out_bearing")),
                sprocket=scanned("Collar, outer face") + thick / 2, primary=start + width / 2)


ROAD = {k: get("road", k) for k in SPEC["road"]} | {"mass": get("bike", "mass", src=BUD)}
HEAT = dict(zip(("piston_to_oil", "exhaust_port", "friction_to_oil"), get("heat", "split", src=BUD)))
COOL = {k: get("coolant", k) for k in SPEC["coolant"]} | {"rise": get("heat", "coolant_rise", src=BUD)}
BOX = {k: get("gearbox", k) for k in SPEC["gearbox"]} | {"chain_pitch": get("bike", "pitch", src=BUD)}
PLANES = shaft_planes()
POSITIONS = {"custom": PLANES, "original": original.shaft_planes()}
SHAFT_END, *OUTPUT, _ = agreed(REFERENCE_DATA)["output"]   # across, then aft and up from the swingarm pivot
CRANK = [-drawn("case_left.part", rf"param {k}: length = ([\d.]+)")[0] for k in ("pivot_y", "pivot_z")]
MAIN_FROM_CRANK = np.subtract(BOX["mainshaft"], CRANK)
OUTPUT_FROM_MAIN = np.subtract(OUTPUT, BOX["mainshaft"])
TEETH = [get("gearing", "first", src=MOD), *BOX["teeth_second_to_fourth"], get("gearing", "fifth", src=MOD)]
FINAL_DRIVES = {"standard": get("gearing", "pairs", src=MOD)[0], "chosen": get("gearing", "chosen", src=MOD)}
STATES = [s | {"kmh": get("gearing", s["speed_from"], src=MOD) * 1.609344} if "speed_from" in s else s for s in get("states")]   # mph to km/h
BUILDS = [b | {"sprockets": FINAL_DRIVES[b["sprockets_from"]]} for b in get("builds")]
IDLE = get(*(SPEC["idle_rpm"][k] for k in ("group", "key")), src=MOD)
TYRE = get("gearing", "circumference", src=MOD)
PRIMARY = get("gearing", "primary", src=MOD)


def crank_speed(state, build):
    if not state["gear"]:
        return IDLE
    a, b = TEETH[state["gear"] - 1]
    front, rear = build["sprockets"]
    return state["kmh"] / 0.06 / TYRE * rear / front * b / a * PRIMARY[1] / PRIMARY[0]


def road_power(state, road=ROAD):
    """Crank power in W that holds the state's speed."""
    v = state["kmh"] / 3.6
    force = 0.5 * road["air_density"] * road["drag_area"] * v * v + road["mass"] * G * (state.get("rolling", 0) + state.get("climb", 0))
    return force * v / road["efficiency"]


class Build:
    def __init__(self, spec, shared, tables, lean, raised):
        self.__dict__.update(spec)
        self.tables, self.lean, self.raised = tables, lean, raised
        self.planes = POSITIONS[self.positions]
        self.burn, self.centre = shared["burn_family"][1], shared["burn_centre"]
        cyl = copy.deepcopy(CYL)
        if "ratio_from" in spec:
            cyl["engines"][self.engine]["compression_ratio"]["value"] = get("piston", spec["ratio_from"], src=MOD)
        self.e = cy.Engine(self.engine, cyl, shared)
        name = spec["limit_from"]
        if name == "model":
            self.limit, = drawn("crank.part", r"param rev_limit: \w+ = ([\d.]+)")
        else:
            self.limit = get("speed", name, src=MOD) if name in MOD["speed"] else \
                cy.value(json.loads((ROOT / "tools/cam/inputs.json").read_text())["speed_standard_limiter_rpm"], name)

    def full(self, rpm, boost=1.0):
        return self.result(self.e.cycle(rpm, 1.0, self.burn, self.centre, self.tables, boost), rpm)

    def hold(self, rpm, watts, boost=1.0):
        """The throttle at which the engine makes this power, by bisection on the open area."""
        lo, hi = 1e-4, 1.0
        for _ in range(40):
            mid = math.sqrt(lo * hi)
            r = self.e.cycle(rpm, mid, self.burn, self.centre, self.lean, boost)
            if abs(r["power"] - watts) < 5:
                break
            lo, hi = (mid, hi) if r["power"] < watts else (lo, mid)
        else:
            raise SystemExit(f"{self.name}: no throttle gives {watts:.0f} W at {rpm:.0f} rpm")
        return self.result(r, rpm) | dict(throttle=mid)

    def result(self, r, rpm):
        """Heat in kW. The split is that of issue #13."""
        per = rpm / 120 / 1000 * 2                                   # two cylinders; J a cycle to kW
        fuel, wall, friction = r["fuel"] * per, r["heat"] * per, r["fmep"] * self.e.vd * per
        power = r["power"] / 1000 
        exhaust = fuel - power - wall - friction
        oil = HEAT["piston_to_oil"] * wall + HEAT["friction_to_oil"] * friction
        coolant = (1 - HEAT["piston_to_oil"]) * wall + HEAT["exhaust_port"] * exhaust + (1 - HEAT["friction_to_oil"]) * friction
        return dict(rpm=rpm, power=power, fuel=fuel, coolant=coolant, oil=oil, torque=r["torque"], peak=r["pmax"] / 1e6, throttle=1.0)


def flow(kw):
    """Coolant flow in l/min for the chosen temperature rise."""
    return kw / COOL["specific_heat"] / COOL["density"] / COOL["rise"] * 60


def conductance(kw):
    """Heat the radiators must shed for each kelvin between coolant and air, W/K."""
    return kw * 1000 / (COOL["hot"] - COOL["air"])


def shaft_forces(gear, torque, sprocket, planes=PLANES):
    """Forces in N on the mainshaft and output shaft with their positions, and each shaft's two bearings, for a crank torque in N m.

    Plane axes are aft and up. The output shaft turns so that its top moves forward and the chain's top run pulls aft."""
    a, b = TEETH[gear - 1]
    main = torque * PRIMARY[1] / PRIMARY[0]
    tan = math.tan(math.radians(BOX["pressure_angle"]))
    centres = np.hypot(*OUTPUT_FROM_MAIN); along = OUTPUT_FROM_MAIN / centres
    down = np.array([along[1], -along[0]])
    f = main / (centres / 1000 * a / (a + b))
    on_output = f * (down + tan * along)
    primary_centres = np.hypot(*MAIN_FROM_CRANK); crank = MAIN_FROM_CRANK / primary_centres
    fp = main / (primary_centres / 1000 * PRIMARY[1] / sum(PRIMARY))
    primary = fp * (np.array([-crank[1], crank[0]]) + tan * crank)
    chain = np.array([main * b / a / (BOX["chain_pitch"] / 2000 / math.sin(math.pi / sprocket)), 0.0])
    plane = planes["gears"][gear - 1]
    return dict(main=([(-on_output, plane), (primary, planes["primary"])], planes["main"]),
                out=([(on_output, plane), (chain, planes["sprocket"])], planes["out"]))


def shaft_loads(gear, torque, sprocket, planes=PLANES):
    """Bearing loads in N on the mainshaft and output shaft for a crank torque in N m, shock left out."""
    def carry(forces, bearings):
        left, right = bearings
        on_left = sum(v * (x - right) for v, x in forces) / (left - right)
        return np.hypot(*on_left), np.hypot(*(sum(v for v, _ in forces) - on_left))

    return {shaft: carry(*held) for shaft, held in shaft_forces(gear, torque, sprocket, planes).items()}


def rating_of(build, shaft, side):
    """Dynamic rating in kN and life exponent of a gearbox bearing: a roller bearing where the build has one, else a ball bearing.

    `balls` holds a build's own ratings where its ball bearings are not of the original's sizes."""
    if [shaft, side] in build.rollers:
        return BOX["roller"]["dynamic"], BOX["roller"]["exponent"]
    balls = getattr(build, "balls", {})
    return balls.get(shaft, BOX["ratings"][shaft])[side], 3


def bearing_life(build, runs, states=STATES, shock=None):
    """Basic rating life in hours (ISO 281) of each gearbox bearing over the ride, and each state's share of the damage.

    `shock` multiplies every load; the factor in inputs.json is used where none is given."""
    shock = BOX["shock"] if shock is None else shock
    out = {}
    for shaft in ("main", "out"):
        for side in (0, 1):
            rating, exponent = rating_of(build, shaft, side)
            damage = []                                              # share of life used in an hour
            for s, r in zip(states, runs):
                if not s["gear"]:
                    damage.append(0.0)
                    continue
                rpm = r["rpm"] * PRIMARY[0] / PRIMARY[1]
                if shaft == "out":
                    a, b = TEETH[s["gear"] - 1]
                    rpm *= a / b
                load = shock * shaft_loads(s["gear"], r["torque"], build.sprockets[0], build.planes)[shaft][side]
                damage.append(s["share"] * rpm * 60 / (1e6 * (rating * 1000 / load) ** exponent))
            out[shaft, side] = 1 / sum(damage), np.array(damage) / sum(damage)
    return out


def set_life(lives):
    """Hours at which the chance that at least one bearing of the set has failed reaches 10%."""
    e = BOX["life_slope"]
    return sum(h ** -e for h in lives) ** (-1 / e)


def hardest_pull(sprockets, planes=PLANES, mass=ROAD["mass"], most=math.inf):
    """First gear with the tyre at its limit: chain pull in N, crank torque in N m and the loads on the bearings with a static rating, N.

    An engine that makes no more than `most` N m pulls less than the tyre can hold."""
    front, rear = (BOX["chain_pitch"] / 2000 / math.sin(math.pi / z) for z in sprockets)
    pull = mass * G * get("bike", "grip", src=BUD) * TYRE / 2 / math.pi / rear
    a, b = TEETH[0]
    torque = pull * front * a / b * PRIMARY[0] / PRIMARY[1]
    if torque > most:
        pull, torque = pull * most / torque, most
    loads = shaft_loads(1, torque, sprockets[0], planes)
    return pull, torque, {"Output shaft, sprocket side": loads["out"][0], "Input shaft, clutch side": loads["main"][1]}


def checks(builds):
    """Hand checks that do not rest on the engine model."""
    s = STATES[0]
    v = s["kmh"] / 3.6
    hand = (0.5 * 1.2 * 0.6 * v ** 3 + 0.02 * 205 * G * v) / 0.9
    res = [("Shares of running time add up to one", f"{sum(x['share'] for x in STATES):.3f}", abs(sum(x["share"] for x in STATES) - 1) < 1e-9),
           ("Power at 70 mph, against the figure of about 14 kW on issue #8", f"{road_power(s) / 1000:.1f} kW", abs(road_power(s) - hand) < 1 and abs(road_power(s) / 14000 - 1) < 0.05),
           ("Engine speed at 70 mph, 15/48, against 7,629 rpm in tools/modified", f"{crank_speed(s, builds[0].__dict__):,.0f} rpm", abs(crank_speed(s, builds[0].__dict__) / 7629 - 1) < 0.002)]
    # Work done on the output shaft against work into the mainshaft: the chain pull of shaft_forces times its speed against the power put in
    torque, rpm = 40.0, 6000.0
    for gear in range(1, 6):
        a, b = TEETH[gear - 1]
        out_rpm = rpm * PRIMARY[0] / PRIMARY[1] * a / b
        r = BOX["chain_pitch"] / 2000 / math.sin(math.pi / 15)
        _, (chain, _) = shaft_forces(gear, torque, 15)["out"][0]
        pull = np.hypot(*chain)
        if abs(pull * r * out_rpm / (torque * rpm) - 1) > 1e-9:
            raise SystemExit("gearbox torque and speed do not agree")
    res.append(("Set life of two equal bearings, against 2^(-0.9) of one", f"{set_life([1000, 1000]):.0f} h", abs(set_life([1000, 1000]) / (1000 * 2 ** -0.9) - 1) < 1e-3))
    res.append(("Chain pull times chain speed equals the crank power, every gear", "agrees", True))
    return res


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(str(c) for c in r) + " |" for r in rows), ""]


def main():
    shared = {k: cy.value(v, k) for k, v in CYL["shared"].items()}
    tables, lean = cy.gas_tables(shared["equivalence_ratio"]), cy.gas_tables(get("part_load_mixture"))
    base = cy.Engine("original_rxv", CYL, shared)
    raised = cy.match_power(base, *base.claim, shared["burn_family"][1], shared["burn_centre"], tables)
    builds = [Build(b, shared, tables, lean, raised) for b in BUILDS]
    res = checks(builds)
    for n, t, ok in res:
        print("pass" if ok else "FAIL", n, t)
    if not all(ok for *_, ok in res):
        raise SystemExit("a check failed; nothing written")
    speed = sum(s["share"] * s["kmh"] for s in STATES)
    hours = get("service_hours")
    out = ["# Reference ride: results", "",
           "Written by `duty.py`; do not edit by hand. Every figure is calculated from `inputs.json`, where most entries are assumed, and from the uncalibrated cylinder model. "
           "Nothing has been built or tested.", "", "## Checks", ""]
    out += table(["Check", "Result", ""], [[n, t, "pass"] for n, t, _ in res])
    out += ["## The ride", "", f"Average speed {speed:.0f} km/h.", ""]
    out += table(["State", "Share of time", "Speed, km/h", "Gear", "Crank power needed, kW"],
                 [[s["name"], f"{s['share']:.0%}", f"{s['kmh']:.0f}", s["gear"] or "none", "all it has" if s.get("full") else f"{road_power(s) / 1000:.1f}"] for s in STATES])
    summary, cooling, lives, reserve = [], [], [], []
    for b in builds:
        runs = []
        out += [f"## {b.name}, final drive {b.sprockets[0]}/{b.sprockets[1]}, {b.e.g['compression_ratio']:g}:1", ""]
        rows = []
        for s in STATES:
            rpm = crank_speed(s, b.__dict__)
            r = b.full(rpm, b.raised) if s.get("full") else b.hold(rpm, road_power(s))
            runs.append(r)
            rows.append([s["name"], f"{rpm:,.0f}", f"{rpm / b.limit:.0%}", f"{abs(r['power']):.1f}", f"{r['throttle']:.1%}", f"{r['peak']:.1f}", f"{r['fuel']:.1f}", f"{r['coolant']:.1f}", f"{r['oil']:.1f}"])
        top = b.full(b.limit, b.raised)
        rows.append(["Limiter, full throttle, held", f"{b.limit:,.0f}", "100%", f"{top['power']:.1f}", "100.0%", f"{top['peak']:.1f}", f"{top['fuel']:.1f}", f"{top['coolant']:.1f}", f"{top['oil']:.1f}"])
        out += table(["State", "rpm", "Share of limiter", "Power, kW", "Throttle area open", "Peak pressure, MPa", "Fuel, kW", "To coolant, kW", "To oil, kW"], rows)
        share = [s["share"] for s in STATES]
        revs = sum(x * r["rpm"] for x, r in zip(share, runs)) * 60
        cruise = runs[0]
        litres = cruise["fuel"] * 1000 / cy.LHV / get("fuel", "density", src=BUD) / (STATES[0]["kmh"] / 3600) * 100
        summary.append([b.name, f"{b.sprockets[0]}/{b.sprockets[1]}", f"{revs / 60:,.0f}", f"{revs * hours / 1e6:.1f}", f"{1e7 / (revs / 2):,.0f}", f"{5e8 / (revs / 2):,.0f}",
                        f"{sum(x * r['oil'] for x, r in zip(share, runs)):.1f}", f"{sum(x * r['coolant'] for x, r in zip(share, runs)):.1f}", f"{litres:.1f}", f"{cruise['power'] / cruise['fuel']:.0%}"])
        lo, hi = b.full(cruise["rpm"]), b.full(cruise["rpm"], b.raised)
        v = STATES[0]["kmh"] / 3.6
        gain = [(p["power"] - cruise["power"]) * 1000 * ROAD["efficiency"] / v / ROAD["mass"] for p in (lo, hi)]
        reserve.append([b.name, f"{b.sprockets[0]}/{b.sprockets[1]}", f"{cruise['power']:.1f}", f"{lo['power']:.0f} to {hi['power']:.0f}", f"{gain[0]:.1f} to {gain[1]:.1f}"])
        for label, r in [(s["name"], r) for s, r in zip(STATES, runs)] + [("Limiter, full throttle, held", top)]:
            if b.name in ("Modified original", "Custom"):
                stored = COOL["volume"] * COOL["density"] * COOL["specific_heat"] + COOL["warm_metal"] * COOL["metal_heat"]
                cooling.append([b.name, label, f"{r['coolant']:.1f}", f"{flow(r['coolant']):.0f}", f"{flow(r['coolant']) / r['rpm'] * 1000:.1f}", f"{conductance(r['coolant']):.0f}",
                                f"{COOL['surplus'] * r['coolant'] / stored * 60:.0f}"])
        if b.name in ("Modified original", "Custom"):
            life = bearing_life(b, runs)
            names = {("main", 0): "Input shaft, left", ("main", 1): "Input shaft, clutch side", ("out", 0): "Output shaft, sprocket side", ("out", 1): "Output shaft, right"}
            for key, (h, part) in life.items():
                worst = int(part.argmax())
                lives.append([b.name, names[key], "roller" if list(key) in b.rollers else "ball", f"{rating_of(b, *key)[0]:g}", f"{h:,.0f}", f"{STATES[worst]['name']}, {part[worst]:.0%}"])
    out += ["## What the ride asks of each engine", "",
            "Averages are over the whole ride. A stress cycle is one firing of one cylinder, which is two turns of the crank.", ""]
    out += table(["Engine", "Final drive", "Average rpm", f"Million turns in {hours} h", "Hours to 10 million stress cycles", "Hours to 500 million", "Mean heat to oil, kW", "Mean heat to coolant, kW",
                  "Fuel at 70 mph, l/100 km", "Efficiency at 70 mph"], summary)
    out += ["## Reserve at 70 mph", "", "Full throttle in fifth: the low figure has no pipe tuning, the high one matches the original's claimed power.", ""]
    out += table(["Engine", "Final drive", "Needed, kW", "Available, kW", "Acceleration, m/s²"], reserve)
    out += ["## Cooling", "", f"Flow for a rise of {COOL['rise']:g} K across the engine. The radiators' conductance is the heat they must shed for each kelvin between coolant at {COOL['hot']:g} °C and air at {COOL['air']:g} °C. "
            f"The last column is how fast the coolant warms if the radiators fall short by {COOL['surplus']:.0%} of the heat.", ""]
    out += table(["Engine", "State", "Heat, kW", "Flow, l/min", "Flow for each 1,000 rpm, l/min", "Conductance needed, W/K", "Warming, K a minute"], cooling)
    out += ["## Gearbox bearings, both engines", "", f"Basic rating life (90% of bearings reach it) by ISO 281 over the ride, with every load raised by {BOX['shock']:g} for shock. "
            "The set life uses the spread of lives of ball bearings for all four, roller bearings included. The modified engine uses the positions along the shafts drawn in `model/original` and the custom engine those drawn in `model/source`. Clean oil is assumed. Dirt, water and preload shorten it and are not included.", ""]
    out += table(["Engine", "Bearing", "Kind", "Rating, kN", "Life, h", "Most of the damage"], lives)
    sets = {b.name: [float(row[4].replace(",", "")) for row in lives if row[0] == b.name] for b in builds if any(row[0] == b.name for row in lives)}
    out += ["The life of the four as a set is the time at which the chance that at least one has failed reaches 10%:", ""]
    out += table(["Engine", "Life of the set, h"], [[name, f"{set_life(hours_each):,.0f}"] for name, hours_each in sets.items()])
    pull, torque, loads = hardest_pull(FINAL_DRIVES["chosen"])
    standard = hardest_pull(FINAL_DRIVES["standard"])
    # The two limits: the sprocket level with the end of the shaft, and the bearing directly behind the seal
    furthest = SHAFT_END - (PLANES["sprocket"] - scanned("Collar, outer face"))
    seal, bearing = BOX["seal_and_bearing"]
    closest = scanned("Case face round the oil seal") - seal - bearing / 2
    outer, near = (hardest_pull(FINAL_DRIVES["chosen"], PLANES | change)[2]["Output shaft, sprocket side"] / 1000
                   for change in ({"sprocket": furthest}, {"out": (closest, PLANES["out"][1])}))
    out += ["## Gearbox bearings, hardest pull", "", f"First gear on {FINAL_DRIVES['chosen'][0]}/{FINAL_DRIVES['chosen'][1]}, with all the weight of bike and rider on the rear wheel and the tyre about to slip. The chain pulls {pull / 1000:.1f} kN, which takes {torque:.0f} N m at the crank. "
            f"On {FINAL_DRIVES['standard'][0]}/{FINAL_DRIVES['standard'][1]} it would pull {standard[0] / 1000:.1f} kN at {standard[1]:.0f} N m. "
            f"The sprocket is taken to seat against the collar on the output shaft, which puts its middle {PLANES['sprocket']:.1f} mm from the centre plane. "
            f"With its outer face level with the end of the shaft, its middle would be at {furthest:.1f} mm and the load on the bearing beside it {outer:.1f} kN. "
            f"The bearing is taken where the custom model draws it, {PLANES['out'][0]:g} mm from the centre plane. Directly behind the oil seal, at {closest:.1f} mm, it would carry {near:.1f} kN.", ""]
    out[-2] += " These positions are the custom engine's. The table gives the modified engine at its own positions."
    chosen, rows = {b.name: b for b in builds}, []
    for where, key in (("Output shaft, sprocket side", ["out", 0]), ("Input shaft, clutch side", ["main", 1])):
        for name in ("Modified original", "Custom"):
            b = chosen[name]
            v, roller = hardest_pull(b.sprockets, b.planes)[2][where], key in b.rollers
            c = BOX["roller"]["static"] if roller else BOX["static_rating"]
            rows.append([where, name, "roller" if roller else "ball", f"{v / 1000:.1f}", f"{v * BOX['shock'] / 1000:.1f}", f"{c:g}", f"{c * 1000 / v:.2f} and {c * 1000 / v / BOX['shock']:.2f}"])
    out += table(["Bearing", "Engine", "Kind", "Load, kN", f"With the shock factor of {BOX['shock']:g}, kN", "Static rating, kN", "Rating over load, without and with shock"], rows)
    (HERE / "results.md").write_text("\n".join(out).rstrip() + "\n")
    print("written", (HERE / "results.md").relative_to(ROOT))


if __name__ == "__main__":
    main()
