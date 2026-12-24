"""Sizes of the original engine for the sums in this folder, read from its 3D model's source in model/original.

They are read there so that they are defined once. Their evidence status is in model/original/dimensions.csv; a size that
stands only in a part template or in the assembly is a drawing choice (assumed).
"""
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "model/original"))
import generate  # noqa: E402
import parts  # noqa: E402

SOURCE = (ROOT / "model/original/generate.py").read_text(encoding="utf-8")


def sizes(added=0):
    """Every named size of the engine, with `added` g of weight on the flywheel's rim."""
    rows = generate.register("unmodified")
    rows["fly_added"] = {**rows["fly_added"], "value": str(added)}
    return generate.names(rows)


D = sizes()


def drawn(part, pattern, d=D):
    """What a pattern finds in a part's source, with the names in it replaced by their values."""
    text = generate.fill(parts.PARTS[part][3], d)
    text = text if isinstance(text, str) else text[0]
    found = re.search(pattern, text, re.S)
    if not found:
        raise SystemExit(f"model/original/parts.py: part {part} no longer holds {pattern}")
    return found.group(1)


def outline(part, name, d=D):
    """The corners (distance along the shaft, radius) of a drawn half section."""
    text = drawn(part, rf"sketch {name} on xy \{{ profile = polygon\(\[(\[.*?\])\]\)", d)
    return [tuple(float(v) for v in pair.split(",")) for pair in re.findall(r"\[([^\[\]]*)\]", text)]


def turned(corners, density):
    """Moment of inertia in kg mm2 about the shaft of a half section turned round it, from its corners and its density in g/mm3."""
    total = 0
    for (x0, r0), (x1, r1) in zip(corners, corners[1:] + corners[:1]):
        total += (x1 - x0) * sum(r0 ** k * r1 ** (4 - k) for k in range(5)) / 5
    return abs(total) * math.pi / 2 * density / 1000


def density(part):
    return float(re.search(r"density: ([\d.]+)", parts.PARTS[part][2]).group(1))


def flywheel(added=0):
    """Moment of inertia of the flywheel in kg mm2."""
    return turned(outline("flywheel", "half", sizes(added)), density("flywheel"))


def clutch_ring():
    """Moment of inertia in kg mm2 of the starter's one-way clutch ring, which turns with the flywheel."""
    outer, inner = (float(drawn("one_way_clutch", rf"ring_plan on yz\([\d.]+\) \{{ {p}")) for p in (r"c = circle\(d: ([\d.]+)\)", r"c = circle\(d: [\d.]+\) - circle\(d: ([\d.]+)\)"))
    length = float(drawn("one_way_clutch", r"ring = extrude\(ring_plan, ([\d.]+)\)"))
    return turned([(0, inner / 2), (0, outer / 2), (length, outer / 2), (length, inner / 2)], density("one_way_clutch"))


def shaft():
    """Radius along the crank's generator end, from the web's outer face: a list of (distance from the centre plane, radius)."""
    return sorted((x, r) for x, r in outline("crank", "left_half") if r > 0)


def taper_stiffness(modulus, grip):
    """Stiffness in N m/rad of the shaft between the crank's web and the flywheel, by the formula of tools/cranktrain/twist.py. The oil drilling is left out."""
    import twist
    web = D["web_out"] - D["web_in"]
    root = 0.4 * web * 32 / (modulus * math.pi * D["main_d"] ** 4) * 1e3
    return 1 / (root + twist.flex(twist.stepped(shaft()), D["web_out"], taper()[2] + grip))


def taper():
    """Mean radius in mm and half angle in rad of the flywheel's seat on the crank."""
    bore = outline("flywheel", "half")
    (x0, big), (x1, small) = next((a, b) for a, b in zip(bore, bore[1:]) if b[0] > a[0] and b[1] < a[1])
    return (big + small) / 2, math.atan((big - small) / (x1 - x0)), x0


def shaft_planes():
    """Middle planes along the gearbox shafts, mm from the centre plane, generator side positive, in the form tools/duty uses."""
    def seat(name):
        found = re.search(rf"\('{name}', (-?[\d.]+), ", SOURCE)
        if not found:
            raise SystemExit(f"model/original/generate.py no longer places {name}")
        return float(found.group(1))
    sprocket = float(drawn("output_shaft", r"frame sprocket_seat = place\(origin: \[([\d.]+),")) + float(drawn("front_sprocket", r"sprocket = extrude\(plan, ([\d.]+)\)")) / 2
    return dict(gears=[D[f"x{i}"] for i in range(1, 6)], main=(seat("main_bearing_left"), seat("main_bearing_right")),
                out=(seat("out_bearing_left"), seat("out_bearing_right")), sprocket=sprocket, primary=D["primary_x"])
