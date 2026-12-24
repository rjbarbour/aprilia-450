#!/usr/bin/env python3
"""Turn 3D Builds mesh exports into the data the viewer page reads.

    python3 tools/viewer/export.py --poses DIR --out tools/viewer/out/data.json

DIR holds one `--built` export per crank angle, named p0.json, p10.json ...
p710.json (see README.md). Needs numpy and python-fcl.
"""
import argparse
import base64
import concurrent.futures
import csv
import gzip
import json
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools" / "bom"))
import bom  # noqa: E402  (reads material and process out of a part file)
import disassembly  # noqa: E402

STEP = 10  # crank degrees between pose exports

GROUPS = {
    "cases": "Crankcases",
    "crank_train": "Crank train",
    "timing": "Timing drive",
    "front": "Front cylinder",
    "rear": "Rear cylinder",
    "gearbox": "Gearbox",
    "lube": "Lubrication",
    "cooling": "Cooling",
    "starting": "Starting and charging",
    "covers": "Covers and guards",
}


def short(body_id):
    return body_id.split("#", 1)[1]


def group_of(name):
    return name.split(".", 1)[0] if "." in name else "cases"


def matrix(flat):
    return np.array(flat, dtype=float).reshape(4, 4).T  # exports are column-major


def decode(text, kind):
    return np.frombuffer(base64.b64decode(text), kind)


def quaternion(r):
    """Unit quaternion (x, y, z, w) of a rotation matrix."""
    k = np.array([
        [r[0, 0] - r[1, 1] - r[2, 2], 0, 0, 0],
        [r[0, 1] + r[1, 0], r[1, 1] - r[0, 0] - r[2, 2], 0, 0],
        [r[0, 2] + r[2, 0], r[1, 2] + r[2, 1], r[2, 2] - r[0, 0] - r[1, 1], 0],
        [r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1], r[0, 0] + r[1, 1] + r[2, 2]],
    ]) / 3.0
    values, vectors = np.linalg.eigh(k)
    q = vectors[:, np.argmax(values)]
    return q if q[3] >= 0 else -q


def turning(transforms):
    """(axis, point, degrees per crank degree) if a body only spins about a fixed line."""
    first = transforms[1]
    r = first[:3, :3]
    q = quaternion(r)
    s = np.linalg.norm(q[:3])
    if s < 1e-6:
        return None
    axis = q[:3] / s
    angle = 2 * np.arctan2(s, q[3])
    ratio = np.degrees(angle) / STEP
    point = np.linalg.lstsq(np.eye(3) - r, first[:3, 3], rcond=None)[0]
    point -= axis * point.dot(axis)
    for k, t in enumerate(transforms):
        a = angle * k
        x, y, z = axis
        cross = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
        want = np.eye(3) + np.sin(a) * cross + (1 - np.cos(a)) * cross @ cross
        if np.abs(t[:3, :3] - want).max() > 1e-4 or np.abs(t[:3, 3] - (point - want @ point)).max() > 0.02:
            return None
    return {"axis": axis.round(8).tolist(), "point": point.round(4).tolist(), "ratio": round(float(ratio), 7)}


def motion(matrices):
    """How one body moves through 720 degrees, relative to where it is at 0."""
    home = np.linalg.inv(matrices[0])
    transforms = [m @ home for m in matrices]
    if max(np.abs(t - np.eye(4)).max() for t in transforms) < 1e-4:
        return None
    spin = turning(transforms)
    if spin:
        return {"spin": spin}
    rows = []
    for t in transforms:
        rows.append([*t[:3, 3].round(4).tolist(), *quaternion(t[:3, :3]).round(7).tolist()])
    return {"samples": rows}


def assembly_moves(source):
    """The Build it tab's moves in order: (step title, [body names], from direction)."""
    text = (source / "build_it.tab.txt").read_text(encoding="utf-8")
    tab = json.loads(text[text.index("{"):])
    moves, on = [], {}
    for step in tab["steps"]:
        for move in step.get("moves", []):
            if "add" not in move:
                continue
            names = move["add"] if isinstance(move["add"], list) else [move["add"]]
            moves.append((step["title"], names, vector(move.get("from"))))
            if "on" in move:
                on.update(dict.fromkeys(names, move["on"]))
    return moves, on, set(tab.get("flexible", []))


def vector(spec):
    if spec is None:
        return None
    if isinstance(spec, str):
        v = np.zeros(3)
        v["xyz".index(spec[1])] = -1 if spec[0] == "-" else 1
        return v
    v = np.array(spec, dtype=float)
    return v / np.linalg.norm(v)


def part_sources(path):
    """model part name -> where the custom engine's part comes from (data/parts.csv)."""
    out = {}
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["option"] == "custom" and row["model_file"]:
                out[row["model_file"]] = row
    return out


def quantise(shape):
    """Positions as 16-bit steps inside the shape's box, indices as 32-bit."""
    p = decode(shape["positions"], "<f4").reshape(-1, 3)
    n = decode(shape["normals"], "<f4").reshape(-1, 3)
    i = decode(shape["indices"], "<u4")
    low = p.min(0)
    size = np.maximum(p.max(0) - low, 1e-6)
    q = np.round((p - low) / size * 65535).astype("<u2")
    nq = np.clip(np.round(n * 127), -127, 127).astype("i1")
    b64 = lambda a: base64.b64encode(a.tobytes()).decode()
    return {"low": low.round(4).tolist(), "size": size.round(4).tolist(),
            "p": b64(q), "n": b64(nq), "i": b64(i.astype("<u4")), "wide": True}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--poses", type=pathlib.Path, required=True)
    ap.add_argument("--design", type=pathlib.Path, default=ROOT / "model" / "source",
                    help="folder of design files the poses were built from")
    ap.add_argument("--out", type=pathlib.Path, default=HERE / "out" / "data.json")
    ap.add_argument("--version", default="unknown", help="3D Builds design version exported")
    args = ap.parse_args()

    source = args.design
    poses = [json.loads((args.poses / f"p{a}.json").read_text()) for a in range(0, 720, STEP)]
    base = poses[0]
    bodies = base["bodies"]
    names = [short(b["id"]) for b in bodies]
    for p in poses[1:]:
        if [short(b["id"]) for b in p["bodies"]] != names:
            sys.exit("pose exports do not list the same bodies")

    moves, on, flexible = assembly_moves(source)
    listed = [n for _, ns, _ in moves for n in ns]
    unknown = sorted(set(listed) - set(names))
    if unknown:
        sys.exit(f"Build it names parts the model does not have: {unknown}")
    # Build it starts from the crank and adds to it, so a part it never adds is where the build begins.
    start = [n for n in names if n not in listed]
    if len(start) > 3:
        sys.exit(f"Build it does not assemble these parts: {start}")
    moves.insert(0, ("Start", start, None))

    sources = part_sources(ROOT / "data" / "parts.csv")
    shape_keys = list(base["shapes"])
    out_bodies = []
    meshes = {}
    for index, body in enumerate(bodies):
        name = names[index]
        mats = [matrix(p["bodies"][index]["matrix"]) for p in poses]
        shape = base["shapes"][body["shape"]]
        vertices = decode(shape["positions"], "<f4").reshape(-1, 3).astype(float)
        normals = decode(shape["normals"], "<f4").reshape(-1, 3).astype(float)
        faces = decode(shape["indices"], "<u4").reshape(-1, 3).astype(np.int64)
        m = mats[0]
        meshes[name] = (vertices @ m[:3, :3].T + m[:3, 3], normals @ m[:3, :3].T, faces)
        file = body["file"].removesuffix(".part")
        info = bom.read_part(source, body["file"]) or {}
        row = sources.get(file) or sources.get(body["file"])
        step = next(k for k, (_, ns, _) in enumerate(moves) if name in ns)
        out_bodies.append({
            "name": name,
            "label": body["path"][-1],
            "file": body["file"],
            "group": group_of(name),
            "shape": shape_keys.index(body["shape"]),
            "matrix": [round(v, 6) for v in body["matrix"]],
            "color": body["color"],
            "material": body.get("material", ""),
            "grams": round(body.get("grams", 0), 1),
            "made": info.get("process", ""),
            "source": row["source"] if row else "not-listed",
            "partName": row["name"] if row else "",
            "order": step,
            "stepTitle": moves[step][0],
            "motion": motion(mats),
        })

    print("planning disassembly ...", flush=True)
    wanted = {"all": names, **{g: [n for n in names if group_of(n) == g] for g in GROUPS}}
    with concurrent.futures.ProcessPoolExecutor() as pool:
        jobs = {pool.submit(disassembly.plan, meshes, moves, members, on, flexible, name): name
                for name, members in wanted.items()}
        plans = {}
        for job in concurrent.futures.as_completed(jobs):
            name = jobs[job]
            plans[name] = job.result()
            print(f"  {name}: {len(plans[name]['units'])} moves, {len(plans[name]['blocked'])} blocked", flush=True)
    print(f"  whole engine: {len(plans['all']['units'])} moves, {len(plans['all']['blocked'])} blocked")

    joints = {j["name"]: j for j in base["joints"]}
    data = {
        "version": args.version,
        "step": STEP,
        "groups": GROUPS,
        "bodies": out_bodies,
        "shapes": [quantise(base["shapes"][k]) for k in shape_keys],
        "plans": plans,
        "sections": sections(joints),
        "flexible": sorted(flexible),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(data, separators=(",", ":")).encode()
    packed = base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode()
    args.out.write_text(json.dumps({"gzip": packed}), encoding="utf-8")
    print(f"wrote {args.out}: {len(out_bodies)} bodies, {len(packed) / 1e6:.1f} MB")


def sections(joints):
    """Named cuts, each a plane: a point and a normal in millimetres.

    The normal points at the side that is removed.
    """
    out = []

    def add(name, point, normal):
        n = np.array(normal, dtype=float)
        n /= np.linalg.norm(n)
        out.append({"name": name, "point": [round(float(v), 3) for v in point],
                    "normal": [round(float(v), 6) for v in n]})

    for side in ("front", "rear"):
        title = side.capitalize()
        stroke = joints[f"crank_train.{side}_stroke"]["axis"]
        bore_point, bore_dir = np.array(stroke[0]), np.array(stroke[1])
        x = np.array([1.0, 0, 0])
        add(f"{title} bore centre plane", bore_point, x)
        add(f"{title} bore, across", bore_point, np.cross(x, bore_dir))
        for kind, joint in (("inlet", "in_a_lift"), ("exhaust", "ex_a_lift")):
            point, direction = (np.array(v) for v in joints[f"{side}.{joint}"]["axis"])
            add(f"{title} {kind} valve plane", point, np.cross(x, direction))
        add(f"{title} inlet cam lobe", joints[f"{side}.in_a_lift"]["axis"][0], x)
        add(f"{title} exhaust cam lobe", joints[f"{side}.cam_turn"]["axis"][0], x)
    add("Crank centre plane", [0, 0, 0], [1, 0, 0])
    add("Global X", [0, 0, 0], [1, 0, 0])
    add("Global Y", [0, 0, 0], [0, -1, 0])
    add("Global Z", [0, 0, 0], [0, 0, 1])
    return out


if __name__ == "__main__":
    main()
