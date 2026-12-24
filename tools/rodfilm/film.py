"""Least oil film in a plain bearing under a load that changes through the cycle: the mobility method, for a bearing of real width.

The shaft's path through its clearance is followed in small steps. At each step the oil lets the shaft move under the load at a
speed set by the bearing's mobility (J. F. Booker, 1965), and carries it round at the mean turning speed of shaft and shell.
The mobility is worked out here from Reynolds' equation for a bearing of the width given, with oil at ambient pressure at both
edges and any negative pressure set to zero. The surfaces are rigid and round, the shaft is parallel to the shell, the bearing
is always full of oil and the oil has one viscosity. Written from published theory; no code was copied.
"""
import math

import numba as nb
import numpy as np

AROUND, MODES = 720, 6              # points round the bearing; terms in the pressure's shape across its width
ACROSS = 24                         # points over half the width, for setting negative pressure to zero
E_GRID = 1 - np.geomspace(1, 2e-4, 48)          # distance off centre over clearance
TURNS = np.radians(np.arange(0, 181, 4.0))      # angle from the off-centre direction


@nb.njit(cache=True)
def ring(lower, main, upper, rhs):
    """Solve a tridiagonal system whose ends join up, by the Sherman-Morrison formula."""
    n = len(main)
    gamma = -main[0]
    d = main.copy()
    d[0] -= gamma
    d[-1] -= lower[0] * upper[-1] / gamma
    u = np.zeros(n)
    u[0], u[-1] = gamma, upper[-1]
    x, z = rhs.copy(), u
    for i in range(1, n):
        w = lower[i] / d[i - 1]
        d[i] -= w * upper[i - 1]
        x[i] -= w * x[i - 1]
        z[i] -= w * z[i - 1]
    x[-1] /= d[-1]
    z[-1] /= d[-1]
    for i in range(n - 2, -1, -1):
        x[i] = (x[i] - upper[i] * x[i + 1]) / d[i]
        z[i] = (z[i] - upper[i] * z[i + 1]) / d[i]
    ratio = lower[0] / gamma
    return x - z * (x[0] + ratio * x[-1]) / (1 + z[0] + ratio * z[-1])


@nb.njit(cache=True)
def squeeze_force(e, turn, width):
    """Force components, along and across the off-centre direction, for a unit squeeze speed at angle `turn` from it.

    Force is in units of viscosity x (radius / clearance)^2 x radius^2 x (squeeze speed / clearance); `width` is half the width in radii."""
    step = 2 * math.pi / AROUND
    a = np.arange(AROUND) * step
    h = 1 - e * np.cos(a)
    half = 1 - e * np.cos(a + step / 2)
    ahead = half ** 3 / step ** 2
    behind = np.roll(ahead, 1)
    rate = -np.cos(a - turn)                                        # change of film thickness
    p = np.zeros((AROUND, ACROSS))
    z = (np.arange(ACROSS) + 0.5) * width / ACROSS                  # from the middle to the edge, in radii
    for k in range(MODES):
        wave = (2 * k + 1) * math.pi / (2 * width)
        share = 4 / ((2 * k + 1) * math.pi) * (-1) ** k
        shape = ring(behind, -(ahead + behind) - wave ** 2 * h ** 3, ahead, 12 * share * rate)
        for j in range(ACROSS):
            p[:, j] += shape * math.cos(wave * z[j])
    along = across = 0.0
    for i in range(AROUND):
        line = 0.0
        for j in range(ACROSS):
            line += max(p[i, j], 0.0)
        along += line * math.cos(a[i])
        across += line * math.sin(a[i])
    scale = 2 * width / ACROSS * step
    return along * scale, across * scale


@nb.njit(cache=True)
def grid(width):
    """For each distance off centre and each angle of the load from it: log of the mobility, and the angle from the load to the motion."""
    size, turn = np.empty((len(E_GRID), len(TURNS))), np.empty((len(E_GRID), len(TURNS)))
    for i in range(len(E_GRID)):
        load_at, log_m = np.empty(len(TURNS)), np.empty(len(TURNS))
        for j in range(len(TURNS)):
            x, y = squeeze_force(E_GRID[i], TURNS[j], width)
            load_at[j], log_m[j] = math.atan2(y, x), -math.log(math.hypot(x, y))
        load_at[0], load_at[-1] = 0.0, math.pi
        size[i] = np.interp(TURNS, load_at, log_m)
        turn[i] = np.interp(TURNS, load_at, TURNS) - TURNS
    return size, turn


@nb.njit(cache=True)
def look_up(size, turn, e, angle):
    """Mobility, and the angle from the load to the motion, for the load at `angle` (either sign) from the off-centre direction."""
    side = 1.0 if angle >= 0 else -1.0
    t = min(abs(angle) / TURNS[1], len(TURNS) - 1.000001)
    r = min(math.log(1 - e) / math.log(1 - E_GRID[1]), len(E_GRID) - 1.000001)
    i, j = int(r), int(t)
    u, v = r - i, t - j
    mix = lambda g: (1 - u) * ((1 - v) * g[i, j] + v * g[i, j + 1]) + u * ((1 - v) * g[i + 1, j] + v * g[i + 1, j + 1])  # noqa: E731
    return math.exp(mix(size)), side * mix(turn)


class Bearing:
    """Radius, width and clearance on the radius in metres."""
    grids = {}

    def __init__(self, radius, width, clearance):
        self.radius, self.width, self.clearance = radius, width, clearance
        ratio = round(width / (2 * radius), 6)                      # half the width in radii is width over diameter
        if ratio not in self.grids:
            self.grids[ratio] = grid(ratio)
        self.size, self.turn = self.grids[ratio]

    def orbit(self, push, speed, viscosity, shell_speed=0.0, steps=20, cycles=3):
        """Follow the shaft for a load `push` on it, N, complex, at each degree of 720. Speeds in rad/s; the shell's may change through the cycle.

        Returns the shaft's place over the clearance (complex, 720 values) and the power turned into heat, W, at each degree."""
        shell = np.broadcast_to(np.asarray(shell_speed, float), (720,)).copy()
        place, squeeze = follow(push.astype(np.complex128), speed, shell, self.size, self.turn, (self.clearance / self.radius) ** 2 / (viscosity * self.radius ** 2), steps, cycles)
        drag = viscosity * self.radius ** 3 * self.width * (speed - shell) ** 2 / self.clearance * 2 * math.pi / np.sqrt(1 - np.abs(place) ** 2)
        return place, drag + squeeze * self.clearance

    def least(self, place):
        """Least film over the cycle in micrometres and the degree it falls at."""
        i = int(np.abs(place).argmax())
        return (1 - abs(place[i])) * self.clearance * 1e6, i


@nb.njit(cache=True)
def follow(push, speed, shell, size, turn, scale, steps, cycles):
    """`scale` turns a load in N into the shaft's speed over the clearance, 1/s, for a mobility of one."""
    n = len(push)
    dt = 2 * math.pi / 360 / speed / steps
    place, squeeze, e = np.zeros(n, np.complex128), np.zeros(n), 0.5 * push[0] / abs(push[0])

    def velocity(e, w, spin):
        load, off = abs(w), min(abs(e), 0.9998)
        angle = math.atan2((e.conjugate() * w).imag, (e.conjugate() * w).real)
        m, away = look_up(size, turn, off, angle)
        slide = load * scale * m * w / load * complex(math.cos(away), math.sin(away)) if load > 0 else 0j
        return slide, slide + 1j * spin * e

    for _ in range(cycles):
        for i in range(n):
            nxt = (i + 1) % n
            place[i] = e
            slide, _v = velocity(e, push[i], (speed + shell[i]) / 2)
            squeeze[i] = (push[i].conjugate() * slide).real
            for s in range(steps):                                  # midpoint rule
                part = lambda f: push[i] + (push[nxt] - push[i]) * f  # noqa: E731
                spin = (speed + shell[i] + (shell[nxt] - shell[i]) * (s + 0.5) / steps) / 2
                mid = e + velocity(e, part(s / steps), spin)[1] * dt / 2
                e = e + velocity(mid, part((s + 0.5) / steps), spin)[1] * dt
                if abs(e) > 0.9998:
                    e *= 0.9998 / abs(e)
    return place, squeeze
