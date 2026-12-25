# Run:  python3 model/checks/bores.py case_left|case_right <project folder before> [project folder after]
# For every straight drilling or bore in a case half: is the metal 2.5 mm outside its wall still there after the coring? Compares the cored part with the part before.
import pathlib, re, sys, math, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
body, before = sys.argv[1:3]; after = sys.argv[3] if len(sys.argv) > 3 else str(paths.PROJECT)
new = open('%s/%s.part.txt' % (after, body)).read()
lets = dict(re.findall(r'let (\w+) = ([-\d.]+)\n', new)); lets.update(dict(re.findall(r'param (\w+): length = ([-\d.]+)', new)))
def val(e):
    for k, v in lets.items(): e = re.sub(r'\b%s\b' % k, v, e)
    return eval(e)
segs = []
for name, a, b, d in re.findall(r'(\w+) = cut\(along: \[\[([^\]]+)\], \[([^\]]+)\]\], d: ([\w.+\- ]+)\)', new):
    try: segs.append((name, np.array([val(t) for t in a.split(',')]), np.array([val(t) for t in b.split(',')]), val(d)))
    except Exception as ex: print('skip', name, ex)
rows = []; idx = []
for name, a, b, d in segs:
    L = np.linalg.norm(b - a); u = (b - a)/L
    e1 = np.cross(u, [0, 0, 1]); e1 = e1/np.linalg.norm(e1) if np.linalg.norm(e1) > 1e-6 else np.array([1., 0, 0]); e2 = np.cross(u, e1)
    for t in np.arange(1.5, L - 1.4, 3):
        for k in range(12):
            an = math.radians(30*k); rows.append(a + u*t + (d/2 + 2.5)*(math.cos(an)*e1 + math.sin(an)*e2)); idx.append(name)
f = paths.scratch('bores_%s.txt' % body)
np.savetxt(f, np.array(rows), fmt='%.3f')
res = {}
for tag, root in (('before', before), ('after', after)):
    paths.probe(f, root, '--only', body + '.part')
    res[tag] = np.loadtxt(f + '.out', usecols=0)
idx = np.array(idx); P = np.array(rows)
for name, a, b, d in segs:
    m = idx == name
    if not m.any(): continue
    lost = m & (res['before'] < 0) & (res['after'] > 0)
    print('%-16s d %-5g points %4d  in metal before %4d  after %4d  lost %3d%s' % (name, d, m.sum(), (res['before'][m] < 0).sum(), (res['after'][m] < 0).sum(), lost.sum(), ('  e.g. at [%.0f, %.0f, %.0f]' % tuple(P[lost][0])) if lost.any() else ''))
