# From points on the axis of each oil drilling, cast rays in all directions. A ray that hits nothing reaches open air: a break-out, or an opening that is meant.
import pathlib, re, sys, math, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
body = sys.argv[1]; names = sys.argv[2].split(',')
root = sys.argv[3] if len(sys.argv) > 3 else str(paths.PROJECT)
new = open('%s/%s.part.txt' % (root, body)).read()
lets = dict(re.findall(r'let (\w+) = ([-\d.]+)\n', new)); lets.update(dict(re.findall(r'param (\w+): length = ([-\d.]+)', new)))
def val(e):
    for k, v in lets.items(): e = re.sub(r'\b%s\b' % k, v, e)
    return eval(e)
segs = {}
for name, a, b, d in re.findall(r'(\w+) = cut\(along: \[\[([^\]]+)\], \[([^\]]+)\]\], d: ([\w.+\- ]+)\)', new):
    try: segs[name] = (np.array([val(t) for t in a.split(',')]), np.array([val(t) for t in b.split(',')]), val(d))
    except Exception: pass
# directions: Fibonacci sphere
N = 600; dirs = []
for i in range(N):
    z = 1 - 2*(i + 0.5)/N; r = math.sqrt(1 - z*z); ph = i*math.pi*(3 - math.sqrt(5)); dirs.append((r*math.cos(ph), r*math.sin(ph), z))
dirs = np.array(dirs)
rows = []; tag = []
for n in names:
    a, b, d = segs[n]; L = np.linalg.norm(b - a); u = (b - a)/L
    for t in np.arange(1.0, L - 0.9, 1.0):
        p = a + u*t
        for dd in dirs: rows.append(np.r_[p, dd]); tag.append((n, t))
f = paths.scratch('leak_%s.txt' % body)
np.savetxt(f, np.array(rows), fmt='%.4f')
paths.probe(f, root, '--only', body + '.part')
out = [l for l in open(f + '.out').read().split('\n') if not l.startswith('#')]
hit = np.array([float('inf') if 'Inf' in l.split()[0] else float(l.split()[0]) for l in out if l.strip()])
rows = np.array(rows)

for n in names:
    m = np.array([t[0] == n for t in tag]); free = m & ~np.isfinite(hit)
    print('%-14s rays %6d, reaching open air %5d' % (n, m.sum(), free.sum()))
    if free.any():
        ts = np.array([t[1] for t in tag])[free]; dv = rows[free][:, 3:]
        for lo in np.arange(0, ts.max() + 5, 5):
            mm = (ts >= lo) & (ts < lo + 5)
            if mm.any(): print('     at %3.0f..%3.0f mm along: %4d rays, mean direction [%.2f, %.2f, %.2f]' % (lo, lo + 5, mm.sum(), *dv[mm].mean(axis=0)))
