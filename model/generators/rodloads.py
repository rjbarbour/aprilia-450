# Loads on the rod and cap for the stress tests, from the masses in the model. Writes the five test files beside the model, and to the scratch folder
# loads.json and a trial copy of the model, whole-rod, in which the rod is one piece and has its own two tests.
# Run:  python3 model/generators/rodloads.py [rod-ring allowance] [cap-ring allowance]   (defaults: none for the rod, 0.59 for the cap, as in the recorded tests)
import pathlib, shutil, numpy as np, math, json, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
ring_rod = float(sys.argv[1]) if len(sys.argv) > 1 else None
ring_cap = float(sys.argv[2]) if len(sys.argv) > 2 else 0.59   # recorded allowance: see criteria.md, criterion 4. Without it the cap tests read too strong
P = str(paths.PROJECT) + '/'; TRIAL = paths.SCRATCH / 'whole-rod'; shutil.copytree(P, TRIAL, dirs_exist_ok=True)
crank = open(P + 'crank.part.txt').read(); rod = open(P + 'rod.part.txt').read(); barrel = open(P + 'barrel.part.txt').read()
stroke = float(re.search(r'param stroke: length = ([\d.]+)', crank).group(1)); length = float(re.search(r'param length: length = ([\d.]+)', rod).group(1))
bore = float(re.search(r'param bore: length = ([\d.]+)', barrel).group(1))
step = 1.0
xs = np.arange(-9.8 + step/2, 9.8, step); ys = np.arange(-32 + step/2, 32, step); zs = np.arange(-34 + step/2, 124, step)
gx, gy, gz = np.meshgrid(xs, ys, zs, indexing='ij')
f = paths.scratch('rodcg.txt'); np.savetxt(f, np.c_[gx.ravel(), gy.ravel(), gz.ravel()], fmt='%.2f')
paths.probe(f, P, '--only', 'rod.part')
m_rod = float(re.search(r'1 body, ([\d.]+) g', paths.cad(P, '--only', 'rod.part')).group(1)) / 1000
d = np.loadtxt(f + '.out', usecols=0).reshape(gx.shape); zc = float(gz[d < 0].mean())
bodies = paths.cad(P)
def grams(name): return float(re.search(r'"crank_train\.front_%s": .*?([\d.]+) g' % name, bodies).group(1))
m_pg = sum(grams(n) for n in ('piston', 'pin', 'ring_top', 'ring_second', 'ring_oil', 'clip_a', 'clip_b')) / 1000
m_sh = grams('rod_shell') / 2000
r = stroke / 2000; l = length / 1000; lam = r / l
m_rr = m_rod * zc / length; m_rb = m_rod - m_rr
PMAX = 8.0   # MPa, assumed peak cylinder pressure
dep = ["crank_train.front_piston", "crank_train.front_pin", "crank_train.crank"]
def allow(extra):
    a = [{"name": "repeated every revolution", "strength": 0.33}]
    if extra: a.append({"name": "rod and cap flex as one ring", "strength": extra})
    return a
rep = {}
for n, tag in ((9000, '9,000'), (10500, '10,500')):
    w = n * 2 * math.pi / 60; rw = r * w * w; ap = rw * (1 + lam)
    fs = round((m_pg + m_rr) * ap); fb = round((m_rb + m_sh) * rw); F = fs + fb
    rep[n] = dict(piston_accel_m_s2=round(ap), crankpin_accel_m_s2=round(rw), small_end_N=fs, big_end_mass_N=fb, cap_N=F)
    json.dump({"title": "Rod pull %s rpm" % tag, "format": "2.0", "target": 1.5, "down": [0, 0, 0], "body": "crank_train.front_rod", "dependsOn": dep, "allowances": allow(ring_rod),
               "clamps": [{"name": "Thread A", "faces": [[0, 25.5, 12]]}, {"name": "Thread B", "faces": [[0, -25.5, 12]]}],
               "forces": [{"name": "Piston and pin", "faces": [[0, 0, length]], "newtons": [0, 0, fs]}, {"name": "Big-end mass", "faces": [[0, 0, 19]], "newtons": [0, 0, fb]}]}, open(P + 'rod_pull_%d.test.txt' % n, 'w'))
    json.dump({"title": "Cap pull %s rpm" % tag, "format": "2.0", "target": 1.5, "down": [0, 0, 0], "body": "crank_train.front_cap", "dependsOn": dep + ["crank_train.front_rod"], "allowances": allow(ring_cap),
               "clamps": [{"name": "Joint face A", "faces": [[6, 27, 0]]}, {"name": "Joint face B", "faces": [[6, -27, 0]]}],
               "forces": [{"name": "Crankpin", "faces": [[0, 0, -19]], "newtons": [0, 0, -F]}]}, open(P + 'cap_pull_%d.test.txt' % n, 'w'))
    json.dump({"title": "Whole rod %s" % n, "format": "2.0", "target": 1.5, "down": [0, 0, 0], "body": "crank_train.front_rod", "dependsOn": [], "allowances": allow(None),
               "clamps": [{"name": "Held", "faces": [[0, 31.5, 5]]}],
               "forces": [{"name": "Crankpin", "faces": [[0, 0, 0]], "newtons": [0, 0, -F], "supports": False}, {"name": "Piston and pin", "faces": [[0, 0, length]], "newtons": [0, 0, fs], "supports": True},
                          {"name": "Big-end mass", "faces": [[0, 25.5, 12]], "newtons": [0, 0, fb / 2], "supports": False}, {"name": "Big-end mass B", "faces": [[0, -25.5, 12]], "newtons": [0, 0, fb / 2], "supports": False}]},
              open(TRIAL / ('whole_%d.test.txt' % n), 'w'))
g = round(PMAX * math.pi / 4 * bore ** 2)
json.dump({"title": "Rod firing load", "format": "2.0", "target": 1.5, "down": [0, 0, 0], "body": "crank_train.front_rod", "dependsOn": ["crank_train.front_piston"],
           "allowances": [{"name": "repeated, compression", "strength": 0.5}],
           "clamps": [{"name": "Crankpin", "faces": [[0, 0, 19]]}], "forces": [{"name": "Gas load", "faces": [[0, 0, length]], "newtons": [0, 0, -g]}]}, open(P + 'rod_firing.test.txt', 'w'))
rep['masses_g'] = dict(piston_pin_rings_clips=round(m_pg * 1000, 2), rod_half=round(m_rod * 1000, 1), rod_half_centre_from_big_end_mm=round(zc, 2), rod_half_reciprocating_share=round(m_rr * 1000, 1), rod_half_rotating_share=round(m_rb * 1000, 1), upper_shell_half=round(m_sh * 1000, 2))
rep['geometry_mm'] = dict(stroke=stroke, rod_length=length, bore=bore); rep['gas_load_N'] = g; rep['assumed_peak_pressure_MPa'] = PMAX
json.dump(rep, open(paths.scratch('loads.json'), 'w'), indent=1); print(json.dumps(rep))
open(TRIAL / 'rod.part.txt', 'w').write(rod.replace('  seam = split(by: xy, half: 1 - piece)\n', ''))
