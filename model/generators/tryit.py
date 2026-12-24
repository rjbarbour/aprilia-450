"""Write the throttle control and dyno pull into try_it.tab.txt (issue #19).

    python3 model/generators/tryit.py [path/to/try_it.tab.txt] [--curves FILE.csv]

The torque map is read from tools/cylinder/cases.csv: the custom engine, middle
burn, centred 8 degrees after top dead centre, atmospheric inlet. --curves gives
other torque curves, with the columns tune, rpm, throttle_area and torque_Nm.
The throttle areas are 0.1, 0.2 and 1.0, and any other is refused. 1.0 is
needed for each tune; where 0.1 or 0.2 is left out, the
cylinder model's part-throttle figure is scaled by the tune's full-throttle one.
Two or more tunes add a slider, in the order the file names them. Every other
part of the tab is left as it is, so running it again changes nothing.
"""
import argparse
import csv
import json
import pathlib

repo = pathlib.Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument('tab', nargs='?', default=repo / 'model' / 'source' / 'try_it.tab.txt')
ap.add_argument('--curves')
args = ap.parse_args()
path = args.tab
rows = [r for r in csv.DictReader(open(f'{repo}/tools/cylinder/cases.csv'))
        if r['engine'] == 'custom' and r['burn_deg'] == '55' and r['burn_centre_deg'] == '8.0']
def curve(area, ratio):
    pts = sorted((int(r['rpm']), round(float(r['torque_Nm']), 2)) for r in rows
                 if float(r['throttle_area']) == area and r['inlet_ratio'] == ratio)
    assert len(pts) == 9, (area, ratio, pts)
    return pts
base = {a: curve(a, '1.0') for a in (0.1, 0.2, 1.0)}

def tunes():
    """[(name, {throttle area: [(rpm, torque)]})], the built-in curve if no file is given."""
    if not args.curves:
        return [('cylinder model', base)]
    given = {}
    for r in csv.DictReader(open(args.curves)):
        area = given.setdefault(r['tune'], {}).setdefault(float(r['throttle_area']), [])
        area.append((int(r['rpm']), round(float(r['torque_Nm']), 2)))
    for name, areas in given.items():
        assert len(areas.get(1.0, ())) > 1, f'{name}: no full-throttle curve'
        unused = sorted(set(areas) - {0.1, 0.2, 1.0})
        assert not unused, f'{name}: the tab reads throttle_area 0.1, 0.2 and 1.0 only, not {unused}'
        for area in areas:
            areas[area].sort()
        for part in (0.1, 0.2):
            areas.setdefault(part, [
                (n, round(y * at(areas[1.0], n) / at(base[1.0], n), 2)) for n, y in base[part]])
    return list(given.items())

def at(pts, x):
    if x <= pts[0][0]:
        return pts[0][1]
    for (a, ya), (b, yb) in zip(pts, pts[1:]):
        if x <= b:
            return ya + (yb - ya) * (x - a) / (b - a)
    return pts[-1][1]

def chosen(area):
    """The formula for one throttle area, picking between tunes by the slider."""
    out = linear(curves[-1][1][area], 'x')
    for k in range(len(curves) - 1, 0, -1):
        out = f'if(tune < {k + 0.5}, {linear(curves[k - 1][1][area], "x")}, {out})'
    return out

def linear(pts, x):
    """Straight lines between the calculated points, as one formula."""
    out = f'{pts[0][1]}'
    for (a, ya), (b, yb) in zip(pts, pts[1:]):
        out += f' + {round(yb - ya, 2)} * clamp(({x} - {a}) / {b - a}, 0, 1)'
    return out

text = pathlib.Path(path).read_text(encoding='utf-8')
head, tab = text[:text.index('{')], json.loads(text[text.index('{'):])
curves = tunes()
upper = [r for r in rows if r['inlet_ratio'] != '1.0' and float(r['throttle_area']) == 1.0]
best_power = max(upper, key=lambda r: float(r['power_kW']))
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
if len(curves) > 1:
    tab['sliders'].append({"name": "Tune: " + ", ".join(f"{k + 1} {name}" for k, (name, _) in enumerate(curves)),
                           "id": "tune", "range": [1, len(curves)], "value": 1, "step": 1})
e = tab['electronics']
e['loop'] = {
    "run": "smooth(lit, 0.7)",
    "pulling": "pull * (held(pull) < 12 s)",
    "rpmNow": "smooth(if(pulling, min(limit, 2000 rpm + held(pull) * (700 rpm / 1 s)), revs), 0.4)",
    "x": "rpmNow / 1 rpm",
    "gap": "if(pulling, 100, th)",
    "t10": chosen(0.1),
    "t20": chosen(0.2),
    "t100": chosen(1.0),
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
    mark("Torque, uncalibrated estimate", 345, "{torque as torque (N·m)}"),
    mark("Power, uncalibrated estimate", 300, "{out as power (kW)}"),
    mark("Peak of this pull, uncalibrated estimate", 255, "{peak as power (kW)}"),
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
                "Torque and power are uncalibrated estimates at the crank; nothing has been built or measured. "
                + (f"They come from the project's cylinder model (tools/cylinder, atmospheric inlet, middle burn, "
                   f"assumed inputs). With the inlet pressure raised to stand for tuned pipes, the model's upper "
                   f"figure is about {float(best_power['torque_Nm']):.0f} N·m and {float(best_power['power_kW']):.0f} kW at "
                   f"{int(best_power['rpm']):,} rpm. " if not args.curves else
                   f"The curves come from {pathlib.Path(args.curves).name}. ")
                +
                "How fast the revs rise, the sound and the flames are illustrated.")
pathlib.Path(path).write_text(head + json.dumps(tab, ensure_ascii=False), encoding='utf-8')
