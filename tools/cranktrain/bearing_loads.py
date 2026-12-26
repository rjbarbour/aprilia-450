#!/usr/bin/env python3
"""Rod and main bearing loads over a full cycle, and the balance of the crank, for the 77 degree V-twin.

Takes the cylinder pressures from tools/cylinder, works out the motion of each piston and rod as rigid
bodies at constant crank speed, and shares each rod's load between the two main bearings by its place
along the shaft. It leaves out gear, chain and belt forces, shaft bending, oil films, friction and weight.

Run from the repository root:
    python3 tools/cranktrain/bearing_loads.py            all cases, writes the results files beside this script
    python3 tools/cranktrain/bearing_loads.py --histories   also writes load-histories.npz, about 6 MB, not committed
    python3 tools/cranktrain/bearing_loads.py --check    the numerical checks only
Needs NumPy and Matplotlib. Forces are complex numbers in the engine's side view: real part rearward, imaginary part up.
Every result is calculated; nothing has been built or measured.
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 720


def value(entry, name):
    """A figure with its evidence status, or stop."""
    if not isinstance(entry, dict):
        raise SystemExit(f"inputs.json: '{name}' is missing or carries no evidence status")
    if "key" in entry:      # an entry in another tool's inputs file, with its own evidence status
        found = json.loads((ROOT / entry["from"]).read_text())
        for part in entry["key"].split("."):
            found = found.get(part) if isinstance(found, dict) else None
        return value(found, name)
    if "from" in entry:
        pattern = entry.get("match") or rf"^\s*param {entry['param']}: \w+ = ([\d.]+)"
        m = re.search(pattern, (ROOT / entry["from"]).read_text(), re.M)
        if not m:
            raise SystemExit(f"inputs.json: '{name}' not found in {entry['from']}")
        return float(m.group(1))
    if entry.get("value") is None or not entry.get("status"):
        raise SystemExit(f"inputs.json: '{name}' has no value or no evidence status")
    return entry["value"]


AMBIENT = float(value({"from": "tools/cylinder/inputs.json", "key": "shared.ambient_pressure"}, "ambient_pressure"))


def rate(f):
    """Derivative with respect to crank angle in radians of a function given each degree over 720 degrees."""
    k = np.fft.fftfreq(N, 1 / N) / 2
    k[N // 2] = 0
    out = np.fft.ifft(1j * k * np.fft.fft(f))
    return out if np.iscomplexobj(f) else out.real


def assemble(parts):
    """Mass (kg), centre from the big end (m) and inertia about that centre (kg m2) of a rod with cap, shells and bolts."""
    m = sum(p[1] for p in parts)
    c = sum(p[1] * p[2] for p in parts) / m
    i = sum(p[3] * 1e3 + p[1] * ((p[2] - c) ** 2 + (p[4] if len(p) > 4 else 0) ** 2) for p in parts)
    return m / 1e3, c / 1e3, i / 1e9


def cross(a, b):
    return (np.conj(a) * b).imag


class Train:
    """Crank, two rods and two pistons. Angle x is crank degrees after front firing top dead centre."""

    def __init__(self, g, m, scale=1.0, unbalance=None):
        self.g = g
        self.r, self.l, self.area = g["stroke"] / 2e3, g["rod"] / 1e3, math.pi / 4 * (g["bore"] / 1e3) ** 2
        self.mp = m["piston_group"] / 1e3 * scale
        self.mr, self.c, self.ir = assemble(m["rod_parts"])
        self.mr, self.ir = self.mr * scale, self.ir * scale
        self.inertia = (m["crank_inertia"] + m["attached_inertia"]) / 1e6
        self.unbalance = (m["crank_unbalance"] if unbalance is None else unbalance) / 1e6   # kg m, away from the pin
        self.x = np.arange(N)
        self.pin = 1j * np.exp(1j * np.radians(g["front_axis"] + self.x))
        self.cyl = []
        for axis, fired, side in ((g["front_axis"], 0, -1), (360 - g["rear_axis"], round(g["firing_interval"]), 1)):
            phi = np.radians(self.x + g["front_axis"] - axis)
            lean = np.arcsin(self.r * np.sin(phi) / self.l)
            along = np.exp(-1j * lean)                              # rod, big end to small end, in the cylinder's own axes
            big = self.r * np.exp(1j * phi)
            travel = self.r * np.cos(phi) + self.l * np.cos(lean)
            self.cyl.append(dict(u=1j * np.exp(1j * math.radians(axis)), fired=fired, side=side, lean=lean, along=along,
                                 centre=big + self.c * along, a_piston=rate(rate(travel)), a_centre=rate(rate(big + self.c * along)),
                                 a_turn=rate(rate(-lean)), travel=travel))

    def loads(self, pressure, rpm):
        """All forces in newtons for one pressure history (Pa, each degree from firing top dead centre)."""
        w2 = (rpm * math.pi / 30) ** 2
        out = dict(rod=[], thrust=[], gas=[])
        for c in self.cyl:
            gas = (pressure[(self.x - c["fired"]) % N] - AMBIENT) * self.area
            small_u = self.mp * c["a_piston"] * w2 + gas                # rod on piston, along the bore
            ac = c["a_centre"] * w2
            d = c["along"]
            small_v = (-(self.ir * c["a_turn"] * w2 + self.c * self.mr * cross(d, ac)) / self.l + d.imag * small_u) / d.real
            big = self.mr * ac + small_u + 1j * small_v                 # crankpin on rod
            out["rod"].append(-big * c["u"])                            # rod on crankpin
            out["thrust"].append(small_v * 1j * c["u"])                 # piston on bore
            out["gas"].append(gas * c["u"])                             # gas on head
        swing = -self.unbalance * w2 * self.pin                         # pull of the crank's own unbalance on its bearings
        reach = 2 * self.g["main_offset"]
        out["main"] = [swing / 2 + sum(f * (0.5 + s * c["side"] * self.g["rod_offset"] / reach) for f, c in zip(out["rod"], self.cyl)) for s in (1, -1)]
        out["shake"] = sum(out["main"]) + sum(out["thrust"]) + sum(out["gas"])
        out["rock"] = self.g["rod_offset"] / 1e3 * sum(c["side"] * (f + t + g) for c, f, t, g in zip(self.cyl, out["rod"], out["thrust"], out["gas"]))
        out["torque"] = sum(cross(self.r * self.pin, f) for f in out["rod"])
        return out

    def momentum_shake(self, rpm):
        """Shaking force from the motion of the mass centres alone, a separate route to the same figure."""
        w2 = (rpm * math.pi / 30) ** 2
        p = -self.unbalance * self.pin
        for c in self.cyl:
            p = p + (self.mr * c["centre"] + self.mp * c["travel"]) * c["u"]
        return -w2 * rate(rate(p))

    def best_unbalance(self):
        """Crank unbalance (g mm) with the smallest peak shaking force. Independent of speed."""
        keep, grid = self.unbalance, np.arange(0, 45001, 50.0)
        self.unbalance = 0.0
        bare = self.momentum_shake(1000)
        self.unbalance = keep
        w2 = (1000 * math.pi / 30) ** 2
        peaks = [np.abs(bare - s / 1e6 * w2 * self.pin).max() for s in grid]
        return float(grid[int(np.argmin(peaks))])


def polar(z):
    return abs(z), math.degrees(math.atan2(z.imag, z.real))


def under(gap, limit):
    """A leftover that is only rounding differs between machines, so results.md states the limit that it is under."""
    return f"under {limit:.0e}" if gap < limit else f"{gap:.0e}"


def checks(g, m):
    lines, good = [], True

    def say(name, ok, text):
        nonlocal good
        good &= bool(ok)
        lines.append(f"| {name} | {text} | {'pass' if ok else 'FAIL'} |")

    apart = 360 - g["rear_axis"] - g["front_axis"]
    say("Firing order", abs(apart - g["firing_interval"]) < 0.01, f"Rear top dead centre in the model is {apart:.1f}° after the front; documented {g['firing_interval']}°")
    t = Train(g, m)
    p = 1e5 + 6e6 * np.exp(-((np.arange(N) - 14) / 25.0) ** 2)
    a = t.loads(p, 9000)
    gap = np.abs(a["shake"] - t.momentum_shake(9000)).max() / np.abs(a["shake"]).max()
    say("Momentum", gap < 1e-9, f"Sum of bearing, bore and head forces against the rate of change of momentum: largest gap {under(gap, 1e-9)} of the peak")
    gas = np.abs(sum(a["gas"]))
    b = t.loads(np.full(N, AMBIENT), 9000)
    gap = np.abs(a["shake"] - b["shake"]).max() / gas.max()
    say("Gas load cancels", gap < 1e-9, f"Gas pressure adds {under(gap, 1e-9)} of itself to the shaking force; it should add nothing")
    dv = np.zeros(N)
    for c in t.cyl:
        dv += (p[(t.x - c["fired"]) % N] - AMBIENT) * t.area * -rate(c["travel"])
    gap = abs(a["torque"].mean() + dv.mean() * -1) / abs(dv.mean())
    say("Work", gap < 1e-6, f"Mean torque against the work done by the gas: gap {under(gap, 1e-6)}")
    # one rod treated as two point masses, by hand formulas
    lam, w2 = t.r / t.l, (9000 * math.pi / 30) ** 2
    ends = t.mr * t.c / t.l
    hand = t.r * w2 * ((t.mp + ends) * (1 + lam) + t.mr - ends)
    got = abs(b["rod"][0][360])
    say("Hand formula", abs(got / hand - 1) < 1e-6, f"Rod load at top dead centre with no gas, 9,000 rpm: {got:,.0f} N, two-mass formula {hand:,.0f} N")
    one = Train(dict(g, rod=1e6), m)
    one.mr = one.ir = 0.0
    one.unbalance = one.mp * one.r / 2 * 2
    s = np.abs(one.momentum_shake(9000)) / (one.mp * one.r * w2)
    vee = g["front_axis"] + g["rear_axis"]
    left = abs(math.cos(math.radians(vee)))
    say("Long-rod limit", abs(s.max() - left) < 1e-3 and np.ptp(s) < 1e-3,
        f"Very long rod, massless, pistons balanced by one piston's worth of counterweight: a steady {s.max():.4f} of one piston's force is left; cos {vee:g}° = {left:.4f}")
    try:
        value({"value": 1}, "test")
        say("Missing status", False, "An input without evidence status was accepted")
    except SystemExit:
        say("Missing status", True, "An input without evidence status stops the script")
    return good, lines


def original_masses(spec):
    """Masses that stand in for the original's, which are not held."""
    masses = spec["masses"] | {k: v for k, v in spec["original_masses"]["stand_in"].items() if k != "_note"}
    return {k: value(v, k) for k, v in masses.items()}


def main():
    spec = json.loads((HERE / "inputs.json").read_text())
    g = {k: value(v, k) for k, v in spec["geometry"].items()}
    m = {k: value(v, k) for k, v in spec["masses"].items()}
    good, lines = checks(g, m)
    print("\n".join(lines))
    if not good:
        raise SystemExit("a check failed; nothing written")
    if "--check" in sys.argv:
        return
    data = np.load(ROOT / "tools/cylinder/pressure-histories.npz")
    strong, family, centre, early, openings = (value(spec["pressures"][k], k) for k in ("strong_cycle", "burn_family", "burn_centre", "early_centre", "throttle_openings"))
    fast, middle, slow = (str(b) for b in family)
    scales = value(spec["original_masses"]["scale"], "scale")
    value(spec["original_masses"]["crank_unbalance"], "crank_unbalance")
    base = Train(g, m)
    trains = [("custom", "custom", "as drawn", base), ("custom", "custom", "best counterweight", Train(g, m, unbalance=base.best_unbalance()))]
    m_original = original_masses(spec)
    for s in scales:
        t = Train(g, m_original, s)
        t.unbalance = t.best_unbalance() / 1e6
        trains.append(("original_rxv", "original", f"masses x {s:g}, best counterweight", t))

    pin_area, main_area = g["pin_d"] * g["rod_bearing_width"], g["main_d"] * g["main_bearing_width"]
    rows, kept = [], {"crank_deg": np.arange(N)}
    for source, engine, build, t in trains:
        keys = [k.split("|") for k in data.files if k.startswith(source + "|")]
        for rpm in sorted({int(k[1]) for k in keys}):
            burns = {(middle, str(centre)): "", (fast, str(centre)): ", fast burn", (slow, str(centre)): ", slow burn", (fast, str(early)): ", fast early burn"}
            cases = [(f"full throttle, {'untuned' if k[3] == '1.000' else 'raised inlet'}{burns[k[4], k[5]]}", data["|".join(k)], 1.0) for k in keys if int(k[1]) == rpm and k[2] == str(max(openings))]
            cases += [("light throttle", data["|".join(k)], 1.0) for k in keys if int(k[1]) == rpm and k[2] == str(min(openings)) and k[4] == middle]
            raised = [c for c in cases if c[0] == "full throttle, raised inlet"]
            cases += [("strongest cycle, raised inlet", raised[0][1], strong)] if raised else []
            cases += [("no gas load", None, 1.0)]
            for name, p, factor in cases:
                p = np.full(N, AMBIENT) if p is None else p[:N].astype(float)
                if factor != 1.0:                                       # scale the burn's share only, near firing
                    p = np.where((np.arange(N) < 120) | (np.arange(N) > 700), p * factor, p)
                a = t.loads(p, rpm)
                kept[f"{engine}|{build}|{rpm}|{name}"] = np.array([*a["rod"], *a["main"], *a["thrust"]]).astype("c8")
                row = dict(engine=engine, build=build, rpm=rpm, case=name)
                for label, f, area in (("front_rod", a["rod"][0], pin_area), ("rear_rod", a["rod"][1], pin_area), ("left_main", a["main"][0], main_area), ("right_main", a["main"][1], main_area)):
                    i = int((np.abs(f) >= np.abs(f).max() * (1 - 1e-9)).argmax())      # the first of equal peaks: without gas load the second turn repeats the first
                    size, way = polar(f[i])
                    row |= {f"{label}_peak_N": round(size), f"{label}_peak_MPa": round(size / area, 1), f"{label}_mean_MPa": round(np.abs(f).mean() / area, 1), f"{label}_at_deg": i, f"{label}_points_deg": round(way)}
                feed = np.exp(1j * math.radians(g["oil_feed"]))
                for label, f in (("left", a["main"][0]), ("right", a["main"][1])):
                    near = np.abs(np.degrees(np.angle(f / feed))) < 30
                    row[f"{label}_feed_peak_MPa"] = round(np.abs(f[near]).max() / main_area, 1) if near.any() else 0.0
                    row[f"{label}_feed_share"] = round(float((near & (np.abs(f) > 0.25 * np.abs(f).max())).mean()), 3)
                row["side_thrust_N"] = round(max(np.abs(x).max() for x in a["thrust"]))
                row["shake_N"] = round(np.abs(a["shake"]).max())
                row["rock_Nm"] = round(np.abs(a["rock"]).max(), 1)
                row["torque_mean_Nm"] = round(a["torque"].mean(), 1)
                e = np.cumsum(a["torque"] - a["torque"].mean()) * math.radians(1)
                row["speed_swing_pct"] = round(100 * np.ptp(e) / (t.inertia * (rpm * math.pi / 30) ** 2), 1)
                rows.append(row)
    with open(HERE / "cases.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    if "--histories" in sys.argv:
        np.savez_compressed(HERE / "load-histories.npz", **kept)
    report(spec, g, m, base, rows, lines, kept)


def pick(rows, **want):
    return [r for r in rows if all(r[k] == v for k, v in want.items())]


def report(spec, g, m, t, rows, lines, kept):
    best, w9 = t.best_unbalance(), (9000 * math.pi / 30) ** 2
    ends = t.mr * t.c / t.l
    rot, rec = 2 * (t.mr - ends) * t.r * 1e6, (t.mp + ends) * t.r * 1e6
    out = ["# Bearing loads and balance: results", "",
           "Written by `bearing_loads.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json` and the uncalibrated pressures in `tools/cylinder`. The original's piston, rod and crank masses are assumed.", "",
           "## Checks", "", "| Check | Result | |", "|---|---|---|", *lines, "",
           "## Balance", "", "Unbalance is mass times distance from the crank's axis, on the side away from the crankpin.", "",
           "| Item | g mm |", "|---|---|",
           f"| Needed for the rotating ends of both rods | {rot:,.0f} |",
           f"| Needed as well for the pistons and upper rod ends ({g['front_axis'] + g['rear_axis']:g}° V: one cylinder's worth) | {rec:,.0f} |",
           f"| Best value found, smallest peak shaking force | {best:,.0f} |",
           f"| Crank as drawn | {m['crank_unbalance']:,.0f} ({100 * m['crank_unbalance'] / best:.0f}% of the best value) |", "",
           f"One rod with cap, shells and bolts is {t.mr * 1e3:.0f} g, mass centre {t.c * 1e3:.1f} mm from the big end; {ends * 1e3:.0f} g counts as reciprocating and {(t.mr - ends) * 1e3:.0f} g as rotating. One piston with pin, rings and clips is {t.mp * 1e3:.0f} g.", "",
           "| Speed | Shaking force as drawn, N | With the best counterweight, N | Rocking couple as drawn, N m |", "|---|---|---|---|"]
    for rpm in (3000, 5000, 7600, 9000):
        a, b = (pick(rows, engine="custom", build=x, rpm=rpm, case="no gas load")[0] for x in ("as drawn", "best counterweight"))
        out.append(f"| {rpm:,} | {a['shake_N']:,} | {b['shake_N']:,} | {a['rock_Nm']} |")
    short = best - m["crank_unbalance"]
    dens = value(spec["limits"]["heavy_metal_density"], "heavy_metal_density") - 1e3 * value(spec["limits"]["steel_density"], "steel_density")
    if short > 0.02 * best:
        out += ["", f"The crank is short by {short:,.0f} g mm. Heavy-metal plugs centred 45 mm from the axis would need {short / 45 / dens:,.1f} cm³ in all, replacing steel, and would add {short / 45:,.0f} g (calculated from a recalled density).", ""]
    else:
        out += ["", f"The counterweight, with its balance plugs, is within {abs(short) / best:.1%} of the best value.", ""]
    shown = ("full throttle, untuned", "full throttle, raised inlet", "full throttle, raised inlet, fast early burn", "strongest cycle, raised inlet", "no gas load")
    cols = ("Rod bearing", "Left main", "Right main")
    for engine, build, speeds in (("custom", "as drawn", (3000, 5000, 7600, 9000)), ("custom", "best counterweight", (3000, 5000, 7600, 9000)),
                                  ("original", "masses x 0.75, best counterweight", (5000, 9000, 11000, 11500)), ("original", "masses x 1, best counterweight", (5000, 9000, 11000, 11500))):
        out += [f"## {engine.capitalize()} engine, {build}", "", "Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.", "",
                "| Speed | Case | " + " | ".join(cols) + " | Main, mean over cycle, MPa | Piston side thrust, kN |", "|---|---|---|---|---|---|---|"]
        for rpm in speeds:
            for r in pick(rows, engine=engine, build=build, rpm=rpm):
                if r["case"] not in shown:
                    continue
                rod = max(("front_rod", "rear_rod"), key=lambda k: r[k + "_peak_N"])
                cell = lambda k: f"{r[k + '_peak_N'] / 1e3:.1f} ({r[k + '_peak_MPa']:.0f})"
                out.append(f"| {rpm:,} | {r['case']} | {cell(rod)} | {cell('left_main')} | {cell('right_main')} | {max(r['left_main_mean_MPa'], r['right_main_mean_MPa'])} | {r['side_thrust_N'] / 1e3:.1f} |")
        out.append("")
    out += ["## Main bearing load against the oil feed hole", "", f"The feed hole is at {g['oil_feed']:.0f}° (rearward is 0°, up is 90°). The table gives the highest bearing pressure while the load points within 30° of the hole, and the share of the cycle spent there with more than a quarter of the peak load. Custom engine, full throttle, raised inlet.", "",
            "| Build | Speed | Left: MPa, share | Right: MPa, share | Left peak points to | Right peak points to |", "|---|---|---|---|---|---|"]
    for build in ("as drawn", "best counterweight"):
        for rpm in (3000, 5000, 7600, 9000):
            r = pick(rows, engine="custom", build=build, rpm=rpm, case="full throttle, raised inlet")[0]
            out.append(f"| {build} | {rpm:,} | {r['left_feed_peak_MPa']}, {100 * r['left_feed_share']:.0f}% | {r['right_feed_peak_MPa']}, {100 * r['right_feed_share']:.0f}% | {r['left_main_points_deg']}° | {r['right_main_points_deg']}° |")
    out += ["", "## Flywheel", "", f"Crank, rotor and gears have {(m['crank_inertia'] + m['attached_inertia']) / 1e6:.5f} kg m² (measured in the model). Swing in speed over a cycle, highest to lowest, as a share of the mean speed. The clutch basket, which always turns with the crank, is left out. Above about 30% the formula is only a sign that the swing is very large.", "",
            "| Speed | A tenth of the throttle's area open | Full throttle, untuned |", "|---|---|---|"]
    for rpm in (2000, 3000, 5000):
        a, b = (pick(rows, engine="custom", build="as drawn", rpm=rpm, case=c)[0]["speed_swing_pct"] for c in ("light throttle", "full throttle, untuned"))
        show = lambda v: f"{v}%" if v <= 30 else "far above 30%"
        out.append(f"| {rpm:,} | {show(a)} | {show(b)} |")
    out += ["", "The loads assume a steady crank speed, so at 2,000 rpm they are less exact than at high speed.", ""]
    (HERE / "results.md").write_text("\n".join(out))
    draw(t, w9, kept)


def draw(t, w9, k):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, blue, orange = "#26303a", "#1f6fb2", "#d06a1b"
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#9aa4ad", "text.color": ink, "axes.labelcolor": ink, "xtick.color": ink, "ytick.color": ink})
    fig, ax = plt.subplots(1, 2, figsize=(12, 5), width_ratios=(1, 1.35))
    s = np.linspace(0, 45000, 181)
    keep = t.unbalance
    t.unbalance = 0.0
    bare = t.momentum_shake(9000)
    t.unbalance = keep
    ax[0].plot(s / 1e3, [np.abs(bare - v / 1e6 * w9 * t.pin).max() / 1e3 for v in s], color=blue, lw=2)
    for v, name, dy in ((keep * 1e6, "crank as drawn", 1.0), (t.best_unbalance(), "best", 1.4)):
        y = np.abs(bare - v / 1e6 * w9 * t.pin).max() / 1e3
        ax[0].plot(v / 1e3, y, "o", color=orange)
        ax[0].annotate(f"{name}: {y:.1f} kN", (v / 1e3, y), (v / 1e3 + (1 if dy == 1.0 else -4), y + (dy if dy == 1.0 else -2)))
    ax[0].set(xlabel="Counterweight effect of the crank, kg mm", ylabel="Peak shaking force at 9,000 rpm, kN", ylim=(0, None), title="Shaking force against counterweight")
    for build, colour in (("as drawn", orange), ("best counterweight", blue)):
        ax[1].plot(k["crank_deg"], np.abs(k[f"custom|{build}|9000|full throttle, raised inlet"][2]) / 1e3, color=colour, lw=2, label=f"Crank {build}" if build == "as drawn" else "Crank with best counterweight")
    ax[1].set(xlabel="Crank angle after front firing top dead centre, degrees", ylabel="Load, kN", xlim=(0, 720), ylim=(0, None), xticks=range(0, 721, 90), title="Left main bearing load at 9,000 rpm, full throttle")
    ax[1].legend(frameon=False)
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
        a.grid(axis="y", color="#e3e7ea", lw=0.7)
        a.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(HERE / "bearing-loads.png", dpi=110)


if __name__ == "__main__":
    main()
