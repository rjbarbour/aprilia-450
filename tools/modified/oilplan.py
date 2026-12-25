#!/usr/bin/env python3
"""Sums behind the oil filter and the oil analysis plan of the modified original engine (issue #76).

Run from the repository root:
    python3 tools/modified/oilplan.py     writes oilplan.md beside this script
Every result is calculated from inputs with the status given in service-inputs.json, inputs.json and
tools/budgets/inputs.json. Nothing has been built or measured.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPEC, OIL = (json.loads((HERE / n).read_text()) for n in ("service-inputs.json", "inputs.json"))
BUDGET = json.loads((ROOT / "tools/budgets/inputs.json").read_text())["oil"]


def value(entry, name):
    if not entry or "value" not in entry or not entry.get("status"):
        raise SystemExit(f"{name} is missing or has no evidence status")
    return entry["value"]


def get(group, name):
    return value(SPEC[group].get(name), f"{group}.{name}")


def table(head, rows):
    return ["| " + " | ".join(map(str, r)) + " |" for r in (head, ["---"] * len(head), *rows)] + [""]


def paper(pleat):
    """Area of folded paper in the element, cm2."""
    outer, inner, length = get("filter", "size")
    return 2 * int(math.pi * inner / pleat) * (outer - inner) / 2 * (length - get("filter", "ends")) / 100


def loss(area, flow, viscosity):
    """Pressure lost in clean paper, kPa. Area in cm2, flow in l/min, viscosity in Pa s."""
    thick, ease = value(BUDGET.get("element_paper"), "element_paper")
    return flow / 60000 / (area * 1e-4) * viscosity * thick / 1000 / ease / 1000


def volumes():
    now, extra = (value(OIL["oil"].get(k), k) for k in ("change_now", "extra"))
    return now, extra, value(OIL["oil"].get("density"), "density")


def tank_mass():
    """Least and most mass in g of a separate box for the added oil."""
    a, b = (s / 10 for s in get("tank", "box"))
    c = volumes()[1] * 1000 * get("tank", "spare") / a / b
    shell = 2 * (a * b + b * c + a * c) * get("tank", "wall") / 10 * get("tank", "aluminium")
    return [shell + f for f in get("tank", "fittings")]


def steps():
    """Hours at each sample and interval of the plan."""
    speed = get("analysis", "speed")
    return get("analysis", "samples") + [km / speed for km in get("analysis", "steps_km")]


def projected(limit, now, then):
    """Highest reading after `now` hours that a steady rate would carry to `limit` after `then` hours."""
    return limit * now / then


def main():
    out = ["# Oil filter and oil analysis of the modified original engine: sums", "",
           "Written by `oilplan.py`; do not edit by hand. Every figure is calculated from the inputs in `service-inputs.json`, `inputs.json` and `tools/budgets/inputs.json`, whose evidence status is given there. Nothing has been built or measured. The plan that uses these figures is [`docs/oil-plan.md`](../../docs/oil-plan.md).", ""]
    outer, inner, length = get("filter", "size")
    flows = get("filter", "flow")
    cold, viscosity = get("filter", "cold_flow"), value(BUDGET.get("cold_viscosity"), "cold_viscosity")
    usual = value(BUDGET.get("element_usual"), "element_usual")
    low, high = get("filter", "bypass")
    out += ["## Filter element", "", f"The element is {outer:g} mm outside, {inner:g} mm inside and {length:g} mm long. The number of folds is not known, so three spacings are compared.", ""]
    rows = []
    for p in get("filter", "pleat"):
        a = paper(p)
        rows.append([f"{p:g}", f"{a:.0f}", f"{flows[1] / a:.3f} ({flows[0] / a:.3f} to {flows[2] / a:.3f})", f"{loss(a, cold, viscosity):.0f}"])
    out += table(["Space between folds, mm", "Paper, cm²", "Hot oil at the rev limit, l/min for each cm² (range)", f"Pressure lost near 0 °C at {cold:g} l/min, clean, kPa"], rows)
    out += [f"Usual car filters pass {usual[0]:g} to {usual[1]:g} l/min for each cm² (recalled). Usual bypass valves open at {low:g} to {high:g} kPa (documented). The flow near 0 °C is the custom engine's with its bypass open, and the oil's thickness there is assumed.", "",
            "**Spring behind the element.** If the element is meant to lift off its seat and let oil past when it is blocked, the spring sets the pressure at which that happens. The force depends on which area the pressure acts on, which has not been measured:", ""]
    out += table(["Area that the pressure acts on", *(f"Spring force for {p:g} kPa, N" for p in (low, high))],
                 [[n, *(f"{p / 1000 * math.pi / 4 * d * d:.0f}" for p in (low, high))] for n, d in ((f"The {inner:g} mm hole", inner), (f"The whole {outer:g} mm end", outer))])
    now, extra, density = volumes()
    tank = tank_mass()
    out += ["## Added mass", ""] + table(["Item", "Mass, kg"], [
        [f"{extra:g} litres more oil", f"{extra * density:.2f}"],
        ["Aluminium box for it, with ports, brackets and hose", f"{tank[0] / 1000:.2f} to {tank[1] / 1000:.2f}"],
        ["Together", f"{extra * density + tank[0] / 1000:.1f} to {extra * density + tank[1] / 1000:.1f}"]])
    out += ["The box is a plain shape chosen for the sum. The space on the motorcycle has not been measured.", ""]
    limits, honda = get("analysis", "limits"), get("analysis", "honda")
    h = steps()
    name = [f"{h[0]:g} hours", f"{h[1]:g} hours", *(f"{km:,} km" for km in get("analysis", "steps_km"))]
    pairs = [(0, 1), (1, 2), (2, 3)]
    out += ["## Readings that support a longer interval", "",
            f"The highest reading that would still be inside the limit at the longer interval, if the metal in the oil went on rising at the same rate, rounded down to a whole number. Kilometres are turned into hours at {get('analysis', 'speed'):g} km/h (assumed), so {get('analysis', 'steps_km')[0]:,} km is {h[2]:g} hours and {get('analysis', 'steps_km')[1]:,} km is {h[3]:g} hours. All figures are parts per million.", ""]
    out += table(["Metal", "Limit", *(f"Reading at {name[a]}, for {name[b]}" for a, b in pairs), "One Honda CRF450L at 1,000 miles", "Honda average at about 580 miles"],
                 [[k, v, *(f"{math.floor(projected(v, h[a], h[b]) + 1e-9)}" for a, b in pairs), *honda[k]] for k, v in limits.items()])
    total = now + extra
    out += [f"The same wear gives a reading {total / now:.2f} times as high in the original's {now:g} litres as in {total:g} litres, so readings from the two cannot be compared directly.", "",
            "## Correction for oil added between changes", "",
            "Oil lost takes metal with it, and new oil thins what is left. If oil is lost and replaced evenly, the reading should be multiplied by:", ""]
    out += table(["Oil added since the change, litres", "Multiply the reading by"], [[f"{t:g}", f"{1 + t / 2 / total:.2f}"] for t in (0.25, 0.5, 1)])
    n = 3
    out += [f"Three samples cost about £{n * get('analysis', 'kit_price'):.0f} at £{get('analysis', 'kit_price'):.2f} each.", ""]
    text = "\n".join(out)
    (HERE / "oilplan.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
