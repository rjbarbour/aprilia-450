# Clearance volume of one cylinder at firing top dead centre, by flood fill of the gas space on a grid of signed distances from the kernel
import math, sys, subprocess, numpy as np
from collections import deque
cyl = sys.argv[1]; spin = sys.argv[2]; step = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
sys.path.insert(0, '/home/claude/gen'); import dims                     # cylinder, head and valve figures are read from the model source
B = dims.banks()[cyl]; H = dims.head(); S = dims.stack(); V = dims.valve_heads(); lean = math.radians(B['lean']); ox = B['x']
if cyl == 'front': X = np.array([-1., 0, 0]); Z = np.array([0, -math.sin(lean), math.cos(lean)])
else: X = np.array([1., 0, 0]); Z = np.array([0, math.sin(lean), math.cos(lean)])
Y = np.cross(Z, X); O = np.array([ox, 0, 0])
xs = np.arange(-40, 40 + 1e-9, step); zs = np.arange(147, 182 + 1e-9, step)
gx, gy, gz = np.meshgrid(xs, xs, zs, indexing='ij')
pts = O + gx[..., None]*X + gy[..., None]*Y + gz[..., None]*Z
f = '/home/claude/gen/q/chamber_%s.txt' % cyl
np.savetxt(f, pts.reshape(-1, 3), fmt='%.3f')
bodies = ','.join([cyl + '.' + b for b in ('head', 'barrel', 'gasket', 'in_a_valve', 'in_b_valve', 'ex_a_valve', 'ex_b_valve', 'plug')] + ['crank_train.%s_piston' % cyl, 'crank_train.%s_ring_top' % cyl])
import os
SAVE = f + '.npy'
if len(sys.argv) > 4 and os.path.exists(SAVE): d = np.load(SAVE)
else:
    import time; t0 = time.time()
    run = subprocess.run(['/home/claude/gen/cad', '/home/claude/cad-54f0/project', '--pose', 'crank_train.spin=' + spin, '--probe', bodies + ':' + f], capture_output=True, text=True)
    # a probe that fails leaves the last run's distances in place, so stop unless this run wrote them
    if not os.path.exists(f + '.out') or os.path.getmtime(f + '.out') < t0: sys.exit('the probe wrote no distances (exit %s): %s' % (run.returncode, (run.stderr or run.stdout)[-600:]))
    d = np.loadtxt(f + '.out', usecols=0).reshape(gx.shape); np.save(SAVE, d)
free = d > 0
# The valves do not seal on their seats in the model (0.35 mm drawn clearance), so close each port behind its valve head: no gas counts above the closed valve face inside the valve's own cylinder
va = math.radians(H['valve_angle']); su, cu = math.sin(va), math.cos(va)
hx, hy, hz = gx, gy, gz - (S['deck'] + S['barrel'] + S['gasket'])
ri, re_ = V['inlet'] / 2, V['exhaust'] / 2
for x0, y0, ay, R in ((H['in_x'], H['in_y'], -su, ri), (-H['in_x'], H['in_y'], -su, ri), (H['ex_x'], H['ex_y'], su, re_), (-H['ex_x'], H['ex_y'], su, re_)):
    px, py, pz = hx - x0, hy - y0, hz - H['seat_z']
    sax = py*ay + pz*cu
    rad = np.sqrt(px**2 + (py - sax*ay)**2 + (pz - sax*cu)**2)
    free &= ~((sax > 0.3) & (rad < R + 1.5))
seen = np.zeros(free.shape, bool)
i0 = (len(xs)//2, len(xs)//2, int((157.0 - 147)/step))
while not free[i0]: i0 = (i0[0], i0[1], i0[2] + 1)
q = deque([i0]); seen[i0] = True
while q:
    i, j, k = q.popleft()
    for di, dj, dk in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
        a, b, c = i+di, j+dj, k+dk
        if 0 <= a < free.shape[0] and 0 <= b < free.shape[1] and 0 <= c < free.shape[2] and free[a, b, c] and not seen[a, b, c]:
            seen[a, b, c] = True; q.append((a, b, c))
# sub-cell weight from the signed distance: cells within half a step of a wall count in part
frac = np.clip(0.5 + d/step, 0, 1)
near = np.zeros_like(seen)
for ax in range(3):
    for s in (1, -1): near |= np.roll(seen, s, axis=ax)
region = seen | (near & ~free)
vol = (frac*region).sum()*step**3
print('%s cylinder, spin %s, grid %.2f mm: gas space %.2f cc' % (cyl, spin, step, vol/1000))
zprof = (seen.sum(axis=(0, 1))*step**2)
print('filled area by height (mm2):', ' '.join('%d:%d' % (z, a) for z, a in zip(zs[::4], zprof[::4])))
print('touches box side:', seen[0].any() or seen[-1].any() or seen[:, 0].any() or seen[:, -1].any(), 'top:', seen[:, :, -1].any(), 'bottom:', seen[:, :, 0].any())
