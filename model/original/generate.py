"""Write the 3D Builds source of the original RXV 450 engine, unmodified or modified.

    python3 model/original/generate.py unmodified OUT_FOLDER --case CASE_FOLDER
    python3 model/original/generate.py modified OUT_FOLDER --case CASE_FOLDER

dimensions.csv holds every size that has a source. modified.csv holds only what the modified engine changes. Both engines
come from the same templates, so a correction to an original part reaches both. CASE_FOLDER holds original_left.part.txt
and original_right.part.txt, which are traced from Aprilia's photographs and so are not in this repository.
"""
import argparse
import csv
import json
import math
import pathlib
import re
import shutil

import geometry as g
import parts

HERE = pathlib.Path(__file__).resolve().parent
DISH_SHARE = 0.917  # of the dish's volume; the valve pockets already open the rest (measured in the model with measure.py)


def register(variant):
    """{id: row} for one engine; the modified engine's rows replace or add to the original's."""
    def read(name):
        with open(HERE / name, newline='') as f:
            return {r['id']: r for r in csv.DictReader(f)}
    rows = read('dimensions.csv')
    if variant == 'modified':
        for k, r in read('modified.csv').items():
            rows[k] = {**rows[k], **r}
    return rows


def value(text):
    try:
        return float(text) if '.' in text else int(text)
    except ValueError:
        return text


def names(rows):
    """Every name that a template may use: the dimensions, and what follows from them."""
    d = {k: value(r['value']) for k, r in rows.items()}
    sin, cos = lambda a: math.sin(math.radians(a)), lambda a: math.cos(math.radians(a))
    d.update(sin=sin, cos=cos, wall=d['wall'])
    # A bearing or seal is one row, bore x outside x width, so its shaft and its seat follow the same row
    for k in rows:
        if re.fullmatch(r'\d+x\d+x\d+(\.\d+)?', str(d[k])):
            d[f'{k}_bore'], d[f'{k}_od'], d[f'{k}_w'] = map(value, d[k].split('x'))
    # Heights scanned on the 550 count from its own, higher deck; from here on they count from the 450's
    d['drop'] = round(d['deck_scan'] - d['deck'], 3)
    for k in ('ex_z', 'in_z', 'cam_z', 'joint_z', 'top_z', 'plug_z'):
        d[k] = round(d[k] - d['deck_scan'], 3)
    d['front_lean_dir'], d['rear_lean_dir'] = -d['front_lean'], d['rear_lean']

    # Valve gear, in the head's own axes
    y, z = d['cam_y'] + d['in_seat_y'], d['cam_z'] - d['seat_z']
    d['in_angle'] = round(math.degrees(math.atan2(-y, z)), 3)
    d['in_top'] = round(math.hypot(y, z) - d['cam_base'], 3)
    d['in_valve_len'] = round(d['in_top'] - 4.6, 3)
    d['in_spring'], d['in_installed'] = 49.6, 32
    d['ex_spring'], d['ex_installed'] = 45.4, 31
    d['ex_tip_y'] = d['ex_seat_y'] + d['ex_valve_len'] * sin(d['ex_angle'])
    d['ex_tip_z'] = d['seat_z'] + d['ex_valve_len'] * cos(d['ex_angle'])
    d['ex_base'] = 14
    d['pad_y'] = d['cam_y'] + (d['ex_base'] + d['pad_r']) * cos(60)
    d['pad_z'] = d['cam_z'] + (d['ex_base'] + d['pad_r']) * sin(60)
    contact = (d['ex_tip_y'] + 5.5 * sin(d['ex_angle']) - d['rocker_y'], d['ex_tip_z'] + 5.5 * cos(d['ex_angle']) - d['rocker_z'])
    d['lever'] = abs(contact[0] * cos(d['ex_angle']) - contact[1] * sin(d['ex_angle']))
    in_half = (d['in_open'] + 180 + d['in_close']) / 4
    ex_half = (d['ex_open'] + 180 + d['ex_close']) / 4
    d['in_centre'], d['ex_centre'] = in_half - d['in_open'] / 2, ex_half - d['ex_close'] / 2
    in_lift, ex_lift = g.Lift(d['in_lift'], d['timing_lift'], in_half, 0.5), g.Lift(d['ex_lift'], d['timing_lift'], ex_half, 0.5)
    d['in_lift_at'] = lambda crank: in_lift(math.radians(crank / 2 - d['in_centre']))
    d['ex_lift_at'] = lambda crank: ex_lift(math.radians(crank / 2 + d['ex_centre']))
    d['inlet_lobe'] = lambda hand: g.flat_lobe(in_lift, d['cam_base'], d['in_angle'] - 90 - hand * d['in_centre'])
    d['exhaust_lobe'] = lambda hand: g.rocker_lobe(ex_lift, (d['cam_y'], d['cam_z']), (d['rocker_y'], d['rocker_z']),
                                                    (d['pad_y'], d['pad_z']), d['pad_r'], d['lever'], -d['ex_centre'], hand)

    # Piston: valve pockets that leave 1.5 mm through the overlap
    def drop(crank):
        t = d['stroke'] / 2
        return t + d['rod_len'] - t * cos(crank) - math.sqrt(d['rod_len'] ** 2 - (t * sin(crank)) ** 2)
    d['crown_ref'] = d['seat_z'] - (d['stroke'] / 2 + d['rod_len'] - d['deck'])
    gap = 1.5
    d['in_pocket'] = round(max(d['in_lift_at'](c) - drop(c) for c in range(-60, 91)) + gap, 2)
    d['ex_pocket'] = round(max(d['ex_lift_at'](c) - drop(c) for c in range(-90, 61)) + gap, 2)
    rings = [('top', d['comp_h'] - 6.6, 1.0)] + ([('second', d['comp_h'] - 9.0, 1.0)] if d['rings'] == 3 else [])
    rings.append(('oil', d['comp_h'] - (12.0 if d['rings'] == 3 else 10.0), 2.0))
    d['ring_list'] = rings
    r = d['bore'] / 2
    d['ring_grooves'] = '\n    '.join(f'{n} = rect(3.3, {h}, center: [{r - 1.35:g}, {at:g}])' for n, at, h in rings)
    d['ring_frames'] = '\n  '.join(f'frame ring_{n} = place(origin: [0, 0, {at:g}], z: [0, 0, 1], x: [1, 0, 0])' for n, at, h in rings)
    # A lower compression ratio than the original's 13 comes from a shallow dish; the rest of the chamber is unchanged
    swept = math.pi / 4 * d['bore'] ** 2 * d['stroke']
    room = swept / (d['ratio'] - 1) - swept / (13 - 1)
    d['dish'] = round(room / DISH_SHARE / (math.pi / 4 * d['dish_d'] ** 2), 3)
    d['dish_cut'] = '' if d['dish'] <= 0 else (f"sketch dish_plan on xy({d['comp_h']}) {{ dish = circle(d: {d['dish_d']}) }}\n"
                                               f"  crown_dish = cut(dish_plan, depth: {d['dish']})")
    d['bucket_colour'] = '#30343a' if d['bucket_finish'] == 'plain' else '#101214'

    # Head outline, bolts and plug
    d['head_plan'] = ('polygon([[-58, 3], [-55, 25], [-58, 42], [-51.5, 51], [50, 54], [57, 46], [57, -42], [51.5, -50], [-28, -57], '
                      '[-46, -86], [-74, -86], [-81, -78], [-84, -45], [-80, -8]], corner: 3)')
    d['bolt_circles'] = lambda dia: ' - '.join(f"circle(d: {dia}, center: [{a * d['bolt_x']}, {b * d['bolt_y']}])" for a in (1, -1) for b in (1, -1))
    d['bolt_seat'] = d['bolt_len'] - 19
    tip = (30, 3, 5)
    v = [d['plug_x'] - tip[0], d['plug_y'] - tip[1], d['plug_z'] - tip[2]]
    n = math.hypot(*v)
    d['plug_tip'], d['plug_dir'] = tip, tuple(c / n for c in v)
    d['plug_u'], d['plug_v'], d['plug_w'] = d['plug_dir']

    # Chains and timing gears
    d['chain_d'] = lambda teeth: d['chain_pitch'] / math.sin(math.pi / teeth)
    d['chain_x'] = d['chain_off'] - d['cyl_offset']
    lay_front = local(d, 'front', (d['lay_y'], d['lay_z']))
    d['chain_centres'] = round(math.hypot(lay_front[0] - d['cam_y'], lay_front[1] - d['cam_z']), 3)
    crank, lay, main, out = (0, 0), (d['lay_y'], d['lay_z']), (d['main_y'], d['main_z']), (d['out_y'], d['out_z'])
    d['lay_gear_turn'] = round(g.mesh(g.direction(crank, lay), d['pinion_teeth'], 0, d['lay_gear_teeth']), 4)
    d['clutch_turn'] = round(g.mesh(g.direction(crank, main), d['pinion_teeth'], 0, d['clutch_teeth']), 4)

    # Gearbox
    apart = math.dist(main, out)
    d['pairs'] = []
    text = []
    for i in range(1, 6):
        a, b = map(int, d[f'g{i}'].split(':'))
        m = 2 * apart / (a + b)
        d['pairs'].append((i, a, b, m, d[f'x{i}'], g.mesh(g.direction(main, out), a, 0, b)))
        text.append(f"sketch g{i}_plan on yz({d[f'x{i}'] - d['gear_w'] / 2:g}) {{ g = gear({a}, module: {m:.5f}, arcs: true) }}\n"
                    f"  gear_{i} = extrude(g{i}_plan, {d['gear_w']})")
    d['main_gears'] = '\n  '.join(text)
    d['spring_frames'] = '\n  '.join(f"frame spring_{i + 1} = place(origin: [0, {32 * cos(60 * i):.4f}, {32 * sin(60 * i):.4f}], z: [1, 0, 0], x: [0, 1, 0])"
                                     for i in range(d['clutch_springs']))

    # Starter train: motor, double gear, intermediate gear, crank gear
    st = d['st'] = [d['start_motor_teeth']] + [int(t) for t in d['start_teeth'].split(':')]
    motor = (d['nose_y'], d['nose_z'])
    posts = [(d[f'start_post_{k}_y'], d[f'start_post_{k}_z']) for k in 'ab']
    r1, r2, r3 = (st[0] + st[1]) / 2, st[2] + st[3], st[3] + st[4]
    # The gears must mesh, which leaves one freedom; it is used to come nearest to the two photographed posts
    double, idler = nearest_train(motor, r1, r2, r3, posts)
    d['st_at'] = [motor, double, idler, crank]
    t2 = g.mesh(g.direction(crank, idler), st[4], 0, st[3])
    t1 = g.mesh(g.direction(idler, double), st[3], t2, st[2])
    d['st_turn'] = [g.mesh(g.direction(double, motor), st[1], t1, st[0]), t1, t1, t2, 0]
    d['added'], r, x = ring_height(d), d['fly_r'], d['fly_x']
    # A 3 mm bevel (assumed) keeps the rim's outer corner clear of the generator cover
    end = [[x + d['fly_len'], r - 3], [x + d['fly_len'] - 3, r]]
    rim = end + [[RIM_END, r], [RIM_END, round(r + d['added'], 3)], [x, round(r + d['added'], 3)]] if d['added'] else end + [[x, r]]
    d['rim'] = ', '.join(map(str, rim))

    # Oil pump gears: from the clutch housing to the idler on its post, then to the pump
    z1, z2, z3, m = d['oil_drive_teeth'], d['oil_idler_teeth'], d['oil_pump_teeth'], d['oil_m']
    post, pump = (d['oil_post_y'], d['oil_post_z']), (d['oil_pump_y'], d['oil_pump_z'])
    post = towards(main, post, m * (z1 + z2) / 2)
    pump = towards(post, pump, m * (z2 + z3) / 2)
    p1 = g.mesh(g.direction(main, post), z1, 0, z2)
    d['oil_at'], d['oil_turn'] = [main, post, pump], [0, p1, g.mesh(g.direction(post, pump), z2, p1, z3)]

    d['gen_outline'] = 'polygon([[-120, -15], [-117, 5], [-104, 30], [-78, 46], [-62, 60], [-54, 100], [-46, 140], [-32, 151], [-18, 148], [24, 95], [58, 47], [72, 0], [73, -65], [50, -80], [30, -84], [5, -88], [-20, -80], [-55, -76], [-95, -65], [-114, -45]], corner: 5)'
    d['clu_outline'] = 'polygon([[-95, 0], [-92, 32], [-72, 45], [-70, 95], [-50, 125], [-42, 153], [-26, 157], [-4, 150], [30, 118], [65, 98], [100, 102], [140, 97], [170, 83], [205, 5], [207, -30], [195, -58], [160, -78], [110, -86], [70, -88], [38, -72], [28, -52], [0, -46], [-35, -30], [-60, -43], [-82, -30]], corner: 5)'
    return d


def towards(a, b, r):
    """The point at distance r from a, on the line to b."""
    s = r / math.dist(a, b)
    return a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s


def nearest_train(motor, r1, r2, r3, posts):
    """Centres of the double and intermediate gears that mesh with the motor and the crank, nearest to the posts."""
    best = None
    for i in range(3600):
        t = math.radians(i / 10)
        double = (motor[0] + r1 * math.cos(t), motor[1] + r1 * math.sin(t))
        n = math.hypot(*double)
        along = (r3 ** 2 - r2 ** 2 + n ** 2) / (2 * n)
        if abs(along) > r3:
            continue
        for h in (math.sqrt(r3 ** 2 - along ** 2), -math.sqrt(r3 ** 2 - along ** 2)):
            idler = ((along * double[0] - h * double[1]) / n, (along * double[1] + h * double[0]) / n)
            miss = math.dist(double, posts[0]) ** 2 + math.dist(idler, posts[1]) ** 2
            if best is None or miss < best[0]:
                best = miss, double, idler
    return best[1], best[2]


RIM_END = 125  # the added metal stops here, where the generator cover starts to narrow


def ring_height(d):
    """Extra rim radius, from the flywheel's inner face to RIM_END, that holds the added weight at the flywheel's drawn density."""
    if not d['fly_added']:
        return 0
    volume = d['fly_added'] / 0.0073
    return round(math.sqrt(d['fly_r'] ** 2 + volume / (math.pi * (RIM_END - d['fly_x']))) - d['fly_r'], 3)


def cross(a, ra, b, rb):
    """The lower of the two points ra from a and rb from b."""
    dist = math.dist(a, b)
    x = (ra ** 2 - rb ** 2 + dist ** 2) / (2 * dist)
    h = math.sqrt(ra ** 2 - x ** 2)
    ux, uy = (b[0] - a[0]) / dist, (b[1] - a[1]) / dist
    return min(((a[0] + x * ux + s * h * uy, a[1] + x * uy - s * h * ux) for s in (1, -1)), key=lambda p: p[1])


AXES = {'front': lambda d: (math.radians(d['front_lean']), -1), 'rear': lambda d: (math.radians(d['rear_lean']), 1)}


def world(d, cyl, p, vector=False):
    """A point (or a direction) in a cylinder's own axes, in the engine's axes."""
    a, s = AXES[cyl](d)
    x, y, z = p
    up, out = (s * math.sin(a), math.cos(a)), (s * math.cos(a), -math.sin(a))
    if not vector:
        z += d['deck']
    return (s * x + (0 if vector else s * d['cyl_offset']), y * out[0] + z * up[0], y * out[1] + z * up[1])


def local(d, cyl, p):
    """(y, z) in a cylinder's own axes of a point (Y, Z) of the engine."""
    a, s = AXES[cyl](d)
    return p[0] * s * math.cos(a) - p[1] * math.sin(a), p[0] * s * math.sin(a) + p[1] * math.cos(a) - d['deck']


def fmt(v):
    return '[' + ', '.join(f'{c:.6g}' if abs(c) > 1e-9 else '0' for c in v) + ']'


def fill(text, d):
    used = set()

    class Names(dict):
        def __getitem__(self, k):
            used.update((k, re.sub('_(bore|od|w)$', '', k)))
            return dict.__getitem__(self, k)

    def one(m):
        v = eval(m.group(1), {'__builtins__': {'round': round, 'abs': abs}}, Names(d))
        return f'{v:.6g}' if isinstance(v, float) else str(v)
    return re.sub(r'\$([^$]+)\$', one, text), used


def ring(d, key, inside='bore'):
    """The parameters that draw the bearing or seal of one row."""
    return {inside: d[f'{key}_bore'], 'outer': d[f'{key}_od'], 'width': d[f'{key}_w']}


def write_parts(out, d, rows):
    """Every part file. Each lists the sourced dimensions it uses, with their status."""
    left_out = {k for k, kind in (('nup_bearing', d['main_bearing']), ('roller_bearing', d['out_bearing'])) if kind != 'roller'} | ({'oil_cooler'} if d['oil_cooler'] == 'none' else set())
    for key, (name, color, material, body, made, params) in parts.PARTS.items():
        if key in left_out:
            (out / f'{key}.part.txt').unlink(missing_ok=True)
            continue
        body, used = fill(body.strip('\n'), d)
        (name, _), (color, _), (material, more) = fill(name, d), fill(color, d), fill(material, d)
        used |= more | ({'ratio'} if 'dish_cut' in used else set()) | ({'fly_added', 'fly_r', 'fly_len'} if 'rim' in used else set())
        used |= {'start_teeth', 'start_motor_teeth'} if 'st' in used else set()
        lines = [f"  // {rows[k]['what']}: {rows[k]['value']}{' ' + rows[k]['unit'] if rows[k]['unit'] else ''}, {rows[k]['status']}"
                 + (f" ({rows[k]['source']})" if rows[k]['source'] else '') for k in rows if k in used]
        head = [f'partdown 2', f'part "{name}" {{', f'  {material}', f'  color "{color}"', f'  {made}']
        if params:
            head.append('  ' + params.strip())
        text = '\n'.join(head + lines + [body.rstrip(), '}', ''])
        (out / f'{key}.part.txt').write_text(text)


class Assembly:
    def __init__(self, title):
        self.lines, self.used = ['partdown 2', f'assembly "{title}" {{'], set()

    def add(self, line):
        self.lines.append('  ' + line)

    def frame(self, name, origin, z, x):
        self.add(f'frame {name} = place(origin: {fmt(origin)}, z: {fmt(z)}, x: {fmt(x)})')
        return name

    def use(self, name, file, **params):
        assert name not in self.used, name
        self.used.add(name)
        extra = ''.join(f', {k}: {v}' for k, v in params.items())
        self.add(f'use {name} = part("{file}.part"{extra})')

    def fixed(self, name, file, to, own='base', **params):
        self.use(name, file, **params)
        self.add(f'joint {name}_at = fixed({to}, {name}.{own}, same_way: true)')

    def shaft(self, name, x, yz):
        return self.frame(name, (x, *yz), (1, 0, 0), (0, 1, 0))

    def turning(self, name, file, to, ratio, own='axis', **params):
        self.use(name, file, **params)
        self.add(f'joint {name}_turn = revolute({to}, {name}.{own}, same_way: true, follows: spin, ratio: {ratio:.7f}, at: 0 deg)')


def cylinder(a, d, c):
    """One cylinder with its piston, valves and camshaft."""
    s = AXES[c](d)[1]
    at = lambda p: world(d, c, p)
    way = lambda v: world(d, c, v, vector=True)
    x = way((1, 0, 0))
    up = lambda name, p, z=(0, 0, 1): a.frame(f'{c}_{name}', at(p), way(z), x)
    cross_axis = lambda name, p: a.frame(f'{c}_{name}', at(p), x, way((0, 1, 0)))
    sin, cos = d['sin'], d['cos']
    a.add(f'// {c.capitalize()} cylinder')
    deck = up('deck', (0, 0, 0))

    a.use(f'{c}_rod', 'rod')
    a.use(f'{c}_rod_cap', 'rod', piece=1)
    lean = d[f'{c}_lean'] * -s  # angle of the cylinder about +X, from Z
    t = d['stroke'] / 2
    swing = math.degrees(math.asin(t * sin(lean) / d['rod_len']))
    a.add(f'joint {c}_big_end = revolute(crank.pin_{c}, {c}_rod.big, same_way: true, free: true, at: {lean + swing:.3f} deg)')
    a.add(f'joint {c}_cap_on = fixed({c}_rod.base, {c}_rod_cap.base, same_way: true)')
    a.fixed(f'{c}_rod_shell', 'shell', f'{c}_rod.big', inner=d['pin_d'], outer=d['rod_bore'], width=d['rod_shell_w'])
    for b in 'ab':
        a.fixed(f'{c}_rod_screw_{b}', 'rod_bolt', f'{c}_rod_cap.bolt_{b}')
    a.use(f'{c}_piston', 'piston')
    pin = t * cos(lean) + d['rod_len'] * cos(swing) - d['deck']
    a.add(f'joint {c}_stroke = prismatic({deck}, {c}_piston.slide, same_way: true, free: true, limit: -75..-15, at: {pin:.3f})')
    way_round = 'same_way: true' if s > 0 else ''
    a.add(f"close {c}_small_end = revolute({c}_rod.small, {c}_piston.pin{', ' + way_round if way_round else ''})")
    a.fixed(f'{c}_gudgeon_pin', 'gudgeon_pin', f'{c}_piston.pin', own='axis')
    for n, _, h in d['ring_list']:
        a.fixed(f'{c}_ring_{n}', 'piston_ring', f'{c}_piston.ring_{n}', height=h - 0.03)

    a.fixed(f'{c}_barrel', 'barrel', deck)
    a.fixed(f'{c}_o_ring', 'o_ring', up('o_ring_seat', (0, 0, d['liner_step'] - d['deck'] - 6.7)))
    a.fixed(f'{c}_gasket', 'head_gasket', deck)
    a.fixed(f'{c}_head', 'head', deck)
    a.fixed(f'{c}_cover', 'cover', deck)
    for i, (u, v) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)), 1):
        a.fixed(f'{c}_head_bolt_{i}', 'head_bolt', up(f'bolt_{i}', (u * d['bolt_x'], v * d['bolt_y'], d['bolt_seat'])))
        side = 'left' if s * u > 0 else 'right'
        a.add(f'fit {c}_head_bolt_{i}_thread = threaded({c}_head_bolt_{i}, case_{side}, pitch: 1.25)')
    z = d['plug_dir']
    a.frame(f'{c}_plug_seat', at(d['plug_tip']), way(z), way((z[2], 0, -z[0])) if abs(z[1]) < 1e-9 else unit(way(perp(z))))
    a.fixed(f'{c}_plug', 'plug', f'{c}_plug_seat')
    a.add(f'fit {c}_plug_thread = threaded({c}_plug, {c}_head, pitch: 1)')

    hand = -s
    turn = f"{0.5 * hand:g}"
    zero = -d['front_lean'] / 2 if c == 'front' else (360 - d['rear_lean']) / 2
    cam_at = cross_axis('cam_axis', (0, d['cam_y'], d['cam_z']))
    a.use(f'{c}_cam', f'cam_{c}')
    a.add(f'joint {c}_cam_turn = revolute({cam_at}, {c}_cam.axis, same_way: true, follows: spin, ratio: {turn}, at: {zero:g} deg)')
    a.fixed(f'{c}_cam_sprocket', 'cam_sprocket', f'{c}_cam.chain_seat', own='axis')
    for n, key in (('a', 'cam_brg_a'), ('b', 'cam_brg_b')):
        a.fixed(f'{c}_cam_bearing_{n}', 'bearing', cross_axis(f'cam_bearing_{n}_seat', (d[f'{key}_x'], d['cam_y'], d['cam_z'])), **ring(d, key))
    for n, u in (('a', 1), ('b', -1)):
        z = (0, -sin(d['in_angle']), cos(d['in_angle']))
        seat = up(f'inlet_{n}', (u * d['in_x'], -d['in_seat_y'], d['seat_z']), z)
        a.use(f'{c}_inlet_bucket_{n}', 'bucket')
        a.add(f'joint {c}_inlet_lift_{n} = prismatic({seat}, {c}_inlet_bucket_{n}.base, same_way: true, free: true, limit: -9..1, at: 0)')
        a.add(f'close {c}_inlet_ride_{n} = rides({c}_inlet_bucket_{n}.axle, {c}_cam.rim_in_{n}, radius: 3000)')
        a.fixed(f'{c}_inlet_valve_{n}', 'valve', f'{c}_inlet_bucket_{n}.base', head_d=d['in_head_d'], length=d['in_valve_len'])
        a.fixed(f'{c}_inlet_cap_{n}', 'retainer', f'{c}_inlet_valve_{n}.base', top=d['in_spring'] + d['in_installed'] + 2.5)
        a.fixed(f'{c}_inlet_spring_{n}', 'spring', seat, seat=d['in_spring'], installed=d['in_installed'], wire=3, coil_d=18, coils=4, lift=d['in_lift'])
    a.use(f'{c}_rocker', 'rocker')
    open_now = -math.degrees(d['ex_lift_at'](2 * abs(zero) if c == 'rear' else 2 * zero) / d['lever']) - 0.05
    pivot = cross_axis('rocker_axis', (0, d['rocker_y'], d['rocker_z']))
    a.add(f'joint {c}_rocker_swing = revolute({pivot}, {c}_rocker.pivot, same_way: true, free: true, limit: -14..2 deg, at: {open_now:.3f} deg)')
    a.add(f"close {c}_rocker_ride = rides({c}_rocker.pad, {c}_cam.rim_ex, radius: {d['pad_r']})")
    a.fixed(f'{c}_rocker_shaft', 'rocker_shaft', pivot, own='axis')
    for n, u in (('a', 1), ('b', -1)):
        z = (0, sin(d['ex_angle']), cos(d['ex_angle']))
        seat = up(f'exhaust_{n}', (u * d['ex_x_v'], d['ex_seat_y'], d['seat_z']), z)
        a.use(f'{c}_exhaust_valve_{n}', 'valve', head_d=d['ex_head_d'], length=d['ex_valve_len'])
        a.add(f"joint {c}_exhaust_lift_{n} = prismatic({seat}, {c}_exhaust_valve_{n}.base, same_way: true, follows: {c}_rocker_swing, per_turn: {2 * math.pi * d['lever']:.3f}, limit: -9..1, at: {open_now / 360 * 2 * math.pi * d['lever']:.3f})")
        a.fixed(f'{c}_exhaust_cap_{n}', 'retainer', f'{c}_exhaust_valve_{n}.base', top=d['ex_spring'] + d['ex_installed'] + 2.5)
        a.fixed(f'{c}_exhaust_spring_{n}', 'spring', seat, seat=d['ex_spring'], installed=d['ex_installed'], wire=3, coil_d=17, coils=4, lift=d['ex_lift'])

    ly, lz = local(d, c, (d['lay_y'], d['lay_z']))
    along = unit((0, d['cam_y'] - ly, d['cam_z'] - lz))
    a.frame(f'{c}_chain_line', at((-d['chain_off'], ly, lz)), x, way(along))
    a.fixed(f'{c}_chain', 'cam_chain', f'{c}_chain_line')
    a.fixed(f'{c}_chain_guide', 'chain_guide', f'{c}_chain_line', side=1)
    a.fixed(f'{c}_chain_blade', 'chain_guide', f'{c}_chain_line', side=-1)
    a.frame(f'{c}_inlet_face', at((0, -d['in_y'], d['in_z'])), way((0, -0.829, 0.559)), x)
    a.fixed(f'{c}_inlet_rubber', 'inlet_rubber', f'{c}_inlet_face')
    a.fixed(f'{c}_throttle', 'throttle', f'{c}_inlet_face')


def unit(v):
    n = math.hypot(*v)
    return tuple(c / n for c in v)


def perp(z):
    return unit((z[2], 0, -z[0]))


def assembly(d, title):
    """The whole engine, as an Assembly."""
    a = Assembly(title)
    a.add('// Axes: origin at the crank centre, +X to the generator and sprocket side, front of the bike toward -Y, Z up as scanned')
    a.add('// spin is the crank angle and drives everything else. The crankpin is straight up at 0')
    a.use('case_left', 'original_left')
    a.use('case_right', 'original_right')
    a.add('joint case_joint = fixed(case_left.joint_face, case_right.joint_face, same_way: true)')
    a.shaft('crank_axis', 0, (0, 0))
    a.use('crank', 'crank')
    a.add('joint spin = revolute(crank_axis, crank.axis, same_way: true, at: 0 deg)')
    a.fixed('main_shell_left', 'shell', a.shaft('main_seat_left', 53.5, (0, 0)), inner=d['main_d'], outer=41, width=20)
    a.fixed('main_shell_right', 'shell', a.shaft('main_seat_right', -53.5, (0, 0)), inner=d['main_d'], outer=41, width=20)
    for i in range(1, 15):
        m7 = i in (1, 4, 6, 9, 11, 13, 14)
        a.fixed(f'case_screw_{i}', 'case_screw', f'case_left.joint_screw_{i}', size=7 if m7 else 6, length=42 if m7 else {2: 75, 7: 55}.get(i, 65))
    for c in ('front', 'rear'):
        cylinder(a, d, c)

    a.add('// Timing drive: crank pinion to the lay shaft, then one chain to each camshaft')
    lay, main, out = (d['lay_y'], d['lay_z']), (d['main_y'], d['main_z']), (d['out_y'], d['out_z'])
    lay_ratio = -d['pinion_teeth'] / d['lay_gear_teeth']
    a.fixed('primary_pinion', 'primary_pinion', 'crank.axis', own='axis')
    a.fixed('pinion_nut', 'hex_nut', 'crank.pinion_nut_seat', own='axis', across=27, thread=d['nut_r_d'], height=7)
    a.turning('lay_shaft', 'lay_shaft', a.shaft('lay_axis', 0, lay), lay_ratio)
    a.fixed('lay_sprocket', 'lay_sprocket', 'lay_shaft.sprocket_seat', own='axis')
    a.fixed('lay_gear', 'lay_gear', 'lay_shaft.gear_seat', own='axis')
    a.fixed('impeller', 'impeller', 'lay_shaft.axis', own='axis')
    a.fixed('lay_bearing_right', 'bearing', a.shaft('lay_seat_right', -50, lay), **ring(d, 'lay_brg_right'))
    a.fixed('lay_bearing_left', 'bearing', a.shaft('lay_seat_left', 36, lay), **ring(d, 'lay_brg_left'))

    a.add('// Clutch and gearbox. First gear is shown engaged; the other secondary gears turn at their own speeds')
    main_ratio = -d['pinion_teeth'] / d['clutch_teeth']
    a.turning('mainshaft', 'mainshaft', a.shaft('main_axis', 0, main), main_ratio)
    for n in ('clutch_basket', 'clutch_hub', 'pressure_plate', 'push_rod'):
        a.fixed(n, n, 'mainshaft.axis', own='axis')
    a.fixed('clutch_nut', 'hex_nut', 'mainshaft.clutch_nut_seat', own='axis', across=30, thread=d['clutch_nut_d'], height=5)
    x = -125.9
    steels = [1.5, 2, 2, 2, 2, 2, 1.5]  # the thin plates first and last (documented, course p. 34)
    for i in range(d['friction_n']):
        a.frame(f'friction_seat_{i + 1}', (x, *main), (1, 0, 0), (0, 1, 0))
        a.fixed(f'friction_plate_{i + 1}', 'friction_plate', f'friction_seat_{i + 1}', own='axis')
        x += d['friction_t']
        if i < d['steel_n']:
            a.frame(f'steel_seat_{i + 1}', (x, *main), (1, 0, 0), (0, 1, 0))
            a.fixed(f'steel_plate_{i + 1}', 'steel_plate', f'steel_seat_{i + 1}', own='axis', thick=steels[i])
            x += steels[i]
    for i in range(d['clutch_springs']):
        a.fixed(f'clutch_spring_{i + 1}', 'clutch_spring', f'mainshaft.spring_{i + 1}', own='axis')
    out_axis = a.shaft('out_axis', 0, out)
    first = main_ratio * -d['pairs'][0][1] / d['pairs'][0][2]
    a.turning('output_shaft', 'output_shaft', out_axis, first)
    for i, n1, n2, m, gx, turn in d['pairs']:
        a.turning(f'secondary_gear_{i}', 'output_gear', a.shaft(f'secondary_seat_{i}', gx, out), main_ratio * -n1 / n2, teeth=n2, pitch_size=f'{m:.5f}', phase=f'{turn:.4f}')
    a.fixed('front_sprocket', 'front_sprocket', 'output_shaft.sprocket_seat', own='axis')
    drum = d['drum_y'], d['drum_z']
    for n, gx, yz in (('main_bearing_right', -50.4, main), ('main_bearing_left', d['main_brg_left_x'], main), ('out_bearing_right', -48.9, out),
                      ('out_bearing_left', d['out_brg_left_x'], out), ('drum_bearing_right', -47.3, drum), ('drum_bearing_left', 45.4, drum)):
        key = n.replace('bearing', 'brg')
        kind, roller = {'main_bearing_right': (d['main_bearing'], 'nup_bearing'), 'out_bearing_left': (d['out_bearing'], 'roller_bearing')}.get(n, ('ball', None))
        if kind == 'roller':
            assert d[key] == d['out_brg_left'], 'both roller bearing parts are drawn at the size of out_brg_left'
            a.fixed(n, roller, a.shaft(n + '_seat', gx, yz))
        else:
            a.fixed(n, 'bearing', a.shaft(n + '_seat', gx, yz), **ring(d, key))
    a.fixed('out_seal', 'oil_seal', a.shaft('out_seal_seat', d['out_brg_left_x'] + (d['out_brg_left_w'] + d['out_seal_w']) / 2, out), **ring(d, 'out_seal', 'inner'))
    # The ring stands between the bearing and the gearbox floor. A plate with one screw holds it in
    face = d['out_brg_left_x'] - d['out_brg_left_w'] / 2
    assert abs(face - d['out_ring_w'] - d['box_floor_x']) < 0.01, 'the retaining ring has to fill the space from the gearbox floor to the bearing'
    a.fixed('out_ring', 'bearing_ring', a.shaft('out_ring_seat', d['box_floor_x'], out))
    py, pz = d['plate_y'], d['plate_z']
    reach = math.hypot(out[0] - py, out[1] - pz)
    toward = (0, round((out[0] - py) / reach, 6), round((out[1] - pz) / reach, 6))
    a.frame('plate_seat', (d['box_floor_x'], py, pz), (1, 0, 0), toward)
    a.fixed('bearing_plate', 'bearing_plate', 'plate_seat')
    a.fixed('plate_screw', 'plate_screw', 'plate_seat')
    a.fixed('shift_drum', 'shift_drum', a.shaft('drum_axis', 0, (d['drum_y'], d['drum_z'])), own='axis')
    a.fixed('fork_shaft_a', 'fork_shaft', a.shaft('fork_a_seat', d['fork_a_end'] - d['fork_len_a'], (d['fork_a_y'], d['fork_a_z'])), own='axis', length=d['fork_len_a'])
    a.fixed('fork_shaft_b', 'fork_shaft', a.shaft('fork_b_seat', d['fork_b_end'] - d['fork_len_b'], (d['fork_b_y'], d['fork_b_z'])), own='axis', length=d['fork_len_b'])
    a.fixed('selector_shaft', 'selector_shaft', a.shaft('selector_axis', 0, (d['sel_y'], d['sel_z'])), own='axis')

    a.add('// Starting and charging')
    st, at = d['st'], d['st_at']
    r1 = st[4] / st[3]
    a.fixed('starter', 'starter', a.shaft('starter_axis', 0, (d['start_y'], d['start_z'])), own='axis')
    a.fixed('starter_double', 'starter_double', a.shaft('double_axis', 0, at[1]), own='axis')
    a.fixed('double_pin', 'gear_pin', a.shaft('double_pin_seat', 71, at[1]), own='axis', dia=d['double_pin_d'], length=11.5)
    a.fixed('starter_idler', 'starter_idler', a.shaft('idler_axis', 0, at[2]), own='axis')
    a.fixed('idler_pin', 'gear_pin', a.shaft('idler_pin_seat', 67.6, at[2]), own='axis', dia=d['idler_pin_d'], length=8.2)
    a.fixed('starter_ring', 'starter_ring', a.shaft('starter_ring_axis', 0, (0, 0)), own='axis')
    a.fixed('ring_needles', 'bearing', a.shaft('ring_needles_seat', 75, (0, 0)), **ring(d, 'ring_brg'))
    for n in ('one_way_clutch', 'flywheel'):
        a.fixed(n, n, 'crank.axis', own='axis')
    a.fixed('flywheel_nut', 'hex_nut', 'crank.flywheel_nut_seat', own='axis', across=21, thread=d['nut_l_d'], height=9)
    a.fixed('stator', 'stator', a.shaft('stator_axis', 0, (0, 0)), own='axis')

    a.add('// Oil and water')
    oil, turn = d['oil_at'], d['oil_turn']
    z1, z2, z3 = d['oil_drive_teeth'], d['oil_idler_teeth'], d['oil_pump_teeth']
    a.turning('oil_idler', 'small_gear', a.shaft('oil_idler_axis', -70.5, oil[1]), main_ratio * -z1 / z2, teeth=z2, size=d['oil_m'], bore=d['oil_idler_pin_d'], phase=f'{turn[1]:.4f}')
    a.turning('oil_pump_gear', 'small_gear', a.shaft('oil_pump_gear_axis', -70.5, oil[2]), main_ratio * z1 / z3, teeth=z3, size=d['oil_m'], bore=d['oil_pump_pin_d'], phase=f'{turn[2]:.4f}')
    a.fixed('oil_pump', 'oil_pump', a.shaft('oil_pump_axis', 0, oil[2]), own='axis')
    a.fixed('oil_idler_pin', 'gear_pin', a.shaft('oil_idler_pin_seat', -71, oil[1]), own='axis', dia=d['oil_idler_pin_d'], length=23)
    a.fixed('oil_pump_pin', 'gear_pin', a.shaft('oil_pump_pin_seat', -71, oil[2]), own='axis', dia=d['oil_pump_pin_d'], length=18)
    a.fixed('oil_filter', 'oil_filter', a.shaft('filter_axis', 0, (d['filter_y'], d['filter_z'])), own='axis')

    a.add('// Covers')
    a.fixed('generator_cover', 'generator_cover', 'crank_axis', own='axis')
    a.fixed('generator_gasket', 'generator_gasket', 'crank_axis', own='axis')
    a.add('frame engine = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])')
    a.fixed('clutch_casing', 'clutch_casing', 'engine')
    a.fixed('clutch_gasket', 'clutch_gasket', 'engine')
    a.fixed('clutch_cover', 'clutch_cover', a.shaft('clutch_cover_axis', 0, main), own='axis')
    a.fixed('filter_cap', 'filter_cap', a.shaft('filter_cap_axis', 0, (d['filter_y'], d['filter_z'])), own='axis')
    a.fixed('pump_cover', 'pump_cover', a.shaft('pump_cover_axis', 0, (d['pump_y'], d['pump_z'])), own='axis')
    if d['oil_cooler'] != 'none':
        # Beside the engine, out of the front tyre's path. Its place on the bike is not chosen
        a.frame('cooler_place', (-190, -120, 90), (0, 0, 1), (0, 1, 0))
        a.fixed('oil_cooler', 'oil_cooler', 'cooler_place')
    a.add(f"pose front_top = [spin: {d['front_lean']:g} deg]")
    a.add(f"pose rear_top = [spin: {360 - d['rear_lean']:g} deg]")
    a.lines += ['}', '']
    return a


# What each part's shape mainly rests on, for the Accuracy tab. Every part's own file lists its sourced dimensions
BASIS = {
    'measured': ('Measured on a scan', 'green', 'The outside faces and shaft positions were measured on a scan of an SXV 550 engine. The inside is assumed.',
                 'cover generator_cover clutch_casing clutch_cover filter_cap pump_cover head output_shaft selector_shaft'),
    'documented': ('Size from Aprilia', 'blue', 'The main size, tooth count or number of parts is in the service manual or the parts catalogue. The detail is simplified.',
                   'shell bearing roller_bearing o_ring head_bolt rod_bolt gudgeon_pin rocker_shaft bucket friction_plate steel_plate fork_shaft oil_seal plug primary_pinion '
                   'lay_gear lay_sprocket small_gear starter_double starter_idler case_screw cam_sprocket mainshaft output_gear front_sprocket clutch_basket hex_nut'),
    'scaled': ('Scaled from pictures', 'yellow', "Scaled from Aprilia's section drawing or from photographs, to about 1 to 3 mm.",
               'original_left original_right crank barrel flywheel stator cam_chain lay_shaft cam_front cam_rear starter_ring starter valve bearing_ring bearing_plate plate_screw'),
    'assumed': ('Assumed shape', 'red', 'The shape is assumed. It fits the space and the documented numbers, but no source shows it.', None)}


def accuracy_tab(a, d, rows):
    """A tab that colours every part by what its shape rests on."""
    files = dict(re.findall(r'use (\w+) = part\("(\w+)\.part"', '\n'.join(a.lines)))
    known = {f: k for k, (_, _, _, fs) in BASIS.items() if fs for f in fs.split()}
    assert set(known) <= set(files.values()) | set(parts.PARTS), set(known) - set(files.values())
    out = []
    for key, (name, color, note, _) in BASIS.items():
        used = [n for n, f in files.items() if known.get(f, 'assumed') == key]
        out.append({'name': name, 'parts': used, 'color': color, 'value': f'{len(used)} parts', 'note': note})
    count = {s: sum(r['status'] == s for r in rows.values()) for s in ('measured', 'documented', 'calculated', 'scaled', 'assumed')}
    for s, n in count.items():
        out.append({'name': f'Dimensions {s}', 'value': str(n)})
    return {'title': 'Accuracy', 'about': "Shows what each part's shape is based on", 'show': 'model', 'format': '3.148',
            'headline': 'Basis of each shape', 'note': "Click a row for its parts. Each part's file lists its own dimensions and their sources.",
            'look': 'home', 'rows': out}


D18 = 'Not yet accepted (D-18, proposed by Claude).'
D30 = 'Accepted on 25 December 2026 (D-30).'


def changes_tab(d, o):
    """What the modified engine d changes from the original o. Drawn changes colour their parts; the rest change no drawn shape."""
    drawn = []
    if d['ratio'] != o['ratio']:
        drawn.append(('Pistons', ['front_piston', 'rear_piston'], f"{d['ratio']}:1", f"Compression {d['ratio']}:1 in place of {o['ratio']}:1, from a dish {d['dish']:.2f} mm deep in the crown. New forged pistons (D-15). The original pistons stay in for a first build only if they are sound and not the early flat-top type (D-18)."))
    if d['bucket_finish'] != o['bucket_finish']:
        drawn.append(('Proposal: inlet buckets', [f'{c}_inlet_bucket_{k}' for c in ('front', 'rear') for k in 'ab'], d['bucket_finish'], f'Same shape, with a hard carbon coating. Ask the rebuilder which buckets are fitted before buying any, and clean the oil jet in each head. {D18}'))
    if d['start_teeth'] != o['start_teeth']:
        ring, *others = d['start_teeth'].split(':')
        teeth = f"{others[0]}/{ring}, {' and '.join(others[1:])} teeth"
        ring, *others = o['start_teeth'].split(':')
        drawn.append(('Proposal: later starter gears', ['starter_double', 'starter_idler', 'starter_ring'], teeth, f"Aprilia's later set, from engine 2439, in place of {others[0]}/{ring}, {' and '.join(others[1:])} teeth. Fit it only if the early set is there. {D18}"))
    if d['fly_added']:
        drawn.append(('Flywheel', ['flywheel'], f"+{d['fly_added']} g", 'Metal added to the rim. Only after the crank taper has been measured (D-15). It clears the drawn cover by about 1.5 mm, but the inside of the cover is assumed.'))
    if d['main_bearing'] == 'roller':
        drawn.append(('Input shaft bearing', ['main_bearing_right'], 'NUP 205 ECP', f'In place of the ball bearing of the same size at the clutch end. The ball bearing is calculated to reach 0.83 of its target in the hardest pull in first gear. What holds the shaft endways is not settled. {D30}'))
    if d['oil_cooler'] != 'none':
        drawn.append(('Oil cooler', ['oil_cooler'], 'About 45 W/K', f"A stand-in for size only. It is drawn beside the engine to keep it out of the front tyre's path. Its place is not chosen, and it has not been checked against the frame, the radiator or the rider's leg. The thermostat and hoses are not drawn. {D30}"))
    rest = [
        ('Rev limit', '10,000 rpm', 'In place of 11,500, set in the engine computer (D-15).'),
        ('Rear sprocket', '44 teeth', 'In place of 48. The front sprocket stays at 15 teeth. The rear sprocket is not part of the engine, so it is not drawn (D-15).'),
        ('Engine oil', '2.1 litres', 'In place of 1.25 at each change. Change it every 25 hours to start with, and take an oil sample by 12 hours (D-15). This may need a larger oil tank. That has not been checked, and no tank is drawn.'),
        ('Valve springs', 'Original', 'Kept for a first build if they measure within limits (D-15).'),
        ('Proposal: barrel height', 'Measure', f'If the rebuilder has no record, measure each barrel above the case at four points when the heads are next off. {D18}'),
        ('Proposal: pump seals', 'New', f'Oil pump and water pump shaft seals, unless the rebuild renewed them. {D18}'),
        ('Proposal: rod screws', 'New', f'New screws whenever a rod is opened, tightened by measured stretch. {D18}'),
        ('Proposal: generator fixings', 'Check', f'Refit the stator screws with fresh thread lock, and check the flywheel nut. {D18}'),
        ('Proposal: starting', 'Free the valves', f'Free the decompression valves, and crank for no more than 6 seconds. {D18}')]
    if not d['fly_added']:
        rest.insert(0, ('Flywheel weight', 'None', f'No added weight on the first build, in place of up to 250 g under D-15. {D30}'))
    rows = [{'name': n, 'parts': p, 'color': c, 'value': v, 'note': t} for (n, p, v, t), c in zip(drawn, ('yellow', 'blue', 'green', 'orange', 'red', 'purple', 'cyan'))]
    rows += [{'name': n, 'value': v, 'note': t} for n, v, t in rest]
    return {'title': 'Changes', 'about': 'Shows what differs from the unmodified engine', 'show': 'model', 'format': '3.148',
            'headline': 'Changes from the original', 'look': 'home', 'rows': rows,
            'note': 'Every other part is the same as in the unmodified engine. D-15, D-18 and D-30 are decisions in docs/decisions.md. All of it is a draft.'}


def try_tab(d):
    """The crank turning over, with the covers and cases made see-through."""
    see = lambda t, n, o, b=None: {'t': t, 'for': 0.8, 'change': n, 'opacity': o, **({'button': b} if b else {})}
    covers = ['generator_cover', 'clutch_casing', 'clutch_cover', 'filter_cap', 'pump_cover']
    tops = ['front_cover', 'rear_cover', 'front_head', 'rear_head', 'front_barrel', 'rear_barrel', 'case_left', 'case_right']
    steps = [{'t': 0.4, 'for': 1, 'set': 'run', 'to': 1, 'button': 'Turn it over'}]
    steps += [see(4, n, 0.08, 'See through the covers' if i == 0 else None) for i, n in enumerate(covers)]
    steps += [see(8, n, 0.12, 'See through the castings' if i == 0 else None) for i, n in enumerate(tops)]
    steps += [see(18, n, 1, 'Make it solid' if i == 0 else None) for i, n in enumerate(covers + tops)]
    return {'title': 'Try it', 'about': 'Turns the crank slowly, so that the pistons, valves and gears can be watched. Nothing burns, and no force is worked out',
            'show': 'world', 'format': '3.148', 'physics': 7, 'result': 'illustrated', 'place': 'garage',
            'design': {'fixed': True, 'at': [0, 0, 130], 'captive': ['all']},
            'props': {'stand': {'fixed': True, 'material': 'Steel', 'shapes': [{'box': [150, 300, 30], 'at': [0, 30, 15], 'color': '#6b7078', 'round': 4}]}},
            'camera': {'from': [40, 14], 'at': [0, 20, 240], 'span': 620},
            'sliders': [{'name': 'Crank speed', 'id': 'revs', 'range': ['5 rpm', '60 rpm'], 'value': '20 rpm', 'step': '5 rpm', 'shownAs': 'spin (rpm)'}],
            'electronics': {'loop': {'n': 'smooth(run, 0.5) * revs'}, 'outputs': [{'motor': 'spin', 'speed': 'n', 'most': '60 N·m'}]},
            'scenes': [{'title': 'Turn it over', 'seconds': 20, 'expect': [], 'steps': steps}]}


TITLES = {'unmodified': 'Unmodified Aprilia RXV 450 engine', 'modified': 'Modified Aprilia RXV 450 engine'}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('variant', choices=TITLES)
    p.add_argument('out', type=pathlib.Path)
    p.add_argument('--case', type=pathlib.Path, help='folder with the two case half files')
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    rows = register(args.variant)
    d = names(rows)
    write_parts(args.out, d, rows)
    a = assembly(d, TITLES[args.variant])
    (args.out / 'main.asm.txt').write_text('\n'.join(a.lines))
    tabs = {'accuracy': accuracy_tab(a, d, rows), 'try_it': try_tab(d)}
    if args.variant == 'modified':
        tabs['changes'] = changes_tab(d, names(register('unmodified')))
    for name, tab in tabs.items():
        (args.out / f'{name}.tab.txt').write_text(json.dumps(tab, ensure_ascii=False, indent=1) + '\n')
    if args.case:
        for f in ('original_left.part.txt', 'original_right.part.txt'):
            shutil.copy(args.case / f, args.out / f)


if __name__ == '__main__':
    main()
