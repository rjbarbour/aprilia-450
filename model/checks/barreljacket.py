# How hard gas pressure works the top of the barrel's bore wall, how far it moves, and how hot it runs beside its coolant jacket.
#   1. A slice of the barrel from the middle of one tie to the middle of the gap beside it, in 3D bricks. With no ties it is a plain ring.
#      The slice leaves out the head's clamp and grip, the stud columns and the chain tunnel. The real top edge is partly held by the gasket.
#   2. The coolant's film in the jacket, from a pipe formula, with the flow going both ways round the bore.
# Run:  python3 model/checks/barreljacket.py [project folder] [--compare]     about 20 s; --compare adds the barrels that were not chosen
import math, pathlib, re, sys, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
words = [a for a in sys.argv[1:] if not a.startswith('--')]
root = words[0] if words else str(paths.PROJECT)
part = open(root + '/barrel.part.txt').read(); gasket = open(root + '/head_gasket.part.txt').read()
def num(src, pattern):
    m = re.search(pattern, src)
    if not m: raise SystemExit('barreljacket.py: could not find %s in the part file' % pattern)
    return float(m.group(1))
BORE, TOP = (num(part, r'param %s: \w+ = ([\d.]+)' % n) for n in ('bore', 'height'))
WALL, GAP, OUTER = num(part, r'let wall_r = bore / 2 \+ ([\d.]+)'), num(part, r'let jacket_r = wall_r \+ ([\d.]+)'), num(part, r'let outer_r = jacket_r \+ ([\d.]+)')
FLOOR, FOOT = num(part, r'jacket = cut\(jacket_plan, depth: height - ([\d.]+)\)'), num(part, r'circle\(d: bore \+ ([\d.]+)\)') / 2
INLET = num(part, r'inlet_bore = .*d: ([\d.]+)\)')

E, NU, EXPAND = 70e3, 0.33, 21.5e-6             # A356: MPa, and per K (recalled)
FATIGUE, ULTIMATE = 52.5, 230.0                 # A356-T6, MPa: the reversed fatigue strength used for the cases (assumed), and strength cold (recalled)
PEAK = 9.2                                      # MPa, the peak pressure the part review used (assumed; docs/design-basis.md gives lower average cycles)
DENSITY = num(part, r'density: ([\d.]+)') * 1e3 # g per mm3 to g per cm3
c = E / ((1 + NU) * (1 - 2 * NU)); D = np.diag([E / (1 + NU)] * 3 + [E / 2 / (1 + NU)] * 3); D[:3, :3] += c * NU

def ring(wall, gap, outer, ties=0, tie_w=6., tie_h=10., gas=8., p=PEAK, hotter=0.):
    """Top edge's movement, um (least, most), largest first stress in the bore wall, ties and outer wall, MPa, and mass above the deck, g.
    gas: how far down the bore the pressure reaches, mm. hotter: bore wall over outer wall, K."""
    ri = BORE / 2; rw, rj, ro = ri + wall, ri + wall + gap, ri + wall + gap + outer; n = ties or 8
    rs = np.unique(np.round(np.concatenate([np.linspace(ri, rw, max(5, int(wall) + 2)), np.linspace(rw, rj, 4), np.linspace(rj, ro, 4)]), 4))
    zs = np.unique(np.concatenate([np.arange(-12, TOP / 2, 3.), np.arange(TOP // 2, TOP + .01), [0, FLOOR]]))
    half = math.pi / n; tw = tie_w / (rw + rj) if ties else half / 2; ts = np.concatenate([np.linspace(0, tw, 5), np.linspace(tw, half, 11)[1:]])
    nid = np.arange(len(rs) * len(ts) * len(zs)).reshape(len(rs), len(ts), len(zs)); mid = lambda a: (a[1:] + a[:-1]) / 2
    R, T, Z = np.meshgrid(mid(rs), mid(ts), mid(zs), indexing='ij')
    void = (R > rw) & (R < rj) & (Z > FLOOR)
    if ties: void &= ~((T < tw) & (Z > TOP - tie_h))
    metal = ~void & ~((Z < 0) & (R > ri + FOOT)); e = np.argwhere(metal); corner = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    nodes = np.stack([nid[tuple((e + q).T)] for q in corner], 1); sg = corner * 2 - 1; axes = (rs, ts, zs)
    d = [a[e[:, i] + 1] - a[e[:, i]] for i, a in enumerate(axes)]; rc = mid(rs)[e[:, 0]]
    warm = lambda r: EXPAND * hotter * np.clip((rj - r) / gap, 0, 1)
    def strain(x):
        N = np.prod(1 + sg * x, 1) / 8; g = [sg[:, a] * np.prod(np.delete(1 + sg * x, a, 1), 1) / 8 for a in range(3)]; r = rc + x[0] * d[0] / 2; B = np.zeros((len(e), 6, 24))
        dr, dt, dz, Nr = g[0] * (2 / d[0])[:, None], g[1] * (2 / d[1] / r)[:, None], g[2] * (2 / d[2])[:, None], N / r[:, None]
        for row, col, v in ((0, 0, dr), (1, 0, Nr), (1, 1, dt), (2, 2, dz), (3, 0, dt), (3, 1, dr - Nr), (4, 1, dz), (4, 2, dt), (5, 0, dz), (5, 2, dr)): B[:, row, col::3] = v
        return B, r
    K, F = np.zeros((len(e), 24, 24)), np.zeros((len(e), 24))
    for q in sg / math.sqrt(3):
        B, r = strain(q); w = r * d[0] * d[1] * d[2] / 8; DB = np.einsum('kl,elj->ekj', D, B)
        K += np.einsum('eki,ekj,e->eij', B, DB, w, optimize=True); F += np.einsum('ekj,k,e->ej', DB, np.array([1, 1, 1, 0, 0, 0.]), warm(r) * w, optimize=True)
    dof = (nodes[:, :, None] * 3 + np.arange(3)).reshape(len(e), 24); size = nid.size * 3
    A = sp.csr_matrix((K.ravel(), (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())), shape=(size, size)); load = np.bincount(dof.ravel(), F.ravel(), size)
    for j in range(len(ts) - 1):
        for k in range(len(zs) - 1):
            if mid(zs)[k] > TOP - gas: np.add.at(load, 3 * nid[0, j:j + 2, k:k + 2], p * ri * (ts[j + 1] - ts[j]) * (zs[k + 1] - zs[k]) / 4)
    held = np.concatenate([3 * nid[:, 0].ravel() + 1, 3 * nid[:, -1].ravel() + 1, 3 * nid[rs >= ri + FOOT][:, :, zs == 0].ravel() + 2]); free = np.setdiff1d(np.unique(dof), held)
    u = np.zeros(size); A = A[free][:, free]; u[free], bad = sl.cg(A, load[free], rtol=1e-7, maxiter=8000, M=sp.diags(1 / A.diagonal())); assert not bad
    B, r = strain(np.zeros(3)); s = np.einsum('eij,ej->ei', B, u[dof]); s[:, :3] -= warm(r)[:, None]; s = s @ D
    S = s[:, [[0, 3, 5], [3, 1, 4], [5, 4, 2]]]; first = np.linalg.eigvalsh(S)[:, 2]; z = Z[metal]; edge = u[3 * nid[0, :, -1]] * 1e3
    where = (rc < rw, (rc > rw) & (rc < rj) & (z > FLOOR), rc > rj); mass = (rc * d[0] * d[1] * d[2])[z > 0].sum() * 2 * n * DENSITY / 1e3
    return edge.min(), edge.max(), [first[w].max() if w.any() else 0. for w in where], mass

def factor(s): return 1 / (s / 2 / FATIGUE + s / 2 / ULTIMATE)      # the stress goes from nothing to s and back on each cycle
def film(wall, gap, litres, watts):
    """Bore wall's wetted side over the coolant, K; speed, m/s; pressure lost along the jacket, kPa. Water and glycol, half and half, at 95 C (recalled)."""
    rho, cp, k, mu = 1020., 3650., 0.40, 0.75e-3; deep = TOP - FLOOR; area = gap * deep; dh = 2 * area / (gap + deep) * 1e-3; flow = litres / 6e4
    v = flow / 2 / (area * 1e-6); re_, pr = rho * v * dh / mu, cp * mu / k; f = (0.79 * math.log(re_) - 1.64) ** -2
    nu = f / 8 * (re_ - 1000) * pr / (1 + 12.7 * math.sqrt(f / 8) * (pr ** (2 / 3) - 1)); wet = 2 * math.pi * (BORE / 2 + wall) * deep * 1e-6
    return watts / wet / (nu * k / dh), v, f * math.pi * (BORE / 2 + wall + gap / 2) * 1e-3 / dh * rho * v * v / 2e3

barrels = [('as drawn: wall %.1f, jacket %.1f, outer wall %.1f' % (WALL, GAP, OUTER), (WALL, GAP, OUTER))]
if '--compare' in sys.argv: barrels += [('before issue #182: wall 4.5, jacket 5.5, outer wall 4', (4.5, 5.5, 4)), ('wall 4.5, jacket 3.5, outer wall 4', (4.5, 3.5, 4)), ('the same with eight ties, 6 wide, 10 deep', (4.5, 3.5, 4, 8)), ('as drawn, with eight ties', (WALL, GAP, OUTER, 8))]
print('Gas pressure %.1f MPa (assumed). All stresses and movements calculated; the top edge is taken as free.' % PEAK)
print('%-56s %9s %15s %34s %7s %6s' % ('', 'gas down', 'top edge moves', 'most stress, MPa', 'fatigue', 'mass')); print('%-56s %9s %15s %34s %7s %6s' % ('', 'mm', 'um', 'bore wall / ties / outer wall', 'factor', 'g'))
for name, size in barrels:
    for gas in (8., 15.):
        lo, hi, s, mass = ring(*size, gas=gas); print('%-56s %9.0f %15s %34s %7.2f %6.0f' % (name, gas, '%.0f to %.0f' % (lo, hi), '%.0f / %.0f / %.0f' % tuple(s), factor(s[0]), mass))
    lo, hi, s, _ = ring(*size, p=0., hotter=50.); print('%-56s %9s %15s %34s' % ('   heat alone, bore wall 50 K over the outer wall', '', '%.0f to %.0f' % (lo, hi), '%.0f / %.0f / %.0f' % tuple(s)))
# Coolant: flow of docs/design-basis.md (38 l/min at 9,000 rpm for both cylinders, in step with speed), heat of the same page, half to each cylinder and 40% of that to its barrel (assumed)
print('\nCoolant in one barrel. 40% of the cylinder\'s heat goes to the barrel (assumed)')
for state, rpm, kw in (('70 mph', 6994, 9.5), ('limiter, full throttle', 9000, 19.2)):
    for name, size in barrels[:2]:
        litres = 38 * rpm / 9000 / 2; hot, v, kpa = film(size[0], size[1], litres, kw * 1e3 / 2 * 0.4)
        print('%-24s %-56s %4.1f l/min, %.2f m/s, wall %3.0f K over the coolant, %.2f kPa lost' % (state, name, litres, v, hot, kpa))
w_in = num(gasket, r'let water_in = bore / 2 \+ ([\d.]+)'); w_out = w_in + num(gasket, r'let water_out = water_in \+ ([\d.]+)')
print('\nThe gasket is open from %.1f to %.1f mm outside the bore; the jacket runs from %.1f to %.1f' % (w_in, w_out, WALL, WALL + GAP))
corners = [[tuple(map(float, q)) for q in re.findall(r'\[(-?[\d.]+), (-?[\d.]+)\]', s)] for s in re.findall(r'polygon\((\[\[0, 0\].*?\]\])\)', re.search(r'slots = .*', gasket).group(0))]
open_mm2 = sum(abs(math.atan2(a[2][1], a[2][0]) - math.atan2(a[1][1], a[1][0])) for a in corners) * ((BORE / 2 + w_out) ** 2 - (BORE / 2 + w_in) ** 2) / 2
for state, rpm in (('70 mph', 6994), ('9,000 rpm', 9000)):
    q = 38 * rpm / 9000 / 2 / 6e4; loss = lambda a, k: k * 1020 * (q / (a * 1e-6)) ** 2 / 2e3
    print('%-10s through the two metering slots (%.0f mm2): %.1f m/s, %.1f kPa; into the barrel by its %g mm inlet: %.1f kPa (loss factors 1.5, recalled)' % (state, open_mm2, q / (open_mm2 * 1e-6), loss(open_mm2, 1.5), INLET, loss(math.pi / 4 * INLET ** 2, 1.5)))
