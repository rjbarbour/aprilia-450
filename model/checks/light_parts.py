"""Stress in the small parts that were lightened in issue #167: lay gear, timing lay shaft, oil pump gear and upper mount spacer.

    python3 model/checks/light_parts.py > model/checks/results-VERSION/light_parts.txt

Needs no build. Sizes are read from the part files, and the spring and lift data from tools/. Hand formulae, not a solve.
"""
import csv
import math
import pathlib
import re
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths

LOAD_FACTOR = 1.5      # assumed: friction at the lobes and uneven running, on the slow-running spring torque
CLAMP = 26.6e3         # N, assumed: clamp load of the M10 frame bolt
OIL = 10e5             # Pa, assumed: relief pressure and cold oil
OIL_FLOW = 20 / 6e4    # m3/s, assumed: pump delivery at the top of the range
PUMP_EFFICIENCY = 0.5  # assumed
CRANK_SPEED = 9000     # rev/min, at which that flow is delivered
LOW_SPEED = 3          # assumed: allowance for thick, cold oil on the pump torque


def size(part, pattern):
    found = re.search(pattern, (paths.PROJECT / f"{part}.part.txt").read_text(encoding="utf-8"))
    if not found:
        raise SystemExit(f"{part}.part: found nothing like {pattern}")
    return float(found.group(1))


def tube_shear(torque, outside, inside):
    """Shear stress at the surface of a round tube, MPa, from N m and mm."""
    return torque * 1e3 * outside / 2 / (math.pi / 32 * (outside ** 4 - inside ** 4))


def camshaft_torque():
    """Largest torque that turns both camshafts, N m, running slowly: valve springs on the lift slope, with inlet, exhaust and both cylinders at their worst together."""
    table = (paths.REPO / "tools/valvetrain/results.md").read_text(encoding="utf-8")
    row = lambda name: [float(v) for v in re.search(rf"\| {re.escape(name)} \| ([\d.]+) \| ([\d.]+) \|", table).groups()]
    shut, rate = row("Force, valve shut, N"), row("Rate, N/mm")
    lift = np.array([[float(v) for v in line] for line in list(csv.reader(open(paths.REPO / "tools/cam/candidate-lift.csv")))[1:]])
    angle, rise = np.radians(lift[:, 0]), lift[:, 1]
    slope = np.gradient(rise, angle) / 1e3
    turn = np.radians(np.arange(-180, 180, 0.5))
    # two valves for each kind; the inlet lift curve stands for the exhaust too
    each = [np.interp(turn, angle, 2 * (s + r * rise) * slope, 0, 0) for s, r in zip(shut, rate)]
    one = max((each[0] + np.roll(each[1], k) for k in range(len(turn))), key=np.max)
    return max((one + np.roll(one, k)).max() for k in range(len(turn)))


def lay_shaft_torque(cams):
    """Torque on the timing lay shaft, N m, from the torque that turns both camshafts, with the allowance for friction and uneven running."""
    chain_ratio = size("lay_shaft", r"s = gear\((\d+), module") / size("cam_sprocket", r"gear\((\d+), module")
    return cams * chain_ratio * LOAD_FACTOR


def main():
    cams = camshaft_torque()
    lay = lay_shaft_torque(cams)
    outside, bore = size("lay_shaft", r"sketch core on yz\(-106\) \{ c = circle\(d: ([\d.]+)\)"), size("lay_shaft", r"bore = cut\(.*d: ([\d.]+)\)")
    print("Hand calculation, nothing built or tested. Assumed inputs are at the head of model/checks/light_parts.py.")
    print(f"Torque that turns both camshafts, with all the lobes at their worst together, running slowly: {cams:.1f} N m. On the lay shaft, with the factor of {LOAD_FACTOR}: {lay:.1f} N m")
    for name, hole in ("solid, as before", 0), (f"{bore:g} mm bore", bore):
        shear = tube_shear(lay, outside, hole)
        print(f"Lay shaft, {name}: shear {shear:.0f} MPa, equivalent {shear * 3 ** 0.5:.0f} MPa in plain torsion")

    gear = "lay_gear"
    web = size(gear, r"web_near_plan on yz\(([\d.]+)\)"), size(gear, r"web_far_plan on yz\(([\d.]+)\)"), size(gear, r"web_far = cut\(web_far_plan, depth: ([\d.]+)\)")
    thick = web[1] - web[2] - web[0]
    hub = size(gear, r"near_ring = circle\(r: [\d.]+\) - circle\(r: ([\d.]+)\)")
    hole, middle, count = (size(gear, r"spin\(circle\(d: ([\d.]+), center: \[[\d.]+, 0\]\)"), size(gear, r"center: \[([\d.]+), 0\]\), count"), size(gear, r"\), count: (\d+)\)"))
    metal = 2 * math.pi * middle - count * hole
    print(f"Lay gear, web {thick:.0f} mm: shear {lay * 1e3 / (2 * math.pi * hub ** 2 * thick):.1f} MPa at the hub, {lay * 1e3 / middle / (metal * thick):.1f} MPa between the holes")

    teeth = size("primary_pinion", r"g = gear\((\d+), module"), size("oil_pump_gear", r"g = gear\((\d+), module")
    speed = CRANK_SPEED * math.pi / 30 * teeth[0] / teeth[1]     # the clutch gear between them does not change the ratio
    pump = OIL * OIL_FLOW / PUMP_EFFICIENCY / speed * LOW_SPEED
    near, far = size("oil_pump_gear", r"web_near_plan on yz\((-[\d.]+)\)"), size("oil_pump_gear", r"web_far_plan on yz\((-[\d.]+)\)") - size("oil_pump_gear", r"web_far = cut\(web_far_plan, depth: ([\d.]+)\)")
    hub = size("oil_pump_gear", r"near_ring = circle\(r: [\d.]+\) - circle\(r: ([\d.]+)\)")
    print(f"Oil pump gear, web {far - near:.0f} mm: {pump:.1f} N m at the pump, shear {pump * 1e3 / (2 * math.pi * hub ** 2 * (far - near)):.1f} MPa at the hub")

    out, hole = size("mount_spacer", r"circle\(d: ([\d.]+)\) - circle"), size("mount_spacer", r"- circle\(d: ([\d.]+)\)")
    print(f"Upper mount spacer: a clamp load of {CLAMP / 1e3:g} kN gives {CLAMP / (math.pi / 4 * (out ** 2 - hole ** 2)):.0f} MPa in the tube and on the lugs ({CLAMP / (math.pi / 4 * (18 ** 2 - hole ** 2)):.0f} MPa with the earlier 18 mm tube)")


if __name__ == "__main__":
    main()
