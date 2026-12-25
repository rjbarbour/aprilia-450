"""Gas flow through the crank chamber's one-way valve, the separator and the outlet hose, against time.

Five pockets of gas joined by openings: the crank chamber, the separator's first and second rooms, and the two side chests.
The crank chamber changes volume with the pistons. The scavenge pump draws gas from the chamber and both chests and passes it
to the oil tank, whose vent leads to the first room. The first room leads to the second through the separator's holes, and to
the clutch chest. The second leads to the air box through the outlet hose, and to the alternator chest.

The petal is one moving mass on a spring, with a stop; its mass and spring come from petal.py. The gas is air at one
temperature: the pockets are small and their walls are wet with oil, so it is taken to keep the oil's temperature.
"""
import math
import numpy as np
import numba as nb

R_AIR = 287.05


@nb.njit(cache=True)
def volume(angle, base, bore, stroke, rod, front, rear):
    """Free volume of the crank chamber: base when both pistons are at bottom dead centre, more as they rise."""
    r = stroke / 2
    area = math.pi * bore * bore / 4
    v = base
    rate = 0.0
    for axis in (front, rear):
        a = angle - axis
        s = math.sin(a)
        c = math.cos(a)
        q = math.sqrt(rod * rod - r * r * s * s)
        v += area * (r * c + q - (rod - r))
        rate += area * (-r * s - r * r * s * c / q)
    return v, rate


@nb.njit(cache=True)
def nozzle(p0, p1, area, temperature):
    """Mass flow from p0 to p1 through an opening of the given effective area. Negative when p1 is higher."""
    if area <= 0:
        return 0.0
    sign = 1.0
    if p1 > p0:
        p0, p1, sign = p1, p0, -1.0
    ratio = max(p1 / p0, 0.5283)
    x = 2 * (1 - ratio) if ratio > 0.9999 else 7 * (ratio ** (2 / 1.4) - ratio ** (2.4 / 1.4))
    return sign * area * p0 / math.sqrt(R_AIR * temperature) * math.sqrt(max(x, 0.0))


@nb.njit(cache=True)
def through(push, before, loss, inertia):
    """Flow after one step in a pipe whose gas has mass: inertia (flow - before) = push - loss flow |flow|."""
    drive = push + inertia * before
    size = 2 * abs(drive) / (inertia + math.sqrt(inertia * inertia + 4 * loss * abs(drive)))
    return math.copysign(size, drive)


@nb.njit(cache=True)
def run(omega, turns, steps, geo, gas, port, petal, link, blow, draw, keep):
    """Returns rows of angle, pressures, petal lift and flows for the last `keep` turns, the averages over them, and the petal's
    fastest landing on its seat, its fastest arrival at the stop and its highest lift.

    geo: chamber's base volume, bore, stroke, rod, front axis, rear axis, first room, second room, alternator chest, clutch chest
    gas: temperature, outside pressure
    port: port area, flow factor, passage length, passage area, rim length of the gap round the petal, lift there as a share of the tip's,
          effective area of the bleed hole beside the port
    petal: mass, stiffness, pressure area, stop lift, damping ratio, stop stiffness, share of its speed that it keeps on landing
    link: effective area of the separator's holes, hose area, hose length, hose loss factor, effective area of the vents to the alternator and clutch chests
    blow: mass flow into the chamber. draw: gas volume drawn by the scavenge pump from chamber, alternator chest, clutch chest, m3/s
    """
    T, pa = gas[0], gas[1]
    RT = R_AIR * T
    dt = 2 * math.pi / omega / steps
    v, rate = volume(0.0, geo[0], geo[1], geo[2], geo[3], geo[4], geo[5])
    m = np.array([pa * 0.85 * v, pa * geo[6], pa * geo[7], pa * geo[8], pa * geo[9]]) / RT
    lift = 0.0
    speed = 0.0
    flow_pass = 0.0
    flow_hose = 0.0
    angle = 0.0
    total = turns * steps
    first = (turns - keep) * steps
    every = max(steps // 720, 1)
    out = np.zeros((keep * steps // every + 1, 11))
    n = 0
    acc = np.zeros(16)
    hits = 0.0
    seat = 0.0
    peak = 0.0
    inert_p = port[2] / port[3]
    inert_h = link[2] / link[1]
    c = 2 * petal[4] * math.sqrt(petal[0] * petal[1])
    for i in range(total):
        angle = omega * dt * i
        v, rate = volume(angle, geo[0], geo[1], geo[2], geo[3], geo[4], geo[5])
        p = m[0] * RT / v
        p1 = m[1] * RT / geo[6]
        p2 = m[2] * RT / geo[7]
        p3 = m[3] * RT / geo[8]
        p4 = m[4] * RT / geo[9]
        # the petal's opening: the gap round its rim, and never more than the port
        gap = port[4] * max(lift, 0.0) * port[5]
        opening = port[1] * gap / math.sqrt(1 + (gap / port[0]) ** 2)
        # the passage in series with the petal: both lose pressure, and the column of gas in the passage has mass. The step is implicit,
        # because the petal's loss changes very fast while the gap is small. mouth is the pressure under the petal
        rho = p / RT
        if opening > 1e-9:
            both = 1 / math.sqrt(1 / opening ** 2 + 1 / port[3] ** 2)
            flow_pass = through(p - p1, flow_pass, 1 / (2 * rho * both * both), inert_p / dt)
            most = 1.2 * abs(nozzle(p, p1, both, T))
            flow_pass = min(max(flow_pass, -most), most)
            mouth = p1 + flow_pass * abs(flow_pass) / (2 * rho * opening * opening)
        else:
            flow_pass = 0.0
            mouth = p
        bleed = nozzle(p1, p, port[6], T)
        plate = nozzle(p1, p2, link[0], T)
        left = nozzle(p2, p3, link[4], T)
        right = nozzle(p1, p4, link[5], T)
        rho2 = p2 / RT
        flow_hose += dt * ((p2 - pa) - link[3] * flow_hose * abs(flow_hose) / (2 * rho2 * link[1] ** 2)) / inert_h
        out_scav = draw[0] * p / RT
        out3 = draw[1] * p3 / RT
        out4 = draw[2] * p4 / RT
        m[0] += dt * (blow - flow_pass + bleed - out_scav)
        m[1] += dt * (flow_pass - bleed + out_scav + out3 + out4 - plate - right)
        m[2] += dt * (plate - flow_hose - left)
        m[3] += dt * (left - out3)
        m[4] += dt * (right - out4)
        # petal: the pressure across it acts on the port while it is shut, and falls as it opens and the drop moves to the passage's mouth
        share = 1 / (1 + (gap / port[0]) ** 2)
        force = (mouth - p1) * petal[2] * share - petal[1] * lift - c * speed
        if lift > petal[3]:
            force -= petal[5] * (lift - petal[3])
        speed += dt * force / petal[0]
        before = lift
        lift += dt * speed
        if lift < 0:
            if i >= first and -speed > seat:
                seat = -speed
            lift = 0.0
            speed = -petal[6] * speed
        if i >= first:
            if lift > peak:
                peak = lift
            if before <= petal[3] < lift and speed > hits:
                hits = speed
            acc += np.array([p, p * rate * omega, flow_pass, abs(flow_pass), out_scav + out3 + out4, plate, abs(plate),
                            flow_hose, abs(flow_hose), left, right, p1, p2, p3, bleed, 1.0 if lift > 1e-5 else 0.0])
            if (i - first) % every == 0:
                out[n] = (angle, p, p1, p2, p3, p4, lift, flow_pass, plate, flow_hose, speed)
                n += 1
    acc /= keep * steps
    return out[:n], acc, np.array([seat, hits, peak])
