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
PLATES = 2 * 1.9        # mm, measured in the model: width of the chain's two rows of side plates, which slide on the nylon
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


def unit(angle):
    return np.array([np.cos(angle), np.sin(angle)])


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def bending(blade, state, cylinder, pull, modulus, width, outer, inner, hole):
    """Force at the tensioner and the bending of the blade, in the blade's own axes as it is drawn.

    The chain presses squarely on the blade with pull / radius on each mm, on the main curve and on the curved end. The tensioner
    pushes squarely on the back, the pivot holds the rest, and friction is left out. outer and inner give the radius of the two edges
    of the bending section at each angle about the centre of the main curve.
    """
    centre, pivot, radius, small = np.array(blade["centre"]), np.array(blade["pivot"]), blade["radius"], blade["curl_radius"]
    where = blade[state]
    start, end = (-math.acos((x - centre[0]) / radius) for x in where["contact"])
    curl, wrap = math.radians(blade["curl_from_deg"]), math.radians(where["wrap_deg"])
    points, forces = [], []
    for middle, r, a, b in ((centre, radius, start, end), (centre + (radius - small) * unit(curl), small, curl, curl + wrap)):
        if b > a:
            edges = np.linspace(a, b, 1501)
            mid = (edges[1:] + edges[:-1]) / 2
            points.append(middle[:, None] + r * unit(mid))
            forces.append(-pull * (b - a) / 1500 * unit(mid))
    points, forces = np.hstack(points), np.hstack(forces)
    touch = -math.acos((where[cylinder][0] - centre[0]) / blade["back_radius"])
    push = -cross(points - pivot[:, None], forces).sum() / cross(centre + blade["back_radius"] * unit(touch) - pivot, unit(touch))
    held = -(forces.sum(axis=1) + push * unit(touch))
    first, last = math.atan2(*(pivot - centre)[::-1]), -math.acos((blade["end"] - centre[0]) / radius)
    angles = np.linspace(first, last, 3001)
    moment, stress, turn = [], [], []
    for angle in angles:
        out, back = outer(angle), inner(angle)
        depth, middle = out - back, (out + back) / 2
        at = centre + middle * unit(angle)
        after = np.arctan2(points[1] - centre[1], points[0] - centre[0]) > angle
        m = cross(points[:, after] - at[:, None], forces[:, after]).sum()
        if touch > angle:
            m += push * cross(centre + blade["back_radius"] * unit(touch) - at, unit(touch))
        off = abs(angle - math.atan2(*(np.array(blade["pin_at"]) - centre)[::-1])) * middle if hole else 99
        open_ = 2 * math.sqrt(max((blade["pin"][1] / 2) ** 2 - off ** 2, 0))
        second = width * (depth ** 3 - open_ ** 3) / 12
        moment.append(m); stress.append(abs(m) * depth / 2 / second); turn.append(m / (modulus * second))
    assert abs(moment[-1]) < 0.02 * max(map(abs, moment))          # nothing holds the free end, so no moment is left there
    arc = (angles - first) * (outer(first) + inner(first)) / 2
    step = arc[1] - arc[0]
    curve = np.cumsum(np.cumsum(turn) * step) * step
    s = np.interp(touch, angles, arc)
    bend = curve - curve[0] - (np.interp(s, arc, curve) - curve[0]) * arc / s
    worst = int(np.argmax(stress))
    return dict(whole=np.hypot(*forces.sum(axis=1)), push=push, pivot=np.hypot(*held), stress=stress[worst], at=float(centre[0] + (outer(angles[worst]) + inner(angles[worst])) / 2 * math.cos(angles[worst])),
                bend=np.abs(bend[arc <= s]).max(), end=stress[int(np.searchsorted(angles, touch))])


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
centre, back = np.array(blade["centre"]), blade["back_radius"]
curl_at = (blade["radius"] - blade["curl_radius"]) * unit(math.radians(blade["curl_from_deg"]))          # centre of the curved end, from the centre of the main curve


def plate_edge(angle):
    """Radius of the steel plate's edge under the nylon: the main curve, then the curved end."""
    along = float(curl_at @ unit(angle))
    if angle < math.radians(blade["curl_from_deg"]):
        return back + thin
    return min(back + thin, along + math.sqrt(blade["curl_plate"] ** 2 - float(curl_at @ curl_at) + along ** 2))


def plate_back(angle):
    x = centre[0] + (back + thin / 2) * math.cos(angle)
    return back + thin - float(np.interp(x, sorted(blade["ramp"]), [deep, thin]))


print("Blade | chain | cylinder | load from the chain, N | at the tensioner, N | at the pivot, N | bending stress, MPa | at x, mm | stress at the tensioner, MPa | bend between the supports, mm")
steel = []
for name, states, modulus, width, outer, inner, hole in (("6 mm nylon, before", ("new",), NYLON, 11, lambda a: back + 6, lambda a: back, False),
                                                         ("steel plate", ("new", "worn"), STEEL, wide, plate_edge, plate_back, True)):
    for state in states:
        for cylinder in ("front", "rear"):
            row = bending(blade, state, cylinder, pull, modulus, width, outer, inner, hole)
            print(f"{name} | {state} | {cylinder} | {row['whole']:.0f} | {row['push']:.0f} | {row['pivot']:.0f} | {row['stress']:.0f} | {row['at']:.0f} | {row['end']:.0f} | {row['bend']:.2f}")
            if name == "steel plate":
                steel.append(row)
worst, pushes = max(r["stress"] for r in steel), [r["push"] for r in steel]
print(f"The steel plate's fatigue factor is {STEEL_FATIGUE / worst:.1f} on {STEEL_FATIGUE} MPa. The nylon blade's stress was above the {NYLON_YIELD} MPa at which hot, moist PA66 yields, so its bend is only a sign that it was too weak.")
print(f"A chain worn by 1% turns {blade['worn']['wrap_deg']:.0f} degrees on the blade's curved end. A new chain does not reach it.")
stiff = STEEL / (1 - 0.3 ** 2) / 2
for tip in (4.5, blade["tip_radius"]):
    near = 1 / (1 / tip + 0.5 / blade["back_radius"])          # the blade's back is round one way and flat the other; taken as a mean
    print(f"Tensioner's tip with a radius of {tip:g} mm: contact stress {(6 * max(pushes) * stiff ** 2 / math.pi ** 3 / near ** 2) ** (1 / 3):.0f} MPa under {max(pushes):.0f} N, against {ROLLING} MPa at HRC 58")
slant = max(blade[s][c][1] for s in ("new", "worn") for c in ("front", "rear"))
print(f"  The contact moves up to {blade['tip_radius'] * math.sin(math.radians(slant)):.1f} mm off the tip's middle; the plunger is 4.5 mm in radius")
print(f"Nylon face: {pull / blade['radius'] / PLATES:.1f} MPa under the chain's side plates on the main curve and {pull / blade['curl_radius'] / PLATES:.1f} MPa on the curved end, against {NYLON_YIELD} MPa at yield.")
print(f"  {pull / blade['radius'] / wide:.2f} MPa on the steel plate. When {HOT} K warmer it grows {(GROWTH[0] - GROWTH[1]) * HOT * (blade['pin'][0] - blade['pivot_x']):.2f} mm more than the plate between the pivot and the pin; the pin's slot leaves {blade['pin_play'] + 0.1:.1f} mm each way")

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
