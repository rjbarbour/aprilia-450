# Metal behind the bolt-head groove (r 62.5 mm, and 64.1 mm away from the gearbox since issue #259; 14 mm wide, round the crank chamber) in each case half.
# Probes rings 0.5 to 3.0 mm outside the deeper floor, every 2 degrees and every 2 mm across its width, in the old and the new part, and counts the points that are in metal.
# Run:  python3 model/checks/groovewall.py <old project folder> <new project folder>
import pathlib, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
old, new = sys.argv[1], sys.argv[2]
for body, x0, x1 in (('case_left', 3, 17), ('case_right', -17, -3)):
    pts = [(x, r * np.cos(a), r * np.sin(a)) for r in (64.6, 65.6, 66.6, 67.1) for a in np.radians(np.arange(0, 360, 2)) for x in np.arange(x0 + 1, x1, 2.0)]
    res = []
    for P in (old, new):
        f = paths.scratch('groove_%s.txt' % body); np.savetxt(f, pts, fmt='%.2f')
        paths.probe(f, P, '--only', body + '.part')
        res.append(np.loadtxt(f + '.out', usecols=0) < 0)
    lost = int((res[0] & ~res[1]).sum())
    print('%s: %d points probed 0.5 to 3.0 mm behind the groove; in metal before %d, after %d; in metal before and not after: %d' % (body, len(pts), res[0].sum(), res[1].sum(), lost))
