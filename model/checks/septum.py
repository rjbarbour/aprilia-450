# The nose of the wall (septum) between the two branches of each port fork in the head: is it sharp or round, and how thick is the wall behind it?
# The nose is found from the branch centre lines in model/generators/ports.json. Three cuts are taken through it with the kernel's probe (head.part only):
#   plan: the plane through both branch centre lines; side: the plane midway between the branches; and plan cuts 5 mm above and below.
# For each plan cut it prints where the nose is, the wall's width at set distances behind the nose, and how deep in metal the middle of the wall is there.
# A round nose of radius r has width 2*sqrt(2rh - h*h) at distance h behind it and its middle is h deep until h = r; a sharp wedge is much thinner and shallower.
# Run after a plain build:  python3 model/checks/septum.py OUT.png [project folder]
import pathlib, sys, json, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out = sys.argv[1]; root = sys.argv[2] if len(sys.argv) > 2 else str(paths.PROJECT)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
import dims
J = json.load(open(paths.GENERATORS / 'ports.json'))
def probe(pts):
    f = paths.scratch('septum.txt'); np.savetxt(f, pts.reshape(-1, 3), fmt='%.3f')
    return np.loadtxt(paths.probe(f, root, '--only', 'head.part'))[:, 0].reshape(pts.shape[:-1])     # stops if the probe fails
g = 0.05; fig, ax = plt.subplots(2, 3, figsize=(15, 9))
for row, key in enumerate(('inlet', 'exhaust')):
    d = J[key]['d']                                   # the branch bore, as model/generators/ports.py drew it
    a, b = np.array(J[key]['a']), np.array(J[key]['b'])
    sep = np.linalg.norm(a - b, axis=1); u0 = int(np.argmin(np.abs(sep - d)))
    N = (a[u0] + b[u0]) / 2; ep = unit(a[u0] - b[u0]); ef = unit(unit(a[u0 + 1] - a[u0 - 1]) + unit(b[u0 + 1] - b[u0 - 1])); ef = unit(ef - ef.dot(ep) * ep); en = np.cross(ef, ep)
    print('%s: branch centres are %.1f mm apart at point %d of 240 along the branches; cuts are centred there, at [%.1f, %.1f, %.1f]; "behind" is toward the valves' % (key, sep[u0], u0, *N))
    f = np.arange(-14, 10 + g / 2, g); p = np.arange(-8, 8 + g / 2, g); F, Pp = np.meshgrid(f, p, indexing='ij')
    for col, (name, off) in enumerate((('plan cut through both centre lines', 0.0), ('plan cut 5 mm above', 5.0), ('plan cut 5 mm below', -5.0))):
        dist = probe(N + F[..., None] * ef + Pp[..., None] * ep + off * en); metal = dist < 0
        rows = np.where(metal.any(axis=1))[0]
        if len(rows) == 0 or len(rows) == len(f): print('  %s: no nose found in this cut' % name); continue
        tip = rows.max(); line = []
        for h in (0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0):
            i = tip - int(round(h / g))
            if i < 0: continue
            line.append('%.2f: %.2f wide, %.2f deep at its middle' % (h, metal[i].sum() * g, -dist[i].min()))
        print('  %s: nose is %.2f mm from the cut centre (+ is toward the fork). Behind the nose by ' % (name, f[tip] + g / 2) + '; '.join(line))
        if col == 0:
            ax[row, 0].imshow(metal.T, origin='lower', extent=[f[0], f[-1], p[0], p[-1]], cmap='Greys', vmin=0, vmax=2); ax[row, 0].set_title('%s: %s' % (key, name), fontsize=10)
        if col == 1:
            ax[row, 1].imshow(metal.T, origin='lower', extent=[f[0], f[-1], p[0], p[-1]], cmap='Greys', vmin=0, vmax=2); ax[row, 1].set_title('%s: %s' % (key, name), fontsize=10)
    n = np.arange(-14, 14 + g / 2, g); F2, Nn = np.meshgrid(f, n, indexing='ij')
    side = probe(N + F2[..., None] * ef + Nn[..., None] * en) < 0
    ax[row, 2].imshow(side.T, origin='lower', extent=[f[0], f[-1], n[0], n[-1]], cmap='Greys', vmin=0, vmax=2); ax[row, 2].set_title('%s: side cut midway between the branches' % key, fontsize=10)
    edge = []
    for h in (0, 2, 4, 6, 8, 10):
        for s in ((1, -1) if h else (1,)):
            j = int(np.argmin(np.abs(n - s * h))); col_ = side[:, j]
            # the wall's edge on this line: the open stretch nearest the cut centre starts where metal ends
            k = np.where(col_[:len(f) * 6 // 10])[0]
            edge.append('%+d: %s' % (s * h, '%.2f' % (f[k.max()] + g / 2) if len(k) and not col_.all() else ('all metal' if col_.all() else 'open')))
    print('  side cut: edge of the wall, mm from the cut centre toward the fork, at heights ' + '; '.join(edge))
for a_ in ax.ravel(): a_.set_aspect('equal'); a_.grid(alpha=0.2); a_.set_xlabel('mm toward the fork')
plt.tight_layout(); plt.savefig(out, dpi=80)
