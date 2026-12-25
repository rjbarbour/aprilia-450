#!/usr/bin/env python3
"""Compare the model's external interface with the agreed one.

    python3 tools/interface/check_interface.py                  mounts, shafts and ports
    python3 tools/interface/check_interface.py --frame FILE     and a frame-clearance finding

Standard library only. The agreed figures come from section 6 of
docs/reference/engine-reference-data.md, the model's from model/source/. This file
holds only where to look and how much difference to accept. See README.md beside it.

Exit code: 0 all agree; 1 the model differs from the agreed interface, or a file cannot
be read; 2 the interface agrees but the frame finding has an overlap, a gap too small to
settle, or was measured on another version of the model.
"""
import argparse
import ast
import math
import operator
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
REFERENCE = "docs/reference/engine-reference-data.md"

# Accepted difference in mm. Assumed: the reference data gives no accuracy for the scan.
POSITION = 0.5
DIAMETER = 0.2

# Names that several files define. Each must have the value case_left.part gives it.
SHARED = ["deck", "af", "ar", "pivot_y", "pivot_z", "rear_y", "rear_z", "top_y", "top_z",
          "out_y", "out_z"]
GENERATORS = ["cases.py", "asm.py"]   # the current ones; the others are historical


class Problem(Exception):
    """An input is missing or is not in the form this script can read."""


# --- Reading Partdown: only the few forms the interface features use ---

OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
             ast.Div: operator.truediv}
FUNCTIONS = {"sin": lambda a: math.sin(math.radians(a)),
             "cos": lambda a: math.cos(math.radians(a))}


def evaluate(text, names):
    """The value of a number, a name, or arithmetic on them. Angles are in degrees."""
    def value(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return float(node.value)
        if isinstance(node, ast.Name) and node.id in names:
            return names[node.id]
        if isinstance(node, ast.List):
            return [value(item) for item in node.elts]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -value(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](value(node.left), value(node.right))
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in FUNCTIONS and len(node.args) == 1):
            return FUNCTIONS[node.func.id](value(node.args[0]))
        raise Problem(f"cannot work out {text!r}")
    try:
        return value(ast.parse(re.sub(r"\bdeg\b", "", text).strip(), mode="eval").body)
    except SyntaxError:
        raise Problem(f"cannot work out {text!r}") from None


class File:
    """One Partdown file: its named values and the features asked for by name."""

    def __init__(self, source, name):
        self.name = name
        path = source / f"{name}.txt"
        if not path.exists():
            raise Problem(f"{path.name} does not exist")
        self.text = re.sub(r"//.*", "", path.read_text(encoding="utf-8"))
        self.names = {}
        for let, param, expression in re.findall(
                r"^\s*(?:let (\w+)|param (\w+): \w+) = (.+?)(?: in .*)?$", self.text, re.M):
            try:
                self.names[let or param] = evaluate(expression, self.names)
            except Problem:
                pass   # a shape or text, not a number; using it later is reported

    def find(self, pattern, what):
        found = re.findall(r"^\s*" + pattern, self.text, re.M)
        if len(found) != 1:
            raise Problem(f"{self.name}: expected one {what}, found {len(found)}")
        return found[0]

    def value(self, text):
        try:
            return evaluate(text, self.names)
        except Problem as problem:
            raise Problem(f"{self.name}: {problem}") from None

    def frame(self, name):
        """A frame as its origin and its x, y and z directions."""
        origin, z, x = self.find(
            rf"frame {name} = place\(origin: (\[.*?\]), z: (\[.*?\]), x: (\[.*?\])\)",
            f"frame {name}")
        return axes(self.value(origin), self.value(z), self.value(x))

    def line_across(self, name):
        """Where a frame that runs straight across the engine stands: its y and z."""
        origin, x, _, z = self.frame(name)
        if (origin[0], z, x) != (0, [1, 0, 0], [0, 1, 0]):
            raise Problem(f"{self.name}: frame {name} does not run straight across from the centre")
        return origin[1:]

    def bore(self, name):
        """A straight hole along X: its centre (y, z) and diameter."""
        along, diameter = self.find(
            rf"{name} = cut\(along: (\[\[.*?\]\]), d: ([^)]+)\)", f"bore {name}")
        start, end = self.value(along)
        if start[1:] != end[1:]:
            raise Problem(f"{self.name}: bore {name} does not run straight across")
        return start[1], start[2], self.value(diameter)

    def slab(self, sketch, feature):
        """The X range of an extrusion or pocket drawn on a yz plane."""
        plane = self.find(rf"sketch {sketch} on yz(?:\(([^)]*)\))? \{{", f"sketch {sketch}")
        kind, size, down = self.find(
            rf"{feature} = (cut|extrude)\({sketch}, (?:depth: )?([^,)]+)(, down: true)?\)",
            f"feature {feature}")
        start = self.value(plane or "0")
        size = self.value(size)
        return sorted((start, start - size if kind == "cut" or down else start + size))


# --- Frames: placing one part on another ---

def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def unit(v):
    length = math.sqrt(sum(c * c for c in v))
    return [c / length for c in v]


def axes(origin, z, x):
    z = unit(z)
    y = unit(cross(z, x))
    return origin, cross(y, z), y, z


def place(frame, point):
    origin, *directions = frame
    return [origin[i] + sum(p * d[i] for p, d in zip(point, directions)) for i in range(3)]


# --- The two sides of the comparison ---

def section_table(text):
    """Section 6 of the reference data: {first word or port name: its cells as numbers}."""
    section = re.search(r"^## 6\..*?(?=^## |\Z)", text, re.M | re.S)
    if not section:
        raise Problem(f"{REFERENCE}: section 6 not found")
    rows = {}
    for line in section[0].splitlines():
        cells = [c.strip().replace("−", "-") for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 6 and cells[0] and set(cells[0]) != {"-"}:
            rows[cells[0]] = cells[1:]
    return rows


def agreed(text):
    """The agreed figures, from the reference table."""
    rows, figures = section_table(text), {}
    for key, start in {"A": "A:", "B": "B:", "D": "D:", "output": "Output shaft",
                       "shifter": "Shifter shaft", "inlet front": "Inlet, front",
                       "inlet rear": "Inlet, rear", "exhaust front": "Exhaust, front",
                       "exhaust rear": "Exhaust, rear"}.items():
        found = [cells for name, cells in rows.items() if name.startswith(start)]
        if len(found) != 1:
            raise Problem(f"{REFERENCE}, section 6: expected one row starting {start!r}, "
                          f"found {len(found)}")
        across, aft, up, hole, _ = found[0]
        try:
            figures[key] = [float(across.lstrip("±+")), float(aft), float(up), float(hole)]
        except ValueError:
            raise Problem(f"{REFERENCE}, section 6: cannot read the row {start!r}") from None
    return figures


UPRIGHT = "place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])"
ALONG_X = "place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])"

# The placements the figures below rely on. An offset or a changed size here would move a
# feature without changing the file that draws it, so the script stops if one is different.
PLACEMENTS = {
    "main.asm": ["joint case_joint = fixed(case_left.world_fix, case_right.joint_face, same_way: true)",
                 "joint front_in = fixed(case_left.front_deck, front.barrel.base, same_way: true)",
                 "joint rear_in = fixed(case_left.rear_deck, rear.barrel.base, same_way: true)",
                 "joint gearbox_in = fixed(case_left.world_fix, gearbox.world, same_way: true)",
                 "joint covers_in = fixed(case_left.world_fix, covers.world, same_way: true)",
                 'use case_left = part("case_left.part")', 'use case_right = part("case_right.part")'],
    # "hand" puts the chain guide and tensioner on one side or the other; it moves no interface feature
    "front_cylinder.asm": ['use barrel = part("barrel.part", hand: 1)', 'use head = part("head.part", hand: 1)',
                           "joint barrel_on = fixed(world, barrel.base, same_way: true)"],
    "rear_cylinder.asm": ['use barrel = part("barrel.part", hand: -1)', 'use head = part("head.part", hand: -1)',
                          "joint barrel_on = fixed(world, barrel.base, same_way: true)"],
    "gearbox.asm": ['use output_shaft = part("output_shaft.part")',
                    'use selector_shaft = part("selector_shaft.part")',
                    "joint selector_shaft_in = fixed(selector_axis, selector_shaft.axis, same_way: true)"],
    "covers_guards.asm": ['use mount_spacer = part("mount_spacer.part")',
                          "joint spacer_in = fixed(top_mount, mount_spacer.axis, same_way: true)"],
    # The frames those joints attach to
    "case_left.part": [f"frame world_fix = {UPRIGHT}"],
    "case_right.part": [f"frame joint_face = {UPRIGHT}"],
    "barrel.part": [f"frame base = {UPRIGHT}",
                    "frame top = place(origin: [0, 0, height], z: [0, 0, 1], x: [1, 0, 0])"],
    "head.part": [f"frame base = {UPRIGHT}"],
    "selector_shaft.part": [f"frame axis = {ALONG_X}"],
    "output_shaft.part": [f"frame axis = {ALONG_X}"],
    "mount_spacer.part": [f"frame axis = {ALONG_X}"],
}


def modelled(source):
    """The same figures from the model, in the model's axes, as (key, where, figures).

    A figure of None is one the model does not draw.
    """
    for name, lines in PLACEMENTS.items():
        present = {line.strip() for line in File(source, name).text.splitlines()}
        for line in lines:
            if line not in present:
                raise Problem(f"{name}: expected the line {line!r}")
    results = []
    left, right = File(source, "case_left.part"), File(source, "case_right.part")
    for case, side, inner in ((left, "left case", min), (right, "right case", max)):
        # The mount faces: pockets leave the inner end, the added lug ends at its outer face
        outer = max if inner is min else min
        for key, bore, sketch, feature, end in (
                ("A", "pivot_bore", "pivot_relief", "pivot_faces", inner),
                ("B", "rear_bore", "rear_lug_plan", "rear_lug_faces", inner),
                ("D", "top_bore", "lug_plan", "top_lug", outer)):
            y, z, diameter = case.bore(bore)
            results.append((key, side, [end(case.slab(sketch, feature)), y, z, diameter]))

    covers, spacer = File(source, "covers_guards.asm"), File(source, "mount_spacer.part")
    hole = float(spacer.find(r"sketch plan on yz \{ t = circle\(d: \S+\) - circle\(d: (\S+)\) \}",
                             "spacer section"))
    results.append(("D", "mount spacer", [None, *covers.line_across("top_mount"), hole]))

    gearbox, shaft = File(source, "gearbox.asm"), File(source, "output_shaft.part")
    gearbox.find(r"joint output_turn = revolute\(out_axis, output_shaft\.axis, same_way: true, "
                 r"follows: main_turn, ratio: [-\w.]+, at: \S+ deg\)\s*$",
                 "output shaft joint without an offset")
    y, z = gearbox.line_across("out_axis")
    results.append(("output", "output shaft", [shaft.slab("left", "left_end")[1], y, z, None]))
    # The shaft is a turned outline, [[x, radius], ...], whose last two corners are its outer end
    outline = File(source, "selector_shaft.part")
    corners = outline.value(outline.find(r"sketch half on xy \{ profile = polygon\((\[\[.*?\]\])\) \}", "shaft outline"))
    if corners[-1][0] != corners[-2][0]:
        raise Problem("selector_shaft.part: the outline no longer ends with the shaft's outer end")
    (_, y, z), _, _, along = gearbox.frame("selector_axis")
    if along != [1, 0, 0]:
        raise Problem("gearbox.asm: frame selector_axis does not run straight across")
    results.append(("shifter", "selector shaft", [corners[-1][0], y, z, 2 * corners[-2][1]]))

    head = File(source, "head.part")
    height = File(source, "barrel.part").value("height")
    for end in ("front", "rear"):
        cylinder = File(source, f"{end}_cylinder.asm")
        lift = cylinder.find(r"joint head_on = fixed\(barrel\.top, head\.base, same_way: true, "
                             r"offset_a: place\(origin: \[0, 0, ([^\]]+)\], z: \[0, 0, 1\]\)\)",
                             "head joint")
        deck = left.frame(f"{end}_deck")
        for port, size in (("inlet", "inlet_d"), ("exhaust", "exhaust_d")):
            x, y, z = head.frame(f"{port}_face")[0]
            point = place(deck, [x, y, z + height + cylinder.value(lift)])
            results.append((f"{port} {end}", f"{end} head", [*point, head.value(size)]))
    return results


NAMES = {"A": "Swingarm pivot", "B": "Lower rear mount", "D": "Upper mount",
         "output": "Output shaft end", "shifter": "Shifter shaft end",
         "inlet front": "Front inlet face", "inlet rear": "Rear inlet face",
         "exhaust front": "Front exhaust face", "exhaust rear": "Rear exhaust face"}


def compare(reference, model):
    """Every figure on both sides: (feature, where, figure, agreed, model, limit, passes).

    Aft and up are taken from the left case's pivot bore, as the scan's are from the
    pivot, so moving the crank and all the mounts together is not a difference.
    """
    lines = []
    datum = next(figures for key, _, figures in model if key == "A")
    for key, where, (across, y, z, hole) in model:
        want = reference[key]
        if key in "ABD" and across is not None:   # the table gives both sides as one figure
            across = across if where == "left case" else -across
        got = [across, y - datum[1], z - datum[2], hole]
        for figure, a, b in zip(("across", "aft", "up", "hole"), want, got):
            if b is not None:
                limit = DIAMETER if figure == "hole" else POSITION
                lines.append((NAMES[key], where, figure, a, b, limit,
                              abs(a - b) <= limit + 1e-9))
    return lines


def copies(model):
    """Shared names whose value differs from the left case half's."""
    master = File(model / "source", "case_left.part").names
    missing = [name for name in SHARED if name not in master]
    if missing:
        raise Problem(f"case_left.part does not define {', '.join(missing)}")
    files = sorted((model / "source").glob("*.txt"))
    files += [model / "generators" / name for name in GENERATORS]
    count, faults = 0, []
    for path in files:
        if not path.exists():
            raise Problem(f"{path.name} does not exist")
        text = re.sub(r"//.*", "", path.read_text(encoding="utf-8"))
        for name, expression in re.findall(
                r"^\s*(?:let|param) (\w+)(?:: \w+)? = (.+?)(?: in .*)?$", text, re.M):
            if name in SHARED:
                count += 1
                try:
                    value = evaluate(expression, master)
                except Problem as problem:
                    raise Problem(f"{path.name}: {name}: {problem}") from None
                if abs(value - master[name]) > 1e-9:
                    faults.append(f"{path.name}: {name} is {value:g}, "
                                  f"case_left.part has {master[name]:g}")
    return count, faults


# --- A frame-clearance finding, as recorded on the review issue ---

def frame_finding(text, snapshot):
    """Read the finding's clearance table: (notes, [(where, gap, verdict)])."""
    text = text.replace("−", "-")
    version = re.search(r"engine version `([^`]+)`", text)
    unsure = re.search(r"line up to about ([\d.]+) mm", text)
    table = re.search(r"^\| Where \| Gap \|.*\n\|[-| ]+\n((?:\|.*(?:\n|\Z))+)", text, re.M)
    if not (version and unsure and table):
        raise Problem("the frame finding needs an engine version, the line-up error "
                      "('line up to about N mm') and a table headed 'Where | Gap'")
    limit, results = float(unsure[1]), []
    for row in table[1].strip().splitlines():
        where, cell = [c.strip() for c in row.strip().strip("|").split("|")][:2]
        overlap = re.findall(r"(?<![\w.])-[\d.]+(?= mm)", cell)
        plain = re.fullmatch(r"(?:about )?([\d.]+) mm", cell)
        if overlap:
            gap = min(map(float, overlap))
        elif plain:
            gap = float(plain[1])
        else:
            raise Problem(f"cannot read the gap {cell!r} for {where!r}")
        verdict = "UNSETTLED" if abs(gap) <= limit else "OVERLAP" if gap < 0 else "clear"
        results.append((where, gap, verdict))
    stale = "" if version[1] == snapshot else (
        f"Measured on version {version[1]}, but model/ holds {snapshot}. "
        "The finding may not describe this model.")
    return limit, stale, results


def snapshot_version(readme):
    found = re.search(r"design at version `([^`]+)`", readme)
    if not found:
        raise Problem("model/README.md does not give the snapshot's version")
    return found[1]


def main(arguments=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--frame", metavar="FILE",
                        help="a frame-clearance finding in Markdown, or - for standard input")
    options = parser.parse_args(arguments)
    try:
        lines = compare(agreed((root / REFERENCE).read_text(encoding="utf-8")),
                        modelled(root / "model/source"))
        count, faults = copies(root / "model")
        finding = None
        if options.frame:
            text = (sys.stdin.read() if options.frame == "-"
                    else pathlib.Path(options.frame).read_text(encoding="utf-8"))
            finding = frame_finding(text, snapshot_version(
                (root / "model/README.md").read_text(encoding="utf-8")))
    except (Problem, OSError) as problem:
        print(f"Cannot check: {problem}", file=sys.stderr)
        return 1

    print("Model against the agreed interface (mm; aft and up from the swingarm pivot)\n")
    print(f"{'Feature':<20}{'Drawn in':<16}{'Figure':<8}{'Agreed':>8}{'Model':>9}{'Diff':>7}")
    for feature, where, figure, a, b, _, passes in lines:
        print(f"{feature:<20}{where:<16}{figure:<8}{a:>8.1f}{b:>9.2f}{b - a:>+7.2f}"
              f"{'' if passes else '  DIFFERS'}")
    wrong = sum(not line[-1] for line in lines)
    print(f"\n{len(lines)} figures compared, {wrong} differ by more than {POSITION} mm "
          f"({DIAMETER} mm on a hole).")
    print(f"{count} copies of the shared dimensions read, {len(faults)} disagree.")
    for fault in faults:
        print(f"  {fault}")

    unsettled = False
    if finding:
        limit, stale, results = finding
        print(f"\nFrame clearances, as recorded (line-up error about {limit:g} mm)\n")
        for where, gap, verdict in results:
            print(f"{gap:>7.1f}  {verdict:<11}{where}")
        if stale:
            print(f"\n{stale}")
        unsettled = bool(stale) or any(verdict != "clear" for *_, verdict in results)
    return 1 if wrong or faults else 2 if unsettled else 0


if __name__ == "__main__":
    sys.exit(main())
