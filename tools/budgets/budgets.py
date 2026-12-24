#!/usr/bin/env python3
"""Whole-engine budgets for the custom engine: mass, heat, fuel, electrical charge and chain pull (issue #60).

It adds up what the parts and the other tools give, and shows where an account does not close. The oil flow account
waits for the oil route on issue #13; only the heat the oil must carry is worked out here.

Run from the repository root:
    python3 tools/budgets/budgets.py     writes results.md beside this script
Needs what tools/cylinder needs. Every result is calculated from inputs with the status given in inputs.json.
Nothing has been built or measured.
"""
import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools/cylinder"))
import cylinder as cy  # noqa: E402

SPEC = json.loads((HERE / "inputs.json").read_text())
CYL = json.loads((ROOT / "tools/cylinder/inputs.json").read_text())
MOD = json.loads((ROOT / "tools/modified/inputs.json").read_text())
BOOST = 1.144        # raised inlet, checked against tools/cylinder/results.md below
MPH = 0.44704


def get(group, name, source=SPEC):
    return cy.value(source[group].get(name), f"{group}.{name}")


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


# ---------------------------------------------------------------- mass
GROUPS = {"case": "Cases", "case_screw": "Case screws", "crank_train": "Crank, rods and pistons", "timing": "Timing drive",
          "front": "Front cylinder, head and valve gear", "rear": "Rear cylinder, head and valve gear",
          "gearbox": "Clutch and gearbox", "starting": "Starter and generator", "covers": "Covers, guard and spacer",
          "lube": "Oil pump, filter and unions", "cooling": "Water pump"}


def mass():
    rows = [(r["body"], float(r["grams"])) for r in csv.DictReader((HERE / "masses.csv").open())]
    drawn = sum(g for _, g in rows)
    if f"{len(rows)} bodies, {drawn / 1000:.2f} kg" not in (ROOT / "model/README.md").read_text():
        raise SystemExit("masses.csv no longer matches the total in model/README.md; list the bodies again from a build of model/source")
    groups = {}
    for body, g in rows:
        key = body.split(".")[0]
        key = "case_screw" if key.startswith("case_screw") else "case" if key.startswith("case_") else key
        groups.setdefault(key, []).append((g, body.split(".")[-1]))
    maybe = tuple(get("mass", "perhaps_excluded"))
    out_of_claim = sum(g for b, g in rows if b.split(".")[-1].startswith(maybe))
    missing = get("mass", "not_drawn")
    extra = [sum(r[i] for r in missing) for i in (1, 2, 3)]
    saved = sum(g for _, g in get("mass", "proposed_savings"))
    claim = get("mass", "original") * 1000
    lines = ["## Mass", "", f"Model version {get('mass', 'model_version')}. {len(rows)} bodies, **{drawn / 1000:.2f} kg as drawn**, against "
             f"{claim / 1000:.1f} kg claimed for the original.", ""]
    body = []
    for key, parts in sorted(groups.items(), key=lambda kv: -sum(g for g, _ in kv[1])):
        total = sum(g for g, _ in parts)
        big = ", ".join(f"{n.replace('_', ' ')} {g / 1000:.2f}" for g, n in sorted(parts, reverse=True)[:3])
        body.append([GROUPS[key], f"{total / 1000:.2f}", f"{100 * total / drawn:.0f}%", big])
    lines += table(["Group", "kg", "Share", "Heaviest bodies, kg"], body)
    lines += ["Parts that are not drawn, or drawn too light or too heavy. Every figure is assumed.", ""]
    lines += table(["Part", "Low, g", "Middle, g", "High, g"], [[r[0], *(f"{x:,}" for x in r[1:])] for r in missing] + [["**Sum**", *(f"**{x:,}**" for x in extra)]])
    est = [(drawn + saved + x) / 1000 for x in extra]
    c = claim / 1000
    lines += table(["Account", "kg", "Against the claim"], [
        ["As drawn", f"{drawn / 1000:.1f}", f"{drawn / 1000 - c:+.1f} kg, {100 * (drawn / claim - 1):+.0f}%"],
        ["With the two proposed savings on issue #60", f"{(drawn + saved) / 1000:.1f}", f"{(drawn + saved) / 1000 - c:+.1f} kg, {100 * ((drawn + saved) / claim - 1):+.0f}%"],
        ["And with the parts not drawn", f"{est[1]:.1f} ({est[0]:.1f} to {est[2]:.1f})", f"{est[1] - c:+.1f} kg ({est[0] - c:+.1f} to {est[2] - c:+.1f}), {100 * (est[1] / c - 1):+.0f}%"],
        ["The same, less parts the claim may leave out", f"{est[1] - out_of_claim / 1000:.1f}", f"{est[1] - out_of_claim / 1000 - c:+.1f} kg"]])
    lines += [f"The parts a claimed weight may leave out (throttles, injectors, plugs, sleeves, sprocket, guard, spacer) come to {out_of_claim / 1000:.2f} kg. "
              "Oil, coolant and hoses are in none of these figures.", ""]
    return lines


# ---------------------------------------------------------------- heat, fuel
def model():
    shared = {k: cy.value(v, k) for k, v in CYL["shared"].items()}
    tables = cy.gas_tables(shared["equivalence_ratio"])
    engines = {n: cy.Engine(n, CYL, shared) for n in ("custom", "original_rxv")}
    lowered = json.loads(json.dumps(CYL))
    lowered["engines"]["original_rxv"]["compression_ratio"]["value"] = get("piston", "new_ratio", MOD)
    engines["modified"] = cy.Engine("original_rxv", lowered, shared)
    return shared, tables, engines


def heats(engine, shared, tables, rpm, throttle=1.0, boost=1.0):
    r = engine.cycle(rpm, throttle, shared["burn_family"][1], shared["burn_centre"], tables, boost)
    rate = 2 * rpm / 120 / 1000
    fuel, wall, power = r["fuel"] * rate, r["heat"] * rate, r["power"] / 1000
    friction = r["fmep"] * 2 * engine.vd * rpm / 120 / 1000
    rest = fuel - power - friction - wall
    lo, mid, hi = (get("heat", k) for k in ("split_low", "split", "split_high"))
    coolant = lambda piston, port, rub: wall * (1 - piston) + port * rest + (1 - rub) * friction
    oil = lambda piston, _, rub: piston * wall + rub * friction
    return dict(power=power, fuel=fuel, friction=friction, throttle=throttle,
                coolant=(coolant(hi[0], lo[1], hi[2]), coolant(*mid), coolant(lo[0], hi[1], lo[2])),
                oil=(oil(*lo), oil(*mid), oil(*hi)), rpm=rpm)


def at_power(engine, shared, tables, rpm, kw):
    """The throttle opening that gives this power, by bisection, or full throttle if it cannot."""
    a, b = 0.005, 1.0
    for _ in range(18):
        mid = (a * b) ** 0.5
        a, b = (mid, b) if heats(engine, shared, tables, rpm, mid)["power"] < kw else (a, mid)
    found = heats(engine, shared, tables, rpm, b)
    if abs(found["power"] - kw) > 0.05:
        raise SystemExit(f"no throttle opening gives {kw} kW at {rpm:.0f} rpm")
    return found


def rpm_at(mph, final):
    ratio = 1.0
    for pair in (get("gearing", "primary", MOD), get("gearing", "fifth", MOD), final):
        ratio *= pair[1] / pair[0]
    return mph * MPH * 60 / get("gearing", "circumference", MOD) * ratio


def spread(three, digits=1):
    return f"{three[1]:.{digits}f} ({three[0]:.{digits}f} to {three[2]:.{digits}f})"


def heat():
    shared, tables, engines = model()
    if f"ratio {BOOST}**" not in (ROOT / "tools/cylinder/results.md").read_text():
        raise SystemExit("the raised inlet ratio in tools/cylinder/results.md has changed; update BOOST")
    if not all(ok for *_, ok in cy.checks(CYL, shared, tables)):
        raise SystemExit("a check of the cylinder model failed; nothing written")
    cruise, limit = get("gearing", "cruise_power", MOD), float(cy.value(CYL["engines"]["custom"]["speeds"], "speeds")[-1])
    run = lambda name, rpm, **k: heats(engines[name], shared, tables, rpm, **k)
    find = lambda name, rpm, kw: at_power(engines[name], shared, tables, rpm, kw)
    cases = [(f"Custom, {limit:,.0f} rpm, full throttle, raised inlet", run("custom", limit, boost=BOOST)),
             ("Original, 11,500 rpm, full throttle, raised inlet", run("original_rxv", 11500.0, boost=BOOST))]
    road, labels = {}, {"custom": "Custom", "original_rxv": "Original", "modified": f"Modified original, {get('piston', 'new_ratio', MOD):.0f}:1"}
    for final in ([15, 48], get("gearing", "chosen", MOD)):
        for name, label in labels.items():
            road[name, tuple(final)] = find(name, rpm_at(70, final), cruise)
            cases.append((f"{label}, 70 mph, final drive {final[0]}/{final[1]}", road[name, tuple(final)]))
    slow = [find("custom", float(n), kw) for n, kw in get("heat", "lanes")]
    cases += [(f"Custom, slow running, {c['rpm']:,.0f} rpm", c) for c in slow]
    d_air, rise, cp = get("heat", "coolant_to_air"), get("heat", "coolant_rise"), get("heat", "coolant_heat")
    lines = ["## Heat", "", "What the engine hands to its two fluids, by the split assumed on issue #13. The range is from the split alone.", ""]
    lines += table(["Case", "rpm", "Power, kW", "Fuel, kW", "To coolant, kW", "To oil, kW"],
                   [[n, f"{c['rpm']:,.0f}", f"{c['power']:.1f}", f"{c['fuel']:.0f}", spread(c["coolant"]), spread(c["oil"])] for n, c in cases])
    lines += [f"What that asks of the radiators, with coolant {d_air} K above the air, and of the water pump for a rise of {rise} K:", ""]
    pick = [cases[0], cases[1], cases[2], cases[5], (f"Custom, slow running, {slow[1]['rpm']:,.0f} rpm", slow[1])]
    lines += table(["Case", "Heat carried per degree, W/K", "Coolant flow, l/min"],
                   [[n, f"{1000 * c['coolant'][1] / d_air:.0f}", f"{60 * c['coolant'][1] / (cp * rise):.0f}"] for n, c in pick])
    film, area, d_oil = get("heat", "air_film"), get("heat", "case_area") + get("heat", "tank_area"), get("heat", "oil_to_air")
    shed = [h * area * d_oil / 1000 for h in film]
    c70 = cases[2][1]
    gap = (c70["oil"][0] - shed[2], c70["oil"][1] - shed[1], c70["oil"][2] - shed[0])
    oil_cp, oil_rise = get("heat", "oil_heat"), get("heat", "oil_rise")
    lines += ["Oil account at 70 mph on the standard final drive. No oil cooler is drawn.", ""]
    lines += table(["Item", "kW"], [["Heat into the oil", spread(c70["oil"])], [f"Shed by the cases, covers and tank to the air, oil {d_oil} K hotter", spread(shed)],
                                    ["**Left over**, to go into the coolant or a cooler", spread(gap)]])
    lines += [f"Oil flow to carry the heat for a rise of {oil_rise} K: {60 * c70['oil'][1] / (oil_cp * oil_rise):.0f} l/min at 70 mph and "
              f"{60 * cases[0][1]['oil'][1] / (oil_cp * oil_rise):.0f} l/min at {limit:,.0f} rpm. A cooler for the middle figure must pass {1000 * gap[1] / d_oil:.0f} W/K to the air.", ""]

    # fuel
    lhv, rho = cy.LHV, get("fuel", "density")
    top = cases[0][1]
    per = top["fuel"] * 1000 / lhv * 1000 * 60 / 2
    lines += ["## Fuel", "", f"At {limit:,.0f} rpm and full throttle with the raised inlet each injector has to pass {per:.0f} g/min. Open for at most "
              f"{100 * get('fuel', 'duty'):.0f}% of the time, it must be rated at **{per / get('fuel', 'duty'):.0f} g/min or more** ({per / get('fuel', 'duty') / rho:.0f} cm³/min). "
              f"The pump has to deliver {2 * per * 60 / 1000 / rho:.0f} l/h.", "", "Fuel at 70 mph, at the same power for each engine:", ""]
    rows, base = [], road["original_rxv", (15, 48)]["fuel"]
    for (name, final), c in road.items():
        litres = c["fuel"] * 1000 / lhv / rho * 3600
        km = 70 * MPH * 3.6
        rows.append([labels[name], f"{final[0]}/{final[1]}", f"{c['rpm']:,.0f}", f"{100 * c['power'] / c['fuel']:.1f}%",
                     f"{100 * litres / km:.1f}", f"{km / 1.609344 / litres * 4.54609:.0f}", f"{100 * (c['fuel'] / base - 1):+.1f}%"])
    lines += table(["Engine", "Final drive", "rpm", "Brake efficiency", "l/100 km", "mpg (UK)", "Fuel against the original on 15/48"], rows)
    lines += ["The mixture is held 10% rich, as in the cylinder model, so real figures at a steady cruise should be lower. The comparison is steadier than the level.", ""]
    return lines


# ---------------------------------------------------------------- electrical charge
def electrical():
    rated, share, volts, ohms = (get("electrical", k) for k in ("generator", "idle_share", "volts", "injector_ohms"))
    spark, idle = get("electrical", "spark_energy"), get("electrical", "idle_speed")
    limit = float(cy.value(CYL["engines"]["custom"]["speeds"], "speeds")[-1])
    loads, on = get("electrical", "loads"), 2 * volts ** 2 / ohms
    fast = [("Injectors", *[on * get("fuel", "duty")] * 3), ("Ignition coils", *[s * 2 * limit / 120 for s in spark])] + [tuple(r) for r in loads]
    slow = [("Injectors", *[on * 0.05] * 3), ("Ignition coils", *[s * 2 * idle / 120 for s in spark])] + [tuple(r) for r in loads if r[0] != "Battery charging"]
    total = lambda rows: [sum(r[i] for r in rows) for i in (1, 2, 3)]
    a, b = total(fast), total(slow)
    fan = next(r for r in loads if r[0] == "Radiator fan")
    lines = ["## Electrical charge", ""]
    lines += table(["Load", f"At {limit:,.0f} rpm, W", f"At idle, {idle:,} rpm, W"],
                   [[r[0], spread(r[1:], 0), next((spread(s[1:], 0) for s in slow if s[0] == r[0]), "left out")] for r in fast]
                   + [["**All together**", f"**{spread(a, 0)}**", f"**{spread(b, 0)}**"],
                      ["Without the fan", spread([x - y for x, y in zip(a, fan[1:])], 0), spread([x - y for x, y in zip(b, fan[1:])], 0)],
                      ["Generator", f"{rated}", spread([rated * s for s in share], 0)]])
    return lines


# ---------------------------------------------------------------- forces across the interface
def chain():
    radius = lambda teeth: get("bike", "pitch") / 2 / math.sin(math.pi / teeth)
    front, rear = get("gearing", "chosen", MOD)
    primary, first = get("gearing", "primary", MOD), get("gearing", "first", MOD)
    rows = list(csv.DictReader((ROOT / "tools/cylinder/cases.csv").open()))
    torque = max(float(r["torque_Nm"]) for r in rows if r["engine"] == "custom" and float(r["throttle_area"]) == 1.0 and r["burn_deg"] == str(int(cy.value(CYL["shared"]["burn_family"], "burn_family")[1])))
    pull = torque * primary[1] / primary[0] * first[1] / first[0] / radius(front)
    wheel = get("gearing", "circumference", MOD) / 2 / math.pi
    grip = get("bike", "mass") * 9.81 * get("bike", "grip") * wheel / radius(rear)
    return ["## Chain pull on the output shaft", "", f"First gear at {torque:.0f} N m, the highest average torque of the raised inlet set, would pull the chain with {pull:.1f} kN. With the "
            f"whole weight of bike and rider on the rear wheel the tyre lets go at {grip:.1f} kN on {front}/{rear}, the final drive chosen for the modified engine and assumed for the custom one. So the load that the output bearing, the case and the mounts must take steadily is about "
            f"**{min(pull, grip):.1f} kN**, before shocks from landing with the throttle open.", ""]


def main():
    text = ["# Whole-engine budgets: results", "", "Written by `budgets.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json` and in the tools it reads, "
            "whose evidence status is given there. The cylinder pressures are uncalibrated. Nothing has been built or tested.", ""]
    text += mass() + heat() + electrical() + chain()
    (HERE / "results.md").write_text("\n".join(text).rstrip() + "\n")
    print("wrote tools/budgets/results.md")


if __name__ == "__main__":
    main()
