# Joint screws: is there metal all round each hole, in both case halves? Rings are probed outside the hole wall along its length.
import sys, subprocess, math, numpy as np
sys.argv = sys.argv[:1] + sys.argv[1:]
root = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/cad-54f0/project'
import importlib.util, io, contextlib
src = open('/home/claude/gen/cases.py').read().split("COMMON='''")[0]
ns = {}; exec(src.replace("P = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/cad-54f0/project/'", "P = ''"), ns)
S = ns['SCREWS']
def probe(body, pts):
    f = '/home/claude/gen/q/sw_%s.txt' % body; np.savetxt(f, np.array(pts), fmt='%.3f')
    subprocess.run(['/home/claude/gen/cad', root, '--only', body + '.part', '--probe', f], capture_output=True)
    return np.loadtxt(f + '.out', usecols=0)
for wall in (2.0, 3.0):
    print('wall %.1f mm' % wall)
    for body, sign in (('case_left', 1), ('case_right', -1)):
        pts = []; tag = []
        for i, (y, z, d, seat) in enumerate(S, 1):
            r = (d + 0.6)/2 if sign > 0 else (d - 1)/2
            xs = np.arange(1.0, seat - 1.4, 1.0) if sign > 0 else -np.arange(1.0, (19 if d == 7 else 17) - 0.5, 1.0)
            for x in xs:
                for k in range(16):
                    a = math.radians(22.5*k); pts.append((x, y + (r + wall)*math.cos(a), z + (r + wall)*math.sin(a))); tag.append((i, x))
                pts.append((x, y, z)); tag.append((-i, x))
        d_ = probe(body, pts); tag = np.array(tag)
        for i, (y, z, d, seat) in enumerate(S, 1):
            ring = tag[:, 0] == i; ax = tag[:, 0] == -i
            air = ring & (d_ > 0); blocked = ax & (d_ < 0)
            msg = ''
            if air.any(): msg += ' ring in air at x %s (%d points)' % (sorted(set(np.round(tag[air][:, 1])))[:8], air.sum())
            if blocked.any(): msg += ' AXIS IN METAL at x %s' % sorted(set(np.round(tag[blocked][:, 1])))[:6]
            if msg: print('  %s screw %2d (%g, %g) M%d:%s' % (body, i, y, z, d, msg))
print('done')
