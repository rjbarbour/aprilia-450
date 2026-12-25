"""Where the two piston oil jets stand, and the drilling and the valve that feed them (issue #296, decision D-72).

cases.py imports this module, and passes each jet's length and angle on to asm.py in oil.json. The sizes that other parts repeat are in model/shared.json.

A cylinder's own axes here: u along the crank from the bore's axis, v across the bore towards the other cylinder, w up the bore from the crank.
"""
import json
import math
import pathlib

SHARED = json.load(open(pathlib.Path(__file__).resolve().parents[1] / "shared.json"))["dimensions"]


def _size(name):
    return SHARED[name]["value"]


# The middle of each jet's head. The head has to clear the rods' bolts below it, the piston's skirt above it at bottom dead centre, and the skirt's inner side.
# The rear jet's u has the other sign, because both jets are in the left case half.
HEAD_U, HEAD_V, HEAD_W = 9, 32.8, 58.0
# The oil's direction: degrees off the bore's axis, across the bore and along the crank. The oil then passes the rod's small end at every crank angle.
ACROSS, ALONG = 12.5, 4
# The feed drilling is a straight line from START, near the joint face, through the rear cylinder head's riser at the height CROSS_Z, and out into the alternator chest.
START, CROSS_Z = (8, -18.5, 66.5), 71
MEETS = {"front": 11, "rear": 13}     # x where each jet's own hole meets the feed drilling
FACE = 11                             # how far past the riser the face stands that the valve screws against
STEP = 2.2                            # each jet's shank ends this far short of the feed drilling's axis, on a step in its hole


def unit(a, b):
    n = math.dist(a, b)
    return [(q - p) / n for p, q in zip(a, b)]


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def engine(which, lean, offset, u, v, w):
    """From a cylinder's own axes to the engine's. lean is the bore's angle from upright in degrees, offset its distance from the centre plane."""
    s, c, hand = math.sin(math.radians(lean)), math.cos(math.radians(lean)), 1 if which == "front" else -1
    return [u - hand * offset, hand * (v * c - w * s), v * s + w * c]


def layout(lean, offset, riser):
    """Every point and direction, engine axes. lean: {"front": degrees, "rear": degrees}. riser: two points on the axis of the rear head's oil drilling."""
    t = (CROSS_Z - riser[0][2]) / (riser[1][2] - riser[0][2])
    cross = [p + (q - p) * t for p, q in zip(*riser)]
    way = unit(START, cross)
    out = {"start": list(START), "cross": cross, "way": way, "face": [p + FACE * d for p, d in zip(cross, way)], "jets": {}}
    for which, hand in (("front", 1), ("rear", -1)):
        head = engine(which, lean[which], offset, hand * HEAD_U, HEAD_V, HEAD_W)
        tip = engine(which, lean[which], offset, hand * (HEAD_U - math.tan(math.radians(ALONG))), HEAD_V - math.tan(math.radians(ACROSS)), HEAD_W + 1)
        oil = unit(head, tip)
        meet = [p + (MEETS[which] - START[0]) / way[0] * d for p, d in zip(START, way)]
        shank = unit(head, meet)
        side = [a - dot(oil, shank) * b for a, b in zip(oil, shank)]
        n = math.hypot(*side)
        out["jets"][which] = {"head": head, "meet": meet, "shank": shank, "side": [a / n for a in side], "oil": oil,
                              "turn": math.degrees(math.acos(dot(oil, shank))), "reach": math.dist(head, meet) - STEP}
    return out


def pt(p, digits=2):
    return "[%s]" % ", ".join("%.*f" % (digits, v) for v in p)


def boss(L):
    """Metal round the valve, in the alternator chest."""
    back = [p + 6 * -d for p, d in zip(L["cross"], L["way"])]
    return "tube(along: [%s, %s], d: 13)" % (pt(back), pt(L["face"]))


def cuts(L):
    """The feed drilling, the jets' holes and the valve's thread, for the left case half."""
    end = [p + 1 * d for p, d in zip(L["start"], L["way"])]
    deep = [p - _size("jet_valve_deep") * d for p, d in zip(L["face"], L["way"])]
    lines = ["  // why: the pistons' oil jets. One drilling, made from the alternator chest, crosses the rear cylinder head's oil drilling and runs on between the two cylinder mouths, below the lay shaft. Its outer end holds the valve that shuts the jets off at low oil pressure, and the valve also closes the drilling",
             "  // rough: a 3 mm drilling about 45 mm long beyond the valve's bore",
             "  jet_feed = cut(along: [%s, %s], d: 3)" % (pt(end), pt([p + d for p, d in zip(deep, L["way"])]))]
    lines += ["  frame jet_valve_seat = place(origin: %s, z: %s, x: [0, %.5f, %.5f])" % (pt(L["face"], 3), pt(L["way"], 5), *_across(L["way"])),
              '  jet_valve_tap = hole(jet_valve_seat, at: [0, 0], thread: "M8x1", depth: %g, thread_depth: 9)' % _size("jet_valve_deep")]
    for which, j in L["jets"].items():
        foot = [p + j["reach"] * d for p, d in zip(j["head"], j["shank"])]
        lines += ["  // The %s cylinder's jet: a hole for its shank, then a narrower one into the feed drilling. The step between them sets how far the jet goes in" % which,
                  "  %s_jet_hole = cut(along: [%s, %s], d: %g)" % (which, pt(j["head"]), pt(foot), _size("jet_shank_d")),
                  "  %s_jet_way = cut(along: [%s, %s], d: 2.5)" % (which, pt([p - 0.5 * d for p, d in zip(foot, j["shank"])]), pt(j["meet"])),
                  "  frame %s_jet_seat = place(origin: %s, z: %s, x: %s)" % (which, pt(j["head"], 3), pt(j["shank"], 5), pt(j["side"], 5))]
    return "\n".join(lines)


def _across(z):
    n = math.hypot(z[1], z[2])
    return -z[2] / n, z[1] / n
