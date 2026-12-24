# Where a crankcase half is thick: a grid of points inside the metal with the depth below the nearest surface (wall thickness there is at least twice that)
import pathlib, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
body = sys.argv[1]; step = float(sys.argv[2]) if len(sys.argv) > 2 else 2.5; tag = sys.argv[3] if len(sys.argv) > 3 else 'a'
sgn = 1 if body == 'case_left' else -1
xs = np.arange(step/2, 96, step)*sgn; ys = np.arange(-152 + step/2, 230, step); zs = np.arange(-102 + step/2, 188, step)
gx, gy, gz = np.meshgrid(xs, ys, zs, indexing='ij')
f = paths.scratch('thick_%s_%s.txt' % (body, tag))
np.savetxt(f, np.c_[gx.ravel(), gy.ravel(), gz.ravel()], fmt='%.2f')
paths.probe(f, str(paths.PROJECT), '--only', body + '.part')
d = np.loadtxt(f + '.out', usecols=0).reshape(gx.shape); np.save(f + '.npy', d)
inside = d < 0; depth = np.where(inside, -d, 0)
cell = step**3
print('%s: metal %.0f cc (%.2f kg at 2.68 g/cc) by grid; metal deeper than 3 mm (walls over 6 mm): %.0f cc, %.0f%%; deeper than 5 mm (walls over 10 mm): %.0f cc' % (body, inside.sum()*cell/1000, inside.sum()*cell*0.00268/1000, (depth > 3).sum()*cell/1000, 100*(depth > 3).sum()/inside.sum(), (depth > 5).sum()*cell/1000))
ax = np.abs(xs)
for lo, hi in ((0, 35), (35, 60), (60, 96)):
    m = (ax >= lo) & (ax < hi)
    print('  x %d..%d: metal %.0f cc, of which walls over 6 mm %.0f cc' % (lo, hi, inside[m].sum()*cell/1000, (depth[m] > 3).sum()*cell/1000))
# map: greatest depth along x, in 10 mm cells of y (across) and z (down the page)
mx = depth.max(axis=0); n = int(round(10/step))
print('  greatest depth below the surface, mm, seen from the side (y left to right from -150, z top to bottom from 185), 10 mm cells:')
for k in range(mx.shape[1] - n, -1, -n):
    row = ''
    for j in range(0, mx.shape[0] - n + 1, n):
        v = mx[j:j+n, k:k+n].max(); row += ' .' if v == 0 else '%2d' % min(99, round(v))
    print('  ' + row)
