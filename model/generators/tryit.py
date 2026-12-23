"""Write the throttle control and dyno pull into try_it.tab.txt (issue #19).

    python3 model/generators/tryit.py [path/to/try_it.tab.txt]

The torque map is read from tools/cylinder/cases.csv: the custom engine, middle
burn, centred 8 degrees after top dead centre, atmospheric inlet. Every other
part of the tab is left as it is, so running it again changes nothing.
"""
import csv
import json
import pathlib
import sys

repo = pathlib.Path(__file__).resolve().parents[2]
path = sys.argv[1] if len(sys.argv) > 1 else repo / 'model' / 'source' / 'try_it.tab.txt'
rows = [r for r in csv.DictReader(open(f'{repo}/tools/cylinder/cases.csv'))
        if r['engine'] == 'custom' and r['burn_deg'] == '55' and r['burn_centre_deg'] == '8.0']
def curve(area, ratio):
    pts = sorted((int(r['rpm']), round(float(r['torque_Nm']), 2)) for r in rows
                 if r['throttle_area'] == area and r['inlet_ratio'] == ratio)
    assert len(pts) == 9, (area, ratio, pts)
    return pts
def linear(pts, x):
    """Straight lines between the calculated points, as one formula."""
    out = f'{pts[0][1]}'
    for (a, ya), (b, yb) in zip(pts, pts[1:]):
        out += f' + {round(yb - ya, 2)} * clamp(({x} - {a}) / {b - a}, 0, 1)'
    return out

text = pathlib.Path(path).read_text(encoding='utf-8')
head, tab = text[:text.index('{')], json.loads(text[text.index('{'):])
L = tab['let']
L.pop('bmep', None)
L.pop('fullTorque', None)
L.pop('power', None)
# The scene replays a torque map calculated outside the design, so by
# docs/simulation-fidelity.md (level 1) it is labelled as illustrated.
tab['result'] = 'illustrated'
tab['sliders'] = [
    {"name": "Revs", "id": "revs", "range": ["2000 rpm", "limit"], "value": "5000 rpm", "step": "100 rpm", "shownAs": "spin (rpm)"},
    {"name": "Throttle opening, % of bore area", "id": "th", "range": [10, 100], "value": 100, "step": 5},
]
e = tab['electronics']
e['loop'] = {
    "run": "smooth(lit, 0.7)",
    "pulling": "pull * (held(pull) < 12 s)",
    "rpmNow": "smooth(if(pulling, min(limit, 2000 rpm + held(pull) * (700 rpm / 1 s)), revs), 0.4)",
    "x": "rpmNow / 1 rpm",
    "gap": "if(pulling, 100, th)",
    "t10": linear(curve('0.1', '1.0'), 'x'),
    "t20": linear(curve('0.2', '1.0'), 'x'),
    "t100": linear(curve('1.0', '1.0'), 'x'),
    "tq": "if(gap < 20, t10 + (t20 - t10) * clamp((gap - 10) / 10, 0, 1), t20 + (t100 - t20) * clamp((gap - 20) / 80, 0, 1))",
    "torque": "tq * run * 1 N·m",
    "out": "torque * rpmNow / 1 rad",
    "peak": "if(rose(pulling), 0 kW, if(pulling, max(peak, out), peak))",
    "n": "run * rpmNow",
}
for o in e['outputs']:
    if o.get('noise') == 'engine':
        o['level'] = 'run * rpmNow / limit * (0.3 + 0.7 * gap / 100)'
    if o.get('change', '').startswith('flame'):
        o['opacity'] = 'min(1, 2 * run) * (0.25 + 0.75 * gap / 100)'
    if 'force' in o:
        o['force'] = 'shake * run^2 * (rpmNow / revs)^2'
e['outputs'] = [o for o in e['outputs'] if 'mark' not in o or 'force' in o]
def mark(name, z, text):
    return {"mark": name, "at": ["design", 0, 0, z], "text": text}
e['outputs'] += [
    mark("Speed", 390, "{rpmNow as spin (rpm)}"),
    mark("Torque, estimated", 345, "{torque as torque (N·m)}"),
    mark("Power, estimated", 300, "{out as power (kW)}"),
    mark("Peak of this pull, estimated", 255, "{peak as power (kW)}"),
]
tab['scenes'] = [{
    "title": "Test bed run", "seconds": 22, "expect": [],
    "steps": [
        {"t": 0.5, "for": 0.8, "set": "lit", "to": 1, "button": "Fire it up"},
        {"t": 3, "set": "pull", "to": 1, "button": "Dyno pull"},
        {"t": 3, "for": 0.8, "set": "lit", "to": 1},
        {"t": 16, "set": "pull", "to": 0},
    ] + [dict(s, t=17) for s in tab['scenes'][0]['steps'] if 'change' in s] + [  # see inside
        {"t": 21, "for": 0.5, "set": "lit", "to": 0, "button": "Shut down"}],
}]
for s in tab['scenes'][0]['steps']:
    if s.get('change') == 'case_left':
        s['button'] = 'See inside'
tab['about'] = ("Twist the throttle, or press Dyno pull for a sweep from 2,000 rpm to the rev limit. "
                "The scene is illustrated: it replays a torque map and does not simulate the engine. "
                "Torque and power are estimates at the crank, calculated by the project's cylinder model "
                "(tools/cylinder, atmospheric inlet, middle burn, assumed inputs); nothing has been built or measured. "
                "With tuned intake and exhaust pipes the model's upper figure is about 41 N·m and 39 kW at 9,000 rpm. "
                "How fast the revs rise, the sound and the flames are illustrated.")
pathlib.Path(path).write_text(head + json.dumps(tab, ensure_ascii=False), encoding='utf-8')
