#!/usr/bin/env python3
"""Natural frequencies on the frame's mounts, and what the engine's own forces do at each speed. Writes results.md.

    python3 tools/resonance/report.py          from the committed engine-modes.npz; about a minute
    python3 tools/resonance/report.py WORK     also works the stress out again, from the folder engine.py filled

The forces come from tools/cranktrain with the pressures of tools/cylinder: full throttle, raised inlet, average cycle.
"""
import csv
import json
import math
import pathlib
import sys

import numpy as np
import scipy.linalg as la

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools/cranktrain")]
import bearing_loads as bl  # noqa: E402

INPUTS = {k: v.get("value", v) for k, v in json.loads((HERE / "inputs.json").read_text()).items() if k != "_note"}
HALF_ORDERS = 60        # forces are kept up to the 30th multiple of crank speed
MOMENTS = 240           # moments in a cycle at which forces and stresses are read: four for the quickest force kept
LUGS = [m + s for m in ("top", "rear", "pivot") for s in "LR"]


class Forces:
    """The engine's own forces through one cycle, at the points where they act."""

    def __init__(self):
        spec = json.loads((bl.HERE / "inputs.json").read_text())
        self.g = {k: bl.value(v, k) for k, v in spec["geometry"].items()}
        self.train = bl.Train(self.g, {k: bl.value(v, k) for k, v in spec["masses"].items()})
        data, p = np.load(ROOT / "tools/cylinder/pressure-histories.npz"), spec["pressures"]
        middle, centre, full = str(bl.value(p["burn_family"], "")[1]), str(bl.value(p["burn_centre"], "")), str(max(bl.value(p["throttle_openings"], "")))
        keys = [k.split("|") for k in data.files if k.startswith("custom|")]
        self.p = {int(k[1]): data["|".join(k)][:720].astype(float) for k in keys if k[2:3] + k[4:6] == [full, middle, centre] and k[3] != "1.000"}

    def pressure(self, rpm):
        r = sorted(self.p)
        i = min(max(int(np.searchsorted(r, rpm)) - 1, 0), len(r) - 2)
        w = min(max((rpm - r[i]) / (r[i + 1] - r[i]), 0), 1)
        return (1 - w) * self.p[r[i]] + w * self.p[r[i + 1]]

    def __call__(self, rpm):
        a = self.train.loads(self.pressure(rpm), rpm)

        def across(z):
            return np.stack([0 * z.real, z.real, z.imag])

        out = {"mainL": across(a["main"][0]), "mainR": across(a["main"][1])}
        for c, n, push, gas in zip(self.train.cyl, "fr", a["thrust"], a["gas"]):
            # the thrust acts at the gudgeon pin's height; the bore and the mains share it so that its turning moment is kept
            up = c["travel"] * 1e3 / INPUTS["thrust_height"]
            left = 0.5 + c["side"] * self.g["rod_offset"] / (2 * self.g["main_offset"])
            out["bore" + n], out["roof" + n] = across(push * up), across(gas)
            out["mainL"] = out["mainL"] + across(push * (1 - up)) * left
            out["mainR"] = out["mainR"] + across(push * (1 - up)) * (1 - left)
        whole = sum(out.values())
        assert np.abs(whole[1] + 1j * whole[2] - a["shake"]).max() < 1e-6, "the forces do not add up to the shaking force"
        return out


class Mounted:
    """The engine on six springs, one at each frame lug."""

    def __init__(self, small, stiffness, sideways=1.0):
        self.small, self.k = small, stiffness
        self.lugs = np.vstack([self.at(n) for n in LUGS])
        spring = self.lugs.T * np.tile([stiffness * sideways, stiffness, stiffness], 6)
        w, self.shapes = la.eigh(small["stiff"] + spring @ self.lugs, small["mass"])
        self.w = np.sqrt(np.maximum(w, 0))
        self.f = self.w / 2 / math.pi

    def at(self, name):
        i = 3 * list(self.small["names"]).index(name)
        return self.small["points"][i:i + 3]

    def answer(self, forces, rpm, damping, slowly=False):
        """How much of each shape the forces bring out, for each half order. slowly: as if the same forces came so slowly that nothing vibrates."""
        push = sum(self.at(n).T @ np.fft.rfft(v, axis=1)[:, 1:HALF_ORDERS + 1] / 360 for n, v in forces.items())
        turn = np.arange(1, HALF_ORDERS + 1)[None] * rpm / 120 * 2 * math.pi
        w = self.w[:, None]
        down = w ** 2 - turn ** 2 + 2j * damping * w * turn
        if slowly:
            down = w ** 2 + 0j * turn
        return self.shapes @ (self.shapes.T @ push / down)

    def lug_forces(self, forces, rpm, damping):
        """The repeated force on each lug: across, fore and aft, up, and the last two together. In kN.

        Each is half the largest change between any two moments, so the last one keeps the timing of its two parts."""
        turn = np.exp(1j * np.outer(np.arange(1, HALF_ORDERS + 1), np.linspace(0, 2 * math.pi, MOMENTS, False)))
        f = self.k * (self.lugs @ self.answer(forces, rpm, damping) @ turn).real.reshape(6, 3, -1) / 1e3
        return np.column_stack([np.ptp(f, axis=2) / 2, half_change(f[:, 1:])])


def half_change(y):
    """Half the largest distance between any two moments of y[item, part, moment]."""
    dot, size = np.einsum("eam,ean->emn", y, y), (y ** 2).sum(1)
    return np.sqrt(np.maximum(size[:, :, None] + size[:, None] - 2 * dot, 0).max((1, 2))) / 2


def five(s):
    """Turn six stresses (three direct, three shear) into five numbers whose length is the von Mises stress."""
    a, b, c = s[:, 0], s[:, 1], s[:, 2]
    return np.stack([(a - b) * math.sqrt(0.75), (a + b) / 2 - c, *(math.sqrt(3) * s[:, i] for i in (3, 4, 5))], 1)


def half_range(y, volume, leave=50):
    """Half the largest von Mises stress of the change between any two moments, y[element, 5, moment], where signs and
    timing count. Returns the level that all but the last `leave` mm3 stay below, and the element that sits there."""
    def far(e, m):
        return np.linalg.norm(y - y[e, :, m][:, :, None], axis=1)

    every, m, low = np.arange(len(y)), np.zeros(len(y), int), np.zeros(len(y))
    for _ in range(3):                                      # a quick lower limit: step to the farthest moment, three times
        d = far(every, m)
        m, low = d.argmax(1), np.maximum(low, d.max(1) / 2)
    order = np.argsort(low)
    level = low[order[np.searchsorted(np.cumsum(volume[order]), volume.sum() - leave)]]
    high = np.linalg.norm(y - y.mean(2)[:, :, None], axis=1).max(1)      # an upper limit
    pick = np.flatnonzero(high >= level)                    # only these can sit at or above the level, so try every pair on them
    for i in range(0, len(pick), 500):
        low[pick[i:i + 500]] = half_change(y[pick[i:i + 500]].astype(float))
    order = np.argsort(low)
    at = order[np.searchsorted(np.cumsum(volume[order]), volume.sum() - leave)]
    return low[at], at


def stresses(work, small, forces, picks):
    """Repeated stress in each part: half the largest change of stress between any two moments of the cycle, as a von Mises stress."""
    import fem
    fem.same_inputs(work)
    z = np.load(work / "engine-modes-full.npz")
    x, parts, rows = z["x"], list(z["parts"]), []
    materials = json.loads((HERE / "inputs.json").read_text())["materials"]
    corner = fem.shp(0.25, 0.25, 0.25)
    turn = np.exp(1j * np.outer(np.arange(1, HALF_ORDERS + 1), np.linspace(0, 2 * math.pi, MOMENTS, False)))
    for name, title in (("L", "Left case"), ("R", "Right case"), ("Bf", "Front barrel"), ("Hf", "Front head"), ("Hr", "Rear head"), ("CR", "Clutch cover"), ("CL", "Alternator cover")):
        t = z["elements"][z["element_part"] == parts.index(name)]
        j, c = np.einsum("eia,ib->eab", x[t], corner), x[t[:, :4]]
        cube = np.linalg.norm(c[:, 1:] - c[:, :1], axis=2).max(1) ** 3
        ok = (np.linalg.det(j) > 0.02 * cube) & (np.linalg.det(c[:, 1:] - c[:, :1]) > 0.02 * cube)      # leave out slivers
        t, j = t[ok], j[ok]
        volume, grad = np.linalg.det(j) / 6, np.einsum("ib,ebc->eic", corner, np.linalg.inv(j)).astype("f4")
        h = np.einsum("eia,eicm->eacm", grad, shaped(z, len(x))[t])
        e, nu = materials["AZ91" if name in ("CR", "CL") else "cast aluminium"]["value"]
        lam, mu = e * nu / ((1 + nu) * (1 - 2 * nu)), e / 2 / (1 + nu)
        trace = np.einsum("eaam->em", h)
        s = np.stack([2 * mu * h[:, i, i] + lam * trace for i in range(3)] + [mu * (h[:, a, b] + h[:, b, a]) for a, b in ((0, 1), (1, 2), (0, 2))], 1)
        s, middle = five(s).astype("f4"), x[t[:, :4]].mean(1)
        for k, damping, rpm in picks:
            m, found = Mounted(small, k), []
            for slowly in (False, True):
                q = (m.answer(forces(rpm), rpm, damping, slowly) @ turn).real.astype("f4")
                level, at = half_range(s @ q, volume)
                found += [level, middle[at]]
            rows.append({"part": title, "lug_stiffness_N_mm": k, "damping": damping, "rpm": rpm, "stress_MPa": round(float(found[0]), 1),
                         "same_forces_slowly_MPa": round(float(found[2]), 1), "place_mm": " ".join(f"{v:.0f}" for v in found[1])})
    with open(HERE / "stress.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


_shapes = {}


def shaped(z, n):
    if not _shapes:
        _shapes["full"] = z["full"].reshape(n, 3, -1)
    return _shapes["full"]


def worst(table, speeds, top):
    """Largest force on either lug of each mount up to a speed, and the speed where it comes."""
    use = speeds <= top
    out = []
    for i in range(0, 6, 2):
        r = table[use][:, i:i + 2].max(1)
        out.append((r.max(), int(speeds[use][r.argmax()])))
    return out


def main():
    small = dict(np.load(HERE / "engine-modes.npz"))
    forces, ks, half = Forces(), INPUTS["lug_stiffness"], INPUTS["damping"][1]
    first, last, step = INPUTS["speeds"]
    speeds = np.arange(first, last + 1, step)
    if len(sys.argv) > 1:
        picks = [(k, d, r) for k in (100000, 300000) for d, rs in ((half, (3000, 5000, 7000, 7650, 8750, 9000)), (INPUTS["damping"][0], (7650, 8750))) for r in rs]
        stresses(pathlib.Path(sys.argv[1]), small, forces, picks)
    mounted = {k: Mounted(small, k) for k in ks}
    out = ["# Natural frequencies of the custom engine on its mounts", "", f"Written by `report.py` from the model at version {small['model']}. Every figure is calculated. Nothing has been built or measured. [`README.md`](README.md) gives the method and its limits.", "",
           "## Frequencies", "",
           "In Hz. Each of the six frame lugs sits on a spring of the stiffness given, the same in every direction. The first six are mostly the engine moving on its mounts. The last row is the engine hanging free, whose first six are zero.", "",
           "| Stiffness at each lug, kN/mm | " + " | ".join(str(i) for i in range(1, 13)) + " |", "|---|" + "---|" * 12]
    for k in ks:
        out.append(f"| {k / 1e3:g} | " + " | ".join(f"{f:.0f}" for f in mounted[k].f[:12]) + " |")
    free = Mounted(small, 1e-3).f
    out.append("| Free | " + " | ".join("0" if i < 6 else f"{f:.0f}" for i, f in enumerate(free[:12])) + " |")
    near = HERE / "engine-modes-screws.npz"
    if near.exists():
        other = dict(np.load(near))
        out += ["", "The same with the case joint and the covers held only near their screws. The covers' screws are not drawn, so their places are assumed.", "",
                "| Stiffness at each lug, kN/mm | " + " | ".join(str(i) for i in range(1, 13)) + " |", "|---|" + "---|" * 12]
        for k in (30000, 100000, 300000):
            out.append(f"| {k / 1e3:g} | " + " | ".join(f"{f:.0f}" for f in Mounted(other, k).f[:12]) + " |")
        out.append("| Free | " + " | ".join("0" if i < 6 else f"{f:.0f}" for i, f in enumerate(Mounted(other, 1e-3).f[:12])) + " |")
    out += ["", "## Speeds at which the shaking force meets a frequency", "",
            "The largest part of the shaking force turns once in each turn of the crank, so it meets a frequency of f Hz at 60 f rpm. Gas pulses come at every half multiple of crank speed as well, and those meet all the other frequencies somewhere in the speed range.", "",
            "| Stiffness at each lug, kN/mm | Lowest frequency, Hz | Speeds below 9,000 rpm, rpm | Lowest frequency with a fifth of the stiffness sideways, Hz |", "|---|---|---|---|"]
    for k in ks:
        meets = [f"{60 * f:,.0f}" for f in mounted[k].f if 60 * f < last]
        out.append(f"| {k / 1e3:g} | {mounted[k].f[0]:.0f} | {', '.join(meets) or 'none'} | {Mounted(small, k, 0.2).f[0]:.0f} |")
    out += ["", "## Force on the frame lugs", "",
            f"Largest repeated force on one lug, fore and aft and up together, in kN (half the largest change between any two moments of the cycle), with the speed where it comes. Full throttle, raised inlet, average cycle, damping {half:.0%} (assumed). The best counterweight is the one that gives the least shaking force at 9,000 rpm (`tools/cranktrain`).", "",
            "| Stiffness, kN/mm | Counterweight | Upper, to 9,000 rpm | Upper, to 8,000 rpm | Lower rear, to 9,000 rpm | Swingarm pivot, to 9,000 rpm |", "|---|---|---|---|---|---|"]
    drawn = forces.train.unbalance
    parts = {}
    for title, unbalance in (("as drawn", drawn), ("best", forces.train.best_unbalance() / 1e6)):
        forces.train.unbalance = unbalance
        pushes = [forces(int(r)) for r in speeds]
        for k in ks:
            table = np.array([mounted[k].lug_forces(p, int(r), half) for p, r in zip(pushes, speeds)])
            parts[title, k] = table
            radial = table[..., 3]
            a, b = worst(radial, speeds, last), worst(radial, speeds, 8000)
            cell = lambda v: f"{v[0]:.1f} at {v[1]:,}"
            out.append(f"| {k / 1e3:g} | {title} | {cell(a[0])} | {cell(b[0])} | {cell(a[1])} | {cell(a[2])} |")
    forces.train.unbalance = drawn
    out += ["", "The upper lugs at chosen speeds with the counterweight as drawn, larger of the two, fore and aft / up, in kN:", "",
            "| Stiffness, kN/mm | " + " | ".join(f"{r:,} rpm" for r in (3000, 5000, 7000, 8000, 9000)) + " |", "|---|" + "---|" * 5]
    for k in ks:
        at = [parts["as drawn", k][int(np.argmin(abs(speeds - r))), :2].max(0) for r in (3000, 5000, 7000, 8000, 9000)]
        out.append(f"| {k / 1e3:g} | " + " | ".join(f"{a[1]:.1f} / {a[2]:.1f}" for a in at) + " |")
    out += ["", "How the assumed damping changes the largest force on an upper lug up to 9,000 rpm, in kN:", "", "| Stiffness, kN/mm | " + " | ".join(f"{d:.0%}" for d in INPUTS["damping"]) + " |", "|---|" + "---|" * len(INPUTS["damping"])]
    pushes = [forces(int(r)) for r in speeds]
    for k in ks:
        row = []
        for d in INPUTS["damping"]:
            row.append(f"{max(mounted[k].lug_forces(p, int(r), d)[:2, 3].max() for p, r in zip(pushes, speeds)):.1f}")
        out.append(f"| {k / 1e3:g} | " + " | ".join(row) + " |")
    if (HERE / "stress.csv").exists():
        rows = list(csv.DictReader(open(HERE / "stress.csv")))
        out += ["", "## Stress", "", "Repeated stress in MPa (half the largest change of stress between any two moments of the cycle, as a von Mises stress) under the gas and inertia forces, the level that all but 50 mm³ of the part stays below. The second figure is for the same forces applied so slowly that nothing vibrates. The difference is what vibration adds. The shafts' gear and chain forces are not included.", "",
                "| Lugs, kN/mm | Damping | rpm | " + " | ".join(dict.fromkeys(r["part"] for r in rows)) + " |", "|---|---|---|" + "---|" * len({r["part"] for r in rows})]
        for key in dict.fromkeys((r["lug_stiffness_N_mm"], r["damping"], r["rpm"]) for r in rows):
            c = [f"{float(r['stress_MPa']):.0f} / {float(r['same_forces_slowly_MPa']):.0f}" for r in rows if (r["lug_stiffness_N_mm"], r["damping"], r["rpm"]) == key]
            out.append(f"| {int(key[0]) / 1e3:g} | {float(key[1]):.0%} | {int(key[2]):,} | " + " | ".join(c) + " |")
    if (HERE / "covers.csv").exists():
        out += ["", "## Alternator cover on its own", "", "Written by `cover.py`. Held at its joint face, with the stator and water pump on it.", "", "| End wall, mm | Plate | Joint face held | Mass of the cover, g | Lowest frequency, Hz | Next two, Hz |", "|---|---|---|---|---|---|"]
        for r in csv.DictReader(open(HERE / "covers.csv")):
            out.append(f"| {r['wall_mm']} | {r['plate']} | {r['held']} | {r['mass_g']} | {r['first_Hz']} | {r['second_Hz']}, {r['third_Hz']} |")
    (HERE / "results.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("written tools/resonance/results.md")


if __name__ == "__main__":
    main()
