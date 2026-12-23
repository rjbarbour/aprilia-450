# Metal between the bottom of each inlet bucket bore and the inlet port below it. Rays leave points round the lower half of the
# bore's bottom edge, and across its bottom face, in many downward directions; the shortest is the wall.
# Run after a plain build: python3 model/checks/bucketfloor.py [project folder]
import pathlib, sys, re, math, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
root = sys.argv[1] if len(sys.argv) > 1 else str(paths.PROJECT)
# The valve angle, valve position, seat height and the bucket bore's start and diameter are read from the head, where they are defined.
src = open(root + '/head.part.txt').read()
let = lambda name: float(re.search(r'let %s = (-?[\d.]+)' % name, src).group(1))
angle = float(re.search(r'param valve_angle: \w+ = ([\d.]+)', src).group(1))
m = re.search(r'bucket_bore_a = cut\(along: \[\[in_x, in_y - ([\d.]+) \* su, .*?d: ([\d.]+)\)', src); start, bore_r = float(m.group(1)), float(m.group(2)) / 2
su, cu = math.sin(math.radians(angle)), math.cos(math.radians(angle)); ax = np.array([0, -su, cu]); e1 = np.array([1.0, 0, 0]); e2 = np.cross(ax, e1)
rays = []
for sx in (1, -1):
    c = np.array([sx * let('in_x'), let('in_y'), let('seat_z')]) + start * ax
    for r in (4, 8, 11, bore_r - 0.11):
        for a in np.radians(np.arange(0, 360, 6)):
            p = c + r * (math.cos(a) * e1 + math.sin(a) * e2) - 0.05 * ax
            if p[1] > -26: continue                      # the far side of the bore's floor opens into the cam box and is not over the port
            for t in np.radians(np.arange(0, 61, 10)):
                for b in np.radians(np.arange(0, 360, 30)):
                    d = -math.cos(t) * ax + math.sin(t) * (math.cos(b) * e1 + math.sin(b) * e2); rays.append(np.r_[p, d])
                    if t == 0: break
rays = np.array(rays); f = paths.scratch('bucketfloor.txt'); np.savetxt(f, rays, fmt='%.4f')
import dims
o = np.loadtxt(paths.probe(f, root, '--only', 'head.part'));     # stops if the probe fails
dist = o[:, 0].copy(); dist[dist < 0.2] = np.inf   # a ray that leaves at once started on an edge that the cam box has cut away
i = int(np.argmin(dist))
print('Inlet bucket bore floor to the nearest space below it: %.2f mm, from [%.1f, %.1f, %.1f] toward [%.2f, %.2f, %.2f]; %d rays' % (dist[i], *rays[i, :3], *rays[i, 3:], len(rays)))
for sx, nm in ((1, 'a'), (-1, 'b')):
    m = (rays[:, 0] > 0) == (sx > 0); j = np.where(m)[0][np.argmin(dist[m])]; print('  bucket bore %s: %.2f mm, ray ends at [%.1f, %.1f, %.1f]' % (nm, dist[j], *(rays[j, :3] + dist[j] * rays[j, 3:])))
