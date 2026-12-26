#!/usr/bin/env python3
"""Mean gas temperature and film on the combustion chamber, at 9,000 rpm full throttle, at a steady 70 mph, and at the upper torque
estimate of three speeds.

    python3 tools/strength/head/gas.py            writes gas.json beside this script

Woschni's formula gives the film's shape over the cycle, from the pressures of tools/loadcases and tools/duty. It is then
scaled so that the heat to the walls equals the cylinder model's own. The surfaces and wall temperatures used for that
scaling are assumed. Every figure is calculated and uncalibrated.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "loadcases"))
import loadcases as lc  # noqa: E402

CRUISE_RPM, CRUISE_KW = 6994, 14.              # steady 70 mph in the sport tuning, tools/duty/results.md, rounded up
CROWN, ROOF, LINER = 520., 480., 400.          # wall temperatures, K: assumed
ROOF_AREA = 1.15                               # chamber roof over bore area: assumed
BURN_ANGLE = 130                               # degrees each side of firing with the valves shut


def film(r, rpm, bore, stroke, rod, compression):
    p, t = np.array(r["p"])[:2880], np.array(r["T"])[:2880]
    degrees = np.arange(2880)/4
    turn, throw, piston = np.radians(degrees), stroke/2, np.pi/4*bore**2
    down = throw*(1-np.cos(turn)) + rod - np.sqrt(rod**2 - (throw*np.sin(turn))**2)
    swept = piston*stroke
    volume = swept/(compression-1) + piston*down
    speed = 2*stroke*rpm/60
    shut = (degrees < BURN_ANGLE) | (degrees > 720-BURN_ANGLE)
    start = int((720-BURN_ANGLE)*4)
    motored = p[start]*(volume[start]/volume)**1.32
    gas = np.where(shut, 2.28, 6.18)*speed + np.where(shut, .00324*swept*t[start]/(p[start]*volume[start])*np.maximum(p-motored, 0), 0)
    h = 3.26*bore**-.2*(p/1000)**.8*t**-.55*gas**.8
    lost = (h*(piston*ROOF_AREA*(t-ROOF) + piston*(t-CROWN) + 4*volume/bore*(t-LINER))).mean()
    scale = r["heat"]*rpm/120/lost
    return dict(rpm=rpm, film_W_m2K=round(h.mean()*scale), gas_K=round((h*t).mean()/h.mean()), peak_MPa=round(p.max()/1e6, 2), engine_kW=round(r["power"]/1e3, 1), scale=round(scale, 2))


if __name__ == "__main__":
    build = lc.engine_builds()[0]["Custom"]
    _, size = lc.custom_train()
    sizes = [size[k]/1e3 for k in ("bore", "stroke", "rod")] + [build.e.g["compression_ratio"]]
    low, high = .03, 1.
    for _ in range(16):
        throttle = (low+high)/2
        cruise = build.e.cycle(CRUISE_RPM, throttle, build.burn, build.centre, build.tables)
        low, high = (throttle, high) if cruise["power"]/1e3 < CRUISE_KW else (low, throttle)
    out = {"full": film(lc.capped(build, 9000)[0], 9000, *sizes), "cruise": film(cruise, CRUISE_RPM, *sizes)}
    upper = lc.upper_torque()["Custom"]        # the same torque as the pressures that tools/strength/piston uses
    out |= {f"upper_{rpm}": film(lc.reaching(build, rpm, upper(rpm))[0], rpm, *sizes) for rpm in (5000, 7000, 9000)}
    (HERE/"gas.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
