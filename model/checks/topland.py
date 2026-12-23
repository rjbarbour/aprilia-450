# Metal left above the piston's top ring groove, under the valve pockets.
# Rays are sent down the cylinder axis onto one piston from above its crown, over the band of radius the top groove occupies and a little inboard.
# Each hit is on the crown or a pocket floor. Two figures come out for each quarter of the crown (one pocket in each):
#   straight up: least height of metal between the groove's top face and the surface above it;
#   shortest: least distance from any hit point to the groove (its top face or its inner wall), which can be less than the straight-up figure near the groove's inner corner.
# Run:  python3 gen/topland.py front|rear <crank_train.spin at that cylinder's top dead centre> [project folder]
import math, sys, subprocess, numpy as np
cyl = sys.argv[1]; spin = sys.argv[2]; proj = sys.argv[3] if len(sys.argv) > 3 else '/home/claude/cad-54f0/project'
sys.path.insert(0, '/home/claude/gen'); import dims                     # the cylinder, crank and piston figures are read from the model source
B = dims.banks(proj)[cyl]; D = dims.piston(proj); C = dims.crank_train(proj); lean = math.radians(B['lean'])
if cyl == 'front': X = np.array([-1., 0, 0]); Z = np.array([0, -math.sin(lean), math.cos(lean)])
else: X = np.array([1., 0, 0]); Z = np.array([0, math.sin(lean), math.cos(lean)])
Y = np.cross(Z, X); O = np.array([B['x'], 0, 0])
# pin to crown, piston radius, the top groove's top face and inner wall, and the pin's height above the crank centre at top dead centre
comp_h = D['comp_h']; r = D['r']; g_top = D['groove_top']; g_in = D['groove_inner_r']; pin = C['throw'] + C['rod']
rho = np.arange(30.0, r - 0.04, 0.1); th = np.radians(np.arange(0, 360, 0.5))
R, T = np.meshgrid(rho, th, indexing='ij')
px, py = R*np.cos(T), R*np.sin(T)
start = 12.0  # mm above the flat crown
S = O + px[..., None]*X + py[..., None]*Y + (pin + comp_h + start)*Z
f = '/home/claude/gen/q/topland_%s.txt' % cyl
with open(f, 'w') as fh:
    for p in S.reshape(-1, 3): fh.write('%.4f %.4f %.4f %.6f %.6f %.6f\n' % (*p, *(-Z)))
subprocess.run(['/home/claude/gen/cad', proj, '--pose', 'crank_train.spin=' + spin, '--fine', '--probe', 'crank_train.%s_piston:%s' % (cyl, f)], capture_output=True)
d = np.array([float(l.split()[0]) for l in open(f + '.out') if not l.startswith('#')]).reshape(R.shape)
z = comp_h + start - d   # height of the hit above the pin
up = np.where(R >= g_in, z - g_top, np.nan)
short = np.hypot(np.maximum(g_in - R, 0), np.maximum(z - g_top, 0))
print('%s piston, spin %s: flat crown hits at %.3f mm above the pin (drawn %.1f); top groove top face %.2f, inner wall radius %.2f' % (cyl, spin, np.nanmax(z), comp_h, g_top, g_in))
for name, lo, hi in (('inlet a (+x, -y)', 270, 360), ('inlet b (-x, -y)', 180, 270), ('exhaust a (+x, +y)', 0, 90), ('exhaust b (-x, +y)', 90, 180)):
    m = (np.degrees(T) >= lo) & (np.degrees(T) < hi)
    u = np.where(m, up, np.nan); i = np.unravel_index(np.nanargmin(u), u.shape)
    s = np.where(m, short, np.nan); j = np.unravel_index(np.nanargmin(s), s.shape)
    edge = np.where(m[-1], z[-1] - g_top, np.nan); k = np.nanargmin(edge)
    print('  %-19s straight up %.2f mm at radius %.1f, %.1f deg; shortest %.2f mm from the point at radius %.1f, %.1f deg, %.2f above the pin; top land at the outside edge least %.2f mm at %.1f deg; deepest point %.2f mm below the flat crown' % (name, u[i], R[i], math.degrees(T[i]), s[j], R[j], math.degrees(T[j]), z[j], edge[k], math.degrees(th[k]), comp_h - np.nanmin(np.where(m, z, np.nan))))
