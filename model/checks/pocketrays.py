# Rays down each inlet valve's stem axis onto the piston: equal distances round a ring mean the pocket floor is square to the stem and centred on it
import math, sys, subprocess, numpy as np
cyl = sys.argv[1]; spin = sys.argv[2]
af = math.radians(49.9); ar = math.radians(27.1); deck = 116; H = 41 + 0.75
if cyl == 'front':
    O = np.array([-10.2, -deck*math.sin(af), deck*math.cos(af)]); X = np.array([-1, 0, 0]); Z = np.array([0, -math.sin(af), math.cos(af)])
else:
    O = np.array([10.2, deck*math.sin(ar), deck*math.cos(ar)]); X = np.array([1, 0, 0]); Z = np.array([0, math.sin(ar), math.cos(ar)])
Y = np.cross(Z, X)
va = math.radians(16); su, cu = math.sin(va), math.cos(va)
def G(p): return O + X*p[0] + Y*p[1] + Z*(p[2] + H)
def D(v): return X*v[0] + Y*v[1] + Z*v[2]
out = []
for name, x, y, sg, rings in (('in_a', 16.5, -15.5, -1, (0, 6, 12, 17, 19.5)), ('in_b', -16.5, -15.5, -1, (0, 6, 12, 17, 19.5)), ('ex_a', 14.5, 15.5, 1, (0, 6, 12, 14.5, 17)), ('ex_b', -14.5, 15.5, 1, (0, 6, 12, 14.5, 17))):
    C = G([x, y, 5.4]); a = D([0, sg*su, cu]); e1 = D([1, 0, 0]); e2 = np.cross(a, e1)
    f = '/home/claude/gen/q/rays_%s_%s.txt' % (cyl, name)
    rows = []
    for r in rings:
        for k in range(12 if r else 1):
            t = math.radians(30*k); S = C + r*(math.cos(t)*e1 + math.sin(t)*e2) + 5*a
            rows.append((r, k, S))
    open(f, 'w').write(''.join('%.4f %.4f %.4f %.6f %.6f %.6f\n' % (*S, *(-a)) for r, k, S in rows))
    subprocess.run(['/home/claude/gen/cad', '/home/claude/cad-54f0/project', '--pose', 'crank_train.spin=' + spin, '--fine', '--probe', 'crank_train.%s_piston:%s' % (cyl, f)], capture_output=True)
    d = [float(l.split()[0]) - 5 for l in open(f + '.out') if not l.startswith('#')]
    i = 0
    for r in rings:
        n = 12 if r else 1; seg = d[i:i+n]; i += n
        lo = min(seg); onfloor = sum(1 for v in seg if abs(v - lo) < 0.02)
        print('%s %s spin %s: ring r=%-4s seat to piston along the stem %.3f..%.3f mm; %d of %d points at the least distance' % (cyl, name, spin, r, lo, max(seg), onfloor, n))
