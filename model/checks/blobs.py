# Lists the thick lumps in a crankcase half from the depth grid that thick.py saved: connected regions deeper than a threshold below the surface
import pathlib, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
from scipy import ndimage as ndi
body = sys.argv[1]; tag = sys.argv[2]; thr = float(sys.argv[3]) if len(sys.argv) > 3 else 4.0; step = 2.5
sgn = 1 if body == 'case_left' else -1
xs = np.arange(step/2, 96, step)*sgn; ys = np.arange(-152 + step/2, 230, step); zs = np.arange(-102 + step/2, 188, step)
d = np.load(paths.scratch('thick_%s_%s.txt.npy' % (body, tag))); depth = np.where(d < 0, -d, 0)
lab, n = ndi.label(depth > thr)
rows = []
for i in range(1, n + 1):
    m = lab == i; cnt = m.sum()
    if cnt * step**3 < 1500: continue
    ix, iy, iz = np.where(m); k = np.argmax(depth[m])
    rows.append((cnt * step**3 / 1000, xs[ix].min(), xs[ix].max(), ys[iy].min(), ys[iy].max(), zs[iz].min(), zs[iz].max(), depth[m].max(), xs[ix[k]], ys[iy[k]], zs[iz[k]]))
rows.sort(reverse=True)
print('%s: lumps deeper than %.1f mm below the surface (walls over %.0f mm), 1.5 cc or more. Total in these %.0f cc' % (body, thr, 2*thr, sum(r[0] for r in rows)))
for r in rows:
    print('  %5.1f cc  x %5.0f..%5.0f  y %5.0f..%5.0f  z %5.0f..%5.0f  deepest %4.1f mm at [%.0f, %.0f, %.0f]' % r)
