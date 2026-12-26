# Whether the starter motor can turn the engine over top dead centre, with both decompressors working and with one stuck.
# Reads the engine's sizes from the part files and the lift pin's work from decompressor.py. Run:  python3 model/checks/cranking.py  (about a minute)
# It steps through time, so a motor that is held still by the gas keeps pushing while the gas leaks past the rings.
# Every line marked "assumed" is a guess: nobody has measured how hard this engine is to turn, and no maker publishes a curve for the chosen motor.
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
RATIO, LOSS = (DRIVEN / SMALL) * (BIG / PINION), 0.85          # the single idler between them does not change the ratio; share of torque left after two gear pairs: assumed
# One maker of a 0.25 kW motorcycle starter publishes its curve: at least 0.44 N m held still at 7.2 V, 0.21 N m at 9,000 rpm at 10 V and 16,000 rpm free (documented,
# http://vps2.allproducts.com/traffic/gallon/10-gy-801.html). A straight line through these gives 185 W at its best speed, 0.74 of the power on the label. Motors here are scaled from it
FREE, SHARE = 16000, 0.74
CASES = (                          # label, W on the motor's label, ratio. 480 W is documented for the Yamaha WR450F (https://www.manualslib.mx/manual/79904) and the original engine
    ('480 W, gears as drawn', 480, RATIO),
    ('The same, if the motor gives all of its 480 W', 480 / SHARE, RATIO),
    ('480 W, 10/54 made 11/53', 480, 53 / 11 * 57 / 9), ('480 W, a higher ratio', 480, 42.),
    ('480 W, gears before #209', 480, 53 / 11 * 60 / 12),
    ('600 W, gears before #209', 600, 53 / 11 * 60 / 12))
ARMATURE = 1.5e-5                  # kg m2, the motor's own: assumed
HALF = re.search(r'half as much inertia again, which is ([\d,]+) kg mm²', (CRANK / 'twist.md').read_text(encoding='utf-8'))
INERTIA = 2 * int(HALF[1].replace(',', '')) * 1e-6          # kg m2 at the crank
DRAG = {'warm': 5., 'cold': 14., 'very cold': 18.}          # N m at the crank against the turning, oil and rings: assumed
LEAK = 0.2                         # mm2, a hole that lets out as much gas as one cylinder's rings do: assumed
FIRE = json.loads((CRANK / 'inputs.json').read_text(encoding='utf-8'))['geometry']['firing_interval']['value']   # degrees from the front cylinder's firing to the rear's
STARTS, STEP, LAST = 16, 1e-4, 6.  # places to start from in two turns; s; s, the longest that the original's starter may run (documented, technical note 027-2006)

def flow(p, T):
    """kg/s through 1 m2 from a cylinder at p, or into it when p is below the outside pressure."""
    up, down = np.maximum(p, dc.P0), np.minimum(p, dc.P0); r = np.maximum(down / up, .528)
    return np.sign(p - dc.P0) * up / np.sqrt(dc.R_GAS * T) * np.sqrt(np.maximum(7 * (r ** (2 / 1.4) - r ** (2.4 / 1.4)), 0))

def stall(power): return 4 * SHARE * power / (FREE * math.pi / 30)          # N m at the motor's shaft, held still

def turn(power, drag, ratio=RATIO, leak=LEAK, stuck=False):
    """(places from which the crank makes three turns, the longest time for two turns in s, the slowest speed in the third turn in rpm). stuck: the rear decompressor does nothing."""
    grid = np.radians(np.arange(0, 720.5, .5)); a = np.minimum(grid % (2 * np.pi), 2 * np.pi - grid % (2 * np.pi))
    volume = np.array([dc.volume(math.degrees(x)) for x in a]) * 1e-9; slope = np.gradient(volume, grid)
    start = np.arange(STARTS) * 720. / STARTS; at, w = start.copy(), np.zeros(STARTS); off = np.array([[0.], [FIRE]])
    where = lambda: (at - off) % 720          # 0 is top dead centre at the end of compression
    look = lambda table, c: np.interp(c, np.degrees(grid), table)
    c = where(); V = look(volume, c); p = np.full(V.shape, dc.P0); w0 = FREE * math.pi / 30; inertia = INERTIA + ARMATURE * ratio ** 2
    two, slow = np.full(STARTS, np.nan), np.full(STARTS, np.inf); ended = np.zeros(STARTS, bool)
    for k in range(int(LAST / STEP)):
        shut = (c > 540) | (c < 180)          # both valves shut, apart from the decompressor: from bottom dead centre to bottom dead centre
        lift = np.where(c > 540, np.interp(dc.hold_at - (720 - c), dc.crank_off, dc.lift, 0, 0), 0.)
        if stuck: lift[1] = 0
        hole = (leak + dc.CD * 2 * math.pi * dc.SEAT_D * lift) * 1e-6; T = dc.T0 * np.maximum(p / dc.P0, .2) ** ((dc.N_POLY - 1) / dc.N_POLY)
        gas = ((p - dc.P0) * look(slope, c) * shut).sum(0)
        motor = np.maximum(stall(power) * (1 - w * ratio / w0), 0) * ratio * LOSS          # the one-way clutch lets the crank run ahead
        push = gas + motor
        w = np.maximum(w + np.where(w > 0, push - drag, np.maximum(push - drag, 0)) / inertia * STEP, 0)          # taken not to run back while it waits
        at = at + np.degrees(w) * STEP; c = where(); Vn = look(volume, c)
        lost = flow(p, T) * hole * STEP * dc.R_GAS * T / (np.maximum(p, 1e3) * Vn)
        p = np.where((c > 540) | (c < 180), p * (V / Vn) ** dc.N_POLY * (1 - dc.N_POLY * lost), dc.P0); V = Vn
        turned = at - start; third = (turned > 720) & (turned < 1080); slow = np.where(third, np.minimum(slow, w), slow)
        two = np.where(np.isnan(two) & (turned >= 720), k * STEP, two); ended |= turned >= 1080
        if ended.all(): break
    return int(ended.sum()), float(np.nanmax(two)) if ended.any() else math.nan, float(slow[ended].min()) * 30 / math.pi if ended.any() else 0.

def say(result):
    count, time, slowest = result
    return 'never turns over' if not count else ('%d of 16, ' % count if count < STARTS else '') + ('%.0f rpm, %.1f s' % (slowest, time) if slowest >= 1 else 'stops, then goes on, %.1f s' % time)

if __name__ == '__main__':
    print('Printed by model/checks/cranking.py. Calculated; the drag, the leak past the rings and the motor\'s curve are assumed or scaled, as the script says.')
    print('Each cell: slowest crank speed in the third turn, and the longest time for the first two turns, from the worst of %d places to start from.\n' % STARTS)
    print('| Motor and gears | Torque at the crank, held still | ' + ' | '.join('%s, %.0f N m of drag' % (n.capitalize(), d) for n, d in DRAG.items()) + ' | Warm, one decompressor stuck |\n|' + '---|' * (len(DRAG) + 3))
    for name, power, ratio in CASES:
        out = [turn(power, d, ratio) for d in DRAG.values()] + [turn(power, DRAG['warm'], ratio, stuck=True)]
        print('| %s, %.1f to 1 | %.0f N m | ' % (name, ratio, stall(power) * ratio * LOSS) + ' | '.join(map(say, out)) + ' |', flush=True)
    print('\nThe drag of %.0f N m is a mean pressure on the pistons of %.1f bar.' % (DRAG['cold'], 4 * math.pi * DRAG['cold'] / (2 * dc.SWEPT * 1e-9) / 1e5))
