# The decompressor: how far and when its pin holds the exhaust valves open, what that does to the pressure the starter meets,
# and the engine speeds at which the weight lets go and comes back.
# Reads the shapes from the part files, so it needs no 3D Builds command. Run:  python3 model/checks/decompressor.py
# Friction in the pivot and in the shaft is left out: it raises the speed at which the weight lets go and lowers the one at which it returns.
import json, math, pathlib, re, sys
import numpy as np
MODEL = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(MODEL), str(MODEL / 'generators')]
import paths, camgeom
camgeom.P = str(paths.PROJECT) + '/'

# ---- assumed
STEEL = 7.85e-3                    # g/mm3, documented for plain steels, assumed for these parts
E_WIRE = 206000.0                  # MPa, spring steel
PRELOAD = 3.5                      # N mm, spring torque with the weight swung in
CLEARANCE = 0.20                   # mm at the exhaust valve, middle of the 0.17 to 0.22 documented for the original
CD, N_POLY = 0.6, 1.3              # discharge coefficient of a valve barely open; exponent of compression while cranking
CRANKING = (300, 450, 600)         # crank rpm
P0, T0, R_GAS, GAMMA = 101325.0, 293.0, 287.0, 1.4
RATIO = json.loads((paths.REPO / 'tools/cylinder/inputs.json').read_text(encoding='utf-8'))['engines']['custom']['compression_ratio']['value']

def text(part): return (paths.PROJECT / (part + '.part.txt')).read_text(encoding='utf-8')
def num(src, pattern): return float(re.search(pattern, src).group(1))
def param(src, name): return num(src, r'param %s: \w+ = (-?[\d.]+)' % name)
def point(s): return np.array([float(v) for v in s.split(',')])
P = r'\[(-?[\d.]+, -?[\d.]+)\]'

cam, pin, weight, shaft, spring, rod, crank = (text(n) for n in ('camshaft', 'decomp_lift_pin', 'decomp_weight', 'decomp_shaft', 'decomp_spring', 'rod', 'crank'))
asm = (paths.PROJECT / 'front_cylinder.asm.txt').read_text(encoding='utf-8')
SWING = math.radians(-num(asm, r'let weight_turn = held \* (-?[\d.]+) deg'))
SHAFT_TURN = math.radians(num(asm, r'let shaft_turn = \(1 - held\) \* ([\d.]+) deg'))
PIN_IN = num(asm, r'let pin_in = \(1 - held\) \* (-?[\d.]+)')

# ---- 1. lift against crank angle
BASE_R = camgeom.ex_base()
hold_at, proud, pin_d, tip_r = param(cam, 'hold_at'), param(pin, 'proud'), num(pin, r'circle\(d: ([\d.]+)\)'), num(pin, r'fillet\(edges\(rod.end\), ([\d.]+)\)')
R, H = camgeom.rocker_geom(), camgeom.head_geom()

def outline(tip):
    """The pin's tip and the base circle round it, in the pin's own axes: x along the pin."""
    flat = pin_d / 2 - tip_r
    a = np.linspace(0, math.pi / 2, 40)
    corner = np.stack([tip - tip_r + tip_r * np.cos(a), flat + tip_r * np.sin(a)], 1)
    top = np.stack([np.full(60, tip), np.linspace(0, flat, 60)], 1)
    half = np.concatenate([top, corner])
    c = np.linspace(0, 1.2, 2400)
    return np.concatenate([half, half * [1, -1], np.stack([BASE_R * np.cos(c), BASE_R * np.sin(c)], 1), np.stack([BASE_R * np.cos(c), -BASE_R * np.sin(c)], 1)])

TABLE = np.linspace(-0.2, 2.0, 1101)
CENTRES = camgeom.pad_centre(TABLE, R, H)
REST = camgeom.pad_centre(0.0, R, H); UP = math.atan2(REST[1], REST[0])
def valve_lift(shape, turn):
    """Rocker lift at the valve, before clearance, with the pin turned this far (rad) from pointing at the pad."""
    pts = camgeom.rot(shape, UP + turn)
    lo, hi = 0, len(TABLE) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if np.linalg.norm(pts - CENTRES[m], axis=1).min() < R['pad_r']: lo = m
        else: hi = m
    g = [np.linalg.norm(pts - CENTRES[k], axis=1).min() - R['pad_r'] for k in (lo, hi)]
    return TABLE[lo] - g[0] / (g[1] - g[0]) * (TABLE[hi] - TABLE[lo])

out, inside = outline(BASE_R + proud), BASE_R + proud + PIN_IN
crank_off = np.arange(-60, 60.5, 1.0)                       # crank degrees either side of hold_at
rocker = np.array([valve_lift(out, math.radians(d / 2)) for d in crank_off])
lift = np.clip(rocker - CLEARANCE, 0, None)
opened = crank_off[lift > 0.005]
print('Printed by model/checks/decompressor.py. Every figure is calculated from the model\'s sizes, unless its line says that it is assumed or documented.\n')
print('Lift pin, starting: %.2f mm proud of the %.1f mm base circle. Running: %.2f mm below it' % (proud, BASE_R, BASE_R - inside))
print('Lift at the exhaust valve, before clearance %.2f mm, after %.2f mm of clearance (assumed) %.2f mm' % (rocker.max(), CLEARANCE, lift.max()))
print('Valves held open from %.0f to %.0f crank degrees before top dead centre on the compression stroke' % (hold_at - opened[0], hold_at - opened[-1]))

# ---- 2. pressure the starter meets
BORE, THROW, L = param(text('barrel'), 'bore'), param(crank, 'stroke') / 2, param(rod, 'length')
SEAT_D = num(asm, r'use ex_a_valve = part\("valve.part"[^)]*head_d: ([\d.]+)')
AREA = math.pi / 4 * BORE ** 2; SWEPT = AREA * 2 * THROW; CLEAR = SWEPT / (RATIO - 1)
def volume(before):
    a = math.radians(before); return CLEAR + AREA * (L + THROW - THROW * math.cos(a) - math.sqrt(L * L - (THROW * math.sin(a)) ** 2))
def compress(rpm, held):
    """Highest pressure on the compression stroke, bar absolute, from bottom dead centre, charge at 1 bar."""
    p, V, step = P0, volume(180), 0.05; dt = step / (6 * rpm); peak = p
    for a in np.arange(180 - step, -step / 2, -step):
        Vn = volume(a); p *= (V / Vn) ** N_POLY; V = Vn
        l = float(np.interp(hold_at - a, crank_off, lift, 0, 0)) if held else 0.0
        if l > 0 and p > P0:
            T = T0 * (p / P0) ** ((N_POLY - 1) / N_POLY); r = max(P0 / p, (2 / (GAMMA + 1)) ** (GAMMA / (GAMMA - 1)))
            flow = CD * 2 * math.pi * SEAT_D * l * 1e-6 * p / math.sqrt(R_GAS * T) * math.sqrt(2 * GAMMA / (GAMMA - 1) * (r ** (2 / GAMMA) - r ** ((GAMMA + 1) / GAMMA)))
            p = max(P0, p * (1 - flow * dt / (p * V * 1e-9 / (R_GAS * T))) ** GAMMA)
        peak = max(peak, p)
    return peak / 1e5
shut = compress(450, False)
print('\nHighest pressure while cranking, bar absolute (throttle open, no leakage, bore %.0f mm, stroke %.1f mm, ratio %.1f):' % (BORE, 2 * THROW, RATIO))
print('  without the decompressor %.1f' % shut)
for rpm in CRANKING: print('  with it, at %d rpm %.1f' % (rpm, compress(rpm, True)))

# ---- 3. the weight. Axes as drawn: the camshaft's axis at the origin, the pivot at (0, d)
ro, ri, thick = (param(weight, k) for k in ('outer_r', 'inner_r', 'thick'))
d = num(weight, r'frame pivot = place\(origin: \[0, 0, ([\d.]+)\]')
edge = re.search(r'rect\((\d+), \d+, center: \[([\d.]+), 0\]\)', weight); x_from = float(edge.group(2)) - float(edge.group(1)) / 2
boss = num(weight, r'circle\(r: ([\d.]+), center: \[0, 12\]\)')
lug = re.search(r'\+ circle\(r: ([\d.]+), center: \[([\d.]+, -[\d.]+)\]\)', weight)           # round the pin that drives the shaft
lug_r, lug = float(lug.group(1)), point(lug.group(2))
slot = [point(s) for s in re.search(r'stroke\(%s, arc\(%s' % (P, P), weight).groups()]; slot_w = num(weight, r'width: ([\d.]+)\)')
hole = num(weight, r'- circle\(d: ([\d.]+), center: \[0, 12\]\)')
g = np.arange(-25, 25, 0.05) + 0.025; X, Y = np.meshgrid(g, g); r = np.hypot(X, Y); from_pivot = np.hypot(X, Y - d)
solid = ((r < ro) & (r > ri) & (X > x_from)) | (from_pivot < boss) | (np.hypot(X - lug[0], Y - lug[1]) < lug_r)
rho = np.hypot(slot[0][0], slot[0][1] - d); ang = np.arctan2(Y - d, X); a0, a1 = sorted(math.atan2(s[1] - d, s[0]) for s in slot)
solid &= ~((abs(from_pivot - rho) < slot_w / 2) & (ang > a0) & (ang < a1)) & (from_pivot > hole / 2)
for s in slot: solid &= np.hypot(X - s[0], Y - s[1]) > slot_w / 2
mass = solid.sum() * 0.05 ** 2 * thick * STEEL; c = np.array([X[solid].mean(), Y[solid].mean()])
drive = math.pi / 4 * 9 * 3 * STEEL; c = (c * mass + lug * drive) / (mass + drive); mass += drive
arm = c - [0, d]
def pull(b):
    """Torque per (rad/s)^2 that swings the weight out, g mm2, with the weight turned by b from its drawn, outer position."""
    x = math.cos(b) * arm[0] - math.sin(b) * arm[1]; return mass * d * x
gravity = mass * 1e-3 * 9.81 * np.hypot(*arm)
wire, mean, turns = (num(spring, p) for p in (r'([\d.]+) mm wire', r'([\d.]+) mm mean diameter', r'([\d.]+) turns"'))
rate = E_WIRE * wire ** 4 / (10.8 * mean * turns) / 360                                                       # N mm per degree
# the lift pin is thrown out too. Swung in, the stud stands straight behind it and takes the load; swung out, it turns the weight back a little
pin_mass = math.pi / 4 * pin_d ** 2 * 14 * STEEL; stud = param(shaft, 'throw')
drag = pin_mass * (inside - 8) * stud * math.sin(SHAFT_TURN) * SHAFT_TURN / SWING
def rpm(torque, k): return 2 * 60 / (2 * math.pi) * math.sqrt(max(torque, 0) / 1e3 / (k * 1e-9))               # crank rpm, twice the camshaft's
inn, outp, back = pull(-SWING), pull(0) - drag, PRELOAD + rate * math.degrees(SWING)
print('\nWeight: %.1f g, swings %.1f degrees; pull %.0f g mm2 swung in, %.0f swung out (less %.0f for the lift pin)' % (mass, math.degrees(SWING), inn, pull(0), drag))
print('Gravity %.1f N mm at most; spring %.1f N mm swung in (assumed), rate %.2f N mm per degree, %.1f N mm swung out' % (gravity, PRELOAD, rate, back))
print('Lets go at %.0f crank rpm without gravity; gravity can start it moving from %.0f' % (rpm(PRELOAD, inn), rpm(PRELOAD - gravity, inn)))
print("Lets go at any camshaft angle above %.0f; comes back at %.0f, between %.0f and %.0f with gravity" % (rpm(PRELOAD + gravity, inn), rpm(back, outp), rpm(back - gravity, outp), rpm(back + gravity, outp)))
print('Idle is 1,800 to 2,000 rpm (documented for the original)')
