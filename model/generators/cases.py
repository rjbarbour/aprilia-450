import json, pathlib, math, sys
sys.path[:0] = [str(folder) for folder in pathlib.Path(__file__).resolve().parents[:2]]; import paths, pistonjets
# Generator for the two crankcase halves. Run after pump.py:  python3 model/generators/cases.py [project folder]
P = str(pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else paths.PROJECT) + '/'
# Two galleries run across the joint, 7.1 mm inside the front lower face. That face runs from (-30, -100) up to (-72, -55).
# The clean gallery (G) carries filtered oil to both main bearings; the dirty gallery (D) carries the pump's delivery to the filter.
# why: the filter stands on the left half, where the lower face is free, and the pump is in the right half, so the pump's oil has to cross the joint to reach it and the filtered oil has to cross back to the right main bearing
FU = (-42 / 61.5549, 45 / 61.5549); NI = (45 / 61.5549, 42 / 61.5549)   # up the face; into the case
def on_face(t, depth): return (-30 + t * FU[0] + depth * NI[0], -100 + t * FU[1] + depth * NI[1])
GY, GZ = [round(v, 2) for v in on_face(54.5, 7.1)]
DY, DZ = [round(v, 2) for v in on_face(44, 7.1)]
# The groove round the crank chamber for the rods' bolt heads. The heads reach 62.6 mm from the crank's axis with the widest head allowed for (model/checks/boltreach.py).
# Toward the gearbox they reach less than 61 mm, so there the groove stays at its smaller radius and keeps the wall behind it.
BOLT_GROOVE_R = '62.5'
BOLT_GROOVE = 'circle(r: %s) + (circle(r: 64.1) - rect(20, 80, center: [65.88, -12.21], turn: -10.5 deg))' % BOLT_GROOVE_R
FEED_X = 43          # both main bearing feeds where they enter the bearings, and the hole in each crank journal
TX = 39              # the filter tower's axis: its 40 mm cap has to clear the alternator chest, which starts at x = 60
PX = -54             # the pump's pressure drilling
GA = math.degrees(math.atan2(GZ, GY)); GR = math.hypot(GY, GZ)
def on_feed(r): return '%.2f, %.2f' % (r * GY / GR, r * GZ / GR)
ISLAND = 'circle(r: 9, center: [%s, %s])' % (GY, GZ)
STRIP = 'rect(44, 12, center: [%s], turn: %.1f deg)' % (on_feed(72.56), GA)
RIB = 'rect(31, 12, center: [%s], turn: %.3f deg)' % (on_feed(42.5), GA)
GAP_RIB = 'rect(37, 12, center: [%s], turn: %.3f deg)' % (on_feed(45.5), GA)   # the same rib carried out to the chamber wall, so that the gap in front of the bearing wall stays clear of the feed drilling
# Each main bearing takes its oil at the front of its upper half, away from the firing load. The drilling still arrives low at the front, at GA, so a short channel in the bearing bore, behind the shell, carries the oil up to the shell's hole
SHELL_TURN = 172     # the hole in each main bearing shell, from the rear horizontal, over the top
def _arc(r, a): return '[%.2f, %.2f]' % (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
CHANNEL = 'round((circle(r: 23.5) - circle(r: 19)) & polygon([[0, 0], %s, %s, %s]), 1)' % (_arc(30, SHELL_TURN - 8), _arc(36, 195), _arc(30, GA + 360 + 6))
# The crank chamber's breather. A cored passage in the right half runs from the top of the chamber, between the lay shaft, the rear barrel's mouth and a cylinder stud, up to a reed valve in the hollow between the cylinders. A plate across the hollow in the left half makes two rooms of it and is the oil separator. The oil tank's vent hose comes into the first room, and the hose to the air box leaves the second
VENT = [(-27, 2.5, 54), (-30.6, 0.8, 72.5), (-20.1, -2.7, 86.1), (-20, -8, 104.5)]; VENT_D = 7     # the passage's centre line, x, y, z, and its diameter
VF = -10             # the face that the valve sits on, looking at the joint
VB = (-7.6, 105.9)   # the valve port
VW = (0.5488, 0.8360); VS = 13.5; VP = 12          # along the hollow's rear wall, the valve's two screws either side of the port, and the port's diameter
VD, VDD = (-7.5, -4.8), 2          # the oil drain beside the port, measured on the valve's plate from the port's middle, and its diameter
VTAP = 9             # depth of the valve's screw holes
def on_valve(t): return '%.2f, %.2f' % (VB[0] + t * VW[0], VB[1] + t * VW[1])
DRAIN = '%.2f, %.2f' % (VB[0] + VD[0] * VW[0] - VD[1] * VW[1], VB[1] + VD[0] * VW[1] + VD[1] * VW[0])
VENT_X = VENT[-1][0] - 1         # the port and the drain run on to here, across the passage
PASSAGE = ' - rect(75.3, 17, center: [0.20, 81.45], turn: 107.69 deg)'      # solid metal beside the passage and round the lower end of the rear barrel's stud
RN = (-0.7660, 0.6428); RY, RZ, RX = -37.5, 135.6, -22    # the tank vent's hose union, on the front slope of the roof, below the ridge: it points forward and up, under the upper mount
OUT_X = 34           # the outlet's hose union, on the same slope in the left half
def on_roof(h, x=RX): return '%s, %.2f, %.2f' % (x, RY + h * RN[0], RZ + h * RN[1])
SEP_X = 14           # the bosses' faces that the separator's plate is screwed to
SEP_SCREWS = [(-45.07, 111.82), (-1.9, 120.6)]          # y, z: in the hollow's front corner and its rear corner, 4.5 mm from both walls
SEP_ROW, SEP_HOLE, SEP_FIRST, SEP_STEP, SEP_COUNT = 13.8, 3, 203, 19, 8       # the separator's holes: radius of their arc round joint screw 16, diameter, first angle, step and number
CHEST_VENT = (-25.5, 94); CHEST_VENT_D = 7            # the hole through each end wall of the hollow, at its lowest corner
DISLAND = 'circle(r: 8, center: [%s, %s])' % (DY, DZ)
# The oil pump. Its screws, the mouth of the way back to the tank and the crank chamber's ports have to match the pump's own parts, so both come from pump.py
PUMP = json.load(open(paths.GENERATORS / 'pump.json'))
PUMP_AT = [json.load(open(paths.GENERATORS.parent / 'shared.json'))['dimensions'][k]['value'] for k in ('pump_y', 'pump_z')]
def on_pump(q): return '%.2f, %.2f' % (PUMP_AT[0] + q[0], PUMP_AT[1] + q[1])
SCAVENGE = ((-20, 22, -68), (-40.5, 43.5, -64.8))                # the crank chamber's drilling to the pump, from the well
def strainer(name, mouth, inward, deep, d, start, end):          # the room for a strainer, from start to end mm out from the mouth along the drilling. The strainer's foot is deep mm in from the mouth
    way = pistonjets.unit(inward, mouth); foot, a, b = ([m + t * w for m, w in zip(mouth, way)] for t in (-deep, start, end))
    return """  %s_strainer_room = cut(along: [%s, %s], d: %g)
  frame %s_strainer = place(origin: %s, z: %s, x: [%.5f, %.5f, 0])
""" % (name, pistonjets.pt(a), pistonjets.pt(b), d, name, pistonjets.pt(foot, 3), pistonjets.pt(way, 5), *(v / math.hypot(way[0], way[1]) for v in (-way[1], way[0])))
_t = (43.5 - 30) / (43.5 - 22); WELL_MOUTH = [b + _t * (a - b) for a, b in zip(*SCAVENGE)]     # where that drilling opens in the well's wall, y = 30
PUMP_SCREWS = ''.join(' + circle(r: 6.2, center: [%s])' % on_pump(q) for q in PUMP['screws'])
DISLAND += PUMP_SCREWS
def pump_sector(a, b): return 'polygon([%s])' % ', '.join('[%s]' % on_pump([c + r * f(math.radians(t)) for c, f in zip(PUMP['center'], (math.cos, math.sin))]) for r, t in [(0, 0)] + [(60, a + (b - a) * i / 4) for i in range(5)])
CRANK_IN = 'circle(r: 15.4, center: [%s]) & %s' % (on_pump(PUMP['center']), pump_sector(262, PUMP['crank_in'][1]))
TISLAND = 'circle(r: 13, center: [%s, %s])' % (DY, DZ)          # left half: metal round the oil cooler's thermostat valve, which screws in along the dirty gallery from the alternator chest
TVX, TVD = 65, 18                                               # the valve's seat on the chest floor, and the depth of its bore; the gallery's mouth at the bottom is what it closes
FACE_R = GR + 7.1 / (-(GY * NI[0] + GZ * NI[1]) / GR)       # where the feed line through G meets the lower face
FY, FZ = FACE_R * GY / GR, FACE_R * GZ / GR                    # foot of the filter tower, and of the right main feed's boss
NO = '%.5f, %.5f' % (-NI[0], -NI[1])
def out_from_foot(h): return '%.2f, %.2f' % (FY - h * NI[0], FZ - h * NI[1])
DFY, DFZ = on_face(44, 0)                                       # where the filter's inlet port leaves the floor of the tower
# Oil cooler. Its return union screws into a boss on the side of the filter tower, turned so that the hose passes over the tank unions and clears the starter and the case's lower front corner
CR_T, CR_H, CR_L = (-24, -88, -57), 12, 26                       # a point the hose passes, the height up the tower, and the length of the boss from the tower's axis
_cr = (TX, FY - CR_H * NI[0], FZ - CR_H * NI[1]); _cl = math.dist(_cr, CR_T); CR_D = [(b - a) / _cl for a, b in zip(_cr, CR_T)]
def on_return(t): return '%.2f, %.2f, %.2f' % tuple(a + t * d for a, d in zip(_cr, CR_D))
# The cooler's bracket stands on four bosses on the front face, right half. That face runs from (-128.66, 27.30) down to (-72, -55)
CB_AT, CB_H = ((-46, 22), (-62, 54), (-88, 22), (-88, 54)), 9     # across the engine and down the face from its upper corner; how far the bosses stand out. The second stands further right, so that the starter motor can slide back out of the left half past it
CB_U = (56.66 / 99.96, -82.30 / 99.96); CB_N = (CB_U[1], -CB_U[0])
def on_front(s_, h): return '%.2f, %.2f' % (-128.66 + s_ * CB_U[0] + h * CB_N[0], 27.30 + s_ * CB_U[1] + h * CB_N[1])
FILTER_ISLAND = 'circle(r: 21, center: [%.2f, %.2f])' % (FY, FZ)
# The pump's pressure drilling runs at x = PX from the pump pocket to the dirty gallery, and on out through a boss on the front face, where it is drilled from and plugged
PY0, PZ0 = 30, -46
_d = math.hypot(DY - PY0, DZ - PZ0); PU = ((DY - PY0) / _d, (DZ - PZ0) / _d)
def on_pressure(t): return '%s, %.2f, %.2f' % (PX, DY + t * PU[0], DZ + t * PU[1])
PSTRIP_C = '%.2f, %.2f' % ((DY + PY0) / 2 - 2 * PU[0], (DZ + PZ0) / 2 - 2 * PU[1]); PSTRIP_A = math.degrees(math.atan2(-PU[1], -PU[0]))
# Relief valve: screwed into the pressure drilling from the clutch chest floor, RV_T from the pump along the drilling, where its boss clears the head of the joint screw at (-33, -66).
# The cavity round the valve is closed by the valve's own washer, and a cored passage takes the oil from it down into the tank feed slot, which is the pump's inlet
RV_T = 47
RVY, RVZ = PY0 + RV_T * PU[0], PZ0 + RV_T * PU[1]
RV_SEAT = -75        # the face that the valve's washer sits on
RV_PATH = [[-65, round(RVY, 2), -58], [-65, round(RVY, 2), -67], [-50, round(RVY - 3, 2), -86]]
# Breather: on the sloping face behind the gearbox, right half. That face runs from (178, 88) to (228, 56)
BN = (32 / 59.3633, 50 / 59.3633); BY, BZ = 204, 88 - 26 * 32 / 50; BX = -46
def on_breather(h): return '%s, %.2f, %.2f' % (BX, BY + h * BN[0], BZ + h * BN[1])
# Joint screws: y, z, thread size, and the x of the face that the head seats on (65 alternator chest floor, 60 outer face, 54.6 swingarm pivot face).
# why: the third screw stands at (-66, -40), moved from (-62, -44), to leave metal beside the main bearing feed, which now passes there
# Placed where a 7 mm column of metal runs through both halves clear of every chamber, bore and drilling (model/checks/landmap.py, model/checks/landpick.py). The original engine has fifteen: seven M7 and eight M6
SCREWS = [(-108, 20, 6, 65), (-84, -12, 7, 65), (-66, -40, 7, 65), (-33, -66, 7, 65), (8, -93, 6, 60), (58, -88, 7, 60), (106, -88, 6, 60), (148, -85, 6, 60),
          (207, -28, 6, 60), (212, 12, 6, 54.6), (204, 60, 6, 54.6), (180, 76, 6, 60), (131, 81.3, 6, 60), (87, 55, 7, 65), (60, -35, 7, 65), (-23, 112, 7, 65),
          (67.1, -13.6, 6, 65)]
# why: the last screw stands beside the narrow strip of joint face between the crank chamber and the gearbox, whose nearest screws were 44 and 52 mm away. The rear cylinder's bore leaves no room for one on the strip's other side
DOWELLED = (1, 11, 14, 16)   # joint screws with a ring dowel round them: the first two are far apart, so that a small gap at each turns one half very little on the other. The others carry sliding force, beside the crank chamber and between the cylinders
DOWEL_D, DOWEL_IN = 10, 6
DOWEL_M7 = (11, 8)   # the ring dowel round an M7 screw: outside diameter and bore (assumed)
def dowel_d(i): return DOWEL_M7[0] if SCREWS[i - 1][2] == 7 else DOWEL_D
DOWEL_SETS = [(name, [i for i in DOWELLED if SCREWS[i - 1][2] == d]) for name, d in (('case_dowels', 6), ('case_dowels_m7', 7))]
STOP_TURN = 80       # the main shells' stop pins, from the rear horizontal, over the top: clear of the oil channel and of the firing load
CASE_PIN = (-27.4, -39.1)   # the pin that sets each barrel's angle, in the barrel's own axes. It stood 1.1 mm from the wider mouth of a stud's hole (#252)
STOP_PIN = '%.3f, %.3f' % (21 * math.cos(math.radians(STOP_TURN)), 21 * math.sin(math.radians(STOP_TURN)))
# Screws of the two side covers: y, z, whether a ring dowel stands round the screw, and, for a boss outside the chest, the point in the chest's wall that its web runs to
# why: placed where a 13 mm boss clears the chains, the gears, the starter, the oil valve and the barrels. The gaps between neighbouring screws are 40 to 85 mm
LEFT_COVER = [(-98.4, 57, 0, None), (-61.8, 114.4, 0, (-55.3, 108.9)), (7.7, 119.1, 0, None), (52.9, 98.7, 1, None), (99, 67.3, 0, None), (83.2, -0.2, 0, None),
              (51.8, -55.2, 0, None), (-20, -82, 0, None), (-84, -69.6, 0, None), (-133.7, -50.1, 1, None), (-139.7, 2.6, 0, None)]
def round_clutch(deg, r): return tuple(round(c + r * f(math.radians(deg)), 2) for c, f in ((96.45, math.cos), (14.24, math.sin)))
RIGHT_COVER = [(79, -72.2, 0, None), (22.2, -96.4, 0, None), (-40.2, -72, 0, None), (-87.5, -22.1, 0, None), (-121.1, 30.1, 1, None), (-76.5, 79.3, 0, None),
               (-27.3, 136.8, 0, None), (31.4, 117.6, 0, (28.9, 112.7))]
RIGHT_COVER += [round_clutch(d, 86) + (int(d == -50), round_clutch(d, 77.5)) for d in (-50, -5, 40, 85)]
STARTER_SCREWS = [(-142.64, -8.32), (-90.42, -44.89)]
def spots(S, r): return ' + '.join('circle(r: %s, center: [%s, %s])' % (r, y, z) for y, z, *_ in S)
def webs(S): return ' + '.join('slot(from: [%s, %s], to: [%s, %s], width: 13)' % (y, z, *w) for y, z, _, w in S if w)
def at(S): return '[%s]' % ', '.join('[%s, %s]' % (y, z) for y, z, *_ in S)
def cover_bosses(S, face, inward):
    """The bosses inside the chest's wall that take a side cover's screws. inward: +1 if the engine's middle is toward +x."""
    way = '' if inward > 0 else ', down: true'
    L = ["  // why: bosses in the chest's wall take the side cover's M6 screws. The covers had no screws before. A boss that stands outside the wall is joined to it by a web",
         '  // rough: the spacing and the clamp load are not calculated. The joint is sealed by a film of sealant, which is not drawn',
         '  sketch cover_boss_plan on yz(%s) { bosses = %s + (%s - offset(chest_shape(1), -5)) }' % (face, spots([s for s in S if not s[3]], 6.5), webs(S)),
         '  cover_bosses = extrude(cover_boss_plan, 22%s)' % way]
    return '\n'.join(L) + '\n'
def cover_taps(S, face, inward, depth, thread):
    L = ['  frame cover_face = place(origin: [%s, 0, 0], z: [%s, 0, 0], x: [0, 1, 0])' % (face, -inward)]
    flip = lambda T: [(y, z if inward < 0 else -z) for y, z, *_ in T]     # the frame's second axis is turned over where it looks toward -x
    L.append('  cover_taps = hole(cover_face, at: %s, thread: "M6", depth: %s, thread_depth: %s)' % (at(flip(S)), depth, thread))
    L.append('  cover_dowel_holes = hole(cover_face, at: %s, d: 9, depth: 5.25)' % at(flip([s for s in S if s[2]])))
    return '\n'.join(L) + '\n'
def cover_part(name, S, face, out, thick):
    """Write a side cover's screw holes, dowel holes and frames between the marked lines of its part file."""
    q = P + name + '.part.txt'; t = open(q).read(); flip = lambda T: [(y, z if out < 0 else -z) for y, z, *_ in T]
    L = ['  frame screw_face = place(origin: [%s, 0, 0], z: [%s, 0, 0], x: [0, 1, 0])' % (face, -out),
         '  screw_holes = hole(screw_face, at: %s, d: 6.6)' % at(flip(S)),
         '  dowel_holes = hole(screw_face, at: %s, d: 9, depth: 5.25)' % at(flip([s for s in S if s[2]]))]
    L += ['  frame screw_%d = place(origin: [%s, %s, %s], z: [%s, 0, 0], x: [0, 1, 0])' % (i, face + out * thick, y, z, out) for i, (y, z, *_) in enumerate(S, 1)]
    L += ['  frame dowel_%d = place(origin: [%s, %s, %s], z: [1, 0, 0], x: [0, 1, 0])' % (i, face, y, z) for i, (y, z) in enumerate([s[:2] for s in S if s[2]], 1)]
    solid = ['  sketch screw_boss_plan on yz(%s) { bosses = %s + (%s - offset(chest_shape(1), -5)) }' % (face, spots([s for s in S if not s[3]], 6.5), webs(S)),
             '  screw_bosses = extrude(screw_boss_plan, %s%s)' % (thick, '' if out > 0 else ', down: true')]
    for mark, body in (('screw bosses', '\n'.join(solid)), ('screw holes', '\n'.join(L))):
        t, n = _re.subn(r'(  // %s, written by cases.py\n).*?(  // end of %s\n)' % (mark, mark), lambda m: m[1] + body + '\n' + m[2], t, flags=_re.S)
        if n != 1: raise SystemExit('%s: the marked lines for its %s are missing' % (name, mark))
    open(q, 'w').write(t)
SCREW_ISLANDS = ''.join(' - circle(r: %s, center: [%s, %s])' % (8.5 if i in (14, 16) else 7.5, y, z) for i, (y, z, d, x) in enumerate(SCREWS, 1))   # 3 mm of metal round the dowels at screws 14 and 16, and no thin slot beside it in the right half
def left_screws():
    L = ['  // why: seventeen screws hold the halves together, seven M7 and ten M6 (the original has fifteen). Each passes through a full-depth boss in this half, with its head on the outer face or the alternator chest floor, and screws into the right half. The seats are to be spot-faced when the case is machined; the spot faces are not drawn. Positions are assumed, not taken from the original',
         '  // why: the clamp of the screws is worked out for 9 N m on M6 and 15 N m on M7 (tools/strength/case/joint.py, D-55)', '  // rough: the sealing of the joint between screws is not calculated. The two screws on the swingarm pivot face stand 23 and 26 mm from the pivot centre; the swingarm is not drawn, so their room beside its boss is unchecked']
    for seat, name in ((65, 'chest'), (60, 'side'), (54.6, 'pivot')):
        L.append('  frame joint_seat_%s = place(origin: [%s, 0, 0], z: [1, 0, 0], x: [0, 1, 0])' % (name, seat))
        for d, clear, face in ((7, 7.6, 16), (6, 6.6, 13)):
            pts = ['[%s, %s]' % (y, z) for y, z, dd, x in SCREWS if dd == d and x == seat]
            if pts: L.append('  joint_holes_%s_m%d = hole(joint_seat_%s, at: [%s], d: %s)' % (name, d, name, ', '.join(pts), clear))
    L.append('  // why: two ring dowels, round joint screws %d and %d, are meant to line the halves up. Two more, round screw %d behind the crank chamber and screw %d between the cylinders, are meant to carry the sliding force there, because the friction under those screws is calculated to be less than it (#14, D-55). The shared bores are finished with the halves dowelled and bolted together' % DOWELLED)
    L.append('  frame dowel_face = place(origin: [0, 0, 0], z: [-1, 0, 0], x: [0, 1, 0])')
    for name, on in DOWEL_SETS: L.append('  %s = hole(dowel_face, at: [%s], d: %s, depth: %s)' % (name, ', '.join('[%s, %s]' % (SCREWS[i - 1][0], -SCREWS[i - 1][1]) for i in on), dowel_d(on[0]), DOWEL_IN + 0.3))
    for i in DOWELLED: L.append('  frame case_dowel_%d = place(origin: [0, %s, %s], z: [1, 0, 0], x: [0, 1, 0])' % (i, SCREWS[i - 1][0], SCREWS[i - 1][1]))
    for i, (y, z, d, x) in enumerate(SCREWS, 1):
        L.append('  frame joint_screw_%d = place(origin: [%s, %s, %s], z: [1, 0, 0], x: [0, 1, 0])' % (i, x, y, z))
    return '\n'.join(L) + '\n'
def right_screws():
    L = ['  // Tapped holes for the seventeen joint screws, which enter from the left half',
         '  frame joint_taps = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])']
    for d, depth, td in ((7, 19, 17), (6, 17, 15)):
        pts = ['[%s, %s]' % (y, z) for i, (y, z, dd, x) in enumerate(SCREWS, 1) if dd == d and i not in DOWELLED]
        L.append('  joint_taps_m%d = hole(joint_taps, at: [%s], thread: "M%d", depth: %s, thread_depth: %s)' % (d, ', '.join(pts), d, depth, td))
    L.append('  // why: the dowelled holes are counterbored for the ring dowel and tapped 5 mm deeper, so that their screws keep the same length of thread')
    for (name, on), (d, depth, td) in zip(DOWEL_SETS, ((6, 23, 21), (7, 24, 22))):
        pts = ', '.join('[%s, %s]' % SCREWS[i - 1][:2] for i in on)
        L.append('  %s = hole(joint_taps, at: [%s], d: %s, depth: %s)' % (name, pts, dowel_d(on[0]), DOWEL_IN + 0.3))
        L.append('  joint_taps_dowelled_m%d = hole(joint_taps, at: [%s], thread: "M%d", depth: %s, thread_depth: %s)' % (d, pts, d, depth, td))
    return '\n'.join(L) + '\n'
COMMON='''  param deck: length = 116 in 105..119 "Deck height up each cylinder axis"
  let af = 49.9 deg
  let ar = 27.1 deg
  let half_w = 60
  let chest_w = 95
  let lay_y = -15.5655
  let lay_z = 77.1964
  let main_y = 96.45
  let main_z = 14.24
  let out_y = 150.2
  let out_z = 30.8
  // PLACEHOLDER interface, measured from the engine scan of an SXV 550; confirm on the RXV 450 before anything is made
  param pivot_y: length = 211.5 in 200..220 "Swingarm pivot A, behind the crank"
  param pivot_z: length = 35.5 in 25..45 "Swingarm pivot A, above the crank"
  param rear_y: length = 185.4 in 175..195 "Lower rear mount B, behind the crank"
  param rear_z: length = -78.7 in -90..-70 "Lower rear mount B, above the crank"
  param top_y: length = -32.3 in -40..-25 "Upper mount D, behind the crank"
  param top_z: length = 173.8 in 165..182 "Upper mount D, above the crank"
  // why: the rear edge below the swingarm pivot follows the original engine's outline, so that the case is meant to clear the frame's lower beam. It stood up to 8 mm inside the beam before
  // The gear selector's axes: the drum, the shaft that the pedal turns, the two shafts that the forks slide on and the pivot of the index lever
  // why: each keeps its place beside the gears in the original engine, as read from Aprilia's drawings, so that the original's parts are meant to fit
  // rough: only the selector shaft is measured (engine scan). The others are scaled from drawings, to about 5 mm, and moved up to 5 mm to clear each other
  let drum_y = 136
  let drum_z = -39
  let sel_y = 190.3
  let sel_z = -33.4
  let front_fork_y = 110
  let front_fork_z = -24
  let rear_fork_y = 161
  let rear_fork_z = -18.3
  let lever_y = 170.8
  let lever_z = -49.5
  let core_shape = formula(k, is: polygon([[-128.66, 27.30], [-29.30, 145.30], [108.03, 75.02], [126, 88], [178, 88], [228, 56], [228, 18], [215, -30], [206, -42], [200.5, -52], [194.7, -66], [194.7, -81.5], [183, -97], [170, -100], [-30, -100], [-72, -55]], corner: [5, 6, 5, 10, 14, 14, 12, 8, 8, 8, 6, 6, 6, 8, 16, 14]))
  // The room for the selector: the drum and its ratchet, the ears of the lock plate, the shaft with its arm and spring, and the index lever
  let sel_room = formula(k, is: offset(offset(circle(r: 26.5, center: [drum_y, drum_z]) + circle(r: 10.5, center: [front_fork_y, front_fork_z]) + circle(r: 9.5, center: [112.5, -57]) + circle(r: 10.5, center: [sel_y, sel_z]) + circle(r: 9.5, center: [lever_y, lever_z]) + polygon([[134, -12.6], [190.3, -22.9], [190.3, -43.9], [176, -58], [150, -59]]), 6), -6))
  // The same with room for the lower two screws of the selector's plate
  let sel_front = formula(k, is: offset(offset(sel_room(1) + circle(r: 7.5, center: [124, -70]) + circle(r: 7.2, center: [145.5, -69]), 6), -6))
  // why: the second circle at the front fork's shaft is room for the fork to swing out of the drum when the engine is put together
  let box_shape = formula(k, is: circle(r: 33, center: [main_y, main_z]) + circle(r: 47.5, center: [out_y, out_z]) + sel_front(1) + circle(r: 10.5, center: [101.5, -26]) + polygon([[96.45, -18.8], [128, -59], [186, -59], [197, -30], [197, 45], [150.2, 78.3], [96.45, 47.2]], corner: 4))
'''
def frames():
    return '''  frame front_deck = place(origin: [-10.2, -deck * sin(af), deck * cos(af)], z: [0, -sin(af), cos(af)], x: [-1, 0, 0])
  frame rear_deck = place(origin: [10.2, deck * sin(ar), deck * cos(ar)], z: [0, sin(ar), cos(ar)], x: [1, 0, 0])
  // The selector's shafts. The selector shaft's second axis points to the drum, and the pawl carrier's points the same way
  frame selector_axis = place(origin: [0, sel_y, sel_z], z: [1, 0, 0], x: [0, drum_y - sel_y, drum_z - sel_z])
  frame carrier_axis = place(origin: [0, drum_y, drum_z], z: [1, 0, 0], x: [0, drum_y - sel_y, drum_z - sel_z])
  frame drum_axis = place(origin: [0, drum_y, drum_z], z: [1, 0, 0], x: [0, 1, 0])
  frame front_fork_axis = place(origin: [0, front_fork_y, front_fork_z], z: [1, 0, 0], x: [0, 1, 0])
  frame rear_fork_axis = place(origin: [0, rear_fork_y, rear_fork_z], z: [1, 0, 0], x: [0, 1, 0])
  // Cuts start 1 mm above each deck so that no skin is left on the face
  frame front_cut = place(origin: [-10.2, -(deck + 1) * sin(af), (deck + 1) * cos(af)], z: [0, -sin(af), cos(af)], x: [-1, 0, 0])
  frame rear_cut = place(origin: [10.2, (deck + 1) * sin(ar), (deck + 1) * cos(ar)], z: [0, sin(ar), cos(ar)], x: [1, 0, 0])
'''

# Coring added for issue 52 (the owner saw large solid volumes in the cases). Pockets beside each cylinder bore are laid out along (a) and across (c) the bore axis.
import math as _m
def _bore_rect(turn_deg, a0, a1, c0, c1):
    t = _m.radians(turn_deg); ax = (_m.cos(t), _m.sin(t)); ac = (ax[1], -ax[0])
    a, c = (a0 + a1) / 2, (c0 + c1) / 2
    return 'rect(%s, %s, center: [%.2f, %.2f], turn: %s deg, corner: 4)' % (a1 - a0, c1 - c0, a * ax[0] + c * ac[0], a * ax[1] + c * ac[1], turn_deg)
# The cylinder studs screw into the deck with an M12 end (#252). Each hole is drilled 33.5 mm deep from the deck, tapped to 31 mm, and opened out for its first 1.5 mm so that the thread does not lift the joint face.
# The pockets under the studs stop at STUD_FLOOR, measured up the bore axis from the crank, which leaves 6 mm below each hole. The four pockets that had less than 12 mm of height left are filled
STUD_FLOOR = 76.5
import re as _re
_AF, _AR = (float(_re.search(r'let %s = ([\d.]+) deg' % k, COMMON).group(1)) for k in ('af', 'ar'))
FRONT_T, REAR_T = float('%g' % (90 + _AF)), float('%g' % (90 - _AR))   # bore axes in the yz plane, from the one definition of the cylinder angles in COMMON
# Oil to the cylinder heads: one drilling up through each deck, barrel, gasket and head, in a cylinder's own axes. The front head is fed from the clean gallery in the right half; the rear head from the channel behind the left main shell, which runs further round for it
HX, HY = 52, -32
OFFSET = float(_re.search(r'frame rear_deck = place\(origin: \[([\d.]+)', frames()).group(1))          # each cylinder's distance from the centre plane, as the deck frames have it
def on_deck(hand, along):          # the riser at the deck, engine axes. along: distance up the bore axis from the crank
    t, x, y = (-math.radians(_AF), -OFFSET - HX, -HY) if hand > 0 else (math.radians(_AR), OFFSET + HX, HY)
    return (x, along * math.sin(t) + y * math.cos(t), along * math.cos(t) - y * math.sin(t))
FEED_F, FEED_R = (-51.5, GY, GZ), (49.5, -17.3, 13.5)          # where the drilling for the front head leaves the gallery, and the one for the rear head leaves the channel
def on_line(a, b, t, dx=0):        # t mm from a toward b, past b if t is negative, then moved by dx along the crank
    L = math.dist(a, b); t = t if t >= 0 else L - t
    return '%.2f, %.2f, %.2f' % tuple(p + (q - p) * t / L + d for p, q, d in zip(a, b, (dx, 0, 0)))
DECK = float(_re.search(r'param deck: length = ([\d.]+)', COMMON).group(1))
DECK_F, DECK_R = on_deck(1, DECK), on_deck(-1, DECK)
# Oil jets for the pistons, fed from the rear head's oil drilling (issue #296). Their places are worked out in pistonjets.py
_JET = {'front': _AF, 'rear': _AR}, OFFSET
JETS = pistonjets.layout(*_JET, (FEED_R, DECK_R)); JET_FRONT = pistonjets.front_exhaust(*_JET, (FEED_F, DECK_F)); JET_PIPE = pistonjets.rear_exhaust(*_JET, (FEED_R, DECK_R))
CHANNEL_L = 'round((circle(r: 23.5) - circle(r: 19)) & polygon([[0, 0], %s, %s, %s, %s]), 1)' % (_arc(30, 137), _arc(36, SHELL_TURN - 8), _arc(36, 195), _arc(30, GA + 360 + 6))
CHANNEL_END = 'round((circle(r: 23.5) - circle(r: 19)) & polygon([[0, 0], %s, %s]), 1)' % (_arc(30, 135), _arc(30, 151))
# The drain from the alternator chest to the pump, in the floor: from the chest to a point on the joint face, and on to the inner end of the pump pocket
DRAIN_L, DRAIN_J, DRAIN_R = (65, 14, -78.1), (0, 65.5, -78.5), (-52, 53, -79.5)
FEED_UX, RETURN_UX = -45, -24      # the two hose unions on the front face
KEEP = ' - circle(r: 17, center: [lay_y, lay_z]) - offset(box_shape(1), 5) - circle(r: 61)' + ''.join(' - circle(r: 10, center: [%s, %s])' % (y, z) for y, z, d, x in SCREWS)
PIVOT_POCKET = 'offset(offset((offset(core_shape(1), -5) & rect(26, 27, center: [216.5, -23.5])) - circle(r: 15, center: [sel_y, sel_z]) - circle(r: 8.3, center: [%s, %s]) - circle(r: 8, center: [212, 12]), -2.5), 2.5)' % SCREWS[8][:2]
# Oil passages that cross the joint, each inside an O-ring in a groove in the right half's joint face. One ring goes round both galleries, because they stand too close together for two
# why: the ring stands between the galleries and the outside and the crank chamber. The land between the two galleries is not sealed; about 0.1 ml a minute is calculated to pass across it, unfiltered, through a gap of 0.01 mm
SEAL_IN, SEAL_W, SEAL_DEEP = 5, 1.9, 1.1       # the galleries' groove: inner radius round each gallery's centre, width and depth, for a ring 16 x 1.5
DRAIN_SEAL = 4.85                                # the chest drain's groove, inner radius, for a ring 10 x 1.5
def round_galleries(r): return 'slot(from: [%s, %s], to: [%s, %s], width: %s)' % (GY, GZ, DY, DZ, round(2 * r, 2))
def joint_seals(hand):
    way = ', down: true' if hand < 0 else ''
    L = ['  // why: more metal round the two galleries at the joint, so that the groove for their seal has a wall outside it',
         '  sketch gallery_pad_plan on yz { pad = %s }' % round_galleries(9.2), '  gallery_pad = extrude(gallery_pad_plan, 9%s)' % way]
    return '\n'.join(L) + '\n'
SEAL_GROOVES = '''  // why: each oil passage that crosses the joint has an O-ring round it in a groove in this half. The first drafts relied on the sealant
  sketch seal_groove_plan on yz { grooves = %s - %s + circle(r: %s, center: [%s, %s]) - circle(r: %s, center: [%s, %s]) }
  seal_grooves = cut(seal_groove_plan, depth: %s)
  frame gallery_seal = place(origin: [0, %s, %s], z: [1, 0, 0], x: [0, %.5f, %.5f])
  frame drain_seal = place(origin: [0, %s, %s], z: [1, 0, 0], x: [0, 1, 0])
''' % (round_galleries(SEAL_IN + SEAL_W), round_galleries(SEAL_IN), DRAIN_SEAL + SEAL_W, *DRAIN_J[1:], DRAIN_SEAL, *DRAIN_J[1:], SEAL_DEEP, round((GY + DY) / 2, 3), round((GZ + DZ) / 2, 3), *FU, *DRAIN_J[1:])
LUG_POCKET = 'offset(offset(offset(core_shape(1), -5) & rect(14, 33, center: [165, -80.5]), -3), 3)'
# Pockets that take out metal which carries little load (issue 207). Each is cut straight along the crank axis, from the joint face or from a side chest, so that a core can be drawn out of it.
# What has to stay: 5 mm to every wall, bore and drilling, 8 mm round a joint screw's axis (9 mm for M7), 12.5 mm round a cylinder stud's axis, and 8 mm round the swingarm pivot's bore
def pocket_plan(raw): return 'offset(offset(%s, -3), 3)' % raw
_ROUND = ''.join(' - circle(r: %s, center: [%s, %s])' % (9 if d == 7 else 8, y, z) for y, z, d, x in SCREWS[8:14]) + ' - circle(r: 17, center: [211.5, 35.5]) - rect(40, 37, center: [218.5, -23.5])'
BOX_TOP, BOX_REAR = 'rect(82, 45, center: [149, 62.5])', 'rect(50, 118, center: [210, 1])'          # both reach into the gearbox, so that nothing is left between
def box_wall(area, *stay): return pocket_plan('((offset(core_shape(1), -5) & (%s))%s%s)' % (area, _ROUND, ''.join(' - ' + s for s in stay)))
BOX_X, TOP_X, REAR_X = 35, 56, 49.5          # how far the gearbox's walls are cut back at first, and then above and behind the bearings; the swingarm pivot's face is at 54.6
STAY_L = ('circle(r: 13, center: [190.3, -33.4])', 'circle(r: 9, center: [116.23, 78.42])', 'circle(r: 9, center: [109.5, 73])', 'circle(r: 11, center: [150, 84])')          # the selector shaft's seal and the chain guard's screws
STAY_R = ('slot(from: [%.1f, %.1f], to: [%.1f, %.1f], width: 21)' % (BY, BZ, BY - 30 * BN[0], BZ - 30 * BN[1]), 'rect(60, 6, center: [190, out_z])', 'circle(r: 31, center: [out_y, out_z])', '((circle(r: 40, center: [out_y, out_z]) - circle(r: 8.4, center: [134, -8]) - circle(r: 8.4, center: [172, -8])) & rect(90, 40, center: [out_y, out_z - 26]))', 'circle(r: 31, center: [main_y, main_z])', '(circle(r: 33, center: [main_y, main_z]) & rect(80, 40, center: [main_y, main_z + 22]))')          # the gearbox breather, the rib behind the output bearing, and the housings of that bearing and the mainshaft's
SPARE_L = [('front_joint', 0, 27, [(-50.8, -54.6), (-48.2, -53.1), (-46.6, -49.8), (-52.6, -42.8), (-54.2, -41.9), (-56.6, -42.4), (-58.4, -45.6), (-53.8, -50.9)]),
           ('front_deck_a', 65, 18, [(-101.1, 25.6), (-98.6, 26.2), (-95.4, 30.9), (-101.4, 37.6), (-102.9, 44.4), (-105.4, 46.1), (-112.4, 39.1), (-113.8, 35.4), (-107.6, 28.4)]),
           ('front_deck_b', 65, 18, [(-47.1, 88.6), (-45.4, 89.2), (-40.7, 94.6), (-44.6, 99.4), (-48.6, 101.4), (-54.4, 98.6), (-56.1, 96.1), (-53.6, 92.9)])]
SPARE_R = [('front_joint', 0, 27, [(-44.2, -64.3), (-41.5, -62.8), (-38.6, -57.0), (-53.0, -42.5), (-54.5, -41.5), (-56.7, -42.3), (-58.4, -45.5), (-53.9, -50.8), (-52.4, -54.5), (-47.2, -59.8)]),
           ('front_floor', 0, 7.5, [(-22.7, -95), (-19.7, -92), (-19.7, -79.3), (-18.2, -77), (-19.7, -69.5), (-22.2, -67.8), (-29, -74.5), (-35, -75.3), (-38, -73.8), (-42.5, -67), (-45.5, -65.5), (-50.2, -70.3), (-30.5, -92.2)]),
           ('well_joint', 0, 21, [(41, -74), (41, -56.8), (34.6, -56.8), (34.6, -74)]),
           ('rear_deck_a', 65, 18, [(-4.4, 75.3), (1.8, 75), (5, 78.2), (2, 86.5), (2, 94), (7.8, 98.3), (11, 103.7), (15.5, 109), (14.8, 111.2), (7.8, 115.2), (-0.7, 100.7), (-8.2, 87.2), (-4.4, 81.2)]),
           ('rear_deck_b', 65, 18, [(81.3, 62.3), (86.8, 66.2), (91.3, 75.2), (90.5, 77.5), (81.3, 83), (78.1, 79.7), (78.8, 73), (75.8, 66.2), (77.5, 63.8)])]
def spare_pockets(hand):
    """The pockets above, for the left half (1) or the right (-1)."""
    stay, spare = (STAY_L, SPARE_L) if hand > 0 else (STAY_R, SPARE_R)
    stay_mount = ('circle(r: 12, center: [198, -50])',)          # the corner above the lower rear mount, where the pockets had halved the landing force that it carries (#14, #207)
    L = ['  // why: metal that carries little load is taken out here (#207). The gearbox walls were 10 to 20 mm thick at the top and at the rear, where the round bearing housings had set the shape of the whole box; they are cut back to 5 mm from the outside, first over the full length of the gears and then above and behind the bearings. The other pockets stand in thick corners beside the crank chamber and below the cylinder decks',
         '  // rough: the oil that a pocket below a deck holds is not worked out']
    def cut(name, x, depth, plan):
        L.append('  sketch %s_plan on yz(%s) { pocket = %s }' % (name, x if hand > 0 else depth - x, plan))
        L.append('  %s = cut(%s_plan, depth: %s)' % (name, name, depth))
    cut('box_wall_core', BOX_X, BOX_X, box_wall(BOX_TOP + ' + ' + BOX_REAR, *stay_mount))
    cut('box_top_core', TOP_X, TOP_X - BOX_X + .5, box_wall(BOX_TOP, *stay))
    cut('box_rear_core', REAR_X, REAR_X - BOX_X + .5, box_wall(BOX_REAR, *stay, *stay_mount))
    for name, x, depth, points in spare:
        cut(name + '_core', x or depth, depth, pocket_plan('polygon([%s])' % ', '.join('[%s, %s]' % q for q in points)))
    if hand > 0:
        L.append('  // why: the chain pulls the output shaft\'s left bearing to the rear, which bends the 5 mm end wall between that bearing and the gearbox\'s front and top walls. It is 10 mm thick there, except under the bearing\'s retaining plate (#207)')
        L.append('  sketch end_wall_pad_plan on yz(56.5) { pad = offset(offset((polygon([[out_y, out_z], [168.3, 98.4], [131.7, 97], [105.2, 84.4], [92, 61.8], [78, 52], [66, 38], [66, 20], [92, 20]]) & offset(core_shape(1), -4)) - circle(r: 31.3, center: [out_y, out_z]) - circle(r: 8.8, center: [out_y - 30.31, out_z + 17.5]), -3), 3) }')
        L.append('  end_wall_pad = extrude(end_wall_pad_plan, 5.5, down: true)')
        L.append('  end_wall_pad_foot = fillet(edges(near: [56, 162.03, 75]), 2.5)')          # it passes about 0.6 mm below the edge of the bearing's retaining plate
        L.append('  // why: a warm bearing can only push on its seat, and pushes the rear of its boss against the box\'s rear wall. The end wall is 10 mm thick between the two (#207)')
        L.append('  sketch end_wall_rear_plan on yz(56.5) { pad = offset(offset(rect(24, 56, center: [180, out_z - 6]) - circle(r: 31.3, center: [out_y, out_z]) - circle(r: 8.8, center: [out_y + 30.31, out_z + 17.5]), -2), 2) }')
        L.append('  end_wall_rear = extrude(end_wall_rear_plan, 5.5, down: true)')
        L.append('  end_wall_rear_foot = fillet(edges(near: [56, 181.5, out_z]), 2.5)')
        L.append('  end_wall_pad_corners = fillet(edges(near: [51, 96.4, 47.2]) + edges(near: [51, 108, 55.1]), 3)')
    return '\n'.join(L) + '\n'
# The hollow between the cylinders: the pocket that face_core_plan cuts there. The bosses for the separator's plate stand in two of its corners, from its end wall to SEP_X
def _corner(c, turn, y, z):
    t = _m.radians(turn); return 'circle(r: 5.5, center: [%s, %s]) + rect(6, 6, center: [%.2f, %.2f], turn: %s deg)' % (*c, c[0] + 3 * (y * _m.cos(t) - z * _m.sin(t)), c[1] + 3 * (y * _m.sin(t) + z * _m.cos(t)), turn)
LAY = [float(_re.search(r'let lay_%s = ([-\d.]+)' % k, COMMON).group(1)) for k in 'yz']
SEP_BOSSES = _corner(SEP_SCREWS[0], FRONT_T, 1, 1) + ' + ' + _corner(SEP_SCREWS[1], REAR_T, 1, -1)
HOLLOW = 'offset(offset(offset(core_shape(1), -5) - circle(r: 66) - rect(89, 104, center: [-61.57, 51.85], turn: %s deg) - rect(89, 104, center: [36.67, 71.66], turn: %s deg) - circle(r: 12.5, center: [%s, %s]) - circle(r: 8.5, center: [%s, %s]), -3), 3) & circle(r: 40, center: [%s, %s])' % (FRONT_T, REAR_T, *LAY, *SCREWS[15][:2], *SCREWS[15][:2])
left='''partdown 2
part "Crankcase, left half" {
  material "A356-T6" (density: 0.00268 g/mm3)
  color "#b9bcc0"
  made by cast then heat_treat then machine as "Sand casting"
'''+COMMON+'''  let chest_shape = formula(k, is: polygon([[-128.66, 27.30], [-29.30, 145.30], [108.03, 75.02], [96, 24], [72, -44], [20, -86], [-40, -86], [-112, -66], [-150, -46], [-150, -6]], corner: [5, 6, 8, 12, 14, 16, 16, 14, 12, 12]))

  // why: split on the centre plane, as the original, so the one-piece crank and the gearbox shafts drop into one half
  sketch core_plan on yz { outline = core_shape(1) }
  core = extrude(core_plan, half_w)
  sketch chest_plan on yz(half_w) { outline = chest_shape(1) }
  chest = extrude(chest_plan, chest_w - half_w)
  sketch chest_pocket_plan on yz(chest_w) { pocket = offset(chest_shape(1), -5) }
  chest_pocket = cut(chest_pocket_plan, depth: chest_w - half_w - 5)
'''+cover_bosses(LEFT_COVER, 95, -1)+'''  // why: two bosses on the chest's floor take the starter's screws, and stop 1 mm short of the second starter idler
  sketch starter_boss_plan on yz(64) { bosses = '''+spots(STARTER_SCREWS, 6.5)+''' }
  starter_bosses = extrude(starter_boss_plan, 7.5)
  // Upper frame mount D: a lug on the ridge between the decks
  sketch lug_plan on yz(68) {
    lug = polygon([[-21.78, 122], [-66, 98], [-60, 126], [top_y - 12.7, top_z - 2.9], [top_y + 12.8, top_z + 2.3]]) + circle(r: 13, center: [top_y, top_z])
  }
  top_lug = extrude(lug_plan, 10.6)
  // why: the lug met the case only along part of its foot and had a sharp corner there, so the calculated stress was too high (#14). Its foot now passes through the roof and spreads forward, a rib ties its inner side to the ridge below the spacer, and the corners at the foot are rounded. The bolt hole and the outer face have not moved
  // why: a wedge under the rear of the lug and a 6 mm radius there raise the load it is calculated to carry (#14, decision D-42)
  // rough: the loads that reach this mount from the frame are not known
  sketch lug_rib_plan on xz(37.8) { rib = polygon([[50, 125], [74, 123], [74, 160], [68, 160], [50, 144]]) }
  lug_rib = extrude(lug_rib_plan, 32.4, both: true)
  sketch lug_toe_plan on yz(50) { toe = polygon([[-34, 160], [-20.18, 160], [-20.98, 141], [-10, 124], [-10, 117.5], [-34, 117.5]]) }
  // the wedge stops 4.5 mm short of the rear cam chain's side plate, which runs past it at x = 78.5
  // why: the rib's rear face stood 0.7 mm in front of the lug's, so the radius at their foot stopped in a sharp corner at x = 68 (#14). The wedge now carries one rear face across the rib and the lug, and its top follows the rib's slope. The 6 mm radius at its foot meets the case's sloping roof, which stands above the wedge's own foot
  lug_toe = extrude(lug_toe_plan, 24)
  sketch lug_blend_plan on yz(50) { blend = offset(offset(polygon([[-34, 160], [-20.18, 160], [-20.98, 141.04], [0, 130.29], [0, 117.5], [-34, 117.5]]), 6), -6) & polygon([[-30, 145.16], [-10, 134.92], [-10, 160], [-30, 160]]) }
  lug_blend = extrude(lug_blend_plan, 28.6)
  sketch lug_toe_top_plan on xz(37.8) { above = polygon([[49, 143.11], [68, 160], [68, 161], [49, 161]]) }
  lug_toe_top = cut(lug_toe_top_plan, depth: 20, both: true)
  // the wedge passes over the head of case screw 16, at (-23, 112), so it is cut back to let the screw and its key in
  lug_key_way = cut(along: [[65, -23, 112], [80, -23, 112]], d: 16)
  lug_corner_front = fillet(edges(near: [73, -64.6, 104.5]), 4)

'''+frames()+'''
  // Crank chamber and gearbox, kept apart so the gearbox runs in its own oil
  sketch chamber_plan on yz(35) { chamber = circle(r: 61) + rect(44, 26, center: [8, -61]) }
  chamber = cut(chamber_plan, depth: 35)
  // why: a groove round the crank chamber, in line with the rod's bolt heads, is meant to give the heads 1.5 mm of running clearance with their seats 14 mm below the big-end joint. Without it the seats had to sit at 11 mm, which left 2.1 mm of metal between each head pocket and the big-end bore, and the cap failed its stress test there. The groove is 3.1 mm deep, for the head of a bolt that can be bought (#259). Toward the gearbox, where the wall is thinnest and the heads pass about 2 mm further in, it stays 1.5 mm deep
  sketch bolt_groove_plan on yz(17) { bolt_groove_ring = '''+BOLT_GROOVE+''' }
  bolt_groove = cut(bolt_groove_plan, depth: 14)
  sketch box_plan on yz(38) { box = box_shape(1) }
  gearbox = cut(box_plan, depth: 38)
  // why: the strip of joint face between the crank chamber and the gearbox was 3.5 mm wide, and it has to hold crankcase pressure and keep two oils apart. A land beside the joint widens it to about 5 mm. The land is limited in the right half by fifth gear, which has to pass it as the shafts go in. It runs 17.5 mm into each half, because the wall behind the groove for the rod's bolts was 2.0 mm thick; the land makes it 3.5 mm (#14)
  sketch joint_land_plan on yz { land = (circle(r: 34, center: [main_y, main_z]) - circle(r: 31.5, center: [main_y, main_z])) & rect(20, 44, center: [68.7, 10.1], turn: 8.4 deg) - circle(r: '''+BOLT_GROOVE_R+''') }
  joint_land = extrude(joint_land_plan, 17.5)

  // why: the side walls are cored to about 5 mm. The crank chamber is deepened to the alternator chest floor round the main bearing boss, with three ribs, one of them carrying the bearing's oil drilling; the gearbox is deepened to 5 mm from the outer face, leaving a boss round the mainshaft bearing, the selector shaft and the guard screw; the output bearing sits in the outer boss
  // why: with only the 5 mm outer wall, each main bearing leaned about 40 micrometres over its 24 mm width under firing load and the wall fell below the fatigue target (calculated). A second wall, from 37 to 45 mm from the centre plane, is meant to hold the inner end of the bearing boss. It stands 2.5 mm clear of the crank webs, and three openings let oil drain back and the core be cleared
  // rough: the oil held behind the wall and the drag on the crank are not worked out; the size of the openings is a first guess
  sketch bearing_gap_plan on yz(37) { gap = round(circle(r: 61) - circle(r: 29) - '''+GAP_RIB+''' - rect(31, 6, center: [42.06, -6.09], turn: -8.23383 deg) - rect(37, 6, center: [-16.87, 42.26], turn: 111.766 deg) - circle(r: 10, center: [-46.26, -12.80]), 5) }
  bearing_gap = cut(bearing_gap_plan, depth: 2)
  gap_corner = fillet(edges(near: [37, 39.21, 46.73]), 2)
  sketch bearing_wall_plan on yz(45) { openings = circle(d: 7, center: [50, 0.5]) + circle(d: 16, center: [-41.5, 10]) + circle(d: 17, center: [7.4, -42]) }
  bearing_wall_openings = cut(bearing_wall_plan, depth: 10)
  // why: the wall was 6 mm thick until its fatigue factor was found to be 1.22 in the left half and 1.29 in the right, against a target of 1.5 (calculated, #14, D-44). It is now 8 mm thick, and a rim 5 mm wide and 4 mm deep is left behind it round the notch. Behind the places with the highest stress, the metal is left solid from the wall to the outer wall. The corner of the gap in front of the wall is rounded beside the notch, and the upper rib in the gap runs out to the gap's edge, because its free end left a sharp corner with a high stress
  sketch rim_core_plan on yz(49) { behind = offset(offset(circle(r: 56) - circle(r: 29) - '''+RIB+''' - rect(31, 6, center: [42.06, -6.09], turn: -8.23383 deg) - rect(31, 6, center: [-15.76, 39.47], turn: 111.766 deg) - circle(r: 10, center: [-46.26, -12.80]) - circle(r: 14, center: [45, 22]) - rect(16, 36, center: [-5.14, 51.8], turn: -21.5 deg) - circle(r: 5, center: [-16, 52]) - (offset((round(rect(60, 62, center: [70 * sin(ar), 70 * cos(ar)], turn: -ar), 10) & circle(r: 66)), 5) - slot(from: [-13, 24], to: [2.5, 63], width: 26)), -3.5), 3.5) }
  rim_core = cut(rim_core_plan, depth: 4)
  sketch chamber_core_plan on yz(60) { ring = round(circle(r: 56) - circle(r: 29) - '''+RIB+''' - rect(31, 6, center: [42.06, -6.09], turn: -8.23383 deg) - rect(31, 6, center: [-15.76, 39.47], turn: 111.766 deg) - circle(r: 10, center: [-46.26, -12.80]) - circle(r: 14, center: [45, 22]) - rect(16, 36, center: [-5.14, 51.8], turn: -21.5 deg) - circle(r: 5, center: [-16, 52]), 3.5) + round(round(rect(60, 62, center: [70 * sin(ar), 70 * cos(ar)], turn: -ar), 10) & circle(r: 59), 3) }
  chamber_core = cut(chamber_core_plan, depth: 11)
  // why: on the gearbox side the hollow reaches the end of the opening in the wall below it, at 66 mm radius, next to that wall. At 59 mm all the way, the ledge met the wall in a square corner where the calculated stress rose without limit (#14). The wider part stops 5 mm short of the alternator chest's pocket, which starts at x = 58.5, so that the crank chamber and the chest stay apart
  sketch chamber_core_arm_plan on yz(53.5) { arm = round(round(rect(60, 62, center: [70 * sin(ar), 70 * cos(ar)], turn: -ar), 10) & (circle(r: 59) + (circle(r: 66) & rect(12, 60, center: [55 * sin(ar) + 25 * cos(ar), 55 * cos(ar) - 25 * sin(ar)], turn: -ar))), 3) }
  chamber_core_arm = cut(chamber_core_arm_plan, depth: 4.5)
  chamber_core_arm_corner = fillet(edges(near: [53.5, 50.1, 43]), 2)
  // why: the inside corners behind the second wall are rounded for the casting and for fatigue
  bearing_wall_corners = fillet(edges(near: [45, 20.51, 20.51]) + edges(near: [45, 5, -28.57]) + edges(near: [45, -28.9, 2]), 2.5)
  side_wall_corners = fillet(edges(near: [60, 20.51, 20.51]) + edges(near: [60, 5, -28.57]) + edges(near: [60, -28.9, 2]), 2.5)
  sketch box_core_plan on yz(56) { deep = box_shape(1) - circle(r: 28.5, center: [main_y, main_z]) - circle(r: 12, center: [sel_y, sel_z]) - circle(r: 24.5, center: [drum_y, drum_z]) - circle(r: 7, center: [146.3, -17.88]) - circle(r: 9, center: [front_fork_y, front_fork_z]) - circle(r: 9, center: [rear_fork_y, rear_fork_z]) - circle(r: 9, center: [108.83, -10.57]) - rect(14, 40, center: [main_y + 2, main_z - 40]) - rect(6, 34, center: [out_y, out_z - 60]) - rect(24, 110, center: [201, 35]) - (circle(r: 33, center: [main_y, main_z]) & rect(44, 34, center: [main_y - 14, main_z + 17])) }
  box_core = cut(box_core_plan, depth: 18)
  // why: this half carries the selector drum's smaller bearing and the left ends of both fork shafts, as the original's does. Blind seats hold the fork shafts endways
  // rough: the seats' depths are drawn to fit
  sketch fork_seat_front_plan on yz(28.5) { boss = circle(r: 9, center: [front_fork_y, front_fork_z]) + rect(20, 9, center: [front_fork_y - 11, front_fork_z - 3]) }
  fork_seat_front = extrude(fork_seat_front_plan, 28)
  sketch drum_room_plan on yz(41.9) { room = circle(r: 25, center: [drum_y, drum_z]) + circle(r: 9, center: [146.3, -17.88]) - circle(r: 9, center: [front_fork_y, front_fork_z]) - circle(r: 9, center: [rear_fork_y, rear_fork_z]) }
  drum_room = cut(drum_room_plan, depth: 4.9)
  drum_bearing_bore = cut(along: [[41, drum_y, drum_z], [48.9, drum_y, drum_z]], d: 37)
  // the gear position sensor goes in from outside, against an O-ring round its spigot
  sensor_bore = cut(along: [[48, drum_y, drum_z], [61, drum_y, drum_z]], d: 27)
  fork_bore_front = cut(along: [[28, front_fork_y, front_fork_z], [36.4, front_fork_y, front_fork_z]], d: 12)
  fork_bore_rear = cut(along: [[37, rear_fork_y, rear_fork_z], [46.6, rear_fork_y, rear_fork_z]], d: 12)
  frame left_drum_bearing = place(origin: [41.9, drum_y, drum_z], z: [1, 0, 0], x: [0, 1, 0])
  frame drum_keeper = place(origin: [41.9, 146.3, -17.88], z: [-1, 0, 0], x: [0, 1, 0])
  drum_keeper_tap = hole(drum_keeper, at: [0, 0], thread: "M5", depth: 13, thread_depth: 12.2)
  frame gear_sensor_seat = place(origin: [60, drum_y, drum_z], z: [1, 0, 0], x: [0, 1, 0])
  sensor_taps = hole(gear_sensor_seat, at: [[13.44, -13.44], [-13.44, 13.44]], thread: "M5", depth: 8, thread_depth: 7)

  // why: the thick regions outside the chambers are cored from the joint face to 5 mm walls and a 4 mm outer skin, with 4 mm ribs about every 45 to 50 mm. Metal stays round the oil gallery and the main bearing feed, the lay shaft, the starter, the idler, the oil filter seat, the guard screws and the rear mount
  sketch face_core_plan on yz(56) { pockets = offset(offset(offset(core_shape(1), -5) - circle(r: 67.6) - rect(54, 36, center: [8, -61]) - offset(box_shape(1), 5) - rect(89, 104, center: [-61.57, 51.85], turn: '''+str(FRONT_T)+''' deg) - rect(89, 104, center: [36.67, 71.66], turn: '''+str(REAR_T)+''' deg) - rect(80, 420, center: [227, 40]) - rect(66, 52, center: [186, -85]) - circle(r: 12.5, center: [lay_y, lay_z]) - '''+ISLAND+''' - '''+TISLAND+''' - '''+STRIP+''' - rect(4, 420, center: [-105, 40]) - rect(4, 420, center: [-60, 40]) - rect(4, 420, center: [60, 40]) - rect(4, 420, center: [105, 40]) - rect(4, 420, center: [150, 40]) - rect(420, 4, center: [40, -45]) - rect(420, 4, center: [40, 10]) - circle(r: 18, center: [-121.43, -33.6]) - circle(r: 9, center: [-95.41, -26.4]) - '''+FILTER_ISLAND+''' - circle(r: 9, center: [116.23, 78.42]) - circle(r: 9, center: [109.5, 73]) - circle(r: 11, center: [150, 84])'''+SCREW_ISLANDS+''', -3), 3) }
  face_core = cut(face_core_plan, depth: 56)
  // why: inside the alternator chest the pockets stopped 10 mm short of the chest floor, twice the wall used elsewhere. They now run on to 4 mm from the floor. The same islands stay under the screws, the starter, the idler, the lay shaft and the oil filter
  sketch floor_core_plan on yz(61) { deeper = offset(chest_shape(1), -5) & offset(offset(offset(core_shape(1), -5) - circle(r: 67.6) - rect(54, 36, center: [8, -61]) - offset(box_shape(1), 5) - rect(89, 104, center: [-61.57, 51.85], turn: '''+str(FRONT_T)+''' deg) - rect(89, 104, center: [36.67, 71.66], turn: '''+str(REAR_T)+''' deg) - rect(80, 420, center: [227, 40]) - rect(66, 52, center: [186, -85]) - circle(r: 12.5, center: [lay_y, lay_z]) - '''+ISLAND+''' - '''+TISLAND+''' - '''+STRIP+''' - rect(4, 420, center: [-105, 40]) - rect(4, 420, center: [-60, 40]) - rect(4, 420, center: [60, 40]) - rect(4, 420, center: [105, 40]) - rect(4, 420, center: [150, 40]) - rect(420, 4, center: [40, -45]) - rect(420, 4, center: [40, 10]) - circle(r: 18, center: [-121.43, -33.6]) - circle(r: 9, center: [-95.41, -26.4]) - '''+FILTER_ISLAND+''' - circle(r: 9, center: [116.23, 78.42]) - circle(r: 9, center: [109.5, 73]) - circle(r: 11, center: [150, 84])'''+SCREW_ISLANDS+''', -3), 3) }
  floor_core = cut(floor_core_plan, depth: 6.5)
  // why: the wall behind the gearbox, below the swingarm pivot, was solid for 30 mm. A pocket from the joint face leaves 5 mm walls, and stops 5 mm short of the pivot's faced area and of the joint screw below it. The metal round the pivot bore is not touched
  // rough: the pivot carries chain pull and suspension loads; the boxed wall that is left has not been stress-tested
  sketch pivot_core_plan on yz(55) { pocket = '''+PIVOT_POCKET+''' }
  pivot_core = cut(pivot_core_plan, depth: 55)
  // why: the lug for the lower rear mount was a solid block. A pocket ahead of the mount bore leaves 8 mm of metal round the bore and 5 mm walls elsewhere
  // rough: the lug carries the engine's weight and drive reaction; it has not been stress-tested with the pocket
  sketch lug_core_plan on yz(26.5) { pocket = '''+LUG_POCKET+''' }
  lug_core = cut(lug_core_plan, depth: 26.5)
'''+spare_pockets(1)+'''  // why: the front bore stops 33 mm into this half, so the metal behind it is cored from the alternator chest, leaving 5 mm round the bore, the deck flange and the stud bosses
  sketch blind_plan on yz(65) { pocket = rect(42, 64, center: [-63.49, 53.46], turn: '''+str(FRONT_T)+''' deg, corner: 6) }
  blind_core = cut(blind_plan, depth: 27)
  // why: each bore is round but the block left for it was square, so four thick columns ran along each bore. Pockets from the chest floor take out the columns below the head stud bosses, clear of the lay shaft, the gearbox, the crank chamber and the joint screws. The front bore ends 33 mm into this half, so its pockets go deeper than the rear bore's
  sketch front_side_plan on yz(65) {
    inside = offset(chest_shape(1), -5)
    joined = offset(offset(rect(42, 64, center: [-63.49, 53.46], turn: '''+str(FRONT_T)+''' deg, corner: 6) + '''+_bore_rect(FRONT_T, 62, STUD_FLOOR, -47, -30)+''', 3), -3)
    strips = joined'''+KEEP+'''
    raw = inside & strips
    pockets = offset(offset(raw, -2.5), 2.5)
  }
  front_side_core = cut(front_side_plan, depth: 27)
  // The side pockets go 13 mm deeper than the middle, where the bore's wall falls away
  sketch front_deep_plan on yz(38.5) {
    inside = offset(chest_shape(1), -5)
    strips = '''+_bore_rect(FRONT_T, 62, STUD_FLOOR, -47, -32)+KEEP+'''
    raw = inside & strips
    pockets = offset(offset(raw, -4), 2.5)
  }
  front_deep_core = cut(front_deep_plan, depth: 13.5)
  // why: the rear bore lies almost wholly in this half and reaches to within 12 mm of the chest floor, so its pocket is shallow, 5 mm clear of the bore
  sketch rear_side_plan on yz(65) {
    inside = offset(chest_shape(1), -5)
    joined = offset(offset('''+_bore_rect(REAR_T, 62, 87, -33.5, 33.5)+''' + '''+_bore_rect(REAR_T, 80, 104, -30, 30)+''' + '''+_bore_rect(REAR_T, 50, STUD_FLOOR, 28, 47)+''', 3), -3)
    // why: this pocket and the hollow of the crank chamber lie side by side between x = 58.5 and 60. The hollow reaches 59 mm radius, so the pocket keeps to 63 mm, which leaves 4 mm of metal, the least that the casting should have. It was 2 mm
    strips = joined'''+KEEP+''' - circle(r: 63)
    raw = inside & strips
    pockets = offset(offset(offset(offset(raw, -4), 4), 3), -3)
  }
  rear_side_core = cut(rear_side_plan, depth: 6.5)
  // why: the pocket's floor met its walls in a square corner where the calculated factor fell from 1.28 to 1.01 as the elements got smaller, against a target of 1.5 (#14). The floor and the upright corners now have a 4 mm radius. A second, deeper pocket in this floor is filled, because its mouth cut into that radius. The changes add 8 g
  rear_side_floor = fillet(edges(near: [58.5, 50, 45]), 4)
  // why: beyond the end of the scavenge well the block that held it ran on solid to the chest floor. A pocket from the chest leaves 5 mm to the end of the well and to the crank chamber
  sketch well_side_plan on yz(65) {
    inside = offset(chest_shape(1), -5)
    block = rect(44, 26, center: [8, -61]) - circle(r: 61)
    raw = inside & block
    pocket = offset(offset(raw, -2.5), 2.5)
  }
  well_side_core = cut(well_side_plan, depth: 25)

  // why: the oil drilling for the rear cylinder head passes through the hollow behind the bearing wall, and the chest's drain passes through the hollow floor, so each has a cast tube of metal round it there
  head_feed_rib = tube(along: [['''+on_line(FEED_R, DECK_R, 6)+'''], ['''+on_line(FEED_R, DECK_R, math.dist(FEED_R, DECK_R) - 8)+''']], d: 9)
  head_feed_boss = tube(along: [['''+'%.2f, %.2f, %.2f' % on_deck(-1, DECK - 0.01)+'''], ['''+'%.2f, %.2f, %.2f' % on_deck(-1, DECK - 12)+''']], d: 11)
  // why: the valve of the pistons' oil jets screws in here, across the drilling for the rear head
  jet_valve_boss = '''+pistonjets.boss(JETS)+'''
  // why: and here the hollow screw that holds the pipe to the rear piston's other jet
  pipe_valve_boss = '''+pistonjets.boss(JET_PIPE)+'''
  chest_drain_rib = tube(along: [['''+on_line(DRAIN_J, DRAIN_L, 8)+'''], ['''+on_line(DRAIN_L, DRAIN_J, 6)+''']], d: 13)
  sketch chest_drain_foot_plan on yz(14) { foot = slot(from: ['''+'%s, %s' % DRAIN_J[1:]+'''], to: ['''+'%.2f, %.2f' % tuple(DRAIN_J[i] + (DRAIN_L[i] - DRAIN_J[i]) * 14 / DRAIN_L[0] for i in (1, 2))+'''], width: 17) }
  chest_drain_foot = extrude(chest_drain_foot_plan, 14, down: true)

  // why: the hollow between the cylinders is the breather chamber. A plate screwed to these two bosses closes the hollow across its width and is the oil separator, so the gas that leaves the engine has to pass the plate's holes. The bosses stand in two corners of the hollow, clear of its lowest corner, where the oil runs away
  // rough: the bosses' faces are machined when the joint face is
  sketch separator_boss_plan on yz(61) { bosses = '''+SEP_BOSSES+''' }
  separator_bosses = extrude(separator_boss_plan, '''+str(61 - SEP_X)+''', down: true)
  // why: a narrow notch between the rear boss and the wall below the left upper lug was a sharp corner (#14). It is filled, with 3 mm radii, up to 2.5 mm from the bosses' faces, which leaves room for the separator's rubber seal
  sketch separator_boss_foot_plan on yz(61) { foot = offset(offset(circle(r: 5.5, center: [-1.9, 120.6]) + rect(60, 3, center: [2.2, 115.17], turn: 62.9 deg), 3), -3) & polygon([[-6.8, 123.1], [3.08, 118.05], [-1.48, 109.15], [-11.36, 114.2]]) }
  separator_boss_foot = extrude(separator_boss_foot_plan, '''+str(61 - SEP_X - 2.5)+''', down: true)
  outlet_boss = tube(along: [['''+on_roof(2, OUT_X)+'''], ['''+on_roof(-14, OUT_X)+''']], d: 21)

'''+joint_seals(1)+'''
  // Cylinder mouths: barrel spigot, then clearance for the piston skirt
  sketch f_mouth_plan on front_cut { m = circle(d: 86.2) }
  front_mouth = cut(f_mouth_plan, depth: 48)
  sketch f_skirt_plan on front_cut { m = circle(d: 78.5) }
  front_skirt = cut(f_skirt_plan, depth: 71)
  sketch r_mouth_plan on rear_cut { m = circle(d: 86.2) }
  rear_mouth = cut(r_mouth_plan, depth: 48)
  sketch r_skirt_plan on rear_cut { m = circle(d: 78.5) }
  // why: the cylinder bore would cut the second wall and the rib beside it in a square corner, which fell far below the fatigue target. A wider opening with rounded corners is cut first, right through to the bore, so that the bore no longer touches the wall
  sketch bearing_wall_notch_plan on yz(49) { notch = round(round(rect(60, 62, center: [70 * sin(ar), 70 * cos(ar)], turn: -ar), 10) & circle(r: 66), 3) }
  bearing_wall_notch = cut(bearing_wall_notch_plan, depth: 14)
  // why: the oil tube for the rear cylinder head ends in a sharp corner on the bearing wall, where the first 8 mm wall had its highest stress (#14), so that corner and the tube's foot are rounded
  head_feed_end = fillet(edges(near: [53, 5, 58.7]), 3)
  // why: a pocket 8 mm wide behind the wall, beside the notch, ended in a square corner with a fatigue factor of 1.24 on a fine mesh, against a target of 1.5 (calculated, #14). The pocket is filled
  sketch wall_pocket_fill_plan on yz(45) { fill = polygon([[-7, 26], [10, 26], [10, 46], [-1.5, 46]]) - (round(rect(60, 62, center: [70 * sin(ar), 70 * cos(ar)], turn: -ar), 10) & circle(r: 66)) }
  wall_pocket_fill = extrude(wall_pocket_fill_plan, 4)
  // why: the radii at the tube's foot and at the filled pocket met and left a ridge 0.6 mm wide, with a factor of 1.0 (calculated, #14). The corner of the chest beside the tube is filled to the chest's outer wall, with a hollow face of 12 mm radius
  sketch wall_web_plan on yz(49) { web = (polygon([[-10, 27], [-12, 30], [-12, 34], [-5, 40], [-2, 42.4], [0, 46], [12, 46], [12, 27]]) - (round(rect(60, 62, center: [70 * sin(ar), 70 * cos(ar)], turn: -ar), 10) & circle(r: 66))) + (polygon([[-2, 43], [-2, 55], [0, 60], [12, 60], [12, 37.7], [0, 38]]) - circle(r: 12, center: [16.3, 49.3])) }
  wall_web = extrude(wall_web_plan, 11.5)
  // A small gap behind the tube is filled too, because the filling would close it off
  sketch wall_web_plug_plan on yz(57) { plug = polygon([[-6, 52], [-6, 59], [0, 60], [0, 52]]) }
  wall_web_plug = extrude(wall_web_plug_plan, 3.5)
  tube_foot = fillet(edges(near: [49, -2, 45]) + edges(near: [49, 6, 42]), 2.5)
  wall_web_foot = fillet(edges(near: [49, 12, 33]) + edges(near: [60, 12, 33]), 3)
  wall_web_back = fillet(edges(near: [60, 4.3, 49.3]), 2)
  rear_skirt = cut(r_skirt_plan, depth: 71)
  bearing_wall_opening_edges = fillet(edges(bearing_wall_openings.walls), 2.5)
  // why: the studs' M10 ends had 22 mm of thread, which was too little for the force in a hot stud (#252). An M12 end 30.5 mm deep takes its place, and the hole is opened out for the first 1.5 mm so that the thread does not lift the joint face
  front_studs = hole(front_cut, at: [[-44, 40.5], [-44, -40.5]], thread: "M12x1.25", depth: 34.5, thread_depth: 32)
  front_stud_mouths = hole(front_cut, at: [[-44, 40.5], [-44, -40.5]], d: 12.6, depth: 2.5)
  rear_studs = hole(rear_cut, at: [[44, 40.5], [44, -40.5]], thread: "M12x1.25", depth: 34.5, thread_depth: 32)
  rear_stud_mouths = hole(rear_cut, at: [[44, 40.5], [44, -40.5]], d: 12.6, depth: 2.5)
  // Rear cam chain rises through the deck into the barrel tunnel
  sketch chain_plan on rear_cut { slot_cut = rect(14, 56, center: [71.8, -48.5], corner: 2) }
  chain_way = cut(chain_plan, depth: 15)
  // why: a pin at the edge of the joint sets this barrel's angle; the band on its spigot centres it
  front_pin_hole = hole(front_cut, at: ['''+'%s, %s' % CASE_PIN+'''], d: 4, depth: 6.3)

  // Shafts and bearings
  main_bore = cut(along: [[30, 0, 0], [66, 0, 0]], d: 41)
  // why: the shell's stop pin stands half in this bore's wall, at the outer end of the shell
  shell_pin_hole = cut(along: [[54, '''+STOP_PIN+'''], [66, '''+STOP_PIN+''']], d: 2.5)
  frame shell_pin = place(origin: [54, '''+STOP_PIN+'''], z: [1, 0, 0], x: [0, 1, 0])
  tolerance main_bore_size = size(main_bore.wall, fit: "H6")
  lay_bore = cut(along: [[-1, lay_y, lay_z], [66, lay_y, lay_z]], d: 13)
  // why: the lay shaft's left bearing sits against a shoulder and is held by an internal circlip, which is meant to stop its outer ring walking either way (not tested); its inner ring is a sliding fit on the shaft, which its bronze washer and its spacer hold endways
  sketch lay_boss_plan on yz(65) { boss = circle(d: 30, center: [lay_y, lay_z]) - circle(d: 16.5, center: [lay_y, lay_z]) }
  lay_boss = extrude(lay_boss_plan, 12)
  lay_bearing_seat = cut(along: [[68.5, lay_y, lay_z], [78, lay_y, lay_z]], d: 21)
  lay_circlip_groove = cut(along: [[73.5, lay_y, lay_z], [74.6, lay_y, lay_z]], d: 22)
  // why: a 6303 bearing, 17 x 47 x 14. The original's 6203 has too low a static rating for full torque in second gear, and here it also takes the push of the clutch release (decision D-71)
  mainshaft_bore = cut(along: [[37, main_y, main_z], [54, main_y, main_z]], d: 47)
  mainshaft_bore_corner = fillet(edges(near: [54, main_y, main_z + 23.5]), 0.8)
  // why: the shaft's end and the bearing's inner ring touched the floor of this bore. A relief 1 mm deep gives them room
  mainshaft_relief = cut(along: [[53, main_y, main_z], [55, main_y, main_z]], d: 30)
  // why: the output bearing goes in from inside the gearbox, as in the original, against a shoulder on its outer side; a plate with three screws holds it, and the oil seal goes in from outside. The first draft's pocket was closed on both sides
  sketch out_boss_plan on yz(half_w) { boss = circle(d: 78, center: [out_y, out_z]) }
  // why: a warm bearing pushes the rear of this boss against the box's rear wall, across a neck 5 mm thick (#207)
  sketch out_boss_rear_plan on yz(57) { rear = circle(r: 44.5, center: [out_y, out_z]) & rect(20, 52, center: [184, out_z]) }
  output_boss_rear = extrude(out_boss_rear_plan, 9)
  output_boss = extrude(out_boss_plan, 20)
  // why: the same bend on the outside, where the boss meets the wall
  output_boss_foot = fillet(edges(near: [60, out_y - 39, out_z]), 3)
  output_bore = cut(along: [[54, out_y, out_z], [70, out_y, out_z]], d: 52)
  output_pass = cut(along: [[37, out_y, out_z], [81, out_y, out_z]], d: 34)
  seal_bore = cut(along: [[76, out_y, out_z], [81, out_y, out_z]], d: 40)
  frame plate_seat = place(origin: [55, out_y, out_z], z: [-1, 0, 0], x: [0, 1, 0])
  plate_taps = hole(plate_seat, at: [[0, 35], [-30.31, -17.5], [30.31, -17.5]], thread: "M5", depth: 11, thread_depth: 9)
  // Two bosses for the sprocket guard screws, ahead of the sprocket and outside the chain
  sketch guard_boss_plan on yz(57) { bosses = circle(d: 13, center: [116.23, 78.42]) + circle(d: 14, center: [109.5, 73]) + circle(d: 13, center: [108.83, -10.57]) }
  guard_bosses = extrude(guard_boss_plan, 9)
  // why: the end wall beside the output shaft's bearing bends most here, so the corner between the upper boss and the chest's wall is rounded, by 2 mm. The guard's ear is relieved to stay clear of it (#207)
  guard_boss_corner = fillet(edges(near: [66, 106.361, 73.382]), 2)
  frame guard_face = place(origin: [66, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  // why: 8 deep, so that the lower hole stops short of the input shaft's bearing seat. The guard's screws go 6 mm into the case
  guard_taps = hole(guard_face, at: [[116.23, 78.42], [108.83, -10.57]], thread: "M6", depth: 8, thread_depth: 6.8)
  // why: the selector shaft leaves the case through a lip seal of the original's size, pressed in from outside. The first drafts had no seal here
  shifter_bore = cut(along: [[37, sel_y, sel_z], [61, sel_y, sel_z]], d: 15.1)
  shifter_seal_bore = cut(along: [[57, sel_y, sel_z], [61, sel_y, sel_z]], d: 21)
  frame shifter_seal_seat = place(origin: [57, sel_y, sel_z], z: [1, 0, 0], x: [0, 1, 0])
  starter_bore = cut(along: [[59, -121.43, -33.6], [66, -121.43, -33.6]], d: 26.1)

  // Frame mounts
  // why: the recess runs up past the case's sloping top, so that no thin edge of metal is left above it
  sketch pivot_relief on yz(half_w) { r = rect(40, 100, center: [214, 45]) }
  pivot_faces = cut(pivot_relief, depth: 5.4)
  pivot_bore = cut(along: [[-1, pivot_y, pivot_z], [61, pivot_y, pivot_z]], d: 17.2)
  // why: the frame's two mount lugs rise beside the case as they run back to the beam, so the recess for them climbs with them. A web across the empty lower corner of the gearbox keeps 5 mm of wall above the recess
  sketch lug_web_plan on yz(26.5) { web = polygon([[172, -63], [172, -60.2], [198, -49.4], [198, -57.5], [194.9, -63]]) }
  lug_web = extrude(lug_web_plan, 30.5)
  sketch rear_lug_plan on yz(half_w) { r = polygon([[158, -106], [158, -64], [176, -64], [200, -54], [214, -54], [214, -106]]) }
  rear_lug_faces = cut(rear_lug_plan, depth: 28.5)
  // why: on the scan the right frame lug joins the beam through a rounded corner, so the rear corners of this lug are taken off by 2 mm, which leaves 2 mm to the bolt hole. The corner is not checked on a real frame
  // The cut runs out upwards on a radius of 8 mm. It used to stop in a square step, which had the highest stress in a landing (#14)
  frame rear_lug_corner_side = place(origin: [30.5, 193.7, 0], z: [1, -1, 0], x: [1, 1, 0])
  sketch rear_lug_corner_plan on rear_lug_corner_side { corner = rect(12, 34, center: [6, -83]) + (circle(r: 8, center: [8, -66]) & rect(12, 12, center: [6, -62])) }
  rear_lug_corner = cut(rear_lug_corner_plan, depth: 12, both: true)
  // why: the recess for the frame's lug met the lug's side in a square corner, where the calculated stress rose without limit (#14)
  rear_lug_roof = fillet(edges(near: [31.5, 197.6, -55]), 3)
  // A groove of 5 mm radius along the recess's roof, 2 mm deep in the lug's side, spreads the stress of a hard landing over more metal. It meets the roof without a step, so the frame's lug keeps its room. It leaves 8 mm of flat face above the bolt's centre line, and it starts behind the gearbox's hollow, so that the 5 mm wall there keeps its thickness (#14)
  rear_lug_groove = cut(along: [[40.5, 163, -69], [34.5, 177, -69], [34.5, 201, -59], [34.5, 222, -59]], d: 10, bend: 7)
  rear_bore = cut(along: [[-1, rear_y, rear_z], [61, rear_y, rear_z]], d: 10.6)
  top_bore = cut(along: [[67, top_y, top_z], [80, top_y, top_z]], d: 10.6)

'''+left_screws()+''''''+cover_taps(LEFT_COVER, 95, -1, 19, 18)+'''  frame starter_face = place(origin: [60, 0, 0], z: [-1, 0, 0], x: [0, 1, 0])
  // why: these two holes go through to the starter gear's chest. They used to stop 1.5 mm short of it, which the point of a real drill would break. The screws need thread sealant, because oil lies on the other side
  starter_taps = hole(starter_face, at: '''+at([(y, -z) for y, z in STARTER_SCREWS])+''', thread: "M6", depth: 12.5, thread_depth: 12)
  // why: the oil filter stands in a tower cast on the front lower face, closed by a screwed cap, with its top below the starter and its lowest point above the sump floor. Oil from the pump arrives in the dirty gallery and rises through the inlet port into the tower, round the outside of the element; filtered oil leaves down the middle, through the raised seat, into the clean gallery and on up the same drilling to the left main bearing. The clean gallery carries the rest across the joint to the right main bearing
  // rough: the element's end seals are part of the bought element and are not drawn
  // why: beyond the tower the thermostat valve's bore runs outside the case's front lower face, so it has a boss of its own there
  thermostat_boss = tube(along: [['''+str(TVX - TVD - 4)+''', '''+str(DY)+''', '''+str(DZ)+'''], ['''+str(TVX - 3)+''', '''+str(DY)+''', '''+str(DZ)+''']], d: 26)
  filter_tower = tube(along: [['''+str(TX)+''', '''+out_from_foot(-4)+'''], ['''+str(TX)+''', '''+out_from_foot(30)+''']], d: 40)
  filter_bore = cut(along: [['''+str(TX)+''', '''+out_from_foot(0)+'''], ['''+str(TX)+''', '''+out_from_foot(31)+''']], d: 32)
  filter_mouth = cut(along: [['''+str(TX)+''', '''+out_from_foot(20)+'''], ['''+str(TX)+''', '''+out_from_foot(31)+''']], d: 34.6)
  // why: a bevel round the mouth holds the cap's O-ring
  filter_bevel = chamfer(edges(near: ['''+'%s, %s' % (TX + 17.3, out_from_foot(30))+''']), 2)
  filter_seat_boss = tube(along: [['''+str(TX)+''', '''+out_from_foot(-1)+'''], ['''+str(TX)+''', '''+out_from_foot(4)+''']], d: 14)
  gallery = cut(along: [[-1, '''+str(GY)+''', '''+str(GZ)+'''], ['''+str(TX + 3.5)+''', '''+str(GY)+''', '''+str(GZ)+''']], d: 8)
  // why: the dirty gallery is now the way past the oil cooler. While the oil is cold a thermostat valve, screwed in from the alternator chest, leaves the gallery's mouth open and most of the oil goes straight to the filter. As the oil warms the valve closes the mouth, and the pump's delivery has to go out through the cooler. It is meant to keep cold, thick oil out of the cooler, and to stop the cooler holding the oil too cold (not tested)
  dirty_gallery = cut(along: [[-1, '''+str(DY)+''', '''+str(DZ)+'''], ['''+str(TVX - TVD + 1)+''', '''+str(DY)+''', '''+str(DZ)+''']], d: 6)
  // why: one drilling, made down the middle of the open tower, is the filter's outlet and the left main bearing's feed, so it needs no plug. It slants 4 mm outward on its way, to reach the bearing at its oil groove
  main_feed = cut(along: [['''+str(TX)+''', '''+on_feed(FACE_R + 5)+'''], ['''+'%.2f' % (TX + (FEED_X - TX) * (FACE_R + 5) / (FACE_R + 5 - 20.5))+''', 0, 0]], d: 5)
  // why: a channel behind the shell, 5 mm wide and 3 mm deep, carries the oil from the drilling up to the shell's hole at the front of its upper half. The film there is under little pressure, and the lower half of the shell, which takes the firing load, stays plain (film calculated; not tested)
  sketch feed_channel_plan on yz('''+str(FEED_X + 2.5)+''') { channel = '''+CHANNEL_L+''' }
  feed_channel = cut(feed_channel_plan, depth: 5)
  // why: the rear cylinder head's oil. The channel runs on past the shell's hole and widens outward at its end, so that the drilling clears the notch in the second wall. A 4 mm drilling made from the deck meets it there and carries oil up to the barrel. The gallery in the floor cannot reach this deck, because the starter idler's pin stands in the way. The jet that measures the oil is in the head
  sketch feed_channel_end_plan on yz(51.5) { channel_end = '''+CHANNEL_END+''' }
  feed_channel_end = cut(feed_channel_end_plan, depth: 9)
  // rough: a 4 mm drilling about 115 mm long needs a gun drill. With it, the bearing wall's lowest fatigue factor is in model/README.md
  rear_head_feed = cut(along: [['''+on_line(FEED_R, DECK_R, 0)+'''], ['''+on_line(FEED_R, DECK_R, -2)+''']], d: 4)
'''+pistonjets.cuts(JETS)+'''
'''+pistonjets.pipe_cuts(JET_PIPE)+'''
  // why: oil that falls into the alternator chest, from the rear cam chain tunnel, had no way out. One of the pump's four rotor sets draws it from the chest's lowest corner through this drilling, made from the joint face. It is a suction line with its own rotors, so it is meant not to let crankcase gas past the breather valve (not tested)
  // rough: sealed at the joint only by the joint sealant
  chest_drain = cut(along: [['''+on_line(DRAIN_L, DRAIN_J, -6)+'''], ['''+on_line(DRAIN_J, DRAIN_L, math.dist(DRAIN_J, DRAIN_L) + 5)+''']], d: 7)
'''+strainer('drain', DRAIN_L, DRAIN_J, 8, 8, 0, 14)+'''  // why: the chest's wall has a step just above this mouth, which left a skin of 0.2 mm over it. The mouth is therefore open at the top
  drain_mouth = cut(along: [['''+', '.join('%.2f' % (v + q) for v, q in zip([float(k) for k in on_line(DRAIN_L, DRAIN_J, 4.5).split(',')], (0, 0, 4)))+'''], ['''+', '.join('%.2f' % (v + q) for v, q in zip([float(k) for k in on_line(DRAIN_J, DRAIN_L, -14).split(',')], (0, 0, 4)))+''']], d: 8)
  frame thermostat_seat = place(origin: ['''+str(TVX)+''', '''+str(DY)+''', '''+str(DZ)+'''], z: [1, 0, 0], x: [0, 1, 0])
  thermostat_tap = hole(thermostat_seat, at: [0, 0], thread: "M18x1.5", depth: '''+str(TVD)+''', thread_depth: 11)
  // why: the port into the tower starts from the valve's bore, past the valve, so it slants outward by 5 mm
  filter_inlet = cut(along: [['''+str(TX + 7)+''', '''+'%.2f, %.2f' % (DFY - NI[0], DFZ - NI[1])+'''], ['''+str(TX + 12)+''', '''+str(DY)+''', '''+str(DZ)+''']], d: 6)
  // Oil from the cooler comes back into the tower, outside the filter element, so that the element catches anything the cooler sheds
  cooler_return_boss = tube(along: [['''+on_return(17)+'''], ['''+on_return(CR_L)+''']], d: 22)
  frame cooler_return_seat = place(origin: ['''+on_return(CR_L)+'''], z: ['''+'%.5f, %.5f, %.5f' % tuple(CR_D)+'''], x: [0, '''+'%.5f, %.5f' % FU+'''])
  cooler_return_tap = hole(cooler_return_seat, at: [0, 0], thread: "M14x1.5", depth: 11, thread_depth: 8)
  frame separator_seat = place(origin: ['''+str(SEP_X)+''', 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame separator_tap_face = place(origin: ['''+str(SEP_X)+''', 0, 0], z: [-1, 0, 0], x: [0, 1, 0])
  separator_taps = hole(separator_tap_face, at: '''+at([(y, -z) for y, z in SEP_SCREWS])+''', thread: "M4", depth: 10, thread_depth: 9)
  // why: this union is the engine's outlet for gas. It stands in the second room, behind the separator
  outlet_thread = cut(along: [['''+on_roof(3, OUT_X)+'''], ['''+on_roof(-15, OUT_X)+''']], d: 12.5)
  frame crank_breather_seat = place(origin: ['''+on_roof(2, OUT_X)+'''], z: [0, '''+'%s, %s' % RN+'''], x: [1, 0, 0])
  // why: one of the pump's rotor sets draws oil and gas from the alternator chest, and the chest had no way for gas to come in. The pressure there would have fallen to half of the air's in about 5 seconds (calculated). This hole lets gas in from the second room, at the hollow's lowest corner, so the oil that the separator stops is meant to run out through it
  chest_vent = cut(along: [[59, '''+'%s, %s' % CHEST_VENT+'''], [66, '''+'%s, %s' % CHEST_VENT+''']], d: '''+str(CHEST_VENT_D)+''')
  frame world_fix = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame crank_axis = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame lay_axis = place(origin: [0, lay_y, lay_z], z: [1, 0, 0], x: [0, 1, 0])
  frame main_axis = place(origin: [0, main_y, main_z], z: [1, 0, 0], x: [0, 1, 0])
  frame out_axis = place(origin: [0, out_y, out_z], z: [1, 0, 0], x: [0, 1, 0])
  frame chain_rear = place(origin: [82, lay_y, lay_z], z: [1, 0, 0], x: [0, 0.4862, 0.8738])
  frame main_shell = place(origin: [47, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame lay_bearing = place(origin: [71, lay_y, lay_z], z: [1, 0, 0], x: [0, 1, 0])
  frame lay_circlip_seat = place(origin: [73.55, lay_y, lay_z], z: [1, 0, 0], x: [0, 1, 0])
  frame main_bearing = place(origin: [47, main_y, main_z], z: [1, 0, 0], x: [0, 1, 0])
  frame out_bearing = place(origin: [62.5, out_y, out_z], z: [1, 0, 0], x: [0, 1, 0])
  frame plate_tap_1 = place(origin: [52, out_y, out_z - 35], z: [-1, 0, 0], x: [0, 1, 0])
  frame plate_tap_2 = place(origin: [52, out_y - 30.31, out_z + 17.5], z: [-1, 0, 0], x: [0, 1, 0])
  frame plate_tap_3 = place(origin: [52, out_y + 30.31, out_z + 17.5], z: [-1, 0, 0], x: [0, 1, 0])
  frame out_seal_seat = place(origin: [76, out_y, out_z], z: [1, 0, 0], x: [0, 1, 0])
  // why: a pin pressed into each island carries a starter idler. The holes stop short of the crank chamber
  idler_pin_a = cut(along: [[45.5, -46.26, -12.80], [66, -46.26, -12.80]], d: 9)
  idler_pin_b = cut(along: [[59, -95.41, -26.40], [66, -95.41, -26.40]], d: 9)
  frame idler_a = place(origin: [72.5, -46.26, -12.80], z: [1, 0, 0], x: [0, 1, 0])
  frame idler_b = place(origin: [72.5, -95.41, -26.40], z: [1, 0, 0], x: [0, 1, 0])
  frame starter_seat = place(origin: [0, -121.43, -33.6], z: [1, 0, 0], x: [0, 1, 0])
  frame pump_axis = place(origin: [0, lay_y - 33 * sin(11.4 deg), lay_z + 33 * cos(11.4 deg)], z: [1, 0, 0], x: [0, 1, 0])
  frame filter_seat = place(origin: ['''+str(TX)+''', '''+out_from_foot(0)+'''], z: [0, '''+NO+'''], x: [1, 0, 0])
  frame top_mount = place(origin: [0, top_y, top_z], z: [1, 0, 0], x: [0, 1, 0])
  frame pivot = place(origin: [0, pivot_y, pivot_z], z: [1, 0, 0], x: [0, 1, 0])
  frame rear_mount = place(origin: [0, rear_y, rear_z], z: [1, 0, 0], x: [0, 1, 0])
  frame guard_screw_a = place(origin: [72, 116.23, 78.42], z: [1, 0, 0], x: [0, 1, 0])
  frame guard_screw_b = place(origin: [72, 108.83, -10.57], z: [1, 0, 0], x: [0, 1, 0])
}
'''
open(P+'case_left.part.txt','w').write(left)
right='''partdown 2
part "Crankcase, right half" {
  material "A356-T6" (density: 0.00268 g/mm3)
  color "#b9bcc0"
  made by cast then heat_treat then machine as "Sand casting"
'''+COMMON+'''  let pump_y = 41.95
  let pump_z = -63.6
  // why: the pump's outer rotors turn 2.4 mm off the shaft's axis, so the pump's body and its pocket stand off it too, up and to the rear. The body then has the same wall all round its rotors
  let pocket_y = pump_y + 1.92
  let pocket_z = pump_z + 1.44
  let chest_shape = formula(k, is: polygon([[-128.66, 27.30], [-29.30, 145.30], [108.03, 75.02], [40, -100], [-30, -86], [-72, -50]], corner: [5, 6, 8, 12, 14, 12]) + circle(r: 80, center: [main_y, main_z]) + circle(r: 37, center: [pump_y, pump_z]))

  sketch core_plan on yz { outline = core_shape(1) }
  core = extrude(core_plan, half_w, down: true)
  sketch chest_plan on yz(-half_w) { outline = chest_shape(1) }
  chest = extrude(chest_plan, chest_w - half_w, down: true)
  sketch chest_pocket_plan on yz(-half_w - 5) { pocket = offset(chest_shape(1), -5) }
  chest_pocket = cut(chest_pocket_plan, depth: chest_w - half_w - 5)
  // why: the selector's ratchet stands outside the drum's bearing on the clutch side, as in the original, and needs 8 mm more depth than the gears. The wall steps out round it, partly into the clutch chest, 4.5 mm short of the clutch basket
  // rough: the step is drawn to fit; its corners are sharp and its stress is not calculated
  sketch selector_house_plan on yz(-half_w) { house = offset(sel_room(1), 5) }
  selector_house = extrude(selector_house_plan, 13.5, down: true)
  // Bosses for the pin that the selector's return spring stands on, and for the right end of the selector shaft
  sketch selector_boss_plan on yz(-half_w) { bosses = circle(r: 10, center: [172.4, -35.2]) + circle(r: 11.1, center: [sel_y, sel_z]) }
  selector_bosses = extrude(selector_boss_plan, 22.5, down: true)
'''+cover_bosses(RIGHT_COVER, -95, 1)+'''  sketch lug_plan on yz(-68) {
    lug = polygon([[-32.39, 114], [22, 114], [19, 122], [6, 140], [top_y + 12.8, top_z + 2.3], [top_y - 12.7, top_z - 2.9]]) + circle(r: 13, center: [top_y, top_z])
  }
  top_lug = extrude(lug_plan, 10.6, down: true)
  // why: as in the left half, the lug's foot passes through the roof and is wider, here to the rear, with a rib on its inner side and rounded corners
  // why: the foot reaches further back, the rib is wider and a wedge fills the front corner. That raises the load it is calculated to carry (#14, decision D-42). The weakest place is where the lug meets the deck beside the front barrel, and the wedge stands 1.4 mm from that barrel (calculated)
  sketch lug_rib_plan on xz(14) { rib = polygon([[-50, 128], [-74, 122], [-74, 160], [-68, 160], [-50, 146]]) }
  lug_rib = extrude(lug_rib_plan, 38, both: true)
  sketch lug_toe_plan on yz(-50) { toe = polygon([[-26, 146], [-29, 146], [-34, 139.7], [-43, 129], [-43, 127], [-36, 123.5], [8, 123.5], [8, 130], [-26, 130]]) }
  lug_toe = extrude(lug_toe_plan, 28.6, down: true)
  lug_corner_front = fillet(edges(near: [-73, -33.2, 140.7]), 8)
  lug_corner_side = fillet(edges(near: [-74, -37.24, 135.87]), 3)
  // why: the wedge's underside met the case's side in a sharp corner at x = -65 (#14)
  sketch lug_foot_plan on xz(-8) { foot = offset(offset(polygon([[-78.6, 128], [-78.6, 123.5], [-65, 123.5], [-65, 114], [-58, 114], [-58, 128]]), 4), -4) }
  lug_foot = extrude(lug_foot_plan, 51)
  // Bosses on the front lower face for the plugged entries of the pump's pressure drilling and of the right main bearing's feed
  pressure_boss = tube(along: [['''+on_pressure(0)+'''], ['''+on_pressure(19)+''']], d: 18)
  main_feed_boss = tube(along: [[-'''+str(FEED_X)+''', '''+str(GY)+''', '''+str(GZ)+'''], [-'''+str(FEED_X)+''', '''+on_feed(FACE_R + 6.5)+''']], d: 13)
  // why: four bosses on the front face carry the oil cooler's bracket. They stand 9 mm out, so that their threads end in the wall and do not reach the pockets or the clutch chest behind it
'''+''.join('''  cooler_boss_%d = tube(along: [[%s, %s], [%s, %s]], d: 14)
''' % (i + 1, x, on_front(q, -3), x, on_front(q, CB_H)) for i, (x, q) in enumerate(CB_AT))+'''
'''+frames()+'''
  sketch chamber_plan on yz { chamber = circle(r: 61) + rect(44, 26, center: [8, -61]) }
  chamber = cut(chamber_plan, depth: 35)
  // why: a groove round the crank chamber, in line with the rod's bolt heads, is meant to give the heads 1.5 mm of running clearance with their seats 14 mm below the big-end joint. Without it the seats had to sit at 11 mm, which left 2.1 mm of metal between each head pocket and the big-end bore, and the cap failed its stress test there. The groove is 3.1 mm deep, for the head of a bolt that can be bought (#259). Toward the gearbox, where the wall is thinnest and the heads pass about 2 mm further in, it stays 1.5 mm deep
  sketch bolt_groove_plan on yz(-3) { bolt_groove_ring = '''+BOLT_GROOVE+''' }
  bolt_groove = cut(bolt_groove_plan, depth: 14)
  sketch box_plan on yz { box = box_shape(1) }
  gearbox = cut(box_plan, depth: 38)
  // why: the strip of joint face between the crank chamber and the gearbox was 3.5 mm wide, and it has to hold crankcase pressure and keep two oils apart. A land beside the joint widens it to about 5 mm. The land is limited in the right half by fifth gear, which has to pass it as the shafts go in. It runs 17.5 mm into each half, because the wall behind the groove for the rod's bolts was 2.0 mm thick; the land makes it 3.5 mm (#14)
  sketch joint_land_plan on yz { land = (circle(r: 34, center: [main_y, main_z]) - circle(r: 31.5, center: [main_y, main_z])) & rect(20, 44, center: [68.7, 10.1], turn: 8.4 deg) - circle(r: '''+BOLT_GROOVE_R+''') }
  joint_land = extrude(joint_land_plan, 17.5, down: true)

  // why: the side walls are cored to about 5 mm, as in the left half. Bosses stay round the main bearing, the oil pump, both gearbox bearings and the oil drillings
  // why: with only the 5 mm outer wall, each main bearing leaned about 40 micrometres over its 24 mm width under firing load and the wall fell below the fatigue target (calculated). A second wall, from 37 to 45 mm from the centre plane, is meant to hold the inner end of the bearing boss. It stands 2.5 mm clear of the crank webs, and three openings let oil drain back and the core be cleared
  // why: the upper rib is turned 17 degrees from its place in the left half, so that the front cylinder bore does not cut through it
  // rough: the oil held behind the wall and the drag on the crank are not worked out; the size of the openings is a first guess
  sketch bearing_gap_plan on yz(-35) { gap = circle(r: 61) - circle(r: 29) - '''+RIB+''' - rect(31, 6, center: [42.06, -6.09], turn: -8.23383 deg) - rect(37, 6, center: [-3.96, 45.33], turn: 95 deg) - circle(r: 29, center: [pocket_y, pocket_z]) - rect(96, 14, center: ['''+PSTRIP_C+'''], turn: '''+'%.2f' % PSTRIP_A+''' deg) - circle(r: 11.5, center: ['''+'%.2f, %.2f' % (RVY, RVZ)+''']) }
  bearing_gap = cut(bearing_gap_plan, depth: 2)
  gap_corner = fillet(edges(near: [-37, -46.73, 39.21]), 4)
  sketch bearing_wall_plan on yz(-35) { openings = circle(d: 20, center: [40.4, 14.7]) + circle(d: 10, center: [-43, -19]) + circle(d: 9, center: [2, -37]) }
  bearing_wall_openings = cut(bearing_wall_plan, depth: 10)
  // why: the wall was 6 mm thick until its fatigue factor was found to be 1.22 in the left half and 1.29 in the right, against a target of 1.5 (calculated, #14, D-44). It is now 8 mm thick, and a rim 5 mm wide and 4 mm deep is left behind it round the notch. Behind the places with the highest stress, the metal is left solid from the wall to the outer wall. The corner of the gap in front of the wall is rounded beside the notch, and the upper rib in the gap runs out to the gap's edge, because its free end left a sharp corner with a high stress
  sketch rim_core_plan on yz(-45) { behind = offset(offset(circle(r: 56) - circle(r: 29) - '''+RIB+''' - rect(31, 6, center: [42.06, -6.09], turn: -8.23383 deg) - rect(31, 6, center: [-3.70, 42.34], turn: 95 deg) - circle(r: 29, center: [pocket_y, pocket_z]) - rect(96, 14, center: ['''+PSTRIP_C+'''], turn: '''+'%.2f' % PSTRIP_A+''' deg) - circle(r: 11.5, center: ['''+'%.2f, %.2f' % (RVY, RVZ)+''']) - circle(r: 12, center: [-9, 47]) - circle(r: 10, center: [-53, -2]) - offset((round(rect(60, 62, center: [-70 * sin(af), 70 * cos(af)], turn: af), 9) & circle(r: 66)), 5), -3.5), 3.5) }
  rim_core = cut(rim_core_plan, depth: 4)
  sketch chamber_core_plan on yz(-49) { ring = offset(offset(round(circle(r: 56) - circle(r: 29) - '''+RIB+''' - rect(31, 6, center: [42.06, -6.09], turn: -8.23383 deg) - rect(31, 6, center: [-3.70, 42.34], turn: 95 deg) - circle(r: 29, center: [pocket_y, pocket_z]) - rect(96, 14, center: ['''+PSTRIP_C+'''], turn: '''+'%.2f' % PSTRIP_A+''' deg) - circle(r: 11.5, center: ['''+'%.2f, %.2f' % (RVY, RVZ)+''']) - circle(r: 12, center: [-9, 47]) - circle(r: 10, center: [-53, -2]), 3.5) + ((round(rect(60, 62, center: [-70 * sin(af), 70 * cos(af)], turn: af), 9) & circle(r: 66)) & circle(r: 59)), -3), 3) }
  chamber_core = cut(chamber_core_plan, depth: 11)
  // why: the inside corners behind the second wall are rounded for the casting and for fatigue
  bearing_wall_corners = fillet(edges(near: [-45, 20.51, 20.51]) + edges(near: [-45, 5, -28.57]) + edges(near: [-45, -28.9, 2]), 2.5)
  side_wall_corners = fillet(edges(near: [-60, 20.51, 20.51]) + edges(near: [-60, 5, -28.57]) + edges(near: [-60, -28.9, 2]), 4)
  // why: the inside corners of this pocket have 3 mm radii, because first gear loads the ring round the mainshaft's bearing most (#207)
  sketch box_core_plan on yz(-38) { deep = offset(offset(box_shape(1) - circle(r: 31, center: [main_y, main_z]) - (circle(r: 33, center: [main_y, main_z]) & rect(80, 40, center: [main_y, main_z + 22])) - circle(r: 31, center: [out_y, out_z]) - ((circle(r: 40, center: [out_y, out_z]) - circle(r: 8.4, center: [134, -8]) - circle(r: 8.4, center: [172, -8])) & rect(90, 40, center: [out_y, out_z - 26])) - rect(30, 6, center: [123, 22], turn: 17 deg) - rect(14, 40, center: [main_y + 2, main_z - 45]) - rect(40, 6, center: [180, out_z]) - rect(24, 110, center: [201, 35]), -3), 3) }
  box_core = cut(box_core_plan, depth: 18)

  // why: the thick regions outside the chambers are cored from the joint face to 5 mm walls and a 4 mm outer skin, with 4 mm ribs about every 45 to 50 mm. Metal stays round the oil pump, the oilways in the floor, the gallery and the main bearing feed, the lay shaft and the rear mount
  sketch face_core_plan on yz { pockets = offset(offset(offset(core_shape(1), -5) - circle(r: 67.6) - rect(54, 36, center: [8, -61]) - offset(box_shape(1), 5) - rect(89, 104, center: [-61.57, 51.85], turn: '''+str(FRONT_T)+''' deg) - rect(89, 104, center: [36.67, 71.66], turn: '''+str(REAR_T)+''' deg) - rect(80, 420, center: [227, 40]) - rect(66, 52, center: [186, -85]) - circle(r: 12.5, center: [lay_y, lay_z]) - '''+ISLAND+''' - '''+DISLAND+''' - '''+STRIP+''' - rect(4, 420, center: [-105, 40]) - rect(4, 420, center: [-60, 40]) - rect(4, 420, center: [60, 40]) - rect(4, 420, center: [105, 40]) - rect(4, 420, center: [150, 40]) - rect(420, 4, center: [40, -45]) - rect(420, 4, center: [40, 10]) - circle(r: 29, center: [pocket_y, pocket_z]) - rect(96, 16, center: ['''+PSTRIP_C+'''], turn: '''+'%.2f' % PSTRIP_A+''' deg) - rect(160, 32, center: [-10, -86]) - rect(34, 20, center: [30, -66])'''+SCREW_ISLANDS+''', -3), 3) }
  face_core = cut(face_core_plan, depth: 56)
  // why: inside the clutch chest the pockets and the gearbox core stopped 10 mm short of the chest floor, twice the wall used elsewhere. They now run on to 4 mm from the floor, with the same islands round the bearings, the pump, the screws and the oil drillings. Outside the chest the outer skin is already 4 mm, so nothing changes there
  sketch floor_core_plan on yz(-54.5) { deeper = offset(chest_shape(1), -5) & offset(offset(offset(core_shape(1), -5) - circle(r: 67.6) - rect(54, 36, center: [8, -61]) - offset(box_shape(1), 5) - rect(89, 104, center: [-61.57, 51.85], turn: '''+str(FRONT_T)+''' deg) - rect(89, 104, center: [36.67, 71.66], turn: '''+str(REAR_T)+''' deg) - rect(80, 420, center: [227, 40]) - rect(66, 52, center: [186, -85]) - circle(r: 12.5, center: [lay_y, lay_z]) - '''+ISLAND+''' - '''+DISLAND+''' - '''+STRIP+''' - rect(4, 420, center: [-105, 40]) - rect(4, 420, center: [-60, 40]) - rect(4, 420, center: [60, 40]) - rect(4, 420, center: [105, 40]) - rect(4, 420, center: [150, 40]) - rect(420, 4, center: [40, -45]) - rect(420, 4, center: [40, 10]) - circle(r: 29, center: [pocket_y, pocket_z]) - rect(96, 16, center: ['''+PSTRIP_C+'''], turn: '''+'%.2f' % PSTRIP_A+''' deg) - rect(160, 32, center: [-10, -86]) - rect(34, 20, center: [30, -66])'''+SCREW_ISLANDS+''', -3), 3) }
  floor_core = cut(floor_core_plan, depth: 6.5)
  sketch box_floor_plan on yz(-54.5) {
    inside = offset(chest_shape(1), -5)
    deep = offset(offset(box_shape(1) - circle(r: 31, center: [main_y, main_z]) - (circle(r: 33, center: [main_y, main_z]) & rect(80, 40, center: [main_y, main_z + 22])) - circle(r: 31, center: [out_y, out_z]) - ((circle(r: 40, center: [out_y, out_z]) - circle(r: 8.4, center: [134, -8]) - circle(r: 8.4, center: [172, -8])) & rect(90, 40, center: [out_y, out_z - 26])) - rect(30, 6, center: [123, 22], turn: 17 deg) - rect(14, 40, center: [main_y + 2, main_z - 45]) - rect(40, 6, center: [180, out_z]) - rect(24, 110, center: [201, 35]), -3), 3)
    floor = inside & deep
  }
  box_floor_core = cut(box_floor_plan, depth: 6.5)
  // why: one bolted plate carries the drum's larger bearing, the right ends of the fork shafts, the lock plate and the index lever, because the ratchet is wider than the bearing and could not pass a bore in the wall. The drum, the plate and the ratchet go in as one unit from the joint face
  // Two of the plate's four screws stand in ring dowels, which are meant to set its place
  sketch selector_deep_plan on yz(-37) { deep = sel_front(1) - circle(r: 31, center: [main_y, main_z]) - (circle(r: 33, center: [main_y, main_z]) & rect(80, 40, center: [main_y, main_z + 22])) }
  selector_deep = cut(selector_deep_plan, depth: 15.3)
  sketch selector_floor_plan on yz(-52) { floor = sel_room(1) - circle(r: 31, center: [main_y, main_z]) - (circle(r: 33, center: [main_y, main_z]) & rect(80, 40, center: [main_y, main_z + 22])) }
  selector_floor = cut(selector_floor_plan, depth: 16.5)
  sketch plate_boss_plan on yz(-52.3) { bosses = circle(r: 7.5, center: [134, -8]) + circle(r: 8, center: [172, -8]) + circle(r: 8, center: [124, -70]) + circle(r: 7.5, center: [145.5, -69]) }
  plate_bosses = extrude(plate_boss_plan, 17, down: true)
  // why: behind the selector's plate the ring round the output shaft's bearing runs on into the plate's screw bosses, so that no narrow gap is left beside them (#207)
  sketch output_ring_back_plan on yz(-52.3) { back = (circle(r: 41, center: [out_y, out_z]) - circle(r: 22, center: [out_y, out_z])) & rect(56, 40, center: [153, out_z - 26]) }
  output_ring_back = extrude(output_ring_back_plan, 5, down: true)
  frame selector_plate = place(origin: [-52.3, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  selector_taps = hole(selector_plate, at: [[134, -8], [145.5, -69]], thread: "M6", depth: 14, thread_depth: 12)
  selector_dowel_holes = hole(selector_plate, at: [[172, -8], [124, -70]], d: 8, depth: 4.2)
  selector_taps_dowelled = hole(selector_plate, at: [[172, -8], [124, -70]], thread: "M6", depth: 13, thread_depth: 12)
  // why: the pin for the return spring screws in from inside, before the plate goes in; its thread is the original's, M10 x 1.25
  frame spring_pin_seat = place(origin: [-68.5, 172.4, -35.2], z: [1, 0, 0], x: [0, 1, 0])
  spring_pin_tap = hole(spring_pin_seat, at: [0, 0], thread: "M10x1.25", depth: 8.5, thread_depth: 8)
  selector_end_bore = cut(along: [[-68, sel_y, sel_z], [-77, sel_y, sel_z]], d: 12.1)
  // why: as in the left half, a pocket in the solid wall below the swingarm pivot and one in the lower rear mount lug
  // rough: neither the pivot wall nor the lug has been stress-tested with its pocket
  sketch pivot_core_plan on yz { pocket = '''+PIVOT_POCKET+''' }
  pivot_core = cut(pivot_core_plan, depth: 55)
  sketch lug_core_plan on yz { pocket = '''+LUG_POCKET+''' }
  lug_core = cut(lug_core_plan, depth: 26.5)
'''+spare_pockets(-1)+'''  // why: the block that carries the oil pump was solid from the joint face to the pump pocket, 40 mm. A pocket in its upper rear quarter stops 7 mm short of the pump pocket and stays clear of the scavenge drilling, the return drillings, the crank chamber and the bolt-head groove
  sketch pump_core_plan on yz {
    raw = circle(r: 24, center: [pump_y, pump_z]) & rect(40, 40, center: [66, -53]) - circle(r: 67.5) - circle(r: 10, center: [60, -35])
    pocket = offset(offset(raw, -2.5), 2.5)
  }
  pump_core = cut(pump_core_plan, depth: 33)
  // why: the floor is kept solid where the tank feed and return run. Between the joint face and the return drilling there was a 21 mm slab with nothing in it; a pocket 16 mm deep leaves 5 mm to the drilling, 6 mm to the floor of the scavenge well and 5 mm to the outside
  sketch floor_slab_plan on yz {
    raw = offset(core_shape(1), -5) & rect(80, 15, center: [25, -87.5]) - circle(r: 10, center: [8, -93]) - circle(r: 10, center: [58, -88])
    pocket = offset(offset(raw, -2.5), 2.5)
  }
  floor_slab_core = cut(floor_slab_plan, depth: 16)
  // why: between the end of the scavenge well and the clutch chest the floor block was solid, 25 mm by 20 mm in section and 30 mm long. A pocket from the chest takes out its middle and leaves 5 mm to the end of the well, 5 mm round the pressure drilling, the relief valve and its return passage, 5 mm round the pump pocket and 5 mm above the tank feed drilling
  // rough: the pocket opens into the clutch chest, so oil will lie in it; a drain for it is not drawn
  sketch feed_block_plan on yz(-40) {
    inside = offset(chest_shape(1), -5)
    raw = inside & rect(31, 22, center: [-1.5, -66.5]) - circle(r: 6.2, center: ['''+on_pump(PUMP['screws'][1])+''']) - rect(96, 16, center: [-10.45, -54.10], turn: 11.33 deg) - circle(r: 14.5, center: ['''+'%.2f, %.2f' % (RVY, RVZ)+''']) - slot(from: ['''+'%.2f, -58], to: [%.2f, -86' % (RVY, RVY - 3)+'''], width: 20) - circle(r: 28.1, center: [pocket_y, pocket_z]) - circle(r: 61) - circle(r: 10, center: [-33, -66])
    pockets = offset(offset(raw, -2.5), 2.5)
  }
  feed_block_core = cut(feed_block_plan, depth: 25.5)
  // why: the rear bore stops 33 mm into this half, so the metal behind it is cored from the clutch chest, leaving 5 mm round the bore, the deck flange and the stud bosses
  sketch blind_plan on yz(-38) { pocket = rect(42, 64, center: [37.81, 73.89], turn: '''+str(REAR_T)+''' deg, corner: 6)'''+PASSAGE+''' }
  blind_core = cut(blind_plan, depth: 27)
  // why: pockets beside each bore, as in the left half, take out the thick columns that the square bore blocks left below the head stud bosses. Here the rear bore is the one that ends 33 mm into the half, so its pockets go deeper
  sketch front_side_plan on yz(-58.5) {
    inside = offset(chest_shape(1), -5)
    joined = offset(offset('''+_bore_rect(FRONT_T, 62, 87, -33.5, 33.5)+''' + '''+_bore_rect(FRONT_T, 80, 104, -30, 30)+''' + '''+_bore_rect(FRONT_T, 62, STUD_FLOOR, -47, -28)+''', 3), -3)
    strips = joined'''+KEEP+''' - circle(r: 34, center: [pocket_y, pocket_z])
    raw = inside & strips
    pockets = offset(offset(raw, -2.5), 2.5)
  }
  front_side_core = cut(front_side_plan, depth: 7)
  // why: the square corner at this floor had a factor of 1.16 on the finest mesh (#14). It now has a radius of 5 mm, and a small second pocket in the floor is filled, because its mouth cut into that radius. The changes add 8 g
  front_side_floor = fillet(edges(near: [-58.5, -81, 22.6]), 5)
  sketch rear_side_plan on yz(-38) {
    inside = offset(chest_shape(1), -5)
    joined = offset(offset(rect(42, 64, center: [37.81, 73.89], turn: '''+str(REAR_T)+''' deg, corner: 6) + '''+_bore_rect(REAR_T, 62, STUD_FLOOR, 30, 47)+''', 3), -3)
    strips = joined'''+KEEP+PASSAGE+'''
    raw = inside & strips
    pockets = offset(offset(raw, -2.5), 2.5)
  }
  rear_side_core = cut(rear_side_plan, depth: 27.5)
  // The side pockets go 13 mm deeper than the middle, where the bore's wall falls away
  sketch rear_deep_plan on yz(-25) {
    inside = offset(chest_shape(1), -5)
    strips = '''+_bore_rect(REAR_T, 62, STUD_FLOOR, 32, 47)+KEEP+PASSAGE+'''
    raw = inside & strips
    pockets = offset(offset(raw, -4), 2.5)
  }
  rear_deep_core = cut(rear_deep_plan, depth: 13.5)
  // why: the crank chamber breathes out through a one-way valve, so that it runs below the pressure of the air and the pistons waste less work pumping. It used to breathe into the gearbox, which pushed engine oil mist into the gearbox oil on every stroke. The hollow between the cylinders is the breather chamber. In this half it is the first room, ahead of the separator, where the gas slows down and the larger drops are meant to fall out
  // rough: the valve, the passage and the hoses are sized by a calculated model (tools/breather/), not tested
  sketch valve_seat_plan on yz('''+str(VF)+''') { seat = slot(from: ['''+on_valve(-VS - 5)+'''], to: ['''+on_valve(VS + 10)+'''], width: 20) & core_shape(1) }
  valve_seat = extrude(valve_seat_plan, 22, down: true)
  roof_boss = tube(along: [['''+on_roof(2)+'''], ['''+on_roof(-14)+''']], d: 21)

  // why: the oil drilling for the front cylinder head passes through hollows on its way up, so it has a cast tube of metal round it
  sketch chest_drain_foot_plan on yz { foot = slot(from: ['''+'%s, %s' % DRAIN_J[1:]+'''], to: ['''+'%.2f, %.2f' % tuple(DRAIN_J[i] + (DRAIN_R[i] - DRAIN_J[i]) * 20 / -DRAIN_R[0] for i in (1, 2))+'''], width: 17) }
  chest_drain_foot = extrude(chest_drain_foot_plan, 20, down: true)
'''+joint_seals(-1)+'''  head_feed_rib = tube(along: [['''+on_line(FEED_F, DECK_F, 4)+'''], ['''+on_line(FEED_F, DECK_F, math.dist(FEED_F, DECK_F) - 6)+''']], d: 9)
  head_feed_boss = tube(along: [['''+'%.2f, %.2f, %.2f' % on_deck(1, DECK - 0.01)+'''], ['''+'%.2f, %.2f, %.2f' % on_deck(1, DECK - 10)+''']], d: 11)
  sketch f_mouth_plan on front_cut { m = circle(d: 86.2) }
  front_mouth = cut(f_mouth_plan, depth: 48)
  sketch f_skirt_plan on front_cut { m = circle(d: 78.5) }
  // why: the cylinder bore would cut the second wall and the rib beside it in a square corner, which fell far below the fatigue target. A wider opening with rounded corners is cut first, right through to the bore, so that the bore no longer touches the wall
  sketch bearing_wall_notch_plan on yz(-35) { notch = (round(rect(60, 62, center: [-70 * sin(af), 70 * cos(af)], turn: af), 9) & circle(r: 66)) }
  bearing_wall_notch = cut(bearing_wall_notch_plan, depth: 14)
  // why: these two corners were square, and the first had a fatigue factor of 1.33 on a fine mesh against a target of 1.5 (calculated, #14). They are rounded for the casting and for fatigue
  bearing_wall_rib_corner = fillet(edges(near: [-35, -5, 60.8]), 2)
  bearing_wall_gap_corner = fillet(edges(near: [-37, 14, 59.37]), 2.5)
  front_skirt = cut(f_skirt_plan, depth: 71)
  bearing_wall_opening_edges = fillet(edges(bearing_wall_openings.walls), 1.5)
  sketch r_mouth_plan on rear_cut { m = circle(d: 86.2) }
  rear_mouth = cut(r_mouth_plan, depth: 48)
  sketch r_skirt_plan on rear_cut { m = circle(d: 78.5) }
  rear_skirt = cut(r_skirt_plan, depth: 71)
  // why: the studs' M10 ends had 22 mm of thread, which was too little for the force in a hot stud (#252). An M12 end 30.5 mm deep takes its place, and the hole is opened out for the first 1.5 mm so that the thread does not lift the joint face
  front_studs = hole(front_cut, at: [[44, 40.5], [44, -40.5]], thread: "M12x1.25", depth: 34.5, thread_depth: 32)
  front_stud_mouths = hole(front_cut, at: [[44, 40.5], [44, -40.5]], d: 12.6, depth: 2.5)
  rear_studs = hole(rear_cut, at: [[-44, 40.5], [-44, -40.5]], thread: "M12x1.25", depth: 34.5, thread_depth: 32)
  rear_stud_mouths = hole(rear_cut, at: [[-44, 40.5], [-44, -40.5]], d: 12.6, depth: 2.5)
  // Front cam chain rises through the deck into the barrel tunnel
  sketch chain_plan on front_cut { slot_cut = rect(14, 56, center: [71.8, -48.5], corner: 2) }
  chain_way = cut(chain_plan, depth: 15)
  // why: a pin at the edge of the joint sets this barrel's angle; the band on its spigot centres it
  rear_pin_hole = hole(rear_cut, at: ['''+'%s, %s' % CASE_PIN+'''], d: 4, depth: 6.3)

  // why: room for the lay gear's tips next to the front deck wall, carried out to the mouth of the chest so that the gear can go in. The recess used to stop at x = -78, and the wall outside it stood 0.6 mm inside the gear's tips. Reaching past the upper mount lug's outer face, it also leaves no thin skin under the lug
  lay_gear_room = cut(along: [[-chest_w - 1, lay_y, lay_z], [-65.6, lay_y, lay_z]], d: 102)
  // why: the two thrust washers that hold the crank endways stand one each side of this bearing, as the original's are thought to (their sizes are documented, 44 x 53 x 2 and 36 x 50 x 1.4; their use is inferred). The inner one sits in this recess, round the end of the shell; the outer one bears on a low boss on the clutch chest floor. Each has 0.1 mm of clearance
  sketch thrust_boss_plan on yz(-64) { boss = circle(d: 52) }
  thrust_boss = extrude(thrust_boss_plan, 1.5, down: true)
  main_bore = cut(along: [[-30, 0, 0], [-66, 0, 0]], d: 41)
  thrust_recess = cut(along: [[-34, 0, 0], [-36.6, 0, 0]], d: 53.4)
  // why: the shell's stop pin stands half in this bore's wall, at the outer end of the shell
  shell_pin_hole = cut(along: [[-54, '''+STOP_PIN+'''], [-66, '''+STOP_PIN+''']], d: 2.5)
  frame shell_pin = place(origin: [-59, '''+STOP_PIN+'''], z: [1, 0, 0], x: [0, 1, 0])
  frame thrust_inner = place(origin: [-36.6, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame thrust_outer = place(origin: [-66.9, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  tolerance main_bore_size = size(main_bore.wall, fit: "H6")
  lay_bore = cut(along: [[1, lay_y, lay_z], [-66, lay_y, lay_z]], d: 13)
  // why: the passage is cored and bends twice, so that it passes between the lay shaft's bore, the rear barrel's mouth and the hole for that barrel's stud. A straight passage 12 mm wide came within 1.2 mm of the stud's axis (measured on the model). At 7 mm it changes the calculated pressure in the crank chamber by less than 0.01 bar
  breather_passage = cut(along: ['''+', '.join('[%s, %s, %s]' % p for p in VENT)+'''], d: '''+str(VENT_D)+''', bend: 8)
  breather_port = cut(along: [['''+'%s, %s, %s' % (VF + 1, *VB)+'''], ['''+'%s, %s, %s' % (VENT_X, *VB)+''']], d: '''+str(VP)+''')
  breather_drain = cut(along: [['''+str(VF + 1)+', '+DRAIN+'''], ['''+str(VENT_X)+', '+DRAIN+''']], d: '''+str(VDD)+''')
  sketch reed_room_plan on yz(1) { room = slot(from: ['''+on_valve(-VS)+'''], to: ['''+on_valve(VS)+'''], width: 16) }
  reed_room = cut(reed_room_plan, depth: '''+str(1 - VF)+''')
  frame reed_seat = place(origin: ['''+'%s, %s, %s' % (VF, *VB)+'''], z: [1, 0, 0], x: [0, '''+'%s, %s' % VW+'''])
  reed_taps = hole(reed_seat, at: [['''+str(-VS)+''', 0], ['''+str(VS)+''', 0]], thread: "M4", depth: '''+str(VTAP)+''', thread_depth: 7.5)
  // why: the hose from the oil tank's vent joins here, in the first room, so the gas that the scavenge pumps carry to the tank passes the separator on its way out
  tank_vent_thread = cut(along: [['''+on_roof(3)+'''], ['''+on_roof(-15)+''']], d: 12.5)
  frame tank_vent_seat = place(origin: ['''+on_roof(2)+'''], z: [0, '''+'%s, %s' % RN+'''], x: [1, 0, 0])
  // why: one of the pump's rotor sets draws from the clutch chest, and the chest had no way for gas to come in. This hole vents the chest to the first room, and drains the oil that falls there
  chest_vent = cut(along: [[-59, '''+'%s, %s' % CHEST_VENT+'''], [-66, '''+'%s, %s' % CHEST_VENT+''']], d: '''+str(CHEST_VENT_D)+''')
  mainshaft_bore = cut(along: [[-37, main_y, main_z], [-55, main_y, main_z]], d: 52)
  mainshaft_bore_corner = fillet(edges(near: [-55, main_y, main_z + 26]), 0.8)
  mainshaft_pass = cut(along: [[-54, main_y, main_z], [-66, main_y, main_z]], d: 34)
  // why: a lip seal on the input shaft, set in from the clutch chest, is meant to keep the engine oil that the clutch runs in out of the gearbox, which has its own oil. It runs on the spacer that stands between the shaft's bearing and the clutch
  input_seal_bore = cut(along: [[-58, main_y, main_z], [-66, main_y, main_z]], d: 40)
  frame input_seal_seat = place(origin: [-65, main_y, main_z], z: [1, 0, 0], x: [0, 1, 0])
  output_bore = cut(along: [[-37, out_y, out_z], [-53, out_y, out_z]], d: 47)
  // why: as at the mainshaft's left end, a relief 1 mm deep behind the shaft and the bearing's inner ring
  output_relief = cut(along: [[-52, out_y, out_z], [-54, out_y, out_z]], d: 34)
  // why: first gear bends the wall below this seat most, at the seat's sharp corner. The bearing's own corner radius is meant to clear it (#207)
  output_bore_corner = fillet(edges(near: [-53, out_y, out_z + 23.5]), 1)

  // why: the recess runs up past the case's sloping top, so that no thin edge of metal is left above it
  sketch pivot_relief on yz(-54.6) { r = rect(40, 100, center: [214, 45]) }
  pivot_faces = cut(pivot_relief, depth: 5.4)
  pivot_bore = cut(along: [[1, pivot_y, pivot_z], [-61, pivot_y, pivot_z]], d: 17.2)
  // why: the frame's two mount lugs rise beside the case as they run back to the beam, so the recess for them climbs with them. A web across the empty lower corner of the gearbox keeps 5 mm of wall above the recess
  sketch lug_web_plan on yz(-57) { web = polygon([[172, -63], [172, -60.2], [198, -49.4], [198, -57.5], [194.9, -63]]) }
  lug_web = extrude(lug_web_plan, 30.5)
  sketch rear_lug_plan on yz(-31.5) { r = polygon([[158, -106], [158, -64], [176, -64], [200, -54], [214, -54], [214, -106]]) }
  rear_lug_faces = cut(rear_lug_plan, depth: 28.5)
  // why: on the scan the right frame lug joins the beam through a rounded corner, so the rear corners of this lug are taken off by 2 mm, which leaves 2 mm to the bolt hole. The corner is not checked on a real frame
  // The cut runs out upwards on a radius of 8 mm. It used to stop in a square step, which had the highest stress in a landing (#14)
  frame rear_lug_corner_side = place(origin: [-30.5, 193.7, 0], z: [1, 1, 0], x: [-1, 1, 0])
  sketch rear_lug_corner_plan on rear_lug_corner_side { corner = rect(12, 34, center: [6, -83]) + (circle(r: 8, center: [8, -66]) & rect(12, 12, center: [6, -62])) }
  rear_lug_corner = cut(rear_lug_corner_plan, depth: 12, both: true)
  // why: as in the left half, a radius where the recess for the frame's lug meets the lug's side (#14)
  rear_lug_roof = fillet(edges(near: [-31.5, 197.6, -55]), 3)
  // The groove is the left half's, mirrored (#14)
  rear_lug_groove = cut(along: [[-40.5, 163, -69], [-34.5, 177, -69], [-34.5, 201, -59], [-34.5, 222, -59]], d: 10, bend: 7)
  rear_bore = cut(along: [[1, rear_y, rear_z], [-61, rear_y, rear_z]], d: 10.6)
  top_bore = cut(along: [[-67, top_y, top_z], [-80, top_y, top_z]], d: 10.6)

  exhaust_valve_boss = '''+pistonjets.boss(JET_FRONT)+'''
  // Oil: the pump sits in this wall. Scavenge from the well under the crank; feed from the tank; pressure to the gallery
  // rough: the porting at the pump is drawn in outline only
  pump_pocket = cut(along: [[-66, pocket_y, pocket_z], [-40, pocket_y, pocket_z]], d: 46.1)
  // why: the crank chamber's oil enters the pump through its inner end. The drilling comes out near the pump's middle, and a shallow recess in the pocket's floor spreads the oil round to the rotors' inlet side
  scavenge = cut(along: ['''+pistonjets.pt(SCAVENGE[0], 1)+''', '''+pistonjets.pt(SCAVENGE[1], 1)+'''], d: 9)
  // why: the strainer's seat is bored, and the strainer pushed in, from the joint face. The shallow groove in the well's floor lets the 12 mm tool and the strainer pass
'''+strainer('well', WELL_MOUTH, SCAVENGE[1], 9, 12, -9, 60)+'''  sketch scavenge_spread_plan on yz(-37) { spread = '''+CRANK_IN+''' }
  scavenge_spread = cut(scavenge_spread_plan, depth: 3.1)
  // why: the clean gallery brings filtered oil across the joint from the left half; the dirty gallery takes the pump's delivery the other way, to the filter
  gallery = cut(along: [[1, '''+str(GY)+''', '''+str(GZ)+'''], [-'''+str(FEED_X + 4)+''', '''+str(GY)+''', '''+str(GZ)+''']], d: 8)
  dirty_gallery = cut(along: [[1, '''+str(DY)+''', '''+str(DZ)+'''], ['''+str(PX - 2.5)+''', '''+str(DY)+''', '''+str(DZ)+''']], d: 6)
  // why: the right main bearing's feed is drilled from a boss on the front lower face, through the clean gallery to the bearing, and its outer end is closed by a screwed plug, as the pressure drilling's is. The plug is meant to keep the gallery shut; it should be thread-locked (assumed, not tested)
  main_feed = cut(along: [[-'''+str(FEED_X)+''', '''+on_feed(FACE_R + 7.5)+'''], [-'''+str(FEED_X)+''', 0, 0]], d: 5)
  // why: as in the left half, a channel behind the shell, 5 mm wide and 3 mm deep, carries the oil from the drilling up to the shell's hole at the front of its upper half. The film there is under little pressure, and the lower half of the shell, which takes the firing load, stays plain (film calculated; not tested)
  sketch feed_channel_plan on yz(-'''+str(FEED_X - 2.5)+''') { channel = '''+CHANNEL+''' }
  feed_channel = cut(feed_channel_plan, depth: 5)
  // why: the front cylinder head's oil. The clean gallery runs on at 5 mm, and a 4 mm drilling made from the deck meets its end. The jet that measures the oil is in the head
  // rough: the 4 mm drilling is about 155 mm long and needs a gun drill
  gallery_end = cut(along: [[-'''+str(FEED_X + 3)+''', '''+str(GY)+''', '''+str(GZ)+'''], [-53.5, '''+str(GY)+''', '''+str(GZ)+''']], d: 5)
  front_head_feed = cut(along: [['''+on_line(FEED_F, DECK_F, 0)+'''], ['''+on_line(FEED_F, DECK_F, -2)+''']], d: 4)
'''+pistonjets.cuts(JET_FRONT, 'exhaust', "the front piston's oil jet on the exhaust side. A drilling made from the clutch chest crosses the front cylinder head's oil drilling and ends below the front cylinder's mouth. Its outer end holds a valve like the inlet side's")+'''
  // The boss for the cooler's oil stands close in front of the right main feed's plug, so a clearance is cut through it for the drill, the plug and its key. The plug is M6, not M8, so that this clearance stays outside the union's sealing washer
  main_plug_room = cut(along: [[-'''+str(FEED_X)+''', '''+on_feed(FACE_R + 6.5)+'''], [-'''+str(FEED_X)+''', '''+on_feed(FACE_R + 26)+''']], d: 6.5)
  frame main_plug_seat = place(origin: [-'''+str(FEED_X)+''', '''+on_feed(FACE_R + 6.5)+'''], z: [0, '''+'%.5f, %.5f' % (GY / GR, GZ / GR)+'''], x: [1, 0, 0])
  main_plug_tap = hole(main_plug_seat, at: [0, 0], thread: "M6", depth: 7.5, thread_depth: 7)
  // why: this drilling can only be made from the front face, so it is drawn right through a boss there. Its mouth used to be closed by a plug; it now takes the union for the oil cooler, after the relief valve
  pressure = cut(along: [['''+str(PX)+''', 30, -46], ['''+on_pressure(20)+''']], d: 6)
  frame cooler_feed_seat = place(origin: ['''+on_pressure(19)+'''], z: [0, '''+'%.5f, %.5f' % PU+'''], x: [0, '''+'%.5f, %.5f' % (PU[1], -PU[0])+'''])
  pressure_tap = hole(cooler_feed_seat, at: [0, 0], thread: "M12x1.5", depth: 12, thread_depth: 11)
'''+''.join('''  frame cooler_tap_%d = place(origin: [%s, %s], z: [0, %.5f, %.5f], x: [1, 0, 0])
  cooler_thread_%d = hole(cooler_tap_%d, at: [0, 0], thread: "M6", depth: 12, thread_depth: 11)
''' % (i + 1, x, on_front(q, CB_H), *CB_N, i + 1, i + 1) for i, (x, q) in enumerate(CB_AT))+'''  // why: a relief valve is screwed into the pressure drilling from the floor of the clutch chest, between the pump and the filter, and opens when the pressure passes its setting. It is meant to protect the filter, the galleries and the pump drive from a cold-start pressure peak (not tested). It is reached with the clutch cover off
  // why: the valve used to spill into the clutch chest. With cold oil that is up to 16 l/min, more than the chest's scavenge rotors can take away (calculated, tools/budgets). The valve now stands in a closed cavity: its nose seals in the bore to the drilling, its washer seals the outer end, and the oil leaves through a passage into the tank feed slot, back to the pump's inlet
  // rough: the opening pressure, 500 kPa, is assumed. The passage and the slot are one core, which the bore for the valve opens at the top; the core's supports are not worked out
  sketch relief_boss_plan on yz(-60) { boss = circle(r: 13, center: ['''+'%.2f, %.2f' % (RVY, RVZ)+''']) }
  relief_boss = extrude(relief_boss_plan, '''+'%g' % (-60 - RV_SEAT)+''', down: true)
  relief_rib = tube(along: '''+str(RV_PATH)+''', d: 18, bend: 10)
  frame relief_seat = place(origin: ['''+'%g, %.2f, %.2f' % (RV_SEAT, RVY, RVZ)+'''], z: [-1, 0, 0], x: [0, 1, 0])
  relief_tap = hole(relief_seat, at: [0, 0], thread: "M16x1.5", depth: 13.5, thread_depth: 7.5)
  relief_nose = cut(along: [['''+'%g, %.2f, %.2f' % (RV_SEAT + 13, RVY, RVZ)+'''], [-55, '''+'%.2f, %.2f' % (RVY, RVZ)+''']], d: 11)
  relief_return = cut(along: '''+str(RV_PATH)+''', d: 8, bend: 10)
  // why: the breather outlet stands on the sloping face behind the gearbox, in this half, more than 80 mm from the rear exhaust port, with its hose tail pointing up and back, away from the pipe. The first outlet stood on the flat top under that port
  // why: this is now the gearbox's own breather. The crank chamber has one of its own, and the two hoses are meant to join on the engine, so that one hose still goes to the bike
  // rough: the hoses are not drawn and their room under the frame is unchecked
  breather_thread = cut(along: [['''+on_breather(1)+'''], ['''+on_breather(-13)+''']], d: 12.5)
  breather = cut(along: [['''+on_breather(-12)+'''], ['''+on_breather(-33)+''']], d: 9)
  frame breather_seat = place(origin: ['''+on_breather(0)+'''], z: [0, '''+'%.5f, %.5f' % BN+'''], x: [1, 0, 0])
  // why: the feed from the tank enters at a recessed seat on the front face beside the return union, above the sump floor, which is meant to keep it clear of a strike from below (not tested). A cored slot 7 mm high and 17 mm wide runs back under the pump, about 3 mm below its pocket and 3 mm above the floor, and a short riser feeds the pump. It was a 7 mm drilling behind an 8 mm union, and the pump's suction with hot oil was more than the 30 kPa allowed (calculated; the limit is assumed). A straight union is used so that the hose leaves forward, clear of the clutch chest
  feed_seat = cut(along: [['''+str(FEED_UX)+''', -80, -86], ['''+str(FEED_UX)+''', -32, -86]], d: 25)
  feed_thread = cut(along: [['''+str(FEED_UX)+''', -33, -86], ['''+str(FEED_UX)+''', -20, -86]], d: 16.5)
  frame feed_slot_start = place(origin: ['''+str(FEED_UX)+''', -22, -86], z: [0.0932, -0.9893, 0.1125], x: [0.9957, 0.0925, -0.0113])
  sketch feed_slot_plan on feed_slot_start { slot_shape = rect(17, 7, corner: 3.4) }
  feed_slot = cut(feed_slot_plan, depth: 69)
  feed_port = cut(along: [[-51, pump_y, -93.2], [-51, pump_y, -80]], d: 12)
  // why: the return union is a straight one too, with a longer neck so that the two hexagons do not stand side by side. The banjo drawn before pointed its hose tail down past the sump floor
  return_seat = cut(along: [['''+str(RETURN_UX)+''', -80, -86], ['''+str(RETURN_UX)+''', -32, -86]], d: 24)
  return_thread = cut(along: [['''+str(RETURN_UX)+''', -33, -86], ['''+str(RETURN_UX)+''', -20, -86]], d: 12.5)
  tank_return = cut(along: [['''+str(RETURN_UX)+''', -21, -86], ['''+str(RETURN_UX)+''', 38, -86]], d: 9)
  return_cross = cut(along: [['''+str(RETURN_UX)+''', '''+on_pump((PUMP['back_mouth'][0], -21))+'''], [-40.5, '''+on_pump(PUMP['back_mouth'])+''']], d: 9)
  // why: the second half of the alternator chest's drain, from the joint face to the inner end of the pump's pocket
  chest_drain = cut(along: [['''+on_line(DRAIN_R, DRAIN_J, -4)+'''], ['''+'%s, %s, %s' % DRAIN_R+''']], d: 7)

'''+SEAL_GROOVES+right_screws()+''''''+cover_taps(RIGHT_COVER, -95, 1, 17, 15.5)+'''  frame joint_face = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame main_shell = place(origin: [-47, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame main_bearing = place(origin: [-47.5, main_y, main_z], z: [1, 0, 0], x: [0, 1, 0])
  frame out_bearing = place(origin: [-46, out_y, out_z], z: [1, 0, 0], x: [0, 1, 0])
  frame chain_front = place(origin: [-82, lay_y, lay_z], z: [1, 0, 0], x: [0, -0.7869, 0.6171])
  frame oil_pump_axis = place(origin: [0, pump_y, pump_z], z: [1, 0, 0], x: [0, 1, 0])
'''+''.join('''  frame pump_screw_%d = place(origin: [-65, %s], z: [-1, 0, 0], x: [0, 1, 0])
  pump_tap_%d = hole(pump_screw_%d, at: [0, 0], thread: "M5", depth: 11, thread_depth: 9)
''' % (i + 1, on_pump(q), i + 1, i + 1) for i, q in enumerate(PUMP['screws']))+'''  frame feed_union = place(origin: ['''+str(FEED_UX)+''', -32, -86], z: [0, -1, 0], x: [1, 0, 0])
  frame return_union = place(origin: ['''+str(RETURN_UX)+''', -32, -86], z: [0, -1, 0], x: [1, 0, 0])
}
'''
open(P+'case_right.part.txt','w').write(right)
# The separator: a welded sheet part and the rubber behind it. Both take the hollow's outline from the case, so their files are written here
_core = _re.search(r'  let core_shape = .*', COMMON).group(0)
_at = SCREWS[15][:2]
def _turn(r, a): return '[%.2f, %.2f]' % (_at[0] + r * _m.cos(_m.radians(a)), _at[1] + r * _m.sin(_m.radians(a)))
def _sector(a0, a1, r=60): return 'polygon([[%s, %s], %s])' % (*_at, ', '.join(_turn(r, a0 + (a1 - a0) * i / 6) for i in range(7)))
def _tab(w, h, r, a): return 'rect(%s, %s, center: %s, turn: %.1f deg)' % (w, h, _turn(r, a), a)
SEP_LAST = SEP_FIRST + SEP_STEP * (SEP_COUNT - 1); SEP_ENDS = SEP_FIRST - 8, SEP_LAST + 8
SEP_HOLES = ''.join(' - circle(d: %s, center: %s)' % (SEP_HOLE, _turn(SEP_ROW, SEP_FIRST + SEP_STEP * i)) for i in range(SEP_COUNT))
SEP_TABS = ' + '.join((_tab(4, 1, SEP_ROW, SEP_ENDS[0] + 2.2), _tab(1, 3.4, SEP_ROW + 3.1, (SEP_FIRST + SEP_LAST) / 2), _tab(4, 1, SEP_ROW, SEP_ENDS[1] - 2.2)))
open(P + 'breather_separator.part.txt', 'w').write('''partdown 2
part "Breather separator plate" {
  material "Stainless steel" (density: 0.0079 g/mm3)
  color "#9aa7ad"
  made by laser then bend then weld
  designation "Separator plate, 1 mm 1.4301 sheet, with a target strip welded behind its holes"
  param gap: length = 5 in 3..8 "Target strip, behind the plate"
'''+_core+'''
  // why: the plate closes the hollow between the cylinders. The gas that leaves the engine goes through its holes and strikes the strip behind them. The gas turns aside, and the oil drops are meant to stay on the strip and run down (cut size calculated in tools/breather/, not tested)
  // rough: the plate's outline stands 0.5 mm inside the cast wall. The rubber behind it closes that gap
  sketch plate_plan on xy(-1) { outline = offset('''+HOLLOW+''', -0.5)'''+''.join(' - circle(d: 4.4, center: [%s, %s])' % c for c in SEP_SCREWS)+SEP_HOLES+''' }
  plate = extrude(plate_plan, 1)
  // The strip lies on the same arc as the holes, on three tabs
  sketch strip_plan on xy(gap) { strip = (circle(r: '''+'%g, center: [%s, %s]) - circle(r: %g, center: [%s, %s])) & %s' % (SEP_ROW + 3.6, *_at, SEP_ROW - 3.4, *_at, _sector(*SEP_ENDS))+''' }
  strip = extrude(strip_plan, 1)
  sketch tab_plan on xy(-0.5) { tabs = '''+SEP_TABS+''' }
  tabs = extrude(tab_plan, gap + 1)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
'''+''.join('  frame screw_%s = place(origin: [%s, %s, -1], z: [0, 0, -1], x: [1, 0, 0])\n' % (k, *c) for k, c in zip('ab', SEP_SCREWS))+'''}
''')
open(P + 'breather_seal.part.txt', 'w').write('''partdown 2
part "Breather separator seal" {
  material "FKM rubber" (density: 0.0019 g/mm3)
  color "#2b2b2e"
  made by waterjet
  designation "Seal, FKM 75 Shore A, 1.5 mm sheet, bonded to the separator plate"
'''+_core+'''
  // why: the rubber's edge touches the cast wall all round and closes the gap round the plate, so that the gas is meant to go through the holes. It is cut away round the two bosses, so the plate bears on metal there and the screws stay tight
  // rough: drawn just clear of the wall. The real part is cut 0.5 mm larger all round and bends as it goes in; that fit is assumed
  sketch seal_plan on xy {
    hollow = '''+HOLLOW+'''
    window = offset(hollow, -2.2) & '''+_sector(SEP_FIRST - 14, SEP_LAST + 14)+''' - circle(r: 9.9, center: '''+'[%s, %s]' % _at+''')
    seal = offset(hollow, -0.03) - window - offset('''+SEP_BOSSES+''', 0.2)
  }
  seal = extrude(seal_plan, 1.5)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
open(P + 'jet_pipe.part.txt', 'w').write(pistonjets.pipe_part(JET_PIPE))
json.dump(SCREWS, open(paths.GENERATORS / 'screws.json', 'w'))
json.dump({'dowelled': list(DOWELLED), 'dowel_d': [dowel_d(i) for i in DOWELLED], 'dowel_m7': list(DOWEL_M7), 'stop_turn': STOP_TURN, 'case_pin': list(CASE_PIN)}, open(paths.GENERATORS / 'fits.json', 'w'))
json.dump({'jet_pipe_eye': pistonjets.PIPE_EYE, 'piston_jets': {which: {**{k: round(j[k], 2) for k in ('reach', 'turn')}, 'path': [[round(v, 2) for v in p] for p in (*first, j['meet'], j['head'])]} for L, first in ((JETS, [JETS['cross']]), (JET_FRONT, [JET_FRONT['cross']]), (JET_PIPE, [JET_PIPE['cross'], JET_PIPE['eye'], *JET_PIPE['bend']])) for which, j in L['jets'].items()}, 'head_feeds': {'front': [list(FEED_F), [round(v, 2) for v in DECK_F]], 'rear': [list(FEED_R), [round(v, 2) for v in DECK_R]]}, 'chest_drain': [list(DRAIN_L), list(DRAIN_J), list(DRAIN_R)], 'feed_turn': round(GA, 3), 'shell_turn': SHELL_TURN, 'reed': [VF, *VB], 'reed_x': list(VW), 'reed_screw': VS, 'reed_port': VP, 'reed_drain': [*VD, VDD], 'vent': VENT, 'vent_d': VENT_D, 'vent_x': VENT_X, 'roof': [RX, round(RY + 2 * RN[0], 2), round(RZ + 2 * RN[1], 2)], 'outlet_x': OUT_X, 'chest_vent': [*CHEST_VENT, CHEST_VENT_D], 'separator_screws': SEP_SCREWS, 'rn': list(RN), 'feed_x': FEED_X, 'G': [GY, GZ], 'D': [DY, DZ], 'foot': [round(FY, 2), round(FZ, 2)], 'px': PX, 'tx': TX, 'relief_return': RV_PATH, 'relief': [round(RVY, 2), round(RVZ, 2)], 'breather': [BX, BY, round(BZ, 2)], 'out': [round(-NI[0], 5), round(-NI[1], 5)], 'bn': [round(BN[0], 5), round(BN[1], 5)], 'pu': [round(PU[0], 5), round(PU[1], 5)],
           'cooler': {'feed': [[PX, DY + 19 * PU[0], DZ + 19 * PU[1]], [0, *PU]], 'return': [[a + CR_L * d for a, d in zip(_cr, CR_D)], CR_D], 'bosses': CB_AT, 'boss_h': CB_H, 'inlet': [[TX + 7, DFY - NI[0], DFZ - NI[1]], [TX + 12, DY, DZ]], 'valve': [TVX, TVD], 'face': [-128.66, 27.30], 'down': CB_U, 'ahead': CB_N}}, open(paths.GENERATORS / 'oil.json', 'w'))
print('ok')
cover_part('left_cover', LEFT_COVER, 95, 1, 8)
cover_part('right_cover', RIGHT_COVER, -95, -1, 16)
json.dump({side: {'screws': len(S), 'dowels': sum(s[2] for s in S)} for side, S in (('left', LEFT_COVER), ('right', RIGHT_COVER))}, open(paths.GENERATORS / 'cover_screws.json', 'w'))
