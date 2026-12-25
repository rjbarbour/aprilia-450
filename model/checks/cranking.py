# Whether a starter motor can turn the engine over top dead centre, with both decompressors working and with one stuck.
# Reads the engine's sizes from the part files and the pin's lift from decompressor.py. Run:  python3 model/checks/cranking.py
# Every line marked "assumed" is a guess until a motor is chosen: no maker's curve was found. Air leaking past the rings is left out, which makes the pressure too high.
import contextlib, io, json, math, pathlib, re
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import decompressor as dc

CRANK = pathlib.Path(__file__).parents[2] / 'tools/cranktrain'

def teeth(part):
    """The tooth count of each gear drawn in a part, in the order of the file."""
    found = [int(n) for n in re.findall(r'\bgear\((\d+),', dc.text(part))]
    if not found: raise SystemExit(f'no gear found in {part}.part.txt')
    return found

(PINION,), (BIG, SMALL), (DRIVEN,) = teeth('starter'), teeth('starter_idler_a'), teeth('sprag_gear')
POWER = (600, 480, 400)            # W at the motor's shaft: the stand-in in the model; the original's motor (documented, reference data section 2); a small one (assumed)
FREE = 14000                       # motor rpm with no load, at a battery sagging under it: assumed
RATIO, LOSS = (DRIVEN / SMALL) * (BIG / PINION), 0.85          # the single idler between them does not change the ratio; share of torque left after two gear pairs: assumed
HALF = re.search(r'half as much inertia again, which is ([\d,]+) kg mm²', (CRANK / 'twist.md').read_text(encoding='utf-8'))
INERTIA = 2 * int(HALF[1].replace(',', '')) * 1e-6          # kg m2 at the crank
ARMATURE = 1.5e-5                  # kg m2, the motor's own: assumed
DRAG = {'warm': 5., 'cold': 14.}   # N m at the crank against the turning, oil and rings: assumed
FIRE = json.loads((CRANK / 'inputs.json').read_text(encoding='utf-8'))['geometry']['firing_interval']['value']   # degrees from the front cylinder's firing to the rear's
STEP = 0.25                        # crank degrees

def gas_torque(a, p):
    """N m on the crank from one cylinder, a degrees before its top dead centre; positive drives the crank."""
    dV = (dc.volume(a - .01) - dc.volume(a + .01)) / math.radians(.02) * 1e-9          # m3 for each radian that the crank turns
    return (p - dc.P0) * dV

def turn(power, drag, stuck, start):
    """Slowest crank speed over two turns after the first compression, rpm, or None if it stops. stuck: the rear decompressor does nothing."""
    w0 = FREE * 2 * math.pi / 60; stall = 4 * power / w0; w = 0.5
    inertia = INERTIA + ARMATURE * RATIO ** 2
    p, V = [dc.P0] * 2, [None] * 2; slow = 1e9
    for k in range(int(4 * 720 / STEP)):
        angle = start + k * STEP; torque = 0
        for c, off in ((0, 0), (1, FIRE)):
            cyc = (angle - off) % 720          # 0 is top dead centre at the end of compression, 540 is bottom dead centre before it
            a = (-cyc) % 360; a = a if a <= 180 else 360 - a
            Vn = dc.volume(a); closed = cyc > 540 or cyc < 180
            if closed and V[c]:
                p[c] *= (V[c] / Vn) ** dc.N_POLY
                lift = float(np.interp(dc.hold_at - (720 - cyc), dc.crank_off, dc.lift, 0, 0)) if cyc > 540 and not (stuck and c) else 0.
                if lift > 0 and p[c] > dc.P0:
                    T = dc.T0 * (p[c] / dc.P0) ** ((dc.N_POLY - 1) / dc.N_POLY); r = max(dc.P0 / p[c], .528)
                    flow = dc.CD * 2 * math.pi * dc.SEAT_D * lift * 1e-6 * p[c] / math.sqrt(dc.R_GAS * T) * math.sqrt(7 * (r ** (2 / 1.4) - r ** (2.4 / 1.4)))
                    dt = math.radians(STEP) / max(w, .5)
                    p[c] = max(dc.P0, p[c] * max(1 - flow * dt / (p[c] * Vn * 1e-9 / (dc.R_GAS * T)), 0) ** 1.4)
                sign = 1 if cyc < 180 else -1
                torque += sign * abs(gas_torque(a, p[c])) * (1 if p[c] > dc.P0 else -1)
            else: p[c] = dc.P0
            V[c] = Vn
        motor = max(stall * (1 - w * RATIO / w0), 0) * RATIO * LOSS          # the one-way clutch lets the crank run ahead
        e = .5 * inertia * w * w + (torque + motor - drag) * math.radians(STEP)
        if e <= 0: return None
        w = math.sqrt(2 * e / inertia)
        if k * STEP > 720: slow = min(slow, w)
    return slow * 60 / (2 * math.pi)

if __name__ == '__main__':
    print('Starter: slowest crank speed over top dead centre, rpm, from the worst of 16 places to start from. "stops" means that it cannot get over. Calculated from assumed motor figures.')
    print('%-22s %-6s %18s %22s' % ('Motor', 'Engine', 'both decompressors', 'one decompressor stuck'))
    for power in POWER:
        for name, drag in DRAG.items():
            out = []
            for stuck in (False, True):
                v = [turn(power, drag, stuck, s) for s in range(0, 720, 45)]
                stops = sum(q is None for q in v)
                out.append('stops from %d of 16' % stops if stops else '%.0f' % min(v))
            print('%-22s %-6s %18s %22s' % ('%d W, stall %.0f N m' % (power, 4 * power / (FREE * 2 * math.pi / 60) * RATIO * LOSS), name, *out), flush=True)
