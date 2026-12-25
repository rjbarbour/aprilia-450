#!/usr/bin/env python3
"""Least oil film in the rod bearings of both engines, in the sport and adventure tunings (issue #196).

The loads come from tools/cylinder and tools/cranktrain, on the full-throttle curve of tools/loadcases and at the steady
70 mph of tools/tunings. film.py follows the crankpin through its clearance over the 720 degree cycle. The oil's temperature
in the film comes from a heat balance: the bearing's own friction warms the oil that flows through it.

Run from the repository root:
    python3 tools/rodfilm/rodfilm.py          writes results.md beside this script
    python3 tools/rodfilm/rodfilm.py --check  the comparison with published figures only
Needs what tools/cylinder needs. Every result is calculated from inputs whose status is given in the inputs files, most of them
assumed, and from uncalibrated pressures. Nothing has been built or tested.
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools" / t) for t in ("strength/crank", "tunings", "budgets", "loadcases", "duty", "modified", "cranktrain", "cylinder")]
import bearing_loads as bl  # noqa: E402
import film  # noqa: E402
import rod_loads  # noqa: E402
import shaped  # noqa: E402

SPEC = json.loads((HERE / "inputs.json").read_text())
OIL = {k: bl.value(v, k) for k, v in SPEC["oil"].items()}
WANTED, FLOOR = (bl.value(SPEC["limits"][k], k) for k in ("wanted", "floor"))
N = bl.N


def thickness(at_40, at_100, celsius):
    """Kinematic viscosity, mm2/s, by the Walther equation of ASTM D341."""
    f = lambda v: math.log10(math.log10(v + 0.7))  # noqa: E731
    t = lambda c: math.log10(c + 273.15)  # noqa: E731
    slope = (f(at_40) - f(at_100)) / (t(100) - t(40))
    return 10 ** 10 ** (f(at_100) - slope * (t(celsius) - t(100))) - 0.7


def density(celsius):
    return OIL["density_20"] - OIL["density_fall"] * (celsius - 20)


def unsheared(celsius):
    return thickness(OIL["viscosity_40"], OIL["viscosity_100"], celsius) * density(celsius) / 1000


def viscosity(celsius):
    """Of the oil in the film, mPa s. The loss of thickness at high shear rate is known at 150 C and taken as the same share at every temperature."""
    return unsheared(celsius) * OIL["sheared_150"] / unsheared(150)


# ---------------------------------------------------------------- comparison with published figures
def checks():
    out, good = [], True
    narrow = 0.05                       # width over diameter: narrow enough for the short-bearing formula
    size, turn = film.grid(narrow)
    gaps = [film.look_up(size, turn, (i + 1) / 10, math.radians(float(a)))[0] * 4 * narrow * narrow ** 2 / v - 1
            for a, row in bl.value(SPEC["table_3_1"], "table_3_1").items() for i, v in enumerate(row)]
    good &= max(map(abs, gaps)) < 0.03
    out += ["### Mobility of a very narrow bearing", "", f"Clayton's table 3.1 (1990) gives {len(gaps)} values that can be compared, for loads at 10° to 160° from the direction in which the shaft is off centre. "
            f"The values here differ from them by {min(gaps):+.1%} to {max(gaps):+.1%}.", ""]
    h = {k: bl.value(v, k) for k, v in SPEC["hydra"].items()}
    loads = list(csv.DictReader((HERE / "hydra-loads.csv").open()))
    at = np.arange(0, N + 1, 10)
    rows, ratios = [], []
    for rpm, play, celsius, published in h["cases"]:
        z = np.array([float(r[f"{rpm}_N"]) * np.exp(1j * math.radians(float(r[f"{rpm}_deg"]))) for r in loads])
        z = np.r_[z, z[0]] / 2          # each land carries half
        push = np.interp(np.arange(N), at, z.real) + 1j * np.interp(np.arange(N), at, z.imag)
        mu = thickness(h["viscosity_40"], h["viscosity_100"], celsius) * (h["density_15"] - OIL["density_fall"] * (celsius - 15)) / 1e6
        b = film.Bearing(h["diameter"] / 2e3, h["land"] / 1e3, play / 2e6)
        least, where = b.least(b.orbit(push, rpm * math.pi / 30, mu)[0])
        ratios.append(least / published)
        rows.append([f"{rpm:,}", str(play), f"{celsius:g}", f"{mu * 1e3:.1f}", f"{published:.2f}", f"{least:.2f}", f"{ratios[-1] - 1:+.0%}"])
    good &= 0.8 < min(ratios) and max(ratios) < 1.05
    out += ["### Least film over a whole engine cycle", "", "Front main bearing of a Ricardo Hydra single-cylinder research engine at 15 N m, from the same thesis. It tabulates the load every 10° and plots the least film calculated by the mobility method. "
            "The published figures are calculated, not measured.", ""]
    out += table(["rpm", "Clearance on the diameter, µm", "Oil, °C", "Viscosity, mPa·s", "Published least film, µm", "Here, µm", "Difference"], rows)
    out += [f"The films here are {1 - max(ratios):.0%} to {1 - min(ratios):.0%} thinner than the published ones. The cause was not found. The thesis uses curve fits for the mobility and does not state every step, and its films and temperatures had to be read from graphs.", ""]
    # a finer step must not change the answer
    fine = b.least(b.orbit(push, rpm * math.pi / 30, mu, steps=80)[0])[0]
    good &= abs(fine / least - 1) < 1e-3
    out += ["Following the shaft in steps a quarter as long changes the last film above by less than 0.1%.", ""]
    return good, out


# ---------------------------------------------------------------- the engines
class Rod:
    """One engine's rod bearing. The two rods of an engine see the same load, each after its own firing, so one is worked out."""

    def __init__(self, train, geometry, width, clearance):
        self.train, self.radius, self.width, self.clearance = train, geometry["pin_d"] / 2e3, width / 1e3, clearance

    def solve(self, pressure, rpm, supply=None, viscosity_now=None, clearance=None):
        """Least film and what goes with it, for oil that arrives at `supply` degrees C, or for a given viscosity in mPa s."""
        w = rpm * math.pi / 30
        c = clearance or self.clearance
        b = film.Bearing(self.radius, self.width, c / 1e6)
        push = self.train.loads(pressure, rpm)["rod"][0]
        front = self.train.cyl[0]
        swing = bl.rate(-front["lean"]) * w                          # turning speed of the rod, and so of the shell
        run = lambda mu: b.orbit(-push, w, mu / 1e3, swing)  # noqa: E731  the rod pushes the pin, so the pin sits off centre against the push
        celsius, warmed = None, 0.0
        if viscosity_now is None:
            lo, hi = supply, supply + 120.0                          # warming by friction falls as the oil thins, so halving finds the balance
            for _ in range(14):
                celsius = (lo + hi) / 2
                _, heat = run(viscosity(celsius))
                warmed = heat.mean() / (oil_flow(rpm, viscosity(celsius), c, self) / 60000 * density(celsius) * HEAT_CAPACITY)
                lo, hi = (celsius, hi) if supply + warmed > celsius else (lo, celsius)
            if hi > supply + 119:
                raise SystemExit(f"no heat balance at {rpm} rpm")
            viscosity_now = viscosity(celsius)
        place, heat = run(viscosity_now)
        least, where = b.least(place)
        gap = (1 - np.abs(place)) * c
        return dict(least=least, where=where, celsius=celsius, mu=viscosity_now, heat=heat.mean(), thin=float((gap < WANTED).mean()), places=by_place(place, self.train.pin, c), load=np.abs(push).max() / (4e6 * self.radius * self.width / 2))


def bending(rod, geometry, piston, pressure, rpm, mu, stiffer=1.0):
    """The film round the custom rod's bore, um, and its pressure, MPa, with the rod bending. Angles are in the rod's own axes, from the joint toward the small end."""
    w, front = rpm * math.pi / 30, rod.train.cyl[0]
    bore = shaped.Bore(json.loads((HERE / "bore-shape.json").read_text()), stiffer)
    loads, _ = rod_loads.histories(pressure, rpm, bore.rod["mass"], bore.rod["middle"], bore.rod["inertia"], piston / 1e6, geometry["rod"], geometry["stroke"] / 2, math.pi / 4 * geometry["bore"] ** 2)
    push = -rod.train.loads(pressure, rpm)["rod"][0] / (front["u"] * front["along"])          # the pin on the rod; real part along the rod
    spin = -w * (1 + bl.rate(front["lean"]))                                                 # rod_loads turns the crank from the small end toward +y
    films, middle, own = bore.film(loads, np.c_[push.imag, push.real], spin, rpm, rod.radius * 1e3, rod.width * 1e3, rod.clearance / 1e3, mu * 1e-9)
    return films * 1e3, middle, own @ bore.waves * 1e3


OLD = 61              # degrees: the two oil holes in the crankpin before D-66 stood this far either side of the outward end of the throw
ROUNDING = 1.6        # mm added to a hole's diameter by its 1 mm rounded mouth, measured where the rounding is 0.02 mm deep


def at_crankpin(rpm, rod, angle=None):
    """Oil pressure in the drilling at the crankpin's surface, kPa: the bearings' supply, less what it takes to push the oil to the middle of the crank, plus what it gains on the way out to the pin."""
    speeds = [budgets.get("electrical", "idle_speed"), budgets.get("oil", "middle_speed"), CRUISE]
    pressure = float(np.interp(rpm, speeds, budgets.get("oil", "pressure")[:3]))
    spin = budgets.get("oil", "density") * (rpm * math.pi / 30) ** 2 / 2 / 1000 * 1e-6
    throw, pin, lead = budgets.get("oil", "stroke") / 2, rod.radius * 1e3, math.radians(HOLE if angle is None else angle)
    outlet = throw ** 2 + pin ** 2 + 2 * throw * pin * math.cos(lead)              # square of the distance from the crank's axis to the hole's mouth
    return pressure + spin * (outlet - (budgets.get("oil", "main_journal") / 2) ** 2)


def hole_supply(rod, films, inside, rpm, mu, angle, bore):
    """Oil that one hole in the crankpin can push into the film, l/min, at each degree, and the film's pressure over the hole, MPa.

    `films` and `inside` come from bending(). `angle` is the hole's place on the pin in degrees from the outward end of the throw, positive the way
    the crank turns, and `bore` the diameter of its rounded mouth in mm. The oil spreads from the hole through the gap found there to both edges of the bearing, which
    are at ambient pressure. Where the film's pressure is above the drilling's, oil goes back into the hole and the figure is negative."""
    front, around = rod.train.cyl[0], shaped.AROUND
    pin = math.pi / 2 - np.radians(np.arange(N)) - front["lean"]                 # the throw's outward end in the rod's axes
    spot = np.rint((pin - math.radians(angle)) * around / (2 * math.pi)).astype(int) % around
    gap, film_pressure = films[np.arange(N), spot] / 1e6, inside[np.arange(N), spot]
    spread = -math.log(math.tan(math.pi * bore / 4e3 / rod.width))               # a round source midway between two open edges
    return math.pi * gap ** 3 * (at_crankpin(rpm, rod, angle) * 1e3 - film_pressure * 1e6) / (6 * mu / 1e3 * spread) * 60000, film_pressure


def side_leak(rod, films, inside, mu):
    """Oil that the film's own pressure pushes out of the two sides of the bearing, l/min, at each degree. Across the width the pressure is taken as a parabola, as in a short bearing."""
    slope = 4 * inside * 1e6 / rod.width
    return 2 * ((films / 1e6) ** 3 / (12 * mu / 1e3) * slope).sum(1) * rod.radius * 2 * math.pi / shaped.AROUND * 60000


def oil_flow(rpm, mu, clearance, rod):
    """Oil through one rod bearing, l/min, from the sums of tools/budgets, at the oil pressure that tool takes at this speed."""
    d, width, c = rod.radius * 2e3, rod.width * 1e3, clearance / 1e3
    return budgets.bearing_flow(d, [width / 2] * 2, c, at_crankpin(rpm, rod), mu, budgets.get("oil", "eccentricity"), True) + 60000 * budgets.get("oil", "pumped") * d / 2 * c * width * 1e-9 * rpm / 60


def by_place(place, pin, clearance):
    """Least film while the thinnest spot lies in each 30 degree sector of the pin; sectors run from the outward end of the throw, positive the way the crank turns."""
    spot, gap = np.degrees(np.angle(place / pin)), (1 - np.abs(place)) * clearance
    return {s: (float(gap[(spot >= s) & (spot < s + 30)].min()) if ((spot >= s) & (spot < s + 30)).any() else None) for s in range(-180, 180, 30)}


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


def um(x):
    return f"{x:.1f}"


def main():
    good, compared = checks()
    print("\n".join(compared))
    if not good:
        raise SystemExit("the method does not agree with the published figures; nothing written")
    if "--check" in sys.argv:
        return
    global budgets, CRUISE, HEAT_CAPACITY, HOLE
    import budgets
    import cylinder as cy
    import duty
    import loadcases as lc
    import modified as mod
    import tunings as tn

    HEAT_CAPACITY = budgets.get("heat", "oil_heat") * 1000
    CRUISE = duty.crank_speed(duty.STATES[0], {"sprockets": duty.FINAL_DRIVES["standard"]})
    shared = {k: cy.value(v, k) for k, v in duty.CYL["shared"].items()}
    strong = shared["single_cycle_peak"]
    tables, lean = cy.gas_tables(shared["equivalence_ratio"]), cy.gas_tables(duty.get("part_load_mixture"))
    base = cy.Engine("original_rxv", duty.CYL, shared)
    raised = cy.match_power(base, *base.claim, shared["burn_family"][1], shared["burn_centre"], tables)
    specs = {s["name"]: duty.Build(s, shared, tables, lean, raised) for s in duty.BUILDS}

    train, g = lc.custom_train()
    HOLE = budgets.get("oil", "pin_lead")
    cold, warm = (1000 * budgets.clearance("rod", h) for h in (False, True))
    stand_in, _ = mod.train()
    crank = json.loads((ROOT / "tools/cranktrain/inputs.json").read_text())
    light_share = min(bl.value(crank["original_masses"]["scale"], "scale"))
    light = bl.Train(g, bl.original_masses(crank), light_share, stand_in.unbalance * 1e6)
    shell = bl.value(lc.SPEC["modified_shell_width"], "modified_shell_width")
    tight, middle, loose = bl.value(SPEC["modified_clearance"], "modified_clearance")
    rods = {"Custom": Rod(train, g, g["rod_bearing_width"], warm), "Modified original": Rod(stand_in, g, shell, middle)}
    speeds = {"Custom": bl.value(SPEC["tables"], "tables")["custom"], "Modified original": bl.value(SPEC["tables"], "tables")["modified"]}
    still = np.full(N, bl.AMBIENT)
    supply, hot = OIL["supply"]
    history = {(e, rpm): lc.history(lc.capped(specs[e], rpm)[0]) for e in rods for rpm in speeds[e]}

    out = ["# Rod bearing oil film: results", "", "Written by `rodfilm.py`; do not edit by hand. Every figure is calculated unless marked, from uncalibrated cylinder pressures and mostly assumed inputs. "
           "The bearing is taken as rigid, round, parallel and always full of oil. Nothing has been built or tested.", ""]
    out += [f"**Limits used.** {WANTED:g} µm is the film wanted: a shell maker, King, says that at this thickness or less some metal contact occurs frequently (documented). {FLOOR:g} µm is the thinnest film that the same maker reports in engine bearings (documented); it is not a safe figure.", ""]
    out += ["## Comparison with published figures", "", *compared]
    out += ["## Oil", "", "A 10W-60 oil by its data sheet. The figure in the film allows for the thinning at high shear rate, which is documented at 150 °C and assumed to be the same share at other temperatures.", ""]
    out += table(["Oil in the film, °C", "Viscosity without that thinning, mPa·s", "Viscosity in the film, mPa·s"], [[str(t), f"{unsheared(t):.1f}", f"{viscosity(t):.1f}"] for t in (100, 120, 130, 140, 150, 160, 170)])

    out += ["## Full throttle, 2,000 rpm to the limiter", "",
            f"On the {lc.CAP:g} N m curve of `tools/loadcases`. The two tunings have the same loads at the same speed; the adventure tuning stops at {tn.ADV['limiter']:,} rpm. \"Strongest\" is a single cycle with {strong:g} times the average pressure. "
            f"The oil reaches the bearing at {supply} °C and is warmed there by the bearing's own friction.", ""]
    found = {}
    for engine, rod in rods.items():
        note = (f"Clearance {rod.clearance:.0f} µm on the radius when warm: {cold:.0f} µm as drawn, less what the titanium rod loses to the steel crankpin when both warm by {budgets.get('oil', 'warming')} K." if engine == "Custom" else
                f"Clearance {rod.clearance:g} µm on the radius, the middle of Aprilia's range. The rod is taken as steel, so the clearance stays the same when warm. The piston and rod masses are the custom model's earlier ones (assumed).")
        out += [f"### {engine}", "", note, ""]
        rows = []
        for rpm in speeds[engine]:
            p = history[engine, rpm]
            cases = [rod.solve(x, rpm, supply) for x in (p, lc.strongest(p, strong), still)]
            hotter = rod.solve(lc.strongest(p, strong), rpm, hot)
            found[engine, rpm] = cases + [hotter]
            a = cases[0]
            rows.append([f"{rpm:,}", f"{a['load']:.0f}", f"{a['celsius']:.0f}", f"{a['mu']:.1f}", um(a["least"]), str(a["where"]), um(cases[1]["least"]), um(cases[2]["least"]), um(hotter["least"])])
        out += table(["rpm", "Highest load, average cycle, MPa", "Oil in the film, °C", "Viscosity, mPa·s", "Least film, average cycle, µm", "At, degrees after firing top dead centre", "Least film, strongest cycles, µm", "Least film, no gas load, µm", f"Strongest cycles, oil arriving at {hot} °C, µm"], rows)

    out += ["## Full throttle on the upper estimate of the torque", "", f"The second load case of `tools/loadcases`: the upper end of the torque range that `tools/airflow` calculates, which is uncalibrated. The oil arrives at {supply} °C. The film at {lc.CAP:g} N m is beside it.", ""]
    upper, rows = lc.upper_torque(), []
    for engine, rod in rods.items():
        for rpm in speeds[engine]:
            torque = upper[engine](rpm)
            p = lc.history(lc.reaching(specs[engine], rpm, torque)[0])
            a, b = rod.solve(p, rpm, supply), rod.solve(lc.strongest(p, strong), rpm, supply)
            rows.append([engine, f"{rpm:,}", f"{torque:.1f}", f"{a['least']:.2f}", f"{found[engine, rpm][0]['least']:.2f}", f"{b['least']:.2f}", f"{found[engine, rpm][1]['least']:.2f}"])
    out += table(["Engine", "rpm", "Torque, N m", "Least film, average cycle, µm", f"The same at {lc.CAP:g} N m, µm", "Least film, strongest cycles, µm", f"The same at {lc.CAP:g} N m, µm"], rows)

    out += ["## At a fixed viscosity", "", "The same strongest cycles with the viscosities that issue #13 used for the main bearings, so that the two bearings can be compared.", ""]
    fixed = budgets.get("oil", "film_viscosity")
    out += table(["Engine", "rpm", *(f"{m:g} mPa·s, µm" for m in fixed)],
                 [[e, f"{rpm:,}", *(um(rod.solve(lc.strongest(history[e, rpm], strong), rpm, viscosity_now=m)["least"]) for m in fixed)] for e, rod in rods.items() for rpm in (speeds[e][0], speeds[e][-1])])

    out += ["## Steady 70 mph, held for hours", "", "In fifth gear on level road. The last column is the hottest oil that may reach the bearing while the least film stays at the wanted figure.", ""]
    rows, held = [], {}
    for engine, rod in rods.items():
        for name in ("Sport", "Adventure"):
            t = tn.Tuning(name, engine, specs[engine], rod.train, 1.0)
            r = t.run(t.states[0])
            p = lc.history(t.build.e.cycle(r["rpm"], r["throttle"], t.build.burn, t.build.centre, t.build.lean))
            a, b = rod.solve(p, r["rpm"], supply), rod.solve(p, r["rpm"], hot)
            lo, hi = 40.0, 200.0
            for _ in range(10):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if rod.solve(p, r["rpm"], mid)["least"] > WANTED else (lo, mid)
            held[engine, name] = (p, r["rpm"], a, b, lo)
            rows.append([f"{engine}, {name.lower()}", f"{r['rpm']:,.0f}", f"{a['load']:.0f}", f"{a['celsius']:.0f}", um(a["least"]), f"{a['heat']:.0f}", f"{b['celsius']:.0f}", um(b["least"]), f"{a['thin']:.0%}", f"{lo:.0f}"])
    out += table(["Engine and tuning", "rpm", "Highest load, MPa", f"Oil in the film, arriving at {supply} °C, °C", "Least film, µm", "Heat made in one bearing, W", f"Oil in the film, arriving at {hot} °C, °C", "Least film, µm", f"Share of the cycle under {WANTED:g} µm, oil arriving at {supply} °C", f"Hottest oil that may arrive for a least film of {WANTED:g} µm, °C"], rows)

    out += ["## Clearance", "", f"Least film in µm, by clearance on the radius when warm, with oil arriving at {supply} °C. The temperature of the oil in the film is in brackets.", ""]
    choices = bl.value(SPEC["clearances"], "clearances")
    show = lambda r: f"{r['least']:.1f} ({r['celsius']:.0f} °C)"  # noqa: E731
    rows = []
    for e, rod, plays in (("Custom", rods["Custom"], choices), ("Modified original", rods["Modified original"], (tight, middle, loose))):
        for c in plays:
            p0, n0 = held[e, "Adventure"][:2]
            low, top = speeds[e][0], speeds[e][-1]
            rows.append([e, f"{c:g}", show(rod.solve(lc.strongest(history[e, low], strong), low, supply, clearance=c)), show(rod.solve(history[e, top], top, supply, clearance=c)), show(rod.solve(p0, n0, supply, clearance=c))])
    out += table(["Engine", "Clearance, µm", "2,000 rpm, strongest cycles", "Limiter, full throttle, average cycle", "70 mph, adventure"], rows)

    four = {"2,000 rpm, strongest cycles": (lc.strongest(history["Custom", 2000], strong), 2000, found["Custom", 2000][1]),
            "5,000 rpm, strongest cycles": (lc.strongest(history["Custom", 5000], strong), 5000, found["Custom", 5000][1]),
            "9,000 rpm, average cycle": (history["Custom", 9000], 9000, found["Custom", 9000][0]),
            "9,000 rpm, no gas load": (still, 9000, found["Custom", 9000][2]),
            "70 mph, adventure": held["Custom", "Adventure"][:3]}
    out += ["## Bending of the custom rod", "", "The sums above take the bearing as rigid and round. Here the rod's big end bends under the film's own pressure and the rod's own mass, and the film is solved for the bent bore (`shaped.py`). "
            "How far the bore bends for each load comes from the finite element sum of the rod and its cap as one piece (`bore-shape.json`). The bolts' preload, the shell, the bolts' own mass and bending of the crankpin are left out. "
            "The closing across the joint is the change of the bore's diameter there that the loads would cause with the load spread as one wave of pressure round the bore.", ""]
    piston, rows = bl.value(crank["masses"]["piston_group"], "piston_group"), []
    feeds = {}
    for name, (p, rpm, before) in four.items():
        films, inside, own = bending(rods["Custom"], g, piston, p, rpm, before["mu"])
        feeds[name] = (rpm, before["mu"], films, inside)
        half = shaped.AROUND // 2
        i = int(films.min(1).argmin())
        rows.append([name, f"{-(own[:, 0] + own[:, half]).min():.0f}", um(before["least"]), um(films.min()), str(i), f"{inside.max():.0f}"])
    out += table(["Case", "Most that the bore closes across the joint, µm", "Least film, rigid, µm", "Least film with bending, µm", "At, degrees after firing top dead centre", "Highest oil pressure, MPa"], rows)
    p, rpm, before = four["9,000 rpm, average cycle"]
    check = bending(rods["Custom"], g, piston, p, rpm, before["mu"], 1000)[0].min()
    if abs(check / before["least"] - 1) > 0.1:
        raise SystemExit(f"with a stiff rod, shaped.py gives {check:.2f} um and film.py {before['least']:.2f}")
    out += [f"As a check, the same method with the rod made 1,000 times as stiff gives {check:.1f} µm at 9,000 rpm, where the mobility method gives {before['least']:.1f} µm.", ""]

    p2 = lc.history(lc.capped(specs["Custom"], 2000, tn.ADV["torque_cap_lower"])[0])
    lower = rods["Custom"].solve(lc.strongest(p2, strong), 2000, supply)
    e = "Modified original"
    lighter = Rod(light, g, shell, middle)
    out += ["## What changes the answer", ""]
    top = speeds[e][-1]
    two = lambda r: f"{r['least']:.2f}"  # noqa: E731
    out += table(["Change", "Case", "Least film before, µm", "After, µm"],
                 [[f"Torque limit of {tn.ADV['torque_cap_lower']:g} N m in place of {lc.CAP:g}", "Custom, 2,000 rpm, strongest cycles", two(found["Custom", 2000][1]), two(lower)],
                  [f"Piston and rod {light_share:.0%} of the assumed mass", "Modified, 2,000 rpm, strongest cycles", two(found[e, 2000][1]), two(lighter.solve(lc.strongest(history[e, 2000], strong), 2000, supply))],
                  ["The same", f"Modified, {top:,} rpm, average cycle", two(found[e, top][0]), two(lighter.solve(history[e, top], top, supply))]])
    stock = specs["Original"]
    out += ["## The original engine as Aprilia built it", "", f"The same bearing, masses and clearance as the modified original, at {stock.e.g['compression_ratio']:g}:1 on the same torque curve, up to its standard limiter. It is a yardstick for the other tables, because this bearing is already in service.", ""]
    rows = []
    for rpm in (2000, int(stock.limit)):
        p = lc.history(lc.capped(stock, rpm)[0])
        rows.append([f"{rpm:,}", *(two(x.solve(q, rpm, supply)) for x in (rods[e], lighter) for q in (p, lc.strongest(p, strong)))])
    out += table(["rpm", "Average cycle, µm", "Strongest cycles, µm", f"Average cycle, {light_share:.0%} of the mass, µm", f"Strongest cycles, {light_share:.0%} of the mass, µm"], rows)
    cases = {"2,000 rpm, strongest cycles": found["Custom", 2000][1], "5,000 rpm, strongest cycles": found["Custom", 5000][1], "9,000 rpm, average cycle": found["Custom", 9000][0], "70 mph, adventure": held["Custom", "Adventure"][2]}
    out += ["## Oil hole in the crankpin, custom engine", "", f"The oil leaves the crankpin through one hole, {HOLE:g}° ahead of the outward end of the throw. Before D-66 there were two, {OLD:g}° either side of it. A hole spoils the film where it passes over the thin part. "
            "The table gives the least film of a rigid bearing, in µm, while the thinnest spot lies in each part of the pin. Angles are from the outward end of the throw, positive the way the crank turns.", ""]
    marks = lambda s: "".join(f" ({name})" for name, at in (("oil hole", HOLE), ("leading hole before", OLD), ("trailing hole before", -OLD)) if s <= at < s + 30)  # noqa: E731
    out += table(["Part of the pin", *cases], [[f"{s}° to {s + 30}°" + marks(s), *(um(c["places"][s]) if c["places"][s] is not None else "never there" for c in cases.values())] for s in range(-180, 180, 30)])

    drill = budgets.get("oil", "pin_hole")
    out += ["### Oil that the holes pass", "", f"The film's own pressure pushes oil out of the sides of the bearing. The holes have to replace it. The table gives the share of that loss that each layout passes over a whole cycle, for the bent bore. Oil that is pushed back into a hole is taken off. "
            f"Each hole is drilled {drill:g} mm and its rounded mouth is taken as {drill + ROUNDING:g} mm. The oil spreads from the hole through the gap there to both open edges, and what the moving surface drags along with it is left out.", ""]
    layouts = {f"One hole at {HOLE:g}° (D-66)": [HOLE], f"One hole at {OLD:g}°": [OLD], f"Two holes at {OLD:g}° and -{OLD:g}° (before)": [OLD, -OLD], f"Two holes at {HOLE:g}° and -{HOLE:g}°": [HOLE, -HOLE], f"One hole at {HOLE - 10:g}°": [HOLE - 10], f"One hole at {HOLE + 10:g}°": [HOLE + 10]}
    lost = {n: side_leak(rods["Custom"], films, inside, mu).mean() for n, (rpm, mu, films, inside) in feeds.items()}
    rows, back = [["Loss at the sides, l/min", *(f"{v:.2f}" for v in lost.values())]], []
    for name, angles in layouts.items():
        got = {n: [hole_supply(rods["Custom"], films, inside, rpm, mu, x, drill + ROUNDING) for x in angles] for n, (rpm, mu, films, inside) in feeds.items()}
        rows.append([name, *(f"{sum(q.mean() for q, _ in v) / lost[n]:.0%}" for n, v in got.items())])
        back.append([name, *(f"{max(p.max() for _, p in v):.0f}" for v in got.values())])
    out += table(["Layout", *feeds], rows)
    out += ["The layouts that spoil no thin film do not replace the whole loss that the film sums assume. The real film is therefore only partly full of oil over part of the cycle. It then loses less at its sides, and it is thinner than the sums above say by an amount that is not worked out here.", "",
            "Highest film pressure over a hole, MPa. Where it is high, the hole lets the load press oil out of the film.", ""]
    out += table(["Layout", *feeds], back)
    (HERE / "results.md").write_text("\n".join(out).rstrip() + "\n")
    print("written", (HERE / "results.md").relative_to(ROOT))


if __name__ == "__main__":
    main()
