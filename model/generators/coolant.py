# Generator for the coolant hoses between the water pump and the two barrels, and for the spigots they push on to. Run after cooler.py and before asm.py:
#   python3 model/generators/coolant.py [project folder]
# Writes coolant_hose_front.part and coolant_hose_rear.part whole, and one marked block each in water_pump.part and barrel.part. coolant.json holds the clips' places for asm.py.
# The routes were found by a search that moved the bends until each hose stood about 5 mm from the engine, from the frame of the bike mock-up and from the two breather hoses (model/README.md, section on issue #13).
import json, math, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
P = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else paths.PROJECT
def unit(v): n = math.dist(v, (0, 0, 0)); return tuple(a / n for a in v)
def along(p, d, t): return tuple(a + t * b for a, b in zip(p, d))
def pt(p): return '[%s]' % ', '.join('%.2f' % (v + 0.0) for v in p)
def number(file, name): return float(re.search(r'%s = ([-\d.]+)' % name, (P / file).read_text()).group(1))
SHARED = json.loads((pathlib.Path(__file__).resolve().parents[1] / 'shared.json').read_text())['dimensions']

BORE, WALL, BEND = 16, 2.5, 24                                          # the hose, and the radius of its bends on the centre line
TUBE, WET = 16, 11                                                      # the spigots under it: outside and bore
GRIP, REACH = 16, 34                                                    # how far the hose goes on, and how far a pump spigot stands out from the fork
# Pump: one neck goes up and forward, and forks. The rear outlet of its own pointed at the frame's casting and ended 5 mm from it, so no hose could go on
lay_y, lay_z = number('cooling.asm.txt', 'let lay_y'), number('cooling.asm.txt', 'let lay_z')
reach, turn = SHARED['water_reach']['value'], math.radians(SHARED['water_turn']['value'])
AXIS = (0, lay_y - reach * math.sin(turn), lay_z + reach * math.cos(turn))    # as pump_axis in cooling.asm
NECK, NECK_WET = 21, 15
FORK = (114, -62, 153.5)
OUT = {'front': unit((-0.91, -0.08, 0.40)), 'rear': unit((-0.05, -0.43, 0.90))}
# Barrel: one casting for both cylinders, so one direction for both spigots
ROOT, SPIGOT, LONG = (-22, -43, 17), unit((0, -1, 0.39)), 36
offset, deck = SHARED['offset']['value'], number('case_left.part.txt', 'param deck: length')
LEAN = {'front': math.radians(number('case_left.part.txt', 'let af')), 'rear': math.radians(number('case_left.part.txt', 'let ar'))}
def on_barrel(cylinder, v, point=True):
    """From a barrel's own axes to the engine's. The front barrel is turned half a turn about its bore."""
    a = LEAN[cylinder]; k = {'front': -1, 'rear': 1}[cylinder]; x, y, z = v[0], v[1], v[2]
    if point: x, z = x + offset, z + deck
    return (k * x, k * (y * math.cos(a) + z * math.sin(a)), -y * math.sin(a) + z * math.cos(a))
# Each hose: the straight length from the fork, the corners of the route, and the straight length out of the barrel's spigot
ROUTE = {'front': (39.2, [(14.8, -57.1, 213.2), (9.4, -59.9, 167.1)], 5.7),
         'rear': (48.7, [(91.8, -80.5, 208.2), (65.6, -76, 221.3), (41.8, -40.1, 213.2), (-11.3, -9.8, 197.7)], 7.4)}

def block(name, body):
    """Replaces the lines between the two marks in a part file."""
    f = P / name; s = f.read_text(); a = '  // The lines from here to the end of this block are written by model/generators/coolant.py\n'; b = '  // End of the block written by coolant.py\n'
    f.write_text(s[:s.index(a) + len(a)] + body + s[s.index(b):])
def pump(p): return tuple(a - b for a, b in zip(p, AXIS))
root, fork = (124, -10, 13.8), pump(FORK)
body = '  neck = tube(along: [%s, %s], d: %g)\n' % (pt(root), pt(along(fork, unit(along(fork, root, -1)), 5)), NECK)
for k, d in OUT.items(): body += '  outlet_%s = tube(along: [%s, %s], d: %g)\n' % (k, pt(fork), pt(along(fork, d, REACH)), TUBE)
wet = '  neck_bore = cut(along: [%s, %s], d: %g)\n' % (pt(along(root, unit(along(fork, root, -1)), -5)), pt(fork), NECK_WET)
for k, d in OUT.items(): wet += '  bore_%s = cut(along: [%s, %s], d: %g)\n' % (k, pt(fork), pt(along(fork, d, REACH + 1)), WET)
block('water_pump.part.txt', body + wet)
block('barrel.part.txt', '  inlet_spigot = tube(along: [%s, %s], d: %g)\n  inlet_bore = cut(along: [%s, %s], d: %g)\n'
      "  // why: the spigot's root stood in the jacket and left a lip across it, and its bore ran 1.7 mm into the cylinder's wall. The jacket is therefore cut again, and the wall made whole\n"
      '  jacket_clear = cut(jacket_plan, depth: height - 8)\n'
      '  sketch wall_whole_plan on xy(6) { wall_whole_shape = circle(r: wall_r) - circle(r: bore / 2 + 1) }\n  wall_whole = extrude(wall_whole_plan, 30)\n' % (pt(along(ROOT, SPIGOT, -1)), pt(along(ROOT, SPIGOT, LONG)), TUBE, pt(along(ROOT, SPIGOT, -3)), pt(along(ROOT, SPIGOT, LONG + 1)), WET))

CLIP = 8                                                                # middle of each clip, from the hose's end
clips = {}
for k, title in (('front', 'front barrel'), ('rear', 'rear barrel')):
    end, d = on_barrel(k, along(ROOT, SPIGOT, LONG)), on_barrel(k, SPIGOT, False)
    a, b = along(FORK, OUT[k], REACH - GRIP), along(end, d, -GRIP)
    first, corners, last = ROUTE[k]; route = [a, along(FORK, OUT[k], first), *corners, along(end, d, last), b]
    (P / ('coolant_hose_%s.part.txt' % k)).write_text('''partdown 2
part "Coolant hose, pump to %s" {
  // Written by model/generators/coolant.py. Engine axes
  // why: a moulded hose, because the bends are too tight for straight hose. It runs over the breather's outlet hose and stays clear of the mount spacer and the frame
  // rough: a route, not a made hose. The bend radius, %g mm on the centre line, is 1.5 times the bore (assumed for a moulded elbow)
  material "EPDM hose with polyester braid" (density: 0.0012 g/mm3)
  color "#22252a"
  bought
  designation "Moulded coolant hose, %g mm bore, %g mm wall, SAE J20 R4 or like it"
  route = tube(along: [%s], d: %g, bend: %g, wall: %g)
  frame world = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''' % (title, BEND, BORE, WALL, ', '.join(pt(p) for p in route), BORE + 2 * WALL, BEND, WALL))
    side = lambda d: unit((d[1], -d[0], 0)) if abs(d[2]) < 0.99 else (1, 0, 0)
    for n, p, q in (('pump', along(a, OUT[k], CLIP), OUT[k]), ('barrel', along(b, d, CLIP), d)):
        clips['%s_%s' % (k, n)] = 'place(origin: %s, z: [%s], x: [%s])' % (pt(p), ', '.join('%.5f' % v for v in q), ', '.join('%.5f' % (v + 0.0) for v in side(q)))
(paths.GENERATORS / 'coolant.json').write_text(json.dumps(clips, indent=1) + '\n')
