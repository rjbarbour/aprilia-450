# The fits and end clearances of issues #181 and #115, measured on the built model:
#   the narrowest strip of joint face between the crank chamber and the gearbox, in each half and where both touch;
#   metal round the ring dowels and the joint screw beside that strip; and the end clearances of the shafts.
# Run:  python3 model/checks/fits.py [project folder]
import json, pathlib, re, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
root = sys.argv[1] if len(sys.argv) > 1 else str(paths.PROJECT)
STEP = 0.2


def probe(body, points):
    f = paths.scratch('fits_%s.txt' % body); np.savetxt(f, np.array(points), fmt='%.3f')
    paths.probe(f, root, '--only', body + '.part')
    return np.loadtxt(f + '.out', usecols=0)


def strip(metal, ys, zs):
    """Least distance across the metal between the air at the crank's side and the air at the gearbox's side, and where."""
    label, _ = ndimage.label(~metal)
    crank, box = label[0, len(zs) // 2], label[-1, len(zs) // 2]        # the window's two edges, at mid height
    if not crank or not box or crank == box:
        raise SystemExit('the window does not separate the two chambers')
    far = ndimage.distance_transform_edt(label != crank) * STEP
    far[label != box] = 1e9
    i, k = np.unravel_index(far.argmin(), far.shape)
    return far[i, k], ys[i], zs[k]


ys, zs = np.arange(50, 84, STEP), np.arange(-6, 36, STEP)
Y, Z = np.meshgrid(ys, zs, indexing='ij')
screws = json.load(open(paths.GENERATORS / 'screws.json')); fits = json.load(open(paths.GENERATORS / 'fits.json'))
solid = {}
print('Strip of joint face between the crank chamber and the gearbox, 0.3 mm from the joint, on a %.1f mm grid:' % STEP)
for body, sign in (('case_left', 1), ('case_right', -1)):
    points = [(sign * 0.3, y, z) for y, z in zip(Y.ravel(), Z.ravel())]
    rings = []
    for i, d_out in zip(fits['dowelled'], fits['dowel_d']):
        for r in np.arange(d_out / 2 + 0.5, d_out / 2 + 4.1, 0.25):
            rings += [(i, r, sign * x, screws[i - 1][0] + r * np.cos(a), screws[i - 1][1] + r * np.sin(a)) for x in (0.5, 3, 6) for a in np.arange(0, 2 * np.pi, 0.1)]
    d = probe(body, points + [r[2:] for r in rings])
    solid[body] = (d[:len(points)] < 0).reshape(Y.shape)
    print('  %-10s %.1f mm at y %.1f, z %.1f' % ((body,) + strip(solid[body], ys, zs)))
    air = d[len(points):] > 0
    for i, d_out in zip(fits['dowelled'], fits['dowel_d']):
        out = [r[1] for r, a in zip(rings, air) if a and r[0] == i]
        print('  %-10s metal round the dowel at joint screw %d: %s mm' % (body, i, '%.2f' % (min(out) - d_out / 2 - 0.25) if out else 'more than 4'))
print('  %-10s %.1f mm at y %.1f, z %.1f' % (('both',) + strip(solid['case_left'] & solid['case_right'], ys, zs)))
WANT = [('crank_train.thrust_washer_inner', 'crank_train.crank'), ('crank_train.thrust_washer_outer', 'crank_train.timing_gear'),
        ('timing.lay_washer', 'timing.lay_gear'), ('timing.lay_washer', 'case_right'),
        ('front.cam', 'front.head'), ('gearbox.mainshaft', 'case_left'), ('gearbox.output_shaft', 'case_right'),
        ('front.ex_a_retainer', 'front.rocker'), ('front.ex_a_seal', 'front.ex_a_spring'), ('front.in_a_seal', 'front.in_a_spring')]
ask = {}
for a, b in WANT: ask.setdefault(a, []).append(b)
text = paths.cad(root, *[p for a, bs in ask.items() for p in ('--gap', a + ':' + ','.join(bs))])
print('Least gaps between parts, mm (0 or a little below: they touch, within the mesh):')
part = None
for line in text.splitlines():
    if m := re.match(r'Gaps from (\S+),', line): part = m[1]
    elif m := re.match(r'GAP to (\S+) \(body \d+\): (-?[\d.]+) mm at (\[.*?\])', line): print('  %-34s to %-28s %6s at %s' % (part, m[1], m[2], m[3]))
