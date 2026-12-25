# Is the oil path open from the pump to both rod bearings? Samples points 1 mm apart along the middle of every passage, in order,
# and asks how far each is from the metal of the cases, the crank and the main shells. A point inside metal means a blocked passage.
# Run after a plain build:  python3 model/checks/oilpath.py [project folder]
import pathlib, sys, json, math, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
root = sys.argv[1] if len(sys.argv) > 1 else str(paths.PROJECT)
O = json.load(open(paths.GENERATORS / 'oil.json'))
G = np.array(O['G']); D = np.array(O['D']); foot = np.array(O['foot']); out = np.array(O['out']); px = O['px']; fx = O['feed_x']; TX = O['tx']
GR = np.linalg.norm(G); rad = G / GR; FR = np.linalg.norm(foot)
P3 = lambda x, yz: np.array([x, yz[0], yz[1]])
up = np.array([-42, 45]) / 61.5549
dfoot = np.array([-30, -100]) + 44 * up                      # where the inlet port leaves the tower floor
CO = O['cooler']; inlet = [np.array(p) for p in CO['inlet']]; mouth = CO['valve'][0] - CO['valve'][1]      # x of the gallery's mouth, which the valve closes
RR = [np.array(p) for p in O['relief_return']]
VT = [np.array(p) for p in O['vent']]; CV = O['chest_vent'][:2]; rn = np.array([0] + O['rn']); roof = np.array(O['roof']); shift = np.array([O['outlet_x'] - O['roof'][0], 0, 0])
import re
_c = open(root + '/crank.part.txt').read(); rise = float(re.search(r'param feed_rise: length = ([\d.]+)', _c).group(1))
def _par(name): return float(re.search(r'param %s: length = ([\d.]+)' % name, _c).group(1))
lead = math.radians(float(re.search(r'param pin_lead: angle = ([\d.]+)', _c).group(1)))
throw, mainr, pinr = _par('stroke') / 2, _par('main_d') / 2, _par('pin_d') / 2     # read from the crank, not repeated here
segs = [
 ('pump to dirty gallery, right case', P3(px, (30, -46)), P3(px, D)),
 ('dirty gallery, across the joint, to the cold thermostat valve', P3(px, D), P3(mouth + 1.5, D)),
 ('round the open valve to the inlet port', P3(mouth + 1.5, D), inlet[1] + 0.8 * (inlet[0] - inlet[1])),
 ('inlet port up into the filter tower', inlet[1] + 0.8 * (inlet[0] - inlet[1]), inlet[0] + 2 * P3(0, out)),
 ('out to the oil cooler, past the main feed plug', P3(px, D), np.array(CO['feed'][0])),
 ('back from the oil cooler into the filter tower', np.array(CO['return'][0]), np.array(CO['return'][0]) - 13 * np.array(CO['return'][1])),
 ('tower, round the seat to the middle', P3(TX, dfoot + 8 * out), P3(TX, foot + 8 * out)),
 ('down the middle of the seat to the clean gallery', P3(TX, foot + 8 * out), P3(TX + (fx - TX) * (FR + 5 - GR) / (FR + 5 - 20.5), G)),
 ('left main feed, clean gallery to the bearing bore', P3(TX + (fx - TX) * (FR + 5 - GR) / (FR + 5 - 20.5), G), P3(fx, 22 * rad)),
 ('clean gallery, across the joint', P3(TX, G), P3(-fx, G)),
 ('right main feed, clean gallery to the bearing bore', P3(-fx, G), P3(-fx, 22 * rad)),
 ('right journal to the front rod bearing', np.array([-fx, 0, -mainr + 0.5]), np.array([-10.2, 0, throw + rise])),
 ('front rod bearing, drilling to the crankpin surface', np.array([-10.2, 0, throw + rise]), np.array([-10.2, -(pinr - 0.2) * math.sin(lead), throw + (pinr - 0.2) * math.cos(lead)])),
 ('left journal to the rear rod bearing', np.array([fx, 0, -mainr + 0.5]), np.array([10.2, 0, throw + rise])),
 ('rear rod bearing, drilling to the crankpin surface', np.array([10.2, 0, throw + rise]), np.array([10.2, -(pinr - 0.2) * math.sin(lead), throw + (pinr - 0.2) * math.cos(lead)])),
 ('pressure drilling to the relief valve\'s nose', P3(px, O['relief']), P3(-57.2, O['relief'])),
 ('relief valve\'s cavity down into the tank feed slot', *RR[1:]),
 ('breather, outside to the gearbox', np.array(O['breather']) + 1 * np.array([0] + O['bn']), np.array(O['breather']) - 33 * np.array([0] + O['bn'])),
 ('breather valve port, as far as the petal', P3(VT[-1][0], O['reed'][1:]), P3(O['reed'][0] + 1.9, O['reed'][1:])),
 ('oil tank vent union, outside to the first room', roof - 15 * rn, roof + 1 * rn),
 ('outlet union, second room to outside', roof + shift - 15 * rn, roof + shift + 1 * rn),
 ('vent, first room to the clutch chest', P3(-58, CV), P3(-65.5, CV)),
 ('vent, second room to the alternator chest', P3(58, CV), P3(65.5, CV)),
]
SIDES = {'front': ('front inlet side', "the rear head's drilling"), 'rear': ('rear inlet side', "the rear head's drilling"), 'front_exhaust': ('front exhaust side', "the front head's drilling"), 'rear_exhaust': ('rear exhaust side', "the pipe's eye")}
for which, jet in O['piston_jets'].items():
    side, source = SIDES[which]; way = jet['path'][1:] if which == 'rear_exhaust' else jet['path']; last = len(way) - 2   # the pipe starts inside its hollow screw, which is not a passage of the case
    segs += [('%s jet, %s' % (side, 'through its shank' if k == last else 'from ' + source if k == 0 else 'along the pipe and its drilling'), np.array(a), np.array(b)) for k, (a, b) in enumerate(zip(way, way[1:]))]
rows = []; tag = []
# round the channel behind each main shell, through the shell's hole, and once round the groove in its upper half
a0, a1 = O['feed_turn'] + 360, O['shell_turn']
arc = lambda x, rr, u, v: [np.array([x, rr * math.cos(math.radians(t)), rr * math.sin(math.radians(t))]) for t in np.linspace(u, v, 60)]
routes = [('breather passage, crank chamber to the valve port', [a + (b - a) * t for a, b in zip(VT, VT[1:]) for t in np.linspace(0, 1, 20)])]
for side, x in (('left', fx), ('right', -fx)):
    routes += [('%s channel behind the shell' % side, arc(x, 22, a0, a1)), ('%s shell hole' % side, [P3(x, np.array([math.cos(math.radians(a1)), math.sin(math.radians(a1))]) * q) for q in np.linspace(22, 19.45, 12)]), ('%s groove, upper half' % side, arc(x, 19.4, 4, 176))]
    routes += [('%s journal, straight across' % side, [np.array([x, 0, z]) for z in np.linspace(-mainr + .5, mainr - .5, 40)])]
for i, (n, pts) in enumerate(routes):
    for q in pts: rows.append(q); tag.append(len(segs) + i)
for i, (n, a, b) in enumerate(segs):
    L = np.linalg.norm(b - a)
    for t in np.arange(0, L + 0.01, 1.0): rows.append(a + (b - a) * t / L); tag.append(i)
f = paths.scratch('oilpath.txt'); np.savetxt(f, np.array(rows), fmt='%.3f')
paths.probe(f, root, of='case_left,case_right,crank_train.crank,crank_train.main_shell_left,crank_train.main_shell_right,lube.thermostat,lube.front_piston_jet,lube.rear_piston_jet,lube.front_exhaust_piston_jet,lube.rear_exhaust_piston_jet,lube.jet_pipe,lube.reed_valve,lube.crank_breather_union,lube.tank_vent_union,lube.separator,lube.reed_screw_a,lube.reed_screw_b,lube.relief_valve')
d = np.loadtxt(f + '.out', usecols=0); tag = np.array(tag)
print('least distance from metal along each passage, mm (below 0 means blocked)')
for i, (n, a, b) in enumerate(segs):
    m = tag == i; print('%-62s %5.1f mm long, %3d points, least %6.2f' % (n, np.linalg.norm(b - a), m.sum(), d[m].min()))
for i, (n, pts) in enumerate(routes):
    m = tag == len(segs) + i; print('%-62s %5.1f mm long, %3d points, least %6.2f' % (n, sum(np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])), m.sum(), d[m].min()))
print('blocked points:', int((d < 0).sum()), 'of', len(d))
