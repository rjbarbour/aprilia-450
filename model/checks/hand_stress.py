"""Hand checks of the head studs, the barrel's bore wall, the gear teeth and the cam chains.

    python3 model/checks/hand_stress.py

Needs no build. Sizes are read from the part files. Every load and strength below is marked with its evidence status.
"""
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths

GAS, STRONG = 7.2, 1.2            # MPa on the average cycle at 2,000 rpm (calculated, design basis section 3); strongest cycle over average (case B there)
SEAL = 79                         # mm, assumed: the diameter that the gasket seals on, a little outside the bore; the maker's figure is needed
CLAMP_OVER_GAS = 2.5              # recalled: total stud force over the strongest gas force, for a multi-layer steel gasket
STUD_YIELD = 1000                 # MPa, assumed for 4340 hardened and tempered
CASE_YIELD = 165                  # MPa, recalled for A356-T6 at room temperature
HOT = 80                          # K, assumed: barrel, head and studs above the temperature they are tightened at
GROW = 21e-6, 12e-6               # for each K, recalled: aluminium, steel
BARREL_FATIGUE, BARREL_TENSILE = 45, 217  # MPa: assumed; documented for a similar alloy at 150 C (A356 with 0.5% copper, T7, PMC7085052)
PINION_TORQUE = 93                # N m, calculated: highest between crank and clutch with the raised inlet, 2% damping (tools/cranktrain/twist.md)
LAY_TORQUE = 26.1                 # N m, calculated by light_parts.py with both camshafts at their worst together
DYNAMIC = 1.25                    # assumed: tooth load over the steady load
CHAIN_BREAK = 3500                # N, recalled: least breaking load of a 6.35 mm pitch roller chain


def text(part):
    return (paths.PROJECT / f"{part}.part.txt").read_text(encoding="utf-8")


def read(part, pattern):
    found = re.search(pattern, text(part))
    if not found:
        raise SystemExit(f"{part}.part: found nothing like {pattern}")
    return float(found.group(1))


bore = read("barrel", r"param bore: length = ([\d.]+)")
print("Every figure is calculated by hand. The loads and strengths are at the head of model/checks/hand_stress.py with their evidence status.\n")

# studs
waist = 2 * read("stud", r"\[([\d.]+), 2\], \[")
area = math.pi / 4 * waist ** 2
gas = GAS * STRONG * math.pi / 4 * SEAL ** 2
clamp = gas * CLAMP_OVER_GAS / 4
grip = read("stud", r"param nut_at: length = ([\d.]+)")
heat = 205e3 * (GROW[0] - GROW[1]) * HOT * area * 0.8         # four fifths of the growth goes into the slimmer stud (assumed)
engaged = read("case_left", r'front_studs = hole\(.*thread: "M10x1.25", depth: ([\d.]+)\)') - 3
strip = 0.7 * math.pi * 10 * engaged
print(f"Head studs. The strongest cycle lifts the head with {gas / 1e3:.1f} kN. A clamp of {CLAMP_OVER_GAS} times that is {clamp / 1e3:.1f} kN a stud.")
print(f"  Stress in the {waist:g} mm waist: {clamp / area:.0f} MPa cold, {(clamp + heat) / area:.0f} MPa hot, against a yield of {STUD_YIELD}")
print(f"  Thread in the case, {engaged:g} mm engaged: shear {(clamp + heat) / strip:.0f} MPa, factor {0.58 * CASE_YIELD / ((clamp + heat) / strip):.1f} on yield")
seat = math.pi / 4 * (20 ** 2 - 10.5 ** 2)
print(f"  Under a 20 mm nut flange: {(clamp + heat) / seat:.0f} MPa on the head, against a yield of {CASE_YIELD}")

# barrel
wall = read("barrel", r"let wall_r = bore / 2 \+ ([\d.]+)")
mean_r = bore / 2 + wall / 2
decay = (3 * (1 - 0.33 ** 2)) ** 0.25 / math.sqrt(mean_r * wall)
open_to = 10                      # mm of the wall that the gas reaches near top dead centre, assumed
edge = 1 - math.exp(-decay * open_to) * math.cos(decay * open_to)
hoop = GAS * (mean_r - wall / 2) / wall * edge
factor = 1 / (hoop / 2 / BARREL_FATIGUE + hoop / 2 / BARREL_TENSILE)
print(f"\nBarrel. The top of the {wall:g} mm bore wall stands free in the open coolant jacket. Hoop stress there {hoop:.0f} MPa on the average cycle, "
      f"factor {factor:.2f}; the wall moves out by {hoop / 72000 * mean_r * 1e3:.0f} micrometres on the radius")

# gear teeth
FORM = {22: 0.331, 25: 0.340, 38: 0.384, 56: 0.408}           # Lewis form factors for 20 degree teeth, recalled


def teeth(name, small, large, torque, width, module):
    pull = torque * DYNAMIC / (small * module / 2e3)
    ratio = large / small
    print(f"  {name}: {pull:.0f} N at the tooth; bending {pull / (width * module * FORM[small]):.0f} MPa; "
          f"contact {2.5 * 189.8 * math.sqrt(pull / (width * small * module) * (ratio + 1) / ratio):.0f} MPa")


print("\nGear teeth, against 430 MPa in repeated bending and 1,500 MPa in contact for case-hardened steel (both recalled)")
module = read("primary_pinion", r"gear\(\d+, module: ([\d.]+)")
width = min(read("primary_pinion", r"= extrude\(plan, ([\d.]+)"), read("clutch_basket", r"primary_gear = extrude\(gear_plan, ([\d.]+)"))
teeth("Primary gears", int(read("primary_pinion", r"gear\((\d+),")), int(read("clutch_basket", r"gear\((\d+),")), PINION_TORQUE, width, module)
driver, driven = int(read("timing_gear", r"gear\((\d+),")), int(read("lay_gear", r"gear\((\d+),"))
width = min(read("timing_gear", r"= extrude\(plan, ([\d.]+)") - read("timing_gear", r"narrow_plan on yz\(([\d.]+)\)"),
            read("lay_gear", r"= extrude\(plan, ([\d.]+)") - read("lay_gear", r"web_near_plan on yz\(([\d.]+)\)"))      # the near side is cut back through the teeth
teeth("Timing gears", driver, driven, LAY_TORQUE * driver / driven, width, read("timing_gear", r"module: ([\d.]+)"))

# cam chains: one chain drives one cylinder's camshaft
links = int(read("lay_shaft", r"s = gear\((\d+), module"))
pull = LAY_TORQUE / 2 / (6.35 / 2 / math.sin(math.pi / links) / 1e3)
print(f"\nCam chains: {pull:.0f} N in each, with half of the lay shaft's torque on each chain; {CHAIN_BREAK / pull:.1f} times below the breaking load")
