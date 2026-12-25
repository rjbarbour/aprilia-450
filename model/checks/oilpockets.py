#!/usr/bin/env python3
"""Oil that lies in the side chests and in the hollow between the cylinders, where it cannot run to a drain (issue #260).

Stops with a fault if one of these spaces is open to the crank chamber or to the gearbox.

Fills the whole engine into a grid of 1 mm cells, then finds, for each cell of a chest, the lowest level that oil there must rise to
before it runs away to the drain. Cells below that level hold oil. Passages under about 3 mm wide are closed on such a grid, so the
amounts are on the high side near narrow gaps. The surface tension and the oil that clings to walls are left out.

    ENGINE_CAD=... python3 model/checks/oilpockets.py       about a minute; writes tools/breather/pockets.json
"""
import base64
import heapq
import json
import math
import pathlib
import sys
import tempfile

import numba as nb
import numpy as np
from scipy import ndimage

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[2] / "tools" / "breather" / "pockets.json"
OIL = json.loads((paths.GENERATORS / "oil.json").read_text())
LOW = np.array([-164, -240, -125.0]) + [0.013, 0.017, 0.019]      # off the drawing's round numbers, so that no cell lies on a face
SHAPE = (330, 480, 430)
# parts that oil has to go round; the rest move and sweep their space clear
FIXED = ("case_left", "case_right", "case_screw", "cooling.", "covers.", "lube.", "crank_train.main_shell")
FIXED_WORDS = (".barrel", ".head", ".cover", ".gasket", "seal", "starting.starter", "starting.stator")
TILTS = {"upright": (0, 0), "nose up 20": (20, 0), "nose down 20": (-20, 0), "leant left 15": (0, -15), "leant right 15": (0, 15)}
APART = {"crank chamber": (0, -10, -70), "gearbox": (0, 150, -15)}        # a point in each space that must not be open to a chest or a breather room
LEAST = 0.5         # cm3; smaller pools are only added to the total


@nb.njit(cache=True)
def crossings(points, faces, y0, z0, ny, nz):
    """Where each line of cells along x passes through the triangles."""
    column = []
    at = []
    for t in range(faces.shape[0]):
        a = points[faces[t, 0]]
        b = points[faces[t, 1]]
        c = points[faces[t, 2]]
        d = (b[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (b[2] - a[2])
        if d == 0:
            continue
        for j in range(max(int(np.ceil(min(a[1], b[1], c[1]) - y0)), 0), min(int(np.floor(max(a[1], b[1], c[1]) - y0)), ny - 1) + 1):
            for k in range(max(int(np.ceil(min(a[2], b[2], c[2]) - z0)), 0), min(int(np.floor(max(a[2], b[2], c[2]) - z0)), nz - 1) + 1):
                y = y0 + j
                z = z0 + k
                u = ((y - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (z - a[2])) / d
                v = ((b[1] - a[1]) * (z - a[2]) - (y - a[1]) * (b[2] - a[2])) / d
                if u >= 0 and v >= 0 and u + v <= 1:
                    column.append(j * nz + k)
                    at.append(a[0] + u * (b[0] - a[0]) + v * (c[0] - a[0]))
    return np.array(column, dtype=np.int64), np.array(at, dtype=np.float64)


@nb.njit(cache=True)
def fill(grid, column, at, nz, x0, value):
    """Fill the cells between each pair of crossings. Returns the lines with an odd number of crossings, which are left empty."""
    odd = 0
    i = 0
    while i < len(column):
        j = i
        hits = [at[i]]
        while j < len(column) and column[j] == column[i]:
            if at[j] - hits[-1] > 1e-6:
                hits.append(at[j])
            j += 1
        if len(hits) % 2:
            odd += 1
        else:
            for m in range(0, len(hits), 2):
                for p in range(max(int(np.ceil(hits[m] - x0)), 0), min(int(np.floor(hits[m + 1] - x0)), grid.shape[0] - 1) + 1):
                    grid[p, column[i] // nz, column[i] % nz] = value
        i = j
    return odd


@nb.njit(cache=True)
def spill(solid, height, start):
    """For each free cell, the least highest level on any way from it to the drain."""
    nx, ny, nz = solid.shape
    level = np.full(solid.shape, 1e9)
    a, b, c = start
    level[a, b, c] = height[a, b, c]
    queue = [(level[a, b, c], a * ny * nz + b * nz + c)]
    while queue:
        at, cell = heapq.heappop(queue)
        i = cell // (ny * nz)
        j = (cell // nz) % ny
        k = cell % nz
        if at > level[i, j, k]:
            continue
        for d in range(6):
            p = i + (d == 0) - (d == 1)
            q = j + (d == 2) - (d == 3)
            r = k + (d == 4) - (d == 5)
            if p < 0 or q < 0 or r < 0 or p >= nx or q >= ny or r >= nz or solid[p, q, r]:
                continue
            next_at = max(at, height[p, q, r])
            if next_at < level[p, q, r]:
                level[p, q, r] = next_at
                heapq.heappush(queue, (next_at, p * ny * nz + q * nz + r))
    return level


def cell(point): return tuple(np.round(np.array(point, float) - LOW).astype(int))


def engine(file):
    """0 where the grid is free, 1 in a part that stays still, 2 in one that moves."""
    whole = json.loads(pathlib.Path(file).read_text())
    grid = np.zeros(SHAPE, np.uint8)
    shapes = {}
    for body in sorted(whole["bodies"], key=lambda one: is_fixed(one["id"].split("#", 1)[1])):      # the fixed parts last, over the others
        name = body["id"].split("#", 1)[1]
        if body["shape"] not in shapes:
            shape = whole["shapes"][body["shape"]]
            points = np.frombuffer(base64.b64decode(shape["positions"]), "<f4").reshape(-1, 3).astype(float)
            faces = np.frombuffer(base64.b64decode(shape["indices"]), "<u4").reshape(-1, 3).astype(np.int64)
            one, place = np.unique(np.round(points, 5), axis=0, return_inverse=True)
            shapes[body["shape"]] = one, place.reshape(-1)[faces]
        points, faces = shapes[body["shape"]]
        put = np.array(body["matrix"], float).reshape(4, 4).T
        column, at = crossings(points @ put[:3, :3].T + put[:3, 3], faces, LOW[1], LOW[2], *SHAPE[1:])
        order = np.lexsort((at, column))
        odd = fill(grid, column[order], at[order], SHAPE[2], LOW[0], 1 if is_fixed(name) else 2) if len(order) else 0
        if odd > 20:
            print("note:", name, "has", odd, "lines that could not be filled")
    return grid


def is_fixed(name): return name.startswith(FIXED) or any(word in name for word in FIXED_WORDS)


def space(grid, seed, keep):
    """The free cells joined to seed, and the moving parts among them where keep is true."""
    free = grid == 0
    wide = ~ndimage.binary_dilation(grid > 0)
    label, _ = ndimage.label(wide)       # a gap under 3 mm does not count as a way out of the space
    if not label[cell(seed)]:
        raise SystemExit(f"{seed} is not in open space")
    near = ndimage.binary_dilation(label == label[cell(seed)], iterations=2) & free
    label, _ = ndimage.label(near | (grid == 2) & keep)
    room = label == label[cell(seed)]
    edge = np.argwhere(room)
    if (edge.min(0) == 0).any() or (edge.max(0) == np.array(SHAPE) - 1).any():
        raise SystemExit(f"the space round {seed} reaches the edge of the grid, so part of it would be left out: widen the grid")
    for name, point in APART.items():
        if room[cell(point)]:
            raise SystemExit(f"FAULT: the space round {seed} is open to the {name}")
    return room


def held(room, drain, tilt):
    pitch, roll = map(math.radians, tilt)
    where = np.argwhere(room)
    first, last = where.min(0), where.max(0) + 1
    box = room[tuple(slice(a, b) for a, b in zip(first, last))]
    at = np.indices(box.shape).astype(float)
    low = LOW + first
    up = (math.sin(roll), -math.sin(pitch) * math.cos(roll), math.cos(pitch) * math.cos(roll))         # the front of the engine is toward -y
    height = sum((at[i] + low[i]) * up[i] for i in range(3))
    start = tuple(np.round(np.array(drain, float) - low).astype(int))
    if not box[start]:
        raise SystemExit(f"the drain at {drain} is not in the space")
    level = spill(~box, height, start)
    pool = (level < 1e8) & (height < level - 0.51)
    label, count = ndimage.label(pool, np.ones((3, 3, 3)))
    amount = ndimage.sum(pool, label, range(1, count + 1)) / 1000
    pools = []
    for i in np.argsort(-amount):
        if amount[i] < LEAST:
            break
        cells = np.argwhere(label == i + 1) + low
        pools.append({"cm3": round(float(amount[i]), 1), "from": cells.min(0).round().astype(int).tolist(), "to": cells.max(0).round().astype(int).tolist()})
    return {"cm3": round(float(amount.sum()), 1), "pools": pools}


def main():
    if len(sys.argv) > 1:
        grid = engine(sys.argv[1])
    else:
        with tempfile.TemporaryDirectory() as folder:
            file = pathlib.Path(folder) / "all.json"
            paths.cad(paths.PROJECT, "--built", file)
            grid = engine(file)
    for name, point in APART.items():
        if grid[cell(point)]:
            raise SystemExit(f"{point}, the point that stands for the {name}, is in metal: choose another")
    x = (LOW[0] + np.arange(SHAPE[0]))[:, None, None]
    y, z, across = OIL["chest_vent"]
    row, column = LOW[1] + np.arange(SHAPE[1]), LOW[2] + np.arange(SHAPE[2])
    vent = ((row[:, None] - y) ** 2 + (column[None] - z) ** 2 <= (across / 2 + 1) ** 2)[None]
    shut = np.where(vent & (abs(x) > 60) & (abs(x) < 65), 1, grid).astype(np.uint8)       # the vents, closed so that each chest is measured alone
    rooms = grid.copy()
    along = (row[:, None] - OIL["roof"][1]) * OIL["rn"][0] + (column[None] - OIL["roof"][2]) * OIL["rn"][1]
    beside = (row[:, None] - OIL["roof"][1]) * OIL["rn"][1] - (column[None] - OIL["roof"][2]) * OIL["rn"][0]
    for at in (OIL["roof"][0], OIL["outlet_x"]):
        rooms[((x - at) ** 2 + beside[None] ** 2 < 6 ** 2) & (along[None] > 0) & (along[None] < 30)] = 1       # the two hose unions, closed
    found = {}
    for name, seed, drain, keep in (("alternator chest", (80, -60, 40), (68, 15, -76), x > 58), ("clutch chest", (-75, -80, 70), (-70, 42, -94), x < -58)):
        room = space(shut, seed, keep)
        found[name] = {"space": round(float(room.sum()) / 1000), **{k: held(room, drain, t) for k, t in TILTS.items()}}
    for name, seed, keep, side in (("first room", (-5, -40, 112), (x > -64.6) & (x < 13), -1), ("second room", (45, -20, 127), (x > 15.6) & (x < 64.6), 1)):
        room = space(np.where(keep, rooms, 1), seed, keep)
        found[name] = {"space": round(float(room.sum()) / 1000), **{k: held(room, (side * 63, y, z), t) for k, t in TILTS.items()}}
    OUT.write_text(json.dumps(found, indent=1) + "\n")
    for name, one in found.items():
        print(f"{name:17s} {one['space']:5d} cm3 of space; oil held, cm3:", ", ".join(f"{k} {one[k]['cm3']}" for k in TILTS))
        print("   ", one["upright"]["pools"])


if __name__ == "__main__":
    main()
