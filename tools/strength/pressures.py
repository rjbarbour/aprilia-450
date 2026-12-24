#!/usr/bin/env python3
"""Cylinder pressures of the custom engine on the two full-throttle torque curves of tools/loadcases, for the strength scripts.

    python3 tools/strength/pressures.py OUT.npz [speeds, rpm]

Writes one 720-degree history in Pa for each speed (5,000 to 9,000 rpm unless given): `42Nm_<rpm>` and `upper_<rpm>`.
Every figure is calculated and uncalibrated.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "loadcases"))
import loadcases as lc  # noqa: E402

if __name__ == "__main__":
    speeds = [int(v) for v in sys.argv[2:]] or range(5000, 9001, 1000)
    build, upper, out = lc.engine_builds()[0]["Custom"], lc.upper_torque()["Custom"], {}
    for rpm in speeds:
        for name, (r, _) in (("42Nm", lc.capped(build, rpm)), ("upper", lc.reaching(build, rpm, upper(rpm)))):
            out[f"{name}_{rpm}"] = lc.history(r)
            print(f"{name} {rpm:,} rpm: {r['torque']:.1f} N m, peak {r['pmax']/1e6:.1f} MPa", flush=True)
    np.savez(sys.argv[1], **out)
