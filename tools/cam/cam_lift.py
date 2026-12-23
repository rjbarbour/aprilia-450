#!/usr/bin/env python3
"""Cam lift curves on a flat bucket: displacement and its six derivatives.

Compares the model's present three-arc inlet lobe with a candidate lift curve
that has clearance ramps and an acceleration curve smooth enough for jerk,
snap, crackle and pop to stay finite and continuous.

Run from the repository root:
    python3 tools/cam/cam_lift.py
It reads tools/cam/inputs.json and the lobe and bucket from model/source/, and writes results.md, candidate-lift.csv and
cam-lift-derivatives.png beside it. Needs NumPy and Matplotlib.

Kinematics only: the valve gear is taken as rigid. Spring surge, bucket
tilt and oil films are outside it. Nothing here has been built or tested.
"""
import json
import math
import re
from pathlib import Path

import numpy as np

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
    return v, raw


def model_values():
    """The lobe and bucket as drawn, read from the model source so that they are defined once."""
    cam = (SOURCE / "camshaft.part.txt").read_text()
    shape = re.search(r"let inlet_shape = (.*)", cam).group(1)
    pts = [tuple(map(float, m)) for m in re.findall(r"\[(-?[\d.]+), (-?[\d.]+)\]", shape)]
    radii = [float(r) for r in re.findall(r"radius: ([\d.]+)", shape)]
    base = math.hypot(*pts[0])                       # the path starts where the base circle meets a flank
    flank_r, nose_r = radii[0], radii[1]
    qx, qy = pts[1]                                  # where that flank meets the nose arc
    nose_centre = qx - math.sqrt(nose_r ** 2 - qy ** 2)
    width = float(re.search(r"inlet_lobe_a = extrude\(in_a_plan, ([\d.]+)\)", cam).group(1))
    bucket = (SOURCE / "bucket.part.txt").read_text()
    bucket_r = float(re.search(r"polygon\(\[\[0, top\], \[([\d.]+), top\]", bucket).group(1))
    ceiling = float(re.search(r"param rev_limit: \w+ = ([\d.]+)", (SOURCE / "crank.part.txt").read_text()).group(1))
    return dict(base_radius=base, flank_radius=flank_r, nose_radius=nose_r, lift=nose_centre + nose_r - base,
                lobe_width=width, bucket_diameter=2 * bucket_r, speed_model_ceiling_rpm=ceiling)


# ---------------------------------------------------------------- three-arc lobe
def three_arc(theta, rb, flank_r, nose_r, lift):
    """Lift and derivatives 1..6 (per radian) of a three-arc lobe on a flat follower.

    theta is the cam angle from the nose, in radians. On each arc the lift is a
    sinusoid, so every derivative is exact. Returns (array[7, n], half_angle,
    nose_half_angle).
    """
    A = flank_r - rb                      # flank centre from the cam centre
    d = rb + lift - nose_r                # nose centre from the cam centre
    # the flank meets the nose where the two arcs share a normal
    beta = math.acos((A * A + d * d - (flank_r - nose_r) ** 2) / (2 * A * d))   # angle at the cam centre between the two centres
    half = math.pi - beta                 # base circle meets flank this far from the nose
    gamma = math.asin(A * math.sin(beta) / (flank_r - nose_r))                # nose arc half-angle
    out = np.zeros((7, theta.size))
    t = np.abs(theta)
    sign = np.sign(theta)
    on_nose = t <= gamma
    on_flank = (t > gamma) & (t < half)
    psi = half - t                        # flank angle from the base-circle tangent point
    for n in range(7):
        # nose: s = d cos(t) + nose_r - rb ; flank: s = A (1 - cos(psi))
        nose = d * np.cos(t + n * math.pi / 2)
        flank = -A * np.cos(psi + n * math.pi / 2) * (-1) ** n
        if n == 0:
            nose = nose + nose_r - rb
            flank = flank + A
        odd = sign if n % 2 else 1.0      # odd derivatives change sign across the nose
        out[n] = np.where(on_nose, nose * odd, np.where(on_flank, flank * odd, 0.0))
    return out, half, gamma


# -------------------------------------------------------------- candidate curve
S9 = np.polynomial.Polynomial([0, 0, 0, 0, 0, 126, -420, 540, -315, 70])   # smooth step, four zero derivatives at each end
S11 = np.polynomial.Polynomial([0, 0, 0, 0, 0, 0, 462, -1980, 3465, -3080, 1386, -252])   # five zero derivatives at each end


def step(x, n=0, poly=S9):
    """n-th derivative of the smooth step, 0 below x=0 and (for n=0) 1 above x=1."""
    p = poly.deriv(n) if n else poly
    y = p(np.clip(x, 0, 1))
    if n:
        y = np.where((x <= 0) | (x >= 1), 0.0, y)
    return y


def candidate_half(x, p, main_half):
    """Opening half of the candidate: acceleration and its derivatives 1..4 per radian.

    x runs from 0 (start of the ramp) to the nose. Returns the shape functions of
    the ramp pulse, the positive pulse and the negative plateau, each with four
    derivatives, so the caller can scale them.
    """
    r1, r2 = p["ramp_blend"], p["ramp_hold"]
    w1, h1, w2 = (p["rise_share"] * main_half, p["hold_share"] * main_half, p["fall_share"] * main_half)
    x0 = r1 + r2                           # main event starts
    x1 = x0 + w1 + h1                      # positive pulse starts to fall
    ramp = [step(x / r1, n + 1, S11) / r1 ** (n + 1) for n in range(5)]       # d/dx of a velocity step; one order higher, since it is used through its derivative
    pos = [(step((x - x0) / w1, n) / w1 ** n) - (step((x - x1) / w2, n) / w2 ** n) for n in range(5)]
    neg = [step((x - x1) / w2, n) / w2 ** n for n in range(5)]
    return ramp, pos, neg


def cumint(y, dx):
    return np.concatenate([[0.0], np.cumsum((y[1:] + y[:-1]) * dx / 2)])


def build_candidate(p, main_half, n=40001):
    x_end = p["ramp_blend"] + p["ramp_hold"] + main_half
    x = np.linspace(0, x_end, n)
    dx = x[1] - x[0]
    ramp, pos, neg = candidate_half(x, p, main_half)
    vr = p["ramp_velocity"]                # mm per radian
    # two conditions fix the two amplitudes: zero velocity and full lift at the nose
    Iv = lambda f: cumint(f, dx)
    v_r, v_p, v_n = Iv(ramp[0]) * vr, Iv(pos[0]), Iv(neg[0])
    s_r, s_p, s_n = Iv(v_r)[-1], Iv(v_p)[-1], Iv(v_n)[-1]
    M = np.array([[v_p[-1], -v_n[-1]], [s_p, -s_n]])
    Ap, An = np.linalg.solve(M, np.array([-v_r[-1], p["lift"] - s_r]))
    acc = [vr * ramp[k] + Ap * pos[k] - An * neg[k] for k in range(5)]
    vel = Iv(acc[0])
    lift = Iv(vel)
    half = np.vstack([lift, vel] + acc)    # rows: s, v, a, j, snap, crackle, pop
    # mirror about the nose: even derivatives are even, odd ones odd
    theta = np.concatenate([x - x_end, (x_end - x)[::-1][1:]])
    full = np.hstack([half, np.array([(1 if k % 2 == 0 else -1) * half[k][::-1][1:] for k in range(7)])])
    return theta, full, Ap, An


def duration_at(theta, lift, level):
    above = theta[lift >= level]
    return float(above[-1] - above[0]) if above.size else 0.0


def solve_candidate(p):
    """Choose the main half-angle so that the period at the reference lift matches the target."""
    lo, hi = math.radians(20), math.radians(85)
    def period(half):
        th, f, *_ = build_candidate(p, half, 8001)
        return duration_at(th, f[0], p["reference_lift"])
    reach = [period(lo), period(hi)]
    if not reach[0] < p["target_duration"] < reach[1]:
        raise SystemExit("target_duration_cam_deg %.1f is outside what this construction can reach at the reference lift (%.1f to %.1f)"
                         % tuple(math.degrees(x) for x in (p["target_duration"], reach[0], reach[1])))
    for _ in range(40):
        mid = (lo + hi) / 2
        th, f, *_ = build_candidate(p, mid, 8001)
        if duration_at(th, f[0], p["reference_lift"]) < p["target_duration"]:
            lo = mid
        else:
            hi = mid
    out = build_candidate(p, (lo + hi) / 2)
    got = duration_at(out[0], out[1][0], p["reference_lift"])
    if abs(got - p["target_duration"]) > math.radians(0.05):
        raise SystemExit("the candidate's period at the reference lift is %.2f, not the %.2f asked for" % (math.degrees(got), math.degrees(p["target_duration"])))
    return out, (lo + hi) / 2


# -------------------------------------------------------------------- reporting
def limits(theta, f, rb):
    offset = np.abs(f[1]).max()                    # contact point's travel across the bucket, mm
    rho = rb + f[0] + f[2]                         # lobe's radius of curvature, mm
    return offset, rho.min()


def hertz_line(force, radius_mm, width_mm, e_star=115e9):
    return math.sqrt(force / (width_mm / 1000) * e_star / (math.pi * radius_mm / 1000)) / 1e6


def main():
    v, raw = load_inputs()
    deg = math.pi / 180
    p = dict(lift=v["lift"], ramp_blend=v["ramp_blend_deg"] * deg, ramp_hold=v["ramp_hold_deg"] * deg,
             ramp_velocity=v["ramp_velocity_mm_per_deg"] / deg, rise_share=v["rise_share"], hold_share=v["hold_share"],
             fall_share=v["fall_share"], reference_lift=v["reference_lift"], target_duration=v["target_duration_cam_deg"] * deg)
    (th_c, f_c, Ap, An), main_half = solve_candidate(p)
    th_a = np.linspace(th_c[0], th_c[-1], 40001)
    f_a, half_a, gamma_a = three_arc(th_a, v["base_radius"], v["flank_radius"], v["nose_radius"], v["lift"])

    rows = []
    for name, th, f in (("Three-arc lobe (model)", th_a, f_a), ("Candidate", th_c, f_c)):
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
    L.append("| | Three-arc lobe (model) | Candidate |\n|---|---|---|")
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
    L.append(f"Moving mass {m * 1000:.0f} g and spring margin {v['spring_margin']:.2f} are assumed. "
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
    L.append("\nThe spring's own force adds to that on the opening flank. A spring is not chosen here, so the flank's contact stress is not worked out.\n")
    L.append("## Candidate's construction\n")
    L.append(f"A constant-velocity ramp of {v['ramp_velocity_mm_per_deg']:g} mm/deg, blended in over {v['ramp_blend_deg']:g}° and held for {v['ramp_hold_deg']:g}°, "
             f"then one positive acceleration pulse and a constant deceleration over the nose. "
             f"The pulse rises over {v['rise_share']:.0%} of the main half-period, holds for {v['hold_share']:.0%} and falls over {v['fall_share']:.0%}. "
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
        ax.plot(a["th"] / deg, ya, color=blue, lw=2, label="Three-arc lobe in the model")
        ax.plot(c["th"] / deg, c["f"][k] * sc, color=orange, lw=2, label="Candidate with ramps")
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
