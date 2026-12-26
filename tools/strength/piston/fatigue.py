#!/usr/bin/env python3
"""Fatigue factors of the piston and its gudgeon pin, from the stresses that piston.py saved (issue #250).

    python3 tools/strength/piston/fatigue.py OUT.npz [--life 1e7] [--top 5]

Three readings of the steady stress that uneven heating leaves in the piston are given for each part of it:
  held     the steady stress is cut to what the aged alloy can hold at that temperature without yielding. This is the factor to quote
  whole    the steady stress is counted in full, as an elastic part would keep it
  none     the steady stress has gone, as after long creep
Goodman's line is used on the worst plane, with no credit for mean compression. Stresses in MPa, temperatures in degrees C.
"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "tools/strength"), str(ROOT / "model")]
import paths  # noqa: E402
from fem import directions  # noqa: E402

# Alloy 2618, reversed fatigue strength. 1e7 cycles: forged T61, read from figure 12 of Han and others 2026 (documented, doi.org/10.1002/adem.202503187),
# which plots tests by Robinson and others; below 100 C the 137 of the same group's 2023 tests. 1e8 cycles: table in Giacopini and others 2015 (documented, forged 2618-T6)
FATIGUE = {"1e7": ([20, 100, 200, 250, 300, 330], [137, 137, 116, 95, 63, 44]),       # the last point is extrapolated
           "1e8": ([20, 150, 200, 260, 315], [123, 100, 82, 65, 49])}
# Tensile strength of metal that has been hot for a long time: 428 at 20 C and 191 at 230 C documented (Han 2023, 2026), 265 after 1,000 h at 204 C documented (DTIC AD0801499), the rest recalled
TENSILE = [20, 163, 204, 230, 260, 315], [428, 350, 265, 191, 150, 90]
YIELD = [20, 200, 250, 300], [321, 228, 111, 54]                                     # fully aged, documented (Giacopini 2015)
PIN = 550., 1400.                                                                    # case-hardened pin steel, recalled, as in model/checks/piston_stress.py
SPEEDS = {"2,000 rpm, 42 N m curve": ["still", "42Nm_2000 push"], "5,000 rpm, upper torque estimate": ["still", "upper_5000 push", "upper_5000 pull"],
          "7,000 rpm, upper torque estimate": ["still", "upper_7000 push", "upper_7000 pull"],
          "9,000 rpm, upper torque estimate": ["still", "upper_9000 push", "upper_9000 pull"], "strongest single cycles at 7,000 rpm": ["still", "strongest push", "upper_7000 pull"]}
AVERAGE = 4                                                                          # the first four above are average cycles
PLANES = directions(300)


def factors(states, fatigue, tensile, limit=None):
    """Lowest factor over the planes at each point, and the lowest and highest stress on that plane."""
    out = np.empty((3, states.shape[1]))
    for c in range(0, states.shape[1], 4000):
        q = slice(c, c + 4000)
        s = np.einsum("knj,dj->knd", states[:, q], PLANES)
        high, low = s.max(0), s.min(0)
        swing, mean = (high - low) / 2, (high + low) / 2
        if limit is not None:
            mean = np.minimum(mean, np.maximum(limit[q, None] - swing, 0))
        used = swing / fatigue[q, None] + np.maximum(mean, 0) / tensile[q, None]
        k, r = used.argmax(1), np.arange(used.shape[0])
        out[:, q] = 1 / np.maximum(used[r, k], 1e-9), (mean - swing)[r, k], (mean + swing)[r, k]
    return out


def lowest(x, result, chosen, count, warmth=None):
    got = []
    for j in np.argsort(np.where(chosen, result[0], 1e9)):
        if len(got) == count or not chosen[j]:
            break
        if all(np.linalg.norm(x[j] - x[i]) > 4 for i in got):
            got.append(j)
            heat = "" if warmth is None else f" and {warmth[j]:.0f} C"
            print(f"      {result[0][j]:.2f} at [{', '.join(f'{v:.1f}' for v in x[j])}]{heat}, stress {result[1][j]:.0f} to {result[2][j]:.0f}")


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("file")
    ask.add_argument("--life", choices=list(FATIGUE), default="1e7")
    ask.add_argument("--top", type=int, default=4)
    ask = ask.parse_args()
    d = np.load(ask.file)
    x, warmth, read = d["points"], d["warmth"], d["read"]
    names = set(d["names"])
    speeds = [(k, [n for n in v if n in names]) for k, v in SPEEDS.items()]
    speeds = [(k, v) for k, v in speeds if len(v) > 1 and ("strongest push" in v or not k.startswith("strongest"))]
    part = (paths.PROJECT / "piston.part.txt").read_text(encoding="utf-8")
    size = lambda name: float(re.search(rf"param {name}: length = ([\d.]+)", part).group(1))  # noqa: E731
    bore, hole, crown = size("bore"), size("pin_d"), size("comp_h")
    r = np.hypot(x[:, 0], x[:, 1])
    in_bore = (np.hypot(x[:, 1], x[:, 2]) < hole / 2 + .7) & (x[:, 0] > 1)
    groove = (r > bore / 2 - 4) & (r < bore / 2 - .3) & (x[:, 2] > crown - 16.2) & (x[:, 2] < crown - 6.3)
    regions = {"pin bore": in_bore & read, "ring grooves": groove & read, "rest": ~in_bore & ~groove & read & (x[:, 0] > .3)}
    fatigue, tensile, limit = np.interp(warmth, *FATIGUE[ask.life]), np.interp(warmth, *TENSILE), np.interp(warmth, *YIELD)
    print(f"Piston, reversed fatigue strength at {ask.life} cycles")
    summary = {}
    for name, states in speeds:
        s = np.stack([d[n] for n in states])
        found = dict(held=factors(s, fatigue, tensile, limit), whole=factors(s, fatigue, tensile), none=factors(s - d["still"], fatigue, tensile))
        for region, chosen in regions.items():
            summary[name, region] = [found[k][0][chosen].min() for k in found]
            print(f"  {name}, {region}: held {summary[name, region][0]:.2f}, whole {summary[name, region][1]:.2f}, none {summary[name, region][2]:.2f}")
            lowest(x, found["held"], chosen, ask.top, warmth)
    average = [k for k in list(SPEEDS)[:AVERAGE] if (k, "rest") in summary]
    print("  Lowest on the average cycles: " + "; ".join(f"{region} {min(summary[k, region][0] for k in average):.2f}" for region in regions))
    print(f"\nGudgeon pin, on a recalled fatigue strength of {PIN[0]:.0f} and tensile strength of {PIN[1]:.0f}")
    p = d["pin"]
    for name, states in speeds:
        found = factors(np.stack([d[n + " pin"] for n in states]), np.full(len(p), PIN[0]), np.full(len(p), PIN[1]))
        print(f"  {name}: {found[0].min():.2f}")
        lowest(p, found, np.ones(len(p), bool), 2)
    print("\nHighest pressure of the pin, on the bosses and on the small-end bush")
    n = int(d["bore_points"])
    for name in d["names"][1:]:
        print(f"  {name}: {d[name + ' pressure'][:n].max():.0f}, {d[name + ' pressure'][n:].max():.0f}")


if __name__ == "__main__":
    main()
