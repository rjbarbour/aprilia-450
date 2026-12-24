#!/usr/bin/env python3
"""Show whether two versions of the engine model measure the same.

    python3 model/checks/compare.py record FILE.json [PROJECT FOLDER]    measure a version (2 to 3 minutes)
    python3 model/checks/compare.py compare BEFORE.json AFTER.json       compare two records

A record holds each body's extents, volume and mass, the overlaps the build reports, and the least gaps
listed below: static ones as drawn, running ones at steps of crank angle. The running gaps are sampled,
so a clash between two steps is not seen. Measuring needs the 3D Builds command (see model/README.md);
comparing needs only Python.

Exit code of compare: 0 the same within the tolerances; 1 different; 2 a record cannot be read.
"""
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

# Accepted differences. Chosen to match how finely the command prints each figure.
EXTENT = 0.011      # mm, any side of a body's bounding box
VOLUME = 1.0        # mm3, or VOLUME_SHARE of the body if that is more
VOLUME_SHARE = 1e-5
MASS_SHARE = 1e-3   # of the body's mass, or 0.05 g if that is more
GAP = 0.011         # mm

T = "crank_train."
STATIC = {
    "front.injector": "rear.throttle rear.injector front.head rear.head front.cover rear.cover",
    "rear.injector": "front.throttle front.head rear.head front.cover rear.cover",
    "front.throttle": "rear.throttle front.head rear.head front.cover rear.cover covers.mount_spacer",
    "rear.throttle": "front.head rear.head front.cover rear.cover covers.mount_spacer lube.breather_union",
}
RUNNING = {T + "crank": f"case_left case_right {T}front_piston {T}rear_piston"}
for one, other in (("front", "rear"), ("rear", "front")):
    RUNNING[f"{T}{one}_rod"] = f"case_left case_right {other}.barrel {T}{other}_rod {T}{other}_cap {T}{other}_piston"
    RUNNING[f"{T}{one}_cap"] = f"case_left case_right {one}.barrel {other}.barrel"
    RUNNING[f"{T}{one}_bolt_a"] = f"case_left case_right {one}.barrel"
    RUNNING[f"{T}{one}_bolt_b"] = f"case_left case_right {one}.barrel"
    RUNNING[f"{T}{one}_piston"] = "case_left case_right"


def valves(cylinder):
    return {f"{cylinder}.{valve}_valve": f"{T}{cylinder}_piston" for valve in ("in_a", "in_b", "ex_a", "ex_b")}


# Crank angle (crank_train.spin) and the gaps to take there. The valves are nearest the pistons a few degrees
# either side of the overlap top dead centre: 49.9 degrees for the front cylinder, 332.9 for the rear.
POSES = [(0, {**STATIC, **RUNNING})] + [(angle, RUNNING) for angle in range(30, 360, 30)]
POSES += [(angle, valves("front")) for angle in (40, 45, 50, 55, 60)]
POSES += [(angle, valves("rear")) for angle in (323, 328, 333, 338, 343)]

BODY = re.compile(r'^"([^"]+)": about x (-?[\d.]+)\.\.(-?[\d.]+), y (-?[\d.]+)\.\.(-?[\d.]+), z (-?[\d.]+)\.\.(-?[\d.]+) mm, '
                  r"([\d.]+) mm3, ([\d.]+) (k?g)", re.M)


class Problem(Exception):
    """A measurement is missing or is not in the form this script can read."""


def bodies(printed):
    """Each body's six extents (mm), volume (mm3) and mass (g), from what a build printed."""
    found = {}
    for line in BODY.findall(printed):
        found[line[0]] = {"extents": [float(v) for v in line[1:7]], "volume": float(line[7]),
                          "mass": round(float(line[8]) * (1000 if line[9] == "kg" else 1), 3)}
    total = re.search(r"^(\d+) bod(?:y|ies), ", printed, re.M)
    if not total or int(total[1]) != len(found):
        raise Problem(f"the build names {len(found)} bodies but counts {total[1] if total else 'none'}:\n{printed[-1500:]}")
    return found


def overlaps(printed):
    return sorted(line.split(":")[0] for line in re.findall(r"^OVERLAP (.+)$", printed, re.M))


def gaps(printed, wanted):
    """The least gap of each pair in wanted, {body: "other other"}, from what the command printed."""
    found, body = {}, None
    for line in printed.splitlines():
        if start := re.match(r"Gaps from (\S+),", line):
            body = start[1]
        elif gap := re.match(r"GAP to (\S+) \(body \d+\): (-?[\d.]+) mm", line):
            found[f"{body} to {gap[1]}"] = float(gap[2])
    for name, others in wanted.items():
        for other in others.split():
            if f"{name} to {other}" not in found:
                raise Problem(f"no gap was measured from {name} to {other}:\n{printed[-1500:]}")
    return found


def sources(project):
    """A checksum for each file that draws the model."""
    files = sorted(project.glob("*.part.txt")) + sorted(project.glob("*.asm.txt"))
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in files}


def record(project):
    """Measure a copy, because a build writes its meshes beside the files it reads."""
    with tempfile.TemporaryDirectory(dir=paths.SCRATCH) as folder:
        copy = pathlib.Path(folder) / "project"
        shutil.copytree(project, copy, ignore=shutil.ignore_patterns("*.mesh.txt", "*.stress.txt", "*.test.txt", "*.tab.txt"))
        return measure(copy)


def measure(project):
    def pose(job):
        angle, wanted = job
        ask = [part for name, others in wanted.items() for part in ("--gap", f"{name}:{','.join(others.split())}")]
        return angle, gaps(paths.cad(project, "--pose", f"crank_train.spin={angle}", *ask), wanted)
    built = paths.cad(project)
    found = {"bodies": bodies(built), "overlaps": overlaps(built), "gaps": {}, "sources": sources(project)}
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        for angle, least in pool.map(pose, POSES):
            for pair, gap in least.items():
                found["gaps"][f"{pair}, crank at {angle}"] = gap
    return found


def written(found):
    """The record as JSON with one body or gap a line, so that two records can also be read side by side."""
    def block(items):
        return "{\n" + ",\n".join(f"  {json.dumps(name)}: {json.dumps(value)}" for name, value in items.items()) + "\n }"
    return ('{\n "bodies": ' + block(found["bodies"]) + ',\n "overlaps": ' + json.dumps(found["overlaps"])
            + ',\n "gaps": ' + block(found["gaps"]) + ',\n "sources": ' + block(found["sources"]) + "\n}\n")


def differences(before, after):
    """Every difference beyond the tolerances, one line each."""
    lines = []
    for what, one, two in (("only before", before, after), ("only after", after, before)):
        for kind in ("bodies", "gaps"):
            lines += [f"{what}: {kind[:-1] if kind == 'gaps' else 'body'} {name}" for name in one[kind] if name not in two[kind]]
        lines += [f"{what}: overlap {pair}" for pair in one["overlaps"] if pair not in two["overlaps"]]
    for name, old in before["bodies"].items():
        new = after["bodies"].get(name)
        if not new:
            continue
        moved = max(abs(a - b) for a, b in zip(old["extents"], new["extents"]))
        if moved > EXTENT:
            lines.append(f"{name}: extents differ by up to {moved:.2f} mm")
        for figure, unit, allowed in (("volume", "mm3", max(VOLUME, VOLUME_SHARE * old["volume"])),
                                      ("mass", "g", max(0.05, MASS_SHARE * old["mass"]))):
            if abs(old[figure] - new[figure]) > allowed:
                lines.append(f"{name}: {figure} {old[figure]:g} before, {new[figure]:g} {unit} after")
    for name, old in before["gaps"].items():
        new = after["gaps"].get(name)
        if new is not None and abs(old - new) > GAP:
            lines.append(f"gap {name}: {old:g} before, {new:g} mm after")
    return lines


def main(arguments):
    if len(arguments) in (2, 3) and arguments[0] == "record":
        project = pathlib.Path(arguments[2]).resolve() if len(arguments) == 3 else paths.PROJECT
        try:
            found = record(project)
        except Problem as problem:
            print(problem)
            return 2
        pathlib.Path(arguments[1]).write_text(written(found), encoding="utf-8")
        print(f"{len(found['bodies'])} bodies, {len(found['gaps'])} gaps, {len(found['overlaps'])} overlaps")
        return 0
    if len(arguments) == 3 and arguments[0] == "compare":
        try:
            before, after = (json.loads(pathlib.Path(name).read_text(encoding="utf-8")) for name in arguments[1:])
            lines = differences(before, after)
        except (OSError, ValueError, KeyError) as problem:
            print(f"cannot compare: {problem!r}")
            return 2
        changed = [name for name in sorted({**before["sources"], **after["sources"]})
                   if before["sources"].get(name) != after["sources"].get(name)]
        for name, held in (("before", before), ("after", after)):
            print(f"{name + ':':8}{len(held['bodies'])} bodies, {sum(b['mass'] for b in held['bodies'].values()) / 1000:.3f} kg, "
                  f"{len(held['gaps'])} gaps, {len(held['overlaps'])} overlaps")
        print("source files that differ: " + (", ".join(changed) or "none"))
        print("\n".join(lines) or "The two versions measure the same.")
        return 1 if lines else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
