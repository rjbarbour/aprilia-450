# Depth of metal below the nearest surface on planes of constant x through the uncored case halves, for placing the joint screws.
import sys, subprocess, numpy as np
ys = np.arange(-150, 232, 1.0); zs = np.arange(-102, 190, 1.0)
gy, gz = np.meshgrid(ys, zs, indexing='ij')
res = {}
for body, xs in (('case_left', [2, 8, 14, 20, 26, 32, 38, 44, 50, 56, 62.5, 75]), ('case_right', [-2, -6, -10, -14, -18, -22])):
    pts = np.concatenate([np.c_[np.full(gy.size, x), gy.ravel(), gz.ravel()] for x in xs])
    f = '/home/claude/gen/q/land_%s.txt' % body
    np.savetxt(f, pts, fmt='%.1f')
    subprocess.run(['/home/claude/gen/cad', '/home/claude/t3/project', '--only', body + '.part', '--probe', f], capture_output=True)
    d = np.loadtxt(f + '.out', usecols=0).reshape(len(xs), *gy.shape)
    np.save('/home/claude/gen/q/land_%s.npy' % body, d); print(body, d.shape, (d < 0).mean())
