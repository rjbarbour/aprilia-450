# Shared geometry for the cam lobes: the flat inlet bucket and the exhaust rocker's round pad, as the model draws them.
# Used by model/generators/camlobes.py (writes the lobes) and model/checks/camcheck.py (checks them).
import pathlib, sys, math, re, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
P = str(paths.PROJECT) + '/'
def read(part): return open(P + part + '.part.txt').read()
def head_geom():
    h = read('head'); f = lambda k: float(re.search(r'let %s = (-?[\d.]+)' % k, h).group(1))
    ang = math.radians(float(re.search(r'param valve_angle: angle = ([\d.]+)', h).group(1))); su, cu = math.sin(ang), math.cos(ang)
    up = float(re.search(r'let cam_y = in_y - ([\d.]+) \* su', h).group(1))       # the camshaft's distance up the inlet valve axis from the seat, as the head defines cam_y and cam_z
    assert re.search(r'let cam_z = seat_z \+ %g \* cu' % up, h), 'the head no longer places the camshaft on the inlet valve axis'
    cam = np.array([f('in_y') - up * su, f('seat_z') + up * cu])                 # camshaft centre in the head's y, z
    return dict(su=su, cu=cu, cam=cam)
def rocker_geom():
    r = read('rocker')
    piv = np.array([float(x) for x in re.search(r'frame pivot = place\(origin: \[0, (-?[\d.]+), (-?[\d.]+)\]', r).groups()])
    pad = np.array([float(x) for x in re.search(r'frame pad = place\(origin: \[0, (-?[\d.]+), (-?[\d.]+)\]', r).groups()])
    roller = read('rocker_roller')                                                # the roller that runs on the lobe, on a pin at the pad frame
    pad_r = float(re.search(r'param d: length = ([\d.]+)', roller).group(1)) / 2
    width = float(re.search(r'roller = extrude\(plan, ([\d.]+), both: true\)', roller).group(1))
    return dict(pivot=piv, pad=pad, pad_r=pad_r, pad_width=width)
# Each camshaft's hand, its turns per crank turn and its angle with the crank at 0 (design choices). Defined here only: model/generators/asm.py and model/checks/liftsweep.py read it.
CAM = {'front': (1, 0.5, -24.95), 'rear': (-1, -0.5, 166.45)}
PER_TURN = 255.0          # mm of exhaust valve travel per turn of the rocker (assumed). Defined here only: model/generators/asm.py reads it for the valve joints and the rocker's starting angle
def pad_centre(valve_lift, R=None, H=None):
    """Pad centre relative to the camshaft centre, head y and z, for an exhaust valve lift in mm. The valve opens as the pad rises."""
    R = R or rocker_geom(); H = H or head_geom(); arm = R['pad'] - R['pivot']
    phi = np.radians(np.asarray(valve_lift, float) * 360 / PER_TURN)              # rocker swing
    # the pad is on the camshaft side of the pivot (y less than the pivot's), so it rises when the arm turns this way:
    c, s = np.cos(-phi), np.sin(-phi)
    y = R['pivot'][0] + c * arm[0] - s * arm[1] - H['cam'][0]; z = R['pivot'][1] + s * arm[0] + c * arm[1] - H['cam'][1]
    return np.stack([y, z], axis=-1)
def ex_base():
    """Radius of the exhaust lobe's base circle, mm: what the camshaft's and the rocker's places leave for it. camlobes.py cuts the lobe to it, and the decompressor's lift pin stands on it."""
    return round(float(np.linalg.norm(pad_centre(0.0))) - rocker_geom()['pad_r'], 2)
def pad_at():
    """Direction from the camshaft to the centre of the rocker's roller with the exhaust valves shut, degrees from +Y toward +Z. The decompressor's lift pin is placed from it."""
    c = pad_centre(0.0)
    return round(math.degrees(math.atan2(c[1], c[0])), 1)
def rot(pts, a):
    c, s = np.cos(a), np.sin(a); x, y = pts[..., 0], pts[..., 1]
    return np.stack([c * x - s * y, s * x + c * y], axis=-1)
def flat_profile(theta, s, ds, rb):
    """Lobe outline for a flat follower square to its travel. theta from the nose, rad; s lift; ds its slope per rad."""
    return np.stack([(rb + s) * np.cos(theta) - ds * np.sin(theta), (rb + s) * np.sin(theta) + ds * np.cos(theta)], axis=-1)
def pad_profile(alpha, valve_lift, pad_r, R=None, H=None):
    """Lobe outline for the rocker pad, in the lobe's own axes: +x is the direction that points straight up the head (from the
    camshaft centre toward the pad) when the valve is fully open. alpha is the cam's turn from full lift, rad."""
    c = pad_centre(valve_lift, R, H)                                               # head axes, at each cam angle
    pitch = rot(rot(c, -alpha), -math.pi / 2)                                      # where the pad centre is, as the lobe sees it
    t = np.gradient(pitch, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], axis=-1)
    n *= np.sign((n * pitch).sum(1))[:, None]                                       # outward
    return pitch - pad_r * n, pitch
def curvature_radius(pts):
    """Signed radius of curvature along a closed or open outline: positive where it bulges outward (convex), negative where hollow."""
    d1 = np.gradient(pts, axis=0); d2 = np.gradient(d1, axis=0)
    k = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / np.linalg.norm(d1, axis=1) ** 3
    return 1 / np.where(np.abs(k) < 1e-9, 1e-9, k)
def follow_pad(outline, alpha, pad_r, R=None, H=None):
    """Exhaust valve lift at each cam angle alpha (rad, same sense as pad_profile) for any lobe outline given in the lobe's axes."""
    R = R or rocker_geom(); H = H or head_geom(); lifts = np.linspace(-0.5, 12, 2501); c = pad_centre(lifts, R, H); out = []
    for a in np.atleast_1d(alpha):
        o = rot(rot(outline, math.pi / 2), a)                                      # lobe in head axes at this cam angle
        gap = np.array([np.linalg.norm(o - ci, axis=1).min() for ci in c[::25]]) - pad_r
        i = int(np.argmax(gap > 0)) * 25; lo = max(i - 25, 0)                       # refine between the coarse steps
        g = np.array([np.linalg.norm(o - ci, axis=1).min() for ci in c[lo:i + 1]]) - pad_r
        j = int(np.argmax(g > 0)); out.append(lifts[lo + j] - g[j] / max(g[j] - g[j - 1], 1e-9) * (lifts[1] - lifts[0]) if j > 0 else lifts[lo])
    return np.array(out)
