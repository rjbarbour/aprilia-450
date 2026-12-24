#!/usr/bin/env python3
"""Cam lift curves on a flat bucket: displacement and its six derivatives.

Compares the three-arc inlet lobe the model first held with the candidate lift
curve that replaced it, which has clearance ramps and an acceleration curve smooth enough for jerk,
snap, crackle and pop to stay finite and continuous.

Run from the repository root:
    python3 tools/cam/cam_lift.py
It reads tools/cam/inputs.json and the lobe width, bucket radius and rev ceiling
from model/source/, and writes results.md, candidate-lift.csv and
cam-lift-derivatives.png beside it. Needs Matplotlib and
what requirements.txt lists.

The cam maths is in the library camshaft-profile-designer, pinned in requirements.txt. This script
holds what belongs to this engine: its inputs, the comparison and the report.

Kinematics only: the valve gear is taken as rigid. Spring surge, bucket
tilt and oil films are outside it. Nothing here has been built or tested.
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from camshaft_profile_designer.errors import CamError
from camshaft_profile_designer.lift import Side, duration_at, solve, three_arc
from camshaft_profile_designer.loads import hertz_line

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "model" / "source"
NAMES = ["Lift", "Velocity", "Acceleration", "Jerk", "Snap", "Crackle", "Pop"]


def load_inputs():
    raw = json.loads((HERE / "inputs.json").read_text())
    missing = [k for k, v in raw.items() if not k.startswith("_") and v.get("value") is None]
    if missing:
        raise SystemExit("inputs.json has no value for: " + ", ".join(missing))
    v = {k: e["value"] for k, e in raw.items() if not k.startswith("_")}
    v.update(model_values())
    v.update(lift=v["lift_mm"], base_radius=v["base_radius_mm"], flank_radius=v["superseded_flank_radius_mm"], nose_radius=v["superseded_nose_radius_mm"])
    return v, raw


def model_values():
    """Lobe width, bucket radius and rev ceiling as drawn, read from the model source so that they are defined once."""
    cam = (SOURCE / "camshaft.part.txt").read_text()
    width = float(re.search(r"inlet_lobe_a = extrude\(in_a_plan, ([\d.]+)\)", cam).group(1))
    bucket = (SOURCE / "bucket.part.txt").read_text()
    bucket_r = float(re.search(r"polygon\(\[\[0, top\], \[([\d.]+), top\]", bucket).group(1))
    ceiling = float(re.search(r"param rev_limit: \w+ = ([\d.]+)", (SOURCE / "crank.part.txt").read_text()).group(1))
    return dict(lobe_width=width, bucket_diameter=2 * bucket_r, speed_model_ceiling_rpm=ceiling)


def design_choices(v):
    """The inputs as solve_candidate takes them, with angles in radians."""
    deg = math.pi / 180
    return dict(lift=v["lift"], ramp_blend=v["ramp_blend_deg"] * deg, ramp_hold=v["ramp_hold_deg"] * deg,
                ramp_velocity=v["ramp_velocity_mm_per_deg"] / deg, rise_share=v["rise_share"], hold_share=v["hold_share"],
                fall_share=v["fall_share"], nose_build_share=v.get("nose_build_share"), reference_lift=v["reference_lift"], target_duration=v["target_duration_cam_deg"] * deg)


def solve_candidate(p):
    """A symmetrical lift curve from the library. Angles in p are radians. model/generators/camlobes.py uses this for the exhaust too."""
    side = Side(*(p[k] for k in ("ramp_blend", "ramp_hold", "ramp_velocity", "rise_share", "hold_share", "fall_share")), p.get("nose_build_share"))
    try:
        c = solve(p["lift"], p["reference_lift"], p["target_duration"], side)
    except CamError as e:
        raise SystemExit(str(e))
    return (c.theta, c.f, c.peak_opening, c.nose), c.opening_main


# -------------------------------------------------------------------- reporting
def limits(theta, f, rb):
    offset = np.abs(f[1]).max()                    # contact point's travel across the bucket, mm
    rho = rb + f[0] + f[2]                         # lobe's radius of curvature, mm
    return offset, rho.min()


def main():
    v, raw = load_inputs()
    deg = math.pi / 180
    p = design_choices(v)
    (th_c, f_c, Ap, An), main_half = solve_candidate(p)
    th_a = np.linspace(th_c[0], th_c[-1], 40001)
    f_a, half_a, gamma_a = three_arc(th_a, v["base_radius"], v["flank_radius"], v["nose_radius"], v["lift"])

    rows = []
    for name, th, f in (("Three-arc lobe (superseded)", th_a, f_a), ("Candidate (now in the model)", th_c, f_c)):
        off, rho = limits(th, f, v["base_radius"])
        if rho <= 0:
            raise SystemExit(f"{name}: the lobe's radius of curvature falls to {rho:.2f} mm, so a flat bucket cannot follow it. "
                             "Lengthen the period, lower the lift or enlarge the base circle.")
        rows.append(dict(name=name, th=th, f=f, offset=off, rho=rho,
                         dur_ref=duration_at(th, f[0], v["reference_lift"]) / deg,
                         dur_open=duration_at(th, f[0], v["inlet_clearance_mm"]) / deg,
                         dur_cam=duration_at(th, f[0], 1e-4) / deg,
                         a_pos=f[2].max(), a_neg=f[2].min(),
                         peaks=[np.abs(f[k]).max() for k in range(7)]))

    # ----- results file
    L = []
    L.append("# Cam lift curves: results\n")
    L.append("Written by `tools/cam/cam_lift.py` from `tools/cam/inputs.json`. Angles are cam degrees; crank degrees are twice these. "
             "Every figure is calculated from the inputs, whose evidence status is in the inputs file. "
             "Kinematics only: the valve gear is taken as rigid. Nothing has been built or tested.\n")
    L.append("## Shape\n")
    L.append("| | Three-arc lobe (superseded) | Candidate (now in the model) |\n|---|---|---|")
    a, c = rows
    L.append(f"| Lift | {v['lift']:.2f} mm | {c['f'][0].max():.2f} mm, of which the ramp is {c['f'][0][np.searchsorted(c['th'], c['th'][0] + p['ramp_blend'] + p['ramp_hold'])]:.2f} mm |")
    L.append(f"| Open period at {v['reference_lift']:g} mm lift | {a['dur_ref']:.1f}° | {c['dur_ref']:.1f}° |")
    L.append(f"| Valve open, seat to seat (lift above the {v['inlet_clearance_mm']:g} mm clearance) | {a['dur_open']:.1f}° | {c['dur_open']:.1f}° |")
    L.append(f"| Cam off its base circle | {a['dur_cam']:.1f}° | {c['dur_cam']:.1f}°, ramps included |")
    L.append(f"| Contact point's travel from the bucket centre | {a['offset']:.2f} mm | {c['offset']:.2f} mm |")
    L.append(f"| Bucket radius | {v['bucket_diameter'] / 2:.2f} mm | {v['bucket_diameter'] / 2:.2f} mm |")
    on = lambda r: "yes" if r["offset"] < v["bucket_diameter"] / 2 else "NO: the contact point runs off the bucket"
    L.append(f"| Contact point stays on the bucket | {on(a)} | {on(c)} |")
    L.append(f"| Lobe's least radius of curvature | {a['rho']:.2f} mm | {c['rho']:.2f} mm |")
    L.append(f"| Acceleration, peak opening | {a['a_pos'] * deg * deg * 1000:.2f} µm/deg² | {c['a_pos'] * deg * deg * 1000:.2f} µm/deg² |")
    L.append(f"| Acceleration, peak over the nose | {a['a_neg'] * deg * deg * 1000:.2f} µm/deg² | {c['a_neg'] * deg * deg * 1000:.2f} µm/deg² |")
    L.append("\n## Derivatives\n")
    L.append("Peak magnitude of each, per cam degree. On the three-arc lobe the acceleration steps at four points "
             "(where the base circle meets each flank and each flank meets the nose), so jerk and every higher derivative are unbounded there; "
             "the figures given for it are the peaks between those points.\n")
    L.append("| Derivative | Unit | Three-arc lobe | Candidate |\n|---|---|---|---|")
    for k in range(7):
        unit = "mm" if k == 0 else f"mm/deg{'' if k == 1 else '^' + str(k)}"
        ta = f"{a['peaks'][k] * deg ** k:.3g}" + (" between steps; unbounded at them" if k >= 3 else "")
        L.append(f"| {NAMES[k]} | {unit} | {ta} | {c['peaks'][k] * deg ** k:.3g} |")
    L.append("\n## At speed\n")
    m = v["moving_mass_kg"]
    speeds = [(int(v["speed_model_ceiling_rpm"]), "the model's ceiling, read from `model/source/crank.part.txt`"),
              (int(v["speed_discussed_rpm"]), "assumed: a limit under discussion on issue #8"),
              (int(v["speed_standard_limiter_rpm"]), "documented: the standard RXV 450 limiter")]
    L.append("Speeds: " + "; ".join(f"{r:,} rpm ({why})" for r, why in speeds) + ".\n")
    L.append(f"Moving mass {m * 1000:.0f} g is calculated from the drawn parts and spring margin {v['spring_margin']:.2f} is assumed. "
             "The spring force is what holds the bucket on the cam over the nose at that speed: mass times the peak deceleration, times the margin. "
             f"Contact stress is for a steel lobe {v['lobe_width']:g} mm wide on a steel bucket, on the nose's radius of curvature. "
             "At speed the contact force over the nose is the spring force less the inertia force, so it is small; "
             "at idle there is no inertia relief and the whole spring force bears on the nose, which is the worse case for a spring sized for that speed.\n")
    L.append("| Crank rpm | Curve | Peak opening acceleration | Peak deceleration | Spring force at the nose | Seating velocity | Nose contact stress at that speed | Nose contact stress at idle, same spring |\n|---|---|---|---|---|---|---|---|")
    for rpm, _ in speeds:
        w = rpm / 2 * 2 * math.pi / 60
        for r in rows:
            th, f = r["th"], r["f"]
            force = m * abs(r["a_neg"]) / 1000 * w * w * v["spring_margin"]
            seat = abs(f[1][np.argmax(f[0] >= v["inlet_clearance_mm"])])      # velocity where the clearance is taken up
            rho_nose = (v["base_radius"] + f[0] + f[2])[np.argmax(f[0])]
            net = force - m * abs(r["a_neg"]) / 1000 * w * w           # contact force over the nose at speed
            L.append(f"| {rpm:,} | {r['name']} | {r['a_pos'] / 1000 * w * w:,.0f} m/s² | {abs(r['a_neg']) / 1000 * w * w:,.0f} m/s² | "
                     f"{force:,.0f} N | {seat / 1000 * w:.2f} m/s | {hertz_line(net, rho_nose, v['lobe_width']):,.0f} MPa | {hertz_line(force, rho_nose, v['lobe_width']):,.0f} MPa |")
    L.append(f"\nSeating velocity is the bucket's velocity at the lift where the valve clearance of {v['inlet_clearance_mm']:g} mm is taken up. "
             "On the three-arc lobe that point is on the flank; on the candidate it is on the ramp.\n")
    L.append("| Crank rpm | Curve | Inertia force on the cam at peak opening acceleration |\n|---|---|---|")
    for rpm, _ in speeds:
        w = rpm / 2 * 2 * math.pi / 60
        for r in rows:
            L.append(f"| {rpm:,} | {r['name']} | {m * r['a_pos'] / 1000 * w * w:,.0f} N |")
    L.append("\nThe spring's own force adds to that on the opening flank. A draft spring, and the contact stress along the lobe with it, are in `tools/valvetrain/results.md`.\n")
    L.append("## Candidate's construction\n")
    L.append(f"A constant-velocity ramp of {v['ramp_velocity_mm_per_deg']:g} mm/deg, blended in over {v['ramp_blend_deg']:g}° and held for {v['ramp_hold_deg']:g}°, "
             f"then one positive acceleration pulse and a deceleration that builds up to a constant value over the nose. "
             f"The pulse rises over {v['rise_share']:.0%} of the main half-period, holds for {v['hold_share']:.0%} and falls over {v['fall_share']:.0%}. The deceleration builds over {v.get('nose_build_share', v['fall_share']):.0%}. "
             f"Each change of acceleration follows a ninth-order smooth step, which has four zero derivatives at each end; the ramp's velocity follows an eleventh-order one. "
             f"So the acceleration's first four derivatives (jerk, snap, crackle, pop) are continuous everywhere. The two amplitudes are solved so that velocity is zero and lift is {v['lift']:.2f} mm at the nose; "
             f"the main half-period ({math.degrees(main_half):.2f}°) is solved so that the period at {v['reference_lift']:g} mm lift is {v['target_duration_cam_deg']:g}°. "
             "The closing side mirrors the opening side.\n")
    (HERE / "results.md").write_text("\n".join(L).rstrip() + "\n")

    step_deg = 0.5
    grid = np.arange(math.ceil(th_c[0] / deg / step_deg) * step_deg, th_c[-1] / deg + 1e-9, step_deg)
    np.savetxt(HERE / "candidate-lift.csv", np.c_[grid, np.interp(grid * deg, th_c, f_c[0])], fmt=["%.1f", "%.5f"],
               delimiter=",", header="cam_angle_deg_from_nose,lift_mm", comments="")

    plot(rows, v, deg, half_a, gamma_a)
    print((HERE / "results.md").read_text())


def plot(rows, v, deg, half_a, gamma_a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    blue, orange, ink, soft = "#257de0", "#f47230", "#191919", "#666666"
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#cfcfcf", "axes.labelcolor": soft, "xtick.color": soft, "ytick.color": soft,
                         "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
    fig, axes = plt.subplots(7, 1, figsize=(7.2, 13.2), sharex=True)
    a, c = rows
    steps = [s * g for g in (half_a, gamma_a) for s in (-1, 1)]
    for k, ax in enumerate(axes):
        sc = deg ** k
        ya = a["f"][k] * sc
        if k >= 3:                                   # break the line where the derivative is unbounded
            ya = ya.copy()
            for s in steps:
                ya[np.abs(a["th"] - s) < 0.15 * deg] = np.nan
            for s in steps:
                ax.axvline(s / deg, color=blue, lw=0.8, ls=(0, (2, 2)), alpha=0.7)
        ax.plot(a["th"] / deg, ya, color=blue, lw=2, label="Three-arc lobe, superseded")
        ax.plot(c["th"] / deg, c["f"][k] * sc, color=orange, lw=2, label="Candidate with ramps, now in the model")
        ax.axhline(0, color="#e3e3e3", lw=0.8, zorder=0)
        unit = "mm" if k == 0 else f"mm/deg{'' if k == 1 else '$^{%d}$' % k}"
        ax.set_ylabel(f"{NAMES[k]}\n{unit}", color=ink)
        ax.grid(axis="y", color="#efefef", lw=0.8)
        ax.tick_params(length=0)
        ax.ticklabel_format(axis="y", style="sci", scilimits=(-2, 3), useMathText=True)
    axes[0].legend(frameon=False, loc="upper left", fontsize=9, labelcolor=ink)
    axes[-1].set_xlabel("Cam angle from the nose, degrees (crank angle is twice this)")
    fig.suptitle(f"Inlet cam on a flat bucket: lift {v['lift']:.2f} mm and its six derivatives", x=0.01, ha="left", color=ink, fontsize=11, y=0.997)
    fig.text(0.01, 0.976, "Calculated; rigid valve gear. The candidate is a draft, not a design to make.\n"
             "Dashed lines mark where the three-arc lobe's acceleration steps: its jerk and every higher derivative are unbounded there.",
             color=soft, fontsize=8.5, va="top", linespacing=1.4)
    fig.tight_layout(rect=(0, 0, 1, 0.955))
    fig.savefig(HERE / "cam-lift-derivatives.png", dpi=150, facecolor="white")


if __name__ == "__main__":
    main()
