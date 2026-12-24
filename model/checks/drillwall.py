# For each straight drilling in a case half: sample rings just outside its wall and report where there is no metal (a break-out, or a junction with another void).
import pathlib, re, sys, math, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
body = sys.argv[1]; margin = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
root = sys.argv[3] if len(sys.argv) > 3 else str(paths.PROJECT)
new = open('%s/%s.part.txt' % (root, body)).read()
lets = dict(re.findall(r'let (\w+) = ([-\d.]+)\n', new)); lets.update(dict(re.findall(r'param (\w+): length = ([-\d.]+)', new)))
def val(e):
    for k, v in lets.items(): e = re.sub(r'\b%s\b' % k, v, e)
    return eval(e)
segs = []
for name, a, b, d in re.findall(r'(\w+) = cut\(along: \[\[([^\]]+)\], \[([^\]]+)\]\], d: ([\w.+\- ]+)\)', new):
    try: segs.append((name, np.array([val(t) for t in a.split(',')]), np.array([val(t) for t in b.split(',')]), val(d)))
    except Exception as ex: print('skip', name, ex)
rows = []; idx = []; ts = []
for name, a, b, d in segs:
    L = np.linalg.norm(b - a); u = (b - a)/L
    e1 = np.cross(u, [0, 0, 1]); e1 = e1/np.linalg.norm(e1) if np.linalg.norm(e1) > 1e-6 else np.array([1., 0, 0]); e2 = np.cross(u, e1)
    for t in np.arange(0.5, L, 1.0):
        for k in range(16):
            an = math.radians(22.5*k); rows.append(a + u*t + (d/2 + margin)*(math.cos(an)*e1 + math.sin(an)*e2)); idx.append(name); ts.append(t)
f = paths.scratch('dw_%s.txt' % body)
np.savetxt(f, np.array(rows), fmt='%.3f')
paths.probe(f, root, '--only', body + '.part')
dist = np.loadtxt(f + '.out', usecols=0); idx = np.array(idx); ts = np.array(ts); P = np.array(rows)
for name, a, b, d in segs:
    m = idx == name; out = m & (dist > 0)
    print('%-16s d %-5g L %5.1f  ring points in air %4d of %4d' % (name, d, np.linalg.norm(b-a), out.sum(), m.sum()))
    if out.any():
        tt = np.unique(ts[out]); runs = []; s = tt[0]; p = tt[0]
        for t in tt[1:]:
            if t - p > 1.01: runs.append((s, p)); s = t
            p = t
        runs.append((s, p))
        for s, e in runs:
            mm = out & (ts >= s) & (ts <= e); c = P[mm].mean(axis=0)
            print('      air from %.1f to %.1f along it, %d points, about [%.0f, %.0f, %.0f]' % (s, e, mm.sum(), *c))
