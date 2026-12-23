#!/usr/bin/env python3
"""A proposed inlet lobe whose deceleration eases sooner, set against the present one.

Run from the repository root:
    python3 tools/cam/inlet_proposal.py
It reads proposal.json and the inputs cam_lift.py reads, and writes
inlet-proposal.md and proposed-lift.csv. Nothing else reads those two files:
the model and the cylinder model still use candidate-lift.csv.
"""
import json
import math

import numpy as np

from cam_lift import HERE, load_inputs
from camshaft_profile_designer import CamError, Side, duration_at, solve
from camshaft_profile_designer.loads import cam_speed, hertz_line, holding_force

DEG = math.pi / 180


def curve(v, shares):
    ramp = (v["ramp_blend_deg"] * DEG, v["ramp_hold_deg"] * DEG, v["ramp_velocity_mm_per_deg"] / DEG)
    try:
        return solve(v["lift"], v["reference_lift"], v["target_duration_cam_deg"] * DEG, Side(*ramp, *shares))
    except CamError as e:
        raise SystemExit(str(e))


def figures(c, v):
    f, rho = c.f, v["base_radius"] + c.f[0] + c.f[2]
    w = cam_speed(v["speed_model_ceiling_rpm"] / 2)
    force = holding_force(v["moving_mass_kg"], c.nose, w, v["spring_margin"])
    top = int(np.argmax(f[0]))
    return {"Least radius of curvature, mm": (rho.min(), 2),
            "Radius at the nose, mm": (rho[top], 2),
            "Contact point's travel from the bucket centre, mm (bucket radius %.2f)" % (v["bucket_diameter"] / 2): (np.abs(f[1]).max(), 2),
            "Peak opening acceleration, µm/deg²": (f[2].max() * DEG ** 2 * 1000, 2),
            "Peak deceleration, µm/deg²": (c.nose * DEG ** 2 * 1000, 2),
            "Peak jerk, µm/deg³": (np.abs(f[3]).max() * DEG ** 3 * 1000, 2),
            "Spring force at the nose at %s rpm, N" % format(int(v["speed_model_ceiling_rpm"]), ","): (force, 0),
            "Nose contact stress at idle with that spring, MPa": (hertz_line(force, rho[top], v["lobe_width"]), 0),
            "Open period at 4 mm lift, cam degrees": (duration_at(c.theta, f[0], 4.0) / DEG, 1),
            "Area under the lift curve, mm × cam degrees": (float(np.sum((f[0][1:] + f[0][:-1]) * np.diff(c.theta)) / 2 / DEG), 0)}


def main():
    v, _ = load_inputs()
    p = {k: e["value"] for k, e in json.loads((HERE / "proposal.json").read_text()).items() if not k.startswith("_")}
    now = curve(v, (v["rise_share"], v["hold_share"], v["fall_share"]))
    new = curve(v, (p["rise_share"], p["hold_share"], p["fall_share"], p["nose_build_share"]))
    if (v["base_radius"] + new.f[0] + new.f[2]).min() <= 0:
        raise SystemExit("a flat bucket cannot follow the proposed lobe")
    a, b = figures(now, v), figures(new, v)
    L = ["# Proposed inlet lobe", "",
         "Written by `tools/cam/inlet_proposal.py`; do not edit by hand. **This is a proposal. The model, `candidate-lift.csv` and the cylinder model still use the present lobe.**", "",
         "The proposal keeps the present lobe's lift (%g mm), base circle (%g mm), open period (%g cam degrees at %g mm lift) and ramps. "
         "Only the shape between the ramp and the nose changes: the deceleration builds up over a longer angle, so that it is lower where the lift is lower. "
         "The shares are in `proposal.json`." % (v["lift"], v["base_radius"], v["target_duration_cam_deg"], v["reference_lift"]), "",
         "Every figure is calculated. The inputs' evidence status is in `inputs.json` and `proposal.json`; the moving mass and spring margin are assumed. The valve gear is taken as rigid. Nothing has been built or tested.", "",
         "| | Present lobe | Proposal | Change |", "|---|---|---|---|"]
    for name, (x, places) in a.items():
        y = b[name][0]
        L.append("| %s | %s | %s | %+.0f%% |" % (name, format(x, ",.%df" % places), format(y, ",.%df" % places), 100 * (y / x - 1)))
    L += ["", "The greatest difference in lift is %.2f mm." % np.abs(np.interp(now.theta, new.theta, new.f[0], left=0, right=0) - now.f[0]).max(), "",
          "Contact stress along the lobe, and the spring each lobe needs, are in `tools/valvetrain/results.md`. "
          "The spring force above uses the assumed moving mass; that file weighs the drawn parts, which are heavier. "
          "The effect on breathing is recorded on issue #98."]
    (HERE / "inlet-proposal.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    grid = np.arange(math.ceil(new.theta[0] / DEG / 0.5), math.floor(new.theta[-1] / DEG / 0.5) + 1) * 0.5
    np.savetxt(HERE / "proposed-lift.csv", np.c_[grid, np.interp(grid * DEG, new.theta, new.f[0])], fmt=["%.1f", "%.5f"],
               delimiter=",", header="cam_angle_deg_from_nose,lift_mm", comments="")
    print((HERE / "inlet-proposal.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
