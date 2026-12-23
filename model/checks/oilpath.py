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
import re
_c = open(root + '/crank.part.txt').read(); rise = float(re.search(r'param feed_rise: length = ([\d.]+)', _c).group(1))
def _par(name): return float(re.search(r'param %s: length = ([\d.]+)' % name, _c).group(1))
throw, mainr, pinr = _par('stroke') / 2, _par('main_d') / 2, _par('pin_d') / 2     # read from the crank, not repeated here
segs = [
 ('pump to dirty gallery, right case', P3(px, (30, -46)), P3(px, D)),
 ('dirty gallery, across the joint', P3(px, D), P3(TX, D)),
 ('inlet port up into the filter tower', P3(TX, D), P3(TX, dfoot + 2 * out)),
 ('tower, round the seat to the middle', P3(TX, dfoot + 8 * out), P3(TX, foot + 8 * out)),
 ('down the middle of the seat to the clean gallery', P3(TX, foot + 8 * out), P3(TX + (fx - TX) * (FR + 5 - GR) / (FR + 5 - 20.5), G)),
 ('left main feed, clean gallery to the journal', P3(TX + (fx - TX) * (FR + 5 - GR) / (FR + 5 - 20.5), G), P3(fx, 19.6 * rad)),
 ('clean gallery, across the joint', P3(TX, G), P3(-fx, G)),
 ('right main feed, clean gallery to the journal', P3(-fx, G), P3(-fx, 19.6 * rad)),
 ('right journal to the front rod bearing', np.array([-fx, 0, -mainr - 0.5]), np.array([-10.2, 0, throw + rise])),
 ('front rod bearing cross hole', np.array([-10.2, -(pinr ** 2 - rise ** 2) ** 0.5 + 0.2, throw + rise]), np.array([-10.2, (pinr ** 2 - rise ** 2) ** 0.5 - 0.2, throw + rise])),
 ('left journal to the rear rod bearing', np.array([fx, 0, -mainr - 0.5]), np.array([10.2, 0, throw + rise])),
 ('rear rod bearing cross hole', np.array([10.2, -(pinr ** 2 - rise ** 2) ** 0.5 + 0.2, throw + rise]), np.array([10.2, (pinr ** 2 - rise ** 2) ** 0.5 - 0.2, throw + rise])),
 ('relief valve seat to the pressure drilling', np.array([-64, O['relief'][0], O['relief'][1]]), np.array([px, O['relief'][0], O['relief'][1]])),
 ('breather, outside to the gearbox', np.array(O['breather']) + 1 * np.array([0] + O['bn']), np.array(O['breather']) - 33 * np.array([0] + O['bn'])),
 ('vent, crank chamber to gearbox', np.array([3, 55, 20]), np.array([3, 67, 20])),
]
rows = []; tag = []
for i, (n, a, b) in enumerate(segs):
    L = np.linalg.norm(b - a)
    for t in np.arange(0, L + 0.01, 1.0): rows.append(a + (b - a) * t / L); tag.append(i)
f = paths.scratch('oilpath.txt'); np.savetxt(f, np.array(rows), fmt='%.3f')
paths.probe(f, root, of='case_left,case_right,crank_train.crank,crank_train.main_shell_left,crank_train.main_shell_right')
d = np.loadtxt(f + '.out', usecols=0); tag = np.array(tag)
print('least distance from metal along each passage, mm (below 0 means blocked)')
for i, (n, a, b) in enumerate(segs):
    m = tag == i; print('%-52s %5.1f mm long, %3d points, least %6.2f' % (n, np.linalg.norm(b - a), m.sum(), d[m].min()))
print('blocked points:', int((d < 0).sum()), 'of', len(d))
