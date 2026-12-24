# Port centre lines and forks for the head. Writes the block of head.part.txt between the lines "// Ports:" and "// Valve stems",
# and model/generators/ports.json, which model/checks/portarea.py reads to place its stations. The face bores (in_bore, ex_bore) are not changed here:
# their positions are the measured port faces, which are part of the interface.
# Run:  python3 model/generators/ports.py [project folder]        then a plain build, then  python3 model/checks/portarea.py new
import pathlib, sys, re, json, math, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
root = sys.argv[1] if len(sys.argv) > 1 else str(paths.PROJECT)
path = root + '/head.part.txt'; src = open(path).read()
def par(name): return float(re.search(r'param %s: \w+ = ([\d.]+)' % name, src).group(1))
def let(name): return float(re.search(r'let %s = (-?[\d.]+)' % name, src).group(1))
ang = math.radians(par('valve_angle')); su, cu = math.sin(ang), math.cos(ang)
in_x, in_y, ex_x, ex_y, seat_z = (let(k) for k in ('in_x', 'in_y', 'ex_x', 'ex_y', 'seat_z'))
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def face_origin(name): return eval(re.search(r'frame %s = place\(origin: (\[.*?\])' % name, src).group(1))     # the port faces are defined once, in the head's frames
def bore(name):
    m = re.search(r'%s = cut\(along: \[\[(.*?)\], \[(.*?)\]\], d: (\w+)\)' % name, src); return [np.array(eval('[' + g + ']'), float) for g in m.groups()[:2]]

# Choices made here (all assumed; nothing is flow-tested):
IN_D, EX_D = 25, 21            # branch bores, as before
IN_C, EX_C = 11.0, 9.5             # half the distance between the two branch centres where they end at the fork
IN_L, EX_L = 25.0, 22.0            # length of each fork, from its first outline to the start of the face bore
RINGS = {'in': 7, 'ex': 6}         # circles in each branch
NOSE_R = 1.5                       # radius of the rounded nose on the wall between the two branches, and of the ridges that wall leaves on the roof and floor
# Direction of flow at the first outline of each fork, as (heading from +y toward +x, elevation), degrees.
# Inlet: None, the fork is straight and in line with the face bore. It ends 9 mm further out than it did, to leave more metal under the inlet buckets' bores (#240).
# Exhaust: the valves stand at 16 degrees and the face bore rises at only 8.6 degrees and points 30 degrees to one side, so one
# bend in a 21 mm branch from the valve straight into the bore line would have a centre-line radius under 10 mm, less than the
# branch's own radius. The branches therefore rise a little over the bore line and the fork makes the last 18 degrees of the turn.
# The fork ends on the face bore's line where the bore's floor is 4 mm above the gasket face (#240); it used to end 10.6 mm further in, where the floor
# was 2.4 mm up. Of the directions and lengths tried from there, heading 16, elevation -3 and 22 mm gave bends as gentle as before without
# bringing the roof nearer to the coolant.
IN_DIR, EX_DIR = None, (16.0, -3.0)

def bezier(p0, t0, p3, t3, a, b, n=241):
    p1 = p0 + a * t0; p2 = p3 - b * t3; u = np.linspace(0, 1, n)[:, None]
    return (1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u ** 2 * p2 + u ** 3 * p3
def min_radius(line):
    d1 = np.gradient(line, axis=0); d2 = np.gradient(d1, axis=0)
    k = np.linalg.norm(np.cross(d1, d2), axis=1) / np.linalg.norm(d1, axis=1) ** 3; return 1 / k[2:-2].max()
def gentlest(p0, t0, p3, t3):      # the pair of straight run-outs that gives the largest least bend radius
    best = (0, 0, 0)
    for a in np.arange(2, 20.01, 0.5):
        for b in np.arange(2, 24.01, 0.5):
            r = min_radius(bezier(p0, t0, p3, t3, a, b, 121))
            if r > best[0]: best = (r, a, b)
    return best
def length(line): return np.linalg.norm(np.diff(line, axis=0), axis=1).sum()
def pick(line, n):                 # n points evenly spaced along the line, ends included
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; return np.array([line[np.searchsorted(s, q)] for q in np.linspace(0, s[-1] * 0.999999, n)])
P = lambda v: '[' + ', '.join('%.2f' % x for x in v) + ']'
D = lambda v: '[' + ', '.join('%.4f' % x for x in v) + ']'

out = {}; lines = []; notes = []
def port(key, tag, vx, vy, axis, d, c, L, way, bname, face):
    b0, b1 = bore(bname); n = unit(b1 - b0)
    if way is None: m = n
    else:
        h, e = math.radians(way[0]), math.radians(way[1]); m = np.array([math.sin(h) * math.cos(e), math.cos(h) * math.cos(e), math.sin(e)])
    f0 = b0 - L * unit(m + n)                                    # first outline of the fork: centre
    p = unit(np.cross(m, [0, 0, 1])); p = p if p[0] > 0 else -p  # the two branches lie side by side along p; branch a is on the +x side
    q = unit(np.cross(n, [0, 0, 1])); q = q if q[0] > 0 else -q
    ends = {'a': f0 + c * p, 'b': f0 - c * p}; dense = {}
    for s, k in ((1, 'a'), (-1, 'b')):
        p0 = np.array([s * vx, vy + axis[1] * 1.0, seat_z + axis[2] * 1.0]); e = ends[k]
        # Each branch is a loft through circles that face along its centre line. A tube along a spline was tried first: it would not
        # build round the exhaust bend, and in the inlet its end left a sliver of metal where it met the fork.
        r, a, b = gentlest(p0, axis, e, m); full = bezier(p0, axis, e, m, a, b); names = []; dense[k] = full
        for j, u in enumerate(np.linspace(0, 240, RINGS[tag]).round().astype(int)):
            o = full[u]; t = axis if u == 0 else (m if u == 240 else unit(full[u + 1] - full[u - 1])); x = unit(np.cross(t, [0, 0, 1])); x = x if x[0] > 0 else -x
            lines.append('  frame %s_%s_at%d = place(origin: %s, z: %s, x: %s)' % (tag, k, j, P(o), D(t), D(x)))
            lines.append('  sketch %s_%s_ring%d on %s_%s_at%d { ring = circle(d: %g) }' % (tag, k, j, tag, k, j, d)); names.append('%s_%s_ring%d' % (tag, k, j))
        lines.append('  %s_port_%s = cut(loft: [%s], leave: %s, arrive: %s)' % (tag, k, ', '.join(names), D(axis), D(m)))
        notes.append('%s branch %s: length %.1f mm; least centre-line bend radius %.1f mm (calculated), so the inside of the bend has a radius of about %.1f mm' % (key, k, length(dense[k]), r, r - d / 2))
    # The two branch bores meet in a sharp edge: the nose of the wall between them, which runs on along the roof and the floor as a
    # ridge. The edge is rounded here, before the fork is cut, and the fork's first outline has its two corners rounded to match.
    lines.append('  %s_septum = fillet(edges(%s_port_a, %s_port_b), %g)' % (tag, tag, tag, NOSE_R))
    # Each fork starts 0.8 mm inside the branch ends, because outlines that coincide with the branch ends would not build. Its first
    # outline is 0.15 mm smaller all round in the inlet and 0.15 mm larger in the exhaust, so the small ledge this leaves faces
    # downstream in both ports.
    lap, grow = (0.8, -0.3) if tag == 'in' else (0.8, 0.3)
    lines.append('  frame %s_fork_start = place(origin: %s, z: %s, x: %s)' % (tag, P(f0 - lap * m), D(m), D(p)))
    lines.append('  frame %s_fork_end = place(origin: %s, z: %s, x: %s)' % (tag, P(b0), D(n), D(q)))
    lines.append('  sketch %s_fork_a on %s_fork_start { pair = round(circle(d: %g, center: [%g, 0]) + circle(d: %g, center: [%g, 0]), %g) }' % (tag, tag, d + grow, c, d + grow, -c, NOSE_R))
    lines.append('  sketch %s_fork_b on %s_fork_end { round = circle(d: %s) }' % (tag, tag, 'inlet_d' if tag == 'in' else 'exhaust_d'))
    lines.append('  %s_fork = cut(loft: [%s_fork_a, %s_fork_b], leave: %s, arrive: %s)' % (tag, tag, tag, D(m), D(n)))
    lens = 2 * (d / 2) ** 2 * math.acos(c / (d / 2)) - 2 * c * math.sqrt((d / 2) ** 2 - c ** 2)
    turn = math.degrees(math.acos(min(1, m.dot(n))))
    notes.append('%s fork: %.0f mm long; first outline is two %g mm circles %g mm apart, %.0f mm2 before its two corners are rounded (calculated); last outline is the face bore; it turns %.0f degrees%s' % (key, L, d, 2 * c, 2 * math.pi * (d / 2) ** 2 - lens, turn, '' if turn < 0.5 else ', centre-line radius about %.0f mm' % (L / math.radians(turn))))
    mid = bezier(f0, m, b0, n, L / 3, L / 3, 61)
    # to a millionth of a millimetre, because the digits after that differ from one processor to another; + 0.0 turns -0 into 0
    rounded = lambda points: (np.round(points, 6) + 0.0).tolist()
    out[key] = dict(a=rounded(dense['a']), b=rounded(dense['b']), fork=rounded(mid), bore=rounded([b0, b1]), face=face, d=d)

head = '''  // Ports: each branch leaves its valve along the valve's axis, makes one bend and ends square on a fork; the fork changes from the two branch bores, side by side, to the round face bore. The inlet fork is straight. The exhaust fork turns 18 degrees, because the valves and the measured pipe face leave too little room for the whole turn in the branches
  // why: the branches used to run into one point, which left a waist of 647 mm2 in the inlet and 632 mm2 in the exhaust just before the face bores (measured on the model, gen/portarea.py). They now stay apart until the fork, so the area changes by a few per cent along each port and no wall faces the flow. The face bores are where they were
  // why: the wall between the two branches used to start as a sharp edge. Its nose now has a 1.5 mm radius, and so have the two ridges it leaves along the roof and floor as far as the fork, where the fork's first outline is rounded to match. A rounded nose is meant to split the inlet flow, and join the exhaust flow, with less disturbance than a knife edge (not tested). The radius is assumed
  // rough: the shapes are chosen by eye and area, and nothing here is flow-tested
  // These lines are written by gen/ports.py. Change the choices there, not the numbers here'''
port('inlet', 'in', in_x, in_y, np.array([0, -su, cu]), IN_D, IN_C, IN_L, IN_DIR, 'in_bore', face_origin('inlet_face'))
k = len(lines)
port('exhaust', 'ex', ex_x, ex_y, np.array([0, su, cu]), EX_D, EX_C, EX_L, EX_DIR, 'ex_bore', face_origin('exhaust_face'))
m_in = re.search(r'\n(  in_bore = cut\(.*?\))\n', src).group(1); m_ex = re.search(r'\n(  ex_bore = cut\(.*?\))\n', src).group(1)
block = '\n'.join([head] + lines[:k] + [m_in] + lines[k:] + [m_ex]) + '\n\n'
i0 = src.index('  // Ports:'); i1 = src.index('  // Valve stems')
open(path, 'w').write(src[:i0] + block + src[i1:])
json.dump(out, open(paths.GENERATORS / 'ports.json', 'w'))
print('\n'.join(notes))
