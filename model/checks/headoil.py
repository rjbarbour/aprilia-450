# The oil's way to the cylinder heads and back. Three questions, answered from a build:
#   1. Is each new passage open from end to end?
#   2. How much metal is left round each one, away from its ends and the places where it meets another passage on purpose?
#   3. How much oil stays in each cam box when the engine stands upright in the frame, once the rest has run out?
# Run after a plain build:  python3 model/checks/headoil.py [project folder]          add --passages to leave out question 3
import heapq, json, math, pathlib, re, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
args = [a for a in sys.argv[1:] if a != '--passages']; root = args[0] if args else str(paths.PROJECT)
O = json.load(open(paths.GENERATORS / 'oil.json'))
def text(part): return open('%s/%s.part.txt' % (root, part)).read()
def num(src, pattern): return float(re.search(pattern, src).group(1))
head, barrel, case, gasket = (text(p) for p in ('head', 'barrel', 'case_left', 'head_gasket'))
def let(name): return num(head, r'let %s = (-?[\d.]+)' % name)
TW, TL, TX, TY = map(float, re.search(r'tunnel = rect\(([\d.]+), ([\d.]+), center: \[(-?[\d.]+), (-?[\d.]+)\]', head).groups())          # the chain tunnel in the head
DECK, HEIGHT, THICK = num(case, r'param deck: length = ([\d.]+)'), num(barrel, r'param height: length = ([\d.]+)'), num(gasket, r'extrude\(plan, ([\d.]+)\)')
FACE = HEIGHT + THICK                                          # the head's gasket face above the deck
OFF = -num(case, r'frame front_deck = place\(origin: \[(-?[\d.]+)')
LEAN = {'front': -math.radians(num(case, r'let af = ([\d.]+)')), 'rear': math.radians(num(case, r'let ar = ([\d.]+)'))}
def engine(cy, p):
    """A cylinder's own axes, height above the deck, to the engine's."""
    x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); h = -1 if cy == 'front' else 1; t = LEAN[cy]; z = z + DECK
    return np.stack([h * (OFF + x), h * y * math.cos(t) + z * math.sin(t), -h * y * math.sin(t) + z * math.cos(t)], -1)
def probe(points, of):
    f = paths.scratch('headoil_%s.txt' % re.sub(r'\W.*', '', of.replace('.', '_'))); np.savetxt(f, np.asarray(points).reshape(-1, 3), fmt='%.3f')
    return np.loadtxt(paths.probe(f, root, of=of), usecols=0)

# ---- 1 and 2. passages: name, body, ends, bore, and how much to leave out at each end, mm
ox, oy, gx, gy, gz = (let(k) for k in ('oil_x', 'oil_y', 'gallery_x', 'gallery_y', 'gallery_z'))
open_end = num(head, r'frame oil_plug_seat = place\(origin: \[(-?[\d.]+)') + 8        # the cross gallery's far end, clear of its plug's thread
def bore(src, name): return num(src, r' %s = cut\(along: .*\], d: ([\d.]+)\)' % name)
right = text('case_right'); L, J, R = O['chest_drain']
# The feeds end inside the camshaft's bore, so their last 7 mm are left out of question 2 but not of question 1
rows = [('front feed, gallery to deck', 'case_right', *O['head_feeds']['front'], bore(right, 'front_head_feed'), 6, 7),
        ('rear feed, bearing channel to deck', 'case_left', *O['head_feeds']['rear'], bore(case, 'rear_head_feed'), 8, 7),
        ('chest drain, left half', 'case_left', J, L, bore(case, 'chest_drain'), 7, 8),
        ('chest drain, right half, to the pump', 'case_right', J, list(np.array(J) + (np.array(R) - J) * 40 / (J[0] - R[0])), bore(right, 'chest_drain'), 3, 7)]
def ends(name):                    # a drilling's two ends; a name in place of a number is one of the head's own sizes
    return [np.array([float(v) if re.fullmatch(r'-?[\d.]+', v) else let(v) for v in m.split(', ')]) for m in re.search(r' %s = cut\(along: \[\[(.*?)\], \[(.*?)\]\]' % name, head).groups()]
drain = ends('cam_box_drain')
for cy in ('front', 'rear'):
    up = lambda p: engine(cy, np.array(p) + [0, 0, FACE])
    rows += [('%s barrel riser' % cy, cy + '.barrel', engine(cy, [ox, oy, 0]), engine(cy, [ox, oy, HEIGHT]), bore(barrel, 'oil_riser'), 3, 1),
             ('%s head riser' % cy, cy + '.head', up([ox, oy, 0]), up([gx, gy, gz]), bore(head, 'oil_riser'), 4, 4),
             ('%s cam box drain' % cy, cy + '.head', up(drain[0]), up(drain[1]), bore(head, 'cam_box_drain'), 18, 19)]
    rows += [('%s cross gallery' % cy, cy + '.head', up([open_end, gy, gz]), up([gx, gy, gz]), bore(head, 'oil_gallery'), 1, 4)]
    rows += [('%s feed to a camshaft bearing' % cy, cy + '.head', *(up(p) for p in ends(name)), bore(head, name), 4, 7) for name in ('cam_feed_a', 'cam_feed_b')]
STEPS = np.array([0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 3, 3.5, 4])
print('%-38s %8s %9s %s' % ('passage', 'length', 'blocked', 'least metal round it, mm'))
work = []
for name, body, a, b, d, skip_a, skip_b in rows:
    a, b = np.array(a, float), np.array(b, float); length = np.linalg.norm(b - a); u = (b - a) / length
    e1 = np.cross(u, [0, 0, 1] if abs(u[2]) < 0.9 else [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1)
    mid = np.array([a + u * t for t in np.arange(0.5, length, 1.0)])
    ts = np.arange(skip_a, length - skip_b, 1.0); an = np.arange(24) * math.pi / 12
    ring = np.array([[[a + u * t + (d / 2 + s) * (math.cos(k) * e1 + math.sin(k) * e2) for s in STEPS] for k in an] for t in ts])
    if 'cross gallery' in name:      # it meets a bearing feed or a spray hole on purpose at five places
        keep = np.array([min(abs(open_end + t - x) for x in (-28, -16.5, 0, 16.5, 28)) > 3.6 for t in ts]); ring, ts = ring[keep], ts[keep]
    work.append((name, body, length, mid, ring, ts))
def measure(body):                   # every point of a body in one run of the command
    mine = [w for w in work if w[1] == body]; got = probe(np.vstack([np.vstack([m, r.reshape(-1, 3)]) for _, _, _, m, r, _ in mine]), body)
    return {w[0] + str(i): g for i, w, g in zip([k for k, w in enumerate(work) if w[1] == body], mine, np.split(got, np.cumsum([len(m) + r.size // 3 for _, _, _, m, r, _ in mine])[:-1]))}
found = {}
with ThreadPoolExecutor(2) as pool:
    for part in pool.map(measure, sorted({w[1] for w in work})): found.update(part)
for i, (name, body, length, mid, ring, ts) in enumerate(work):
    got = found[name + str(i)]; air = got[len(mid):].reshape(ring.shape[:3]) >= 0
    first = np.where(air.any(2), STEPS[air.argmax(2)] - 0.125, STEPS[-1]); at = np.unravel_index(first.argmin(), first.shape)
    print('%-38s %6.1f %5d of %d  %s%.1f, %.0f mm from the first end' % (name, length, (got[:len(mid)] < 0).sum(), len(mid), 'over ' if first.min() == STEPS[-1] else '', first.min(), ts[at[0]]))
if '--passages' in sys.argv: sys.exit()

# ---- 3. oil left standing: water-level search outward from the drain over the open space of the cam box, 1.5 mm grid
S = 1.5; X, Y, Z = (np.arange(*r, S) for r in ((-64, 80), (-78, 60), (-2, 125)))
grid = np.stack(np.meshgrid(X, Y, Z, indexing='ij'), -1)
parts = ('head', 'cover', 'cam', 'rocker', 'plug') + tuple('%s_%s' % (v, k) for v in ('in_a', 'in_b', 'ex_a', 'ex_b') for k in ('valve', 'spring', 'retainer')) + ('in_a_bucket', 'in_b_bucket') + tuple('%s_%d' % (n, i) for n in ('stud', 'washer') for i in range(1, 5))
print()
for cy in ('front', 'rear'):
    p = engine(cy, grid + [0, 0, FACE]); well = np.hypot(grid[..., 0], grid[..., 1]) < num(head, r'plug_well = cut\(along: .*\], d: ([\d.]+)\)') / 2 + 1       # the spark plug's well is outside the cam box
    open_ = ~well & (probe(p, ','.join(cy + '.' + k for k in parts)) > 0).reshape(grid.shape[:3]); height = p[..., 2]
    level = np.full(open_.shape, np.inf); heap = []
    tunnel = open_ & (abs(grid[..., 0] - TX) < TW / 2 - 0.5) & (abs(grid[..., 1] - TY) < TL / 2 - 0.5)          # oil that reaches the chain tunnel falls to the case
    for i in np.argwhere(tunnel): i = tuple(i); level[i] = height[i]; heap.append((level[i], i))
    heapq.heapify(heap)
    while heap:
        l, i = heapq.heappop(heap)
        if l > level[i]: continue
        for ax in range(3):
            for s in (-1, 1):
                j = list(i); j[ax] += s; j = tuple(j)
                if 0 <= j[ax] < open_.shape[ax] and open_[j]:
                    n = max(l, height[j])
                    if n < level[j]: level[j] = n; heapq.heappush(heap, (n, j))
    inside = np.isfinite(level) & (abs(grid[..., 0]) < 56) & (grid[..., 2] > 45) & (grid[..., 1] < 52) & (grid[..., 1] > -67)
    under = inside & (level > height + S); pool = under.sum() * S ** 3 / 1000
    print('%s cam box: %.0f cm3 of open space, %.0f cm3 of oil left standing' % (cy, inside.sum() * S ** 3 / 1000, pool), end='')
    if under.any(): k = np.unravel_index(np.where(under, level - height, -1).argmax(), level.shape); print(', deepest %.0f mm, at %s in the head\'s axes' % ((level - height)[k], grid[k].round(0).tolist()), end='')
    print()
