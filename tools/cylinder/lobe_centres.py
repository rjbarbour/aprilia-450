#!/usr/bin/env python3
"""What moving the custom engine's lobe centres apart does to torque and leftover exhaust gas.

Run from the repository root:
    python3 tools/cylinder/lobe_centres.py
It uses cylinder.py and its inputs.json, and writes lobe-centres.md. The shifts and the compression ratio
come from the study in model/checks/results-1798042194-40a8/ (lobe_centre_effect.txt) and issue #11.
"""
import copy
import json

import numpy as np

import cylinder as C

INLET_LATER, EXHAUST_EARLIER = 5.1, 6.5      # crank degrees (calculated, issue #11)
RATIO_APART = 11.78                          # compression ratio with the first, shallower piston pockets (calculated, issue #11)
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


def leftover(e, r, tables):
    """Share of the charge at inlet closing that is not fresh, from the pressure and temperature there."""
    k = int(e.first_closed() / e.step)
    return 1 - r["fresh"] / (r["p"][k] * e.vol[k] / (tables[1] * r["T"][k]))


def main():
    spec = json.loads((C.HERE / "inputs.json").read_text())
    shared = {k: C.value(v, k) for k, v in spec["shared"].items()}
    tables = C.gas_tables(shared["equivalence_ratio"])
    now, apart = engine(spec, shared), engine(spec, shared, INLET_LATER, EXHAUST_EARLIER, RATIO_APART)
    both = [float(((e.lift[0] > 0) & (e.lift[1] > 0)).sum() * e.step) for e in (now, apart)]
    L = ["# Moving the lobe centres apart", "",
         "Written by `lobe_centres.py`; do not edit by hand. Every figure is calculated with the cylinder model, which has not been set against any measurement and leaves out pipe waves. Nothing has been built or tested.", "",
         f"Now: lobe centres as drawn, 11.60:1. Apart: inlet {INLET_LATER:g} crank degrees later, exhaust {EXHAUST_EARLIER:g} earlier, {RATIO_APART:g}:1, which is what the shallower piston pockets would give. "
         f"Both valves are off their seats together for {both[0]:.0f} crank degrees now and {both[1]:.0f} apart.", "",
         "| Case | rpm | Torque now, Nm | Apart, Nm | Change | Peak pressure now, MPa | Apart, MPa | Leftover exhaust gas now | Apart |", "|---|---|---|---|---|---|---|---|---|"]
    for name, throttle, boost, speeds in CASES:
        for rpm in speeds:
            a, b = (e.cycle(rpm, throttle, shared["burn_family"][1], shared["burn_centre"], tables, boost) for e in (now, apart))
            left = ["–", "–"] if boost > 1 else [f"{100 * leftover(e, r, tables):.1f}%" for e, r in ((now, a), (apart, b))]
            L.append(f"| {name} | {rpm:,} | {a['torque']:.1f} | {b['torque']:.1f} | {100 * (b['torque'] / a['torque'] - 1):+.1f}% | {a['pmax'] / 1e6:.2f} | {b['pmax'] / 1e6:.2f} | {left[0]} | {left[1]} |")
    L += ["", f"The raised inlet, {RAISED:g} times the outside air pressure, stands for pipe tuning. It blows fresh charge through while both valves are open, so it flatters overlap, "
          "and real pipes would give it only over part of the rev range (recalled). No leftover share is given for it, because some fresh charge leaves through the exhaust."]
    (C.HERE / "lobe-centres.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
