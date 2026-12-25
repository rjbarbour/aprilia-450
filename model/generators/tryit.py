"""Write the throttle control and dyno pull into try_it.tab.txt (issue #19).

    python3 model/generators/tryit.py [path/to/try_it.tab.txt] [--curves FILE.csv]

The full-throttle torque curves are read from tools/airflow/curves.csv, with the
columns tune, rpm, throttle_area and torque_Nm; --curves reads another file laid
out the same way. The throttle areas are 0.1, 0.2 and 1.0, and any other is
refused. 1.0 is needed for each tune. Where 0.1 or 0.2 is left out, the part
throttle figure from tools/cylinder/cases.csv (custom engine) is scaled by the
tune's full-throttle one. Two or more tunes add a slider, in the order the file
names them. A tune is not run past the last speed of its full-throttle curve.
Every other part of the tab is left as it is, so running it again changes nothing.
"""
import argparse
import csv
import json
import pathlib

repo = pathlib.Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument('tab', nargs='?', default=repo / 'model' / 'source' / 'try_it.tab.txt')
ap.add_argument('--curves', default=repo / 'tools' / 'airflow' / 'curves.csv')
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
    """[(name, {throttle area: [(rpm, torque)]})]"""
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
            speeds = sorted({n for n, _ in base[part]} | {n for n, _ in areas[1.0]})
            areas.setdefault(part, [
                (n, round(at(base[part], n) * at(areas[1.0], n) / at(base[1.0], n), 2)) for n in speeds])
    return list(given.items())

def at(pts, x):
    if x <= pts[0][0]:
        return pts[0][1]
    for (a, ya), (b, yb) in zip(pts, pts[1:]):
        if x <= b:
            return ya + (yb - ya) * (x - a) / (b - a)
    return pts[-1][1]

def chosen(area, name):
    """Loop formulas for one throttle area: one for each tune, then the pick by the slider.

    A single formula holding every curve is longer than the page accepts.
    """
    if len(curves) == 1:
        return {name: linear(curves[0][1][area], 'x')}
    out = {f'{name}_{k}': linear(areas[area], 'x') for k, (_, areas) in enumerate(curves, 1)}
    pick = f'{name}_{len(curves)}'
    for k in range(len(curves) - 1, 0, -1):
        pick = f'if(tune < {k + 0.5}, {name}_{k}, {pick})'
    out[name] = pick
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
L = tab['let']
ends = [areas[1.0][-1][0] for _, areas in curves]
L['limit'] = f'{max(ends)} rpm'
top = f'{ends[-1]}'
for k in range(len(ends) - 1, 0, -1):
    top = f'if(tune < {k + 0.5}, {ends[k - 1]}, {top})'
if len(curves) == 1:
    top = f'{ends[0]}'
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
    "top": f"({top}) * 1 rpm",
    "pulling": "pull * (held(pull) < 12 s)",
    "rpmNow": "smooth(min(top, if(pulling, 2000 rpm + held(pull) * (900 rpm / 1 s), revs)), 0.4)",
    "x": "rpmNow / 1 rpm",
    "gap": "if(pulling, 100, th)",
    **chosen(0.1, 't10'),
    **chosen(0.2, 't20'),
    **chosen(1.0, 't100'),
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
    mark("Torque, calculated, unmeasured", 345, "{torque as torque (N·m)}"),
    mark("Power, calculated, unmeasured", 300, "{out as power (kW)}"),
    mark("Peak, calculated, unmeasured", 255, "{peak as power (kW)}"),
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
tab['about'] = ("Choose a tune, twist the throttle, or press Dyno pull for a sweep from 2,000 rpm to the end of that tune's curve. "
                "The scene is illustrated: it replays a torque map and does not simulate the engine. "
                "Torque and power are at the crank, calculated and unmeasured; nothing has been built. "
                + (f"The full-throttle curves come from the project's airflow model (tools/airflow), mostly from "
                   f"assumed inputs; the original engine's is matched to its published torque and power. "
                   if args.curves == ap.get_default('curves') else
                   f"The curves come from {pathlib.Path(args.curves).name}. ")
                + "Part-throttle figures are scaled from a simpler cylinder model. "
                +
                "How fast the revs rise, the sound and the flames are illustrated.")
pathlib.Path(path).write_text(head + json.dumps(tab, ensure_ascii=False), encoding='utf-8')
