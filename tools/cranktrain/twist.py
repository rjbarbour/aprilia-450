#!/usr/bin/env python3
"""Twisting vibration of the custom engine's crankshaft, with the rotor, timing gear, primary gears and clutch basket.

The crank is six masses joined by springs: rotor, left web, right web, timing gear, primary pinion and clutch basket.
The torque of each rod on the crankpin comes from bearing_loads.py at a steady speed, and each harmonic of it drives
the masses. The answer is the torque in the shaft between the rotor and the crank, and the load on the primary gears.

Run from the repository root:
    python3 tools/cranktrain/twist.py            writes twist.md beside this script
Needs NumPy. Every result is calculated; nothing has been built or measured.
"""
import json
import math
import re
import sys
from functools import lru_cache

import numpy as np

import bearing_loads as bl

SPEC = json.loads((bl.HERE / "inputs.json").read_text())
G = {k: bl.value(v, k) for k, v in SPEC["geometry"].items()}
M = {k: bl.value(v, k) for k, v in SPEC["masses"].items()}
T = {k: bl.value(v, k) for k, v in SPEC["twist"].items() if k != "_note"}
FLY = {k: bl.value(v, k) for k, v in json.loads((bl.ROOT / "tools/modified/inputs.json").read_text())["flywheel"].items() if k.startswith("ring_")}
CRANK = (bl.ROOT / "model/source/crank.part.txt").read_text()
TRAIN = bl.Train(G, M)
PRESSURES = np.load(bl.ROOT / "tools/cylinder/pressure-histories.npz")
STRONG = bl.value(SPEC["pressures"]["strong_cycle"], "strong_cycle")
BURN = SPEC["pressures"]
MIDDLE, CENTRE = bl.value(BURN["burn_family"], "burn_family")[1], bl.value(BURN["burn_centre"], "burn_centre")
LEVELS = sorted({k.split("|")[3] for k in PRESSURES.files if k.startswith("custom|") and k.split("|")[2] == "1.0"})
HELD = "held"          # names the pressures with the torque held to the cap
LIMIT = float(re.search(r"param rev_limit: ratio = (\d+)", CRANK).group(1))
WEB_OUT = T["web_in"] + T["web_t"]


def outline(name):
    """Radius along the shaft from the crank's drawn outline: a list of (distance from the centre plane, radius)."""
    text = re.search(name + r" on xy \{\s*profile = polygon\(\[(\[.*?\])\](?:,|\))", CRANK, re.S).group(1)
    known = {"web_out": WEB_OUT, "main_d": G["main_d"]}
    points = [[eval(part, {"__builtins__": {}}, known) for part in pair.split(",")] for pair in re.findall(r"\[([^\[\]]*)\]", text)]
    return sorted((abs(x), r) for x, r in points if r > 0)


def flex(line, start, end):
    """Twist in rad for each N m between two places on the shaft, from the polar moment of its round section."""
    x = np.arange(start, end, 0.05) + 0.025
    r = np.array([np.interp(v, [p[0] for p in line], [p[1] for p in line]) for v in x])
    return float((0.05 / (T["shear_modulus"] * math.pi / 2 * r ** 4)).sum() * 1e3)


def stepped(line):
    """Keep both radii at a step by moving the inner point a hair inwards; the smaller radius belongs to the outer side."""
    out = []
    for i, (x, r) in enumerate(sorted(line, key=lambda p: (p[0], -p[1]))):
        out.append((x + (1e-6 if out and abs(out[-1][0] - x) < 1e-5 else 0), r))
    return out


LEFT, RIGHT = stepped(outline("left_half")), stepped(outline("shaft_half"))
# The rotor's taper is the only place where the drawn radius falls gradually
TAPER = next((a, b) for a, b in zip(LEFT, LEFT[1:]) if b[0] - a[0] > 1 and a[1] > b[1])


def model(left=1.0, mesh=1.0, basket=1.0, rotor=0.0, webs=0.0, clutch=0.0):
    """Moments of inertia in kg m2 and the stiffness matrix in N m/rad. The last three arguments add inertia in kg mm2 at the crank."""
    root = 0.4 * T["web_t"] * 32 / (T["shear_modulus"] * math.pi * G["main_d"] ** 4) * 1e3    # journal inside the web
    k_left = left / (root + flex(LEFT, WEB_OUT, TAPER[0][0] + T["taper_grip"]))
    unit = math.pi / 32 * T["shear_modulus"] / 1e3
    k_pin = unit / (0.75 * 2 * T["web_in"] / G["pin_d"] ** 4 + 1.5 * G["stroke"] / 2 / (T["web_t"] * T["web_width"] ** 3))
    pinion = T["pinion_x"] - T["face_width"] / 2
    k_right = 1 / (root + flex(RIGHT, WEB_OUT, T["timing_gear_x"]))
    k_nose = 1 / flex(RIGHT, T["timing_gear_x"], pinion)
    base = T["gear_module"] * T["pinion_teeth"] / 2e3 * math.cos(math.radians(20))
    k_mesh = T["mesh_stiffness"] * 1e6 * T["face_width"] * mesh * base ** 2
    small, large = T["pinion_teeth"], T["basket_teeth"]
    up = TRAIN.mr * TRAIN.c / TRAIN.l * 1e3
    rods = 2 * (TRAIN.mr * 1e3 - up + (up + M["piston_group"]) / 2) * (G["stroke"] / 2) ** 2 / 1e3
    web = (M["crank_inertia"] + rods + webs) / 2
    J = np.array([T["rotor_side"] + rotor, web, web, T["timing_gear"], T["primary_pinion"], T["clutch_basket"] * basket * (small / large) ** 2 + clutch]) / 1e6
    springs = (k_left, k_pin, k_right, k_nose, k_mesh)
    K = np.zeros((6, 6))
    for i, k in enumerate(springs):
        K[i:i + 2, i:i + 2] += k * np.array([[1, -1], [-1, 1]])
    return J, K, springs


def modes(J, K):
    s = 1 / np.sqrt(J)
    lam, V = np.linalg.eigh(K * np.outer(s, s))
    return np.sqrt(np.abs(lam)), V * s[:, None]


def harmonics(p, rpm):
    """Harmonics of each rod's torque about the crank for one cycle of cylinder pressure."""
    return np.fft.rfft([bl.cross(TRAIN.r * TRAIN.pin, rod) for rod in TRAIN.loads(p, rpm)["rod"]], axis=1)


@lru_cache(None)
def held(rpm):
    """As torque(), for the strongest cycles with the engine's torque held to the cap in tools/loadcases."""
    r, _ = cases().capped(cases().custom, rpm)
    return harmonics(cases().strongest(cases().history(r), STRONG), rpm)


@lru_cache(None)
def cases():
    """tools/loadcases, with the custom engine at the raised inlet pressure."""
    sys.path.insert(0, str(bl.ROOT / "tools/loadcases"))
    import loadcases as lc
    lc.custom = lc.engine_builds()[0]["Custom"]
    return lc


@lru_cache(None)
def torque(level, rpm):
    """Harmonics of each rod's torque about the crank, pressures taken between the speeds in tools/cylinder."""
    if level == HELD:
        return held(rpm)
    name = lambda r: f"custom|{r}|1.0|{level}|{MIDDLE}|{CENTRE}"
    speeds = sorted(int(k.split("|")[1]) for k in PRESSURES.files if k.startswith("custom|") and k == name(k.split("|")[1]))
    high = next((s for s in speeds if s >= rpm), speeds[-1])
    low = max(s for s in speeds if s <= rpm)
    f = 0 if high == low else (rpm - low) / (high - low)
    p = (1 - f) * PRESSURES[name(low)][:bl.N].astype(float) + f * PRESSURES[name(high)][:bl.N]
    return harmonics(p, rpm)


def response(J, K, level, rpm, damping, F=None):
    """Greatest torque in N m between rotor and crank, and at the pinion, over one cycle at a steady speed.

    `F` holds the harmonics of each rod's torque, if they are not those of this engine at pressure `level`.
    The rotor's torque only speeds it up and slows it down. The pinion also carries the mean torque to the gearbox."""
    F = torque(level, rpm) if F is None else F
    share = 0.5 + G["rod_offset"] / (2 * (T["web_in"] + T["web_t"] / 2))
    drive = np.zeros((6, F.shape[1]), complex)
    drive[2], drive[1] = share * F[0] + (1 - share) * F[1], share * F[1] + (1 - share) * F[0]
    w = rpm * math.pi / 60 * np.arange(F.shape[1])                      # harmonics of one cycle, which is two turns
    wn, V = modes(J, K)
    q = V.T @ drive
    speed_up = np.outer(V[:, 0], q[0])                                  # all masses turning together
    speed_up[:, 0] = 0
    for i in range(1, 6):
        speed_up += np.outer(V[:, i], -w ** 2 * q[i] / (wn[i] ** 2 - w ** 2 + 2j * damping * wn[i] * w))
    peak = lambda x: float(np.abs(np.fft.irfft(x, bl.N)).max())
    through_gears = J[5] * speed_up[5]
    through_gears[0] = F[:, 0].sum()
    return peak(J[0] * speed_up[0]), peak(through_gears)


def sweep(level, damping, speeds=None, **change):
    J, K, _ = model(**change)
    rows = np.array([(r, *response(J, K, level, r, damping)) for r in speeds or range(2000, int(LIMIT) + 1, 50)])
    a, b = rows[rows[:, 1].argmax()], rows[rows[:, 2].argmax()]
    return dict(hz=modes(J, K)[0][1:3] / 2 / math.pi, rotor=a[1], rotor_rpm=a[0], gear=b[2], gear_rpm=b[0])


def checks():
    """The mass and spring model against three results known without it."""
    J, K, _ = model()
    two = np.array([J[0], J[1:].sum()])
    k = model()[2][0]
    by_hand = math.sqrt(k * (1 / two[0] + 1 / two[1]))
    stiff = K.copy() * 1e4
    stiff[:2, :2] += (K - K * 1e4)[0, 0] * np.array([[1, -1], [-1, 1]])
    found = modes(J, stiff)[0][1]
    rigid = response(J, K * 1e5, LEVELS[0], 3000, 0.02)[0]
    F = torque(LEVELS[0], 3000).sum(0)
    F[0] = 0
    plain = float(np.abs(np.fft.irfft(F, bl.N)).max() * J[0] / J.sum())
    ok = [abs(modes(J, K)[0][0]) < 1, abs(found / by_hand - 1) < 1e-3, abs(rigid / plain - 1) < 1e-3]
    if not all(ok):
        raise SystemExit("a check failed; nothing written")
    return [["Free turning", "The lowest frequency is zero, because the whole train can turn freely", "pass"],
            ["Two masses", "With only the left shaft flexible, the frequency equals the two-mass formula", "pass"],
            ["Rigid shaft", "With a shaft 100,000 times stiffer, the rotor's torque is its share of the crank torque by inertia", "pass"]]


def main():
    tests = checks()
    J, K, springs = model()
    low, middle, high = T["damping"]
    out = ["# Twisting vibration of the custom crankshaft: results", "",
           "Written by `twist.py`; do not edit by hand. Every figure is calculated. The pressures are the uncalibrated average cycles in `tools/cylinder`, and the damping is assumed.", ""]

    def table(head, rows):
        out.extend(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows] + [""])

    out.extend(["## Checks", ""])
    table(["Check", "Result", ""], tests)
    hz = modes(J, K)[0][1:3] / 2 / math.pi
    out.extend(["## Natural frequencies", "",
                f"The lowest is {hz[0]:,.0f} Hz, in which the rotor twists against the crank. The next is {hz[1]:,.0f} Hz, in which the clutch basket and the crank move against each other. "
                f"The gas pressure drives the crank at every multiple of half its speed. A resonance falls where such a multiple meets a natural frequency.", ""])
    table(["Pulses in each turn", "Speed at which it meets the lowest frequency, rpm"],
          [[f"{n / 2:g}", f"{hz[0] * 60 / (n / 2):,.0f}"] for n in range(30, 8, -1) if 5000 <= hz[0] * 120 / n <= 1.1 * LIMIT])

    out.extend(["## Torque between the rotor and the crank", "",
                f"Highest over 2,000 to {LIMIT:,.0f} rpm at full throttle, average cycle. The untuned engine and the raised inlet pressure are the two cases in `tools/cylinder`. The torque at the pinion includes the mean torque that goes to the gearbox, before friction is taken off. The rotor's torque leaves out the small mean load of the alternator.", ""])
    rows, worst = [], {}
    for level, name in zip(LEVELS, ("untuned", "raised inlet")):
        for z in (low, middle, high):
            s = worst[level, z] = sweep(level, z)
            rows.append([name, f"{z:.0%}", f"{s['rotor']:.0f} at {s['rotor_rpm']:,.0f} rpm", f"{s['gear']:.0f} at {s['gear_rpm']:,.0f} rpm"])
    table(["Engine", "Damping", "Rotor to crank, N m", "Pinion to clutch basket, N m at the crank"], rows)
    stiff = max(response(J, K * 1e5, LEVELS[-1], r, middle)[0] for r in range(2000, int(LIMIT) + 1, 500))
    out.extend([f"With a rigid shaft and the raised inlet the rotor's torque would be at most {stiff:.0f} N m. The rest comes from the twisting vibration. The strongest single cycles have {STRONG - 1:.0%} more pressure. They are not in these figures.", ""])

    (x1, big), (x2, small) = TAPER
    angle, mean = math.atan((big - small) / (x2 - x1)), (big + small) / 2e3

    wedge = lambda mu: math.sin(angle) + mu * math.cos(angle)
    frictions, factors = sorted(T["taper_friction"]), sorted(T["nut_factor"])
    pulls = [T["nut_torque"] / (f * T["nut_thread"] / 1e3) for f in factors[::-1]]                 # on the crank's thread, N, lowest and highest
    passes = [mu * pull * mean / wedge(mu) for mu, pull in zip(frictions, pulls)]
    area = 2 * math.pi * mean * 1e3 * (x2 - x1) / math.cos(angle)                                   # of the taper, mm2
    press = pulls[1] / (area * wedge(frictions[0]))                                                 # highest pressure on the taper, MPa
    k2 = (T["hub_radius"] / mean / 1e3) ** 2
    hoop = press * (k2 + 1) / (k2 - 1)                                                              # thick ring, at its bore
    hub = math.sqrt(hoop ** 2 + hoop * press + press ** 2)                                          # von Mises, with the pressure across it
    ref = worst[LEVELS[-1], middle]["rotor"]
    tau = 16 * ref * 1e3 / (math.pi * (2 * big) ** 3) * T["stress_factor"]
    out.extend(["## What the joint and the shaft can carry", "",
                f"1. The rotor's taper can pass about {passes[0]:.0f} to {passes[1]:.0f} N m by friction. That uses the drawn taper, {T['nut_torque']:g} N m on an M{T['nut_thread']:g} nut (chosen, decision D-52) and an assumed range of friction. The key is not counted, because it only sets the rotor's position.",
                f"2. The shear stress at the taper's large end is {tau:.0f} MPa at {ref:.0f} N m, with an assumed stress factor of {T['stress_factor']:g} for the keyway and the edge of the rotor's grip. The fatigue factor is {T['shear_fatigue'] / tau:.1f} on an assumed shear fatigue strength of {T['shear_fatigue']} MPa. The target is 1.5 (assumed).",
                f"3. The nut pulls the crank's thread with {pulls[0] / 1e3:.0f} to {pulls[1] / 1e3:.0f} kN. At the highest pull and the lowest friction the taper presses on the hub with {press:.0f} MPa. The stress at the hub's bore is then {hub:.0f} MPa (von Mises, a plain ring of {T['hub_radius']:g} mm outer radius), against a yield strength of {T['hub_yield']} MPa (recalled): a factor of {T['hub_yield'] / hub:.2f}. The key slot is left out.", ""])

    lighter = T["rotor_lighter"]
    top = [r for r in range(7500, int(LIMIT) + 1, 50)]
    joint = {n: [sweep(HELD, z, top, rotor=-cut) for z in (low, middle)] for n, cut in (("As drawn", 0), *((f"Rotor {c} kg mm² lighter", c) for c in lighter))}
    out.extend(["## The rotor's joint on the strongest cycles", "",
                f"The engine's torque is held to {cases().CAP:g} N m, as in `tools/loadcases`, and the pressures are those of the strongest single cycles, {STRONG - 1:.0%} above the mean cycle. Speeds from {top[0]:,} to {top[-1]:,} rpm, where the resonance is.", ""])
    table(["Rotor", "Lowest frequency, Hz", f"Rotor to crank with {low:.0%} damping, N m", f"With {middle:.0%} damping, N m"],
          [[n, f"{a['hz'][0]:,.0f}", f"{a['rotor']:.0f} at {a['rotor_rpm']:,.0f} rpm", f"{b['rotor']:.0f} at {b['rotor_rpm']:,.0f} rpm"] for n, (a, b) in joint.items()])
    need = joint["As drawn"][0]["rotor"]
    out.extend([f"The drawn rotor's joint has to pass {need:.0f} N m with {low:.0%} damping. Friction alone passes at least {passes[0]:.0f} N m, which is {passes[0] / need:.2f} times as much. With retaining compound, which adds about {T['compound']} N m, the joint passes {(passes[0] + T['compound']) / need:.2f} times as much.", ""])

    half = 0.5 * TRAIN.inertia * 1e6
    ring = FLY["ring_masses"][0] * FLY["ring_radius"] ** 2 / 1e3
    out.extend(["## Where to add inertia", "",
                f"Raised inlet, {middle:.0%} damping. The design basis asks for up to half as much inertia again, which is {half:,.0f} kg mm² at the crank.", ""])
    options = {"As drawn": {}, f"{FLY['ring_masses'][0]} g ring on the rotor at {FLY['ring_radius']} mm radius": dict(rotor=ring), "Half as much again, all on the rotor": dict(rotor=half),
               "Half as much again, all on the crank webs": dict(webs=half), "Half as much again, all on the clutch side": dict(clutch=half)}
    line = lambda s: [f"{s['hz'][0]:,.0f}", f"{s['rotor']:.0f} at {s['rotor_rpm']:,.0f} rpm", f"{s['gear']:.0f}"]
    head = ["Lowest frequency, Hz", "Rotor to crank, N m", "Pinion to clutch basket, N m at the crank"]
    table(["Change"] + head, [[k] + line(sweep(LEVELS[-1], middle, **v)) for k, v in options.items()])

    out.extend(["## How far the answer moves with the uncertain inputs", "", f"Raised inlet, {middle:.0%} damping.", ""])
    table(["Input changed"] + head, [[k[0].upper() + k[1:]] + line(sweep(LEVELS[-1], middle, **v)) for k, v in T["ranges"].items()])
    out.extend(["## Limits", "",
                "1. The stiffness of the crank webs comes from a formula for engine cranks (Carter's, recalled), and that of the shaft from its drawn diameters. Neither has been checked with a solid model of the crank.",
                "2. The damping is assumed. At a resonance the torque depends directly on it.",
                "3. The clutch is a drawn stand-in. The rotor is drawn, but not made or measured. The clutch's own cushion springs, the gearbox and the play in the gears are left out.",
                "4. The pressure histories have one value for each crank degree, so the high harmonics that matter here depend on how fast the assumed burn is.",
                "5. The original engine's crank has not been measured, so nothing here applies to it directly."])
    (bl.HERE / "twist.md").write_text("\n".join(out) + "\n")
    print("wrote tools/cranktrain/twist.md")


if __name__ == "__main__":
    main()
