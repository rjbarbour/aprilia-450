# Whether the parts that stand on the cylinder head are held by it. Four questions, answered from a build:
#   1. Does each head stud's washer lie on metal, and its nut on the washer?
#   2. How much of each valve spring's end ring stands on metal?
#   3. How far is the spark plug's electrode from the piston at top dead centre?
#   4. How far apart are the pockets for the valve seats?
# Run:  python3 model/checks/headfit.py [project folder]
import itertools, math, pathlib, re, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths, dims
root = sys.argv[1] if len(sys.argv) > 1 else str(paths.PROJECT)
def text(part): return open('%s/%s.txt' % (root, part)).read()
def num(src, pattern): return float(re.search(pattern, src).group(1))
B, S, H, V, C = dims.banks(root), dims.stack(root), dims.head(root), dims.valve_heads(root), dims.crank_train(root)
head, washer, stud, spring, plug = (text(p + '.part') for p in ('head', 'head_washer', 'stud', 'valve_spring', 'spark_plug'))
param = lambda src, name: num(src, r'param %s: \w+ = (-?[\d.]+)' % name); let = lambda name: num(head, r'let %s = (-?[\d.]+)' % name)
BASE = S['deck'] + S['barrel'] + S['gasket']
def engine(cy, p):
    """A cylinder's own axes, height above the head's gasket face, to the engine's."""
    x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); h = -1 if cy == 'front' else 1; t = math.radians(B[cy]['lean']) * h; z = z + BASE
    return np.stack([B[cy]['x'] + h * x, h * y * math.cos(t) + z * math.sin(t), -h * y * math.sin(t) + z * math.cos(t)], -1)
def probe(name, points, of, *more):
    f = paths.scratch('headfit_%s.txt' % name); np.savetxt(f, np.asarray(points).reshape(-1, 3), fmt='%.4f')
    return np.loadtxt(paths.probe(f, root, *more, of=of), usecols=0).reshape(np.shape(points)[:-1])
turn = np.radians(np.arange(0, 360, 5)); SX, SY = map(float, re.search(r'nut_seat_a = cut\(along: \[\[([\d.]+), ([\d.]+), ex_nut_seat\]', head).groups())     # the stud nearest +x, +y
studs = [(s, t) for s, t in itertools.product((SX, -SX), (SY, -SY))]
va = math.radians(H['valve_angle'])

pts, rows = [], []                      # each row: what it is, then two rings of points, just under the seat and just over it
def ring(what, centre, axis, r):
    axis = np.array(axis, float); u = np.cross(axis, [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(axis, u)
    circle = np.array(centre) + r * (np.cos(turn)[:, None] * u + np.sin(turn)[:, None] * w)
    rows.append(what); pts.append([circle - 0.1 * axis, circle + 0.1 * axis])
ri, ro = param(washer, 'inner') / 2, param(washer, 'outer') / 2
for x, y in studs:
    z = let('ex_nut_seat' if y > 0 else 'in_nut_seat')
    for r, n in ((ri + 0.3, 'inner'), ((ri + ro) / 2, 'middle'), (ro - 0.1, 'outer')): ring('washer at (%g, %g), %s edge' % (x, y, n) if n != 'middle' else 'washer at (%g, %g), middle' % (x, y), (x, y, z), (0, 0, 1), r)
asm = text('front_cylinder.asm'); ex = lambda k: num(asm, r'use ex_a_spring = part\("valve_spring.part".*?%s: ([\d.]+)' % k)
for side, sign, seat, coil, wire in (('inlet', -1, param(spring, 'seat'), param(spring, 'coil_d'), param(spring, 'wire')), ('exhaust', 1, ex('seat'), ex('coil_d'), ex('wire'))):
    k = side[:2]; axis = (0, sign * math.sin(va), math.cos(va))
    for x in (H[k + '_x'], -H[k + '_x']):
        for r, n in ((coil / 2, 'middle of the wire'), ((coil + wire) / 2, 'outer edge'), ((coil - wire) / 2, 'inner edge')):
            ring('%s spring at x = %g, %s' % (side, x, n), np.array([x, H[k + '_y'], H['seat_z']]) + seat * np.array(axis), axis, r)
print('Share of each ring that has head metal just under it and none just over it')
print('%-42s %7s %7s' % ('', 'front', 'rear'))
got = {cy: probe(cy, engine(cy, pts), cy + '.head') for cy in B}
for i, what in enumerate(rows): print('%-42s %6.0f%% %6.0f%%' % (what, *(100 * ((got[cy][i, 0] < 0) & (got[cy][i, 1] > 0)).mean() for cy in B)))
print()
thick = param(washer, 'thick')
for side, y, name, n in (('exhaust', SY, 'ex_nut_seat', 1), ('inlet', -SY, 'in_nut_seat', 2)):
    nut = num(asm, r'use stud_%d = part\("stud.part", nut_at: ([\d.]+)\)' % n)          # above the case deck
    print('%s side studs: nut %.2f mm from the washer' % (side, nut - S['barrel'] - S['gasket'] - let(name) - thick))

seat_to_tip = -num(plug, r'polygon\(\[\[0, (-[\d.]+)\]')
tip = num(head, r'param roof_h: \w+ = ([\d.]+)') + num(head, r'let plug_z = roof_h \+ ([\d.]+)') - seat_to_tip
g = np.array([[r * math.cos(a), r * math.sin(a), tip] for r in (0, 1, 2, 2.5) for a in turn[::6]])
FIRING = {'front': 360 + B['front']['lean'], 'rear': 720 - B['rear']['lean']}                    # crank_train.spin at each cylinder's firing top dead centre
print()
for cy in B:
    d = probe('plug_' + cy, engine(cy, g), 'crank_train.%s_piston' % cy, '--pose', 'crank_train.spin=%g' % FIRING[cy])
    print('%s: tip of the spark plug to the piston at top dead centre: %.2f mm' % (cy, d.min()))

c = {(k, s): (np.array([s * H[k + '_x'], H[k + '_y'], H['seat_z']]), let(k + '_seat_d') / 2) for k in ('in', 'ex') for s in (1, -1)}
print()
for a, b, what in ((('in', 1), ('in', -1), 'inlet to inlet'), (('ex', 1), ('ex', -1), 'exhaust to exhaust'), (('in', 1), ('ex', 1), 'inlet to exhaust')):
    print('metal between valve seat pockets, %s: %.2f mm at the height of the seats (calculated from the centres)' % (what, np.linalg.norm(c[a][0] - c[b][0]) - c[a][1] - c[b][1]))
