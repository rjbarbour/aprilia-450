"""Left crankcase half rebuilt in build123d (issue #22 trial).

A hand port of model/source/case_left.part.txt. It is not the model's source:
that file is. Lengths in mm, Z up. Usage: python case_left.py OUT.step
"""
import re
import sys
from pathlib import Path
from math import atan2, cos, hypot, pi, radians, sin, tan, acos

from build123d import (Circle, Compound, Edge, Face, GeomType, Plane, Sketch, Solid,
                       Vector, Wire, export_step)
from nanocct.BRepOffsetAPI import BRepOffsetAPI_MakeOffset
from nanocct.GeomAbs import GeomAbs_JoinType

# ---- parameters ----------------------------------------------------------
# Read from the model's source, so no engine dimension is defined twice
SOURCE = (Path(__file__).resolve().parents[2] / "model/source/case_left.part.txt").read_text()


def value(name):
    found = re.search(rf"^\s*(?:param|let) {name}(?:: \w+)? = (-?[\d.]+)", SOURCE, re.M)
    return float(found.group(1))


def diameter(feature):
    """The `d:` of a one-line cut in the source."""
    found = re.search(rf"^\s*{feature} = cut\(.*\bd: (-?[\d.]+)\)\s*$", SOURCE, re.M)
    return float(found.group(1))


DECK, AF, AR = value("deck"), value("af"), value("ar")
HALF_W, CHEST_W = value("half_w"), value("chest_w")
LAY = (value("lay_y"), value("lay_z"))
MAIN = (value("main_y"), value("main_z"))
OUT = (value("out_y"), value("out_z"))
PIVOT = (value("pivot_y"), value("pivot_z"))
REAR = (value("rear_y"), value("rear_z"))
TOP = (value("top_y"), value("top_z"))
PIVOT_D, REAR_D, TOP_D = diameter("pivot_bore"), diameter("rear_bore"), diameter("top_bore")



def number(pattern):
    """One number from the source, at the group in `pattern`."""
    return float(re.search(pattern, SOURCE, re.M).group(1))


# Axial sizes of the three frame mounts: they set where their mating faces are
LUG_X = number(r"sketch lug_plan on yz\((-?[\d.]+)\)")
LUG_T = number(r"top_lug = extrude\(lug_plan, (-?[\d.]+)\)")
PIVOT_FACE = number(r"pivot_faces = cut\(pivot_relief, depth: (-?[\d.]+)\)")
REAR_FACE = number(r"rear_lug_faces = cut\(rear_lug_plan, depth: (-?[\d.]+)\)")

# ---- 2D helpers (u = world Y, v = world Z for sketches on a yz plane) ----

def polygon(points, corner=0):
    """Closed polygon with a tangent arc of its own radius at each corner."""
    n = len(points)
    radii = corner if isinstance(corner, list) else [corner] * n
    ends = []
    for i, (p, r) in enumerate(zip(points, radii)):
        p, a, b = Vector(*p), Vector(*points[i - 1]), Vector(*points[(i + 1) % n])
        u, v = (a - p).normalized(), (b - p).normalized()
        half = acos(max(-1, min(1, u.dot(v)))) / 2
        if r <= 0:
            ends.append((p, None, p))
            continue
        t = r / tan(half)
        mid = p + (u + v).normalized() * (r / sin(half) - r)
        ends.append((p + u * t, mid, p + v * t))
    edges = []
    for i, (start, mid, end) in enumerate(ends):
        if mid is not None:
            edges.append(Edge.make_three_point_arc(start, mid, end))
        nxt = ends[(i + 1) % n][0]
        if (nxt - end).length > 1e-6:
            edges.append(Edge.make_line(end, nxt))
    face = Face(Wire(edges))
    if face.normal_at().Z < 0:
        face = -face
    return Sketch([face])


def circle(r, at=(0, 0)):
    # Built in place: a circle moved by a Location was offset from twice as far
    # away by the kernel call in _loops
    return Sketch([Face(Wire.make_circle(r, Plane(origin=(at[0], at[1], 0))))])


def rect(w, h, at=(0, 0), turn=0, corner=0):
    c, s = cos(radians(turn)), sin(radians(turn))
    pts = [(at[0] + x * c - y * s, at[1] + x * s + y * c)
           for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    return polygon(pts, corner)


def union(shapes):
    first, *rest = shapes
    return first.fuse(*rest).clean() if rest else first


def _loops(wire, d):
    """Offset one closed wire as a solid disc. Returns the flat faces left."""
    disc = Face(wire)
    disc = disc if disc.normal_at().Z > 0 else -disc
    builder = BRepOffsetAPI_MakeOffset(disc.wrapped, GeomAbs_JoinType.GeomAbs_Arc)
    builder.Perform(d)
    if not builder.IsDone() or builder.Shape().IsNull():
        return []
    faces = []
    for loop in Compound(builder.Shape()).wires():
        face = Face(loop)
        if face.area > 1e-3:
            faces.append(face if face.normal_at().Z > 0 else -face)
    faces.sort(key=lambda f: -f.area)
    # An outward offset can close a C shape and leave an inner loop (a hole)
    out = []
    for face in faces:
        probe = face.outer_wire().position_at(0.137)
        for i, bigger in enumerate(out):
            if bigger.is_inside(probe):
                out[i] = bigger.cut(face).faces()[0]
                break
        else:
            out.append(face)
    return out


def grow(shape, d):
    """Offset every face of a flat shape; holes shrink when it grows.

    build123d's offset() raises when an offset splits a face into pieces or
    closes it up, which this part does often, and the kernel's face offset
    dropped holes. So each wire is offset alone and the holes cut out again.
    """
    results = []
    for face in shape.faces():
        outer = _loops(face.outer_wire(), d)
        holes = [f for w in face.inner_wires() for f in _loops(w, -d)]
        piece = union([Sketch([f]) for f in outer]) if outer else None
        if piece and holes:
            piece = piece.cut(*holes)
        if piece:
            results += [Sketch([f]) for f in piece.faces() if f.area > 1e-3]
    return union(results) if results else Sketch()


def rounded(shape, r):
    """Round every corner, inside and out, leaving thin ribs as they are."""
    return union([Sketch([f.fillet_2d(r, f.vertices())]) for f in shape.faces()])

# ---- 3D helpers ----------------------------------------------------------

def yz(x, shape):
    """Put a flat shape on the plane X = x."""
    return [f.moved(Plane.YZ.offset(x).location) for f in shape.faces()]


def pad(x, shape, depth):
    """Extrude from X = x towards +X."""
    return [Solid.extrude(f, Vector(depth, 0, 0)) for f in yz(x, shape)]


def pocket(x, shape, depth):
    """Cut from X = x towards -X."""
    return [Solid.extrude(f, Vector(-depth, 0, 0)) for f in yz(x, shape)]


def rod(p0, p1, d):
    p0, p1 = Vector(*p0), Vector(*p1)
    axis = p1 - p0
    return Solid.make_cylinder(d / 2, axis.length, Plane(origin=p0, z_dir=axis.normalized()))


def drill(origin, z_dir, x_dir, points, d, depth=None, above=250):
    """Holes on a frame: they go `depth` below it and through all above it."""
    pl = Plane(origin=origin, x_dir=x_dir, z_dir=z_dir)
    below = above if depth is None else depth
    out = []
    for u, v in points:
        start = pl.from_local_coords(Vector(u, v, -below))
        out.append(Solid.make_cylinder(d / 2, below + above, Plane(origin=start, z_dir=pl.z_dir)))
    return out


def deck_plane(angle, sign, height):
    a = radians(angle)
    return Plane(origin=(sign * 10.2, sign * height * sin(a), height * cos(a)),
                 x_dir=(sign, 0, 0), z_dir=(0, sign * sin(a), cos(a)))


def bore(plane, d, depth):
    return Solid.make_cylinder(d / 2, depth, Plane(origin=plane.origin, z_dir=-plane.z_dir))


def one(shape):
    solids = sorted(shape.solids(), key=lambda s: -s.volume)
    assert all(s.volume < 1 for s in solids[1:]), "a feature split the part"
    return solids[0]


def near(body, *points):
    edges = body.edges()
    return [min(edges, key=lambda e: e.distance_to(Vector(*p))) for p in points]


def soften(body, edges, r, label, log):
    try:
        new = body.fillet(r, edges)
        assert new.is_valid
        log.append(f"fillet {label}: {len(edges)} edges, r {r}")
        return new
    except Exception as err:  # OCC gives no reason; record and carry on
        log.append(f"FAILED fillet {label}: {len(edges)} edges, r {r}: {type(err).__name__}")
        return body

# ---- shared outlines -----------------------------------------------------
CORE = polygon([(-128.66, 27.30), (-29.30, 145.30), (108.03, 75.02), (126, 88), (178, 88), (228, 56),
                (228, 18), (203, -92), (170, -100), (-30, -100), (-72, -55)],
               [5, 6, 5, 10, 14, 14, 12, 12, 12, 16, 14])
CHEST = polygon([(-128.66, 27.30), (-29.30, 145.30), (108.03, 75.02), (96, 24), (72, -44), (20, -86),
                 (-40, -86), (-112, -66), (-150, -46), (-150, -6)],
                [5, 6, 8, 12, 14, 16, 16, 14, 12, 12])
BOX = union([circle(33, MAIN), circle(47.5, OUT), circle(23, (128, -36)), circle(8, (190.3, -33.4)),
             polygon([(96.45, -18.8), (128, -59), (186, -59), (197, -30), (197, 45), (150.2, 78.3),
                      (96.45, 47.2)], 4)])

# Screw bosses kept clear of the side-wall pockets
SCREWS = [(-108, 20), (-84, -12), (-66, -40), (-33, -66), (8, -93), (58, -88), (106, -88), (148, -85),
          (201, -50), (212, 12), (204, 60), (180, 76), (131, 81.3), (87, 55), (60, -35), (-23, 112)]

# Islands kept inside the face and floor pockets
ISLANDS = [circle(66), rect(54, 36, (8, -61)), grow(BOX, 5),
           rect(89, 104, (-61.57, 51.85), 139.9), rect(89, 104, (36.67, 71.66), 62.9),
           rect(80, 420, (227, 40)), rect(66, 52, (186, -85)),
           circle(12.5, LAY), circle(9, (-62.0, -55.31)), circle(8, (-54.83, -62.99)),
           rect(44, 12, (-54.15, -48.30), -138.3),
           *[rect(5, 420, (u, 40)) for u in (-105, -60, 60, 105, 150)],
           rect(420, 5, (40, -45)), rect(420, 5, (40, 10)),
           circle(18, (-121.43, -33.6)), circle(9, (-95.41, -26.4)), circle(21, (-67.30, -60.04)),
           circle(9, (116.23, 78.42)), circle(9, (109.5, 73)), circle(11, (150, 84)),
           *[circle(7.5, c) for c in SCREWS]]

CRANK_ISLANDS = [circle(29), rect(31, 6, (42.06, -6.09), -8.23383), rect(31, 6, (-15.76, 39.47), 111.766),
                 circle(10, (-46.26, -12.80))]
NOTCH = rect(63, 60, (70 * sin(radians(AR)), 70 * cos(radians(AR))), -AR, 9) & circle(66)


def build(log):
    core_in = grow(CORE, -5)
    body = one(union([*pad(0, CORE, HALF_W), *pad(HALF_W, CHEST, CHEST_W - HALF_W)]))

    def add(*tools):
        nonlocal body
        body = one(body.fuse(*tools).clean())

    def cut(*tools):
        nonlocal body
        body = one(body.cut(*tools).clean())

    cut(*pocket(CHEST_W, grow(CHEST, -5), CHEST_W - HALF_W - 5))

    # Upper frame mount lug
    lug = union([polygon([(-21.78, 139.5), (-52.0, 134.4), (TOP[0] - 12.7, TOP[1] - 2.9),
                          (TOP[0] + 12.8, TOP[1] + 2.3)]), circle(13, TOP)])
    add(*pad(LUG_X, lug, LUG_T))

    front_cut, rear_cut = deck_plane(AF, -1, DECK + 1), deck_plane(AR, 1, DECK + 1)

    # Crank chamber and gearbox
    cut(*pocket(35, union([circle(61), rect(44, 26, (8, -61))]), 35))
    cut(*pocket(17, circle(62.5), 14))                       # rod bolt groove
    cut(*pocket(38, BOX, 38))                                # gearbox

    # Second bearing wall
    gap = circle(61) - union([circle(29), rect(37, 12, (-33.95, -30.29), -138.264), *CRANK_ISLANDS[1:]])
    cut(*pocket(37, gap, 2))
    # The source asks for r 4. The kernel here fails at 2 mm and above where the
    # ribs meet the rim, so this uses 1.9
    body = soften(body, near(body, (37, 39.21, 46.73)), 1.9, "gap_corner", log)
    openings = [(7, (46.5, 3.5)), (16, (-41.5, 10)), (17, (7.4, -42))]
    cut(*pocket(45, union([circle(d / 2, c) for d, c in openings]), 10))

    arm = rect(31, 12, (-31.71, -28.29), -138.264)
    crank = union([arm, *CRANK_ISLANDS])
    behind = circle(56) - union([crank, grow(NOTCH, 3)])
    cut(*pocket(49, grow(grow(behind, -3.5), 3.5), 6))       # rim_core
    ring = union([rounded(circle(56) - crank, 3.5), NOTCH & circle(59)])
    cut(*pocket(60, ring, 11))                               # chamber_core

    corners = [(20.51, 20.51), (5, -28.57), (-28.9, 2)]
    body = soften(body, near(body, *[(43, *c) for c in corners]), 2.5, "bearing_wall_corners", log)
    body = soften(body, near(body, *[(60, *c) for c in corners]), 2.5, "side_wall_corners", log)

    deep = BOX - union([circle(25, MAIN), circle(12, (190.3, -33.4)), circle(9, (108.83, -10.57)),
                        rect(6, 40, (MAIN[0], MAIN[1] - 40)), rect(6, 34, (OUT[0], OUT[1] - 60)),
                        rect(24, 110, (201, 35))])
    cut(*pocket(55, deep, 17))                               # box_core

    # Side-wall coring
    cored = core_in - union(ISLANDS)
    face_pockets = grow(grow(cored, -3), 3)
    cut(*pocket(55, face_pockets, 55))
    cut(*pocket(60, grow(CHEST, -5) & face_pockets, 5.5))    # floor_core
    cut(*pocket(55, grow(grow(core_in & rect(26, 30, (216.5, -25)), -3), 3), 55))
    cut(*pocket(26.5, grow(grow(core_in & rect(14, 33, (165, -80.5)), -3), 3), 26.5))
    cut(*pocket(65, rect(42, 64, (-63.49, 53.46), 139.9, 6), 27))

    # Pockets beside and behind each bore
    inside = grow(CHEST, -5)
    avoid = union([circle(17, LAY), grow(BOX, 5), circle(61), *[circle(10, c) for c in SCREWS]])

    def side(x, shapes, r_in, r_out, depth, join=False):
        strips = union(shapes)
        if join:
            strips = grow(grow(strips, 3), -3)
        cut(*pocket(x, grow(grow(inside & (strips - avoid), -r_in), r_out), depth))

    side(65, [rect(42, 64, (-63.49, 53.46), 139.9, 6), rect(25, 17, (-81.79, 18.54), 139.9, 4),
              rect(12, 17, (-37.16, 81.62), 139.9, 4)], 2.5, 2.5, 27, join=True)
    side(38.5, [rect(25, 15, (-82.43, 17.77), 139.9, 4), rect(12, 15, (-36.52, 82.39), 139.9, 4)],
         4, 2.5, 13.5)
    side(65, [rect(25, 67.0, (33.94, 66.32), 62.9, 4), rect(24, 60, (41.91, 81.90), 62.9, 4),
              rect(12, 19, (3.52, 89.19), 62.9, 4), rect(27, 19, (62.31, 39.45), 62.9, 4)],
         2.5, 2.5, 6.5, join=True)
    side(58.6, [rect(12, 14, (1.29, 90.33), 62.9, 4), rect(27, 14, (64.54, 38.31), 62.9, 4)],
         4, 2.5, 14.6)
    well = inside & (rect(44, 26, (8, -61)) - circle(61))
    cut(*pocket(65, grow(grow(well, -2.5), 2.5), 25))

    # Cylinder mouths, bearing wall notch, studs
    cut(bore(front_cut, 86.2, 48), bore(front_cut, 78.5, 71), bore(rear_cut, 86.2, 48))
    cut(*pocket(49, NOTCH, 14))
    cut(bore(rear_cut, 78.5, 71))
    rims = []
    for d, (u, v) in openings:
        r = d / 2
        for f in body.faces().filter_by(GeomType.CYLINDER):
            bb = f.bounding_box()
            if (abs(bb.center().Y - u) < r and abs(bb.center().Z - v) < r and bb.size.Y <= d + 0.1
                    and bb.size.Z <= d + 0.1 and bb.max.X <= 45.1 and abs(f.radius - r) < 0.01):
                rims += [e for e in f.edges() if not (e.geom_type == GeomType.LINE)]
    body = soften(body, rims, 1.5, "bearing_wall_opening_edges", log)
    for plane, u in ((front_cut, -44), (rear_cut, 44)):
        cut(*drill(plane.origin, plane.z_dir, plane.x_dir, [(u, 40.5), (u, -40.5)], 8.75, 25))
    cut(*[f for f in [Solid.extrude(face.moved(rear_cut.location), -rear_cut.z_dir * 15)
                      for face in rect(14, 56, (71.8, -48.5), corner=2).faces()]])

    # Shafts and bearings
    def shaft(x0, x1, at, d):
        return rod((x0, *at), (x1, *at), d)

    cut(shaft(30, 66, (0, 0), 41), shaft(-1, 66, LAY, 13))
    add(*pad(65, circle(15, LAY) - circle(8.25, LAY), 12))
    cut(shaft(68.5, 78, LAY, 21), shaft(73.5, 74.6, LAY, 22), shaft(37, 52, MAIN, 40))
    add(*pad(HALF_W, circle(39, OUT), 20))
    cut(shaft(54, 70, OUT, 52), shaft(37, 81, OUT, 30), shaft(73, 81, OUT, 40))
    cut(*drill((55, *OUT), (-1, 0, 0), (0, 1, 0), [(0, 33), (-28.58, -16.5), (28.58, -16.5)], 4.2, 11))
    add(*pad(57, union([circle(6.5, (116.23, 78.42)), circle(7, (109.5, 73)), circle(6.5, (108.83, -10.57))]), 9))
    side_frame = lambda x: ((x, 0, 0), (1, 0, 0), (0, 1, 0))
    cut(*drill(*side_frame(66), [(116.23, 78.42), (108.83, -10.57)], 5.0, 15.5))
    cut(shaft(37, 61, (190.3, -33.4), 13), shaft(59, 66, (-121.43, -33.6), 27))

    # Frame mounts
    cut(*pocket(HALF_W, rect(40, 80, (214, 35)), PIVOT_FACE))
    cut(shaft(-1, 61, PIVOT, PIVOT_D))
    cut(*pocket(HALF_W, rect(56, 42, (186, -85)), REAR_FACE))
    cut(shaft(-1, 61, REAR, REAR_D), shaft(67, 80, TOP, TOP_D))

    # Joint screws
    for x, pts, d in [(65, [(-84, -12), (-66, -40), (-33, -66), (87, 55), (60, -35), (-23, 112)], 7.6),
                      (65, [(-108, 20)], 6.6), (60, [(58, -88)], 7.6),
                      (60, [(8, -93), (106, -88), (148, -85), (201, -50), (180, 76), (131, 81.3)], 6.6),
                      (54.6, [(212, 12), (204, 60)], 6.6)]:
        cut(*drill(*side_frame(x), pts, d))

    # Oil filter tower and oilways
    add(rod((39, -64.38, -57.31), (39, -89.23, -80.51), 40))
    cut(rod((39, -67.30, -60.04), (39, -89.96, -81.19), 32), rod((39, -81.92, -73.68), (39, -89.96, -81.19), 34.6))
    add(rod((39, -66.57, -59.36), (39, -70.22, -62.77), 14))
    cut(shaft(-1, 44, (-62.0, -55.31), 8))
    # Known fault: this end only touches the side of the inlet drilling cut below,
    # and the STEP file comes out wrong where they meet (see README.md)
    cut(shaft(-1, 42, (-54.83, -62.99), 6))
    cut(rod((39, -71.03, -63.37), (44.10, 0, 0), 5))
    cut(rod((39, -60.75, -68.52), (39, -54.83, -62.99), 6))
    cut(*pocket(8, rect(14, 8, (61, 20), corner=2), 8))      # crank vent
    return body


if __name__ == "__main__":
    log = []
    part = build(log)
    export_step(part, sys.argv[1])
    print("\n".join(log))
    print(f"volume {part.volume:.0f} mm3, faces {len(part.faces())}, valid {part.is_valid}, "
          f"solids {len(part.solids())}")
