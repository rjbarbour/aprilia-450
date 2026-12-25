"""Load, stress and bend of the cam chains' tensioner blade and fixed guide, up to 9,000 rpm (issue #279).

    python3 model/checks/tensioner_blade.py > model/checks/results-VERSION/tensioner_blade.txt

Needs no build. Sizes come from model/generators/chainpath.json, the lift curves, springs and moving masses from tools/valvetrain,
and the torque at the lay shaft from light_parts.py. Hand formulae for beams, not a solve.
"""
import contextlib
import io
import json
import math
import pathlib
import re
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths
sys.path.insert(0, str(paths.REPO / "tools/valvetrain"))
import valve_springs

STEEL = 205e3           # MPa, recalled: modulus of steel, which changes little up to 150 C
STEEL_FATIGUE = 430     # MPa, recalled: repeated bending of case-hardened steel, as hand_stress.py uses
ROLLING = 2055          # MPa at HRC 58, documented: RBC's limit for unlimited life of rolling contact (tools/valvetrain/inputs.json)
NYLON = 420             # MPa, documented: PA66 (Zytel 101) in bending at 120 C with moisture from air at 50% humidity, read from figure 3.14 of DuPont's design guide
NYLON_YIELD = 20        # MPa, documented: the same at 130 C, read from figure 3.13
GROWTH = 90e-6, 12e-6   # for each K: nylon at 77 C (documented, table 4.03 of the same guide), steel (recalled)
HOT = 110               # K, assumed: oil above the temperature of assembly
SOURCE = "https://formerra.com/sites/default/files/2021-07/minlon-and-zytel-design-info.pdf"
SPEEDS = 1000, 3000, 5000, 6000, 7500, 9000


def cam_torque(rpm):
    """Torque on one camshaft through its turn, N m: positive where the chain has to drive it, negative where the springs drive the chain."""
    cam, inlet, exhaust, _, ex_gap = valve_springs.lifts()
    table = (paths.REPO / "tools/valvetrain/results.md").read_text(encoding="utf-8")
    row = lambda name: [float(v) for v in re.search(re.escape(name) + r"\*{0,2} \| \*{0,2}([\d.]+)\*{0,2} \| \*{0,2}([\d.]+)", table).groups()]
    shut, rate, mass = row("| Force, valve shut, N"), row("| Rate, N/mm"), row("| **Total")
    centres = valve_springs.param("camshaft", "inlet_centre"), -valve_springs.param("camshaft", "exhaust_centre")
    speed, turn = rpm / 2 * math.pi / 30, np.arange(-180, 180, 0.25)
    total = np.zeros_like(turn)
    for k, ((angle, lift, slope, bend), gap) in enumerate(((inlet, cam["inlet_clearance_mm"]), (exhaust, ex_gap))):
        force = np.where(lift > gap, np.maximum(shut[k] + rate[k] * (lift - gap) + mass[k] * 1e-6 * bend * speed ** 2, 0), 0)
        total += np.interp(np.radians((turn - centres[k] + 180) % 360 - 180), angle, 2 * force * slope / 1e3, 0, 0)      # two valves of each kind
    return total


def beam(x, load, supports, modulus, second):
    """Bending moment and bend of a beam on two supports. load is N/mm along x; second is the second moment of area along x."""
    step = x[1] - x[0]
    whole = load.sum() * step
    far = (load * (x - supports[0])).sum() * step / (supports[1] - supports[0])
    moment = np.array([(whole - far) * max(v - supports[0], 0) + far * max(v - supports[1], 0) - (load[:i] * (v - x[:i])).sum() * step for i, v in enumerate(x)])
    assert abs(moment[-1]) < 0.01 * np.abs(moment).max()          # nothing holds the free end, so no moment is left there
    curve = np.cumsum(np.cumsum(moment / (modulus * second)) * step) * step
    first, last = np.interp(supports, x, curve)
    return moment, curve - first - (last - first) * (x - supports[0]) / (supports[1] - supports[0]), whole, far


path = json.loads((paths.GENERATORS / "chainpath.json").read_text(encoding="utf-8"))
blade, guide = path["blade"], path["guide"]
teeth = int(re.search(r"gear\((\d+), module", (paths.PROJECT / "cam_sprocket.part.txt").read_text(encoding="utf-8")).group(1))
wheel = 6.35 / 2 / math.sin(math.pi / teeth) / 1e3          # m, pitch radius of the camshaft's sprocket

print("Hand calculation, nothing built or tested. Inputs and their evidence status are at the head of model/checks/tensioner_blade.py.")
print(f"Nylon figures: {SOURCE}\n")
print("Chain pull at one camshaft. The valve gear is taken as rigid, friction and gas on the exhaust valves are left out, and the other run is taken as slack.")
print("Crank rpm | torque that drives the camshaft, N m | torque that the springs give back, N m | pull on the guide's run, N | pull on the blade's run, N")
for rpm in SPEEDS:
    torque = cam_torque(rpm)
    drive, back = torque.max(), -torque.min()
    print(f"{rpm:,} | {drive:.1f} | {back:.1f} | {drive / wheel:.0f} | {back / wheel:.0f}")
pull = back / wheel
with contextlib.redirect_stdout(io.StringIO()):
    import light_parts
lay_teeth = int(light_parts.size("lay_shaft", r"s = gear\((\d+), module"))
most = light_parts.lay / 2 / (6.35 / 2 / math.sin(math.pi / lay_teeth) / 1e3)
print(f"The lay shaft's {light_parts.lay:.1f} N m from light_parts.py, half on each chain, gives {most:.0f} N. The guide is worked out with that higher figure.")

print(f"\nBlade, with {pull:.0f} N on its run at {SPEEDS[-1]:,} rpm")
thin, deep, wide = blade["thin"], blade["deep"], blade["wide"]
pin_x, pin_d = blade["pin"]


def report(name, modulus, width, depth, hole):
    for state in ("new", "worn"):
        start, end = blade[state]["contact"]
        for cylinder in ("front", "rear"):
            touch, slant = blade[state][cylinder]
            x = np.linspace(blade["pivot_x"], blade["ramp"][0] + 13, 3001)
            load = np.where((x >= start) & (x <= end), pull / blade["radius"], 0)
            deep_at = np.array([depth(v) for v in x])
            open_at = np.where(np.abs(x - pin_x) < pin_d / 2, 2 * np.sqrt(np.maximum((pin_d / 2) ** 2 - (x - pin_x) ** 2, 0)), 0) if hole else 0 * x
            second = width * (deep_at ** 3 - open_at ** 3) / 12
            moment, bend, whole, push = beam(x, load, (blade["pivot_x"], touch), modulus, second)
            stress = np.abs(moment) * deep_at / 2 / second
            i = int(stress.argmax())
            yield name, state, cylinder, whole, push / math.cos(math.radians(slant)), whole - push, stress[i], x[i], np.abs(bend[x <= touch]).max(), bend[int(np.searchsorted(x, end)) - 1]


print("Blade | chain | cylinder | load from the chain, N | at the tensioner, N | at the pivot, N | bending stress, MPa | bend between the supports, mm")
pushes = []
steel = lambda x: float(np.interp(x, sorted(blade["ramp"]), [deep, thin]))
for rows in (report("6 mm nylon, before", NYLON, 11, lambda x: 6.0, False), report("steel plate", STEEL, wide, steel, True)):
    for name, state, cylinder, whole, push, pivot, stress, at, bend, _ in rows:
        print(f"{name} | {state} | {cylinder} | {whole:.0f} | {push:.0f} | {pivot:.0f} | {stress:.0f} | {bend:.2f}")
        if name == "steel plate":
            pushes.append(push); worst = max(stress, worst) if len(pushes) > 1 else stress
print(f"The steel plate's fatigue factor is {STEEL_FATIGUE / worst:.1f} on {STEEL_FATIGUE} MPa. The nylon blade's stress was above the {NYLON_YIELD} MPa at which hot, moist PA66 yields, so its bend is only a sign that it was too weak.")
stiff = STEEL / (1 - 0.3 ** 2) / 2
for tip in (4.5, blade["tip_radius"]):
    near = 1 / (1 / tip + 0.5 / blade["back_radius"])          # the blade's back is round one way and flat the other; taken as a mean
    print(f"Tensioner's tip with a radius of {tip:g} mm: contact stress {(6 * max(pushes) * stiff ** 2 / math.pi ** 3 / near ** 2) ** (1 / 3):.0f} MPa under {max(pushes):.0f} N, against {ROLLING} MPa at HRC 58")
print("  Known fault: this leaves out the force where a worn chain bends sharply over the blade's end. With it the tensioner carries about 395 N, and the stress is above the limit (known fault 20 in model/README.md)")
slant = max(blade[s][c][1] for s in ("new", "worn") for c in ("front", "rear"))
print(f"  The contact moves up to {blade['tip_radius'] * math.sin(math.radians(slant)):.1f} mm off the tip's middle; the plunger is 4.5 mm in radius")
print(f"Nylon face: {pull / blade['radius'] / wide:.2f} MPa on the plate. When {HOT} K warmer it grows {(GROWTH[0] - GROWTH[1]) * HOT * (pin_x - blade['pivot_x']):.2f} mm more than the plate between the pivot and the pin; the pin's slot leaves {blade['pin_play'] + 0.1:.1f} mm each way")

print(f"\nGuide, nylon, with {most:.0f} N on its run. Free above its second screw")
screw_x, screw_y = guide["screws"][1]
foot_x, _, gap = guide["foot"]
x = np.linspace(screw_x, guide["end"], 2001)
step = x[1] - x[0]
load = np.where(x <= guide["contact"][1], most / guide["radius"], 0)
inner = guide["radius"] - guide["half_chain"]
face = guide["bow"][1] + guide["radius"] - np.sqrt(inner ** 2 - (x - guide["bow"][0]) ** 2)
depth = guide["back"] - face
second = 11 * depth ** 3 / 12
free = np.array([(load[i:] * (x[i:] - v)).sum() * step for i, v in enumerate(x)])
tip = np.maximum(foot_x - x, 0)
bent = lambda moment: float((moment * tip / (NYLON * second)).sum() * step)            # movement at the foot, by the unit load method
alone, give = bent(free), bent(tip)
force = max(alone - gap, 0) / give
for name, moment, moved in (("without the foot", free, alone), (f"with the foot {gap:g} mm from the wall", free - force * tip, min(alone, gap))):
    stress = np.abs(moment) * depth / 2 / second
    root = abs(moment[0]) * (depth[0] / 2) / (11 * (depth[0] ** 3 - 8.1 ** 3) / 12)
    print(f"  {name}: moves {moved:.1f} mm at the foot; stress {root:.1f} MPa beside the screw's hole, {stress[len(x) // 10:].max():.1f} MPa beyond it, against {NYLON_YIELD} MPa at yield")
print(f"  The foot then presses on the wall with {force:.0f} N, or {force / guide['foot'][1] / 8:.1f} MPa on its end")
