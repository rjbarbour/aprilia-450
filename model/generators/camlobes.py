# Cam lobes. Rewrites the two lobe outlines in camshaft.part.txt:
#   inlet: from the lift curve in the repository, tools/cam/candidate-lift.csv (cam angle from the nose, lift on a flat bucket);
#   exhaust: from a valve lift curve of the same construction (tools/cam/cam_lift.py), carried through the rocker to its roller.
# Also writes model/generators/camlobes.json (the curves and figures, for model/checks/camcheck.py) and prints the figures.
# Run:  python3 model/generators/camlobes.py        then a plain build
import pathlib, sys, re, json, math, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
sys.path.insert(0, str(paths.REPO / 'tools/cam'))
import camgeom as G, cam_lift as CL
CSV = paths.REPO / 'tools/cam/candidate-lift.csv'
deg = math.pi / 180
path = G.P + 'camshaft.part.txt'; src = open(path).read()
H = G.head_geom(); R = G.rocker_geom(); bucket_r = float(re.search(r'polygon\(\[\[0, top\], \[([\d.]+), top\]', G.read('bucket')).group(1))

# ---- inlet: the candidate curve, as given
v = json.load(open(paths.REPO / 'tools/cam/inputs.json'))      # the cam tool's inputs: the base circle, and the shares and ramp velocity of the inlet candidate
val = lambda k: v[k]['value']
d = np.loadtxt(CSV, delimiter=',', skiprows=1); th_i = d[:, 0] * deg; s_i = d[:, 1]; RB = val('base_radius_mm')     # base circle radius, defined once in tools/cam/inputs.json
ds_i = np.gradient(s_i, th_i); dds_i = np.gradient(ds_i, th_i)
on = np.where(s_i > 1e-4)[0]; a0, a1 = on[0] - 1, on[-1] + 1                                        # first and last rows on the base circle
keep = np.unique(np.r_[np.arange(a0, a1 + 1, 2), a1])                                                # every degree
inlet = G.flat_profile(th_i[keep], s_i[keep], ds_i[keep], RB)
inlet[0] = RB * np.array([math.cos(th_i[a0]), math.sin(th_i[a0])]); inlet[-1] = RB * np.array([math.cos(th_i[a1]), math.sin(th_i[a1])])
fig_in = dict(lift=float(s_i.max()), ramp_off_base_deg=float((th_i[a1] - th_i[a0]) / deg), at_1mm_deg=float(CL.duration_at(th_i, s_i, 1.0) / deg),
              contact_travel=float(np.abs(ds_i).max()), bucket_radius=bucket_r, least_radius=float((RB + s_i + dds_i)[a0 + 4:a1 - 3].min()), base_radius=RB)

# ---- exhaust: valve lift curve (all assumed unless marked), then the rocker
EX_LIFT = 6.7          # mm at the valve. Assumed: the three-arc lobe gave 6.67 mm through the rocker (calculated, model/checks/camcheck.py), kept so that the piston pockets still suit it
EX_PERIOD = 115.0      # cam degrees at 1 mm valve lift. Calculated from a documented figure: RXV exhaust opens 31 before BDC, closes 19 after TDC, 230 crank degrees (docs/reference/engine-reference-data.md section 2); applying it at 1 mm lift is assumed
EX_RAMP_HOLD = 20.0    # cam degrees at ramp velocity. Assumed: with the 10 degree blend this gives a ramp 0.30 mm high at the valve, above the documented exhaust clearance of 0.17 to 0.22 mm
EX_SHARES = (0.25, 0.15, 0.35)   # shares of the main half-period in which the opening acceleration builds, holds and falls. Assumed: the inlet's shares (0.12, 0.04, 0.16)
                                 # gave this lobe a hollow flank of 19 mm radius, which a cam grinding wheel cannot reach; these are the first of four sets tried that leave no hollow
p = dict(lift=EX_LIFT, ramp_blend=val('ramp_blend_deg') * deg, ramp_hold=EX_RAMP_HOLD * deg, ramp_velocity=val('ramp_velocity_mm_per_deg') / deg,
         rise_share=EX_SHARES[0], hold_share=EX_SHARES[1], fall_share=EX_SHARES[2], reference_lift=val('reference_lift'), target_duration=EX_PERIOD * deg)
(th_c, f_c, Ap, An), main_half = CL.solve_candidate(p)
al = np.arange(-math.ceil(-th_c[0] / deg) - 2, math.ceil(th_c[-1] / deg) + 2.01, 0.25) * deg      # cam angle from full lift
Lv = np.interp(al, th_c, f_c[0], left=0, right=0); vv = np.interp(al, th_c, f_c[1], left=0, right=0); av = np.interp(al, th_c, f_c[2], left=0, right=0)
prof, pitch = G.pad_profile(al, Lv, R['pad_r'], R, H)
RB_EX = float(np.linalg.norm(G.pad_centre(0.0, R, H))) - R['pad_r']                                 # the pad rests this far from the camshaft centre
on = np.where(Lv > 1e-4)[0]; b0, b1 = on[0] - 1, on[-1] + 1
keep = np.unique(np.r_[np.arange(b0, b1 + 1, 4), b1]); exhaust = prof[keep]
rho = -G.curvature_radius(prof)[b0 + 6:b1 - 5];     # the outline runs clockwise, so the sign is turned to make a bulge positive
# pressure angle: between the push on the pad (along the common normal) and the way the pad centre moves
cpad = G.pad_centre(Lv, R, H); mv = np.gradient(cpad, axis=0); mv /= np.maximum(np.linalg.norm(mv, axis=1), 1e-12)[:, None]
n_l = (pitch - prof) / R['pad_r']; n_h = np.stack([G.rot(G.rot(n_l[i], math.pi / 2), al[i]) for i in range(len(al))])
arm = cpad + H['cam'] - R['pivot']; tang = np.stack([-arm[:, 1], arm[:, 0]], axis=-1); tang /= np.linalg.norm(tang, axis=1)[:, None]
press = np.degrees(np.arccos(np.clip(np.abs((n_h * tang).sum(1)), 0, 1)))[b0:b1]
fig_ex = dict(valve_lift=float(Lv.max()), ramp_height=float(p['ramp_velocity'] * (p['ramp_blend'] / 2 + p['ramp_hold'])), off_base_deg=float((al[b1] - al[b0]) / deg),
              at_1mm_deg=float(CL.duration_at(th_c, f_c[0], 1.0) / deg), base_radius=RB_EX, nose_radius_from_centre=float(np.linalg.norm(prof, axis=1).max()),
              least_convex_radius=float(rho[rho > 0].min()), least_hollow_radius=(float((-rho[rho < 0]).min()) if (rho < 0).any() else 'none: no part of the lobe is hollow'),
              pad_radius=R['pad_r'], pad_width=R['pad_width'], greatest_pressure_angle=float(press.max()),
              valve_accel_open=float(f_c[2].max() * deg * deg), valve_accel_nose=float(f_c[2].min() * deg * deg),
              rocker_ratio=float(Lv.max() / (np.linalg.norm(G.pad_centre(Lv.max(), R, H)) - np.linalg.norm(G.pad_centre(0.0, R, H)))))

# ---- write the part
F = lambda q: '[%.4f, %.4f]' % (q[0], q[1])
def shape(pts, rb):
    # the base circle first, from the lobe's last point round the back to its first, then the lobe as one smooth curve
    return 'formula(k, is: path(%s, arc(%s, through: [%.4f, 0]), spline([%s], smooth: both)))' % (F(pts[-1]), F(pts[0]), -rb, ', '.join(F(q) for q in pts[1:]))
why = ('  // why: the lobes were three arcs, with steps in acceleration and no ramps. The inlet lobe is now drawn from the lift curve tools/cam/candidate-lift.csv on a flat bucket and a %.0f mm base circle: lift %.2f mm, of which the ramp is 0.18 mm; open for %.0f cam degrees at 1 mm lift; the contact line moves %.2f mm from the bucket centre, inside its %.2f mm radius (calculated)\n'
       '  // why: the exhaust lobe is drawn for the rocker\'s roller, a %.0f mm radius on an arm that swings about the rocker pin. It gives the valve a lift curve of the same construction: %.1f mm (assumed, as the old lobe gave), open for %.0f cam degrees at 1 mm (calculated from the documented RXV timing), with ramps %.2f mm high at the valve, above the 0.17 to 0.22 mm clearance. Its outline is not symmetrical, because the roller swings on an arc; the lift it gives is\n'
       '  // rough: the valve gear is taken as rigid and the rocker turns the valves at a fixed %.0f mm per turn; valve clearance is not drawn, so each follower sits on the base circle; ramp sizes and the shares of the lift curve are assumed, and nothing is built or run\n'
       '  // These three comments and the two shapes below are written by gen/camlobes.py. Change the inputs there, not the numbers here\n'
       % (RB, fig_in['lift'], fig_in['at_1mm_deg'], fig_in['contact_travel'], bucket_r, R['pad_r'], fig_ex['valve_lift'], fig_ex['at_1mm_deg'], fig_ex['ramp_height'], G.PER_TURN))
new = why + '  let inlet_shape = ' + shape(inlet, RB) + '\n  let exhaust_shape = ' + shape(exhaust, RB_EX) + '\n'
i0 = src.index('  // why: three-arc lobes') if '  // why: three-arc lobes' in src else src.index('  // why: the lobes were three arcs')
i1 = src.index('  let exhaust_shape = '); i1 = src.index('\n', i1) + 1
open(path, 'w').write(src[:i0] + new + src[i1:])
json.dump(dict(inlet=dict(theta_deg=(th_i / deg).tolist(), lift_curve=s_i.tolist(), outline=G.flat_profile(th_i, s_i, ds_i, RB).tolist(), **fig_in),
               exhaust=dict(alpha_deg=(al / deg).tolist(), valve_lift_curve=Lv.tolist(), outline=prof.tolist(), **fig_ex)), open(paths.GENERATORS / 'camlobes.json', 'w'))
print('INLET lobe, from tools/cam/candidate-lift.csv'); [print('  %-28s %s' % (k, ('%.3f' % x) if isinstance(x, float) else x)) for k, x in fig_in.items()]
print('EXHAUST lobe, for the rocker roller'); [print('  %-28s %s' % (k, ('%.3f' % x) if isinstance(x, float) else x)) for k, x in fig_ex.items()]
print('outline points: inlet %d, exhaust %d' % (len(inlet), len(exhaust)))
