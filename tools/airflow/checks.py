"""Checks of the pipe model: against exact answers, and against a published engine that it was not adjusted to."""
import json
import math
from pathlib import Path

import numpy as np

import airflow as af
import wave

HERE = Path(__file__).resolve().parent
KTM = json.loads((HERE / "ktm510.json").read_text())


def _still(net, t):
    """March pipes with no engine to time t and return their state."""
    s = net.start.copy(); d = np.zeros(2)
    wave.march(1.0, s, net.first, *net.geom, *net.gas, net.ends, net.loss, net.vol_size, net.vol_start.copy(), net.vol_gas, np.zeros((5, 0)), np.zeros(0),
               np.array([0.0, 1.0]), d, d, d, d, 1.0, (1.0,) * 5, (1.0,) * 3, (1.0,) * 4, net.tables[:4], net.air, 1, 1e-3, 0.8, 0, t)
    return s


def numerical():
    tab = af.tables(af.SHARED["equivalence_ratio"]); out = []
    pipe = dict(segments=[[1000, 50, 50]], ends=["wall", "wall"], gas="burned", gamma=1.4, wall=300, rough=1e-9, heat=0.0, start_temperature=300)
    spec = dict(pressure=1e5, temperature=300, pipes=dict(a=pipe))
    # 1. Sod's shock tube, exact answer from Toro
    n = wave.Network(spec, tab, 5.0); N = len(n.start[0]); left = np.arange(N) < N // 2
    n.start[0] = np.where(left, 1, 0.125); n.start[2] = np.where(left, 1e5, 1e4)
    s = _still(n, 6e-4); p, u = s[2][int(N * 0.6)], s[1][int(N * 0.6)]
    out.append(("Shock tube (Sod), pressure and speed behind the shock", f"{p / 1000:.2f} kPa and {u:.1f} m/s against 30.31 kPa and 293.3 m/s exactly", abs(p / 30313 - 1) < 0.005 and abs(u / 293.3 - 1) < 0.005))
    # 2. A pipe closed at one end rings at a quarter wavelength
    pipe["ends"] = ["wall", "air"]; n = wave.Network(spec, tab, 8.0); n.start[2] *= 1.02; n.start[0] *= 1.02 ** (1 / 1.4)
    t = np.arange(1, 210) * 1e-4; y = np.array([_still(n, x)[2][0] - 1e5 for x in t]); i = np.where(np.diff(np.sign(y)))[0]
    cross = t[i] - y[i] * 1e-4 / (y[i + 1] - y[i]); gap = np.diff(cross).mean() * 1000; exact = 2000 / math.sqrt(1.4 * 288 * 300)
    out.append(("One metre pipe closed at one end, time between pressure reversals", f"{gap:.2f} ms against {exact:.2f} ms", abs(gap / exact - 1) < 0.02))
    # 3. Energy and cell size on the custom engine
    q = {k: sum(v["range"]) / 2 for k, v in af.SPEC["sampled"].items()}
    a, b = af.run("custom", q, 7000), af.run("custom", q, 7000, cell=6)
    e = max(abs(c["energy"]) for r in (a, b) for c in r["cylinders"])
    out.append(("Energy account of each cylinder, 7,000 rpm", f"closes to {100 * e:.2f}% of the fuel energy", e < 0.005))
    out.append(("Pipe cells halved from 12 to 6 mm, 7,000 rpm", f"torque {a['torque']:.1f} and {b['torque']:.1f} N m", abs(a["torque"] / b["torque"] - 1) < 0.02))
    return out


def ktm(friction="thesis", inlet=None):
    """Torque at the measured speeds, with nothing adjusted."""
    k = KTM; deg = np.arange(0, 720.1, 0.25); b, s, l = k["bore"] / 1e3, k["stroke"] / 1e3, k["rod"] / 1e3
    A = math.pi / 4 * b * b; q = np.radians(deg); r = s / 2; vd = A * s
    x = r + l - r * np.cos(q) - np.sqrt(l * l - (r * np.sin(q)) ** 2)
    lift = lambda key: np.interp(deg, *np.array(k[key]).T, left=0, right=0)
    eng = dict(deg=deg, vol=vd / (k["compression_ratio"] - 1) + A * x, ain=af.areas(lift("inlet_lift"), k["inlet_valve"], "inlet", 1.0),
               aex=af.areas(lift("exhaust_lift"), k["exhaust_valve"], "exhaust", 1.0), stroke=s, geo=(b, 0, 1.15 * A, 1.05 * A, vd))
    N = k["not_published"]; pa, ta = k["ambient"]; gi, ge = af.FIXED["gamma"]; d0, d1, d2 = k["restrictor"]; l0, l1 = N["restrictor_lengths_mm"]
    fresh = dict(gas="fresh", gamma=gi, start_temperature=ta); hot = dict(gas="burned", gamma=ge, start_temperature=900, wall=af.FIXED["exhaust_wall"], heat=af.FIXED["exhaust_heat"])
    net = wave.Network(dict(pressure=pa, temperature=ta, pipes=dict(
        restrictor=dict(fresh, segments=[[l0, d0, d1], [l1, d1, d2]], ends=["air", "volume:box"], wall=ta),
        inlet=dict(fresh, segments=[[inlet or k["inlet_runner"][0], k["inlet_runner"][1], k["inlet_runner"][1]]], ends=["volume:box", "inlet:0"], wall=325),
        exhaust=dict(hot, segments=[[k["exhaust_pipe"][0], k["exhaust_pipe"][1], k["exhaust_pipe"][1]]], ends=["exhaust:0", "volume:can"]),
        tail=dict(hot, segments=[[N["chamber_outlet_length_mm"], N["chamber_outlet_mm"], N["chamber_outlet_mm"]]], ends=["volume:can", "air"])),
        volumes=dict(box=dict(litres=k["plenum_litres"], gas="fresh", gamma=gi, start_temperature=ta), can=dict(litres=N["expansion_chamber_litres"], gas="burned", gamma=ge, start_temperature=800))),
        af.tables(round(14.6 / k["air_fuel_ratio"], 3)), af.FIXED["cell"])
    shared = dict(af.SHARED, friction=k["friction_wave"] if friction == "thesis" else af.SHARED["friction"])
    m = np.array(k["measured_torque"], float); rpm = np.arange(5500, 7201, 100.0)
    got = np.array([wave.run(net, n, eng, shared, [0.0], k["burn_10_90_deg"] / 0.445, k["burn_centre"])["torque"] for n in rpm[::1]])
    want = np.interp(rpm, *m.T)
    return dict(rpm=rpm, model=got, measured=want, mean_error=got.mean() / want.mean() - 1, rms=math.sqrt(np.mean((got / want - 1) ** 2)), worst=np.abs(got / want - 1).max())
