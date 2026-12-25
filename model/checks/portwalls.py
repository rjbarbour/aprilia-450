# Least metal in the head between the gas in the ports and each space beside them: the coolant, the gasket face and the cam box.
# The head is probed on a grid with its valve guides, seats, valves and spark plug in place. The free cells are sorted into separate spaces,
# a cloud of points on the surface of each space is taken from the probed distances, and the two nearest points of two clouds give the wall.
# Error: about 0.05 mm, judged from walls whose thickness is known.
# Run:  python3 model/checks/portwalls.py [project folder]          needs scipy
import json, math, pathlib, sys, numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths, dims
root = sys.argv[1] if len(sys.argv) > 1 else str(paths.PROJECT)
CY = 'front'                                                   # both heads are one casting
B, S = dims.banks(root)[CY], dims.stack(root); BASE = S['deck'] + S['barrel'] + S['gasket']; H = 0.5; TOUCH = 0.12
LINES = json.load(open(paths.GENERATORS / 'ports.json'))

def engine(p):
    """The head's own axes, height above its gasket face, to the engine's."""
    x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); t = -math.radians(B['lean']); z = z + BASE
    return np.stack([B['x'] - x, -y * math.cos(t) + z * math.sin(t), y * math.sin(t) + z * math.cos(t)], -1)

bodies = ','.join('%s.%s' % (CY, n) for n in ['head', 'plug'] + ['%s_%s_%s' % (p, k, n) for p in ('in', 'ex') for k in 'ab' for n in ('guide', 'seat', 'valve')])
for port, box in (('exhaust', ((-34, 34), (4, 60), (0.2, 50))), ('inlet', ((-34, 34), (-66, 2), (0.2, 62)))):
    axes = [np.arange(a, b, H) for a, b in box]; grid = np.stack(np.meshgrid(*axes, indexing='ij'), -1)
    f = paths.scratch('portwalls_%s.txt' % port); np.savetxt(f, engine(grid).reshape(-1, 3), fmt='%.4f')
    d = np.loadtxt(paths.probe(f, root, of=bodies), usecols=0).reshape(grid.shape[:3])
    space, count = ndimage.label(d > TOUCH); slope = np.stack(np.gradient(d, H), -1)
    cell = lambda p: tuple(int(np.argmin(abs(a - v))) for a, v in zip(axes, p))
    gas = {int(space[cell(p)]) for k in ('a', 'b', 'fork') for p in LINES[port][k][5:-5:10]} - {0}
    cloud = {}
    for n in range(1, count + 1):
        near = (space == n) & (d < 0.8) & (np.linalg.norm(slope, axis=-1) > 0.5)
        if near.sum() < 40: continue
        g = slope[near]; g /= np.linalg.norm(g, axis=1)[:, None]; cloud[n] = grid[near] - g * d[near][:, None]
    mine = np.concatenate([cloud[n] for n in gas]); mine = mine[abs(mine[:, 1]) > 25] if port == 'exhaust' else mine[mine[:, 1] < -22]          # the ports, without the chamber and the valve seats
    mine = mine[cKDTree(np.concatenate([LINES[port][k] for k in ('a', 'b', 'fork', 'bore')])).query(mine)[0] < 19]; floor = mine[(abs(mine[:, 1]) < 56) & (abs(mine[:, 1]) > 38)]; q = floor[floor[:, 2].argmin()]
    print('%s port: its floor is %.2f mm above the gasket face at the lowest, at (%.0f, %.0f)' % (port, q[2], *q[:2]))
    tree = cKDTree(mine)
    for n, other in cloud.items():
        if n in gas: continue
        far, i = tree.query(other); low, high = other.min(0), other.max(0); told = 0
        if far.min() < 8: print('  the space from (%.0f, %.0f, %.0f) to (%.0f, %.0f, %.0f):' % (*low, *high))
        while far.min() < 8 and told < 3:
            j = far.argmin(); print('    %.2f mm at (%.1f, %.1f, %.1f)' % (far[j], *other[j])); told += 1
            far[np.linalg.norm(other - other[j], axis=1) < 12] = 99
