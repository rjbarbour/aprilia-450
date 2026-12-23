# Compares two runs of wallslices.py and lists thin places that are in the second and were not in the first.
# Each place is then measured: the metal is probed every 0.1 mm along the two directions of its slice through the middle sample, and the shorter run of metal is the wall there.
# The same line is probed 1.5 mm to each side, in the slice and out of it, to tell a wall from the tip of a corner.
# Run:  python3 model/checks/wallnew.py case_left|case_right <first tag> <second tag> <project folder of the second>
import pathlib, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
from scipy import ndimage as ndi
body, t0, t1, P = sys.argv[1:5]
sgn = 1 if body == 'case_left' else -1
ys = np.arange(-152, 231, 1.0); zs = np.arange(-102, 189, 1.0); xs = np.arange(0.5, 96, 1.0) * sgn
A = np.load(paths.scratch('ws_%s_%s.npy' % (body, t0)), allow_pickle=True).item(); B = np.load(paths.scratch('ws_%s_%s.npy' % (body, t1)), allow_pickle=True).item()
places = []
for key in B:
    kb, eb = B[key]; ka, ea = A[key]
    new = kb & ~ndi.binary_dilation(ka, iterations=3)
    lab, m = ndi.label(new, structure=np.ones((3, 3)))
    for i in range(1, m + 1):
        w = lab == i
        if w.sum() < 4: continue
        ii, jj = np.where(w); k = len(ii) // 2; v = float(key[2:])
        if key[0] == 'x': c = (v, ys[ii[k]], zs[jj[k]]); dirs = ((0, 1, 0), (0, 0, 1)); box = 'y %.0f..%.0f, z %.0f..%.0f' % (ys[ii].min(), ys[ii].max(), zs[jj].min(), zs[jj].max())
        else: c = (xs[ii[k]], ys[jj[k]], v); dirs = ((1, 0, 0), (0, 1, 0)); box = 'x %.0f..%.0f, y %.0f..%.0f' % (xs[ii].min(), xs[ii].max(), ys[jj].min(), ys[jj].max())
        places.append((key, box, c, dirs))
t = np.arange(-10, 10.05, 0.1); pts = []; E = np.eye(3)
def perps(dx): return [e for e in E if abs(float(e @ dx)) < 0.5]
for key, box, c, dirs in places:
    for dx in dirs:                         # per direction of the slice: one line through the middle sample and four lines 1.5 mm to each side, two of them out of the slice
        dx = np.array(dx, float)
        for o in [np.zeros(3)] + [s * 1.5 * e for e in perps(dx) for s in (-1, 1)]: pts.append(np.array(c) + o[None, :] + t[:, None] * dx[None, :])
print('%s: thin places in "%s" that were not in "%s". Each is measured on lines 0.1 mm fine through the middle sample and 1.5 mm to each side of it. A wall reads about the same to both sides. The tip of a corner grows by 1.5 mm or more to one side and shrinks or ends to the other' % (body, t1, t0))
def run(line, mid):
    ins = line < 0
    if not ins[mid]: return None
    lo = mid
    while lo > 0 and ins[lo - 1]: lo -= 1
    hi = mid
    while hi < len(line) - 1 and ins[hi + 1]: hi += 1
    return 99.0 if lo == 0 or hi == len(line) - 1 else (hi - lo + 1) * 0.1
if places:
    f = paths.scratch('wn_%s.txt' % body); np.savetxt(f, np.vstack(pts), fmt='%.2f')
    paths.probe(f, P, '--only', body + '.part')
    d = np.loadtxt(f + '.out', usecols=0).reshape(len(places), 2, 5, len(t)); mid = len(t) // 2; worst = 99; walls = 0
    for (key, box, c, dirs), dd in zip(places, d):
        cen = [run(dd[k][0], mid) for k in (0, 1)]; ks = [k for k in (0, 1) if cen[k] is not None]
        if not ks: print('  %s: %s, at [%.1f, %.0f, %.0f]: the middle sample is not in metal' % (key, box, c[0], c[1], c[2])); continue
        k = min(ks, key=lambda q: cen[q]); centre = cen[k]; tip = None
        for j in (1, 3):
            lo, hi = sorted([run(dd[k][j], mid), run(dd[k][j + 1], mid)], key=lambda q: -1 if q is None else q)
            if hi is not None and hi >= centre + 1.5 and (lo is None or lo <= centre - 1.0): tip = hi
        kind = 'not a wall (over 20 mm)' if centre >= 99 else ('corner tip: %.1f mm at the middle, %s 1.5 mm further in' % (centre, 'over 20 mm' if tip >= 99 else '%.1f mm' % tip) if tip else 'wall %.1f mm' % centre)
        if kind.startswith('wall'): worst = min(worst, centre); walls += 1
        print('  %s: %s, at [%.1f, %.0f, %.0f]: %s' % (key, box, c[0], c[1], c[2], kind))
    print('  new places: %d, of which walls: %d; thinnest new wall %s' % (len(places), walls, ('%.1f mm' % worst) if walls else 'none'))
else: print('  none')
