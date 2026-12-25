#!/usr/bin/env python3
"""The custom engine's crankcase breather: chamber pressure, valve petal, separator and side chests (issue #260).

Run from the repository root:
    python3 tools/breather/breather.py        writes results.md beside this script

gas.py follows the gas through the breather against time and petal.py works out the petal as a spring. pockets.json, the oil that
lies in pockets, is written by model/checks/oilpockets.py, which needs the 3D Builds command. Every result is calculated from
inputs whose status is in inputs.json. Nothing has been built or tested.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools" / "cranktrain")]
import gas  # noqa: E402
import petal  # noqa: E402
from bearing_loads import AMBIENT, value  # noqa: E402

SPEC = json.loads((HERE / "inputs.json").read_text())
I = {k: value(v, k) for k, v in SPEC.items() if k not in ("_note", "strip", "limits")}
STRIP = {k: value(v, k) for k, v in SPEC["strip"].items() if k != "name"}
LIMIT = {k: value(v, k) for k, v in SPEC["limits"].items()}
OIL = json.loads((ROOT / "model" / "generators" / "oil.json").read_text())
OUTSIDE = AMBIENT if AMBIENT > 1000 else AMBIENT * 1e5
WARM = I["temperature"] + 273.15
LMIN = 60e3 * gas.R_AIR * WARM / OUTSIDE          # kg/s to l/min at the outside pressure
PORT = OIL["reed_port"]
HEAD = PORT + 2.5                                   # the petal's round end, as drawn
FREE = OIL["reed_screw"] - 4 + HEAD / 2             # from the edge of the stop's foot to the petal's tip
STOP = FREE ** 2 / (2 * I["stop_r"])                # the tip's lift when the petal lies along the stop
TIME_STEP = 1e-6


def area(d): return math.pi * d * d / 4e6


def leaf(thick=None):
    return petal.study({"length": FREE / 1e3, "arm": I["arm"] / 1e3, "head": HEAD / 1e3, "port": PORT / 1e3, "thick": (thick or I["petal_t"]) / 1e3,
                        "modulus": STRIP["modulus"] * 1e9, "density": STRIP["density"]})


def chest_draw(rpm):
    """Gas that the scavenge pump draws from the chamber, the alternator chest and the clutch chest, m3/s: what it sweeps less the oil in it."""
    out = []
    for name, oil in (("chamber", "oil_chamber"), ("alternator chest", "oil_chest"), ("clutch chest", "oil_chest")):
        swept = rpm / 60 * I["pump_ratio"] * I["pump_filling"] * I["sweep"][name] * 1e-6
        out.append(max(swept - np.interp(rpm, I["oil_speeds"], I[oil]) / 60e3, 0.0))
    return np.array(out)


def case(rpm, blow, thick=None, stop=None, drain=None, holes=None, step=TIME_STEP):
    """One speed and one amount of blow-by, run until it repeats."""
    p = leaf(thick)
    omega = rpm * math.pi / 30
    steps = max(int(2 * math.pi / omega / step), 4000)
    steps -= steps % 720
    turns = max(60, rpm // 20)
    front, rear = math.radians(90 + I["front_angle"]), math.radians(90 - I["rear_angle"])
    bore, stroke, rod = I["bore"] / 1e3, I["stroke"] / 1e3, I["rod"] / 1e3
    base = I["chamber"] * 1e-6 - gas.volume(math.pi / 2, 0.0, bore, stroke, rod, front, rear)[0]
    drain = OIL["reed_drain"][2] if drain is None else drain
    holes = I["plate_count"] * area(I["plate_hole"]) if holes is None else holes
    passage = sum(math.dist(a, b) for a, b in zip(OIL["vent"], OIL["vent"][1:])) / 1e3
    cd = I["flow_factor"]
    rows, mean, petal_ = gas.run(
        omega, int(turns), steps,
        np.array([base, bore, stroke, rod, front, rear] + [I[k] * 1e-6 for k in ("first_room", "second_room", "alternator_chest", "clutch_chest")]),
        np.array([WARM, OUTSIDE]),
        np.array([area(PORT), I["petal_flow"], passage, I["passage_flow"] * area(OIL["vent_d"]), math.pi * PORT / 1e3, p["port_ratio"], cd * area(drain)]),
        np.array([p["m"], p["k"], p["area"], (stop or STOP) / 1e3, I["damping"], p["k"] * 200, I["bounce"]]),
        np.array([cd * holes, area(I["union_bore"]), I["hose"] / 1e3, I["hose_loss"], cd * area(OIL["chest_vent"][2]), cd * area(OIL["chest_vent"][2])]),
        blow / LMIN, chest_draw(rpm), 10)
    draw = chest_draw(rpm)
    return {"low": rows[:, 1].min() / OUTSIDE, "high": rows[:, 1].max() / OUTSIDE, "mean": mean[0] / OUTSIDE, "loss": -mean[1], "valve": mean[2] * LMIN,
            "tank": mean[4] * LMIN, "holes": mean[5] * LMIN, "holes_most": rows[:, 8].max() * LMIN, "out": mean[7] * LMIN, "back": (mean[8] - mean[7]) / 2 * LMIN,
            "lift": petal_[2] * 1e3, "landing": petal_[0], "stop_speed": petal_[1], "open": mean[15],
            "alternator": mean[13] - OUTSIDE, "clutch": mean[11] - OUTSIDE - (draw[2] / (cd * area(OIL["chest_vent"][2]))) ** 2 * OUTSIDE / gas.R_AIR / WARM / 2}


def stress(thick, lift):
    """Highest bending stress, MPa: as the gas bends the petal freely, and lying along the stop."""
    p = leaf(thick)
    half = thick / 2e3 * STRIP["modulus"] * 1e3
    return half * p["curve_per_tip"] * lift / 1e3, half / (I["stop_r"] / 1e3)


def cut_size(flow, hole):
    """Drop size, micrometres, of which half is caught by a jet on a flat plate; flow in l/min."""
    speed = flow / 60e3 / (I["plate_count"] * area(hole))
    return math.sqrt(9 * I["gas_viscosity"] * hole / 1e3 * 0.24 / (I["oil_density"] * speed)) * 1e6, speed


def table(head, rows): return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


def pocket_rows(pockets):
    tilts = [k for k in pockets["clutch chest"] if k != "space"]
    return ["Space"] + [t[0].upper() + t[1:] + ("°" if t[-1].isdigit() else "") for t in tilts], [[name.capitalize()] + \
                                   [f"{one[t]['cm3']:.0f}" for t in tilts] for name, one in pockets.items()]


def main():
    p = leaf()
    blow = I["blow_by"]
    thick = I["petal_t"]
    top = max(I["speeds"])
    worn, new = blow["worn rings"], blow["new rings"]
    found = {(name, rpm): case(rpm, amount) for name, amount in blow.items() for rpm in I["speeds"]}
    halved = case(top, worn, step=TIME_STEP / 2)
    usual = found["worn rings", top]
    high = max(STOP, *(f["lift"] for f in found.values()))
    free, wrapped = stress(thick, high)
    factor = STRIP["swing"] / free
    ratio = p["f"][0] / (top / 60)
    if abs(halved["mean"] - usual["mean"]) > 0.02 or abs(halved["high"] - usual["high"]) > 0.03:
        raise SystemExit("the result depends on the time step")
    kept = [found[n, r] for n in ("hardly any", "new rings", "worn rings") for r in I["speeds"]]
    chest = max(abs(found["worn rings", r][k]) for r in I["speeds"] for k in ("alternator", "clutch")) / 1e3
    mean = max(found["worn rings", r]["mean"] for r in I["speeds"])
    landing = max(f["landing"] for f in found.values())
    tests = [("Petal's stress against the strip's strength", f"factor {factor:.1f}",
              f"{LIMIT['stress_factor']} or more", factor >= LIMIT["stress_factor"]),
             ("Petal's first natural frequency against the crank's highest speed", f"{ratio:.1f} times",
              f"{LIMIT['frequency_ratio']:g} times or more", ratio >= LIMIT["frequency_ratio"]),
             ("Petal's fastest landing on its seat", f"{landing:.1f} m/s", f"{LIMIT['landing']:g} m/s or less", landing <= LIMIT["landing"]),
             ("Mean pressure in the crank chamber, worn rings", f"{mean:.2f} of the outside pressure",
              f"{LIMIT['chamber_mean']:g} or less", mean <= LIMIT["chamber_mean"]),
             ("Mean pressure in the side chests, worn rings", f"within {chest:.1f} kPa of the outside pressure",
              f"within {LIMIT['chest']:g} kPa", chest <= LIMIT["chest"])]
    old_free = STRIP["modulus"] * 1e3 * 0.15 / 1e3 * leaf(0.3)["curve_per_tip"] * 5 / 1e3
    shut = {k: I[k + "_chest"] * 1e-6 for k in ("alternator", "clutch")}
    draw = chest_draw(top)
    fall = [math.log(2) * v / d for v, d in zip(shut.values(), draw[1:])]
    L = ["# Crankcase breather", "", "Written by `breather.py`. Every figure is calculated from [`inputs.json`](inputs.json), much of it assumed, and nothing has been built or tested. Pressures are shares of the outside pressure.", "",
         "## Result", ""]
    L += table(["Question", "Result", "Limit", "Met"], [[a, b, c, "yes" if d else "**no**"] for a, b, c, d in tests])
    L += ["## Pressure and flow", ""]
    L += table(["Rings", "Blow-by, l/min", "Speed, rpm", "Chamber, lowest to highest", "Mean", "Pumping loss, W", "From the tank's vent, l/min", "Through the separator, mean and highest, l/min", "Out to the air box, l/min"],
               [[name.capitalize(), f"{amount:g}", f"{rpm:,}", f"{f['low']:.2f} to {f['high']:.2f}", f"{f['mean']:.2f}", f"{f['loss']:.0f}", f"{f['tank']:.0f}", f"{f['holes']:.0f}, {f['holes_most']:.0f}", f"{f['out']:.0f}"]
                for (name, rpm), f in found.items() for amount in [blow[name]]])
    back = max(f["back"] for f in kept)
    L += [f"The blow-by for new and worn rings comes from rules of thumb for diesel engines. With up to {worn:g} l/min, at most {back:.1f} l/min of the gas in the outlet hose runs backward on average. Halving the time step at {top:,} rpm with worn rings changes the mean pressure from {usual['mean']:.3f} to {halved['mean']:.3f}.", "",
          "## Valve petal", "",
          f"The petal is {SPEC['strip']['name']}, {thick:g} mm thick, with {FREE:g} mm of free length and a round end {HEAD:g} mm across over the {PORT:g} mm port. The curved stop, {I['stop_r']:g} mm in radius, limits its tip to {STOP:.1f} mm.", ""]
    L += table(["Quantity", "Value"], [["Natural frequencies, first and second", f"{p['f'][0]:.0f} and {p['f'][1]:.0f} Hz"], ["Pressure that lifts the tip by 1 mm", f"{1e-6 / p['tip_per_pa']:.1f} kPa"],
                                       [f"Stress at the highest lift in any case, {high:.2f} mm, bent freely by the gas",
                                           f"{free:.0f} MPa"], ["Stress lying along the stop", f"{wrapped:.0f} MPa"],
                                       ["Strength of the strip in bending from zero to a maximum (documented)", f"{STRIP['swing']:g} MPa"]])
    L += table(["Rings", "Speed, rpm", "Highest lift of the tip, mm", "Fastest landing on the seat, m/s", "Speed at the stop, m/s", "Share of the time open"],
               [[n.capitalize(), f"{r:,}", f"{f['lift']:.1f}", f"{f['landing']:.1f}", f"{f['stop_speed']:.1f}" if f["stop_speed"] else "does not reach it", f"{100 * f['open']:.0f}%"] for (n, r), f in found.items()])
    fast = max(f["stop_speed"] for f in found.values())
    stop_note = "With a broken ring the petal can strike the stop faster than that limit, so it should be replaced after such a fault. " if fast > LIMIT["landing"] else ""
    L += [f"The strip was tested in dry air at room temperature, and here it works in oil mist at about {I['temperature']:g} °C. The limit for the landing speed is the one that A. Futakawa and K. Namura recommend for the suction valve they tested in 1982 ([Impact Fatigue Behaviour of Flapper Valve Steel](https://core.ac.uk/download/4956087.pdf)). Their valve was of plain carbon steel, struck a stop in air, and its thickness could not be read. For 7C27Mo2 strip, mainly 0.305 mm thick, a paper of 2008 gives an impact strength of 6.6 to 7.4 m/s ([Persson, Mueller and Chai](https://core.ac.uk/download/4957638.pdf)). {stop_note}The first petal drawn, 0.3 mm thick with a flat stop 5 mm away, had a first natural frequency of {leaf(0.3)['f'][0]:.0f} Hz. It needed {1e-6 / leaf(0.3)['tip_per_pa']:.0f} kPa for each millimetre of lift, and its stress at that stop would have been about {round(old_free, -2):,.0f} MPa.", "",
          f"**Other choices, at {top:,} rpm**", ""]
    half = I["plate_count"] * area(I["plate_hole"]) / 2
    others = [("As drawn", {}), ("Petal 0.10 mm", {"thick": 0.10}), ("Petal 0.15 mm", {"thick": 0.15}), ("Petal 0.20 mm", {"thick": 0.20}),
              ("Petal 0.30 mm", {"thick": 0.30}), ("Stop at 1.5 mm", {"stop": 1.5}), ("No drain hole beside the valve", {"drain": 0.0}),
              ("Half of the separator's holes blocked", {"holes": half})]
    rows = []
    for name, change in others:
        young, old = case(top, new, **change), case(top, worn, **change)
        rows.append([name, f"{old['low']:.2f} to {old['high']:.2f}", f"{old['mean']:.2f}", f"{old['lift']:.1f}", f"{young['landing']:.1f}, {old['landing']:.1f}"])
    L += table(["Change", "Chamber with worn rings, lowest to highest", "Mean", "Highest lift with worn rings, mm", "Landing with new and with worn rings, m/s"], rows)
    fine = {n: [cut_size(found[n, r]["holes"], I["plate_hole"]) for r in I["speeds"]] for n in ("new rings", "worn rings")}
    rise = [found["worn rings", r]["out"] / 60e3 / (I["section"] * 1e-6) for r in I["speeds"]]
    carried = math.sqrt(18 * I["gas_viscosity"] * max(rise) / (I["oil_density"] * 9.81)) * 1e6
    L += ["## Separator", "",
          f"The plate has {I['plate_count']:.0f} holes of {I['plate_hole']:g} mm, with a flat strip 5 mm behind them. The table gives the drop size of which half is caught, by the usual formula for a round jet on a flat plate (Stokes number 0.24, recalled). Larger drops are caught better and smaller ones pass. Finer mist than this goes to the air box and is burned.", ""]
    L += table(["Rings", "Speed, rpm", "Mean jet speed, m/s", "Drop size half caught, µm"],
               [[n.capitalize(), f"{r:,}", f"{v:.1f}", f"{d:.1f}"] for n, one in fine.items() for r, (d, v) in zip(I["speeds"], one)])
    L += [f"Behind the strip the gas rises at up to {max(rise):.1f} m/s on average, which could carry drops up to about {carried:.0f} µm if they leave the strip again. The caught oil is meant to run off the strip as larger drops. This was not calculated.", "",
          "## Side chests", "",
          f"Before the two vents were drawn, no gas could enter the side chests. At {
    top:,} rpm the scavenge pump would have halved the pressure in the alternator chest in about {
        fall[0]:.0f} s and in the clutch chest in about {
            fall[1]:.0f} s. With a {
                OIL['chest_vent'][2]} mm vent each, both stay within {
                    chest:.1f} kPa of the outside pressure on average, with up to {
                        worn:g} l/min of blow-by.", "",
          "## Oil that lies in pockets, cm³", ""]
    pockets = json.loads((HERE / "pockets.json").read_text())
    head, rows = pocket_rows(pockets)
    L += table(head, rows)
    big = pockets["clutch chest"]["upright"]["pools"][0]["cm3"]
    floor = pockets["alternator chest"]["upright"]["pools"][0]["cm3"]
    most = {t: sum(one[t]["cm3"] for one in pockets.values()) for t in pockets["clutch chest"] if t != "space"}
    worst = max(most, key=most.get)
    L += [f"These amounts are measured on a 1 mm grid of the model, which closes gaps under about 3 mm, so they are more likely too high than too low. The chests' figures include the cam boxes and chain tunnels above them. Upright, the largest pool is {big:.0f} cm³ in the front cam box, where the camshaft picks it up. The next is {floor:.0f} cm³ on the alternator chest's floor, below the mouth of the drain. The cored pockets in the case drain by themselves when the engine stands upright, so they need no holes of their own.", "",
          f"The amounts are accepted, because the oil stays in the engine and returns when it is upright again. The most that all four spaces hold, {most[worst]:.0f} cm³ with the {worst.replace(' 20', ' 20°').replace(' 15', ' 15°')}, has to be allowed for in the oil tank's lowest level. The tilts are steady ones; braking and acceleration tilt the oil's surface in the same way.", ""]
    (HERE / "results.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
