# Generator for the oil cooler's bracket and hoses, and for where the cooler stands. Run after cases.py and before asm.py:
#   python3 model/generators/cooler.py [project folder]
# The cooler lies across the engine below the front exhaust pipe, ahead of the crankcase, and leans back. Its position comes from the bike mock-up (model/README.md, section on issue #156).
import json, math, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
P = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else paths.PROJECT
OIL = json.load(open(paths.GENERATORS / 'oil.json'))['cooler']          # written by cases.py
C, LEAN = (-44, -215.7, -74.3), 21.15                                   # middle of the core, engine axes, and its lean back from upright, degrees
UP = (0, math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))); BACK = (0, UP[2], -UP[1])
def size(part, name): return float(re.search(r'param %s: length = ([\d.]+)' % name, (P / (part + '.part.txt')).read_text()).group(1))
def at(x, y, z): return tuple(c + x * (i == 0) + y * b + z * u for i, (c, b, u) in enumerate(zip(C, BACK, UP)))    # the cooler's own axes: across, back, up
def pt(p): return '[%s]' % ', '.join('%.2f' % v for v in p)
def along(p, d, t): return tuple(a + t * b for a, b in zip(p, d))
port_x, tall, deep = size('oil_cooler', 'port_x'), size('oil_cooler', 'tall'), size('oil_cooler', 'deep')
ear_x, ear_z = size('oil_cooler', 'ear_x'), size('oil_cooler', 'ear_z')
rise, reach = size('cooler_elbow', 'rise'), size('cooler_elbow', 'reach')
TAIL = 44                                                               # a straight union of 16 mm neck: seat to the end of its tail (oil_spigot.part)
elbow_l, elbow_r = at(port_x, 0, tall / 2 + rise), at(-port_x, 0, tall / 2 + rise)
tail_l, tail_r = along(elbow_l, (-1, 0, 0), reach), along(elbow_r, BACK, reach)

def hose(name, title, why, points, bend):
    (P / (name + '.part.txt')).write_text('''partdown 2
part "%s" {
  // %s
  // rough: a route, not a made hose. The bend radius, %g mm, is about what a convoluted PTFE hose of this bore allows (recalled); the hose's ends are plain, with no ferrules
  material "PTFE hose with steel braid" (density: 0.0021 g/mm3)
  color "#5b5f66"
  bought
  designation "Oil hose, 11 mm bore, PTFE with steel braid, for 1 MPa and 150 C, made to length"
  route = tube(along: [%s], d: 17, bend: %g, wall: 3)
  frame world = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''' % (title, why, bend, ', '.join(pt(p) for p in points), bend))
f, fd = OIL['feed']; up45 = (0, fd[2], -fd[1]); turn = along(f, fd, size('oil_elbow_45', 'rise')); out45 = tuple((a + b) / 2 ** 0.5 for a, b in zip(fd, up45)); r, rd = OIL['return']
hose('cooler_hose_in', 'Oil hose, pump to cooler', 'why: from the union on the pump\'s pressure drilling, up between the arms of the bracket and over the starter motor to the cooler\'s left port',
     [along(turn, out45, 13), along(turn, out45, 43.5), (f[0] - 4, -152.5, -17.4), along(elbow_l, (-1, 0, 0), 60), along(elbow_l, (-1, 0, 0), 16)], 36)
hose('cooler_hose_out', 'Oil hose, cooler to filter', 'why: from the cooler\'s right port, down outside the bracket and across below it to the union on the filter tower',
     [along(elbow_r, BACK, 16), along(elbow_r, BACK, 62), (-97, -104, -52), along(r, rd, 66), along(r, rd, 18 + 10)], 30)

# The bracket: a base plate on the case's four bosses, two arms, and a frame behind the cooler
U, N, F, H = OIL['down'], OIL['ahead'], OIL['face'], OIL['boss_h']
def on_face(s, h): return (F[0] + s * U[0] + h * N[0], F[1] + s * U[1] + h * N[1])
def yz(p): return '[%.2f, %.2f]' % tuple(p[-2:])
t, mount = 4, size('rubber_mount', 'tall'); bosses = OIL['bosses']; s0, s1 = (f(q for _, q in bosses) for f in (min, max)); xs = [f(x for x, _ in bosses) for f in (min, max)]; x0, x1 = xs[0] - 9, xs[1] + 13
back = deep / 2 + mount                                                 # the frame's front face, in the cooler's axes
(P / 'cooler_bracket.part.txt').write_text('''partdown 2
part "Oil cooler bracket" {
  // Written by model/generators/cooler.py. Engine axes
  // why: the cooler hangs on the engine, because the frame has no tube near it. The bracket stands on four bosses on the right case half, and the cooler sits on rubber mounts, which are meant to keep the engine's shaking from cracking its core
  // rough: the stress in the arms and the welds is a hand sum only, and the natural frequency on the rubber is not worked out
  material "5083 aluminium" (density: 0.00266 g/mm3)
  color "#9aa1a8"
  made by cut then weld then drill
  frame face = place(origin: [%s, %s], z: [0, %.5f, %.5f], x: [1, 0, 0])
  sketch base_plan on face { plate = rect(%g, %g, corner: 5) - repeat(circle(d: 6.6), at: [%s]) - rect(%g, %g, center: [%g, 0], corner: 5) }
  base = extrude(base_plan, %g)
''' % (0.5 * (x0 + x1), '%.2f, %.2f' % on_face((s0 + s1) / 2, H), *N, x1 - x0, s1 - s0 + 16, ', '.join('[%g, %g]' % (x - (x0 + x1) / 2, (s0 + s1) / 2 - q) for x, q in bosses), xs[1] - xs[0] - 30, s1 - s0 - 18, xs[1] - 9 - (xs[1] - xs[0] - 30) / 2 - (x0 + x1) / 2, t)
+ ''.join('''  sketch arm_%s_plan on yz(%g) { arm = polygon([%s]) }
  arm_%s = extrude(arm_%s_plan, %g)
''' % (k, x, ', '.join(yz(p) for p in (on_face(s0 - 8, H + 1), on_face(s1 - 6, H + 1), at(0, back + t - 1, ear_z - 14), at(0, back + t - 1, ear_z + 8))), k, k, t) for k, x in (('right', xs[0] + 8), ('left', xs[1] + 8)))
+ '''  frame behind = place(origin: %s, z: %s, x: [1, 0, 0])
  sketch frame_plan on behind { ring = rect(%g, %g, corner: 9) - rect(%g, %g, corner: 12) - repeat(circle(d: 6.6), at: [[%g, %g], [%g, %g], [%g, %g], [%g, %g]]) }
  ring = extrude(frame_plan, %g)
  frame world = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
''' % (pt(at(0, back, 0)), '[%s]' % ', '.join('%.5f' % v for v in BACK), 2 * ear_x + 18, 2 * ear_z + 18, 2 * ear_x - 18, 2 * ear_z - 18, *(v for a in (-1, 1) for b in (-1, 1) for v in (a * ear_x, b * ear_z)), t)
+ ''.join('  frame seat_%d = place(origin: [%s, %.2f, %.2f], z: [0, %.5f, %.5f], x: [1, 0, 0])\n' % (i + 1, x, *on_face(q, H + t), *N) for i, (x, q) in enumerate(bosses))
+ '}\n')
json.dump({'seat': 'place(origin: %s, z: [%s], x: [1, 0, 0])' % (pt(C), ', '.join('%.5f' % v for v in UP))}, open(paths.GENERATORS / 'cooler.json', 'w'))
print('cooler: tails end', pt(tail_l), pt(tail_r))
