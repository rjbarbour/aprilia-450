"""Which bodies of the model touch, and which hang in space.

    pip install python-fcl numpy
    ENGINE_CAD=... python3 model/checks/contacts.py            # build, measure and check against contacts.json
    ENGINE_CAD=... python3 model/checks/contacts.py --record   # and write the contacts found to contacts.json

Two bodies count as touching when their meshes come within 0.05 mm. The script then follows the contacts from the left
case half. A body it cannot reach is held by nothing in the model, and is a fault unless contacts.json gives a reason
under "held apart". A contact listed in contacts.json that is no longer there is a fault too. A new contact is printed,
because it may be a clash. The model stands at its drawn pose, so a part that only touches at other crank angles can
show as apart. A contact says nothing about how firmly a part is held.
"""
import base64
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

LIST = pathlib.Path(__file__).with_name("contacts.json")
TOUCH = 0.05
NEAR = 3.0          # how far apart two bodies may be and still have their distance measured, mm
START = "case_left"


def bodies(built):
    """Each body's mesh in the engine's axes, from the file that --built writes."""
    import numpy as np
    shapes = {}
    for key, shape in built["shapes"].items():
        points, corners = (np.frombuffer(base64.b64decode(shape[name]), kind).reshape(-1, 3)
                           for name, kind in (("positions", "<f4"), ("indices", "<u4")))
        shapes[key] = points.astype(float), corners.astype(np.int64)
    found = {}
    for body in built["bodies"]:
        points, corners = shapes[body["shape"]]
        move = np.array(body["matrix"]).reshape(4, 4).T
        found[body["id"].split("#", 1)[1]] = points @ move[:3, :3].T + move[:3, 3], corners
    return found


def distances(meshes):
    """The least distance of each pair of bodies that stand within NEAR of each other, 0 where they meet."""
    import fcl
    import numpy as np
    solid = {}
    for name, (points, corners) in meshes.items():
        mesh = fcl.BVHModel()
        mesh.beginModel(len(corners), len(points))
        mesh.addSubModel(points, corners)
        mesh.endModel()
        solid[name] = fcl.CollisionObject(mesh), points.min(0), points.max(0)
    names, found = sorted(solid), {}
    for i, one in enumerate(names):
        for two in names[i + 1:]:
            a, b = solid[one], solid[two]
            if np.linalg.norm(np.maximum(np.maximum(a[1] - b[2], b[1] - a[2]), 0)) > NEAR:
                continue
            gap = fcl.distance(a[0], b[0], fcl.DistanceRequest(), fcl.DistanceResult())
            if gap <= NEAR:
                found[one, two] = max(gap, 0.0)
    return found


def reached(names, touching, start=START):
    """The bodies that a chain of contacts joins to start."""
    joined = {name: set() for name in names}
    for one, two in touching:
        joined[one].add(two)
        joined[two].add(one)
    seen, todo = {start}, [start]
    while todo:
        for name in joined[todo.pop()] - seen:
            seen.add(name)
            todo.append(name)
    return seen


def findings(names, gaps, listed):
    """Faults, then new contacts, one line each."""
    touching = {pair for pair, gap in gaps.items() if gap <= TOUCH}
    held_apart = listed["held apart"]
    loose = set(names) - reached(names, touching)
    faults = [f"held by nothing: {name}" + "".join(f", {gap:.2f} mm from {(set(pair) - {name}).pop()}" for pair, gap in
              sorted(((p, g) for p, g in gaps.items() if name in p), key=lambda item: item[1])[:1])
              for name in sorted(loose - set(held_apart))]
    faults += [f"listed as held apart, but it is joined on: {name}" for name in sorted(set(held_apart) - loose)]
    expected = {tuple(pair.split(" | ")) for pair in listed["contacts"]}
    faults += [f"no longer touching: {one} and {two}, " + (f"{gaps[one, two]:.2f} mm apart" if (one, two) in gaps else "far apart or gone")
               for one, two in sorted(expected - touching)]
    return faults, [f"new contact: {one} and {two}" for one, two in sorted(touching - expected)]


def main():
    listed = json.loads(LIST.read_text(encoding="utf-8")) if LIST.exists() else {"held apart": {}, "contacts": []}
    with tempfile.TemporaryDirectory(dir=paths.SCRATCH) as folder:
        built = pathlib.Path(folder) / "built.json"
        paths.cad(paths.PROJECT, "--built", built)
        meshes = bodies(json.loads(built.read_text(encoding="utf-8")))
    gaps = distances(meshes)
    if "--record" in sys.argv:
        listed["contacts"] = [f"{one} | {two}" for (one, two), gap in sorted(gaps.items()) if gap <= TOUCH]
        LIST.write_text(json.dumps(listed, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    faults, new = findings(meshes, gaps, listed)
    print(*faults, *new, sep="\n")
    print(f"{len(meshes)} bodies, {sum(gap <= TOUCH for gap in gaps.values())} contacts, {len(listed['held apart'])} held apart for a stated reason, {len(faults)} faults")
    return bool(faults)


if __name__ == "__main__":
    sys.exit(main())
