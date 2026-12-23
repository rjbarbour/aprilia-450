# Metal behind the bolt-head groove (r 62.5, 14 mm wide, round the crank chamber) in each case half.
# Probes rings 0.5 to 4.5 mm outside the groove's floor, every 2 degrees and every 2 mm across its width, in the old and the new part, and counts the points that are in metal.
# Run:  python3 gen/groovewall.py <old project folder> <new project folder>
import sys, subprocess, numpy as np
old, new = sys.argv[1], sys.argv[2]
for body, x0, x1 in (('case_left', 3, 17), ('case_right', -17, -3)):
    pts = [(x, r * np.cos(a), r * np.sin(a)) for r in (63.0, 64.5, 66.0, 67.0) for a in np.radians(np.arange(0, 360, 2)) for x in np.arange(x0 + 1, x1, 2.0)]
    res = []
    for P in (old, new):
        f = '/home/claude/gen/q/groove_%s.txt' % body; np.savetxt(f, pts, fmt='%.2f')
        subprocess.run(['/home/claude/gen/cad', P, '--only', body + '.part', '--probe', f], capture_output=True)
        res.append(np.loadtxt(f + '.out', usecols=0) < 0)
    lost = int((res[0] & ~res[1]).sum())
    print('%s: %d points probed 0.5 to 4.5 mm behind the groove; in metal before %d, after %d; in metal before and not after: %d' % (body, len(pts), res[0].sum(), res[1].sum(), lost))
