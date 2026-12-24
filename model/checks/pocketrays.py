# Rays down each inlet valve's stem axis onto the piston: equal distances round a ring mean the pocket floor is square to the stem and centred on it
import pathlib, math, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
import dims                     # every engine figure here is read from the model source
cyl = sys.argv[1]; spin = sys.argv[2]
B = dims.banks()[cyl]; S_ = dims.stack(); V = dims.head(); lean = math.radians(B['lean']); deck = S_['deck']; H = S_['barrel'] + S_['gasket']
if cyl == 'front':
    O = np.array([B['x'], -deck*math.sin(lean), deck*math.cos(lean)]); X = np.array([-1, 0, 0]); Z = np.array([0, -math.sin(lean), math.cos(lean)])
else:
    O = np.array([B['x'], deck*math.sin(lean), deck*math.cos(lean)]); X = np.array([1, 0, 0]); Z = np.array([0, math.sin(lean), math.cos(lean)])
Y = np.cross(Z, X)
va = math.radians(V['valve_angle']); su, cu = math.sin(va), math.cos(va)
def G(p): return O + X*p[0] + Y*p[1] + Z*(p[2] + H)
def D(v): return X*v[0] + Y*v[1] + Z*v[2]
out = []
for name, x, y, sg, rings in (('in_a', V['in_x'], V['in_y'], -1, (0, 6, 12, 17, 19.5)), ('in_b', -V['in_x'], V['in_y'], -1, (0, 6, 12, 17, 19.5)), ('ex_a', V['ex_x'], V['ex_y'], 1, (0, 6, 12, 14.5, 17)), ('ex_b', -V['ex_x'], V['ex_y'], 1, (0, 6, 12, 14.5, 17))):
    C = G([x, y, V['seat_z']]); a = D([0, sg*su, cu]); e1 = D([1, 0, 0]); e2 = np.cross(a, e1)
    f = paths.scratch('rays_%s_%s.txt' % (cyl, name))
    rows = []
    for r in rings:
        for k in range(12 if r else 1):
            t = math.radians(30*k); S = C + r*(math.cos(t)*e1 + math.sin(t)*e2) + 5*a
            rows.append((r, k, S))
    open(f, 'w').write(''.join('%.4f %.4f %.4f %.6f %.6f %.6f\n' % (*S, *(-a)) for r, k, S in rows))
    paths.probe(f, str(paths.PROJECT), '--pose', 'crank_train.spin=' + spin, '--fine', of='crank_train.%s_piston' % cyl)
    d = [float(l.split()[0]) - 5 for l in open(f + '.out') if not l.startswith('#')]
    i = 0
    for r in rings:
        n = 12 if r else 1; seg = d[i:i+n]; i += n
        lo = min(seg); onfloor = sum(1 for v in seg if abs(v - lo) < 0.02)
        print('%s %s spin %s: ring r=%-4s seat to piston along the stem %.3f..%.3f mm; %d of %d points at the least distance' % (cyl, name, spin, r, lo, max(seg), onfloor, n))
