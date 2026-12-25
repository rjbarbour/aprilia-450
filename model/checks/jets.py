"""Does each piston oil jet reach the crown at every crank angle, and does it stay clear of what moves past it? (issue #296)

    python3 model/checks/jets.py BUILD.json

BUILD.json comes from the CAD tool's --built option. The crank, the rods and the pistons are turned from the position they are drawn in.
Five straight rays stand for each jet's oil: one along the jet's axis and four round it. Real oil spreads, so the rays are tried parallel and again with the outer four opened by SPREAD.
A ray counts as good when it first meets the piston, high above the pin's axis and between the pin's bosses, instead of the pin or the rod.
"""
import base64
import json
import pathlib
import re
import sys

import manifold3d as mf
import numpy as np
import trimesh

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "generators"))
import pistonjets as pj  # noqa: E402

SIZE = {k: v["value"] for k, v in json.load(open(ROOT / "shared.json"))["dimensions"].items()}
HEADS = {jet: way["path"][-1] for jet, way in json.load(open(ROOT / "generators" / "oil.json"))["piston_jets"].items()}      # the middle of each drawn jet's head
NAMES = {"front": "front inlet", "rear": "rear inlet", "front_exhaust": "front exhaust", "rear_exhaust": "rear exhaust"}
SPREAD = 2                      # degrees
RAY_R = 0.6                     # mm from the jet's axis to the outer rays
CROWN, BETWEEN = 16, 10.3       # mm: above the pin's axis, and either side of the cylinder's middle, where the oil should land
BEAM_STEP, GAP_STEP, NEAR = 5, 6, 8     # crank degrees, crank degrees, mm


def drawn(part, pattern):
    """A size read from a part's own file."""
    return float(re.search(pattern, (ROOT / "source" / (part + ".part.txt")).read_text(encoding="utf-8")).group(1))


def bodies(path):
    d, out = json.load(open(path)), {}
    for b in d["bodies"]:
        name = b["id"].split("#", 1)[1]
        if not (name.startswith("crank_train.") or name.endswith("_piston_jet")):
            continue
        s = d["shapes"][b["shape"]]
        p = np.frombuffer(base64.b64decode(s["positions"]), "<f4").reshape(-1, 3).astype(float)
        t = np.frombuffer(base64.b64decode(s["indices"]), "<u4").reshape(-1, 3)
        m = np.array(b["matrix"], float).reshape(4, 4).T
        out[name] = trimesh.Trimesh(p @ m[:3, :3].T + m[:3, 3], t, process=True)
    return out


def bore(which):
    """The unit vectors, in the engine's y and z, up a cylinder's bore and across it towards the other cylinder."""
    origin, up, across = (np.array(pj.engine(which, LEAN[which], 0, 0, v, w)) for v, w in ((0, 0), (0, 1), (1, 0)))
    return (up - origin)[1:], (across - origin)[1:]


def pose(which, angle):
    """The crankpin's place and the piston pin's place in y and z, with the crank turned by angle in radians from +z towards +y."""
    pin = THROW * np.array([np.sin(angle), np.cos(angle)])
    up, _ = bore(which)
    along = pin @ up
    return pin, (along + np.sqrt(ROD ** 2 - pin @ pin + along ** 2)) * up


def sides(jet):
    """A jet's cylinder, and its side of the bore's axis along the crank and across the bore, from where its head is drawn."""
    which = jet.split("_")[0]
    up, across = bore(which)
    middle = pj.engine(which, LEAN[which], OFFSET, 0, 0, 0)[0]
    x, *place = HEADS[jet]
    return which, np.sign(x - middle), np.sign(np.array(place) @ across)


def turn(angle, about, to):
    """A 3 by 4 matrix: turn about the x axis through a point in y and z, then carry that point to another."""
    c, s = np.cos(angle), np.sin(angle)
    r = np.array([[c, s], [-s, c]])
    m = np.zeros((3, 4))
    m[0, 0], m[1:, 1:3], m[1:, 3] = 1, r, np.asarray(to) - r @ np.asarray(about)
    return m


def motion(name, angle):
    """Where a part of the crank train goes when the crank turns by angle from the drawn position."""
    part = name.split(".")[1]
    if not part.startswith(("front", "rear")):
        return turn(angle, (0, 0), (0, 0))
    which = part.split("_")[0]
    (b0, p0), (b1, p1) = pose(which, 0), pose(which, angle)
    if part.split("_", 1)[1].startswith(("piston", "ring", "oil_ring", "pin", "clip")):
        return turn(0, (0, 0), p1 - p0)
    d0, d1 = p0 - b0, p1 - b1
    return turn(np.arctan2(*d1) - np.arctan2(*d0), b0, b1)


def moved(mesh, m):
    out = mesh.copy()
    out.vertices = mesh.vertices @ m[:, :3].T + m[:, 3]
    return out


def beam(jet, which, side_u, side_v, parts):
    """Share of the rays that land well, parallel and spread, over one turn, and where they land across the bore from the pin's axis."""
    up, across = bore(which)
    start = np.array(pj.engine(which, LEAN[which], OFFSET, side_u * pj.HEAD_U, side_v * pj.HEAD_V, pj.HEAD_W))
    assert np.linalg.norm(start - HEADS[jet]) < .05, jet + ": the drawn head is not where pistonjets.py puts it"
    aim = np.array(pj.engine(which, LEAN[which], OFFSET, side_u * (pj.HEAD_U - np.tan(np.radians(pj.ALONG))), side_v * (pj.HEAD_V - np.tan(np.radians(pj.ACROSS))), pj.HEAD_W + 1))
    oil = (aim - start) / np.linalg.norm(aim - start)
    start = start + 4 * oil                                         # outside the jet's own head
    e1 = np.cross(oil, [1, 0, 0])
    e1 /= np.linalg.norm(e1)
    around = np.array([0 * e1, e1, np.cross(oil, e1), -e1, -np.cross(oil, e1)])
    middle = pj.engine(which, LEAN[which], OFFSET, 0, 0, 0)[0]
    shares, places = [], []
    for spread in (0, np.radians(SPREAD)):
        good = []
        for angle in np.radians(np.arange(0, 360, BEAM_STEP)):
            first, hit = np.full((5, 2), np.inf), np.zeros((5, 3))
            for k, names in enumerate(([n for n in parts if n.endswith("_piston")], [n for n in parts if not n.endswith("_piston")])):
                for n in names:
                    points, rays, _ = moved(parts[n], motion(n, angle)).ray.intersects_location(start + RAY_R * around, oil + spread * around)
                    for p, r in zip(points, rays):
                        far = (p - start) @ oil
                        if 0 < far < first[r].min():
                            hit[r] = p
                        if 0 < far < first[r, k]:
                            first[r, k] = far
            _, pin = pose(which, angle)
            for r in range(5):
                rise, off = (hit[r, 1:] - pin) @ up, (hit[r, 1:] - pin) @ across
                good.append(first[r, 0] < first[r, 1] and rise > CROWN and abs(hit[r, 0] - middle) < BETWEEN)
                if good[-1] and not spread:
                    places.append(abs(off))
        shares.append(np.mean(good))
    return shares, (min(places), max(places))


def solid(mesh):
    return mf.Manifold(mf.Mesh(np.asarray(mesh.vertices, np.float32), np.asarray(mesh.faces, np.uint32)))


if __name__ == "__main__":
    LEAN, OFFSET = {"front": drawn("case_left", r"let af = ([\d.]+) deg"), "rear": drawn("case_left", r"let ar = ([\d.]+) deg")}, SIZE["offset"]
    THROW, ROD = drawn("crank", r"param stroke: length = ([\d.]+)") / 2, drawn("rod", r"param length: length = ([\d.]+)")
    built = bodies(sys.argv[1])
    train = {n: m for n, m in built.items() if n.startswith("crank_train.")}
    faults = 0
    print("Oil on the crown over one turn, in steps of %d degrees" % BEAM_STEP)
    for jet in HEADS:
        which, side_u, side_v = sides(jet)
        near = {n: m for n, m in train.items() if n.split(".")[1] in [which + "_" + p for p in ("piston", "pin", "rod", "cap", "bush", "bolt_a", "bolt_b")]}
        (straight, spread), (low, high) = beam(jet, which, side_u, side_v, near)
        faults += straight < 1
        print("  %-13s %5.1f%% of the rays, %5.1f%% with the outer rays opened by %d degrees; they land %.0f to %.0f mm from the pin's axis" % (NAMES[jet], 100 * straight, 100 * spread, SPREAD, low, high))
    print("Least gap from each jet to the crank train, in steps of %d degrees" % GAP_STEP)
    still = {j: solid(built["lube.%s_piston_jet" % j]) for j in HEADS}
    least = {j: {} for j in HEADS}
    for name, mesh in train.items():
        s = solid(mesh)
        for degrees in range(0, 360, GAP_STEP):
            here = s.transform(motion(name, np.radians(degrees)))
            for j, body in still.items():
                gap = body.min_gap(here, NEAR)
                if gap < least[j].get(name, (NEAR, 0))[0]:
                    least[j][name] = (gap, degrees)
    for j in HEADS:
        order = sorted((gap, n.split(".")[1], degrees) for n, (gap, degrees) in least[j].items())
        faults += order[0][0] < 1
        print("  %-13s " % NAMES[j] + ", ".join("%s %.2f mm at %d" % (n, gap, degrees) for gap, n, degrees in order[:4]))
    print("%d faults" % faults)
    sys.exit(1 if faults else 0)
