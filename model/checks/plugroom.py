# Room to change the spark plugs with the engine in the frame, and routes for the two ignition leads (issue #304, decision D-76).
# 1. The free height above each plug's tube, straight up the plug's axis.
# 2. Whether a plug, a cap or a socket can come out of the rear tube when it may also tilt and shift. Each millimetre of lift tries
#    random small moves from the poses that were free one millimetre lower. "comes out" is a way that was found; "no way found" is
#    the height at which every try touched something, which is strong evidence but not a proof.
# 3. The heights and directions in which a ratchet's handle is free above the rear tube.
# 4. The shortest routes for the leads from the tubes to the place of the original's coils, on an 8 mm grid, then smoothed.
# Run: python3 model/checks/plugroom.py FOLDER          needs trimesh, python-fcl and scipy, and about 8 minutes
# FOLDER holds the part files of the bike mock-up, https://claude.ai/artifact/Xs11AvuifEYYvqntD454jF, which is not in this repository.
# The mock-up's frame is traced from a scan of an SXV frame. Its shock is a guess. Its oil tank and air box are scaled from a side view.
import base64, heapq, json, pathlib, re, sys, numpy as np, fcl, trimesh
from scipy.interpolate import splev, splprep
from scipy.spatial import cKDTree
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
bike = pathlib.Path(sys.argv[1])
SEATED = 0.5                                                    # mm: a tool starts this far above the head, so that it does not touch it
MOUTH = 101.0                                                   # mm from the plug's seat to the tube's upper end, checked below
COIL = [np.array([side * 60, -306.0, 363.0]) for side in (1, -1)]   # scaled from the side view on p. 63 of Aprilia's technical course

def bodies(folder, *wanted):
    """Each body of a built part or project: its name, its vertices in the project's axes, its triangles and its matrix."""
    file = paths.scratch('plugroom.json'); paths.cad(folder, *wanted, '--built', file); built = json.load(open(file))
    for b in built['bodies']:
        s = built['shapes'][b['shape']]; m = np.array(b['matrix'], float).reshape(4, 4).T
        v = np.frombuffer(base64.b64decode(s['positions']), '<f4').reshape(-1, 3).astype(float)
        yield b['id'].split('#', 1)[1], v @ m[:3, :3].T + m[:3, 3], np.frombuffer(base64.b64decode(s['indices']), '<u4').reshape(-1, 3).astype(np.int64), m
def place(origin, z, x):
    z = np.array(z, float) / np.linalg.norm(z); x = np.array(x, float) - np.dot(x, z) * z; x /= np.linalg.norm(x)
    m = np.eye(4); m[:3, :3] = np.c_[x, np.cross(z, x), z]; m[:3, 3] = origin; return m
move = lambda m, v: v @ m[:3, :3].T + m[:3, 3]
frames = lambda file, name: [place(*(np.array(g.split(','), float) for g in f)) for f in re.findall(
    r'frame %s = place\(origin: \[(.*?)\], z: \[(.*?)\], x: \[(.*?)\]\)' % name, (bike / file).read_text(encoding='utf-8'))]
seat, = frames('main.asm.txt', 'engine_seat')                   # where the mock-up holds the engine, in the bike's axes

engine = {n: (move(seat, v), f, m) for n, v, f, m in bodies(paths.PROJECT)}
around = {}
for name in ('frame_castings', 'frame_tubes', 'shock', 'subframe', 'exhaust_rear', 'exhaust_front', 'oil_tank', 'airbox', 'tank', 'coolant_hot', 'coolant_cold', 'oil_hoses', 'radiator'):
    at = frames('services.asm.txt', '(?:left|right)_seat') if name == 'radiator' else [np.eye(4)]
    for _, v, f, _ in bodies(bike, '--only', name + '.part'):
        for k, m in enumerate(at): around['%s %d' % (name, k + 1) if len(at) > 1 else name] = (move(m, v), f)
SOLID = ('frame_castings', 'frame_tubes', 'shock', 'subframe', 'exhaust_rear', 'exhaust_front')   # the tanks and the air box come off for this work

def shape(v, f): m = fcl.BVHModel(); m.beginModel(len(f), len(v)); m.addSubModel(v, f); m.endModel(); return m
def tool(*rings):
    """Cylinders about the plug's axis, each given as radius, lower end and upper end."""
    solid = trimesh.util.concatenate([trimesh.creation.cylinder(radius=r, height=b - a, sections=24, transform=trimesh.transformations.translation_matrix([0, 0, (a + b) / 2])) for r, a, b in rings])
    return shape(np.array(solid.vertices), np.array(solid.faces))
def turned(x, y):
    a = np.hypot(x, y)
    if a < 1e-9: return np.eye(3)
    k = np.array([[0, 0, y], [0, 0, -x], [-y, x, 0]]) / a; return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k

class Room:
    """What stands near one cylinder's plug, in axes with their origin at the plug's seat and z up the plug."""
    def __init__(self, cylinder):
        back = np.linalg.inv(seat @ engine[cylinder + '.plug'][2]); self.objects = {}
        for n, (v, f) in {**{n: x[:2] for n, x in engine.items() if not n.startswith(tuple(cylinder + '.' + k for k in ('plug_cap', 'plug_lead'))) and n != cylinder + '.plug'}, **{n: around[n] for n in SOLID}}.items():
            v = move(back, v); near = np.clip(0, v.min(0)[:2], v.max(0)[:2])
            if v[:, 2].max() > -5 and np.hypot(*near) < 210: self.objects[n] = fcl.CollisionObject(shape(v, f))
            if n == cylinder + '.plug_tube': assert abs(v[:, 2].max() - MOUTH) < 0.1, v[:, 2].max()
        self.all = fcl.DynamicAABBTreeCollisionManager(); self.all.registerObjects(list(self.objects.values())); self.all.setup()
    def touches(self, geometry, turn=np.eye(3), at=(0, 0, 0)):
        found = fcl.CollisionData(); self.all.collide(fcl.CollisionObject(geometry, fcl.Transform(turn, np.array(at, float))), found, fcl.defaultCollisionCallback); return found.result.is_collision
    def names(self, geometry):
        o = fcl.CollisionObject(geometry); return [n for n, x in self.objects.items() if fcl.collide(o, x, fcl.CollisionRequest(), fcl.CollisionResult())]
    def lift(self, rings, goal, seed, keep=60, tries=400):
        foot = min(r[1] for r in rings); g = tool(*[(r, a - foot, b - foot) for r, a, b in rings]); rng = np.random.default_rng(seed); poses = np.zeros((1, 4))
        assert not self.touches(g, at=(0, 0, foot + SEATED)), 'the tool touches something where it starts'
        for up in np.arange(1, goal + 1.0):
            free = []
            for _ in range(tries):
                q = poses[rng.integers(len(poses))] + rng.normal(size=4) * [.25, .25, .012, .012] * rng.choice([.3, 1, 3])
                if not self.touches(g, turned(q[2], q[3]), (q[0], q[1], foot + SEATED + up)): free.append(q)
                if len(free) == 3 * keep: break
            if not free: return up - 1
            free = np.array(free); pick = set(rng.choice(len(free), min(keep, len(free)), replace=False)) | {int(k) for c in free.T for k in (c.argmin(), c.argmax())}; poses = free[list(pick)]
        return None

print('Lengths in mm. Heights are along the plug\'s axis from the tube\'s mouth, %.0f above the plug\'s seat.' % MOUTH)
rooms = {c: Room(c) for c in ('front', 'rear')}
print('1. Straight room above the tube, with the oil tank, the fuel tank and the air box off')
for c, room in rooms.items():
    for r in (8.1, 9.3, 9.5, 15.25):
        for up in np.arange(4, 200.0):
            hit = room.names(tool((r, MOUTH + up, MOUTH + up + 1)))
            if hit: break
        print('   %-5s radius %5.2f: %3.0f%s' % (c, r, up, ', then ' + ', '.join(hit) if hit else ' or more'))
rear = rooms['rear']; PLUG = [(4, -22, 0), (8.08, 0, 12), (5, 12, 44)]
print('2. Out of the rear tube, with tilting')
for name, rings in (('Plug cap, 18.6 across, 71 long, with its lead', [(9.3, 15, 86), (3.5, 86, 100)]), ('Plug alone', PLUG),
                    ('Socket, 19 across, 70 long', [(9.5, 0, 70)]), ('Socket, 19.25 across, 70 long', [(9.625, 0, 70)]), ('The 19 x 70 socket with the plug in it', [(4, -22, 0), (9.5, 0, 70)]),
                    ('Extension bar, 18 across, 50 long, standing 10.5 deep in the socket', [(9, 59.5, 109.5)]), ('Socket with a joint, 19 across, 88 long, held straight', [(9.5, 0, 88)])):
    goal = MOUTH + 3 - min(r[1] for r in rings); ends = []
    for seed in range(4):
        ends.append(rear.lift(rings, goal, seed))
        if ends[-1] is None: break
    print('   %-70s %s' % (name, 'comes out' if ends[-1] is None else 'no way found past %.0f of %.0f' % (max(ends), goal)), flush=True)
both = rear.lift([(4, -22, 0), (9.5, 0, 70), (9, 59.5, 109.5)], 45, 0)
print('   The bar, the socket and the plug together rise %s' % ('45, which brings the socket\'s top %.0f above the mouth' % (70 + SEATED + 45 - MOUTH) if both is None else both))
print('3. A ratchet\'s handle, 16 across and 185 long, square to the plug. 270 degrees points to the inlet side, 0 to the left of the bike')
def handle(degrees, up):
    c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
    return rear.touches(fcl.Cylinder(8, 185), np.array([[-s, 0, c], [c, 0, s], [0, 1, 0]]), (92.5 * c, 92.5 * s, MOUTH + up))
for up in range(12, 40, 3):
    free = [a for a in range(0, 360, 5) if not handle(a, up)]
    print('   %2d above the mouth: %s' % (up, '%d to %d degrees' % (free[0], free[-1]) if free else 'not free'))

print('4. Leads, 7 across, to coils at y %.0f, z %.0f and 60 to each side of the middle, in the bike\'s axes' % tuple(COIL[0][1:]))
cold, hot, label = [], [], []
for n, (v, f) in {**{n: x[:2] for n, x in engine.items() if not n.endswith('.plug_lead')}, **around}.items():
    if v[:, 2].max() < 80: continue
    solid = trimesh.Trimesh(v, f, process=False); points = trimesh.sample.sample_surface(solid, int(np.clip(solid.area / 2.5, 200, 200000)), seed=1)[0]
    if n.startswith('exhaust_'): hot.append(points)
    else: cold.append(points); label += [n] * len(points)
cold, hot, GRID = cKDTree(np.vstack(cold)), cKDTree(np.vstack(hot)), 8.0
lead = np.array([re.findall(r'-?[\d.]+', p) for p in re.findall(r'\[(-?[\d.]+, -?[\d.]+, -?[\d.]+)\]', re.search(r'lead = tube\(along: (.*?)\], d', (paths.PROJECT / 'plug_lead.part.txt').read_text(encoding='utf-8')).group(1) + ']')], float)
def route(start, end, gap=4.0, heat=30.0):
    low, high = np.array([-150, -380, 90.]), np.array([150, 300, 560.]); n = ((high - low) / GRID).astype(int) + 1
    cells = low + GRID * np.stack(np.meshgrid(*map(np.arange, n), indexing='ij'), -1).reshape(-1, 3)
    c, h = cold.query(cells)[0] - 3.5, hot.query(cells)[0] - 3.5; free = (c > gap) & (h > heat)
    for p in (start, end): free |= np.linalg.norm(cells - p, axis=1) < 22
    price = (1 + 3 * np.clip((gap + 8 - c) / 8, 0, 1)).reshape(n); free = free.reshape(n); a, b = (tuple(np.round((p - low) / GRID).astype(int)) for p in (start, end))
    steps = [s for s in np.ndindex(3, 3, 3) if s != (1, 1, 1)]; cost, came, queue = {a: 0.0}, {}, [(0.0, a)]
    while queue:
        _, at = heapq.heappop(queue)
        if at == b: break
        for s in steps:
            to = tuple(i + j - 1 for i, j in zip(at, s))
            if min(to) < 0 or any(i >= k for i, k in zip(to, n)) or not free[to]: continue
            new = cost[at] + np.linalg.norm(np.array(s) - 1) * price[to]
            if new < cost.get(to, 1e9): cost[to] = new; came[to] = at; heapq.heappush(queue, (new + np.linalg.norm(np.subtract(b, to)), to))
    if b not in came: return None
    way = [b]
    while way[-1] != a: way.append(came[way[-1]])
    return low + GRID * np.array(way[::-1])
for c in rooms:
    p = move(seat @ engine[c + '.plug'][2], lead); out = (p[2] - p[1]) / np.linalg.norm(p[2] - p[1]); start = p[1] + 30 * out
    for end in COIL:
        way = route(start, end); side = 'left' if end[0] > 0 else 'right'
        if way is None: print('   %-5s to the %s coil: no route' % (c, side)); continue
        way = np.vstack([start, way[2:-2], end]); curve = splprep(way.T, s=9 * len(way), k=3)[0]; u = np.linspace(0, 1, 600); line, d1, d2 = (np.array(splev(u, curve, der=k)).T for k in (0, 1, 2))
        radius = np.linalg.norm(d1, axis=1) ** 3 / np.linalg.norm(np.cross(d1, d2), axis=1); d, k = cold.query(line[40:-40]); whole = np.linalg.norm(p[1] - p[0]) + 30 + np.linalg.norm(np.diff(line, axis=0), axis=1).sum()
        print('   %-5s to the %-5s coil: %3.0f long from inside the cap; least bend radius %.0f after the turn over the tube; %.0f from %s; %.0f from an exhaust pipe' % (c, side, whole, radius.min(), d.min() - 3.5, label[k[d.argmin()]], hot.query(line)[0].min() - 3.5))
