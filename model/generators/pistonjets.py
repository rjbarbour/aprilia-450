"""Where the four piston oil jets stand, and the drillings, the valves and the pipe that feed them (issue #296, decision D-72).

Each piston has one jet on its inlet side, towards the other cylinder, and one on its exhaust side, because oil on one side only left the piston's ring grooves too hot.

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
STEP = 2.2
# Exhaust side. The front jet is fed from the front head's drilling in the right case half, in the same way as the inlet jets.
EXHAUST_START, EXHAUST_CROSS_Z, EXHAUST_MEET = (-29, -69.4, 2), 3, -31
# The rear jet has no oil near it. A steel pipe in the alternator chest brings it from the rear head's drilling. PIPE_Z is the height where the pipe's valve meets that drilling.
PIPE_Z, CHEST_X, PIPE_MOUTH, PIPE_START, PIPE_MEET, PIPE_END_X, PIPE_BEND = 48, 65, (44, 61.5, 36.5), (12, 65.2, 33.3), 13.5, 36, 9
# The width of the pipe's eye, the pipe's outside diameter, and the depth of the threaded hole for its hollow screw
PIPE_EYE, PIPE_D, PIPE_VALVE_DEEP = 7, 4, 10
# STEP: each jet's shank ends this far short of the feed drilling's axis, on a step in its hole


def unit(a, b):
    n = math.dist(a, b)
    return [(q - p) / n for p, q in zip(a, b)]


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def engine(which, lean, offset, u, v, w):
    """From a cylinder's own axes to the engine's. lean is the bore's angle from upright in degrees, offset its distance from the centre plane."""
    s, c, hand = math.sin(math.radians(lean)), math.cos(math.radians(lean)), 1 if which == "front" else -1
    return [u - hand * offset, hand * (v * c - w * s), v * s + w * c]


def _jet(which, lean, offset, u, v, line, meet_x, step=STEP):
    """One jet, whose shank goes to the point of its feed drilling at x = meet_x. line: a point of that drilling and its direction."""
    inward = lambda x: math.copysign(1, x)
    head = engine(which, lean[which], offset, u, v, HEAD_W)
    tip = engine(which, lean[which], offset, u - inward(u) * math.tan(math.radians(ALONG)), v - inward(v) * math.tan(math.radians(ACROSS)), HEAD_W + 1)
    oil = unit(head, tip)
    start, way = line
    meet = [p + (meet_x - start[0]) / way[0] * d for p, d in zip(start, way)]
    shank = unit(head, meet)
    side = [a - dot(oil, shank) * b for a, b in zip(oil, shank)]
    n = math.hypot(*side)
    return {"head": head, "meet": meet, "shank": shank, "side": [a / n for a in side], "oil": oil, "turn": math.degrees(math.acos(dot(oil, shank))), "reach": math.dist(head, meet) - step}


def _on(riser, z):
    t = (z - riser[0][2]) / (riser[1][2] - riser[0][2])
    return [p + (q - p) * t for p, q in zip(*riser)]


def layout(lean, offset, riser):
    """The inlet side's jets, both in the left case half. Every point and direction in engine axes. lean: {"front": degrees, "rear": degrees}. riser: two points on the axis of the rear head's oil drilling."""
    cross = _on(riser, CROSS_Z)
    way = unit(START, cross)
    return {"start": list(START), "cross": cross, "way": way, "face": [p + FACE * d for p, d in zip(cross, way)],
            "jets": {which: _jet(which, lean, offset, hand * HEAD_U, HEAD_V, (START, way), MEETS[which]) for which, hand in (("front", 1), ("rear", -1))}}


def front_exhaust(lean, offset, riser):
    """The front piston's exhaust side jet, in the right case half. riser: the front head's oil drilling."""
    cross = _on(riser, EXHAUST_CROSS_Z)
    way = unit(EXHAUST_START, cross)
    return {"start": list(EXHAUST_START), "cross": cross, "way": way, "face": [p + FACE * d for p, d in zip(cross, way)],
            "jets": {"front_exhaust": _jet("front", lean, offset, -HEAD_U, -HEAD_V, (EXHAUST_START, way), EXHAUST_MEET)}}


def rear_exhaust(lean, offset, riser):
    """The rear piston's exhaust side jet, in the left case half, and the pipe that feeds it."""
    cross = _on(riser, PIPE_Z)
    way = unit(PIPE_START, PIPE_MOUTH)
    on = lambda x: [p + (x - PIPE_START[0]) / way[0] * d for p, d in zip(PIPE_START, way)]
    eye = [CHEST_X + PIPE_EYE / 2, *cross[1:]]
    corner = on(eye[0])
    back, ahead = unit(corner, eye), [-d for d in way]           # from the corner along the pipe's two straight parts
    middle = unit([0, 0, 0], [a + b for a, b in zip(back, ahead)])
    half = math.acos(dot(back, ahead)) / 2                       # half the angle between them
    bend = [[c + PIPE_BEND / math.tan(half) * d for c, d in zip(corner, back)], [c + PIPE_BEND * (1 / math.sin(half) - 1) * d for c, d in zip(corner, middle)], [c + PIPE_BEND / math.tan(half) * d for c, d in zip(corner, ahead)]]
    return {"cross": cross, "face": [CHEST_X, *cross[1:]], "way": [1, 0, 0], "start": list(PIPE_START), "line": way, "end": on(PIPE_END_X), "eye": eye, "corner": corner, "bend": bend, "mouth": on(PIPE_MOUTH[0]),
            "jets": {"rear_exhaust": _jet("rear", lean, offset, -HEAD_U, -HEAD_V, (PIPE_START, way), PIPE_MEET)}}


def pt(p, digits=2):
    return "[%s]" % ", ".join("%.*f" % (digits, v) for v in p)


def boss(L):
    """Metal round a circuit's valve, in the side chest."""
    back = [p + 6 * -d for p, d in zip(L["cross"], L["way"])]
    return "tube(along: [%s, %s], d: 13)" % (pt(back), pt(L["face"]))


def _holes(L):
    """The jets' holes of one circuit, and the frames that the jets stand in."""
    lines = []
    for which, j in L["jets"].items():
        foot = [p + j["reach"] * d for p, d in zip(j["head"], j["shank"])]
        lines += ["  // The %s jet: a hole for its shank, then a narrower one into the feed drilling. The step between them sets how far the jet goes in" % which.replace("_", " "),
                  "  %s_jet_hole = cut(along: [%s, %s], d: %g)" % (which, pt(j["head"]), pt(foot), _size("jet_shank_d")),
                  "  %s_jet_way = cut(along: [%s, %s], d: 2.5)" % (which, pt([p - 0.5 * d for p, d in zip(foot, j["shank"])]), pt(j["meet"])),
                  "  frame %s_jet_seat = place(origin: %s, z: %s, x: %s)" % (which, pt(j["head"], 3), pt(j["shank"], 5), pt(j["side"], 5))]
    return lines


def cuts(L, name="jet", why=None):
    """The feed drilling, the jets' holes and the valve's thread of one circuit. name starts the names of its features."""
    end = [p + 1 * d for p, d in zip(L["start"], L["way"])]
    deep = [p - _size("jet_valve_deep") * d for p, d in zip(L["face"], L["way"])]
    lines = ["  // why: " + (why or "the pistons' oil jets on the inlet side. One drilling, made from the alternator chest, crosses the rear cylinder head's oil drilling and runs on between the two cylinder mouths, below the lay shaft. Its outer end holds the valve that shuts the jets off at low oil pressure, and the valve also closes the drilling"),
             "  // rough: a 3 mm drilling beyond the valve's bore, up to about 45 mm long",
             "  %s_feed = cut(along: [%s, %s], d: 3)" % (name, pt(end), pt([p + d for p, d in zip(deep, L["way"])])),
             "  frame %s_valve_seat = place(origin: %s, z: %s, x: [0, %.5f, %.5f])" % (name, pt(L["face"], 3), pt(L["way"], 5), *_across(L["way"])),
             '  %s_valve_tap = hole(%s_valve_seat, at: [0, 0], thread: "M8x1", depth: %g, thread_depth: 9)' % (name, name, _size("jet_valve_deep"))]
    return "\n".join(lines + _holes(L))


def pipe_cuts(L):
    """The rear exhaust side jet's own drillings: the thread for the pipe's valve, and the hole that the pipe's plain end goes into."""
    lines = ["  // why: the rear piston's jet on the exhaust side. No oil under pressure comes near it, so a pipe in the alternator chest brings it from the rear cylinder head's drilling. A hollow screw with a valve in it holds the pipe's eye. The pipe's plain end goes into this drilling with retaining compound",
             "  // rough: the drilling is made through the pocket beside the gearbox, on a slant",
             "  pipe_valve_way = cut(along: [%s, %s], d: 3)" % (pt(L["face"]), pt(L["cross"])),
             "  frame pipe_valve_seat = place(origin: %s, z: [1, 0, 0], x: [0, 1, 0])" % pt(L["face"], 3),
             '  pipe_valve_tap = hole(pipe_valve_seat, at: [0, 0], thread: "M8x1", depth: %g, thread_depth: %g)' % (PIPE_VALVE_DEEP, PIPE_VALVE_DEEP - 0.5),
             "  pipe_socket = cut(along: [%s, %s], d: %g)" % (pt(L["corner"]), pt(L["end"]), PIPE_D),
             "  pipe_feed = cut(along: [%s, %s], d: 3)" % (pt([p + 0.5 * d for p, d in zip(L["end"], L["line"])]), pt(L["start"]))]
    return "\n".join(lines + _holes(L))


def pipe_part(L):
    """The pipe, whole, in engine axes."""
    eye, corner = L["eye"], L["corner"]
    turn = unit(eye, corner)
    half = PIPE_EYE / 2
    d = PIPE_D
    return """partdown 2
part "Oil pipe, rear piston jet" {
  // Written by model/generators/cases.py from pistonjets.py. Engine axes
  // why: brings oil to the rear piston's jet on the exhaust side, which no drilling can reach without cutting into the bearing wall
  // rough: a brazed steel pipe, held at one end by its hollow screw and at the other by retaining compound. Its natural frequency is not calculated, and it has no clip
  material "Steel" (density: 0.00785 g/mm3)
  color "#9aa3ab"
  made by bend then weld
  eye = tube(along: [%s, %s], d: 13)
  pipe = tube(along: [%s, %s, %s], d: %g, bend: %g)
  eye_bore = cut(along: [%s, %s], d: 8.2)
  eye_groove = cut(along: [%s, %s], d: 9.6)
  pipe_bore = cut(along: [%s, %s, %s], d: %g, bend: %g)
  frame world = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
""" % (pt([eye[0] - half, *eye[1:]]), pt([eye[0] + half, *eye[1:]]),
       pt([p + 5.2 * q for p, q in zip(eye, turn)]), pt(corner), pt(L["end"]), d, PIPE_BEND,
       pt([eye[0] - half - 1, *eye[1:]]), pt([eye[0] + half + 1, *eye[1:]]),
       pt([eye[0] - 1.5, *eye[1:]]), pt([eye[0] + 1.5, *eye[1:]]),
       pt([p + 4 * q for p, q in zip(eye, turn)]), pt(corner), pt([p - 1 * q for p, q in zip(L["end"], L["line"])]), d - 1.4, PIPE_BEND)


def _across(z):
    n = math.hypot(z[1], z[2])
    return -z[2] / n, z[1] / n
