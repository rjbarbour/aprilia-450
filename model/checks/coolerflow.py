# How much pressure the oil loses on its way round the oil cooler, and what its own length holds. Reads the sizes from the part files and oil.json.
# Pipe friction and a loss at each change of bore, and the core's own loss from its maker's graphs.
# Run:  python3 model/checks/coolerflow.py [project folder]          no build needed
import json, math, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else paths.PROJECT)
text = lambda part: (root / (part + '.part.txt')).read_text()
def num(part, pattern): return float(re.search(pattern, text(part)).group(1))
oil = json.loads((paths.GENERATORS / 'oil.json').read_text()); feed = oil['cooler']['feed'][0]
DENSITY, VISCOSITY = 830.0, 0.012          # kg/m3 and Pa s: a 10W-60 oil at about 110 C (recalled)
LOSS = 1.5                                 # velocity heads lost through each fitting, in and out together (recalled)
# The relief valve stands before the cooler, so only the oil that the engine takes goes this way: about 9.7 and 9.9 l/min (calculated with the sums of tools/budgets)
FLOWS = (('steady 70 mph', 9.7), ('9,000 rpm, full throttle', 9.9))

# Read off the maker's graphs for oil of 20 mm2/s, which is thicker than the hot oil here (documented, https://www.s-v-c.co.uk/m/help_and_instructions/Setrab-ProLine-STD-performance-graphs.pdf)
TUBES = ((0.0, 0.0), (0.5, 2.7), (1.0, 5.2))          # l/min through each tube of a series 1 core, and kPa
PORTS = (10.0, 3.5)                                   # l/min, and kPa in the two connections, at a bore of 10 mm. The ports' own bore is 11 mm, so this is a little high

def hose(name):
    s = text(name); p = [[float(v) for v in q.split(',')] for q in re.findall(r'\[([-\d., ]+)\]', re.search(r'along: \[(.*)\], d:', s).group(1))]
    d, wall = (float(re.search(k + r': ([\d.]+)', s[s.index('tube('):]).group(1)) for k in (r'\bd', 'wall'))
    return sum(math.dist(a, b) for a, b in zip(p, p[1:])), d - 2 * wall
drilling = num('case_right', r'pressure = cut\(along: .*\], d: ([\d.]+)\)'); reach = math.dist(feed[1:], oil['D'])
spigot = float(re.search(r'use cooler_return_union = part\("oil_spigot.part".*bore: ([\d.]+)', (root / 'lubrication.asm.txt').read_text()).group(1))
elbow45 = 2 * num('oil_elbow_45', r'stem = polygon\(\[\[([\d.]+),'); elbow = 2 * num('cooler_elbow', r'stem = polygon\(\[\[([\d.]+),')
elbow_out = num('cooler_elbow', r'way = cut\(.*\], d: ([\d.]+)\)')
(li, bi), (lo, bo) = hose('cooler_hose_in'), hose('cooler_hose_out')
way = [('drilling on from the main gallery', drilling, reach, 1), ('45 degree union', elbow45, 40, 1), ('hose to the cooler', bi, li, 0), ('two elbows, the part in the port', elbow, 2 * num('cooler_elbow', r'param rise: length = ([\d.]+)'), 0), ('two elbows, the turn and the tail', elbow_out, 2 * num('cooler_elbow', r'param reach: length = ([\d.]+)'), 2),
       ('hose from the cooler', bo, lo, 0), ('union on the filter tower', spigot, 45, 1)]
print('Pressure lost on the way round the cooler, kPa, with the core. Calculated, the core from its maker\'s graphs')
print('%-36s %8s %8s %s' % ('', 'bore, mm', 'long, mm', ''.join('%26s' % n for n, _ in FLOWS)))
total = [0.0] * len(FLOWS)
for name, bore, long, fittings in way:
    line = []
    for k, (_, litres) in enumerate(FLOWS):
        v = litres / 60000 / (math.pi / 4 * (bore / 1000) ** 2); re_ = DENSITY * v * bore / 1000 / VISCOSITY
        f = 64 / re_ if re_ < 2300 else 0.316 / re_ ** 0.25
        lost = (f * long / bore + LOSS * fittings) * DENSITY * v * v / 2000; total[k] += lost; line.append(lost)
    print('%-36s %8.1f %8.0f %s' % (name, bore, long, ''.join('%26.1f' % x for x in line)))
tubes = int(re.search(r'(\d+) rows', text('oil_cooler')).group(1))
def in_tubes(litres):
    each = litres / tubes; (a, low), (b, high) = next(pair for pair in zip(TUBES, TUBES[1:]) if each <= pair[1][0])
    return low + (high - low) * (each - a) / (b - a)
for name, loss in (("the core's two ports", lambda litres: PORTS[1] * (litres / PORTS[0]) ** 2), ("the core's %d tubes" % tubes, in_tubes)):
    line = [loss(litres) for _, litres in FLOWS]; total = [a + b for a, b in zip(total, line)]
    print('%-54s %s' % (name, ''.join('%26.1f' % x for x in line)))
print('%-54s %s' % ('total', ''.join('%26.1f' % x for x in total)))
print('oil held by the two hoses: %.0f ml' % (sum(l * math.pi / 4 * b * b for l, b in ((li, bi), (lo, bo))) / 1000))
