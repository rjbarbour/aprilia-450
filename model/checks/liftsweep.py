# Valve positions read from the built model at steps of crank angle: the corner of each valve's bounding box moves with the valve,
# so its distance from where it is when the valve is shut is the lift. Also lists any overlaps at each pose.
# Run: python3 gen/liftsweep.py STEP_DEG [project folder]
import sys, re, subprocess, numpy as np
step = float(sys.argv[1]); root = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/cad-54f0/project'
names = ['front.in_a_valve', 'front.ex_a_valve', 'rear.in_a_valve', 'rear.ex_a_valve']; rows = []; laps = []
for a in np.arange(0, 720, step):
    o = subprocess.run(['/home/claude/gen/cad', root, '--pose', 'crank_train.spin=%g' % a], capture_output=True, text=True).stdout
    b = open('/tmp/bodies.txt').read(); r = []
    for n in names:
        m = re.search(r'"%s": about x (-?[\d.]+)\.\.(-?[\d.]+), y (-?[\d.]+)\.\.(-?[\d.]+), z (-?[\d.]+)\.\.(-?[\d.]+)' % re.escape(n), b); r.append([float(m.group(3)), float(m.group(5))])
    rows.append(r); laps.append('; '.join(l[8:].split(':')[0] for l in o.splitlines() if l.startswith('OVERLAP')))
rows = np.array(rows); ang = np.arange(0, 720, step)
print('crank deg  ' + '  '.join('%-18s' % n for n in names) + '  overlaps')
ref = []
for k in range(4):
    p = rows[:, k, :]; d = np.linalg.norm(p[:, None, :] - p[None, :, :], axis=2); i, j = np.unravel_index(d.argmax(), d.shape)
    # the shut end is the one where the valve dwells: more poses lie near it
    shut = i if (d[i] < 0.05).sum() >= (d[j] < 0.05).sum() else j; ref.append(p[shut])
# what each lift should be, from the curves the lobes were drawn from (inlet: tools/cam/candidate-lift.csv; exhaust: gen/camlobes.json)
import json
csv = np.loadtxt('/home/claude/aprilia-450/tools/cam/candidate-lift.csv', delimiter=',', skiprows=1); ex = json.load(open('/home/claude/gen/camlobes.json'))['exhaust']
centre = {k: float(re.search(r'param %s_centre: angle = ([\d.]+)' % k, open(root + '/camshaft.part.txt').read()).group(1)) for k in ('inlet', 'exhaust')}
sys.path.insert(0, '/home/claude/gen'); import camgeom
CAM = camgeom.CAM          # hand, cam turns per crank turn, cam angle at crank 0: defined once in gen/camgeom.py
def want(n, a):
    hand, ratio, at = CAM[n.split('.')[0]]; beta = at + ratio * a
    if '.in_' in n: al = (beta - hand * centre['inlet'] + 180) % 360 - 180; return float(np.interp(abs(al), csv[:, 0], csv[:, 1], right=0))
    al = (beta + hand * centre['exhaust'] + 180) % 360 - 180; return float(np.interp(abs(al), ex['alpha_deg'], ex['valve_lift_curve'], right=0))
worst = [0, 0, 0, 0]
for t, a in enumerate(ang):
    got = [np.linalg.norm(rows[t, k] - ref[k]) for k in range(4)]; exp = [want(n, a) for n in names]
    worst = [max(w, abs(g - e)) for w, g, e in zip(worst, got, exp)]
    print('%8.0f   ' % a + '  '.join('%-18s' % ('%.2f (%.2f)' % (g, e)) for g, e in zip(got, exp)) + '  ' + (laps[t] or 'none'))
print('Each lift is the distance of the valve from its shut position in the built model, mm, to about 0.02 mm; in brackets, the lift the curve asks for at that angle.')
print('Greatest difference, model against curve: ' + ', '.join('%s %.2f mm' % (n, w) for n, w in zip(names, worst)))
