# Crank oilways: is there metal all round each drilling, and is the hole from each drilling to the crankpin's surface open?
# Probes the crank alone, in its own axes. Run:  python3 model/checks/crankoil.py [margin outside the hole wall, mm]
import pathlib, sys, re, math, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
margin = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
src = open(paths.PROJECT / 'crank.part.txt').read()
par = {k: float(v) for k, v in re.findall(r'param (\w+): \w+ = ([-\d.]+)', src)}
fx, main_d, pin_d, throw, rise, lead = par['feed_x'], par['main_d'], par['pin_d'], par['stroke'] / 2, par['feed_rise'], math.radians(par['pin_lead'])
hole = lambda name: float(re.search(r'\b%s = cut\(.*\], d: ([\d.]+)\)' % name, src).group(1))    # a drilling's diameter, as the crank has it
rows = []; tag = []
def ring(name, a, b, d):
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L
    e1 = np.cross(u, [0, 1, 0]); e1 = e1 / np.linalg.norm(e1) if np.linalg.norm(e1) > 1e-6 else np.array([1., 0, 0]); e2 = np.cross(u, e1)
    for t in np.arange(0.5, L, 1.0):
        rows.append(a + u * t); tag.append((name, 'axis', t))
        for k in range(16):
            an = math.radians(22.5 * k); rows.append(a + u * t + (d / 2 + margin) * (math.cos(an) * e1 + math.sin(an) * e2)); tag.append((name, 'ring', t))
for s, nm in ((-1, 'front rod feed'), (1, 'rear rod feed')):
    ring(nm, [s * fx, 0, -main_d / 2], [s * 10.2, 0, throw + rise], hole('feed_r'))
    ring(nm + ', across the journal', [s * fx, 0, -main_d / 2], [s * fx, 0, main_d / 2], hole('cross_r'))
    ring(nm + ', hole to the pin surface', [s * 10.2, -pin_d / 2 * math.sin(lead), throw + pin_d / 2 * math.cos(lead)], [s * 10.2, 0, throw + rise], hole('pin_oil_r'))
f = paths.scratch('crankoil.txt'); np.savetxt(f, np.array(rows), fmt='%.3f')
paths.probe(f, str(paths.PROJECT), '--only', 'crank.part')
d = np.loadtxt(f + '.out', usecols=0)
print('margin %.1f mm outside each hole wall; journal %.0f, pin %.0f, hole in each journal %.0f mm from the centre plane' % (margin, main_d, pin_d, fx))
for nm in dict.fromkeys(t[0] for t in tag):
    ax = [dd for t, dd in zip(tag, d) if t[0] == nm and t[1] == 'axis']; rg = [(t[2], dd) for t, dd in zip(tag, d) if t[0] == nm and t[1] == 'ring']
    air = sorted(set(t for t, dd in rg if dd > 0))
    runs = []
    for t in air:
        if runs and t - runs[-1][1] < 1.01: runs[-1][1] = t
        else: runs.append([t, t])
    print('%-28s axis points blocked: %d of %d; ring points with no metal: %d of %d, at %s mm along' % (nm, sum(1 for v in ax if v < 0), len(ax), sum(1 for t, dd in rg if dd > 0), len(rg), (', '.join('%.1f to %.1f' % (x, y) for x, y in runs) if air else 'none')))
