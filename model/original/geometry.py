"""Arithmetic behind the original engine model: gear meshing, chain planes and cam lobes. No figure is defined here."""
import math

rad, deg = math.radians, math.degrees


def mesh(centre_angle, teeth_1, turn_1, teeth_2):
    """Turn, in degrees, that puts gear 2's teeth in gear 1's gaps. centre_angle runs from gear 1 to gear 2."""
    p1, p2 = 360 / teeth_1, 360 / teeth_2
    part = (0.5 - (centre_angle - turn_1) / p1) % 1
    return (centre_angle + 180 - p2 * part) % p2


def direction(a, b):
    return deg(math.atan2(b[1] - a[1], b[0] - a[0]))


class Lift:
    """A smooth, symmetrical lift curve that passes a given lift at a given half duration (cam degrees)."""

    def __init__(self, peak, at_lift, half, k):
        self.peak, self.k = peak, k
        lo, hi = half, 3 * half
        for _ in range(80):
            self.w = rad((lo + hi) / 2)
            if self(rad(half)) > at_lift:
                hi = (lo + hi) / 2
            else:
                lo = (lo + hi) / 2

    def __call__(self, a):
        u = a / self.w
        return 0.0 if abs(u) >= 1 else self.peak * (1 - u * u) ** 2 * (1 + self.k * u * u)

    def slope(self, a, h=1e-5):
        return (self(a + h) - self(a - h)) / (2 * h)


def path(points, base):
    """A closed outline: the base circle on the far side, then a spline through the lobe."""
    f = lambda p: f"[{p[0]:.4f}, {p[1]:.4f}]"
    a, b = points[0], points[-1]
    mid = (a[0] + b[0], a[1] + b[1])
    n = math.hypot(*mid)
    sign = -1 if (points[len(points) // 2][0] * mid[0] + points[len(points) // 2][1] * mid[1]) > 0 else 1
    through = (sign * base * mid[0] / n, sign * base * mid[1] / n)
    return f"path({f(b)}, arc({f(a)}, through: {f(through)}), spline([{', '.join(f(p) for p in points[1:])}]))"


def flat_lobe(lift, base, nose, steps=48):
    """Lobe for a flat bucket. nose is the direction of peak lift, degrees."""
    out = []
    for i in range(steps + 1):
        a = lift.w * (2 * i / steps - 1)
        s, v = lift(a), lift.slope(a)
        t = a + rad(nose)
        out.append(((base + s) * math.cos(t) - v * math.sin(t), (base + s) * math.sin(t) + v * math.cos(t)))
    return path(out, base)


def rocker_lobe(lift, centre, pivot, pad, pad_r, lever, peak_at, hand, steps=48):
    """Lobe for a round pad on a swinging arm. peak_at is the cam turn at peak lift; hand is the way the cam turns."""
    def pad_in_cam(turn):
        swing = -lift(turn - rad(peak_at)) / lever
        y, z = pad[0] - pivot[0], pad[1] - pivot[1]
        y, z = (y * math.cos(swing) - z * math.sin(swing) + pivot[0] - centre[0],
                y * math.sin(swing) + z * math.cos(swing) + pivot[1] - centre[1])
        c, s = math.cos(-hand * turn), math.sin(-hand * turn)
        return y * c - z * s, y * s + z * c
    out = []
    for i in range(steps + 1):
        turn = rad(peak_at) + lift.w * (2 * i / steps - 1)
        p, q, r = pad_in_cam(turn), pad_in_cam(turn - 1e-4), pad_in_cam(turn + 1e-4)
        t = (r[0] - q[0], r[1] - q[1])
        n = math.hypot(*t)
        normal = (-t[1] / n, t[0] / n)
        if normal[0] * p[0] + normal[1] * p[1] > 0:
            normal = (-normal[0], -normal[1])
        out.append((p[0] + pad_r * normal[0], p[1] + pad_r * normal[1]))
    base = math.hypot(pad[0] - centre[0], pad[1] - centre[1]) - pad_r
    return path(out, base)
