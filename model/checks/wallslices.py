# Thin walls in a crankcase half, found on flat slices: the half is sampled on a 1 mm grid in each slice, and metal thinner than a limit across the slice is listed.
# Run:  python3 model/checks/wallslices.py case_left|case_right <project folder> <tag> [limit mm]
# A wall of thickness t shows as a ridge in the distance map whose height is about t / 2; with 1 mm samples the thickness is known to about 1 mm.
import pathlib, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
from scipy import ndimage as ndi
body, P, tag = sys.argv[1], sys.argv[2], sys.argv[3]; lim = float(sys.argv[4]) if len(sys.argv) > 4 else 4.0
sgn = 1 if body == 'case_left' else -1
ys = np.arange(-152, 231, 1.0); zs = np.arange(-102, 189, 1.0); xs = np.arange(0.5, 96, 1.0) * sgn
planes = [('x', v * sgn) for v in (2, 12, 22, 30, 36, 42, 50, 57, 62)] + [('z', v) for v in (-90, -84, -70, -60, -48, -25, 0, 20, 40, 60, 80, 100)]
pts = []; shapes = []
for ax, v in planes:
    if ax == 'x': a, b = np.meshgrid(ys, zs, indexing='ij'); p = np.c_[np.full(a.size, v), a.ravel(), b.ravel()]
    else: a, b = np.meshgrid(xs, ys, indexing='ij'); p = np.c_[a.ravel(), b.ravel(), np.full(a.size, v)]
    pts.append(p); shapes.append(a.shape)
f = paths.scratch('ws_%s_%s.txt' % (body, tag)); np.savetxt(f, np.vstack(pts), fmt='%.2f')
paths.probe(f, P, '--only', body + '.part')
d = np.loadtxt(f + '.out', usecols=0); out = {}; k = 0
for (ax, v), sh in zip(planes, shapes):
    n = sh[0] * sh[1]; metal = (d[k:k+n] < 0).reshape(sh); k += n
    edt = ndi.distance_transform_edt(metal)
    ridge = metal & (edt == ndi.maximum_filter(edt, size=3)) & (edt <= lim / 2)
    # a ridge point counts only where metal ends on both sides within the limit: drop points on a convex tip by asking for a ridge at least 4 samples long
    lab, m = ndi.label(ridge, structure=np.ones((3, 3)))
    keep = np.zeros_like(ridge)
    for i in range(1, m + 1):
        w = lab == i
        if w.sum() >= 4: keep |= w
    out['%s=%g' % (ax, v)] = (keep, edt)
np.save(paths.scratch('ws_%s_%s.npy' % (body, tag)), {k2: (v2[0], v2[1].astype(np.float32)) for k2, v2 in out.items()}, allow_pickle=True)
print('%s, %s: thin places found on %d slices (walls of about %.0f mm or less across the slice)' % (body, tag, len(planes), lim))
for (ax, v) in planes:
    keep, edt = out['%s=%g' % (ax, v)]
    print('  %s = %g: %d samples' % (ax, v, keep.sum()))
