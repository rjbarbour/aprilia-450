# The clutch's torque capacity, its springs, the travel and pull of its release, and its drag. Reads the sizes from the part files.
# Run:  python3 model/checks/clutch.py [project folder]          no build needed
import json, math, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else paths.PROJECT)
text = {p: (root / (p + '.part.txt')).read_text() for p in ('clutch_spring', 'clutch_hub', 'clutch_pack', 'pressure_plate', 'release_piece', 'release_shaft', 'lifter_plate', 'clutch_basket', 'release_bearing')}
def num(part, pattern): return float(re.search(pattern, text[part]).group(1))
def param(part, name): return num(part, r'param %s: \w+ = ([\d.]+)' % name)

FACES = 16               # eight friction plates, as in the original (documented, docs/reference/engine-reference-data.md, section 3)
OILS = (('low-friction oil', 0.106, 0.094), ('high-friction oil', 0.152, 0.132))   # static and sliding, after 1,000 engagements: JASO reference oils B-16 and A-16 (documented, patent US 12,448,583 B, tables 2 and 3)
LAND = 0.75              # share of the lining that is not groove (assumed)
SHEAR, WEAR = 79300.0, 1.0      # MPa, spring steel (recalled); mm of wear the plate pack is allowed (calculated from the original's limits, reference data section 10)
NEED, ASK = 122.0, 180.0        # N m at the clutch: the engine's most torque at 48 N m, and the capacity to ask for (docs/design-basis.md, section 10)
LEVER, CABLE = 5.5, 0.80        # handlebar lever ratio and cable efficiency (assumed)
REST = math.radians(28)         # where the arm rests, set by the cable's adjuster (chosen)
NOSE_MU = 0.10                  # hardened steel on hardened steel in engine oil (assumed)

wire, coil, turns, free, fitted, lift = (param('clutch_spring', k) for k in ('wire', 'coil_d', 'coils', 'free', 'installed', 'lift'))
count = int(re.search(r'post_plan on yz\([-\d.]+\) \{ p = spin\(.*count: (\d+)\)', text['pressure_plate']).group(1))
r_out = num('clutch_hub', r'flange = circle\(d: ([\d.]+)\)') / 2
r_in = num('clutch_hub', r'rect\([\d.]+, [\d.]+, center: \[([\d.]+)') + num('clutch_hub', r'splines = spin\(rect\(([\d.]+)') / 2 + 1.6      # the lining starts just outside the hub's splines (assumed)
rate = SHEAR * wire ** 4 / (8 * coil ** 3 * turns); index = coil / wire; wahl = (4 * index - 1) / (4 * index - 4) + 0.615 / index
def load(length): return rate * (free - length)
def stress(length): return 8 * load(length) * coil * wahl / (math.pi * wire ** 3)
solid = (turns + 2) * wire
mean = 2 / 3 * (r_out ** 3 - r_in ** 3) / (r_out ** 2 - r_in ** 2); area = math.pi * (r_out ** 2 - r_in ** 2) * LAND
new, worn, open_ = count * load(fitted), count * load(fitted + WEAR), count * load(fitted - lift)
print('Clutch of the custom engine. Calculated from the drawn stand-in clutch, whose sizes are assumed\n')
print('Springs, %d of them: %.1f N/mm each, %.0f N new, %.0f N on plates worn by %.0f mm, %.0f N released' % (count, rate, load(fitted), load(fitted + WEAR), WEAR, load(fitted - lift)))
print('  shear stress released %.0f MPa; solid at %.1f mm against %.1f mm released' % (stress(fitted - lift), solid, fitted - lift))
print('Lining %.1f to %.1f mm radius, %d faces, mean friction radius %.1f mm, pressure on the lining %.2f MPa\n' % (r_in, r_out, FACES, mean, new / area))
print('%-20s %10s %10s %12s %12s %14s' % ('Torque, N m', 'static', 'sliding', 'new, holds', 'worn, holds', 'worn, slipping'))
for name, static, sliding in OILS:
    t = [mu * f * FACES * mean / 1000 for mu, f in ((static, new), (static, worn), (sliding, worn))]
    print('%-20s %10.3f %10.3f %12.0f %12.0f %14.0f' % (name, static, sliding, *t))
print('Needed: %.0f N m to carry the engine, %.0f with the margin asked for\n' % (NEED, ASK))

reach = param('release_piece', 'end'); arm, nose, off = (param('release_shaft', k) for k in ('arm', 'nose_r', 'nose_off')); r = num('release_shaft', r'body = circle\(d: ([\d.]+)\)') / 2
seat = num('lifter_plate', r'bearing_seat = place\(origin: \[(-[\d.]+)'); thick = num('release_bearing', r'extrude\(plan, ([\d.]+)\)')
cover = (root / 'right_cover.part.txt').read_text(); axis = float(re.search(r'let release_x = (-[\d.]+)', cover).group(1))
aside = float(re.search(r'let release_aside = ([\d.]+)', cover).group(1))       # the shaft's axis stands this far to one side of the clutch's axis
blade = (seat - thick - reach) - axis                   # the shaft's axis to the blade's end, plates new and engaged
def angle(x): return math.asin((nose - x) / off)        # the nose reaches x from the shaft's axis, towards the engine, at this angle of the shaft
gap = blade - (nose - off * math.sin(REST))
print('Release: the blade stops %.2f mm short of the nose with the arm at rest at %.0f degrees, on new plates' % (gap, math.degrees(REST)))
for name, x, f0 in (('new plates', blade, new), ('worn plates', blade - WEAR, worn)):
    a, b = angle(x), angle(x + lift); pull = max((f0 + count * rate * lift * k / 100) * off * math.cos(angle(x + lift * k / 100)) / arm for k in range(101))
    print('  %-12s shaft turns from %.1f to %.1f degrees for %.1f mm of lift, cable moves %.1f mm, most cable pull %.0f N, %.0f N at the lever' % (name, math.degrees(a), math.degrees(b), lift, arm * 2 * math.sin((a - b) / 2), pull, pull / LEVER / CABLE))
    print('  %-12s the nose touches the blade from %.2f to %.2f mm off the clutch\'s axis, and up to %.2f mm from the shaft\'s axis, whose radius is %.1f' % ('', off * math.cos(a) - aside, off * math.cos(b) - aside, max(math.hypot(off * math.cos(t), nose - off * math.sin(t)) for t in (a, b)), r))
length = num('release_piece', r'blade = extrude\(blade_plan, ([\d.]+)\)')
print('  new plates released: the nose presses with %.0f N on the blade\'s flat end, which is square to the clutch\'s axis. Only friction pushes the piece sideways: up to %.0f N at a coefficient of %.2f' % (open_, open_ * NOSE_MU, NOSE_MU))
print('  line contact between nose and blade: %.0f MPa (both hardened; limit not sourced)' % (0.418 * math.sqrt(open_ * 206000 / (length * nose))))
one, other = (math.radians(num('release_shaft', p)) for p in (r'tip_x - 14 \* sin\((\d+) deg', r'tip_x - 8 \* sin\((\d+) deg'))      # the shaft at the notch: a round bar cut by two flats that meet at the nose
step = 0.02; grid = [(k + .5) * step - r for k in range(round(2 * r / step))]; turn = angle(blade + lift)
def solid_at(x, y):
    if math.hypot(x, y) > r: return False
    inside = x * math.cos(one) - (y - off) * math.sin(one) <= nose and x * math.cos(other) + (y - off) * math.sin(other) <= nose
    return inside and not (abs(math.atan2(y - off, x)) < 1.2 and -one < math.atan2(y - off, x) < other and math.hypot(x, y - off) > nose)
cells = [(x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)) for x in grid for y in grid if solid_at(x, y)]      # turned to where the clutch is released
n = len(cells); xc, yc = sum(x for x, _ in cells) / n, sum(y for _, y in cells) / n; da = step * step
ixx, iyy, ixy = sum((x - xc) ** 2 for x, _ in cells) * da, sum((y - yc) ** 2 for _, y in cells) * da, sum((x - xc) * (y - yc) for x, y in cells) * da
def along(name): y, z = map(float, (v.replace(' ', '') for v in re.search(name + r' = place\(origin: \[release_x, release_y ([-+] [\d.]+), release_z ([-+] [\d.]+)', cover).groups())); return math.copysign(math.hypot(y, z), z)
below, above = -along('release_foot_seat'), along('release_bush_seat')
moment = open_ * (below * above / (below + above) - length / 8)
bend = max(abs(moment * ((x - xc) * iyy - (y - yc) * ixy) / (ixx * iyy - ixy ** 2)) for x, y in cells)
print('  bending stress in the shaft at the notch: %.0f MPa. Supports %.1f mm below and %.1f mm above the blade; the bush carries %.0f N' % (bend, below, above, open_ * below / (below + above)))
print('\nThe release pushes the input shaft toward the left bearing, 6303. Path: hub, thrust washer, basket sleeve, spacer, clutch-side bearing\'s inner ring, shaft, left bearing, left case half')
C, C0, F0, SHARE, LIFE = 14300.0, 6550.0, 12.0, 0.03, 500     # N, 6303 (documented, https://uk.rs-online.com/web/p/ball-bearings/2868202); SKF's factor f0 (recalled); share of riding time with the clutch pulled in, and the life aimed at in hours (assumed)
TABLE = ((3.45, 1.15), (5.17, 1.04), (6.89, 1.00))            # f0 Fa / C0 and the axial factor Y, normal clearance (documented, SKF deep groove ball bearing table, https://bepltd.com/cdn/shop/files/SKF-DGBB.pdf)
at = F0 * open_ / C0; (a0, y0), (a1, y1) = next(pair for pair in zip(TABLE, TABLE[1:]) if pair[0][0] <= at <= pair[1][0]); axial = y0 + (y1 - y0) * (at - a0) / (a1 - a0)
print('  push %.0f N, limit for a steady axial load %.0f N (half of the static rating of %.0f N, documented for the 6200 and 6300 series, https://docs.rs-online.com/3dfa/0900766b8155d5af.pdf): %.0f%% of it' % (open_, C0 / 2, C0, 100 * open_ / (C0 / 2)))
print('  static safety factor %.1f (static rating over half of the axial load, no radial load while the clutch is pulled in)' % (C0 / (open_ / 2)))
hours = (C / (axial * open_)) ** 3 * 1e6 / (60 * 9000 * 22 / 56)
print('  life with the clutch held in at 9,000 rpm of the crank %.0f h. With the clutch in for %.0f%% of %d h (assumed), that uses %.0f%% of the bearing\'s life' % (hours, SHARE * 100, LIFE, 100 * SHARE * LIFE / hours))
seat = json.load(open(paths.GENERATORS.parent / 'shared.json'))['dimensions']['input_left_d']['value']
face = math.pi / 4 * (seat ** 2 - 30 ** 2)                     # mm2, the floor of the left bearing's seat outside its 30 mm relief (the relief's size is from the drawing)
print('  pressure on the floor of the left bearing\'s seat %.1f MPa' % (open_ / face))
print('\nPlate gap when released, if shared evenly: %.3f mm a face' % (lift / FACES))
for name, eta in (('oil at 90 C', 0.017), ('oil at 20 C', 0.30)):      # Pa s, 10W-60 (recalled)
    w = 1900 * 2 * math.pi / 60 * 22 / 56
    print('  drag at a 1,900 rpm idle with the gaps full of %s: up to %.1f N m' % (name, eta * w * (mean / 1000) ** 2 * area / LAND * 1e-6 * FACES / (lift / FACES / 1000)))
