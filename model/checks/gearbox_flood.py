# Is there an open path from the gearbox to the crank chamber, the clutch chest or the outside of the case? The clutch runs in
# engine oil and the gearbox has its own, so the only way out should be the gearbox breather.
# Asks the kernel how far each point of a 2 mm grid is from the nearest body, then spreads from a point below the gear shafts, beside the selector drum
# through every neighbouring point that is clear of all bodies. Openings under about 2 mm across can be missed.
# Run after a plain build:  python3 model/checks/gearbox_flood.py [project folder]     (about a minute)
import pathlib, sys, numpy as np
from collections import deque
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths
root = sys.argv[1] if len(sys.argv) > 1 else paths.PROJECT
STEP, SEED, CLEAR = 2.0, (-5, 176, -50), 0.05
x = np.arange(-85, 67.1, STEP); y = np.arange(48, 231, STEP); z = np.arange(-104, 97, STEP)
shape = (len(x), len(y), len(z))
grid = str(paths.SCRATCH / 'gearbox_flood.txt')
np.savetxt(grid, np.stack(np.meshgrid(x, y, z, indexing='ij'), -1).reshape(-1, 3), fmt='%g')
paths.cad(root, '--probe', grid)
gap = np.loadtxt(grid + '.out', comments='#', usecols=0).reshape(shape)
seed = tuple(int(np.argmin(abs(a - s))) for a, s in zip((x, y, z), SEED))
assert gap[seed] > CLEAR, 'the starting point is inside a body'
at = lambda c: (float(x[c[0]]), float(y[c[1]]), float(z[c[2]]))
places = {'to the clutch chest': lambda p: p[0] < -83.5, 'left of the case': lambda p: p[0] > 61.5, 'to the crank chamber': lambda p: p[1] < 50,
          'above the case': lambda p: p[2] > 95, 'behind the case': lambda p: p[1] > 229, 'below the case': lambda p: p[2] < -103}
came = {seed: None}; queue = deque([seed]); found = {}
while queue:
    c = queue.popleft(); p = at(c)
    for name, inside in places.items():
        if name not in found and inside(p): found[name] = c
    for a in range(3):
        for s in (-1, 1):
            n = list(c); n[a] += s; n = tuple(n)
            if 0 <= n[a] < shape[a] and n not in came and gap[n] > CLEAR: came[n] = c; queue.append(n)
print('%d points reached, %.0f ml' % (len(came), len(came) * STEP ** 3 / 1000))
for name, c in found.items():
    path = []
    while c: path.append(c); c = came[c]
    path.reverse()
    print('OPEN %s, by way of %s' % (name, ', '.join('(%g, %g, %g)' % at(path[i]) for i in range(0, len(path), max(1, len(path) // 8)))))
for name in places:
    if name not in found: print('closed %s' % name)
