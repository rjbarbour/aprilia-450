#!/usr/bin/env python3
"""Draft valve springs for the custom engine, and the contact stress along its lobes with them.

Run from the repository root:
    python3 tools/valvetrain/valve_springs.py
It reads inputs.json, the lift curves (tools/cam, model/generators/camlobes.json), the cylinder pressures
(tools/cylinder), the reference ride (tools/duty) and the parts in model/source, and writes results.md beside it. Needs NumPy.

First sums: the valve gear is rigid, and the spring follows its static rate. Gas force is added
for the exhaust roller only: the springs are chosen without it, because it holds the valve gear on the cam.
Every figure is calculated from inputs that are partly assumed. Nothing has been built or tested.
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "model" / "source"
sys.path.insert(0, str(HERE.parent / "cam"))
import cam_lift  # noqa: E402
from camshaft_profile_designer.loads import cam_speed, hertz_line  # noqa: E402

sys.path.insert(0, str(ROOT / "model" / "generators"))
import camgeom  # noqa: E402

camgeom.P = str(SOURCE) + "/"
DEG = math.pi / 180


def load():
    raw = {k: e for k, e in json.loads((HERE / "inputs.json").read_text()).items() if not k.startswith("_")}
    bad = [k for k, e in raw.items() if e.get("value") is None or not e.get("status")]
    if bad:
        raise SystemExit("inputs.json: no value or evidence status for " + ", ".join(bad))
    return {k: e["value"] for k, e in raw.items()}


# ------------------------------------------------------------------ masses, from the drawn parts
def text(part):
    return (SOURCE / f"{part}.part.txt").read_text()


def find(pattern, part):
    m = re.search(pattern, text(part), re.M)
    if not m:
        raise SystemExit(f"{part}.part.txt no longer matches '{pattern}'; valve_springs.py needs changing with it")
    return m


def param(part, name):
    return float(find(rf"param {name}: \w+ = (-?[\d.]+)", part).group(1))


def density(part):
    return float(find(r"density: ([\d.]+) g/mm3", part).group(1)) / 1000      # kg/mm3


def revolved(points):
    """Volume of a closed outline of (radius, height) turned about the axis, by Pappus."""
    p = np.array(points, float)
    q = np.roll(p, -1, axis=0)
    return abs(math.pi / 3 * np.sum((p[:, 0] + q[:, 0]) * (p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1])))


def outline(part, **names):
    """The first polygon in a part, with its parameters filled in."""
    body = find(r"profile = polygon\(\[(.*)\]\)", part).group(1)
    for k, v in names.items():
        body = re.sub(rf"\b{k}\b", str(v), body)
    out = []
    for pair in re.findall(r"\[([^\[\]]+)\]", body):
        out.append([sum(float(t) for t in re.findall(r"[+-]?[\d.]+", re.sub(r"\s", "", x))) for x in pair.split(",")])
    return out


def valve_mass(head_d, length):
    """The drawn valve: back of the head follows a curve through the points in valve.part.txt."""
    m = find(r"line\(\[head_d / 2 - ([\d.]+), ([\d.]+)\]\), spline\(\[\[head_d / 4, ([\d.]+)\], \[([\d.]+), ([\d.]+)\], \[([\d.]+), ([\d.]+)\]\]\)", "valve")
    g = [float(x) for x in m.groups()]
    r = head_d / 2
    back = [[r - g[0], g[1]], [head_d / 4, g[2]], [g[3], g[4]], [g[5], g[6]]]
    return density("valve") * revolved([[0, 0], [r - 0.6, 0], [r, 0.6], *back, [g[5], length], [0, length]])


def rocker_inertia():
    """The rocker with its roller and the roller's pin: about the rocker pin, kg mm2, and the mass, kg.
    Summed on a grid from the shapes in rocker.part.txt; the roller and its pin are added at the roller's centre."""
    geom = camgeom.rocker_geom()
    pivot = geom["pivot"]
    y, z = np.meshgrid(np.arange(-55, 50, 0.1), np.arange(75, 135, 0.1))
    num = r"\[(-?[\d.]+), (-?[\d.]+)\]"

    def shape(line):
        inside = np.zeros_like(y, bool)
        for r, a, b in re.findall(rf"circle\(r: ([\d.]+), center: {num}\)", line):
            inside |= np.hypot(y - float(a), z - float(b)) < float(r)
        for a, b, c, d, w in re.findall(rf"slot\(from: {num}, to: {num}, width: ([\d.]+)\)", line):
            a, b, c, d, w = map(float, (a, b, c, d, w))
            t = np.clip(((y - a) * (c - a) + (z - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1)
            inside |= np.hypot(y - a - t * (c - a), z - b - t * (d - b)) < w / 2
        for corners in re.findall(r"polygon\(\[(\[.*?\])\]", line):                # its rounded corners are taken as sharp
            points = [tuple(map(float, q)) for q in re.findall(num, corners)]
            crossings = np.zeros_like(y, int)
            for (a, b), (c, d) in zip(points, points[1:] + points[:1]):
                if b != d:
                    crossings += (z >= min(b, d)) & (z < max(b, d)) & (y < a + (z - b) * (c - a) / (d - b))
            inside |= crossings % 2 == 1
        for wide, tall, a, b in re.findall(rf"rect\(([\d.]+), ([\d.]+), center: {num}\)", line):
            inside |= (np.abs(y - float(a)) < float(wide) / 2) & (np.abs(z - float(b)) < float(tall) / 2)
        return inside

    body = shape(find(r"(body = circle.*)", "rocker").group(1))
    slot = shape(find(r"(fork = circle.*)", "rocker").group(1))

    def side(name):
        """Half the rocker's width at each y, left by the cut of this name, from the corners of its first polygon."""
        corners = find(rf"{name} = polygon\(\[(.*?\])\]", "rocker").group(1)
        return sorted((float(b), float(a)) for a, b in re.findall(num, corners) if float(a) < 30)

    whole = float(find(r"body = extrude\(body_plan, ([\d.]+)\)", "rocker").group(1)) / 2
    lobe_side, valve_side = side("sides"), side("tips")
    outer = np.full_like(y, whole)
    for points, there in ((lobe_side, y < lobe_side[-1][0]), (valve_side, y > valve_side[0][0])):
        outer = np.where(there, np.interp(y, *zip(*points)), outer)
    # the two valve arms stand apart, and the spark plug's tube passes between them. The cut at full lift takes a little more, which is left out
    gap = float(find(r"between = rect\(([\d.]+),", "rocker").group(1)) / 2
    tube = float(find(r"tube_way = cut\(.*d: ([\d.]+)\)", "rocker").group(1)) / 2
    inner = np.maximum(np.where(y > 0, gap, 0), np.sqrt(np.maximum(tube ** 2 - y ** 2, 0)))
    slot_width = float(find(r"fork = cut\(fork_plan, depth: ([\d.]+)\)", "rocker").group(1))
    pin_r = float(find(r"roller_bore = cut\(.*d: ([\d.]+)\)", "rocker").group(1)) / 2
    pad = geom["pad"]
    bore = float(find(r"pin_bore = .*d: ([\d.]+)\)", "rocker").group(1)) / 2
    body &= np.hypot(y - pivot[0], z - pivot[1]) > bore
    width = (2 * np.maximum(outer - inner, 0) - slot_width * slot) * body
    width = np.where(np.hypot(y - pad[0], z - pad[1]) < pin_r, 0, width)
    element = density("rocker") * width * 0.01
    ring = density("rocker_roller") * math.pi * (geom["pad_r"] ** 2 - pin_r ** 2) * geom["pad_width"]
    pin = density("roller_pin") * math.pi * pin_r ** 2 * float(find(r"pin = extrude\(plan, ([\d.]+), both: true\)", "roller_pin").group(1))
    reach = float(np.sum((pad - pivot) ** 2))
    inertia = float(np.sum(element * ((y - pivot[0]) ** 2 + (z - pivot[1]) ** 2)))
    inertia += (ring + pin) * reach + ring * (geom["pad_r"] ** 2 + pin_r ** 2) / 2 + pin * pin_r ** 2 / 2
    return inertia, float(element.sum()) + ring + pin


def masses(v):
    names = dict(seat=param("retainer", "seat"), installed=param("retainer", "installed"))
    retainer = density("retainer") * revolved(outline("retainer", **names))
    asm = (SOURCE / "front_cylinder.asm.txt").read_text()
    ex = re.search(r'ex_a_valve = part\("valve.part", head_d: ([\d.]+), length: ([\d.]+)\)', asm)
    inertia, rocker = rocker_inertia()
    arm = camgeom.PER_TURN / (2 * math.pi)                       # mm of valve travel per radian of rocker
    inlet = {"Valve": valve_mass(param("valve", "head_d"), param("valve", "length")),
             "Bucket": density("bucket") * revolved(outline("bucket", top=param("bucket", "top"))),
             "Retainer": retainer, "Shim and collets": v["shim_and_collets"]}
    exhaust = {"Valve": valve_mass(*map(float, ex.groups())), "Retainer": retainer, "Lash adjuster and collets": v["shim_and_collets"],
               "Half the rocker, as felt at a valve": inertia / arm ** 2 / 2}
    return inlet, exhaust, rocker


# ------------------------------------------------------------------ lift curves
def lifts():
    cam, _ = cam_lift.load_inputs()
    (in_th, f, _, _), _ = cam_lift.solve_candidate(cam_lift.design_choices(cam))
    gap = json.loads((ROOT / "tools/cylinder/inputs.json").read_text())["shared"]["exhaust_clearance"]["value"]
    ex = json.loads((ROOT / "model/generators/camlobes.json").read_text())["exhaust"]
    th = np.array(ex["alpha_deg"]) * DEG
    s = np.array(ex["valve_lift_curve"])
    ds = np.gradient(s, th)
    return cam, (in_th, *f[:3]), (th, s, ds, np.gradient(ds, th)), np.array(ex["outline"]), gap


# ------------------------------------------------------------------ spring
def tensile(d, table):
    return next(s for top, s in table if d <= top)


def spring_mass(d, D, coils):
    return math.pi * d * d / 4 * math.pi * D * coils * density("valve_spring")


def spring_felt(d, D, n, v):
    """The spring's mass as felt at the valve: a third of the working coils, which move in proportion, and all of the closed end on the retainer."""
    return spring_mass(d, D, n) / 3 + spring_mass(d, D, v["dead_coils"] / 2)


def judge(d, D, n, shut, height, travel, need, omega, mass, v):
    """One spring's figures. need is a list of (compression mm, deceleration mm/rad2) points."""
    G = v["shear_modulus"]
    k = G * d ** 4 / (8 * D ** 3 * n)
    full = shut + k * travel
    moving = mass + spring_felt(d, D, n, v)
    x, a = need
    force = shut + k * x
    margin = float((force / (moving * a / 1000 * omega ** 2)).min())
    C = D / d
    wahl = (4 * C - 1) / (4 * C - 4) + 0.615 / C
    tau = lambda f: 8 * f * D / (math.pi * d ** 3) * wahl
    top, low = tau(full), tau(shut)
    Ssu = v["shear_strength_share"] * tensile(d, v["tensile_strength"])
    Sa, Sm = v["endurance"]
    Se = Sa / (1 - Sm / Ssu)
    fatigue = 1 / ((top - low) / 2 / Se + (top + low) / 2 / Ssu)
    surge = 0.5 * math.sqrt(k * 1000 / spring_mass(d, D, n)) / (omega / 2 / math.pi)
    gap = height - travel - (n + v["dead_coils"]) * d
    return dict(d=d, D=D, n=n, k=k, shut=shut, full=full, moving=moving, margin=margin, top=top, low=low, fatigue=fatigue,
                surge=surge, gap=gap, free=height + shut / k, share=top / (tensile(d, v["tensile_strength"])))


def choose(floor, height, travel, need, omega, mass, v, bore_max):
    """The spring with the least force at full lift that meets every target. If none does, the one that comes nearest on fatigue."""
    best = nearest = None
    inner = v["guide_and_seal_diameter"] + 2 * v["guide_gap"]
    for d in v["wire_sizes"]:
        for D in np.arange(math.ceil((inner + d) * 4) / 4, bore_max - d + 1e-9, 0.25):
            for n in np.arange(3.0, 8.01, 0.25):
                if height - travel - (n + v["dead_coils"]) * d < v["coil_gap"]:
                    continue
                k = v["shear_modulus"] * d ** 4 / (8 * D ** 3 * n)
                moving = mass + spring_felt(d, D, n, v)
                x, a = need
                shut = max(floor, float((v["force_margin"] * moving * a / 1000 * omega ** 2 - k * x).max()))
                shut = math.ceil(shut / 5) * 5
                r = judge(d, float(D), float(n), shut, height, travel, need, omega, mass, v)
                if r["surge"] < v["surge_target"]:
                    continue
                if r["fatigue"] < v["fatigue_target"]:
                    if nearest is None or r["fatigue"] > nearest["fatigue"]:
                        nearest = r
                    continue
                if best is None or r["full"] < best["full"]:
                    best = r
    return best or nearest


def need_points(curve, clearance):
    th, s, ds, dds = curve
    on = (dds < 0) & (s > clearance)
    return s[on] - clearance, -dds[on]


def drawn_spring(which):
    """Wire, mean diameter and working coils as the model draws them: the part's defaults for the inlet, the cylinder assembly's figures for the exhaust."""
    if which == "inlet":
        return tuple(param("valve_spring", n) for n in ("wire", "coil_d", "coils"))
    line = re.search(r'ex_a_spring = part\("valve_spring.part", (.*)\)', (SOURCE / "front_cylinder.asm.txt").read_text()).group(1)
    return tuple(float(re.search(rf"\b{n}: ([\d.]+)", line).group(1)) for n in ("wire", "coil_d", "coils"))


# ------------------------------------------------------------------ contact stress
def inlet_stress(curve, sp, omega, clearance, cam):
    """MPa along the lobe, and the length of the contact line, which the bucket's round edge shortens."""
    th, s, ds, dds = curve
    force = np.where(s > clearance, sp["shut"] + sp["k"] * (s - clearance) + sp["moving"] * dds / 1000 * omega ** 2, 0)
    rho = cam["base_radius"] + s + dds
    chord = 2 * np.sqrt(np.maximum((cam["bucket_diameter"] / 2) ** 2 - ds ** 2, 0))
    width = np.minimum(cam["lobe_width"], chord)
    return np.array([hertz_line(max(f, 0), r, w) for f, r, w in zip(force, rho, width)]), width, force


def exhaust_stress(curve, line, sp, omega, clearance, width, gas=0.0):
    """MPa along the exhaust lobe, and the force on the rocker's roller, N, which balances both valves about the rocker pin.
    gas is the cylinder pressure's force on each valve, N, at each point of the lift curve."""
    th, s, ds, dds = curve
    R, H = camgeom.rocker_geom(), camgeom.head_geom()
    prof, pitch = camgeom.pad_profile(th, s, R["pad_r"], R, H)
    if np.abs(prof - line).max() > 0.01:
        raise SystemExit("the exhaust lobe drawn in the model is not the one its lift curve gives; rerun model/generators/camlobes.py")
    each = np.where(s > clearance, sp["shut"] + sp["k"] * (s - clearance) + sp["moving"] * dds / 1000 * omega ** 2 + gas, 0)
    torque = 2 * each * camgeom.PER_TURN / (2 * math.pi)                       # N mm about the pin
    centre = camgeom.pad_centre(s, R, H) + H["cam"] - R["pivot"]
    n = (pitch - prof) / R["pad_r"]
    n = np.array([camgeom.rot(camgeom.rot(n[i], math.pi / 2), th[i]) for i in range(len(th))])
    lever = np.abs(centre[:, 0] * n[:, 1] - centre[:, 1] * n[:, 0])
    force = torque / lever
    rho = -camgeom.curvature_radius(prof)
    ok = np.arange(len(th))
    ok = (ok > 6) & (ok < len(th) - 7) & (s > clearance)
    combined = np.where(ok, 1 / (1 / R["pad_r"] + 1 / np.where(ok, rho, 1)), 1)
    p = np.array([hertz_line(max(f, 0), r, width) if good else 0.0 for f, r, good in zip(force, combined, ok)])
    return p, force


# ------------------------------------------------------------------ the exhaust rocker's roller
def gas_force(curve, clearance, rpm, throttle):
    """N on each exhaust valve along the lift curve: the highest pressure of the cylinder model's cases at this speed and throttle,
    less one atmosphere, on the whole valve head. That is on the high side: the port's own pressure is left out."""
    runs = np.load(ROOT / "tools/cylinder/pressure-histories.npz")
    cases = [k.split("|") for k in runs.files if k.startswith("custom|")]
    speed = min({float(c[1]) for c in cases}, key=lambda n: abs(n - rpm))
    opening = min((float(c[2]) for c in cases if float(c[2]) >= throttle), default=1.0)
    crank = 360 - 2 * param("camshaft", "exhaust_centre") + 2 * curve[0] / DEG    # after firing top dead centre
    pressure = np.max([np.interp(crank, runs["crank_deg"], runs["|".join(c)]) for c in cases if float(c[1]) == speed and float(c[2]) == opening], axis=0)
    assembly = (SOURCE / "front_cylinder.asm.txt").read_text(encoding="utf-8")
    head_d = float(re.search(r'ex_a_valve = part\("valve.part", head_d: ([\d.]+)', assembly).group(1))
    return np.where(curve[1] > clearance, np.maximum(pressure / 1e6 - 0.101325, 0) * math.pi / 4 * head_d ** 2, 0)


def ride():
    """The custom engine's states on the reference ride: name, share of time, rpm, throttle area open."""
    text = (ROOT / "tools/duty/results.md").read_text(encoding="utf-8")
    share = {m[0]: float(m[1]) / 100 for m in re.findall(r"^\| ([^|]+) \| (\d+)% \| [\d.]+ \| (?:\d|none) \|", text, re.M)}
    table = re.search(r"^## Custom, final drive.*?\n(.*?)\n## ", text, re.M | re.S).group(1)
    states = [(m[0], share[m[0]], float(m[1].replace(",", "")), float(m[2]) / 100)
              for m in re.findall(r"^\| ([^|]+) \| ([\d,]+) \| [^|]+ \| [^|]+ \| ([\d.]+)% ", table, re.M) if m[0] in share]
    if abs(sum(x[1] for x in states) - 1) > 0.001:
        raise SystemExit("tools/duty/results.md: the shares of the custom engine's ride do not add up to one")
    return states


def roller_turns(curve, line):
    """The roller's turns for one turn of the camshaft, if it never slips, and the length of lobe that each point of the curve stands for, mm."""
    step = np.linalg.norm(np.diff(line, axis=0), axis=1)
    rest = 2 * math.pi - (curve[0][-1] - curve[0][0])
    length = step.sum() + rest * np.linalg.norm(line[0])
    return length / (2 * math.pi * camgeom.rocker_geom()["pad_r"]), np.r_[step, 0] / length


def roller_damage(force, share, turns, rpm, rating):
    """Lives used in an hour, by ISO 281 for a roller bearing: 10% of bearings fail by one life."""
    mean = float((share * np.maximum(force, 0) ** (10 / 3)).sum() ** 0.3)
    return rpm / 2 * 60 * turns / (1e6 * (rating / mean) ** (10 / 3)), mean


def roller_report(curve, line, sp, clearance, width, v, ceiling):
    turns, share = roller_turns(curve, line)
    rating, limit = v["roller_rating"], v["rolling_limit"]
    L = ["", "## The exhaust rocker's roller", "",
         f"The roller is {2 * camgeom.rocker_geom()['pad_r']:g} mm in diameter and rolls on a {width:g} mm wide lobe. The figures below add the cylinder pressure that the exhaust valves open against. "
         "They use the highest pressure of the cylinder model's cases at each speed, on the whole valve head, so they are on the high side.", "",
         f"For rolling contact a bearing maker, RBC, gives {limit:,} MPa at a surface hardness of HRC 58 as the greatest stress for unlimited life of a track and its roller (documented, `inputs.json`).", "",
         "| Crank rpm, full throttle | Greatest force on the roller, N | Greatest contact stress, MPa | Where, cam degrees from the nose | Limit over stress | Roller speed, rpm | Bearing life, h |", "|---|---|---|---|---|---|---|"]
    peak = 0
    for rpm in (v["slow_speed"], 4000, 6000, int(ceiling)):
        gas = gas_force(curve, clearance, rpm, 1.0)
        p, force = exhaust_stress(curve, line, sp, cam_speed(rpm / 2), clearance, width, gas)
        used, _ = roller_damage(force, share, turns, rpm, rating)
        i = int(p.argmax())
        peak = max(peak, float(force.max()))
        L.append(f"| {rpm:,} | {force.max():.0f} | {p[i]:.0f} | {abs(curve[0][i]) / DEG:.0f} | {limit / p[i]:.2f} | {rpm / 2 * turns:.0f} | {1 / used:.0f} |")
    used = 0
    for _, part, rpm, throttle in ride():
        _, force = exhaust_stress(curve, line, sp, cam_speed(rpm / 2), clearance, width, gas_force(curve, clearance, rpm, throttle))
        used += part * roller_damage(force, share, turns, rpm, rating)[0]
    slot = float(find(r"fork = cut\(fork_plan, depth: ([\d.]+)\)", "rocker").group(1))
    across = 2 * float(find(r"sides = polygon\(\[\[([\d.]+)", "rocker").group(1))
    pin_d = float(find(r"pin = circle\(d: ([\d.]+)\)", "roller_pin").group(1))
    bend = peak * (across + slot) / 2 / 4 / (math.pi * pin_d ** 3 / 32)
    L += ["", f"The lowest speed uses the cylinder model's pressures at its own lowest speed, 2,000 rpm.", "",
          f"**Bearing life over the reference ride: about {round(1 / used, -1):.0f} hours** (`tools/duty/results.md`), against a working life of {v['working_life']} hours for the engine. "
          f"One roller in ten is expected to fail by then. The rating used is {rating:,} N, calculated for the drawn roller with the bending of its ring included (`inputs.json`). "
          f"Its static rating is {v['roller_static_rating']:,} N, {v['roller_static_rating'] / peak:.1f} times the greatest force. "
          f"RBC also keeps the load within half the dynamic rating, so the roller has to be rated at {math.ceil(2 * peak / 100) * 100:,} N or more, which this one is{'' if rating >= 2 * peak else ' not'}. "
          "The lives assume clean oil and no slip. The roller will slip on the base circle, where the valve clearance takes the load off it; the effect is not calculated.", "",
          f"The roller's pin, {pin_d:g} mm in diameter, bends to about {round(bend, -1):.0f} MPa under the greatest force, taken at the middle of the pin."]
    return L


# ------------------------------------------------------------------ report
def main():
    v = load()
    cam, inlet, exhaust, line, ex_gap = lifts()
    in_gap = cam["inlet_clearance_mm"]
    omega = cam_speed(cam["speed_model_ceiling_rpm"] / 2)
    slow = cam_speed(v["slow_speed"] / 2)
    m_in, m_ex, rocker = masses(v)
    height = param("valve_spring", "installed")
    bucket_in = float(find(r"\[([\d.]+), top - 24\], \[\1, top - 2.6\]", "bucket").group(1))
    widest = 2 * (bucket_in - v["retainer_gap"])
    ex_width = float(find(r"exhaust_lobe = extrude\(ex_plan, ([\d.]+)\)", "camshaft").group(1))
    pad = camgeom.rocker_geom()["pad_width"]
    springs = {"inlet": choose(v["shut_force"]["inlet"], height, inlet[1].max() - in_gap, need_points(inlet, in_gap), omega, sum(m_in.values()), v, widest),
               "exhaust": choose(v["shut_force"]["exhaust"], height, exhaust[1].max() - ex_gap, need_points(exhaust, ex_gap), omega, sum(m_ex.values()), v, widest)}
    stale = []
    for k, s in springs.items():
        if s is None:
            raise SystemExit(f"no spring in the searched sizes meets the targets for the {k} valve")
        if drawn_spring(k) != (s["d"], s["D"], s["n"]):
            print(f"WARNING: the model draws the {k} spring as {drawn_spring(k)} (wire, mean diameter, working coils), not the {s['d'], s['D'], s['n']} chosen here", file=sys.stderr)
            stale.append(k)

    ceiling = format(int(cam["speed_model_ceiling_rpm"]), ",")
    L = ["# Draft valve springs and lobe contact stress", "",
         "Written by `tools/valvetrain/valve_springs.py`; do not edit by hand. Every figure is calculated, from inputs whose evidence status is in `inputs.json`. "
         "The valve gear is taken as rigid. Gas force on the exhaust valves is left out except in the section on the roller. Nothing has been built or tested. " +
         ("The model draws these springs." if not stale else f"**The model does not yet draw this spring for the {' or the '.join(stale)} valve.**"), "",
         "## Moving mass at one valve", "", "| Part | Inlet, g | Exhaust, g |", "|---|---|---|"]
    names = list(dict.fromkeys([*m_in, *m_ex]))
    for n in names:
        L.append(f"| {n} | " + " | ".join(f"{1000 * m[n]:.1f}" if n in m else "–" for m in (m_in, m_ex)) + " |")
    L.append(f"| Spring: a third of the working coils and one closed end | {1000 * (springs['inlet']['moving'] - sum(m_in.values())):.1f} | {1000 * (springs['exhaust']['moving'] - sum(m_ex.values())):.1f} |")
    L.append(f"| **Total** | **{1000 * springs['inlet']['moving']:.0f}** | **{1000 * springs['exhaust']['moving']:.0f}** |")
    L += ["", f"`tools/cam/inputs.json` uses {1000 * cam['moving_mass_kg']:.0f} g for the inlet. The whole rocker is {1000 * rocker:.0f} g as drawn.", "",
          "## Springs", "",
          f"Each is the spring with the least force at full lift that keeps {v['force_margin']:g} times the force needed at {ceiling} rpm at every point of the lift curve, and meets the other targets.", "",
          "| | Inlet | Exhaust | Target |", "|---|---|---|---|"]
    order = [springs[k] for k in ("inlet", "exhaust")]
    rows = [("Wire, mm", "d", ".1f", ""), ("Mean coil diameter, mm", "D", ".2f", ""), ("Working coils", "n", ".2f", ""), ("Free length, mm", "free", ".1f", ""),
            ("Rate, N/mm", "k", ".1f", ""), ("Force, valve shut, N", "shut", ".0f", f"at least {v['shut_force']['inlet']} inlet, {v['shut_force']['exhaust']} exhaust"),
            ("Force at full lift, N", "full", ".0f", "least"), (f"Least force margin at {ceiling} rpm", "margin", ".2f", f"{v['force_margin']:g}"),
            ("Greatest shear stress, MPa", "top", ".0f", ""), ("Fatigue factor", "fatigue", ".2f", f"{v['fatigue_target']:g}"),
            (f"Spring's own frequency over the camshaft's at {ceiling} rpm", "surge", ".1f", f"{v['surge_target']:g}"), ("Travel left before the coils touch, mm", "gap", ".1f", f"{v['coil_gap']:g}")]
    for name, key, f, target in rows:
        L.append(f"| {name} | " + " | ".join(format(s[key], f) for s in order) + f" | {target} |")
    short = [name for name, s in zip(("the inlet lobe", "the exhaust lobe"), order) if s["fatigue"] < v["fatigue_target"]]
    if short:
        L += ["", f"**For {' and '.join(short)}, no spring in the search meets every target.** The one shown comes nearest on fatigue and meets the rest."]
    L += ["", f"Installed height {height:g} mm, from the model.", "", "## Contact stress along the lobes", "",
          f"Slow is {v['slow_speed']:,} crank rpm. "
          f"For a follower that slides, as the inlet bucket does, a teaching source gives {v['contact_limit'][0]} to {v['contact_limit'][1]} MPa as the limit, depending on materials. "
          "The exhaust lobe has a roller, whose limit is in the next section.", "",
          "| Lobe | Greatest, slow, MPa | Where, cam degrees from the nose | At the nose, slow | Greatest at %s rpm | Where | Shortest contact line, mm |" % ceiling, "|---|---|---|---|---|---|---|"]

    def row(name, curve, a, b, width):
        th = curve[0]
        i, j, top = int(a.argmax()), int(b.argmax()), int(curve[1].argmax())
        L.append(f"| {name} | {a[i]:.0f} | {abs(th[i]) / DEG:.0f} | {a[top]:.0f} | {b[j]:.0f} | {abs(th[j]) / DEG:.0f} | {width:.1f} |")

    a, w, _ = inlet_stress(inlet, springs["inlet"], slow, in_gap, cam)
    b, _, _ = inlet_stress(inlet, springs["inlet"], omega, in_gap, cam)
    row("Inlet", inlet, a, b, w[inlet[1] > in_gap].min())
    for width, name in ((ex_width, f"Exhaust, {ex_width:g} mm wide as drawn"), (pad, f"Exhaust, if it were {pad:g} mm wide")):
        a, fa = exhaust_stress(exhaust, line, springs["exhaust"], slow, ex_gap, width)
        b, fb = exhaust_stress(exhaust, line, springs["exhaust"], omega, ex_gap, width)
        row(name, exhaust, a, b, width)
    L += ["", "The bucket's face is round, so a contact line far from its centre is cut short; the last column gives the shortest. "
          "The exhaust lobe bears on both valves' springs through one roller, which is why its stress is higher. Cylinder pressure on the opening exhaust valves adds to it, and is included only in the next section."]
    L += roller_report(exhaust, line, springs["exhaust"], ex_gap, ex_width, v, cam["speed_model_ceiling_rpm"])
    (HERE / "results.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
