# Checks on the cam lobes as they are written in camshaft.part.txt (not as the generator meant them).
#   1. Inlet: the outline is read back and followed with a flat bucket. Lift, period and the travel of the contact line across the bucket.
#   2. Exhaust: the outline is read back and followed with the rocker's roller. Valve lift and period, set against the old three-arc lobe.
#   3. Exhaust lobe width against the rocker's roller and the gap between the inlet buckets.
# Run after model/generators/camlobes.py: python3 model/checks/camcheck.py [old camshaft file, for comparison]
import pathlib, sys, re, math, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
from scipy.interpolate import CubicSpline
sys.path.insert(0, str(paths.GENERATORS)); import camgeom as G
deg = math.pi / 180
def outline(src, name):
    s = re.search(r'let %s = (.*)' % name, src).group(1); pts = np.array([tuple(map(float, m)) for m in re.findall(r'\[(-?[\d.]+), (-?[\d.]+)\]', s)])
    if 'spline' in s:                                   # base arc first: start point, arc end, through point, then the spline's points
        start, arc_end, through, sp = pts[0], pts[1], pts[2], pts[3:]; lobe = np.vstack([arc_end, sp]); rb = abs(through[0])
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(lobe, axis=0), axis=1))]; fine = CubicSpline(t, lobe)(np.linspace(0, t[-1], 6000))
    else:                                               # three arcs: T1, Q1, Q2, T2 and three radii
        rad = [float(r) for r in re.findall(r'radius: ([\d.]+)', s)]; T1, Q1, Q2, T2 = pts[:4]; rb = math.hypot(*T1)
        def arc(p, q, r, n=2000):
            m = (p + q) / 2; d = q - p; h = math.sqrt(r * r - d @ d / 4); c = m + h * np.array([-d[1], d[0]]) / np.linalg.norm(d)
            a0 = math.atan2(p[1] - c[1], p[0] - c[0]); a1 = math.atan2(q[1] - c[1], q[0] - c[0]); a1 += 2 * math.pi * (a1 < a0); t = np.linspace(a0, a1, n)
            return np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], axis=-1)
        fine = np.vstack([arc(T1, Q1, rad[0]), arc(Q1, Q2, rad[1]), arc(Q2, T2, rad[2])])
    a0, a1 = math.atan2(fine[-1][1], fine[-1][0]), math.atan2(fine[0][1], fine[0][0])
    m = len(fine) // 2; u, w = fine[m + 1] - fine[m], fine[m + 2] - fine[m + 1]; ccw = (fine[m][0] * u[1] - fine[m][1] * u[0]) > 0
    if ccw: a1 += 2 * math.pi * (a1 < a0)               # the back of the lobe goes on round the same way, through the far side
    else: a1 -= 2 * math.pi * (a1 > a0)
    t = np.linspace(a0, a1, 3000)[1:-1]; back = np.stack([rb * np.cos(t), rb * np.sin(t)], axis=-1)
    return np.vstack([fine, back]), rb
def flat_follow(o, rb, th):
    """Flat bucket square to its travel: lift and the contact line's distance from the bucket centre, at each cam angle from the nose."""
    n = np.stack([np.cos(th), np.sin(th)], axis=-1); t = np.stack([-np.sin(th), np.cos(th)], axis=-1); h = o @ n.T; i = h.argmax(0)
    return h.max(0) - rb, (o[i] * t).sum(1)
def period(th, lift, level): on = th[lift >= level]; return (on[-1] - on[0]) / deg if len(on) else 0.0
cur = open(G.P + 'camshaft.part.txt').read(); old = open(sys.argv[1]).read() if len(sys.argv) > 1 else None
bucket_r = float(re.search(r'polygon\(\[\[0, top\], \[([\d.]+), top\]', G.read('bucket')).group(1)); R = G.rocker_geom()
th = np.arange(-120, 120.001, 0.25) * deg
print('1. INLET lobe, followed with a flat bucket (calculated from the outline in the part file)')
print('   %-26s %10s %14s %14s %16s %14s' % ('', 'lift mm', 'at 1 mm, deg', 'off base, deg', 'contact travel', 'bucket radius'))
for nm, src in (('new outline', cur), ('old three-arc outline', old)):
    if src is None: continue
    o, rb = outline(src, 'inlet_shape'); lift, off = flat_follow(o, rb, th)
    print('   %-26s %10.3f %14.1f %14.1f %13.2f mm %11.2f mm' % (nm, lift.max(), period(th, lift, 1.0), period(th, lift, 0.005), np.abs(off).max(), bucket_r))
    if nm == 'new outline':
        csv = np.loadtxt(paths.REPO / 'tools/cam/candidate-lift.csv', delimiter=',', skiprows=1); want = np.interp(th / deg, csv[:, 0], csv[:, 1], left=0, right=0)
        print('   greatest difference between the outline\'s lift and the lift curve in candidate-lift.csv: %.4f mm' % np.abs(lift - want).max())
        print('   the contact line stays %.2f mm inside the edge of the bucket\'s flat top' % (bucket_r - np.abs(off).max()))
print('\n2. EXHAUST lobe, followed with the roller of the rocker (radius %.1f mm), valve geared to the rocker at %.0f mm per turn as in the model' % (R['pad_r'], G.PER_TURN))
print('   %-26s %10s %14s %14s %14s %18s' % ('', 'lift mm', 'at 1 mm, deg', 'off base, deg', 'peak at, deg', 'lobe tip radius mm'))
al = np.arange(-125, 125.001, 0.5) * deg
for nm, src in (('new outline', cur), ('old three-arc outline', old)):
    if src is None: continue
    o, rb = outline(src, 'exhaust_shape'); L = G.follow_pad(o, al, R['pad_r'])
    L = L - np.median(L[:20])                           # zero on the base circle
    print('   %-26s %10.3f %14.1f %14.1f %14.1f %18.2f' % (nm, L.max(), period(al, L, 1.0), period(al, L, 0.01), al[L.argmax()] / deg, np.linalg.norm(o, axis=1).max()))
print('   "peak at" is the cam angle of full lift, measured from where the lobe points straight up the head: 0 means the timing is as the camshaft sets it')
print('\n3. EXHAUST lobe width')
w = float(re.search(r'exhaust_lobe = extrude\(ex_plan, ([\d.]+)\)', cur).group(1)); in_x = float(re.search(r'let in_x = ([\d.]+)', G.read('head')).group(1))
gap = 2 * (in_x - bucket_r); rest = outline(cur, 'inlet_shape')[1]; o, rb = outline(cur, 'exhaust_shape'); tip = np.linalg.norm(o, axis=1).max()
print('   lobe %.1f mm wide; roller %.1f mm wide; the two inlet buckets stand %.2f mm apart (2 x %.1f - 2 x %.2f)' % (w, R['pad_width'], gap, in_x, bucket_r))
print('   the lobe\'s tip turns at %.2f mm from the camshaft centre and the bucket tops are %.2f mm from it, so the tip dips %.2f mm between the buckets once a turn' % (tip, rest, tip - rest))
print('   so the lobe cannot be wider than the gap less a running clearance: %.1f mm leaves %.2f mm a side' % (w, (gap - w) / 2))
print('   line contact is %.1f mm long where the roller could carry %.1f: for the same load the contact stress is %.0f%% higher (calculated, stress goes as 1 / square root of length)' % (w, R['pad_width'], 100 * (math.sqrt(R['pad_width'] / w) - 1)))
