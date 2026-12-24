# Flow area at stations along the inlet and exhaust ports of the head.
# At each station a flat grid of points, square to the flow, is probed against the head's metal. The open cells joined to the
# port's centre line are counted. The two valve stems (5 mm, taken as 5.1 mm with their clearance) are counted as metal, so the
# figures are the area left round a stem where one crosses the port. The valve guides and seat inserts are not drawn.
# Run after a plain build:  python3 model/checks/portarea.py old|new [project folder]
#   old: centre lines read from the spline points in head.part.txt (the head before the forks were blended)
#   new: centre lines read from model/generators/ports.json, which model/generators/ports.py writes
import pathlib, sys, re, json, math, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
import dims
from scipy import ndimage
from scipy.interpolate import CubicSpline
mode = sys.argv[1]
root = sys.argv[2] if len(sys.argv) > 2 else str(paths.PROJECT)
STEP, HALF = 0.25, 30.0
src = open(root + '/head.part.txt').read()
def par(name): return float(re.search(r'param %s: \w+ = ([\d.]+)' % name, src).group(1))
ang = math.radians(par('valve_angle')); su, cu = math.sin(ang), math.cos(ang)
def let(name): return float(re.search(r'let %s = (-?[\d.]+)' % name, src).group(1))     # valve positions and seat height are defined once, in the head
IN = dict(x=let('in_x'), y=let('in_y'), ax=np.array([0, -su, cu])); EX = dict(x=let('ex_x'), y=let('ex_y'), ax=np.array([0, su, cu])); SEAT = let('seat_z')
stems = [(np.array([s * P['x'], P['y'], SEAT]), P['ax']) for P in (IN, EX) for s in (1, -1)]
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)

def dense(pts, n=400):
    pts = np.array(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    cs = CubicSpline(t, pts); u = np.linspace(0, t[-1], n); return cs(u)
def at_frac(line, f):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; i = min(np.searchsorted(s, f * s[-1]), len(line) - 2); i = max(i, 1)
    return line[i], unit(line[i + 1] - line[i - 1]), s[i]

def ports():
    if mode == 'old':
        def sp(name):
            m = re.search(r'%s = cut\(along: spline\(\[(.*?)\]\), d: ([\d.]+)\)' % name, src); txt = m.group(1)
            txt = re.sub(r'\b(in_x|ex_x|in_y|ex_y|seat_z)\b', lambda k: repr(let(k[1])), txt).replace('su', repr(su)).replace('cu', repr(cu))
            return dense(eval('[' + txt + ']'))
        def bore(name):
            m = re.search(r'%s = cut\(along: \[\[(.*?)\], \[(.*?)\]\]' % name, src); return [np.array(eval('[' + g + ']'), float) for g in m.groups()]
        return {'inlet': dict(a=sp('in_port_a'), b=sp('in_port_b'), fork=None, bore=bore('in_bore'), face=np.array([0, -92, 64.75])),
                'exhaust': dict(a=sp('ex_port_a'), b=sp('ex_port_b'), fork=None, bore=bore('ex_bore'), face=np.array([15.5, 61.3, 19.75]))}
    J = json.load(open(paths.GENERATORS / 'ports.json')); out = {}
    for k in ('inlet', 'exhaust'):
        out[k] = dict(a=np.array(J[k]['a']), b=np.array(J[k]['b']), fork=np.array(J[k]['fork']),
                      bore=[np.array(J[k]['bore'][0]), np.array(J[k]['bore'][1])], face=np.array(J[k]['face']))
    return out

stations = []   # (port, label, distance, origin, normal, seeds)
for name, P in ports().items():
    fr = np.linspace(0.12, 1.0, 9) if mode == 'old' else np.linspace(0.1, 1.0, 10)
    dist = 0
    for f in fr:
        pa, ta, sa = at_frac(P['a'], f); pb, tb, sb = at_frac(P['b'], f)
        n = unit(ta + tb); d = pa - pb
        if np.linalg.norm(d) > 1: n = unit(n - n.dot(unit(d)) * unit(d))
        stations.append((name, 'branches, %3.0f%% of their length' % (100 * f), (sa + sb) / 2, (pa + pb) / 2, n, [pa, pb])); dist = (sa + sb) / 2
    b0, b1 = P['bore']; nb = unit(b1 - b0)
    if P['fork'] is not None:
        F = P['fork']; L = np.linalg.norm(np.diff(F, axis=0), axis=1).sum()
        for q in (0.25, 0.5, 0.75):
            pf, tf, sf = at_frac(F, q); stations.append((name, 'fork, %2.0f%% of its length' % (100 * q), dist + sf, pf, tf, [pf]))
        dist += L; start = 0.0
    else:
        end = (P['a'][-1] + P['b'][-1]) / 2; start = max(0.0, (end - b0).dot(nb)) + 1.0; dist += 1.0
    Lb = (P['face'] - b0).dot(nb)
    for s in np.linspace(start + (0.5 if P['fork'] is not None else 0), Lb - 1.0, 6):
        stations.append((name, 'face bore, %4.1f mm before the face' % (Lb - s), dist + s - start, b0 + s * nb, nb, [b0 + s * nb]))

g = np.arange(-HALF, HALF + STEP / 2, STEP); G1, G2 = np.meshgrid(g, g, indexing='ij'); allp = []
frames = []
for (_, _, _, o, n, _) in stations:
    e1 = unit(np.cross(n, [0, 0, 1]) if abs(n[2]) < 0.95 else np.cross(n, [1, 0, 0])); e2 = np.cross(n, e1); frames.append((e1, e2))
    allp.append(o + G1[..., None] * e1 + G2[..., None] * e2)
pts = np.concatenate([p.reshape(-1, 3) for p in allp]); f = paths.scratch('portarea.txt'); cols = []
for c0 in range(0, len(pts), 240000):      # in batches: one large probe file ran the session out of memory
    np.savetxt(f, pts[c0:c0 + 240000], fmt='%.4f')
    res = np.loadtxt(paths.probe(f, root, '--only', 'head.part')); cols.append(res[:, 0])     # stops if the probe fails
dcol = np.concatenate(cols)
N = len(g); k = 0
print('Port flow areas, head %s the fork change. Grid %.2f mm; each figure is good to about 1%%. Stems counted as metal.' % ('BEFORE' if mode == 'old' else 'AFTER', STEP))
last = None; low = {}; lowwall = {}
for i, (name, label, dist, o, n, seeds) in enumerate(stations):
    if name != last:
        print('\n%s port (%s)\n  %-38s %8s %9s %9s  %-26s %s' % (name.upper(), 'stations run from the valves to the face', 'station', 'along mm', 'area mm2', 'as one d', 'thinnest wall mm, where', 'note')); last = name
    d = dcol[k:k + N * N].reshape(N, N); P3 = allp[i]; k += N * N
    void = d > 0; stemmask = np.zeros_like(void)
    for (s0, ax) in stems:
        v = P3 - s0; t = v @ ax; rad = np.linalg.norm(v - t[..., None] * ax, axis=-1); stemmask |= (rad < 2.55) & (t > 0)
    void &= ~stemmask
    lab, _ = ndimage.label(void); e1, e2 = frames[i]; ids = set(); parts = []
    for sd in seeds:
        i1 = int(round(((sd - o).dot(e1) + HALF) / STEP)); i2 = int(round(((sd - o).dot(e2) + HALF) / STEP))
        w = lab[max(i1 - 12, 0):i1 + 13, max(i2 - 12, 0):i2 + 13]; c = np.bincount(w[w > 0]) if (w > 0).any() else []
        if len(c): ids.add(int(np.argmax(c)))
    area = sum((lab == j).sum() for j in ids) * STEP * STEP
    edge = any(((lab == j)[[0, -1], :]).any() or ((lab == j)[:, [0, -1]]).any() for j in ids)
    note = ('two separate passages, %.0f + %.0f' % tuple((lab == j).sum() * STEP * STEP for j in sorted(ids))) if len(ids) == 2 else ('one passage' if len(seeds) == 2 else '')
    if edge: note += ' OPEN TO THE OUTSIDE OF THE GRID, figure not valid'
    # thinnest wall round the port in this plane: from each seed, walk outward every 5 degrees through the wall to the next open
    # space; the wall there is twice the greatest depth below the surface met on the way (depths are true distances in 3D)
    region = np.isin(lab, list(ids)); thin = (99.0, None)
    for sd in seeds:
        c1 = ((sd - o).dot(e1) + HALF) / STEP; c2 = ((sd - o).dot(e2) + HALF) / STEP
        for a in np.radians(np.arange(0, 360, 5)):
            t = np.arange(0, 2 * HALF / STEP); j1 = np.round(c1 + t * math.cos(a)).astype(int); j2 = np.round(c2 + t * math.sin(a)).astype(int)
            ok = (j1 >= 0) & (j1 < N) & (j2 >= 0) & (j2 < N); j1, j2 = j1[ok], j2[ok]; inreg = region[j1, j2]; vd = void[j1, j2]
            if not inreg.any(): continue
            i_a = int(np.argmax(~vd & (np.arange(len(vd)) > np.argmax(inreg))))      # first metal cell after the port
            if vd[i_a] or not vd[i_a:].any(): continue                                 # no wall met, or metal to the edge of the grid
            i_b = i_a + int(np.argmax(vd[i_a:]))                                        # first open cell beyond the wall
            if region[j1[i_b], j2[i_b]] or stemmask[j1[i_a:i_b], j2[i_a:i_b]].any(): continue   # the wall between the two branches, or a valve guide, is not counted
            deep = -d[j1[i_a:i_b], j2[i_a:i_b]]; w = 2 * deep.max(); k2 = i_a + int(np.argmax(deep))
            if w < thin[0]: thin = (w, P3[j1[k2], j2[k2]])
    wall = '%5.1f at [%.0f, %.0f, %.0f]' % (thin[0], *thin[1]) if thin[1] is not None else '  no other space within reach'
    print('  %-38s %8.1f %9.0f %9.1f  %-26s %s' % (label, dist, area, 2 * math.sqrt(area / math.pi), wall, note))
    if thin[1] is not None: lowwall[name] = min(lowwall.get(name, (1e9, '')), (thin[0], label + ', at ' + wall.split('at ')[1]))
    if not edge: low[name] = min(low.get(name, (1e9, '')), (area, label))
print()
for name, (a, label) in low.items(): print('%s: smallest area %.0f mm2, at "%s"' % (name, a, label.strip()))
for name, (w, label) in lowwall.items(): print('%s: thinnest wall beside the port %.1f mm, at "%s"' % (name, w, label.strip()))
print('A wall figure is the metal between the port and the nearest other space in the plane of the station: another port, the water, a bolt hole, the chamber or the outside. The wall between the two branches and the valve guide bores are left out.')
