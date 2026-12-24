#!/usr/bin/env python3
"""What moving the custom engine's lobe centres apart did to torque and leftover exhaust gas.

Run from the repository root:
    python3 tools/cylinder/lobe_centres.py
It uses cylinder.py, its inputs.json and the lobe centres drawn in
model/source/camshaft.part.txt, and writes lobe-centres.md. It turns the lobes back to where they stood
before they were moved apart and compares the two.
"""
import copy
import json
import re

import numpy as np

import cylinder as C

CENTRE_BEFORE = 48                           # cam degrees, both lobes (documented: model version 1798067135-89fd)
RATIO_BEFORE = 11.60                         # compression ratio with the deeper piston pockets that went with it (calculated, model/README.md at that version)
RAISED = 1.3                                 # inlet pressure ratio, close to the raised inlet in results.md; stands for pipe tuning (assumed)
CASES = [("Full throttle", 1.0, 1.0, (1500, 2000, 3000, 5000, 7600, 9000)),
         ("Full throttle, raised inlet", 1.0, RAISED, (3000, 5000, 7600, 9000)),
         ("A tenth of the throttle area", 0.1, 1.0, (1500, 3000, 5000)),
         ("Nearly shut, 0.8% of the throttle area", 0.008, 1.0, (1800, 3000))]


def engine(spec, shared, later=0.0, earlier=0.0, ratio=None):
    spec = copy.deepcopy(spec)
    if ratio:
        spec["engines"]["custom"]["compression_ratio"]["value"] = ratio
    e = C.Engine("custom", spec, shared)
    step = [int(round(x / e.step)) for x in (later, -earlier)]
    lift = [np.append(np.roll(a[:-1], n), np.roll(a[:-1], n)[0]) for a, n in zip(e.lift, step)]
    g, cd = e.g, shared["flow_coefficient"]
    e.lift = tuple(lift)
    e.ain = e.flow_area(lift[0], g["inlet_valve"], g["inlet_throat"], cd)
    e.aex = e.flow_area(lift[1], g["exhaust_valve"], g["exhaust_throat"], cd)
    return e


def main():
    spec = json.loads((C.HERE / "inputs.json").read_text())
    shared = {k: C.value(v, k) for k, v in spec["shared"].items()}
    tables = C.gas_tables(shared["equivalence_ratio"])
    source = (C.ROOT / "model" / "source" / "camshaft.part.txt").read_text()
    drawn = {k: float(re.search(rf"param {k}_centre: angle = ([\d.]+)", source).group(1)) for k in ("inlet", "exhaust")}
    later, earlier = (2 * (drawn[k] - CENTRE_BEFORE) for k in ("inlet", "exhaust"))          # crank degrees
    ratio = spec["engines"]["custom"]["compression_ratio"]["value"]
    before, now = engine(spec, shared, -later, -earlier, RATIO_BEFORE), engine(spec, shared)
    both = [float(((e.lift[0] > 0) & (e.lift[1] > 0)).sum() * e.step) for e in (before, now)]
    L = ["# Moving the lobe centres apart", "",
         "Written by `lobe_centres.py`; do not edit by hand. Every figure is calculated with the cylinder model, which has not been set against any measurement and leaves out pipe waves. Nothing has been built or tested.", "",
         f"Before: both lobe centres {CENTRE_BEFORE} cam degrees from top dead centre, {RATIO_BEFORE:.2f}:1 with the deeper piston pockets that this needed. "
         f"Now: as drawn, inlet {drawn['inlet']:g} and exhaust {drawn['exhaust']:g} cam degrees, {ratio:.2f}:1. Both columns use the lobe shapes drawn now. "
         f"Both valves are off their seats together for {both[0]:.0f} crank degrees before and {both[1]:.0f} now.", "",
         "| Case | rpm | Torque before, Nm | Now, Nm | Change | Peak pressure before, MPa | Now, MPa | Leftover exhaust gas before | Now |", "|---|---|---|---|---|---|---|---|---|"]
    for name, throttle, boost, speeds in CASES:
        for rpm in speeds:
            a, b = (e.cycle(rpm, throttle, shared["burn_family"][1], shared["burn_centre"], tables, boost) for e in (before, now))
            left = [f"{100 * r['burned_at_closing']:.1f}%" for r in (a, b)]
            L.append(f"| {name} | {rpm:,} | {a['torque']:.1f} | {b['torque']:.1f} | {100 * (b['torque'] / a['torque'] - 1):+.1f}% | {a['pmax'] / 1e6:.2f} | {b['pmax'] / 1e6:.2f} | {left[0]} | {left[1]} |")
    L += ["", f"The raised inlet, {RAISED:g} times the outside air pressure, stands for pipe tuning. It blows fresh charge through while both valves are open, so it flatters overlap, "
          "and real pipes would give it only over part of the rev range (recalled). Leftover exhaust gas is the burned share of the charge when the inlet valve closes."]
    (C.HERE / "lobe-centres.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
