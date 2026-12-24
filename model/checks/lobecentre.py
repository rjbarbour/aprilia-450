# What moving the lobe centres apart would do to the valve-to-piston gaps through the overlap. Nothing in the model is changed.
# gap = g0 + s(crank angle) * cos(valve angle) - valve lift, where s is the piston's drop from top dead centre (throw and rod length from the model source) and the lift curves are
# the ones model/generators/camlobes.py wrote to model/generators/camlobes.json. g0 and the crank angle of each lobe's nose are fitted to gaps measured on the model near each least gap.
# Run:  python3 model/checks/lobecentre.py <file of measured gaps, lines "spin: in_a in_b ex_a ex_b"> <inlet floor drop already made, mm> <exhaust floor drop already made, mm>
import pathlib, sys, json, math, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
import dims
J = json.load(open(paths.GENERATORS / 'camlobes.json')); TDC = dims.banks()['front']['lean']; C = dims.crank_train(); D = dims.piston()
rows = [l.replace(':', ' ').split() for l in open(sys.argv[1]) if l.strip()]
meas = np.array([[float(r[0]) - TDC, float(r[1]), float(r[3])] for r in rows])      # front cylinder: top dead centre is at a spin equal to the cylinder's lean
d_in, d_ex = float(sys.argv[2]), float(sys.argv[3])
cu = math.cos(math.radians(D['valve_angle'])); R, L = C['throw'], C['rod']
def drop(th): t = np.radians(th); return R + L - (R * np.cos(t) + np.sqrt(L * L - (R * np.sin(t)) ** 2))
th_i, lift_i = np.array(J['inlet']['theta_deg']), np.array(J['inlet']['lift_curve'])
th_e, lift_e = np.array(J['exhaust']['alpha_deg']), np.array(J['exhaust']['valve_lift_curve'])
def lift(th_cam, tab_th, tab_l): return np.interp(th_cam, tab_th, tab_l, left=0, right=0)
def fit(col, lo, hi, tab_th, tab_l):
    m = meas[(meas[:, 0] >= lo) & (meas[:, 0] <= hi)]; best = None
    for nose in np.arange(-180, 180, 0.05):
        pred = drop(m[:, 0]) * cu - lift((m[:, 0] - nose) / 2, tab_th, tab_l); g0 = (m[:, col] - pred).mean(); e = np.abs(m[:, col] - pred - g0).max()
        if best is None or e < best[0]: best = (e, nose, g0, len(m))
    return best
th = np.arange(-60, 60, 0.05)
for name, col, lo, hi, tab_th, tab_l, sign, done, want in (('inlet', 1, 4, 16, th_i, lift_i, 1, d_in, 2.0), ('exhaust', 2, -11, -3, th_e, lift_e, -1, d_ex, 2.5)):
    e, nose, g0, n = fit(col, lo, hi, tab_th, tab_l)
    print('%s: fitted to %d measured gaps; lobe nose at %.1f crank degrees %s top dead centre; worst misfit %.3f mm' % (name, n, abs(nose), 'after' if nose > 0 else 'before', e))
    for label, g in (('with the pockets as they were', g0 - done), ('with the pockets as now cut', g0)):
        out = []; need = None
        for shift in np.arange(0, 12.01, 0.5):
            gap = g + drop(th) * cu - lift((th - (nose + sign * shift)) / 2, tab_th, tab_l); k = gap.argmin()
            if shift in (0, 2, 4, 6, 8, 10): out.append('%g: %.2f mm at %+.0f' % (shift, gap[k], th[k]))
            if need is None and gap[k] >= want: need = shift
        print('  %s, least gap with the lobe centre moved %s by (crank degrees): %s. %.1f mm needs %s' % (label, 'later' if sign > 0 else 'earlier', '; '.join(out), want, 'no move' if need == 0 else ('about %g crank degrees' % need if need is not None else 'more than 12 crank degrees')))
