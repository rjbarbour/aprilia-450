#!/usr/bin/env python3
"""List the parts of an engine model that touch, and report every part that touches nothing.

    python3 model/checks/contacts.py record NAME [PROJECT FOLDER]   measure a model and write its record, about ten minutes
    python3 model/checks/contacts.py check [NAME ...]               judge the records, all of them if none is named

A model's record is model/contacts/NAME.json, and the exceptions and required contacts for it are in
model/contacts/NAME.expected.json; model/README.md describes both. Measuring needs the 3D Builds command
(see model/README.md). Judging needs only Python, so tools/checks.sh does it on every pull request, and
fails if the model has changed since its record was made.

Two parts touch when the gap between them, as drawn, is TOUCH or less. That takes in parts that run in one
another with an oil film. It does not show that a part is fastened, and it is taken in one position only.

Exit code: 0 nothing unexpected; 1 a fault, or a record that is out of date; 2 a file cannot be read.
"""
import base64
import concurrent.futures
import hashlib
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths

TOUCH = 0.06    # mm. The model's running fits leave up to 0.05 mm; the next gap up is 0.09 mm
NEAR = 1.0      # mm, the largest gap recorded
FINE = 0.02     # mm. A shape meshed more coarsely than this is meshed again by itself, which brings it to 0.01 mm
SEAL = "rubber"  # a part with this in its material seals a joint but does not hold it together
RECORDS = paths.MODEL / "contacts"


class Problem(Exception):
    """A file or a measurement is missing or is not in the form this script can read."""


def sources(project):
    """A checksum for each file that draws the model, leaving out blank lines and lines that are only a comment."""
    found = {}
    for path in sorted([*project.glob("*.part.txt"), *project.glob("*.asm.txt")]):
        lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
        kept = "\n".join(line for line in lines if line and not line.startswith("//"))
        found[path.name] = hashlib.sha256(kept.encode()).hexdigest()[:16]
    return found


def name_of(body):
    return body["id"].split("#", 1)[1]


def built(project, folder):
    """The meshes of a model, in the form the command's --built option writes."""
    file = pathlib.Path(folder) / "all.json"
    printed = paths.cad(project, "--fine", "--built", file)
    if not file.exists():
        raise Problem(f"the 3D Builds command wrote no meshes: {printed[-1500:]}")
    found = json.loads(file.read_text(encoding="utf-8"))
    if found.get("format") != "built 1":
        raise Problem(f"the 3D Builds command wrote meshes in a form this script does not know: {found.get('format')!r}")
    return found


def drawn_by(project, body):
    """The line that draws a body, and the part file it names, with any size that its assembly hands on written as a number."""
    *groups, name = body.split(".")
    assembly = "main.asm"
    for step in [*groups, name]:
        text = (project / f"{assembly}.txt").read_text(encoding="utf-8")
        line = re.search(rf'^\s*use {step} = (?:part|assembly)\("([^"]+)"(.*)\)', text, re.M)
        if not line:
            raise Problem(f"{assembly}.txt has no line that draws {step}, of {body}")
        given = dict(re.findall(r"^\s*param (\w+): \w+ = (-?[\d.]+)", text, re.M))
        assembly, sizes = line[1], re.sub(r"(?<=: )[A-Za-z_]\w*", lambda word: given.get(word[0], word[0]), line[2])
    return f'  use {name} = part("{assembly}"{sizes})', assembly


def volumes(project):
    """The volume of each body as the command prints it, to the nearest mm3. It prints none when it writes meshes."""
    return dict(re.findall(r'^\s*"([^"]+)": about .*?, ([\d.,]+) mm3', paths.cad(project), re.M))


def fine_shape(project, folder, body, shape):
    """One body's shape, meshed from a model that holds only that body: the whole model takes minutes for each.

    The command names a shape by its contents, so the name shows that the body drawn alone is the one in the model, and
    a mesh kept from an earlier run can be used again. The two case halves sometimes get another name in the whole model
    although their files are the same, so a shape with another name has to have the same volume as the one in the model.
    """
    kept = paths.SCRATCH / "fine" / (re.sub(r"\W", "-", shape) + ".json")
    if kept.exists():
        return json.loads(kept.read_text(encoding="utf-8"))
    line, part = drawn_by(project, body)
    small = pathlib.Path(tempfile.mkdtemp(dir=folder))
    shutil.copy(project / f"{part}.txt", small)
    (small / "main.asm.txt").write_text(f'partdown 2\nassembly "{body}" {{\n{line}\n}}\n', encoding="utf-8")
    alone = built(small, small)["shapes"]
    if len(alone) != 1 or shape not in alone and [volumes(project).get(body)] != list(volumes(small).values()):
        raise Problem(f"{body} drawn alone is not the shape that it has in the model")
    kept.parent.mkdir(exist_ok=True)
    unfinished = small / "shape.json"
    found = next(iter(alone.values()))
    unfinished.write_text(json.dumps(found), encoding="utf-8")
    unfinished.rename(kept)
    return found


def meshes(project):
    """Every body as (name, material, points in the engine's axes, triangles)."""
    import numpy
    with tempfile.TemporaryDirectory(dir=paths.SCRATCH) as folder:
        whole = built(project, folder)
        shapes = whole["shapes"]
        coarse = {body["shape"]: name_of(body) for body in whole["bodies"] if shapes[body["shape"]]["tolerance"] > FINE}
        # Each run of the command works in one process, so a few run side by side
        with concurrent.futures.ThreadPoolExecutor(max(1, (os.cpu_count() or 1) - 1)) as pool:
            shapes.update(zip(coarse, pool.map(lambda one: fine_shape(project, folder, one[1], one[0]), coarse.items())))
    still = [name for shape, name in coarse.items() if shapes[shape]["tolerance"] > FINE]
    if still:
        raise Problem(f"these parts could not be meshed to {FINE} mm: {', '.join(still)}")
    found = []
    for body in whole["bodies"]:
        shape = shapes[body["shape"]]
        points = numpy.frombuffer(base64.b64decode(shape["positions"]), "<f4").reshape(-1, 3).astype(float)
        triangles = numpy.frombuffer(base64.b64decode(shape["indices"]), "<u4").reshape(-1, 3)
        place = numpy.array(body["matrix"], float).reshape(4, 4).T
        found.append((name_of(body), body["material"], points @ place[:3, :3].T + place[:3, 3], triangles))
    return found


def distances(bodies):
    """The least gap of each pair that comes within NEAR, and for each part that touches nothing, of its nearest part."""
    import fcl
    import numpy
    solids = []
    for name, _, points, triangles in bodies:
        mesh = fcl.BVHModel()
        mesh.beginModel(len(points), len(triangles))
        mesh.addSubModel(points, triangles)
        mesh.endModel()
        solids.append((name, fcl.CollisionObject(mesh), points.min(0), points.max(0)))

    def apart(one, other):
        """The gap between the boxes round two parts, which the gap between the parts cannot be less than."""
        return float(numpy.linalg.norm(numpy.maximum(numpy.maximum(one[2] - other[3], other[2] - one[3]), 0)))

    def gap(one, other):
        return round(max(fcl.distance(one[1], other[1], fcl.DistanceRequest(), fcl.DistanceResult()), 0.0), 2)

    gaps, touching = {}, set()
    for index, one in enumerate(solids):
        for other in solids[index + 1:]:
            if apart(one, other) <= NEAR and (least := gap(one, other)) <= NEAR:
                gaps[pair(one[0], other[0])] = least
                if least <= TOUCH:
                    touching |= {one[0], other[0]}
    nearest = {}
    for one in solids:
        if one[0] in touching:
            continue
        best = None
        for other in sorted((other for other in solids if other is not one), key=lambda other: apart(one, other)):
            if best and apart(one, other) >= best[1]:
                break
            least = gap(one, other)
            if not best or least < best[1]:
                best = (other[0], least)
        nearest[one[0]] = list(best) if best else None
    return gaps, nearest


def pair(one, other):
    return " | ".join(sorted((one, other)))


def record(project):
    """Measure a copy, because a build writes its meshes beside the files it reads."""
    with tempfile.TemporaryDirectory(dir=paths.SCRATCH) as folder:
        copy = pathlib.Path(folder) / "project"
        shutil.copytree(project, copy, ignore=shutil.ignore_patterns("*.mesh.txt", "*.stress.txt", "*.test.txt", "*.tab.txt"))
        bodies = meshes(copy)
        drawn = sources(copy)
    gaps, nearest = distances(bodies)
    return {"project": os.path.relpath(project, paths.REPO), "touch": TOUCH, "parts": {body[0]: body[1] for body in bodies},
            "gaps": dict(sorted(gaps.items())), "nearest": nearest, "sources": drawn}


def written(found):
    """The record as JSON with one part, gap or file a line, so that a change to it can be read."""
    def block(value):
        if not isinstance(value, dict) or not value:
            return json.dumps(value)
        return "{\n" + ",\n".join(f"  {json.dumps(name)}: {json.dumps(item)}" for name, item in value.items()) + "\n }"
    return "{\n" + ",\n".join(f" {json.dumps(name)}: {block(value)}" for name, value in found.items()) + "\n}\n"


def groups(parts, contacts):
    """The parts in groups that touch one another, directly or through other parts. The largest group comes first."""
    joined = {part: set() for part in parts}
    for one, other in contacts:
        if one in joined and other in joined:
            joined[one].add(other)
            joined[other].add(one)
    found, seen = [], set()
    for part in parts:
        if part in seen:
            continue
        group, waiting = set(), [part]
        while waiting:
            this = waiting.pop()
            if this not in group:
                group.add(this)
                waiting += joined[this] - group
        seen |= group
        found.append(sorted(group))
    return sorted(found, key=len, reverse=True)


def loose(found):
    """Each group of parts that is not joined to the rest of the engine: (how, the parts in it).

    how is "nothing" if no contact joins it, and "seals only" if the joint is made by rubber alone.
    """
    contacts = [name.split(" | ") for name, gap in found["gaps"].items() if gap <= found["touch"]]
    apart = groups(found["parts"], contacts)[1:]
    away = {part for group in apart for part in group}
    solid = [part for part, material in found["parts"].items() if SEAL not in material.lower() and part not in away]
    sealed = groups(solid, contacts)[1:]
    return [("nothing", group) for group in apart] + [("seals only", group) for group in sealed]


def listed(expected, parts):
    """Check the form of the exceptions and required contacts, so that a slip in the file cannot hide a fault."""
    for entry in expected["loose"]:
        if entry["joined_by"] not in ("nothing", "seals only") or not entry["reason"].strip():
            raise Problem(f"an exception needs joined_by, nothing or seals only, and a reason: {entry}")
    for entry in expected["must_touch"]:
        if len(entry["parts"]) != 2 or not entry["reason"].strip():
            raise Problem(f"a required contact needs two parts and a reason: {entry}")
    for entry in expected.get("keep_clear", []):
        if not entry["part"] or not entry["reason"].strip():
            raise Problem(f"a moving part needs its name, the parts it may run near and a reason: {entry}")
    named = {part for kind in ("loose", "must_touch") for entry in expected[kind] for part in entry["parts"]}
    named |= {part for entry in expected.get("keep_clear", []) for part in [entry["part"], *entry["may_near"]]}
    return sorted(named - set(parts))


def judge(found, expected, now):
    """(faults, known faults and deliberate gaps), a line each. now is the checksums of the model's files as they are."""
    faults, known = [], []
    stale = sorted(name for name in {**found["sources"], **now} if found["sources"].get(name) != now.get(name))
    if stale:
        faults.append(f"the model has changed since it was measured ({', '.join(stale)}): record it again")
    faults += [f"the exceptions file names {part}, which is not in the model" for part in listed(expected, found["parts"])]

    allowed = {(entry["joined_by"], tuple(sorted(entry["parts"]))): entry["reason"] for entry in expected["loose"]}
    for how, group in loose(found):
        if len(group) == 1 and how == "nothing":
            nearest = found["nearest"].get(group[0])
            line = f"{group[0]} touches nothing" + (f"; the nearest part is {nearest[0]}, {nearest[1]:g} mm away" if nearest else "")
        else:
            line = f"{', '.join(group)}: joined to the rest of the engine by {how}"
        reason = allowed.pop((how, tuple(group)), None)
        if reason:
            known.append(f"{line}. {reason}")
        else:
            faults.append(line)
    faults += [f"the exception for {', '.join(group)} (joined by {how}) no longer applies: remove it" for how, group in allowed]

    for entry in expected["must_touch"]:
        gap = found["gaps"].get(pair(*entry["parts"]))
        line = f"{entry['parts'][0]} should touch {entry['parts'][1]}: the gap is {f'over {NEAR:g}' if gap is None else f'{gap:g}'} mm"
        if gap is not None and gap <= found["touch"]:
            if "fault" in entry:
                faults.append(f"{' and '.join(entry['parts'])} now touch: remove the \"fault\" from their entry")
        elif "fault" in entry:
            known.append(f"{line}. {entry['fault']}")
        else:
            faults.append(line)

    for entry in expected.get("keep_clear", []):
        allowed_near = {pair(entry["part"], other) for other in entry["may_near"]}
        for names, gap in found["gaps"].items():
            if entry["part"] in names.split(" | ") and names not in allowed_near:
                faults.append(f"{names} are {gap:g} mm apart, and a moving part should clear it by more than {NEAR:g} mm")
    return faults, known


def read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as problem:
        raise Problem(f"cannot read {path}: {problem}") from problem


def check(name):
    found = read(RECORDS / f"{name}.json")
    try:
        faults, known = judge(found, read(RECORDS / f"{name}.expected.json"), sources(paths.REPO / found["project"]))
    except KeyError as problem:
        raise Problem(f"the record or the exceptions of {name} lack {problem}") from problem
    touching = sum(gap <= found["touch"] for gap in found["gaps"].values())
    print(f"{name}: {len(found['parts'])} parts, {touching} contacts, {len(known)} listed exceptions, {len(faults)} faults")
    for line in known:
        print(f"  listed: {line}")
    for line in faults:
        print(f"  FAULT: {line}")
    return not faults


def main(arguments):
    try:
        if len(arguments) in (2, 3) and arguments[0] == "record":
            project = pathlib.Path(arguments[2]).resolve() if len(arguments) == 3 else paths.PROJECT
            RECORDS.mkdir(exist_ok=True)
            (RECORDS / f"{arguments[1]}.json").write_text(written(record(project)), encoding="utf-8")
            expected = RECORDS / f"{arguments[1]}.expected.json"
            if not expected.exists():
                expected.write_text('{\n "loose": [],\n "must_touch": []\n}\n', encoding="utf-8")
            return 0 if check(arguments[1]) else 1
        if arguments and arguments[0] == "check":
            names = arguments[1:] or sorted(path.stem for path in RECORDS.glob("*.json") if not path.name.endswith(".expected.json"))
            if not names:
                raise Problem(f"there are no records in {RECORDS}")
            return 0 if all([check(name) for name in names]) else 1
    except Problem as problem:
        print(problem)
        return 2
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
