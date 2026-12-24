#!/usr/bin/env python3
"""Draft valve springs for the custom engine, and the contact stress along its lobes with them.

Run from the repository root:
    python3 tools/valvetrain/valve_springs.py
It reads inputs.json, the lift curves (tools/cam, model/generators/camlobes.json) and the parts in
model/source, and writes results.md beside it. Needs NumPy.

First sums: the valve gear is rigid, the spring follows its static rate, and gas force is left out.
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
        return inside

    arm = shape(find(r"\{ ?\n?\s*(arm = .*)", "rocker").group(1))
    spar = shape(find(r"(spar = slot.*)", "rocker").group(1))
    r, a, b = map(float, find(rf"fork = circle\(r: ([\d.]+), center: {num}\)", "rocker").groups())
    wide_x, wide_y, a2, b2 = map(float, find(rf"rect\(([\d.]+), ([\d.]+), center: {num}\) \}}\n  fork = cut", "rocker").groups())
    slot = (np.hypot(y - a, z - b) < r) | ((np.abs(y - a2) < wide_x / 2) & (np.abs(z - b2) < wide_y / 2))
    slot_width = float(find(r"fork = cut\(fork_plan, depth: ([\d.]+)\)", "rocker").group(1))
    pin_r = float(find(r"roller_bore = cut\(.*d: ([\d.]+)\)", "rocker").group(1)) / 2
    pad = geom["pad"]
    bore = float(find(r"pin_bore = .*d: ([\d.]+)\)", "rocker").group(1)) / 2
    arm &= np.hypot(y - pivot[0], z - pivot[1]) > bore
    b = find(r"on xy\(([\d.]+)\) \{ bridge = rect\(([\d.]+), ([\d.]+), center: \[0, (-?[\d.]+)\]\)", "rocker")
    z0, wide, deep, mid = map(float, b.groups())
    tall = float(find(r"bridge = extrude\(bridge_plan, ([\d.]+)\)", "rocker").group(1))
    bridge = (np.abs(y - mid) < deep / 2) & (z > z0) & (z < z0 + tall)
    thick = float(find(r"arm_a = extrude\(arm_plan, ([\d.]+)\)", "rocker").group(1))
    spar_width = float(find(r"spar = extrude\(spar_plan, ([\d.]+)\)", "rocker").group(1))
    width = np.maximum(np.maximum(2 * thick * arm, (spar_width - slot_width * slot) * spar), wide * bridge)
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


def exhaust_stress(curve, line, sp, omega, clearance, width):
    """MPa along the exhaust lobe. The pad's force balances both valves about the rocker pin."""
    th, s, ds, dds = curve
    R, H = camgeom.rocker_geom(), camgeom.head_geom()
    prof, pitch = camgeom.pad_profile(th, s, R["pad_r"], R, H)
    if np.abs(prof - line).max() > 0.01:
        raise SystemExit("the exhaust lobe drawn in the model is not the one its lift curve gives; rerun model/generators/camlobes.py")
    each = np.where(s > clearance, sp["shut"] + sp["k"] * (s - clearance) + sp["moving"] * dds / 1000 * omega ** 2, 0)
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
         "The valve gear is taken as rigid and gas force on the exhaust valve is left out. Nothing has been built or tested. " +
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
          f"A teaching source gives {v['contact_limit'][0]} to {v['contact_limit'][1]} MPa as the limit for a cam and follower, depending on materials.", "",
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
          "The exhaust lobe bears on both valves' springs through one pad, which is why its stress is higher. Cylinder pressure on the opening exhaust valve adds to it and is not included."]
    (HERE / "results.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
