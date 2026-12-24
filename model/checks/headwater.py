# The coolant's way through one cylinder's barrel, gasket and head, and how hot the head gets. Four questions, answered from a build:
#   1. Does coolant that enters the barrel reach the head's outlet, and does it stay out of every other space?
#   2. How large are the openings in the gasket, and the way across the head over the exhaust ports?
#   3. How much metal is left between the head's coolant and everything else?
#   4. How hot is the head, by steady conduction?
# Question 3 and 4 need the head without its coolant space. The script makes that copy itself, in the scratch folder.
# Run after a plain build:  python3 model/checks/headwater.py [project folder]          needs scipy
# Limits of question 4: the gas gives each square millimetre of the chamber the same heat, and of the exhaust ports likewise.
# The valves, the barrel and the oil take none of it. Nothing is calibrated against a test.
import math, pathlib, re, shutil, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy import ndimage, sparse
from scipy.sparse import linalg
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths, dims
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else paths.PROJECT)
CY = 'front'                                                   # both heads are one casting
B, S, H = dims.banks(str(root))[CY], dims.stack(str(root)), dims.head(str(root))
head = (root / 'head.part.txt').read_text(); BASE = S['deck'] + S['barrel'] + S['gasket']; FACE = S['barrel'] + S['gasket']
def engine(p):
    """The head's own axes, height above its gasket face, to the engine's."""
    x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); t = -math.radians(B['lean']); z = z + BASE
    return np.stack([B['x'] - x, -y * math.cos(t) + z * math.sin(t), y * math.sin(t) + z * math.cos(t)], -1)
def probe(name, project, grid, of):
    f = paths.scratch('headwater_%s.txt' % name); np.savetxt(f, engine(grid).reshape(-1, 3), fmt='%.3f')
    return np.loadtxt(paths.probe(f, project, of=of), usecols=0).reshape(grid.shape[:-1])
def box(x, y, z, h): return np.stack(np.meshgrid(*(np.arange(a + h / 2, b, h) for a, b in (x, y, z)), indexing='ij'), -1)

dry = pathlib.Path(paths.scratch('headwater_dry')); shutil.rmtree(dry, ignore_errors=True); shutil.copytree(root, dry)
a = re.search(r'^  // (Water: kidneys|Coolant\. It enters)', head, re.M).start(); b = head.index('  // why: the camshaft bearings, the lobes and the rocker pad had no oil')
(dry / 'head.part.txt').write_text(head[:a] + ''.join(re.findall(r'^  frame .*\n', head[a:b], re.M)) + head[b:])
for tab in dry.glob('*.tab.txt'): tab.unlink()
h1, h2 = 1.0, 1.5
whole = box((-75, 60), (-68, 60), (-FACE, 50), h1); part = (slice(19, 131), slice(19, 118), slice(42, 91)); near = whole[part]; coarse = box((-61.5, 61.5), (-70.5, 60), (0, 63), h2)
plugs = ''.join(',%s.%s' % (CY, n) for n in re.findall(r'use (bridge_plug_\w+) =', (root / ('%s_cylinder.asm.txt' % CY)).read_text()))
jobs = [('whole', root, whole, '%s.head,%s.gasket,%s.barrel%s' % (CY, CY, CY, plugs)), ('dry', dry, near, CY + '.head'),
        ('wet2', root, coarse, CY + '.head'), ('dry2', dry, coarse, CY + '.head')]
with ThreadPoolExecutor(2) as pool: d = dict(zip((j[0] for j in jobs), pool.map(lambda j: probe(*j), jobs)))

# ---- 1 and 2
TW, TL, TX, TY = map(float, re.search(r'tunnel = rect\(([\d.]+), ([\d.]+), center: \[(-?[\d.]+), (-?[\d.]+)\]', head).groups())          # the chain tunnel in the head
free = d['whole'] > 0; X, Y, Z = np.moveaxis(whole, -1, 0)
label, _ = ndimage.label(free)
barrel = (root / 'barrel.part.txt').read_text(); sx, sy, sz = (float(v) for v in re.search(r'inlet_bore = cut\(along: \[\[(-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\]', barrel).groups())
out = re.search(r'coolant_bore = cut\(along: \[\[(-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\]', head).groups(); ox, oy, oz = map(float, out)
cell = lambda x, y, z: label[tuple(np.unravel_index(((X - x) ** 2 + (Y - y) ** 2 + (Z - z) ** 2).argmin(), X.shape))]
start, end = cell(sx, sy - 5, sz - FACE), cell(ox - 15, oy, oz); wet = label == start
sealed = start not in (cell(0, 0, -20), cell(TX, TY, 10), cell(-50, 0, 49.5), cell(58, 58, -20))
print('coolant reaches the outlet: %s; it stays out of the bore, the chain tunnel, the cam box and the air outside: %s' % tuple('yes' if v else 'NO' for v in (start and start == end, sealed)))
layer = wet[:, :, np.argmin(abs(whole[0, 0, :, 2] + S['gasket'] / 2))]; x2, y2 = whole[:, :, 0, 0], whole[:, :, 0, 1]
print('gasket openings: %.0f mm2 on the chain side, %.0f mm2 on the other side, %.0f mm2 over the exhaust side of the barrel jacket' % tuple((layer & k).sum() * h1 ** 2 for k in ((x2 > 0) & (y2 < 32), (x2 < 0) & (y2 < 32), y2 >= 32)))
i = np.argmin(abs(whole[:, 0, 0, 0])); print('way across the head on the centre line: %.0f mm2' % ((wet[i] & (whole[i, :, :, 2] > 2) & (whole[i, :, :, 1] < 40)).sum() * h1 ** 2))

# ---- 3
cool = free[part] & (d['dry'] < 0); print('coolant in the head: %.0f cm3' % (cool.sum() / 1000))
thin = np.where(cool & (near[..., 2] > 6), -d['dry'], 99.0); spots, n = ndimage.label(thin < 3.5, np.ones((3, 3, 3)))
print('least metal between the coolant and another space, to about 0.5 mm:')
for k in range(1, n + 1):
    t = np.where(spots == k, thin, 99); p = near[np.unravel_index(t.argmin(), t.shape)]
    if (spots == k).sum() > 2: print('   %.1f mm at (%.0f, %.0f, %.0f)' % (t.min(), *p))

# ---- 4
G, k_al, k_seat, Tw = coarse, 150.0, 30.0, 95.0                # W/mK for the casting and for the seat rings (recalled), coolant C
x, y, z = np.moveaxis(G, -1, 0); r = np.hypot(x, y); metal = d['dry2'] < 0; water = (d['wet2'] > 0) & metal; K = np.full(metal.shape, k_al)
rings = np.zeros(metal.shape, bool); su, cu = math.sin(math.radians(H['valve_angle'])), math.cos(math.radians(H['valve_angle']))
if 'in_seat_d' in head:
    let = lambda n: float(re.search(r'let %s = ([\d.]+)' % n, head).group(1)); throat = lambda n: float(re.search(r'sketch %s_ring0 on .*circle\(d: ([\d.]+)\)' % n, head).group(1))
    for k, s in (('in', -1), ('ex', 1)):
        for sx in (1, -1):
            q = G - np.array([sx * H[k + '_x'], H[k + '_y'], H['seat_z']]); u = np.array([0, s * su, cu]); t = q @ u; rr = np.linalg.norm(q - t[..., None] * u, axis=-1)
            rings |= (t > 0.5) & (t < let('seat_top')) & (rr < let(k + '_seat_d') / 2) & (rr > throat(k + '_a') / 2) & ~metal
metal |= rings; K[rings] = k_seat; solid = metal & ~water; gas = ~metal
chamber = gas & (r < 33) & (z < 8); port = gas & (y > 8) & (z >= 8) & (z < 30) & (abs(x) < 34) & ~chamber & (d['dry2'] < 14)
def faces(of):
    total = np.zeros(solid.shape)
    for ax in range(3):
        for sg in (1, -1):
            m = np.roll(of, sg, ax); edge = [slice(None)] * 3; edge[ax] = 0 if sg == 1 else -1; m[tuple(edge)] = False; total += solid & m
    return total[solid]
fw, fc, fe = faces(water), faces(chamber), faces(port); index = -np.ones(solid.shape, int); index[solid] = np.arange(solid.sum()); ks = K[solid]; I, J = [], []
for ax in range(3):
    p, q = [slice(None)] * 3, [slice(None)] * 3; p[ax], q[ax] = slice(None, -1), slice(1, None); both = solid[tuple(p)] & solid[tuple(q)]
    I.append(index[tuple(p)][both]); J.append(index[tuple(q)][both])
I, J = np.concatenate(I), np.concatenate(J); g = 2 * ks[I] * ks[J] / (ks[I] + ks[J]) * h2 * 1e-3
A = sparse.coo_matrix((-g, (I, J)), (len(ks), len(ks))); A = (A + A.T).tocsr(); own = -np.asarray(A.sum(1)).ravel(); area = (h2 * 1e-3) ** 2 / 1.3       # a stepped wall has about 1.3 times the area of the smooth one
def solve(chamber_w, port_w, film, gas_c=None, port_c=None):
    """Temperatures. With gas temperatures given, the heat is what would flow into metal at 200 C, and falls as the metal gets hotter."""
    qc, qe = chamber_w * fc / fc.sum(), port_w * fe / fe.sum(); w = film * area * fw
    if gas_c: qc, qe = qc / (gas_c - 200), qe / (port_c - 200); diag, load = own + w + qc + qe + 1e-9, qc * gas_c + qe * port_c + w * Tw
    else: diag, load = own + w + 1e-9, qc + qe + w * Tw
    t, bad = linalg.cg(A + sparse.diags(diag), load, rtol=1e-6, M=sparse.diags(1 / diag), maxiter=5000); assert not bad
    T = np.full(solid.shape, np.nan); T[solid] = t; return T, (w * (t - Tw)).sum()
alloy = solid & ~rings; places = (('between exhaust valves', alloy & (abs(x) < 3) & (y > 5) & (y < 18) & (z < 14), np.nanmax), ('between inlet valves', alloy & (abs(x) < 3) & (y < -4) & (y > -18) & (z < 14), np.nanmax),
                                  ('hottest alloy', alloy, np.nanmax), ('round the plug, mean', alloy & (r < 10) & (z > 7) & (z < 26), np.nanmean))
print('head surface wetted by coolant: %.0f cm2' % (fw.sum() * area * 1e4))
print('temperatures, C. Coolant at %.0f C' % Tw); print('%-58s %6s ' % ('', 'heat W') + ' '.join('%22s' % p[0] for p in places))
for name, load, gas_t in (('70 mph, 2.9 kW', (1900, 1000), ()), ('70 mph, heat falls as the metal warms', (1900, 1000), (900, 600)), ('70 mph, half the heat, falling likewise', (950, 500), (900, 600)), ('9,000 rpm full throttle, 6 kW, falling likewise', (4000, 2000), (1100, 850))):
    for film in (5e3, 15e3):
        T, heat = solve(*load, film, *gas_t); print('%-50s film %2.0f %6.0f ' % (name, film / 1e3, heat) + ' '.join('%22.0f' % f(T[m]) for _, m, f in places))
