# Sharp edges in the exhaust ports of the head, on the model: where each branch meets its valve seat, and where the branches meet the fork.
# 1. At the top of the seat ring, in planes through the valve's axis: how far the head stands in over the ring's bore or leaves the
#    ring's top bare, and the angle of the head's edge there. 180 degrees would be a smooth wall and 90 a square corner.
# 2. At the fork: the step between the wall of a branch and the wall of the fork, on lines beside the port's centreline.
# 3. The least metal from each of those places to any surface outside the port.
# Run: python3 model/checks/portedges.py [project folder]          needs trimesh, rtree and scipy
import base64, json, math, pathlib, re, sys, numpy as np, trimesh
from scipy.spatial import cKDTree
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
root = sys.argv[1] if len(sys.argv) > 1 else str(paths.PROJECT)
RING_BORE, RING_OD, RING_TOP = 10.5, 13.5, 6.0                  # radii and upper end of the exhaust seat ring, checked against the parts below
text = (pathlib.Path(root) / 'head.part.txt').read_text(encoding='utf-8')
let = lambda name: float(re.search(r'(?:let|param) %s(?:: \w+)? = (-?[\d.]+)' % name, text).group(1))
assert let('ex_seat_d') == 2 * RING_OD and let('seat_top') == RING_TOP
LINES = json.load(open(paths.GENERATORS / 'ports.json'))['exhaust']; assert LINES['d'] == 2 * RING_BORE
lean = math.radians(let('valve_angle')); su, cu = math.sin(lean), math.cos(lean)

file = paths.scratch('portedges.json')
paths.cad(root, '--only', 'head.part', '--body', 'front.head', '--fine', '--built', file)
shape = next(iter(json.load(open(file))['shapes'].values()))
points = np.frombuffer(base64.b64decode(shape['positions']), '<f4').reshape(-1, 3).astype(float)
head = trimesh.Trimesh(points, np.frombuffer(base64.b64decode(shape['indices']), '<u4').reshape(-1, 3))

def first(start, way):
    """Distance from each start along its way to the head's surface."""
    start, way = np.atleast_2d(start), np.atleast_2d(way); found = np.full(len(start), np.inf)
    at, ray, _ = head.ray.intersects_location(start, way, multiple_hits=False); found[ray] = np.linalg.norm(at - start[ray], axis=1); return found

foot = {k: np.array([side * let('ex_x'), let('ex_y'), let('seat_z')]) for side, k in ((1, 'a'), (-1, 'b'))}
axis, out, across = np.array([0, su, cu]), np.array([0, cu, -su]), np.array([1.0, 0, 0])

# The head's surface that is not a wall of an exhaust branch, of the fork, of a seat's pocket or of the hole for a stem or guide
middle = head.triangles_center; inside = np.zeros(len(middle), bool)
for k in 'ab':
    v = middle - foot[k]; h = v @ axis; r = np.linalg.norm(v - h[:, None] * axis, axis=1)
    inside |= (r < RING_OD + 0.05) & (h > -8) & (h < 60)
for k, reach in (('a', RING_BORE + 1), ('b', RING_BORE + 1), ('fork', 22)):
    inside |= cKDTree(np.array(LINES[k])).query(middle)[0] < reach
rest = trimesh.Trimesh(head.vertices, head.faces[~inside], process=False)
wall = lambda p: trimesh.proximity.closest_point(rest, np.atleast_2d(p))[1]

AROUND = np.arange(0, 360, 15)
print("1. The head's edge at the top of the seat ring. 0 degrees is toward the exhaust flange and 90 is toward +x.")
print('   The angle is that of the metal at the edge: a square corner has 90. The last column is the least metal from the edge to')
print('   any surface outside the port, for the coolant, the gasket face, the chamber or the outside.')
for k in 'ab':
    ways = np.array([math.cos(math.radians(t)) * out + math.sin(math.radians(t)) * across for t in AROUND])
    reach = lambda h: first(np.repeat([foot[k] + h * axis], len(ways), 0), ways)
    low, high = reach(RING_TOP + 0.05), reach(RING_TOP + 0.55); edges = foot[k] + (RING_TOP + 0.05) * axis + low[:, None] * ways
    print('   Branch %s\n   degrees  radius  against the ring\'s bore, 10.5 mm    angle  least metal' % k)
    for t, a, b, w in zip(AROUND, low, high, wall(edges)):
        where = 'stands in by %.2f mm' % (RING_BORE - a) if a < RING_BORE else '%.2f mm of the ring is bare' % (min(a, RING_OD) - RING_BORE)
        angle = '%4.0f' % (90 + math.degrees(math.atan2(a - b, 0.5))) if a < RING_OD else 'none'
        print('   %5d    %5.2f   %-34s %5s  %6.1f mm' % (t, a, where, angle, w))

print('2. The step where a branch meets the fork, 0.1 mm before and after the start of the fork. Positive: the fork is wider.')
start, way = (np.array(re.search(r'frame ex_fork_start = place\(origin: \[(.*?)\], z: \[(.*?)\]', text).group(n).split(','), float) for n in (1, 2))
way /= np.linalg.norm(way); level = np.cross(way, [0, 0, 1]); level /= np.linalg.norm(level); up = np.cross(level, way)
for k in 'ab':
    line = np.array(LINES[k]); mid = start + ((line[-1] - start) @ level) * level + ((line[-1] - start) @ up) * up; got = []
    for t in range(0, 360, 5):
        w = math.cos(math.radians(t)) * level + math.sin(math.radians(t)) * up
        before, after = first(mid - 0.1 * way, w)[0], first(mid + 0.1 * way, w)[0]
        if before < 11.5 and after < 11.5: got.append((after - before, t, wall(mid + after * w + 0 * way)[0]))
    got.sort(); print('   Branch %s: from %.2f to %.2f mm; least metal beside it %.1f mm' % (k, got[0][0], got[-1][0], min(g[2] for g in got)))
