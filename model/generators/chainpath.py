# Works out the path of the cam chains, the wear travel of the tensioner blade, and where the guide, blade and tensioner bolt on.
# Writes cam_chain, chain_guide, chain_blade and chain_blade_face whole, and one marked block each in barrel and head.
# Run after cases.py:  python3 model/generators/chainpath.py [project folder]
#
# Axes of the chain plane: origin on the lay shaft, x toward the camshaft, y toward the slack run. Both chains read the same in these axes:
# the slack run lies on the front cylinder's exhaust side and on the rear cylinder's valley side, because the lay shaft turns against the crank.
import json, math, os, pathlib, re, sys
if len(sys.argv) > 1: os.environ['ENGINE_PROJECT'] = sys.argv[1]    # before paths is read, so that camgeom reads the same folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, str(paths.GENERATORS)); import camgeom
P = str(paths.PROJECT) + '/'

# ---- choices
PITCH, LINKS = 6.35, 84
HALF = 2.8                         # half the height of a side plate, as the chain is drawn
GUIDE_R, GUIDE_X, GUIDE_LOW = 330.0, 92.0, 12.0     # tight run: radius of the chain over the guide, where it bows most, and its distance from the centre line there
BLADE_R, BLADE_X = 200.0, 98.0                      # slack run: radius of the chain over the blade, and the x of the blade's centre with a new chain
PIVOT_X, PIVOT_IN = 62.5, 7.2                       # blade pivot: x, and distance behind the blade's face
BLADE_T, BLADE_END = 6.0, 155.5                     # depth of the blade where the tensioner meets it, and the x where it ends
CURL_X, CURL_R, CURL_NYLON = 147.2, 20.0, 1.3       # the end of the blade curves away from here, at this radius of the chain (about the lay shaft's sprocket), and the least nylon left there
FACE_T, PLATE_W, PLATE_DEEP = 3.0, 6.0, 4.0         # nylon on the chain's side of the steel plate, the plate's width, and how much deeper the plate is between its ends
PLATE_FROM, PLATE_TO, PLATE_THIN = 64.0, 133.0, 143.0       # the deeper part of the plate: from, to, and where it has run out before the tensioner
FACE_PIN_X, FACE_PIN_D, FACE_PIN_PLAY = 126.0, 3.0, 0.6     # pin that holds the nylon near the tensioner, and the play each way that lets the nylon grow with heat
FOOT_X, FOOT_W, FOOT_GAP = 147.0, 9.0, 0.5          # foot on the guide's back at its free end, and its distance from the tunnel's wall
GUIDE_BACK, GUIDE_FROM, GUIDE_TO, GUIDE_SCREWS = 27.6, 56.5, 155.0, (64.0, 88.0)
TENS_Z = 52.0                                       # tensioner axis above the head's gasket face
WEAR = 0.01                                         # chain growth that the tensioner has to take up, as a share of its length (assumed)

# ---- geometry read from the model, so that nothing is set twice
def text(f): return open(P + f).read()
case, head = text('case_left.part.txt'), text('head.part.txt')
def num(src, pat): return float(re.search(pat, src).group(1))
LAY = np.array([num(case, r'let lay_y = ([-\d.]+)'), num(case, r'let lay_z = ([-\d.]+)')])
DECK = num(case, r'param deck: length = ([\d.]+)')
HEAD_Z = num(text('barrel.part.txt'), r'param height: length = ([\d.]+)') + num(text('head_gasket.part.txt'), r'gasket = extrude\(plan, ([\d.]+)\)')   # the head's gasket face above the deck
TEETH = tuple(int(num(text(part + '.part.txt'), r'\bs = gear\((\d+), module')) for part in ('lay_shaft', 'cam_sprocket'))       # lay shaft's sprocket, camshaft's sprocket
assert TEETH[0] == int(num(text('lay_sprocket_left.part.txt'), r'\bs = gear\((\d+), module')), 'the two sprockets on the lay shaft differ, so the two camshafts would turn at different speeds'
TIP_R = num(text('tensioner_plunger.part.txt'), r'let tip_r = ([\d.]+)')       # radius of the plunger's domed tip
def tunnel(part): return [float(v) for v in re.search(r'tunnel = rect\([\d.]+, ([\d.]+), center: \[[\d.]+, ([-\d.]+)\]', text(part)).groups()]
assert tunnel('barrel.part.txt') == tunnel('head.part.txt'), 'the chain tunnels of the barrel and the head differ'
TUNNEL = tunnel('head.part.txt')                   # the chain tunnel's length along the cylinder's y, and its middle
AF, AR = (math.radians(num(case, r'let %s = ([\d.]+) deg' % k)) for k in ('af', 'ar'))
CAM = camgeom.head_geom()['cam'] + [0, HEAD_Z]     # the camshaft in the cylinder's own y, z
AXES = {1: (np.array([-math.cos(AF), -math.sin(AF)]), np.array([-math.sin(AF), math.cos(AF)])),       # front: its y and z in the engine's y, z
        -1: (np.array([math.cos(AR), -math.sin(AR)]), np.array([math.sin(AR), math.cos(AR)]))}
def lay_local(hand):
    ey, ez = AXES[hand]; return np.array([LAY @ ey, LAY @ ez - DECK])
def to_local(hand, pt):            # chain plane to the cylinder's own y, z
    o = lay_local(hand); u = (CAM - o) / np.hypot(*(CAM - o)); v = hand * np.array([u[1], -u[0]])
    return o + pt[0] * u + pt[1] * v
def from_local(hand, yz):
    o = lay_local(hand); u = (CAM - o) / np.hypot(*(CAM - o)); v = hand * np.array([u[1], -u[0]]); d = np.array(yz) - o
    return np.array([d @ u, d @ v])
SPANS = [float(np.hypot(*(CAM - lay_local(h)))) for h in (1, -1)]
assert abs(SPANS[0] - SPANS[1]) < 0.05, SPANS
C = round(sum(SPANS) / 2, 2)
R1, R2 = (PITCH / 2 / math.sin(math.pi / n) for n in TEETH)

# ---- the chain as a closed line over two sprockets, a guide on one side and a blade on the other
def unit(a): return np.array([math.cos(a), math.sin(a)])
def inner(c1, r1, c2, r2, side):   # tangent that crosses between a sprocket and a shoe
    d = np.array(c2) - np.array(c1); s = math.acos((r1 + r2) / np.hypot(*d)); n = math.atan2(d[1], d[0]) + side * s
    return np.array(c1) + r1 * unit(n), np.array(c2) - r2 * unit(n), n
def run(cen, r, curl=None):        # one side of the chain, drawn as if it were the upper one. curl: past this angle about its centre the shoe curves away at CURL_R
    A, B, n1 = inner((0, 0), R1, cen, r, 1); aB = math.atan2(B[1] - cen[1], B[0] - cen[0])
    try: A2, B2, n2 = inner((C, 0), R2, cen, r, -1); aE = math.atan2(B2[1] - cen[1], B2[0] - cen[0])
    except ValueError: aE = 9
    wrap = 0.0                      # how far the chain turns on the curved end
    if curl is not None and aE > curl:
        cc = np.array(cen) + (r - CURL_R) * unit(curl); A2, B2, n2 = inner((C, 0), R2, cc, CURL_R, -1); aE = curl; wrap = math.atan2(B2[1] - cc[1], B2[0] - cc[0]) - curl
    if aE < aB or aE > 0 or wrap < 0: raise ValueError('the chain does not lie on this shoe')
    return dict(A=A, B=B, B2=B2, A2=A2, n1=n1, n2=n2, aB=aB, aE=aE, wrap=wrap, len=np.hypot(*(B - A)) + np.hypot(*(B2 - A2)) + r * (aE - aB) + CURL_R * wrap)
GUIDE_C = (GUIDE_X, GUIDE_LOW + GUIDE_R)            # its mirror image: the guide itself lies at negative y
tight = run(GUIDE_C, GUIDE_R)
def excess(s):                     # chain needed beyond the links there are. Round a sprocket each tooth takes one pitch
    return s['len'] + tight['len'] + PITCH * (TEETH[0] * (2 * math.pi - s['n1'] - tight['n1']) + TEETH[1] * (s['n2'] + tight['n2'])) / (2 * math.pi) - LINKS * PITCH
lo = max(math.sqrt((R1 + BLADE_R) ** 2 - BLADE_X ** 2), math.sqrt((R2 + BLADE_R) ** 2 - (C - BLADE_X) ** 2)) + 1e-6; hi = BLADE_R + 21
for _ in range(80):
    mid = (lo + hi) / 2
    if excess(run((BLADE_X, mid), BLADE_R)) > 0: lo = mid
    else: hi = mid
BLADE_C = np.array([BLADE_X, lo]); slack = run(BLADE_C, BLADE_R)
face_r = BLADE_R - HALF; back_r = face_r - BLADE_T
rp = face_r - PIVOT_IN; PIVOT = np.array([PIVOT_X, BLADE_C[1] - math.sqrt(rp ** 2 - (PIVOT_X - BLADE_X) ** 2)])

# ---- the tensioner: where it meets the blade, and how far it has to follow as the chain wears
def tensioner_line(hand, y):       # a point on the tensioner's axis at the cylinder's own y
    return from_local(hand, [y, HEAD_Z + TENS_Z])
def blade_at(b):
    c, s = math.cos(b), math.sin(b); d = BLADE_C - PIVOT; return PIVOT + np.array([c * d[0] - s * d[1], s * d[0] + c * d[1]])
CURL = math.atan2(-math.sqrt(BLADE_R ** 2 - (CURL_X - BLADE_X) ** 2), CURL_X - BLADE_X); CURL_C = BLADE_C + (BLADE_R - CURL_R) * unit(CURL)       # angle where the end starts to curve, and the curve's centre
assert slack['aE'] < CURL, 'a new chain already lies on the curved end of the blade'
turns = []
for k in range(0, 2600):
    b = -k * 1e-4; cen = blade_at(b)
    try: s = run(cen, BLADE_R, CURL + b)
    except ValueError: continue
    turns.append((excess(s), b, cen, s))
def worn(share): return min(turns, key=lambda t: abs(t[0] - share * LINKS * PITCH))
assert abs(worn(WEAR)[0] - WEAR * LINKS * PITCH) < 0.05, 'the blade cannot take up the wear'
assert CURL_C[0] + (CURL_R - HALF) * math.cos(CURL + worn(WEAR)[3]['wrap']) < BLADE_END - 1, 'a worn chain runs over the edge of the blade'
def meets(hand, cen):              # the cylinder's own y of the plunger's round tip when it touches the back of the blade
    p, q = tensioner_line(hand, 0), tensioner_line(hand, 1); d = q - p; f = p - cen
    a, h, g = d @ d, 2 * f @ d, f @ f - (back_r - TIP_R) ** 2; r = math.sqrt(h * h - 4 * a * g)
    ys = [(-h - r) / 2 / a, (-h + r) / 2 / a]
    return min(ys, key=lambda y: (p + y * d)[1]) - hand * TIP_R
OUT = {1: -3.0, -1: -86.0}         # y of the tensioner's face on the head: exhaust side at the front, valley side at the rear
reach = {h: abs(OUT[h] - meets(h, BLADE_C)) for h in (1, -1)}
travel = {h: abs(meets(h, worn(WEAR)[2]) - meets(h, BLADE_C)) for h in (1, -1)}

def foot(hand):                    # length of the guide's foot, from the guide's back to FOOT_GAP short of the tunnel's wall
    ends = [np.array(from_local(hand, [TUNNEL[1] - hand * TUNNEL[0] / 2, z])) for z in (0, 100)]
    wall = lambda x: float(np.interp(x, *zip(*sorted(map(tuple, ends))))) if ends[0][0] != ends[1][0] else None
    return round(min(-wall(FOOT_X + s * FOOT_W / 2) for s in (-1, 1)) - GUIDE_BACK - FOOT_GAP, 2)
feet = {h: foot(h) for h in (1, -1)}

# ---- drawing
def f2(v): return '[%.3f, %.3f]' % (v[0], v[1])
def loop(d):                       # the chain's line moved outward by d, as a closed path
    U = lambda p, n: p + d * unit(n); m = lambda p: np.array([p[0], -p[1]])
    gc = np.array([GUIDE_C[0], GUIDE_C[1]])
    def arc(cen, r, a0, a1): return 'arc(%s, through: %s)' % (f2(cen + r * unit(a1)), f2(cen + r * unit((a0 + a1) / 2)))
    s, t = slack, tight; O, K = np.array([0, 0]), np.array([C, 0])
    A = U(s['A'], s['n1']); B = BLADE_C + (BLADE_R - d) * unit(s['aB'])
    seq = [f2(A), 'line(%s)' % f2(B), arc(BLADE_C, BLADE_R - d, s['aB'], s['aE']), 'line(%s)' % f2(U(s['A2'], s['n2'])),
           arc(K, R2 + d, s['n2'], -t['n2']), 'line(%s)' % f2(m(gc + (GUIDE_R - d) * unit(t['aE'])))]
    e, b = gc + (GUIDE_R - d) * unit(t['aB']), gc + (GUIDE_R - d) * unit((t['aB'] + t['aE']) / 2)
    seq += ['arc(%s, through: %s)' % (f2(m(e)), f2(m(b))), 'line(%s)' % f2(m(U(t['A'], t['n1']))), arc(O, R1 + d, -t['n1'], s['n1'] - 2 * math.pi)]
    return 'path(%s)' % ', '.join(seq)
taut = 2 * C + PITCH * sum(TEETH) / 2 + (PITCH * (TEETH[1] - TEETH[0]) / 2 / math.pi) ** 2 / C
open(P + 'cam_chain.part.txt', 'w').write('''partdown 2
part "Cam chain" {
  material "Steel" (density: 0.00785 g/mm3)
  color "#3a3d42"
  bought
  designation "Cam chain, 6.35 mm pitch, %d links"
  // This file is written by model/generators/chainpath.py. Change the choices there, not the numbers here
  // why: %d links are %.1f mm longer than a tight loop over the two sprockets, and one pair of links fewer would not go on. The guide bows the tight run in by about %.0f mm and the blade takes up the rest on the slack run, so the drawn path is exactly %d links long (calculated)
  // rough: drawn as a band, with links and rollers left out
  // Two rows of side plates; the sprocket teeth run between them
  sketch near_plan on xy(1.6) {
    near_outer = %s
    near_inner = %s
    near_band = near_outer - near_inner
  }
  near_plates = extrude(near_plan, 1.9)
  sketch far_plan on xy(-3.5) {
    far_outer = %s
    far_inner = %s
    far_band = far_outer - far_inner
  }
  far_plates = extrude(far_plan, 1.9)
  // A thin outer band joins the two rows; it runs clear of the tooth tips
  sketch skin_plan on xy(-3.5) {
    skin_outer = %s
    skin_inner = %s
    skin_band = skin_outer - skin_inner
  }
  skin = extrude(skin_plan, 7)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''' % ((LINKS, LINKS, LINKS * PITCH - taut, R1 + GUIDE_X * (R2 - R1) / C - GUIDE_LOW, LINKS) + (loop(HALF), loop(-HALF)) * 2 + (loop(HALF), loop(HALF - 0.55))))

gx = lambda x: -(GUIDE_C[1] - math.sqrt((GUIDE_R - HALF) ** 2 - (x - GUIDE_X) ** 2))       # y of the guide's face
holes = [(x, round((gx(x) - GUIDE_BACK) / 2, 2)) for x in GUIDE_SCREWS]
open(P + 'chain_guide.part.txt', 'w').write('''partdown 2
part "Cam chain guide" {
  material "PA66 nylon, molybdenum filled" (density: 0.00115 g/mm3)
  color "#8a5a2b"
  made by mold as "Injection moulding"
  or made by machine
  // This file is written by model/generators/chainpath.py. Change the choices there, not the numbers here
  // why: the fixed guide for the tight run, as the original's guide plate. The original's is 177 mm long for the 450 (documented); this one stops at the bottom of the barrel, so that nothing has to be fitted inside the crankcase
  // why: its face bows the chain in a little, which takes up part of the spare length and makes the guide thick enough for its screws
  // why: the guide stands free above its second screw. A foot at its free end stops %.1f mm short of the tunnel's wall in the head, so that the chain cannot bend it further than that. The foot's length differs between the cylinders, because the tunnel leans the other way. It is narrower than the guide, to miss the tunnel's rounded corners
  // rough: the grade of plastic is a common choice for chain guides, not from Aprilia. Its wear is not calculated
  param width: length = 11 in 9..12 "Width"
  param foot: length = %.2f in 1..6 "Foot at the free end (set by the assembly)"
  sketch plan on xy {
    blank = rect(%.1f, %.1f, center: [%.2f, %.2f])
    face = circle(r: %.2f, center: [%.2f, %.3f])
    outline = round(blank & face, 1.5)
  }
  body = extrude(plan, width, both: true)
  sketch foot_plan on xy { foot_shape = rect(%.1f, foot + 4, center: [%.2f, %.2f - foot / 2], corner: 1) }
  foot_pad = extrude(foot_plan, 8, both: true)
  // Two lips keep the chain on the guide
  sketch lip_plan on xy {
    lip_blank = rect(%.1f, 20, center: [%.2f, %.2f])
    lip_face = circle(r: %.2f, center: [%.2f, %.3f])
    lip = round(lip_blank & lip_face, 1.5)
  }
  lips = extrude(lip_plan, width, both: true)
  sketch channel_plan on xy {
    channel_blank = rect(%.1f, 30, center: [%.2f, %.2f])
    channel = channel_blank - circle(r: %.2f, center: [%.2f, %.3f])
  }
  channel = cut(channel_plan, depth: 7.6, both: true)
  screw_a = cut(along: [[%s, -10], [%s, 10]], d: 8.1)
  screw_b = cut(along: [[%s, -10], [%s, 10]], d: 8.1)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''' % (FOOT_GAP, feet[1], GUIDE_TO - GUIDE_FROM, GUIDE_BACK, (GUIDE_TO + GUIDE_FROM) / 2, -GUIDE_BACK / 2, GUIDE_R - HALF, GUIDE_X, -GUIDE_C[1],
       FOOT_W, FOOT_X, -GUIDE_BACK + 2,
       GUIDE_TO - GUIDE_FROM, (GUIDE_TO + GUIDE_FROM) / 2, -GUIDE_BACK + 10, GUIDE_R - HALF + 2, GUIDE_X, -GUIDE_C[1],
       GUIDE_TO - GUIDE_FROM + 10, (GUIDE_TO + GUIDE_FROM) / 2, gx(GUIDE_X) - 5, GUIDE_R - HALF, GUIDE_X, -GUIDE_C[1],
       *('%.2f, %.2f' % h for h in holes for _ in (0, 1))))

def on_back(x, deeper=0.0): return BLADE_C[1] - math.sqrt((back_r - deeper) ** 2 - (x - BLADE_X) ** 2)
def ramp(x):                       # the line on which the deeper part runs out, carried past both its ends so that no corner falls on an arc
    a, b = on_back(PLATE_THIN), on_back(PLATE_TO, PLATE_DEEP); return x, a + (x - PLATE_THIN) * (b - a) / (PLATE_TO - PLATE_THIN)
plate_r = face_r - FACE_T          # the plate's edge under the nylon
pin_r = plate_r - (BLADE_T - FACE_T + PLATE_DEEP) / 2
PIN = np.array([FACE_PIN_X, BLADE_C[1] - math.sqrt(pin_r ** 2 - (FACE_PIN_X - BLADE_X) ** 2)])       # in the middle of the plate's depth
def bounds(r):                     # the blade's outline from the pivot to where the end curves away, and the circle of radius r that bounds it from there
    foot_x = [BLADE_C[0] + (y - BLADE_C[1]) * math.cos(CURL) / math.sin(CURL) for y in (0, 60)]
    return 'polygon([[%.2f, 0], [%.3f, 0], [%.3f, 60], [%.2f, 60]]) + circle(r: %.2f, center: [%.3f, %.3f])' % (PIVOT_X, *foot_x, PIVOT_X, r, *CURL_C)
end_r = CURL_R - HALF              # the nylon's face on the curved end
along = unit(math.atan2(PIN[1] - BLADE_C[1], PIN[0] - BLADE_C[0]) + math.pi / 2)
open(P + 'chain_blade.part.txt', 'w').write('''partdown 2
part "Cam chain tensioner blade, steel plate" {
  material "8620 steel" (density: 0.00785 g/mm3)
  color "#70757c"
  made by laser then machine then heat_treat then grind
  // This file is written by model/generators/chainpath.py. Change the choices there, not the numbers here
  // why: a pivoted blade on the slack run, pushed by the tensioner in the head, as the original's sliding shoe. It pivots in the barrel, where the original's pivots in the crankcase
  // why: the whole blade was nylon, and the chain would have bent it by more than 10 mm in hot oil when the camshaft's torque changes direction (#279). This plate now carries the bending and a nylon face takes the chain
  // why: case-hardened, because the tensioner's hard steel tip bears on its back
  // why: a new chain leaves the pin of the tensioner at rest; a chain worn by %.0f%% lets the blade turn %.1f degrees and asks %.1f mm more of the tensioner (calculated; the wear allowance is assumed)
  // rough: stress, bend and the tensioner's contact are worked out in model/checks/tensioner_blade.py; vibration and shocks from the chain are not
  sketch plan on xy {
    span = polygon([[%.2f, 0], [%.2f, 0], [%.2f, 60], [%.2f, 60]])
    // The end curves away under the nylon
    end_bounds = %s
    band = (circle(r: %.2f, center: [%.2f, %.3f]) - circle(r: %.2f, center: [%.2f, %.3f])) & span & end_bounds
    // Deeper between the pivot and the tensioner
    deep_span = polygon([[%.2f, 0], [%.2f, %.3f], [%.2f, %.3f], [%.2f, 60], [%.2f, 60]])
    deep = (circle(r: %.2f, center: [%.2f, %.3f]) - circle(r: %.2f, center: [%.2f, %.3f])) & deep_span
    outline = band + deep + circle(r: 6.2, center: [%.2f, %.3f])
  }
  body = extrude(plan, %.2f, both: true)
  pivot_bore = cut(along: [[%.2f, %.3f, -10], [%.2f, %.3f, 10]], d: 8.1)
  pin_bore = cut(along: [[%.3f, %.3f, -10], [%.3f, %.3f, 10]], d: %.2f)
  frame face_pin = place(origin: [%.3f, %.3f, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''' % (WEAR * 100, -math.degrees(worn(WEAR)[1]), max(travel.values()), PIVOT_X, BLADE_END, BLADE_END, PIVOT_X, bounds(end_r - CURL_NYLON), plate_r, *BLADE_C, back_r, *BLADE_C,
       PLATE_FROM, *ramp(PLATE_THIN + 2), *ramp(PLATE_TO - 3), PLATE_TO - 3, PLATE_FROM, plate_r - 0.5, *BLADE_C, back_r - PLATE_DEEP, *BLADE_C, *PIVOT,
       PLATE_W, *PIVOT, *PIVOT, *PIN, *PIN, FACE_PIN_D, *PIN))

open(P + 'chain_blade_face.part.txt', 'w').write('''partdown 2
part "Cam chain tensioner blade, nylon face" {
  material "PA66 nylon, molybdenum filled" (density: 0.00115 g/mm3)
  color "#8a5a2b"
  made by mold as "Injection moulding"
  or made by machine
  // This file is written by model/generators/chainpath.py. Change the choices there, not the numbers here
  // why: the chain slides on nylon, %.0f mm deep over the steel plate, and two cheeks beside the plate keep the blade at its width in the tunnel. The chain presses the face onto the plate, so the nylon is squeezed and hardly bent
  // why: the pivot's screw holds one end. The pin near the tensioner stands in a slot, because nylon grows about seven times as much as steel when it warms up (recalled)
  // rough: the grade of plastic is a common choice, not from Aprilia. Its wear is not calculated
  // why: the end curves away at the radius of the lay shaft's sprocket. A worn chain leans over the end, and would otherwise turn sharply on the edge
  param width: length = 11 in 9..12 "Width"
  sketch plan on xy {
    span = polygon([[%.2f, 0], [%.2f, 0], [%.2f, 60], [%.2f, 60]])
    end_bounds = %s
    band = (circle(r: %.2f, center: [%.2f, %.3f]) - circle(r: %.2f, center: [%.2f, %.3f])) & span & end_bounds
    outline = band + circle(r: 6.2, center: [%.2f, %.3f])
  }
  body = extrude(plan, width, both: true)
  sketch lip_plan on xy {
    lip_span = polygon([[%.2f, -5], [%.2f, -5], [%.2f, 60], [%.2f, 60]])
    lip_bounds = %s
    lip = (circle(r: %.2f, center: [%.2f, %.3f]) - circle(r: %.2f, center: [%.2f, %.3f])) & lip_span & lip_bounds
  }
  lip_near = extrude(lip_plan, 1.7, from: 3.8)
  lip_far = extrude(lip_plan, 1.7, from: 3.8, down: true)
  // The slot that the steel plate stands in, open at the back and at the tensioner's end
  sketch slot_plan on xy {
    slot_span = polygon([[%.2f, 0], [%.2f, 0], [%.2f, 60], [%.2f, 60]])
    slot_bounds = %s
    slot_shape = (circle(r: %.2f, center: [%.2f, %.3f]) & slot_span & slot_bounds) + circle(r: 6.2, center: [%.2f, %.3f])
  }
  plate_slot = cut(slot_plan, depth: %.2f, both: true)
  pivot_bore = cut(along: [[%.2f, %.3f, -10], [%.2f, %.3f, 10]], d: 8.1)
  sketch pin_plan on xy { pin_slot = slot(from: [%.3f, %.3f], to: [%.3f, %.3f], width: %.2f) }
  pin_way = cut(pin_plan, depth: 20, both: true)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''' % (FACE_T, PIVOT_X, BLADE_END, BLADE_END, PIVOT_X, bounds(end_r), face_r, *BLADE_C, back_r, *BLADE_C, *PIVOT,
       PIVOT_X + 8, BLADE_END - 1, BLADE_END - 1, PIVOT_X + 8, bounds(end_r + 2), face_r + 2, *BLADE_C, back_r + 1, *BLADE_C,
       PIVOT_X, BLADE_END + 5, BLADE_END + 5, PIVOT_X, bounds(end_r - CURL_NYLON), plate_r, *BLADE_C, *PIVOT, PLATE_W + 0.1, *PIVOT, *PIVOT, *(PIN - FACE_PIN_PLAY * along), *(PIN + FACE_PIN_PLAY * along), FACE_PIN_D + 0.2))

def both(pt):                      # y and z in the cylinder's own axes as one expression in hand (1 front, -1 rear)
    a, b = to_local(1, pt), to_local(-1, pt); m, d = (a + b) / 2, (a - b) / 2
    return tuple('%.3f %s %.3f * hand' % (m[i], '+' if d[i] >= 0 else '-', abs(d[i])) for i in (0, 1))
MARK = '  // The lines from here to the end of this block are written by model/generators/chainpath.py\n'; END = '  // End of the block written by chainpath.py\n'
def block(fname, body):
    s = text(fname); i, j = s.index(MARK), s.index(END); open(P + fname, 'w').write(s[:i] + MARK + body + s[j:])
b = ''
for name, pt in (('blade_pivot', PIVOT), ('guide_screw_a', holes[0]), ('guide_screw_b', (holes[1]))):
    y, z = both(np.array(pt)); b += '  let %s_y = %s\n  let %s_z = %s\n' % (name, y, name, z)
block('barrel.part.txt', b)
block('head.part.txt', '  let tensioner_z = %.2f\n  let tensioner_face = %.2f + %.2f * hand\n' % (TENS_Z, (OUT[1] + OUT[-1]) / 2, (OUT[1] - OUT[-1]) / 2))
res = {'span': C, 'links': LINKS, 'taut_length': round(taut, 2), 'chain_length': LINKS * PITCH, 'reach_front': round(float(reach[1]), 2), 'reach_rear': round(float(reach[-1]), 2),
       'travel_front': round(float(travel[1]), 2), 'travel_rear': round(float(travel[-1]), 2), 'blade_turn_deg': round(-math.degrees(worn(WEAR)[1]), 2), 'pivot': [round(float(v), 3) for v in PIVOT], 'foot_front': feet[1], 'foot_rear': feet[-1],
       'gap_between_runs_worn': round(float((worn(WEAR)[2][1] - BLADE_R - HALF) + (GUIDE_LOW - HALF)), 2), 'tensioner_push_x_over_z': round(float(tensioner_line(1, 0)[0]), 2)}
def on_blade(s, b): return [round(float(BLADE_C[0] + BLADE_R * math.cos(s[k] - b)), 2) for k in ('aB', 'aE')]        # x of both ends of the chain's contact, on the blade as drawn
def pushed(hand, cen, b):          # x where the tensioner touches the blade's back, on the blade as drawn, and the angle there between the plunger and the push
    p, q = tensioner_line(hand, 0), tensioner_line(hand, 1); n = p + (meets(hand, cen) + hand * TIP_R) * (q - p) - cen
    return [round(float(BLADE_X + back_r * math.cos(math.atan2(n[1], n[0]) - b)), 2), round(math.degrees(math.acos(abs(n @ (q - p)) / np.hypot(*n) / np.hypot(*(q - p)))), 2)]
_, wb, wc, ws = worn(WEAR)
res['blade'] = {'radius': BLADE_R, 'pivot_x': PIVOT_X, 'wide': PLATE_W, 'thin': BLADE_T - FACE_T, 'deep': BLADE_T - FACE_T + PLATE_DEEP, 'ramp': [PLATE_THIN, PLATE_TO], 'pin': [FACE_PIN_X, FACE_PIN_D], 'pin_at': [round(float(v), 3) for v in PIN], 'pin_play': FACE_PIN_PLAY,
                'back_radius': back_r, 'tip_radius': TIP_R, 'half_chain': HALF, 'centre': [round(float(v), 3) for v in BLADE_C], 'pivot': [round(float(v), 3) for v in PIVOT], 'curl_from_deg': round(math.degrees(CURL), 3), 'curl_radius': CURL_R, 'curl_plate': round(end_r - CURL_NYLON, 2), 'end': BLADE_END,
                'new': {'contact': on_blade(slack, 0), 'wrap_deg': 0.0, 'front': pushed(1, BLADE_C, 0), 'rear': pushed(-1, BLADE_C, 0)},
                'worn': {'contact': on_blade(ws, wb), 'wrap_deg': round(math.degrees(ws['wrap']), 2), 'front': pushed(1, wc, wb), 'rear': pushed(-1, wc, wb)}}
res['guide'] = {'radius': GUIDE_R, 'contact': [round(float(tight[k][0]), 2) for k in ('B', 'B2')], 'bow': [GUIDE_X, GUIDE_LOW], 'half_chain': HALF, 'back': GUIDE_BACK, 'end': GUIDE_TO, 'screws': [[float(v) for v in h] for h in holes], 'foot': [FOOT_X, FOOT_W, FOOT_GAP]}
json.dump(res, open(os.path.join(HERE, 'chainpath.json'), 'w'), indent=1); open(os.path.join(HERE, 'chainpath.json'), 'a').write('\n'); print(res)
