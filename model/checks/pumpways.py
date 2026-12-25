"""Does each of the oil pump's ways reach its own rotors, and nothing else, as its rotors turn? (issue #296)

    python3 model/checks/pumpways.py BUILD.json [step in mm]

BUILD.json comes from the CAD tool's --built option. The space round the pump is cut into a grid, and the grid's free cells
are joined to their neighbours. Two oilways that share a group of cells are open to each other. Gaps up to two steps wide
count as closed, because the drawn curves are made of flat faces and the running clearances would show at some places. The rotors are turned in steps through one lobe's pitch.
Also prints each rotor set's sweep, worked out from the space between its rotors.
"""
import base64
import json
import pathlib
import sys

import manifold3d as mf
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = pathlib.Path(__file__).resolve().parents[1]
SIZE = {k: v["value"] for k, v in json.load(open(HERE / "shared.json"))["dimensions"].items()}
PUMP = json.load(open(HERE / "generators" / "pump.json"))
Y, Z = SIZE["pump_y"], SIZE["pump_z"]
CY, CZ = Y + PUMP["center"][0], Z + PUMP["center"][1]
LOW, HIGH = np.array([-78.5, 5., -96.]), np.array([-19., 74., -33.])
# One point in each oilway, away from the pump. The clutch chest's is in the pickup, and the feed's in the slot from the tank.
SEEDS = {"tank feed": (-51, Y, -90), "to the filter": (-54, 18, -48.5), "crank chamber": (-30, 32.5, -66.4), "alternator chest": (-25, 59.5, -79),
         "clutch chest": (-73, Y, Z - 24), "back to the tank": (-30, Y + PUMP["back_mouth"][0], -82.7)}


# The rotor sets that each oilway should reach.
SETS = {"tank feed": ["feed"], "to the filter": ["feed"], "crank chamber": ["crank"], "alternator chest": ["left"], "clutch chest": ["right"],
        "back to the tank": ["crank", "left", "right"]}


def bodies(path):
    """Each body near the pump as a solid, by its name."""
    d, out = json.load(open(path)), {}
    for b in d["bodies"]:
        s = d["shapes"][b["shape"]]
        p = np.frombuffer(base64.b64decode(s["positions"]), "<f4").reshape(-1, 3).astype(float)
        t = np.frombuffer(base64.b64decode(s["indices"]), "<u4").reshape(-1, 3)
        m = np.array(b["matrix"], float).reshape(4, 4).T
        p = p @ m[:3, :3].T + m[:3, 3]
        if (p.max(0) > LOW).all() and (p.min(0) < HIGH).all():
            p, back = np.unique(p.round(4), axis=0, return_inverse=True)       # each face has its own corners in the file
            t = back.reshape(-1)[t]
            t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]
            name = b["id"].split("#", 1)[1]
            try:
                out[name] = mf.Manifold(mf.Mesh(p.astype(np.float32), t.astype(np.uint32)))
            except mf.ManifoldError:
                print("left out, because its surface is not closed:", name)
    return out


def filled(solid, step):
    """The grid's cells whose middles lie in the solid. The grid runs x, y, z."""
    n = np.ceil((HIGH - LOW) / step).astype(int)
    grid = np.zeros(n, bool)
    up = solid.transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float))      # y, z, x: slices are cut across x
    box = up.bounding_box()
    for i in range(n[0]):
        x = LOW[0] + (i + .5) * step
        if not box[2] < x < box[5]:
            continue
        image = Image.new("1", (int(n[1]), int(n[2])))
        for ring in sorted(up.slice(x).to_polygons(), key=lambda r: -abs(area(r))):
            q = [tuple((p - LOW[1:]) / step - .5) for p in ring]
            ImageDraw.Draw(image).polygon(q, fill=1 if area(ring) > 0 else 0)
        grid[i] = np.asarray(image).T
    return grid


def area(ring):
    y, z = np.asarray(ring).T
    return .5 * float(np.sum(y * np.roll(z, -1) - np.roll(y, -1) * z))


def turned(solid, y, z, degrees):
    return solid.translate([0, -y, -z]).rotate([degrees, 0, 0]).translate([0, y, z])


def sweep(inner, outer, steps=30):
    """Oil that one turn of the shaft moves, cm3 for each mm of width: four times the difference between the largest space and the smallest."""
    x = (inner.bounding_box()[0] + inner.bounding_box()[3]) / 2
    up = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float)
    sizes = []
    for i in range(steps):
        a = 90 * i / steps
        hollow = turned(outer, CY, CZ, .8 * a).transform(up).slice(x)
        hole = min(hollow.to_polygons(), key=area)
        space = mf.CrossSection([hole[::-1]]) - turned(inner, Y, Z, a).transform(up).slice(x).offset(.08, mf.JoinType.Round)
        sizes += [c.area() for c in space.decompose() if c.area() > .3]
    return 4 * (max(sizes) - min(sizes)) / 1000


def main():
    step = float(sys.argv[2]) if len(sys.argv) > 2 else .3
    parts = bodies(sys.argv[1])
    turning = {k: v for k, v in parts.items() if ".pump_inner_" in k or ".pump_outer_" in k}
    still = np.zeros(np.ceil((HIGH - LOW) / step).astype(int), bool)
    for name, solid in parts.items():
        if name not in turning and not name.endswith("strainer"):
            still |= filled(solid, step)
    faults = 0
    for a in range(0, 90, 15):
        grid = still.copy()
        for name, solid in turning.items():
            grid |= filled(turned(solid, Y, Z, a) if ".pump_inner_" in name else turned(solid, CY, CZ, .8 * a), step)
        # The chest outside the pump joins nothing here: it is left open only through the pickup, which the seed stands in
        label, _ = ndimage.label(ndimage.binary_opening(~grid))
        found = {k: int(label[tuple(((np.array(p) - LOW) / step).astype(int))]) for k, p in SEEDS.items()}
        for k, v in found.items():
            if v == 0:
                print(f"shaft at {a} degrees: the point in '{k}' is inside metal")
                faults += 1
        names = list(found)
        for i, k in enumerate(names):
            for other in names[i + 1:]:
                if found[k] and found[k] == found[other]:
                    print(f"shaft at {a} degrees: '{k}' is open to '{other}'")
                    faults += 1
        reach = {k: sorted({s for s, (at, wide) in PUMP["sets"].items() if (label[int((at - wide / 2 - LOW[0]) / step)][disc(label.shape, step)] == v).any()}) for k, v in found.items() if v}
        for k, sets in reach.items():
            if sets != SETS[k]:
                print(f"shaft at {a} degrees: '{k}' reaches {', '.join(sets) or 'no rotors'} where it should reach {', '.join(SETS[k])}")
                faults += 1
        print(f"shaft at {a} degrees: " + "; ".join(f"{k}: {', '.join(v) or 'no rotors'}" for k, v in reach.items()))
    for name, (_, wide) in PUMP["sets"].items():
        one = sweep(parts["lube.pump_inner_" + name], parts["lube.pump_outer_" + name])
        print(f"{name}: {one:.3f} cm3 a turn for each mm of width, {one * wide:.2f} cm3 a turn over {wide} mm")
    print("faults:", faults)
    return 1 if faults else 0


def disc(shape, step):
    """The cells within the outer rotors' hollow, seen along the shaft."""
    y, z = (LOW[i] + (np.arange(shape[i]) + .5) * step for i in (1, 2))
    return np.hypot(y[:, None] - CY, z[None, :] - CZ) < 17


if __name__ == "__main__":
    sys.exit(main())
