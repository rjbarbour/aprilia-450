"""Gas space of the custom head's ports, as closed surfaces for the CFD mesher.

The shapes are rebuilt from the figures in the model source and from model/generators/ports.json, as distance fields on a grid,
because the solver needs the gas space and the model holds the metal. Three things differ from the model:
  - the seat ring of model/source/valve_seat.part.txt is a plain 45 degree cone here, within 0.1 mm of the ring drawn
  - the wall between the two branches ends in the edge the shapes give, without the 1.5 mm rounded nose
  - the cylinder is a plain bore 1.75 diameters long, as on a flow bench
Lengths are millimetres in the head's own frame: gasket face at z = 0, bore axis on z.
"""
import json
import math
import os
import re
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "model/source"


USED = {}          # every figure read from the model source, for inputs()


def param(part, name):
    USED[f"{part}.{name}"] = float(re.search(rf"^\s*(?:param|let) {name}(?:: \w+)? = (-?[\d.]+)", (SOURCE / f"{part}.part.txt").read_text(), re.M).group(1))
    return USED[f"{part}.{name}"]


unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
ANGLE = math.radians(param("head", "valve_angle"))
SU, CU = math.sin(ANGLE), math.cos(ANGLE)
SEAT_Z = param("head", "seat_z")
BORE = param("head", "bore")
SHARED = json.loads((ROOT / "model/shared.json").read_text())["dimensions"]
STEM = SHARED["stem_d"]["value"] / 2
PORTS = json.loads((ROOT / "model/generators/ports.json").read_text())
SIDE = {"inlet": dict(x=param("head", "in_x"), y=param("head", "in_y"), axis=np.array([0, -SU, CU]), head=param("head", "in_valve"), pocket=param("head", "in_seat_d"), face_d=param("head", "inlet_d"), pair=11.0, grow=-0.3),
        "exhaust": dict(x=param("head", "ex_x"), y=param("head", "ex_y"), axis=np.array([0, SU, CU]), head=param("head", "ex_valve"), pocket=param("head", "ex_seat_d"), face_d=param("head", "exhaust_d"), pair=9.5, grow=0.3)}


def polyline(P, line):
    """Distance from each point to a polyline."""
    best = np.full(len(P), 1e9)
    for a, b in zip(line[:-1], line[1:]):
        d = b - a
        t = np.clip((P - a) @ d / (d @ d), 0, 1)
        best = np.minimum(best, np.linalg.norm(P - a - t[:, None] * d, axis=1))
    return best


def cylinder(P, a, b, ra, rb=None):
    """Cylinder or cone between a and b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = unit(b - a); L = np.linalg.norm(b - a); t = (P - a) @ n
    r = np.linalg.norm(P - a - t[:, None] * n, axis=1)
    rad = ra + ((rb if rb is not None else ra) - ra) * np.clip(t / L, 0, 1)
    return np.maximum(r - rad, np.maximum(-t, t - L))


def valve(P, seat, axis, head, lift):
    """The poppet valve in model/source/valve.part.txt, opened by lift."""
    t = (P - seat) @ axis + lift
    r = np.linalg.norm(P - seat - ((P - seat) @ axis)[:, None] * axis, axis=1)
    R = head / 2
    prof = np.array([[0.6, R], [2.2, R - 1.6], [3.4, (R - 1.6 + head / 4) / 2 + 0.55], [5.5, head / 4], [8.0, 4.9], [11, 3.6], [15, 2.8], [20, STEM], [400, STEM]])
    rad = np.interp(t, prof[:, 0], prof[:, 1])
    rad = np.where(t < 0.6, R - 0.6 + np.clip(t, 0, 0.6), rad)
    slope = np.interp(t, prof[:-1, 0], -np.diff(prof[:, 1]) / np.diff(prof[:, 0]))
    return np.maximum((r - rad) / np.sqrt(1 + slope ** 2), -t)


def rounded_rect(q, w, h, c):
    d = np.abs(q) - np.array([w / 2 - c, h / 2 - c])
    return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - c


def gas(P, side, lift, inlet=None, relief=0.0):
    """Signed distance (negative inside the gas) for one port with its valves open by lift, and the cylinder.

    relief: angle in degrees at which the pocket in the chamber roof opens out from each valve seat; 0 is the straight pocket drawn.
    inlet: None for the port alone, with a straight pipe of the face bore on it, or a dict describing the throttle body joint."""
    S, J = SIDE[side], PORTS[side]
    d = J["d"]; fields = []
    z = P[:, 2]
    fields.append(np.maximum(np.hypot(P[:, 0], P[:, 1]) - BORE / 2, np.maximum(z, -1.75 * BORE - z)))
    w, h = param("head", "squish_w"), param("head", "roof_h")
    s = np.clip(z / h, 0, 1)
    low = np.hypot(P[:, 0], P[:, 1]) - (BORE / 2 - w)
    fields.append(np.maximum((1 - s) * low + s * rounded_rect(P[:, :2], 50, 16, 7), np.maximum(z - h, -z - 1)))
    solids = []
    for other, T in SIDE.items():
        for sx in (1, -1):
            seat = np.array([sx * T["x"], T["y"], SEAT_Z]); ax = T["axis"]
            fields.append(cylinder(P, seat - 9 * ax, seat + 0.5 * ax, T["pocket"] / 2))
            if other == side and relief:
                fields.append(np.maximum(cylinder(P, seat + 0.25 * ax, seat - 12 * ax, T["pocket"] / 2, T["pocket"] / 2 + 12 * math.tan(math.radians(relief))),
                                         np.hypot(P[:, 0], P[:, 1]) - BORE / 2))
            if other == side:
                fields.append(cylinder(P, seat + 0.2 * ax, seat + (T["head"] / 2 + 0.6 - PORTS[side]["d"] / 2) * ax, T["head"] / 2 + 0.35, PORTS[side]["d"] / 2))
            solids.append(valve(P, seat, ax, T["head"], lift if other == side else 0.0))
    for k, sx in (("a", 1), ("b", -1)):
        line = np.array(J[k])[::8]          # 241 points, so the last is kept
        seat = np.array([sx * S["x"], S["y"], SEAT_Z])
        line = np.vstack([seat + 0.8 * S["axis"], line])
        t0 = unit(line[-1] - line[-2])
        fields.append(np.maximum(polyline(P, line) - d / 2, np.maximum(-((P - line[0]) @ S["axis"]), (P - line[-1]) @ t0 - 0.8)))
    F = np.array(J["fork"]); m, n = unit(F[1] - F[0]), unit(F[-1] - F[-2])
    p, q = unit(np.cross(m, [0, 0, 1])), unit(np.cross(n, [0, 0, 1]))
    p, q = p * np.sign(p[0]), q * np.sign(q[0])
    F = np.vstack([F[0] - 0.8 * m, F]); best = np.full(len(P), 1e9); at = np.zeros(len(P)); cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(F, axis=0), axis=1))]
    C = np.zeros_like(P)
    for i in range(len(F) - 1):
        e = F[i + 1] - F[i]; t = np.clip((P - F[i]) @ e / (e @ e), 0, 1); c = F[i] + t[:, None] * e; g = np.linalg.norm(P - c, axis=1)
        hit = g < best; best[hit] = g[hit]; at[hit] = (cum[i] + t[hit] * (cum[i + 1] - cum[i])) / cum[-1]; C[hit] = c[hit]
    way = np.array([unit((1 - s) * p + s * q) for s in np.linspace(0, 1, 21)])[np.round(at * 20).astype(int)]
    along = ((P - C) * way).sum(1); across = np.sqrt(np.maximum(best ** 2 - along ** 2, 0))
    pair = np.hypot(np.abs(along) - S["pair"], across) - (d + S["grow"]) / 2
    fork = (1 - at) * pair + at * (best - S["face_d"] / 2)
    fields.append(np.maximum(fork, np.maximum(-((P - F[0]) @ m), (P - F[-1]) @ n)))
    b0, face = np.array(J["bore"][0]), np.array(J["face"])
    fields.append(cylinder(P, b0 - 0.3 * n, face, S["face_d"] / 2))
    if inlet is None:
        fields.append(cylinder(P, face - 1 * n, face + 45 * n, S["face_d"] / 2))
        end = face + 45 * n
    else:
        gap, bore, joint = inlet.get("gap", param("inlet_spacer", "gap")), param("inlet_spacer", "throttle_bore"), inlet["joint"]
        g0, g1 = face, face + gap * n
        if joint == "taper":
            fields.append(cylinder(P, g0 - 0.2 * n, g1 + 0.2 * n, S["face_d"] / 2, bore / 2))
        elif joint == "open":            # an unfilled gap, closed only at 48 mm, the outside of the rubber ring drawn before D-28
            fields.append(cylinder(P, g0 - 0.01 * n, g1 + 0.01 * n, 24.0))
        end = g1 + 86 * n                # the 66 mm body and 20 mm of trumpet
        fields.append(cylinder(P, g1 - 0.2 * n, end, bore / 2))
        if inlet.get("butterfly", True):
            c = g1 + (38 - 4) * n
            solids.append(cylinder(P, c - 40 * q, c + 40 * q, 4.0))
            up = np.cross(n, q); a = math.radians(5); b = math.cos(a) * n + math.sin(a) * up; k = np.cross(b, q)
            solids.append(np.maximum(np.linalg.norm(P - c - ((P - c) @ k)[:, None] * k, axis=1) - (bore / 2 - 0.2), np.abs((P - c) @ k) - 0.8))
    out = np.min(fields, axis=0)
    for s in solids:
        out = np.maximum(out, -s)
    return out, end, n


def inputs():
    """What the shapes are made from: every figure read from the model, and the centre lines of the ports, at 13 points along each."""
    for side in SIDE:
        for body in (None, {"joint": "taper"}):
            gas(np.zeros((1, 3)), side, 1.0, body)       # reads the figures that only the shapes themselves ask for
    lines = {side: {name: [[round(x, 3) for x in p] for p in port[name][:: (len(port[name]) - 1) // 12]] for name in ("a", "b", "fork")} | {"bore": port["bore"], "face": port["face"], "d": port["d"]}
             for side, port in PORTS.items()}
    return json.loads(json.dumps({"model": dict(sorted(USED.items())) | {"shared.stem_d": SHARED["stem_d"]["value"]}, "ports": lines}))


def _slice(xi, y, zz, side, lift, inlet, relief):
    Y, Z = np.meshgrid(y, zz, indexing="ij")
    f, end, n = gas(np.stack([np.full(Y.size, xi), Y.ravel(), Z.ravel()], 1), side, lift, inlet, relief)
    return f.reshape(Y.shape).astype("f4"), end, n


def surface(side, lift, step, inlet=None, relief=0.0):
    """Triangles of the gas space, each marked wall, port end or cylinder end."""
    from skimage.measure import marching_cubes
    _, end, n = gas(np.zeros((1, 3)), side, lift, inlet)
    reach = 22 * np.sqrt(1 - n ** 2)                       # half-size of the pipe's end, square to n, with a margin
    lo = np.minimum([-BORE / 2, -BORE / 2, -1.75 * BORE], end - reach) - 2
    hi = np.maximum([BORE / 2, BORE / 2, 12], end + reach) + 2
    if side == "inlet": lo[0] = -3                         # the inlet is cut on its plane of symmetry, x = 0
    x, y, zz = (np.arange(a, b, step) for a, b in zip(lo, hi))
    with Pool(4) as pool:
        slices = pool.starmap(_slice, [(xi, y, zz, side, lift, inlet, relief) for xi in x], chunksize=4)
    field = np.stack([f for f, *_ in slices])
    if min(field[-1].min(), field[:, 0].min(), field[:, -1].min(), field[:, :, 0].min(), field[:, :, -1].min()) < 0:
        raise SystemExit("the gas space reaches the edge of the grid, so its surface would have a hole")
    v, t, *_ = marching_cubes(field, 0.0, spacing=(step,) * 3)
    v += [x[0], y[0], zz[0]]
    tri = v[t]; c = tri.mean(1)
    mark = np.zeros(len(t), int)
    mark[np.abs((c - end) @ n) < 0.3 * step] = 1
    mark[np.abs(c[:, 2] + 1.75 * BORE) < 0.3 * step] = 2
    return tri, mark, end, n


def write_stl(path, tri, name):
    with open(path, "w") as f:
        f.write(f"solid {name}\n")
        for a in tri:
            f.write("facet normal 0 0 0\nouter loop\n" + "".join("vertex %.5f %.5f %.5f\n" % tuple(p) for p in a) + "endloop\nendfacet\n")
        f.write(f"endsolid {name}\n")
