#!/usr/bin/env python3
"""Try the method for measuring valve-to-piston clearance on the model of the modified original engine (issue #73).

The method subtracts the valve's lift from the distance it can move before it touches the piston, at each crank angle.
Here both come from the sizes in model/original, in place of a dial gauge.

Run from the repository root:
    python3 tools/modified/valve_clearance.py     writes valve-clearance.md beside this script
Every result is calculated. The valve lift, the pockets and most sizes round them are assumed, so the gaps say nothing
about a real engine. They show what the method reports and how much each error matters.
"""
import json
import math
from pathlib import Path

import oilplan as op
import original

HERE = Path(__file__).resolve().parent
D = original.sizes()
MOD = json.loads((HERE / "inputs.json").read_text())
ANGLES = [a / 2 for a in range(-80, 81)]  # crank degrees from overlap top dead centre
VALVES = {"inlet": ("in_lift_at", "in_pocket", "in_angle", "in_head_d"), "exhaust": ("ex_lift_at", "ex_pocket", "ex_angle", "ex_head_d")}
get = op.get


def fall(crank):
    """How far the piston stands below the top of its stroke, mm."""
    t, rod = D["stroke"] / 2, D["rod_len"]
    return t + rod - t * D["cos"](crank) - math.sqrt(rod ** 2 - (t * D["sin"](crank)) ** 2)


def free(valve, crank):
    """How far the valve can open before it touches the floor of its pocket, mm along the valve."""
    _, pocket, angle, _ = VALVES[valve]
    return D[pocket] + fall(crank) * D["cos"](D[angle])


def gap(valve, crank, late=0.0):
    """Gap along the valve. `late` turns the camshaft later by that many crank degrees."""
    return free(valve, crank) - D[VALVES[valve][0]](crank - late)


def least(valve, late=0.0):
    """The least gap, to 0.01 mm, and the crank angle where it falls."""
    found = min((gap(valve, a, late), a) for a in ANGLES)
    return round(found[0], 2), found[1]


def stretch():
    """Stretch of the rod at the top of the stroke at 10% over the limiter, mm, from the piston's inertia alone."""
    rpm = MOD["speed"]["limiter_new"]["value"] * MOD["speed"]["overspeed"]["value"]
    masses = json.loads((HERE.parents[1] / "tools/cranktrain/inputs.json").read_text())["original_masses"]["stand_in"]
    kg = masses["piston_group"]["value"] / 1000 * MOD["piston"]["heavier"]["value"]
    r, rod = D["stroke"] / 2, D["rod_len"]
    force = kg * r / 1000 * (rpm * math.pi / 30) ** 2 * (1 + r / rod)
    return force * rod / get("clearance", "steel") / get("clearance", "rod_area")


def main():
    want, floor = get("clearance", "least"), get("clearance", "floor")
    out = ["# Valve-to-piston clearance: the method tried on the model", "",
           "Written by `valve_clearance.py`; do not edit by hand. The method and the criterion are in [`docs/valve-clearance-method.md`](../../docs/valve-clearance-method.md). Every figure is calculated from the model of the original engine in [`model/original`](../../model/original/README.md). **The valve lift and the depth of the valve pockets there are assumed, and the pockets were drawn to leave about 1.5 mm. The gaps below therefore say nothing about a real engine.** The modified engine's pockets and valves are the same as the original's.", "",
           "## Readings at each crank angle", "",
           "Crank angles count from top dead centre at the end of the exhaust stroke. Distances are in mm along the valve.", ""]
    rows = []
    for a in range(-40, 41, 5):
        cells = [f"{a:+d}" if a else "0"]
        for v in VALVES:
            cells += [f"{free(v, a):.2f}", f"{free(v, a) - gap(v, a):.2f}", f"{gap(v, a):.2f}"]
        rows.append(cells)
    out += op.table(["Crank angle", *(f"{v.capitalize()}: {n}" for v in VALVES for n in ("free travel", "valve lift", "gap"))], rows)
    rows = []
    for v in VALVES:
        g, a = least(v)
        at = 10 if v == "inlet" else -10
        verdict = "meets the target" if g >= want[v] else "between the floor and the target" if g >= floor[v] else "below the floor"
        rows.append([v.capitalize(), f"{g:.2f}", f"{a:+g}", f"{gap(v, at):.2f} at {at:+d}", f"{want[v]:g}", f"{floor[v]:g}", verdict])
    out += ["## Least gap against the criterion", ""] + op.table(["Valve", "Least gap, mm", "At crank angle", "Gap at the usual checking angle, mm", "Target, mm", "Floor, mm", "Result for the drawn pocket"], rows)
    out += ["As a check on the arithmetic, the 3D model's own measurement gives 1.48 mm as the least gap of any valve, at 10° steps ([`model/original/README.md`](../../model/original/README.md)). It measures the shortest distance in any direction, while this sum follows the valve's own line.", ""]
    shifts = get("clearance", "shift")
    out += ["## Effect of camshaft timing", "", "Least gap, mm, with the camshaft turned. A worn chain makes the camshaft later.", ""]
    out += op.table(["Valve", *(f"{abs(s)}° {'later' if s > 0 else 'earlier'}" for s in shifts)], [[v.capitalize(), *(f"{least(v, s)[0]:.2f}" for s in shifts)] for v in VALVES])
    tooth = 720 / D["cam_teeth"] * get("clearance", "cam_teeth_out")
    clash = {(v, way): least(v, way * tooth)[0] for v in VALVES for way in (1, -1)}
    word = lambda g: f"{g:.2f} mm left" if g > 0 else f"the valve meets the piston, by {-g:.2f} mm"  # noqa: E731
    out += [f"One tooth on the {D['cam_teeth']}-tooth camshaft sprocket is {tooth:.1f} crank degrees. In the model that leaves:", "",
            f"- camshaft one tooth late: inlet, {word(clash['inlet', 1])}; exhaust, {word(clash['exhaust', 1])}",
            f"- camshaft one tooth early: inlet, {word(clash['inlet', -1])}; exhaust, {word(clash['exhaust', -1])}", "",
            "## What closes the gap when the engine runs", ""]
    rows, total = [], {v: 0 for v in VALVES}
    for name, x in get("clearance", "running").items():
        cells = []
        for v, late in (("inlet", -2), ("exhaust", 2)):
            mm = least(v)[0] - least(v, late)[0] if x == "shift" else stretch() if x == "stretch" else x
            total[v] += mm
            cells.append(f"{mm:.2f}")
        rows.append([name, *cells])
    rows += [["**Sum, if all act together**", *(f"{total[v]:.2f}" for v in VALVES)], ["Target", *(f"{want[v]:.2f}" for v in VALVES)],
             ["**Left for a valve that does not follow its cam**", *(f"{want[v] - total[v]:.2f}" for v in VALVES)]]
    out += op.table(["Cause", "Inlet, mm", "Exhaust, mm"], rows)
    out += ["The effect of a valve that leaves its cam at high speed is not calculated, because the original's springs have not been measured.", ""]
    deep = {v: max(0, want[v] - least(v)[0]) for v in VALVES}
    volume = {v: 2 * math.pi / 4 * (D[VALVES[v][3]] + 3) ** 2 * deep[v] / 1000 for v in VALVES}
    swept = math.pi / 4 * D["bore"] ** 2 * D["stroke"] / 1000
    ratio = MOD["piston"]["new_ratio"]["value"]
    room = swept / (ratio - 1)
    out += ["## What a deeper pocket costs", "", "To meet the target, the drawn pockets would have to be " + " and ".join(f"{deep[v]:.2f} mm deeper for the {v} valves" for v in VALVES if deep[v]) + ". "
            f"That adds up to {sum(volume.values()):.2f} cm³ to each combustion chamber, which would take {ratio:g}:1 down to {1 + swept / (room + sum(volume.values())):.2f}:1 unless the crown is made higher elsewhere. The figure takes each pocket as a full circle, so it is an upper limit.", ""]
    text = "\n".join(out)
    (HERE / "valve-clearance.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
