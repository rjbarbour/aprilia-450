# Generator for the inside of the oil pump: the body, its cover, the plates and the two rotors (issue #296, decision D-72). Run after shared.py and before cases.py:
#   python3 model/generators/pump.py [project folder]
# The parts use the pump shaft's axis: X along the shaft, as in the engine, Y to the rear and Z up. C is the outer rotors' axis, which stands off the shaft.
# The shaft turns from Y towards Z, as the crank does. The space between two lobes therefore grows on the lower rear side, which draws oil in, and shrinks on the upper front side, which pushes it out.
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
P = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else paths.PROJECT
SHARED = {k: v['value'] for k, v in json.load(open(pathlib.Path(__file__).resolve().parents[1] / 'shared.json'))['dimensions'].items()}
ROTOR_D = 38                         # the outer rotors and the plates between them, diameter
CY, CZ, BODY, OUTER, SHAFT = SHARED['pump_off_y'], SHARED['pump_off_z'], SHARED['pump_body_d'] / 2, ROTOR_D / 2, SHARED['pump_shaft']
E, TILT = math.hypot(CY, CZ), math.degrees(math.atan2(CZ, CY))     # the outer rotors' distance from the shaft, and its direction
TIP = 15                             # inner rotor, radius over its four lobes. Its roots stand 2 E lower
LOBE_AT = 20                         # the outer rotor's five lobes are parts of circles, centred this far from its axis
LOBE_R = LOBE_AT + E - TIP
REACH = TIP + E + 0.05               # the outer rotor's hollow, radius between its lobes
SLACK = 0.04                         # the inner rotor's surface stands back this much, so that it turns freely (assumed)
PLATE = 2.2                          # the plates between the sets
END = 2.5                            # the body's own plate at the inner end
PLAY = 0.04                          # each set's room is this much wider than its rotors (assumed)
INNER_END = -40                      # the pocket's floor in the case
SETS = [('crank', 7.8), ('feed', 4.8), ('left', 3.9), ('right', 3.9)]        # widths from tools/budgets/results.md; left is the alternator chest, right the clutch chest
SHUT = -62.4                         # the outside grooves end here, 2.6 mm short of the pocket's mouth in the case
RECESS = 1.7                         # how deep the oilways are cut into a plate's face
COVER, SNOUT = 3.5, 7.1                # thickness of the cover, and of the snout with it
SCREW_AT = {69: 27, 190: 27, 300: 26.2}                                         # the cover's three screws: direction from C, degrees, and distance. The third stands close to the chest's wall
PICK = 3.55                          # middle of the pickup, out from the body's outer face

FEET = (60, 157, 330)                # directions of the plates' three feet, which hold the plates apart
faces, x = {}, INNER_END - END     # each set's inner and outer face
for name, wide in SETS:
    faces[name] = (x, x - wide - PLAY); x -= wide + PLAY + PLATE
OUT_END = x + PLATE                  # the body's outer face, against the cover
LENGTH = INNER_END - OUT_END

def polar(r, a, y=CY, z=CZ): return y + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))
def pts(q): return '[%s]' % ', '.join('[%.3f, %.3f]' % p for p in q)
def sector(a, b):                    # everything between two directions from C
    n = max(2, math.ceil((b - a) / 40) + 1)
    return 'polygon(%s)' % pts([(CY, CZ)] + [polar(60, a + (b - a) * i / (n - 1)) for i in range(n)])
def band(r1, r2, a, b): return '((circle(r: %g, center: [%g, %g]) - circle(r: %g, center: [%g, %g])) & %s)' % (r2, CY, CZ, r1, CY, CZ, sector(a, b))
IN, OUT = (TILT + 200, TILT + 322), (TILT + 38, TILT + 160)                  # directions between which oil comes in and goes out. Between them the plates close every space
KIDNEY = 11, REACH - 0.1             # radii of the ports in the plates
FEED_IN, FEED_OUT, BACK, CHEST = (243, 287), (112, 150), (164, 238), (292, 319)     # directions of the oilways in the body: the feed's two, the way back to the tank, and the alternator chest's oil
def foot(a, half, r1, r2):           # a radial block that stands in one of the body's three grooves
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return 'polygon(%s)' % pts([(CY + r * c - t * s, CZ + r * s + t * c) for r, t in ((r1, -half), (r2, -half), (r2, half), (r1, half))])
def ring(r): return 'circle(r: %g, center: [%g, %g])' % (r, CY, CZ)

def write(name, text): (P / (name + '.part.txt')).write_text(text)
AXIS = '  frame axis = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])\n'
cr, fe, le, ri = (faces[n] for n in ('crank', 'feed', 'left', 'right'))
feed_way = (fe[1] - RECESS, fe[0] + RECESS)                                  # the feed's oilways in the body run past its rotors and both plates' recesses
port_x, pressure_x = -51, SHARED['pressure_x']                                # the case's port from the tank, and its pressure drilling (cases.py)

def groove(name, r1, r2, a, b, x1, x2): return '''  sketch %s_plan on yz(%.4g) { %s_shape = %s }
  %s = cut(%s_plan, depth: %.4g)
''' % (name, x2, name, band(r1, r2, a, b), name, name, x2 - x1)

write('oil_pump', '''partdown 2
part "Oil pump body" {
  material "Aluminium 6082-T6" (density: 0.0027 g/mm3)
  color "#b9bec4"
  made by machine
  // Written by model/generators/pump.py, so change that file and not this one
  // why: dry sump kept; the pump sits in the right case wall and is driven from the clutch gear. Four sets of rotors stand on one shaft, with a plate between each two: from the inner end outwards the crank chamber's, the feed's, the alternator chest's and the clutch chest's
  // why: the two side chests had no way out for the oil that falls into them, so each has its own set. Joining the chests to the crank chamber instead would let gas past the crankcase breather valve
  // why: the outer rotors turn %.4g mm off the shaft's axis, so the body stands off it as well, up and to the rear, and has the same wall all round them
  // rough: the oil ways between the body and its pocket are parted only by the 0.05 mm gap between the two, without O-rings
  sketch body on yz(%.4g) { b = %s }
  housing = extrude(body, %.4g)
  // The inner end is a plate of its own. The shaft ends short of it
  sketch bore_plan on yz(%.4g) { bore = %s }
  rotor_bore = cut(bore_plan, depth: %.4g)
''' % (E, OUT_END, ring(BODY), LENGTH, cr[0], ring(OUTER + 0.05), cr[0] - OUT_END + 1)
+ '''  // The crank chamber's oil comes in through the end plate, and goes out through it into the way back to the tank
''' + '''  sketch end_ports_plan on yz(%.4g) { ports = %s + %s + %s + %s }
  end_ports = cut(end_ports_plan, depth: %.4g)
''' % (INNER_END + 0.1, band(KIDNEY[0], 15.4, 252, IN[1]), band(*KIDNEY, *OUT), band(16, BODY + 1, OUT[1] - 40, OUT[1]), band(REACH + 0.75, BODY + 1, BACK[0], 256), END + 0.1)
+ '''  // The way back to the tank: a wide, shallow groove outside the body, which the two side chests' rotors reach through the wall. Both outside grooves end inside the pocket, so that the pocket closes them
''' + groove('back_way', BODY - 2.2, BODY + 1, *BACK, SHUT, INNER_END + 0.1) + groove('back_foot', BODY - 2.2, BODY + 1, BACK[1] - 1, 256, INNER_END - 3.6, INNER_END + 0.1)
+ groove('chests_out', OUTER - 0.5, BODY - 1.8, BACK[0] + 2, OUT[1], ri[0], le[0] + 2)
+ '''  // The alternator chest's oil comes along a groove from the drilling in the pocket's floor
''' + groove('chest_way', BODY - 2.5, BODY + 1, *CHEST, SHUT, INNER_END + 0.1) + groove('chest_in', OUTER - 0.5, BODY - 1.8, CHEST[0] + 1, CHEST[1] - 1, le[1] - RECESS, le[0] + 2)
+ '''  // The feed: oil from the tank comes in from below, and goes out to the pressure drilling. Both ways are widened round the rotors
''' + groove('feed_in', OUTER - 0.5, OUTER + 2.2, *FEED_IN, *feed_way) + groove('feed_out', OUTER - 0.5, OUTER + 2.2, *FEED_OUT, *feed_way)
+ '''  sketch feed_window_plan on xy(%.4g) { feed_window_shape = rect(%.4g, 12, center: [%.4g, 0], corner: 2) }
  feed_window = cut(feed_window_plan, depth: %.4g)
  pressure_window = cut(along: [[%g, %.3f, %.3f], [%g, %.3f, %.3f]], d: 7)
''' % (CZ - OUTER, feed_way[1] - feed_way[0], sum(feed_way) / 2, BODY - OUTER + 2, pressure_x, *polar(OUTER, 135), pressure_x, *polar(BODY + 2, 135))
+ '''  // why: three grooves for the plates' feet. Plate 1 rests on the grooves' floor, each other plate on the feet of the one before it, and the cover on the feet of plate 3. The plates therefore cannot turn, and the oil's pressure cannot push them against the rotors
  sketch key_plan on yz(%.4g) { key_shape = %s }
  key_slot = cut(key_plan, depth: %.4g)
''' % (cr[1], ' + '.join(foot(a, 1.5, OUTER - 1, OUTER + 2.4) for a in FEET), cr[1] - OUT_END + 1)
+ AXIS + '''  frame rotor_axis = place(origin: [0, %g, %g], z: [1, 0, 0], x: [0, 1, 0])
  frame cover_face = place(origin: [%.4g, 0, 0], z: [-1, 0, 0], x: [0, 1, 0])
}
''' % (CY, CZ, OUT_END))

def plate(number, about, x1, wide, cuts):
    write('oil_pump_plate_%d' % number, '''partdown 2
part "Oil pump plate %d" {
  material "Steel, hardened and ground" (density: 0.00785 g/mm3)
  color "#8f979f"
  made by machine then heat_treat then grind
  // Written by model/generators/pump.py, so change that file and not this one
  // %s
  sketch disc_plan on yz(%.4g) { disc = %s + %s - circle(d: %g) }
  disc = extrude(disc_plan, %g)
  // Three feet as long as the next set of rotors is wide, and %g mm more
  sketch feet_plan on yz(%.4g) { feet_shape = %s }
  feet = extrude(feet_plan, %.4g)
%s%s}
''' % (number, about, x1, ring(OUTER), ' + '.join(foot(a, 1.45, OUTER - 1, OUTER + 2.3) for a in FEET), SHAFT + 0.1, PLATE, PLAY, x1 - wide - PLAY, ' + '.join(foot(a, 1.45, OUTER + 0.12, OUTER + 2.3) for a in FEET), wide + PLAY + 0.5, cuts, AXIS))

def recess(name, face, side, depth, shape):  # side 1 cuts from the face that looks along +X, -1 from the other
    at = face if side > 0 else face + depth
    return '  sketch %s_plan on yz(%.4g) { %s_shape = %s }\n  %s = cut(%s_plan, depth: %.4g)\n' % (name, at, name, shape, name, name, depth)
kid_in, kid_out = band(*KIDNEY, *IN), band(*KIDNEY, *OUT)
def outward(a, b): return band(REACH - 1, OUTER + 1, a, b)
plate(1, 'why: parts the crank chamber\'s rotors from the feed\'s. The feed draws and delivers through this plate and the next, which halves the speed of the oil it draws', fe[0], SETS[1][1],
      recess('feed_in', fe[0], -1, RECESS, kid_in + ' + ' + outward(*FEED_IN)) + recess('feed_out', fe[0], -1, RECESS, kid_out + ' + ' + outward(*FEED_OUT)))
plate(2, 'why: parts the feed\'s rotors from the alternator chest\'s', le[0], SETS[2][1],
      recess('feed_in', fe[1], 1, RECESS, kid_in + ' + ' + outward(*FEED_IN)) + recess('feed_out', fe[1], 1, RECESS, kid_out + ' + ' + outward(*FEED_OUT)))
plate(3, 'why: the rotors of both side chests push their oil out through this plate, so its port on that side goes right through', ri[0], SETS[3][1],
      '''  // why: one foot is longer and stands in a notch in the cover. The screws set the cover's position, so this foot sets how the body is turned in its pocket
  sketch key_plan on yz(%.4g) { key_shape = %s }
  key = extrude(key_plan, 2)
''' % (OUT_END - 1.5, foot(FEET[0], 1.45, OUTER + 0.12, OUTER + 2.3)) + recess('chest_in', le[1], 1, RECESS, kid_in + ' + ' + outward(CHEST[0] + 1, CHEST[1] - 1)) + recess('chests_out', le[1], 1, PLATE + 0.1, kid_out + ' + ' + outward(BACK[0] + 2, OUT[1])))

ears = ' + '.join('circle(r: 4.8, center: [%.3f, %.3f]) + slot(from: [%.3f, %.3f], to: [%.3f, %.3f], width: 9.6)' % (*polar(r, a), *polar(r - 8, a), *polar(r, a)) for a, r in SCREW_AT.items())
write('oil_pump_cover', '''partdown 2
part "Oil pump cover and clutch chest pickup" {
  material "Aluminium 6082-T6" (density: 0.0027 g/mm3)
  color "#a9afb6"
  made by machine
  // Written by model/generators/pump.py, so change that file and not this one
  // why: closes the pump's outer end, holds the pump in the case with three screws, and reaches down to the floor of the clutch chest with the pickup for that chest's rotors
  sketch cover_plan on yz(%.4g) { cover_shape = %s + %s }
  cover = extrude(cover_plan, %g)
  sketch snout_plan on yz(%.4g) { snout_shape = circle(d: 24) + slot(from: [0, 0], to: [0, -21], width: 17) }
  snout = extrude(snout_plan, %g)
  sketch port_plan on yz(%.4g) { port = %s }
  port = cut(port_plan, depth: 2.8)
  sketch notch_plan on yz(%.4g) { notch_shape = %s }
  notch = cut(notch_plan, depth: 1.7)
  // why: a flat pickup, because a round one of the same area would break through the thin snout. Its mouth is wider, to hold the strainer
  sketch pickup_plan on xy(-9.5) { pickup_shape = rect(4.6, 11, center: [%.4g, 0], corner: 2.2) }
  pickup = cut(pickup_plan, depth: 21.5)
  sketch mouth_plan on xy(-28) { mouth_shape = rect(5.6, 13.5, center: [%.4g, 0], corner: 2.6) }
  mouth = cut(mouth_plan, depth: 3)
  shaft_bore = cut(along: [[%.4g, 0, 0], [%.4g, 0, 0]], d: %g)
  frame cover_seat = place(origin: [%.4g, 0, 0], z: [-1, 0, 0], x: [0, 1, 0])
  screw_holes = hole(cover_seat, at: [%s], d: 5.3)
%s  frame body_face = place(origin: [%.4g, 0, 0], z: [-1, 0, 0], x: [0, 1, 0])
%s  frame strainer_seat = place(origin: [%.4g, 0, -28], z: [0, 0, 1], x: [1, 0, 0])
}
''' % (OUT_END - COVER, ring(BODY), ears, COVER, OUT_END - SNOUT, SNOUT, OUT_END, kid_in, OUT_END, foot(FEET[0], 1.5, OUTER, OUTER + 2.4), OUT_END - PICK, OUT_END - PICK, OUT_END - SNOUT - 1, OUT_END + 1, SHAFT + 0.1, OUT_END - COVER,
       ', '.join('[%.3f, %.3f]' % (polar(r, a)[0], -polar(r, a)[1]) for a, r in SCREW_AT.items()), AXIS, OUT_END,
       ''.join('  frame screw_%d = place(origin: [%.4g, %.3f, %.3f], z: [-1, 0, 0], x: [0, 1, 0])\n' % (i + 1, OUT_END - COVER, *polar(r, a)) for i, (a, r) in enumerate(SCREW_AT.items())), OUT_END - PICK))

# The rotors. The inner one's outline is the curve that touches all five circular lobes of the outer one as the two turn, 5 turns to 4
def outline(t):
    u = math.atan2(math.sin(-4 * t), LOBE_AT / (5 * E) - math.cos(4 * t)); r = LOBE_R + SLACK
    return LOBE_AT * math.cos(t) - r * math.cos(t + u) - E * math.cos(5 * t), -LOBE_AT * math.sin(t) + r * math.sin(t + u) + E * math.sin(5 * t)
STEPS = 14                           # points on each quarter of the outline
def turned(p, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return c * p[0] - s * p[1], s * p[0] + c * p[1]
curve = [turned(outline(-2 * math.pi * i / (4 * STEPS)), TILT) for i in range(4 * STEPS)]
quarter = ', '.join('spline(%s)' % pts([curve[(q * STEPS + i) % len(curve)] for i in range(1, STEPS + 1)]) for q in range(4))
write('oil_pump_inner', '''partdown 2
part "Oil pump inner rotor" {
  material "Sintered steel" (density: 0.0068 g/mm3)
  color "#c9a227"
  made by machine then heat_treat then grind
  // Written by model/generators/pump.py, so change that file and not this one
  param wide: length = 4.6 in 3..8 "Width"
  // why: four lobes inside the outer rotor's five. The outline is calculated, and the two rotors touch at every lobe as they turn, less %g mm of play
  // rough: a made part. No bought rotors of these widths were found (model/README.md)
  sketch rotor_plan on yz(-wide) { rotor = path(%s, %s) - (circle(d: %g) & rect(%g, 20)) }
  rotor = extrude(rotor_plan, wide)
  frame axis = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
}
''' % (SLACK, '[%.3f, %.3f]' % curve[0], quarter, SHAFT + 0.05, SHARED['pump_flats'] + 0.05))
write('oil_pump_outer', '''partdown 2
part "Oil pump outer rotor" {
  material "Sintered steel" (density: 0.0068 g/mm3)
  color "#9c7f1f"
  made by machine then heat_treat then grind
  // Written by model/generators/pump.py, so change that file and not this one
  param wide: length = 4.6 in 3..8 "Width"
  sketch rotor_plan on yz(-wide) { rotor = circle(r: %g) - (circle(r: %g) - %s) }
  rotor = extrude(rotor_plan, wide)
  frame axis = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
}
''' % (OUTER, REACH, ' - '.join('circle(r: %.4g, center: [%.3f, %.3f])' % (LOBE_R, *polar(LOBE_AT, TILT + 36 + 72 * k, 0, 0)) for k in range(5))))

json.dump({'sets': {n: [round(faces[n][0] - PLAY / 2, 3), w] for n, w in SETS}, 'screws': [[round(v, 3) for v in polar(r, a)] for a, r in SCREW_AT.items()], 'cover_out': OUT_END - COVER, 'end': OUT_END,
           'center': [CY, CZ], 'back_mouth': [round(v, 3) for v in polar(20.9, 240.7)], 'crank_in': [round(v, 2) for v in IN]}, open(paths.GENERATORS / 'pump.json', 'w'), indent=1)
print('pump: body %.1f mm long, outer rotors %.2f mm off the shaft at %.1f degrees' % (LENGTH, E, TILT))
