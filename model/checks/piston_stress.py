"""Stress in the piston, and the bearing pressure and bending of its gudgeon pin.

    python3 model/checks/piston_stress.py [piston.step]

Two load cases: gas pressure at the lowest full-throttle speed, where inertia helps least, and the pull of the piston's own mass at
the rev limit. The piston is solved as a half, cold and with no thermal stress. Needs the packages named in small_solve.py.
"""
import math
import pathlib
import re
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths
from small_solve import Solid

STRONG = 1.2                # the strongest single cycles over the average one (docs/design-basis.md, case B)
GAS = 7.2                   # MPa, average cycle at 2,000 rpm on the 42 N m curve (docs/design-basis.md, section 3)
FATIGUE, TENSILE = 90, 300  # MPa, recalled: 2618-T61 at about 200 C, reversed fatigue strength and tensile strength
PIN_FATIGUE, PIN_TENSILE = 550, 1400  # MPa, recalled: case-hardened pin steel
CHAMFER = 0.5               # mm at each end of the pin, assumed
DENSITY = float(re.search(r"density: ([\d.]+)", (paths.PROJECT / "piston.part.txt").read_text()).group(1))  # g/mm3


def value(part, name):
    text = (paths.PROJECT / f"{part}.part.txt").read_text(encoding="utf-8")
    found = re.search(rf"(?:param|let) {name}(?:: \w+)? = ([\d.]+)", text)
    if not found:
        raise SystemExit(f"{part}.part: no {name}")
    return float(found.group(1))


bore, pin_d, crown = value("piston", "bore"), value("piston", "pin_d"), value("piston", "comp_h")
stroke, rod, width = value("crank", "stroke"), value("rod", "length"), value("small_end_bush", "width")
length, limit = value("wrist_pin", "length"), value("crank", "rev_limit")
hollow = pin_d - float(re.search(r"circle\(d: d - ([\d.]+)\)$", re.search(r"tube = (.*) \}", (paths.PROJECT / "wrist_pin.part.txt").read_text())[1])[1])
inner = float(re.search(r"boss_plan on yz\(([\d.]+)\)", (paths.PROJECT / "piston.part.txt").read_text())[1])
end = length / 2 - CHAMFER
force = GAS * math.pi / 4 * bore ** 2

print("Gudgeon pin, by hand. Gas force on the average and the strongest cycle, inertia left out")
section = math.pi / 32 * (pin_d ** 4 - hollow ** 4) / pin_d
for name, f in ("average", force), ("strongest", force * STRONG):
    low, high = (f / 2 * (inner + (end - inner) * share - width / 4) / section for share in (1 / 3, 1 / 2))
    print(f"  {name}: {f / 1e3:.1f} kN; pressure on the bosses {f / 2 / (pin_d * (end - inner)):.0f} MPa, in the small end bush {f / (pin_d * width):.0f} MPa; "
          f"bending {low:.0f} to {high:.0f} MPa, factor {1 / (high / 2 / PIN_FATIGUE + high / 2 / PIN_TENSILE):.2f} at the higher figure")

step = sys.argv[1] if len(sys.argv) > 1 else paths.scratch("piston.step")
if len(sys.argv) < 2:
    paths.cad(paths.PROJECT, "--only", "piston.part", "--step", step)
solid = Solid(step, 65000, 0.33, size=2.0, per_turn=36, finest=0.4, half="x", fine_at=[(13, 13, 20, 6, 0.8), (13, -13, 20, 6, 0.8)])
c, n = solid.centres, solid.units
top = (c[:, 2] > crown - 6.6) & ((n[:, 2] > 0.05) | ((np.hypot(c[:, 0], c[:, 1]) > bore / 2 - 0.5) & (np.abs(n[:, 2]) < 0.3)))
gas = solid.pressure(np.where(top, GAS, 0))
lost = 1 + gas[2::3].sum() / (GAS * math.pi / 8 * (bore - 0.06) ** 2)
if abs(lost) > 0.02:
    raise SystemExit(f"the crown's faces were not all found: {lost:.1%} of the load is missing")
in_bore = (np.abs(np.hypot(c[:, 1], c[:, 2]) - pin_d / 2) < 0.08) & (c[:, 0] > inner - 0.1) & (c[:, 0] < end)


def pin(up):
    """The pin's push on the bore: a cosine round it, falling to a fifth at the pin's end, because the pin bends."""
    side = in_bore & ((c[:, 2] > 0) == up)
    share = np.abs(c[:, 2]) / (pin_d / 2) * (1 - 0.8 * (c[:, 0] - inner) / (end - inner))
    return solid.pressure(np.where(side, share, 0))


def balanced(load, up):
    push = pin(up)
    return load - push * load[2::3].sum() / push[2::3].sum()


# the cylinder guides the skirt; the pin holds the height
for z in (-10, crown - 2):
    solid.hold((0, bore / 2, z), "y")
solid.hold((0, 0, crown - 4), "z")
fast = stroke / 2 * (limit * math.pi / 30) ** 2 * (1 + stroke / 2 / rod)
pull = solid.body(DENSITY, (0, 0, fast))
print(f"Piston, {solid.count} nodes in the half. Mass {2 * solid.volume.sum() * DENSITY:.0f} g; pull at {limit:.0f} rpm {2 * pull[2::3].sum() / 1e3:.1f} kN")
results = [solid.solve(load) for load in (balanced(gas, True), balanced(pull, False))]
where = solid.points[:, 0] > 0.5
sharp = [np.linalg.eigvalsh(tensor) for _, tensor, _ in results]
for name, values in (("tension, gas", sharp[0][:, 2]), ("compression, gas", -sharp[0][:, 0]), ("tension, pull", sharp[1][:, 2])):
    print(f"  {name}: " + "; ".join(f"{v:.0f} MPa at {p}" for v, p in solid.highest(np.where(where, values, -1e9), 4)))
factor = solid.factor([results[0][1], results[1][1]], FATIGUE, TENSILE)
bearing = (np.hypot(solid.points[:, 1], solid.points[:, 2]) < pin_d / 2 + 0.6) & (solid.points[:, 0] < end + 0.5)
for name, zone in (("away from the pin bore", ~bearing), ("in the pin bore, where the assumed spread of the pin's push decides the stress", bearing)):
    print(f"  lowest fatigue factors {name}, on recalled strengths: "
          + "; ".join(f"{1 / v:.2f} at {p}" for v, p in solid.highest(np.where(where & zone, 1 / factor, -1e9), 5)))
