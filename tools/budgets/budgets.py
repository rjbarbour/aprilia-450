#!/usr/bin/env python3
"""Whole-engine budgets for the custom engine: mass, heat, oil flow, fuel, electrical charge and chain pull (issue #60).

It adds up what the parts and the other tools give, and shows where an account does not close.

Run from the repository root:
    python3 tools/budgets/budgets.py     writes results.md beside this script
Needs what tools/cylinder needs. Every result is calculated from inputs with the status given in inputs.json.
Nothing has been built or measured.
"""
import csv
import functools
import json
import math
import re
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


@functools.cache
def source_text(name):
    """A drawn part's or assembly's file, read once."""
    return (ROOT / name).read_text()


def get(group, name, source=SPEC):
    entry = source[group].get(name)
    if isinstance(entry, dict) and "match" in entry:       # a size given where the assembly uses the part
        found = re.search(entry["match"], source_text(entry["from"]))
        if not found:
            raise SystemExit(f"inputs.json: '{group}.{name}' not found in {entry['from']}")
        return float(found[1].replace(",", ""))
    return cy.value(entry, f"{group}.{name}")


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
        key = "case_screw" if key.startswith("case_screw") else "case" if key.startswith("case_") or key in ("gallery_o_ring", "drain_o_ring") else key
        groups.setdefault(key, []).append((g, body.split(".")[-1]))
    maybe = tuple(get("mass", "perhaps_excluded"))
    names = [(b.split(".")[-1], g) for b, g in rows]
    out_of_claim = sum(g for n, g in names if n.startswith(maybe) and not n.startswith("plug_"))   # the plug's tube and its O-ring are part of the head
    missing = get("mass", "not_drawn")
    extra = [sum(r[i] for r in missing) for i in (1, 2, 3)]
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
    est = [(drawn + x) / 1000 for x in extra]
    c = claim / 1000
    lines += table(["Account", "kg", "Against the claim"], [
        ["As drawn", f"{drawn / 1000:.1f}", f"{drawn / 1000 - c:+.1f} kg, {100 * (drawn / claim - 1):+.0f}%"],
        ["And with the parts not drawn", f"{est[1]:.1f} ({est[0]:.1f} to {est[2]:.1f})", f"{est[1] - c:+.1f} kg ({est[0] - c:+.1f} to {est[2] - c:+.1f}), {100 * (est[1] / c - 1):+.0f}%"],
        ["The same, less parts the claim may leave out", f"{est[1] - out_of_claim / 1000:.1f}", f"{est[1] - out_of_claim / 1000 - c:+.1f} kg"]])
    lines += [f"The parts a claimed weight may leave out (throttles and their spacers and screws, injectors, plugs, sprocket, guard, spacer) come to {out_of_claim / 1000:.2f} kg. "
              "Oil and coolant are in none of these figures. The two hoses of the oil cooler and the two coolant hoses from the pump to the barrels are in the drawn mass. The other hoses are not.", ""]
    return lines + same_list(rows, claim, est, out_of_claim, missing) + savings(rows, est)


def same_list(rows, claim, est, out_of_claim, missing):
    """Both engines complete and dry, on one list of parts, in kg."""
    named = get("mass", "cooler")
    cooler_drawn = sum(g for b, g in rows if re.fullmatch(named["bodies"], b))
    fittings = next(r[1:] for r in missing if r[0] == named["row"])
    if not cooler_drawn:
        raise SystemExit(f"inputs.json: no body matches {named['bodies']}")
    cooler = [cooler_drawn + x for x in fittings]
    hoses = sum(g for b, g in rows if re.fullmatch(r"cooling\.(coolant_hose|hose_clip)_.*", b))   # the list leaves out all hoses
    ours = [e - (c + hoses) / 1000 for e, c in zip(est, cooler)]
    left_out = out_of_claim / 1000
    original = [claim / 1000, claim / 1000 + left_out / 2, claim / 1000 + left_out]
    gap = [ours[0] - original[2], ours[1] - original[1], ours[2] - original[0]]
    lines = ["### Both engines on the same list of parts", "",
             "The list is a complete, dry engine: cases, cylinders, gearbox, clutch, starter, generator, pumps, throttle bodies, injectors, plugs, output sprocket and its guard. "
             "It leaves out oil, coolant, hoses, the oil tank, the radiators and the custom engine's oil cooler with its bracket, guard, shield, hoses and valve. The original's range covers a claim that already includes every part and one that leaves out all the parts named above.", ""]
    span = "{1:.1f} ({0:.1f} to {2:.1f})".format
    lines += table(["Engine", "kg", "Basis"], [
        ["Original", span(*original), f"claimed {claim / 1000:.1f} kg, plus none, half or all of the {left_out:.2f} kg it may leave out (assumed)"],
        ["Custom, as drawn and with the parts not drawn", span(*ours), "measured in the model, plus the assumed parts above, less " + f"{cooler[1] / 1000:.1f} kg for the cooler and its parts and {hoses / 1000:.2f} kg for the coolant hoses and clips"],
        ["**Difference**", "**" + "{1:+.1f} ({0:+.1f} to {2:+.1f})".format(*gap) + "**", f"{100 * gap[1] / original[1]:.0f}% of the original; {100 * gap[1] / get('mass', 'bike'):.0f}% of the {get('mass', 'bike'):.0f} kg claimed for the dry motorcycle"]])
    lines += [f"One other figure for the original was found: {get('mass', 'weighed'):.0f} kg for an SXV 550 engine and transmission with a little fluid in it (weighed by a student race team, recalled on a forum). It agrees with the range above. "
              f"For scale, a 2024 Husqvarna FE 450 single is {get('mass', 'single'):.0f} kg with its oil and sprocket (documented). The gearbox is the original's own in both engines, so an error in its drawn mass is an error in the difference.", ""]
    return lines


def made():
    """The changes already drawn, largest first, with what each one does to strength, cost and source."""
    done = sorted(get("mass", "made"), key=lambda m: -m["grams"])
    return ["### Mass taken off so far", "", f"These changes to the custom engine are in the model. Together they save {sum(m['grams'] for m in done):,} g (calculated from the drawn volumes).", ""] + table(
        ["Change", "Issue", "Saving, g", "Strength, calculated", "Cost", "Source"], [[m[k] if k != "grams" else f"{m[k]:,}" for k in ("part", "issue", "grams", "strength", "cost", "source")] for m in done])


def savings(rows, est):
    lines = made() + ["### Where mass could come off", "",
             "Every change of step 1 is now drawn or dropped. Step 2 is held in reserve, because it saves less for its cost or cannot be settled by calculation. Step 3 is not proposed. Within a step, the largest saving comes first. No change here has been drawn or checked.", ""]
    total, body, notes = {}, [], []
    for n, s in enumerate(get("mass", "savings"), 1):
        if "grams" in s:
            g = s["grams"]
        else:
            now = sum(x for b, x in rows if re.fullmatch(s["bodies"], b))
            if not now:
                raise SystemExit(f"inputs.json: no body matches {s['bodies']}")
            g = [now * f for f in s["fraction"]] if "fraction" in s else [now - x for x in s["becomes"]]
        total[s["step"]] = [a + b for a, b in zip(total.get(s["step"], [0, 0, 0]), g)]
        amount = f"{g[1]:,.0f}" + ("" if round(g[0]) == round(g[2]) else f" ({g[0]:,.0f} to {g[2]:,.0f})")
        body.append([str(n), str(s["step"]), s["part"], amount, s["check"], s["cost"], s["risk"]])
        notes.append(f"{n}. {s['basis'][0].upper() + s['basis'][1:]}.")
    lines += table(["No.", "Step", "Change", "Saving, g", "Check it needs", "Cost", "Risk"], body)
    lines += ["Basis of each saving, by its number:", "", *notes, ""]
    inertia = get("mass", "added_inertia")
    webs = [inertia / r ** 2 for r in reversed(get("mass", "added_radius"))]
    kg = lambda x: f"{x[1]:.1f} ({x[0]:.1f} to {x[2]:.1f})"  # noqa: E731
    lines += table(["Account, complete and dry with the oil cooler", "kg"], [
        ["Working target, not confirmed by the owner (decision D-43)", f"{get('mass', 'target'):.1f}"],
        ["Today", f"{est[1]:.1f}"],
        ["After step 2", kg([est[1] - total[2][i] / 1000 for i in (2, 1, 0)])],
        ["Today, with half as much crank inertia again", kg([est[1] + w for w in webs])]])
    lines += [f"The ranges carry the uncertainty of the savings only; the parts not drawn add their own. The extra crank inertia is {inertia:,.0f} kg mm², which section 4 of the design basis allows for and does not adopt. "
              f"At a radius of {get('mass', 'added_radius')[1]:.0f} mm on the crank webs it would weigh {webs[1]:.1f} kg (calculated on an assumed radius). For that reason the list has no lighter alternator rotor. Decision D-52 keeps the rotor's inertia.", ""]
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


def coolant_circuit(flow):
    """Pressure lost round the coolant circuit at a flow, l/min: (low, middle, high) kPa, the parts of the middle figure, and the front cylinder's share of the flow."""
    density, viscosity, quarter, entry = (get("heat", "coolant_density"), get("coolant", "viscosity"), get("coolant", "bend"), get("coolant", "entry"))

    def loss(litres, bore, heads, length=0.0, area=None):
        """kPa lost in a passage of this bore, mm: so many speed heads, and friction over its length (Blasius)."""
        area = area or math.pi / 4 * bore ** 2
        speed = litres / 60000 / (area / 1e6)
        friction = 0.316 * (density * speed * bore / 1000 / viscosity) ** -0.25 * length / bore
        return density * speed ** 2 / 2000 * (heads + friction)

    def drawn(cylinder):
        """Length, bends in degrees and bore of a drawn hose."""
        text = (ROOT / f"model/source/coolant_hose_{cylinder}.part.txt").read_text(encoding="utf-8")
        line, outer, wall = re.search(r"route = tube\(along: \[(.*)\], d: ([\d.]+), bend: [\d.]+, wall: ([\d.]+)\)", text).groups()
        points = [tuple(map(float, p.split(","))) for p in re.findall(r"\[([^\[\]]+)\]", line)]
        runs = [tuple(b - a for a, b in zip(p, q)) for p, q in zip(points, points[1:])]
        size = [math.hypot(*r) for r in runs]
        turn = sum(math.degrees(math.acos(sum(a * b for a, b in zip(u, v)) / (m * n))) for u, v, m, n in zip(runs, runs[1:], size, size[1:]))
        return sum(size), turn, float(outer) - 2 * float(wall)

    spigot, outlet, reach = get("coolant", "spigot"), get("coolant", "outlet"), get("coolant", "spigot_length")
    jacket, way = get("coolant", "jacket_way"), get("coolant", "head_way")

    def branch(cylinder, litres):
        length, turn, bore = drawn(cylinder)
        hot, hot_turn = get("coolant", "hot_hose")[cylinder]
        wider, narrower = lambda small: (1 - (small / bore) ** 2) ** 2, lambda small: 0.5 * (1 - (small / bore) ** 2)
        return {"fork, spigots and hose from the pump": loss(litres, spigot, get("coolant", "fork") + wider(spigot) + narrower(spigot), 2 * reach) + loss(litres, bore, quarter * turn / 90, length),
                "barrel, gasket and head": loss(litres, spigot, 1) + loss(litres, jacket[2], 1, jacket[1], jacket[0]) + loss(litres, 1, way[1], 0, way[0]),
                "head's outlet and hose to the radiator": loss(litres, outlet, entry + wider(outlet), 32) + loss(litres, bore, quarter * hot_turn / 90 + 1, hot)}
    share = 0.5
    for _ in range(40):                                              # the two branches lose the same pressure
        front, rear = (sum(branch(c, flow * f).values()) for c, f in (("front", share), ("rear", 1 - share)))
        share += 0.2 * share * (1 - share) * math.log(rear / front) * 2
    parts = {"pump's neck": loss(flow, get("coolant", "neck"), entry, 45), **branch("front", flow * share)}
    length, turn = get("coolant", "suction_hose")
    inlet = float(re.search(r"inlet_bore = cut\(.*d: ([\d.]+), bend", (ROOT / "model/source/water_pump_front.part.txt").read_text(encoding="utf-8")).group(1))
    parts["hose from the radiator and the pump's inlet"] = loss(flow, get("coolant", "suction_bore"), entry + quarter * turn / 90, length) + loss(flow, inlet, 0.2 + 2 * quarter, 50)
    radiators, thermostat = get("coolant", "radiators"), get("coolant", "thermostat")
    fixed = sum(parts.values())
    parts |= {"radiators": radiators[1], "thermostat": thermostat[1]}
    return tuple(fixed * k + a + b for k, a, b in zip((0.8, 1, 1.3), radiators, thermostat)), parts, share


def water_pump(rpm, flow):
    """Pressure that the drawn water pump can raise at a crank speed, against the coolant flow it is asked for, l/min."""
    def drawn(part, pattern):
        return float(re.search(pattern, (ROOT / "model/source" / f"{part}.part.txt").read_text(encoding="utf-8")).group(1))
    across, vanes = drawn("water_pump_impeller", r"disc = circle\(d: ([\d.]+)\)"), drawn("water_pump_impeller", r"count: (\d+)")
    pipe, small = drawn("water_pump_front", r"inlet_bore = cut\(.*d: ([\d.]+), bend"), drawn("water_pump_gear", r"g = gear\((\d+)")
    ratio = drawn("timing_gear", r"g = gear\((\d+)") / drawn("lay_gear", r"g = gear\((\d+)") * drawn("lay_sprocket_left", r"w = gear\((\d+), module: 1\)") / small
    rim = math.pi * across / 1000 * rpm * ratio / 60
    slip = 1 - 0.63 * math.pi / vanes
    ideal = get("heat", "coolant_density") * rim ** 2 * slip / 1000          # kPa, straight vanes
    low, high = get("heat", "pump_efficiency")
    power = flow / 60000 * ideal * 1000
    lost, parts, share = coolant_circuit(flow)
    return [f"**Water pump.** It turns at {rpm * ratio:,.0f} rpm when the crank turns at {rpm:,.0f} rpm. The rim of its {across:g} mm impeller then moves at {rim:.1f} m/s. "
            f"With {vanes:.0f} straight vanes it could raise {ideal:.0f} kPa without losses, and between {low * ideal:.0f} and {high * ideal:.0f} kPa at a hydraulic efficiency of {low:.0%} to {high:.0%} (assumed). "
            f"The circuit is calculated to need {lost[1]:.0f} ({lost[0]:.0f} to {lost[2]:.0f}) kPa to pass {flow:.0f} l/min. The coolant enters through the {pipe:g} mm inlet at {flow / 60000 / (math.pi / 4 * (pipe / 1000) ** 2):.1f} m/s. "
            f"The impeller gives the coolant {power:.0f} W, which takes {power / (rpm * ratio * math.pi / 30):.2f} N m, before friction.", "",
            f"The pressure is lost in these places at {flow:.0f} l/min. The hoses from the pump to the barrels are drawn. The other hoses, the radiators and the thermostat are not chosen, so their figures are assumed. The range takes the calculated losses 20% lower to 30% higher (assumed).", "",
            *table(["Place", "kPa"], [[k, f"{v:.0f}"] for k, v in parts.items()] + [["**Whole circuit**", f"{sum(parts.values()):.0f}"]]),
            f"The front cylinder gets {share:.0%} of the flow and the rear cylinder {1 - share:.0%}.", ""]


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
    lines += water_pump(limit, 60 * cases[0][1]["coolant"][1] / (cp * rise))
    film, area, d_oil = get("heat", "air_film"), get("heat", "case_area") + get("heat", "tank_area"), get("heat", "oil_to_air")
    shed = [h * area * d_oil / 1000 for h in film]
    c70 = cases[2][1]
    gap = (c70["oil"][0] - shed[2], c70["oil"][1] - shed[1], c70["oil"][2] - shed[0])
    oil_cp, oil_rise = get("heat", "oil_heat"), get("heat", "oil_rise")
    lines += ["Oil account at 70 mph on the standard final drive, before the oil cooler. The cooler drawn gives its heat to the air, so it adds nothing to the coolant.", ""]
    lines += table(["Item", "kW"], [["Heat into the oil", spread(c70["oil"])], [f"Shed by the cases, covers and tank to the air, oil {d_oil} K hotter", spread(shed)],
                                    ["**Left over**, to go into the coolant or a cooler", spread(gap)]])
    lines += [f"Oil flow to carry the heat for a rise of {oil_rise} K: {60 * c70['oil'][1] / (oil_cp * oil_rise):.0f} l/min at 70 mph and "
              f"{60 * cases[0][1]['oil'][1] / (oil_cp * oil_rise):.0f} l/min at {limit:,.0f} rpm. A cooler for the middle figure must pass {1000 * gap[1] / d_oil:.0f} W/K to the air.", ""]

    lines += oil(c70, cases[0][1])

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


# ---------------------------------------------------------------- oil flow
def bearing_flow(diameter, lands, clearance, pressure, viscosity, eccentricity, half=False):
    """Steady flow out of the sides of a grooved plain bearing, litres a minute. The groove runs all round, or round the unloaded half only.

    `lands` holds the width of the plain surface on each side of the oil supply. Slot flow over each, with the clearance c (1 + e cos a) that a shaft pushed off centre leaves. mm, kPa and mPa s in.
    """
    e = eccentricity
    shape = math.pi + 6 * e + 1.5 * math.pi * e ** 2 + 4 / 3 * e ** 3 if half else 2 * math.pi + 3 * math.pi * e ** 2
    c = clearance / 1000
    return 60000 * sum(1 / x for x in lands) * diameter / 2 * c ** 3 * pressure * 1000 / (12 * viscosity / 1000) * shape


def jet_flow(bore, pressure):
    return 60000 * get("oil", "jet_flow") * math.pi / 4 * (bore / 1000) ** 2 * math.sqrt(2 * pressure * 1000 / get("oil", "density"))


def jet_valves(supply, viscosity, bearing, head):
    """What each piston jet valve gets and leaves, hot, with `supply` kPa in the clean gallery. Viscosity in mPa s.

    `bearing` and `head` are the l/min that one main bearing with its rod bearing, and one cylinder head, take through the same drillings. The two rear valves
    get their oil behind the left main bearing, and the front exhaust valve gets its oil from the front head's drilling.
    The oil holds each ball off its seat against the spring, so the pressure falls across the ball by at least the spring's force over the ball's area, however wide the way past it is.

    Returns for each valve: pressure before it, kPa lost at the ball, at the seat's hole and in the ways after it, pressure at the jets, and l/min from each jet.
    """
    ways, counts, heads, bore = get("oil", "jet_ways"), get("oil", "valve_jets"), get("oil", "valve_entry"), get("oil", "piston_jet")
    along = lambda name, flow: way_loss(*ways[name][:3], flow, viscosity / 1000, *ways[name][3:])
    square = 1 / jet_flow(bore, 1) ** 2            # kPa that a jet needs for each l/min squared
    share = lambda loss, flow: loss(max(flow, 1e-6)) / max(flow, 1e-6)         # a loss as kPa for each l/min, at this flow
    flows, found = {which: jet_flow(bore, supply / 2) for which in counts}, {}
    # Each valve in turn: its losses are written as kPa for each l/min at the last flows, which leaves a quadratic for its flow. In thick oil these
    # shares do not depend on the flow, so the rounds settle quickly there too.
    for _ in range(500):
        most = 0.0
        for which, count in counts.items():
            seat, room = (get("oil", ("pipe_" if which == "pipe" else "valve_") + k) for k in ("seat", "room"))
            ball, was = get("oil", "valve_balls")[which], flows[which]
            if which == "front exhaust":
                past, common = head, [lambda flow: along("front riser", flow)]
                shared = [past]
            else:
                other = "pipe" if which == "inlet" else "inlet"
                past = head + counts[other] * flows[other]
                common = [lambda flow: along("main feed", flow) + along("channel", flow), lambda flow: along("rear riser", flow)]
                shared = [bearing + past, past]
            hold = get("oil", "jet_opens") * get("oil", "valve_rise") * (seat / ball) ** 2
            beside = lambda flow: way_loss(1, 0, heads, flow, viscosity / 1000, math.pi / 4 * (room ** 2 - ball ** 2))
            at_seat, after = lambda flow: way_loss(seat, 0, heads, flow, viscosity / 1000), lambda flow: along(which, flow)
            slopes = [share(loss, base + count * was) for loss, base in zip(common, shared)]
            held = beside(count * was) < hold
            fixed = sum(slope * base for slope, base in zip(slopes, shared)) + (hold if held else 0)
            each = count * (sum(slopes) + share(at_seat, count * was) + share(after, count * was) + (0 if held else share(beside, count * was))) + share(lambda flow: along("shank", flow), was)
            spare = max(supply - fixed, 0.0)
            now = 2 * spare / (each + math.sqrt(each ** 2 + 4 * square * spare)) if spare else 0.0
            flows[which] = (was + now) / 2
            most = max(most, abs(now - was))
            before = supply - sum(loss(base + count * was) for loss, base in zip(common, shared))
            found[which] = before, max(hold, beside(count * was)), at_seat(count * was), after(count * was) + along("shank", was), square * was ** 2, was
        if most < 1e-6:
            break
    else:
        raise SystemExit("budgets.py: the flows to the piston jets do not settle")
    rear = head + counts["inlet"] * flows["inlet"] + counts["pipe"] * flows["pipe"]
    return found, supply - along("main feed", bearing + rear) - along("channel", bearing + rear)


def valve_spring(which):
    """The spring that shuts one piston jet valve: force shut in N, stiffness in N/mm, working coils, free length and length pressed solid in mm, and shear stress with the ball lifted in MPa."""
    wire, outside, shut = get("oil", "valve_spring")[which]
    seat, across = get("oil", "pipe_seat" if which == "pipe" else "valve_seat"), outside - wire
    force = get("oil", "jet_opens") * math.pi / 4 * seat ** 2 / 1000
    stiff = force * (get("oil", "valve_rise") - 1) / get("oil", "valve_lift")
    coils = get("oil", "wire")[0] * wire ** 4 / (8 * across ** 3 * stiff)
    index = across / wire
    curved = (4 * index - 1) / (4 * index - 4) + 0.615 / index                 # Wahl's factor for the wire's curve
    return force, stiff, coils, shut + force / stiff, (coils + 2) * wire, curved * 8 * force * get("oil", "valve_rise") * across / (math.pi * wire ** 3)


def piston_flow(pressure, viscosity, bearing, head):
    """Oil that all the piston jets take from a gallery at this pressure, l/min. Their valves are taken to open by the gallery's pressure."""
    if pressure < get("oil", "jet_opens"):
        return 0.0
    return sum(get("oil", "valve_jets")[which] * flow for which, (*_, flow) in jet_valves(pressure, viscosity, bearing, head)[0].items())


def bore_growth(which):
    """How much more the bearing's bore grows on the radius than its journal, mm, from cold to hot.

    A camshaft runs directly in the head. A crank or rod bearing is a steel shell pressed into its housing. As the housing outgrows the shell the
    press fit slackens and the shell springs back, so its bore grows less than the housing's. Thick-ring formulas; the shell is taken to stay pressed in.
    """
    warming, housing = 1e-6 * get("oil", "warming"), get("oil", f"{which}_housing") / 2
    steel, metal = get("oil", "journal_growth"), get("oil", "housing_growth")[which]
    if which == "cam":
        return (metal - steel) * warming * housing
    journal = get("oil", {"main": "main_journal", "rod": "crankpin"}[which]) / 2
    ring = get("oil", "housing_ring")[which] / 2
    (e_shell, v_shell), (e_ring, v_ring) = get("oil", "shell"), get("oil", "housing_stiffness")[which]
    hoop = housing ** 2 - journal ** 2
    give = housing / e_shell * ((housing ** 2 + journal ** 2) / hoop - v_shell) + housing / e_ring * ((ring ** 2 + housing ** 2) / (ring ** 2 - housing ** 2) + v_ring)
    return (metal - steel) * warming * housing / give * 2 * housing ** 2 * journal / e_shell / hoop


def head_flow(pressure, viscosity, rpm, hot=True):
    """Oil to one cylinder head, litres a minute, and the pressure left behind its jet, kPa.

    The feed drilling, the jet, and then the two camshaft journals and the spray holes side by side, all at the same pressure. Found by halving.
    """
    d, width, c = get("oil", "cam_journal"), get("oil", "cam_width"), clearance("cam", hot)
    bore, length = get("oil", "head_feed_bore"), get("oil", "head_feed_length")
    drop = lambda litres: 128 * viscosity / 1000 * length / 1000 * litres / 60000 / (math.pi * (bore / 1000) ** 4) / 1000
    low, high = 0.0, pressure
    for _ in range(40):
        behind = (low + high) / 2
        out = 2 * (bearing_flow(d, [width / 2] * 2, c, behind, viscosity, get("oil", "eccentricity"), True)
                   + 60000 * get("oil", "pumped") * d / 2 * c * width * 1e-9 * rpm / 120)
        out += get("oil", "spray_holes") * jet_flow(get("oil", "spray_hole"), behind)
        through = jet_flow(get("oil", "head_jet"), max(pressure - drop(out) - behind, 0))
        low, high = (behind, high) if through > out else (low, behind)
    return out, behind


def clearance(which, hot, cold=None):
    """Clearance on the radius, mm: as drawn, or `cold` in its place."""
    drawn = cold or (get("oil", "cam_housing") - get("oil", "cam_journal") if which == "cam" else get("oil", f"{which}_play")) / 2
    return drawn + bore_growth(which) if hot else drawn


def demand(pressure, viscosity, half, rpm, hot=True):
    e, rho, w = get("oil", "eccentricity"), get("oil", "density"), rpm * math.pi / 30
    pumped = lambda d, width, c, turns: 60000 * get("oil", "pumped") * d / 2 * c * width * 1e-9 * turns
    d, width, offset, groove = (get("oil", k) for k in ("main_journal", "main_width", "groove_offset", "groove_width"))
    lands = [(width - groove) / 2 - offset, (width - groove) / 2 + offset]
    c = clearance("main", hot)
    mains = 2 * (bearing_flow(d, lands, c, pressure, viscosity, e, half) + pumped(d, width - groove, c, rpm / 60))
    spin = rho * w ** 2 / 2 / 1000 * 1e-6       # kPa for each mm2 of radius squared
    journal = d / 2
    d, width = get("oil", "crankpin"), get("oil", "rod_width")
    out, rise = get("oil", "stroke") / 2, d / 2 * math.cos(math.radians(get("oil", "pin_lead")))
    outlet = (out + rise) ** 2 + (d / 2) ** 2 - rise ** 2      # square of the distance from the crank's axis to where the oil hole leaves the pin
    at_pin = pressure + spin * (outlet - journal ** 2)
    c = clearance("rod", hot)
    rods = 2 * (bearing_flow(d, [width / 2] * 2, c, at_pin, viscosity, e, True) + pumped(d, width, c, rpm / 60))
    heads = 2 * head_flow(pressure, viscosity, rpm, hot)[0]
    return dict(mains=mains, rods=rods, heads=heads, pistons=piston_flow(pressure, viscosity, (mains + rods) / 2, heads / 2))


def friction(re):
    """Darcy's friction factor of a smooth round pipe. Blasius's formula for turbulent flow starts at a Reynolds number of 4,000. From 2,300, where laminar flow ends, the factor rises to it in a straight line, so that the loss has no step."""
    smooth, rough = lambda x: 64 / x, lambda x: 0.316 / x ** 0.25
    if re <= 2300:
        return smooth(re)
    return rough(re) if re >= 4000 else smooth(2300) + (rough(4000) - smooth(2300)) * (re - 2300) / 1700


def way_loss(bore, length, entry, flow, viscosity, area=None):
    """Pressure lost in one oilway, kPa. mm, mm2, l/min and Pa s in; `entry` covers its entry, turns and exit. A way that is not round has its own area, and as its bore the round one with the same share of wall."""
    rho = get("oil", "density")
    v = flow / 60000 / ((area or math.pi / 4 * bore ** 2) * 1e-6)
    if not v:
        return 0.0
    re = rho * v * bore / 1000 / viscosity
    return (entry + friction(re) * length / bore) * rho * v ** 2 / 2 / 1000


def pipe_loss(name, length, flow, viscosity, entry=1.5):
    """Pressure lost in a round drilling, kPa. mm, l/min and Pa s in; `entry` covers its entry and exit."""
    return way_loss(get("oil", name), length, entry, flow, viscosity)


def pressure_side(speeds, deliver):
    """What the filter, its bypass, the relief valve and the scavenge sets must do."""
    end, rho, coef = len(speeds) - 1, get("oil", "density"), get("oil", "jet_flow")
    hot, freezing = get("oil", "film_viscosity")[1] / 1000, get("oil", "cold_viscosity")
    outer, inner, long = get("oil", "element_out"), get("oil", "element_in"), get("oil", "element_long") - get("oil", "element_ends")
    thick, ease = get("oil", "element_paper")
    folds = int(math.pi * inner / get("oil", "element_pleat"))
    paper = 2 * folds * (outer - inner) / 2 * long / 100          # cm2
    through = lambda flow, viscosity: flow / 60000 / (paper * 1e-4) * viscosity * thick / 1000 / ease / 1000
    lengths = {name: length for name, bore, length, _ in get("oil", "passages") if isinstance(bore, str) for name in [bore]}
    drills = lambda flow, viscosity: [pipe_loss(name, lengths[name], flow, viscosity) for name in ("filter_bore", "gallery_bore")]
    relief, bypass, efficiency = get("oil", "relief_opens"), get("oil", "bypass_opens"), get("oil", "pump_efficiency")
    idle, middle = speeds[0], speeds[1]
    at_flow, at_loss, power = get("oil", "cooler_way")
    around = lambda flow: at_loss * (flow / at_flow) ** power          # hot oil goes round the cooler; cold oil stays in the case

    def halve(low, high, short):
        for _ in range(30):
            at = (low + high) / 2
            low, high = (at, high) if short(at) else (low, at)
        return low

    def settle(viscosity, i, bypassed):
        """What each group takes, l/min, the four losses on the way, the pressure left, kPa, and the relief valve's spill, at speed number i.

        The pump holds the relief valve's setting, or less if the engine can take all that it delivers. Thick oil hardly leaks back through the pump.
        """
        supply, opens = deliver[i] if viscosity == hot else deliver[i] / efficiency, get("oil", "jet_opens")

        def losses(flow):
            first, last = drills(flow, viscosity)
            element = through(flow, viscosity)
            return first, min(element, bypass) if bypassed else element, around(flow) if viscosity == hot else 0.0, last

        def taken(left):
            return demand(left, 1000 * viscosity, True, speeds[i], hot=viscosity == hot)

        def at_pump(pressure):
            left = halve(0.0, pressure, lambda x: x + sum(losses(sum(taken(x).values()))) < pressure)
            parts = taken(left)
            if abs(left - opens) < 0.01:          # the piston jets' valves are part open, and hold their opening pressure
                left, parts = opens, taken(opens - 0.01)
                shut = sum(parts.values())
                parts["pistons"] = halve(0.0, 100.0, lambda q: opens + sum(losses(shut + q)) < pressure)
            return parts, left

        pressure = relief
        if sum(at_pump(relief)[0].values()) > supply:
            pressure = halve(0.0, relief, lambda p: sum(at_pump(p)[0].values()) < supply)
        parts, left = at_pump(pressure)
        flow = sum(parts.values())
        return parts, losses(flow), left, max(supply - flow, 0.0)

    states = [(f"Hot, {speeds[end]:,.0f} rpm, no bypass", hot, end, False), (f"Near 0 °C, {idle:,.0f} rpm, no bypass", freezing, 0, False),
              (f"Near 0 °C, {middle:,.0f} rpm, no bypass", freezing, 1, False), (f"Near 0 °C, {middle:,.0f} rpm, with a bypass", freezing, 1, True)]
    solved = [settle(*state) for _, *state in states]
    rows = [[state[0], f"{sum(parts.values()):.2f}", *(f"{x:.0f}" for x in (*lost, left))] for state, (parts, lost, left, _) in zip(states, solved)]
    lines = [f"**Between the pump and the bearings.** Pressures in kPa. The relief valve sits before the filter: it holds {relief:.0f} kPa at the pump and spills what the engine does not take. The filter element is new.", ""]
    lines += table(["State", "Flow to the bearings, heads and piston jets, l/min", "Lost, pump to filter", "Lost in the filter element", "Lost on the way round the cooler, without its core", "Lost in the clean gallery", "Left for the bearings"], rows)
    hole = lambda flow, pressure: math.sqrt(4 / math.pi * flow / 60000 / coef / math.sqrt(2 * pressure * 1000 / rho) * 1e6)
    low, high = get("oil", "element_usual")
    most_hot, *cold = (left for _, _, left, _ in solved)
    through_cold = solved[2][1][1]
    use = [settle(hot, i, True) for i in range(len(speeds))]
    lines += [f"With hot oil at the rev limit the bearings get about {most_hot:.0f} kPa, so the {get('oil', 'pressure')[end]} kPa used above can be had. "
              f"With oil near 0 °C the thick oil leaks out of the bearings slowly, so they still get at least {min(cold):.0f} kPa through the {get('oil', 'filter_bore'):g} mm drilling. The piston jets open at {get('oil', 'jet_opens'):g} kPa and take what is left over. Their flow is worked out as if the oil were thin, so it is too high for cold oil, and so are the losses in the table.", "",
              f"**The filter needs a bypass because it can block.** The element drawn has about {paper:.0f} cm² of paper, and a blocked element would stop the oil to every bearing. With oil near 0 °C a new element loses {through_cold:.0f} kPa, so "
              f"{'the bypass opens then too, and part of the oil passes unfiltered until it warms' if through_cold > bypass else 'the bypass stays shut'}. The bearings would keep at least {min(cold):.0f} kPa without it. "
              f"A valve that opens at {bypass} kPa across the element needs a port of at least {hole(deliver[end], bypass):.1f} mm to pass the pump's whole delivery when hot.", "",
              f"**The filter works hard for its size.** At the rev limit each cm² of paper passes {sum(use[end][0].values()) / paper:.2f} l/min, against {low} to {high} in usual car filters. A longer element would last longer; this one should be changed at every oil change.", ""]
    jets, behind = [], []
    for i in (1, end):
        parts, supply = use[i][0], use[i][2]
        found, left = jet_valves(supply, 1000 * hot, (parts["mains"] + parts["rods"]) / 2, parts["heads"] / 2)
        behind.append((speeds[i], supply, left))
        jets += [[f"{speeds[i]:,.0f}", which.capitalize(), str(get("oil", "valve_jets")[which]), *(f"{x:.0f}" for x in kpa), f"{flow:.2f}"] for which, (*kpa, flow) in found.items()]
    lines += ["", f"**Pressure at the piston jets.** The jets' holes are {get('oil', 'piston_jet'):g} mm. The drillings that lead to the jets take part of the gallery's pressure. The sprung balls take another part even when they are open, because the oil has to hold the springs back. "
              "Hot oil. The losses at entries, turns, balls and seats are assumed. Pressures in kPa.", ""]
    lines += table(["Speed, rpm", "Valve", "Jets it feeds", "Before the valve", "Lost at the ball", "Lost at the seat's hole", "Lost after the valve", "Left at the jets", "Oil from each jet, l/min"], jets)
    lines += ["", "The oil for the rear valves and the rear cylinder head passes behind the left main bearing's shell. The pressure there is " + " and ".join(f"{left:.0f} of the gallery's {supply:.0f} kPa at {n:,.0f} rpm" for n, supply, left in behind) + ".", ""]
    most_shear = get("oil", "wire")[1] * get("oil", "wire")[2]
    lines += ["", f"Each spring opens its valve at {get('oil', 'jet_opens')} kPa and lets the ball lift by {get('oil', 'valve_lift')} mm. It has to keep that lift before its coils touch, and stay under a shear stress of about {most_shear:.0f} MPa (recalled for spring wire).", ""]
    springs = []
    for which in get("oil", "valve_jets"):
        (wire, outside, shut), (force, stiff, coils, free, solid, shear) = get("oil", "valve_spring")[which], valve_spring(which)
        assert shut - solid >= get("oil", "valve_lift") and shear < most_shear, which + ": the valve's spring does not fit"
        springs.append([which.capitalize(), f"{wire} x {outside}", f"{coils:.1f}", f"{free:.1f}", f"{shut}", f"{solid:.1f}", f"{force:.2f}", f"{stiff:.2f}", f"{shear:.0f}"])
    lines += table(["Valve", "Wire x outside, mm", "Working coils", "Free length, mm", "Length with the ball shut, mm", "Length pressed solid, mm", "Force shut, N", "Stiffness, N/mm", "Shear stress, ball lifted, MPa"], springs) + [""]
    spare = use[end][3]
    most = deliver[end] / efficiency
    lines += [f"**Relief valve.** At the rev limit it has to spill {spare:.1f} l/min of hot oil. With cold oil and the engine revved it may have to spill nearly all the pump sweeps, {most:.0f} l/min, which needs a port of at least "
              f"{hole(most, relief * get('oil', 'relief_rise')):.1f} mm. The drawn cartridge, M{get('oil', 'relief_thread'):g} with a nose {get('oil', 'relief_nose'):g} mm across, has room for that. "
              f"The oil goes back to the pump's inlet through a passage of {get('oil', 'relief_bore'):g} mm bore, which loses {pipe_loss('relief_bore', get('oil', 'relief_run'), spare, hot):.0f} kPa with hot oil. With oil near 0 °C and all the oil spilled at the rev limit it would lose {pipe_loss('relief_bore', get('oil', 'relief_run'), most, freezing):.0f} kPa, "
              "and the pressure at the pump would rise by as much.", ""]
    share, scav = get("oil", "spill_share"), get("oil", "scavenge")
    tip, root, plate, end_plate = get("oil", "rotor")
    plates = 3 * plate + end_plate
    per_mm = get("oil", "rotor_sweep")

    def entering(i):
        """Oil that each rotor set has to move at speed number i, l/min."""
        parts = use[i][0]
        mains, heads = parts["mains"] / 2, parts["heads"] / 2
        side = mains * share + heads
        return {"Feed": deliver[i], "Crank chamber": 2 * mains * (1 - share) + parts["rods"] + parts["pistons"], "Alternator chest": side, "Clutch chest": side}

    origin = {"Feed": "from the tank", "Crank chamber": "half of the main bearings' oil, the rod bearings, the piston jets", "Alternator chest": "a quarter of the main bearings' oil, the rear head",
              "Clutch chest": "a quarter of the main bearings' oil, the front head"}
    sets = []
    for name in origin:
        sweeps = [(1000 * entering(i)[name] * (1 if name == "Feed" else scav) / (n * get("oil", "pump_ratio")) / efficiency, n, entering(i)[name]) for i, n in enumerate(speeds)]
        sets.append((name, *max(sweeps)))
    lines += [f"**The pump's four rotor sets.** Each set is sized at the speed that asks most of it for each turn, from the four speeds above. Each scavenge set is taken to sweep {scav} times its oil, because it also draws air.", ""]
    lines += table(["Set", "Where the oil comes from", "Speed that sets the size, rpm", "Oil at that speed, l/min", "Sweep needed, cm³ a turn", "Rotor width needed, mm", "Width drawn, mm", "Sweep drawn, cm³ a turn"], [[n, origin[n], f"{rpm:,.0f}", f"{q:.1f}", f"{v:.2f}", f"{v / per_mm:.1f}", f"{get('oil', 'drawn_rotors')[n]:.1f}", f"{get('oil', 'drawn_rotors')[n] * per_mm:.2f}"] for n, v, rpm, q in sets])
    # With cold oil the ways to the scavenge sets decide how much they can draw
    rows, frozen = [], solved[1][0]
    side = frozen["mains"] / 2 * share + frozen["heads"] / 2
    arrives = {"Crank chamber": frozen["mains"] * (1 - share) + frozen["rods"] + frozen["pistons"], "Alternator chest": side, "Clutch chest": side}
    for name, way in get("oil", "scavenge_ways").items():
        each = sum(128 * freezing * length / 1000 / math.pi / (bore / 1000) ** 4 for bore, length in way) / 60000 / 1000      # kPa for each l/min
        full = get("oil", "drawn_rotors")[name] * per_mm * idle * get("oil", "pump_ratio") / 1000
        rows.append([name, f"{arrives[name]:.2f}", f"{each * arrives[name]:.0f}", f"{full:.1f}", f"{each * full:.0f}", f"{get('oil', 'suction_limit') / each:.1f}"])
    lines += [f"**Filling the scavenge sets with oil near 0 °C.** At {idle:,.0f} rpm and {freezing * 1000:,.0f} mPa s. The oil that arrives needs little pressure. A set that had to fill with nothing but oil, for example just after a start with oil standing in the chest, needs more. The last column is the oil that {get('oil', 'suction_limit')} kPa would push into the set (assumed limit).", ""]
    lines += table(["Set", "Oil that arrives, l/min", "Pressure needed for it, kPa", "Oil to fill the set, l/min", "Pressure needed for that, kPa", "Oil at the limit, l/min"], rows)
    cold_spill = []
    for i, n in enumerate(speeds):
        spill = settle(freezing, i, True)[3]
        cold_spill.append((1000 * scav * spill / (n * get("oil", "pump_ratio")), n, spill))
    worst, rpm, spill_cold = max(cold_spill)
    widths = sum(v for _, v, *_ in sets) / per_mm
    body, snout, across = get("oil", "pump_body"), get("oil", "pump_snout"), get("oil", "pump_body_d")
    outer_rotor, off = get("oil", "outer_rotor"), (tip - root) / 4
    lines += [f"**The relief valve spills into the pump's inlet, and not into the clutch chest.** With oil near 0 °C the valve spills {spill_cold:.1f} l/min at {rpm:,.0f} rpm, because thick oil hardly leaks back through the pump and the bearings take little. If that oil fell into the clutch chest, as first drawn, the chest's set would have to sweep {worst:.2f} cm³ a turn in place of {sets[-1][1]:.2f}, or the chest would fill.", "",
              f"**Length of the pump.** The widths are for an inner rotor {tip} mm across its tips and {root} mm across its roots. The four sets are {widths:.1f} mm wide in all, and three plates of {plate} mm and the body's inner end of {end_plate} mm bring that to {widths + plates:.1f} mm. The drawn body is {body:g} mm long{'' if body >= widths + plates - 0.05 else ', which is too short'}, and its snout, {snout:g} mm thick, is the fifth plate. "
              f"The outer rotors turn {off:.2f} mm off the shaft's axis. The body stands off it by as much, so a {outer_rotor:g} mm outer rotor leaves {(across - outer_rotor) / 2:g} mm of wall. The drawn rotors sweep {per_mm:.3f} cm³ a turn for each mm of width (calculated from their shapes).", ""]
    return lines


def oil(cruise, full):
    """The oil account at idle, a middle speed, the 70 mph running point and the rev limit; the last two are cases of the heat table."""
    speeds = [get("electrical", "idle_speed"), get("oil", "middle_speed"), cruise["rpm"], full["rpm"]]
    pressures, visc = get("oil", "pressure"), get("oil", "film_viscosity")
    rise, cp, rho = get("heat", "oil_rise"), get("heat", "oil_heat"), get("oil", "density")
    carry = lambda c: 60 * c["oil"][1] / (cp * rise)
    heat_flow = [carry(cruise), carry(full)]
    use = [demand(p, visc[1], True, n) for n, p in zip(speeds, pressures)]
    total = [sum(u.values()) for u in use]
    names = {"mains": "Two main bearings, groove in the upper half", "rods": "Two rod bearings", "heads": "Two cylinder heads, each through its jet", "pistons": "Four piston jets, two for each piston"}
    lines = ["## Oil flow", "", "What the bearings and jets would take from the pump, with the oil hot. Litres a minute.", ""]
    heads = ["Idle", "Middle", "70 mph", "Rev limit"]
    rows = [[label] + [f"{u[k]:.1f}" for u in use] for k, label in names.items()]
    rows += [["**Sum**"] + [f"**{t:.1f}**" for t in total], ["Flow to carry the heat for a rise of " f"{rise} K", "", "", f"{heat_flow[0]:.1f}", f"{heat_flow[1]:.1f}"]]
    lines += table(["Where it goes"] + [f"{h}, {n:,.0f} rpm, {p} kPa" for h, n, p in zip(heads, speeds, pressures)], rows)
    end = len(speeds) - 1
    behind = [head_flow(p, visc[1], n)[1] for n, p in zip(speeds, pressures)]
    lines += [f"In each head the oil passes a {get('oil', 'head_jet'):g} mm jet, then feeds two camshaft bearings and {get('oil', 'spray_holes')} spray holes of {get('oil', 'spray_hole'):g} mm. The pressure left behind the jet is {', '.join(f'{b:.0f}' for b in behind[:-1])} and {behind[-1]:.0f} kPa at the four speeds.", ""]
    thin, thick = (sum(demand(pressures[end], v, True, speeds[end]).values()) for v in (visc[0], visc[2]))
    ring = demand(pressures[end], visc[1], False, speeds[end])["mains"]
    cold_c, hot_c = (1000 * clearance("main", h) for h in (False, True))
    loose = 1000 * (get("oil", "housing_growth")["main"] - get("oil", "journal_growth")) * 1e-6 * get("oil", "warming") * get("oil", "main_housing") / 2
    drawn = demand(pressures[end], visc[1], True, speeds[end], hot=False)["mains"]
    lines += [f"The piston jets are taken to have a sprung ball that shuts them below {get('oil', 'jet_opens')} kPa, so they take nothing at idle.", ""]
    lines += [f"At the rev limit the sum is {thin:.1f} l/min with thin oil ({visc[0]} mPa s) and {thick:.1f} with thick ({visc[2]}). With the groove all round, as first drawn, the main bearings would take {ring:.1f} l/min instead of {use[end]["mains"]:.1f}.", "",
              f"**The main bearing clearance grows as the engine warms**, from {cold_c:.0f} µm as drawn to about {hot_c:.0f} µm on the radius, because the aluminium case grows more than the steel shells and crank. That takes their oil from {drawn:.1f} to {use[end]['mains']:.1f} l/min. "
              f"The shells are drawn {get('oil', 'main_press'):.3f} mm larger than their bore, which is meant to keep them held when the case is warm: without that they would be loose by {loose:.0f} µm on the radius.", "",
              f"If the oil had only the flow that the bearings and jets take at the rev limit, it would warm by {rise * heat_flow[1] / total[end]:.0f} K on its way through instead of {rise}.", ""]
    ratio, eff = get("oil", "pump_ratio"), get("oil", "pump_efficiency")
    need = max(heat_flow[1] / speeds[end], heat_flow[0] / speeds[2], *(t / n for t, n in zip(total, speeds)))
    size = 1000 * need / ratio / eff
    by_speed = lambda n: size * n * ratio * eff / 1000
    deliver = [by_speed(n) for n in speeds]
    lines += ["Pump that covers both the heat and the bearings at every speed above:", ""]
    lines += table(["Item", *heads], [["Feed pump delivery, l/min"] + [f"{d:.1f}" for d in deliver], ["Taken by the bearings and jets"] + [f"{t:.1f}" for t in total],
                                      ["Left to go over the relief valve or through a cooler"] + [f"{abs(d - t):.1f}" for d, t in zip(deliver, total)]])
    scav = get("oil", "scavenge")
    lines += [f"Feed displacement **{size:.1f} cm³ a turn** of the pump, and scavenge displacement about {scav * size:.1f} cm³. The four rotor sets below share this out. Their widths fit the drawn pump body.", ""]
    lines += ["Speed of the oil in the drilled passages at the rev limit, and the pressure lost in the suction passages:", ""]
    rows, cold = [], get("oil", "cold_viscosity")
    for name, bore, length, side in get("oil", "passages"):
        width, height = [get("oil", name) for name in bore] if isinstance(bore, list) else [get("oil", bore)] * 2
        area = width * height * (1 if width != height else math.pi / 4)
        bore = 2 * width * height / (width + height)        # of a slot, the round bore that has the same share of wall
        extra = 1 if side == "feed" else scav     # the scavenge side carries the same oil, mixed with air
        q, mixed = deliver[end] * extra, rho / extra
        v = q / 60000 / (area * 1e-6)
        re = mixed * v * bore / 1000 / (visc[2] / 1000)
        hot = (1.5 + friction(re) * length / bore) * mixed * v ** 2 / 2 / 1000
        q_cold = deliver[0] / 60000       # oil alone
        freezing = 32 * cold * length / 1000 * q_cold / (area * 1e-6) / (bore / 1000) ** 2 / 1000
        suction = "suction" in name
        rows.append([name, f"{bore:g}" if width == height else f"{width:g} x {height:g}", f"{q:.0f}", f"{v:.1f}", f"{hot:.0f}" if suction else "", f"{freezing:.0f}" if suction else ""])
    # the scavenge rotors draw through the well's strainer before the drilling. Its holes are short, so only the speed in them counts
    q, mixed = deliver[end] * scav, rho / scav
    v = q / 60000 / (get("oil", "well_strainer") * 1e-6)
    rows.append(["Strainer in the well (suction)", f"{get('oil', 'well_strainer'):g} mm² of holes", f"{q:.0f}", f"{v:.1f}", f"{mixed * (v / get('oil', 'jet_flow')) ** 2 / 2 / 1000:.0f}", ""])
    lines += table(["Passage", "Bore or slot, mm", "Flow with any air, l/min", "Speed, m/s", "Loss hot, kPa", "Loss at idle speed with the oil near 0 °C, kPa"], rows)
    lines += ["Outside air can push with about 100 kPa at most, and a pump stops filling well before that. A suction passage that asks for more is too small.", ""]
    lines += pressure_side(speeds, deliver)
    d = get("oil", "main_journal")
    lift = rho * (speeds[end] * math.pi / 30) ** 2 / 2 / 1000 * 1e-6 * (d / 2) ** 2
    lines += [f"The rod bearings are fed through the main journals. The oil has to be pushed in from the journal's surface to the middle of the crank against its own spin, which takes {lift:.0f} kPa at {speeds[end]:,.0f} rpm. "
              "Main bearing pressure must stay above that at the rev limit, or the rod bearings get no oil.", ""]
    return lines


# ---------------------------------------------------------------- electrical charge
def electrical_loads():
    """Each load at the rev limit and at idle, W, and their sums: low, middle and high."""
    volts, ohms = get("electrical", "volts"), get("electrical", "injector_ohms")
    spark, idle = get("electrical", "spark_energy"), get("electrical", "idle_speed")
    limit = float(cy.value(CYL["engines"]["custom"]["speeds"], "speeds")[-1])
    loads, on = get("electrical", "loads"), 2 * volts ** 2 / ohms
    fast = [("Injectors", *[on * get("fuel", "duty")] * 3), ("Ignition coils", *[s * 2 * limit / 120 for s in spark])] + [tuple(r) for r in loads]
    slow = [("Injectors", *[on * 0.05] * 3), ("Ignition coils", *[s * 2 * idle / 120 for s in spark])] + [tuple(r) for r in loads if r[0] != "Battery charging"]
    total = lambda rows: [sum(r[i] for r in rows) for i in (1, 2, 3)]
    return fast, slow, total(fast), total(slow)


def electrical():
    fast, slow, a, b = electrical_loads()
    limit, idle = float(cy.value(CYL["engines"]["custom"]["speeds"], "speeds")[-1]), get("electrical", "idle_speed")
    gives = [get("electrical", k) for k in ("generator", "generator_idle")]
    fan = next(r for r in fast if r[0] == "Radiator fan")
    lines = ["## Electrical charge", ""]
    lines += table(["Load", f"At {limit:,.0f} rpm, W", f"At idle, {idle:,} rpm, W"],
                   [[r[0], spread(r[1:], 0), next((spread(s[1:], 0) for s in slow if s[0] == r[0]), "left out")] for r in fast]
                   + [["**All together**", f"**{spread(a, 0)}**", f"**{spread(b, 0)}**"],
                      ["Without the fan", spread([x - y for x, y in zip(a, fan[1:])], 0), spread([x - y for x, y in zip(b, fan[1:])], 0)],
                      ["Most that the generator gives, `tools/alternator`", *(spread(g, 0) for g in gives)]])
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
