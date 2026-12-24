# Whether oil can leave a cam box other than down the chain tunnel. Answered from a build, for both cylinders:
#   the space inside the cam box is filled from a seed point, and the fill is followed until it is full or reaches the outside.
# Two neighbouring grid points are joined only when the clear distances round them overlap, so the fill cannot jump a wall.
# It finds openings wider than about the grid's pitch, 1 mm. It does not judge a joint: faces that touch count as closed.
# The fill stops at the head's gasket face, because the tunnel goes on to the case from there.
# Run:  python3 model/checks/camboxleak.py [project folder]          needs scipy; ends with an error if there is a way out
import math, pathlib, re, sys, numpy as np
from scipy import sparse
from scipy.sparse import csgraph
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths, dims
root = sys.argv[1] if len(sys.argv) > 1 else str(paths.PROJECT)
B, S = dims.banks(root), dims.stack(root); BASE = S['deck'] + S['barrel'] + S['gasket']
PITCH = 1.0
INSIDE = 'cam|cap_screw|cam_|rocker|roller|decomp|bucket|spring|retainer|collet|shim|throttle|inlet_|injector|fuel|blade|guide_screw|spigot|case_pin'     # parts that close no opening: left out to save time
SEED = (40, 0, 100)                                            # in the cam box, in the head's own axes, clear of every part

def engine(cy, p):
    """The head's own axes, height above its gasket face, to the engine's."""
    x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); h = -1 if cy == 'front' else 1; t = math.radians(B[cy]['lean']) * h; z = z + BASE
    return np.stack([B[cy]['x'] + h * x, h * y * math.cos(t) + z * math.sin(t), -h * y * math.sin(t) + z * math.cos(t)], -1)

axes = [np.arange(a, b, PITCH) for a, b in ((-76, 86), (-103, 64), (0.3, 142))]
grid = np.stack(np.meshgrid(*axes, indexing='ij'), -1); shape = grid.shape[:3]; index = np.arange(np.prod(shape)).reshape(shape)
faults = 0
for cy in B:
    names = re.findall(r'^  use (\w+) =', open('%s/%s_cylinder.asm.txt' % (root, cy)).read(), re.M)
    names = [n for n in names if not re.match(r'(\w_|\w\w_\w_)?(%s)' % INSIDE, n)]
    f = paths.scratch('camboxleak_%s.txt' % cy); np.savetxt(f, engine(cy, grid).reshape(-1, 3), fmt='%.3f')
    d = np.loadtxt(paths.probe(f, root, of=','.join('%s.%s' % (cy, n) for n in names)), usecols=0).reshape(shape)
    rows, cols = [], []
    for k in range(3):
        a, b = [slice(None)] * 3, [slice(None)] * 3; a[k], b[k] = slice(None, -1), slice(1, None); a, b = tuple(a), tuple(b)
        ok = (d[a] > 0) & (d[b] > 0) & (d[a] + d[b] > PITCH); rows.append(index[a][ok]); cols.append(index[b][ok])
    rows, cols = np.concatenate(rows), np.concatenate(cols)
    web = sparse.coo_matrix((np.ones(len(rows), np.int8), (rows, cols)), (index.size, index.size)).tocsr()
    seed = index[tuple(int(np.argmin(abs(a - s))) for a, s in zip(axes, SEED))]
    if d.flat[seed] <= 0: raise SystemExit('the seed point is inside a part: move SEED')
    order, before = csgraph.breadth_first_order(web, seed, directed=False)
    edge = np.zeros(shape, bool); edge[[0, -1]] = edge[:, [0, -1]] = True; edge[:, :, -1] = True          # the bottom of the box is the gasket face
    out = order[edge.flat[order]]
    if not len(out):
        print('%s cam box: closed. The fill took %.0f cm3 and found no way out except the chain tunnel' % (cy, len(order) * PITCH ** 3 / 1000)); continue
    faults += 1; way = [out[0]]
    while way[-1] != seed: way.append(before[way[-1]])
    p = grid.reshape(-1, 3)[way[::-1]]; room = d.flat[way[::-1]]
    narrow = [i for i in range(len(p)) if room[i] == room[max(0, i - 8):i + 9].min() and room[i] < 4]
    print('%s cam box: OPEN. Narrow places on the shortest way out, in the head\'s axes: %s' % (cy, '; '.join('(%.0f, %.0f, %.0f) %.1f mm wide' % (*p[i], 2 * room[i]) for i in narrow[-6:])))
sys.exit(1 if faults else 0)
