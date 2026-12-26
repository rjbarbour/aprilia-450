# Generator for the engine's assembly files: main.asm and one .asm per sub-assembly.
# Source of truth for the assembly structure. Run after cases.py:  python3 model/generators/asm.py
# Frames are read from the generated case files, so the sub-assemblies place their parts on the same axes as the cases.
import pathlib, re, json, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
CHAIN = json.load(open(paths.GENERATORS / 'chainpath.json'))   # written by chainpath.py
FITS = json.load(open(paths.GENERATORS / 'fits.json'))   # written by cases.py
OIL = json.load(open(paths.GENERATORS / 'oil.json'))   # written by cases.py
PUMP = json.load(open(paths.GENERATORS / 'pump.json'))   # written by pump.py
COOLER = json.load(open(paths.GENERATORS / 'cooler.json'))   # written by cooler.py
COOLANT = json.load(open(paths.GENERATORS / 'coolant.json'))   # written by coolant.py: where the coolant hoses' clips stand
P = str(pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else paths.PROJECT) + '/'

def read_frames(fname):
    lets, frames = [], {}
    for line in open(P + fname):
        s = line.strip()
        m = re.match(r'param (\w+): length = ([-\d.]+)', s)
        if m: lets.append((m.group(1), m.group(2)))
        m = re.match(r'let (\w+) = ([-\d. a-z]+)$', s)
        if m: lets.append((m.group(1), m.group(2).strip()))
        m = re.match(r'frame (\w+) = (place\(.*\))$', s)
        if m: frames[m.group(1)] = m.group(2)
    return dict(lets), frames
LL, FL = read_frames('case_left.part.txt')
LR, FRt = read_frames('case_right.part.txt')
LETS = dict(LL); LETS.update(LR)
FRAMES = dict(FL)
for k, v in FRt.items():
    FRAMES[k if k not in FL or FL[k] == v else 'right_' + k] = v
for k in ('main_shell', 'main_bearing', 'out_bearing', 'shell_pin'):
    FRAMES['left_' + k] = FL[k]
FRAMES['right_lay_bearing'] = 'place(origin: [-101.5, lay_y, lay_z], z: [1, 0, 0], x: [0, 1, 0])'   # in the clutch cover: its face is at -95, bearing 6.5 in
FRAMES['rotor_seat'] = 'place(origin: [94, 0, 0], z: [1, 0, 0], x: [0, 1, 0])'                     # as crank.rotor_seat and left_cover.stator_seat
for k in ('feed_union', 'return_union', 'guard_screw_a', 'guard_screw_b'): FRAMES[k + '_seat'] = FRAMES.pop(k)   # these names are bodies
FRAMES['cooler_seat'] = COOLER['seat']; FRAMES['world'] = 'place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])'
FRAMES['sprag_seat'] = 'place(origin: [79.5, 0, 0], z: [1, 0, 0], x: [0, 1, 0])'

def _size(part, name):
    import re
    return re.search(r'param %s: length = ([\d.]+)' % name, open(P + part + '.part.txt').read()).group(1)

class Asm:
    def __init__(self, fname, title, note=None, frames=()):
        self.fname = fname; self.L = ['partdown 2', 'assembly "%s" {' % title]
        if note: self.L.append('  // ' + note)
        need = set()
        for f in frames:
            for w in re.findall(r'[a-z_]+', FRAMES[f]):
                if w in LETS: need.add(w)
        for k in LETS:
            if k in need: self.L.append('  let %s = %s' % (k, LETS[k]))
        for f in frames: self.L.append('  frame %s = %s' % (f, FRAMES[f]))
        self.bodies = []
    def a(self, s=''): self.L.append(s)
    def use(self, n, f, **kw):
        args = ''.join(', %s: %s' % (k, v) for k, v in kw.items())
        self.a('  use %s = part("%s.part"%s)' % (n, f, args)); self.bodies.append(n)
    def fix(self, n, A, B, same=True, off=None):
        s = '  joint %s = fixed(%s, %s' % (n, A, B)
        if same: s += ', same_way: true'
        if off: s += ', offset_a: place(origin: [%s], z: [0, 0, 1])' % off
        self.a(s + ')')
    def write(self):
        self.a('}'); open(P + self.fname + '.asm.txt', 'w').write('\n'.join(self.L) + '\n')

SUBS = {}   # instance name in main -> Asm

def sub(inst, fname, title, note=None, frames=()):
    s = Asm(fname, title, note, frames); SUBS[inst] = s; return s

# ---------------------------------------------------------------- crank train
c = sub('crank_train', 'crank_train', 'Crank train',
        'spin is crank angle and drives everything else; the crankpin is straight up at 0. Front piston is at top dead centre at 49.9 deg, rear at 332.9 deg',
        ('crank_axis', 'front_deck', 'rear_deck', 'left_main_shell', 'right_main_shell', 'left_shell_pin', 'right_shell_pin', 'thrust_inner', 'thrust_outer'))
c.use('crank', 'crank', feed_x=OIL['feed_x'])   # the journal oil hole follows the case feeds: one definition, in cases.py
c.a('  joint spin = revolute(crank_axis, crank.axis, same_way: true, at: 0 deg)')
for i in (1, 2, 3, 4): c.use('balance_plug_%d' % i, 'balance_plug'); c.fix('balance_plug_%d_in' % i, 'crank.plug_%d' % i, 'balance_plug_%d.base' % i)
c.use('main_shell_left', 'main_shell', groove_at=OIL['feed_x'] - 47, feed_turn='%s deg' % OIL['shell_turn'], stop_side=1, stop_turn='%s deg' % FITS['stop_turn']); c.fix('main_shell_left_in', 'left_main_shell', 'main_shell_left.base')
c.use('main_shell_right', 'main_shell', groove_at=47 - OIL['feed_x'], feed_turn='%s deg' % OIL['shell_turn'], stop_side=-1, stop_turn='%s deg' % FITS['stop_turn']); c.fix('main_shell_right_in', 'right_main_shell', 'main_shell_right.base')
c.use('timing_gear', 'timing_gear'); c.fix('timing_gear_on', 'crank.timing_seat', 'timing_gear.axis')
c.use('primary_pinion', 'primary_pinion'); c.fix('pinion_on', 'crank.pinion_seat', 'primary_pinion.axis')
for sd in ('left', 'right'): c.use('shell_pin_' + sd, 'shell_pin'); c.fix('shell_pin_%s_in' % sd, sd + '_shell_pin', 'shell_pin_%s.base' % sd)
# The crank is held endways by two washers, one each side of the right main bearing. They stand against the case, with the running clearance on the crank's side
c.use('thrust_washer_inner', 'thrust_washer', inner=44, outer=53, thick=2); c.fix('thrust_washer_inner_in', 'thrust_inner', 'thrust_washer_inner.axis')
c.use('thrust_washer_outer', 'thrust_washer', inner=36, outer=50, thick=1.4); c.fix('thrust_washer_outer_in', 'thrust_outer', 'thrust_washer_outer.axis')
c.use('primary_shim', 'thrust_washer', inner=33.4, outer=44, thick=1); c.fix('primary_shim_on', 'crank.pinion_seat', 'primary_shim.axis', off='0, 0, 12')
c.use('primary_key', 'parallel_key', length=21); c.fix('primary_key_in', 'crank.pinion_key', 'primary_key.base')
c.use('rotor_key', 'woodruff_key', width=3, height=5, disc=13); c.fix('rotor_key_in', 'crank.rotor_key', 'rotor_key.top')
c.use('primary_nut', 'primary_nut'); c.fix('primary_nut_on', 'crank.nut_seat', 'primary_nut.axis')
c.a('  fit primary_nut_thread = threaded(primary_nut, crank, pitch: 1.25)')
for cy, deck, rod_at, pis_at, same in (('front', 'front_deck', 60.39, 2.2, False), ('rear', 'rear_deck', -33.27, 9.42, True)):
    c.a('')
    c.use(cy + '_rod', 'rod'); c.use(cy + '_cap', 'rod', piece=1)
    c.a('  joint %s_big_end = revolute(crank.pin_%s, %s_rod.big, same_way: true, free: true, at: %s deg)' % (cy, cy, cy, rod_at))
    c.fix(cy + '_cap_on', cy + '_rod.base', cy + '_cap.base')
    c.use(cy + '_bush', 'small_end_bush', outer=19); c.fix(cy + '_bush_in', cy + '_rod.small', cy + '_bush.axis')
    c.use(cy + '_rod_shell', 'shell', inner=35, outer=38, width=17); c.fix(cy + '_rod_shell_in', cy + '_rod.big', cy + '_rod_shell.base')
    c.use(cy + '_bolt_a', 'rod_bolt'); c.fix(cy + '_bolt_a_in', cy + '_cap.bolt_a', cy + '_bolt_a.head', same=False)
    c.use(cy + '_bolt_b', 'rod_bolt'); c.fix(cy + '_bolt_b_in', cy + '_cap.bolt_b', cy + '_bolt_b.head', same=False)
    for nm in ('a', 'b'): c.use('%s_cap_pin_%s' % (cy, nm), 'dowel_pin', d=2.5, length=8); c.fix('%s_cap_pin_%s_in' % (cy, nm), '%s_rod.dowel_%s' % (cy, nm), '%s_cap_pin_%s.joint_face' % (cy, nm))
    c.use(cy + '_piston', 'piston')
    c.a('  joint %s_stroke = prismatic(%s, %s_piston.slide, same_way: true, free: true, limit: -40..14, at: %s)' % (cy, deck, cy, pis_at))
    c.a('  close %s_small_end = revolute(%s_rod.small, %s_piston.pin%s)' % (cy, cy, cy, ', same_way: true' if same else ''))
    c.use(cy + '_pin', 'wrist_pin'); c.fix(cy + '_pin_in', cy + '_piston.pin', cy + '_pin.base')
    c.use(cy + '_ring_top', 'piston_ring', height=0.97, radial=2.3); c.fix(cy + '_ring_top_in', cy + '_piston.ring_top', cy + '_ring_top.base')
    c.use(cy + '_ring_second', 'piston_ring', height=0.97, radial=2.3); c.fix(cy + '_ring_second_in', cy + '_piston.ring_second', cy + '_ring_second.base')
    c.use(cy + '_ring_oil', 'piston_ring', height=1.97); c.fix(cy + '_ring_oil_in', cy + '_piston.ring_oil', cy + '_ring_oil.base')
    for nm in ('a', 'b'):
        c.use('%s_clip_%s' % (cy, nm), 'pin_circlip'); c.fix('%s_clip_%s_in' % (cy, nm), '%s_piston.clip_%s' % (cy, nm), '%s_clip_%s.base' % (cy, nm))
    for nm in ('a', 'b'): c.a('  fit %s_bolt_%s_thread = threaded(%s_bolt_%s, %s_rod, pitch: 1)' % (cy, nm, cy, nm, cy))
c.a('  pose front_top = [spin: 49.9 deg]')
c.a('  pose rear_top = [spin: 332.9 deg]')

# ---------------------------------------------------------------- timing drive
t = sub('timing', 'timing_drive', 'Timing drive',
        '25 to 38 tooth gears to the lay shaft, then 19 to 25 tooth chain sprockets to each cam, so the cams turn at half crank speed. lay_turn is tied to the crank in main.asm',
        ('lay_axis', 'lay_bearing', 'lay_circlip_seat', 'right_lay_bearing', 'chain_front', 'chain_rear'))
t.use('lay_shaft', 'lay_shaft')
t.a('  joint lay_turn = revolute(lay_axis, lay_shaft.axis, same_way: true, free: true, at: 0 deg)')
t.use('lay_gear', 'lay_gear'); t.fix('lay_gear_on', 'lay_shaft.axis', 'lay_gear.axis', off='0, 0, -77')
t.use('lay_sprocket_left', 'lay_sprocket_left'); t.fix('lay_sprocket_left_on', 'lay_shaft.axis', 'lay_sprocket_left.axis')
t.use('lay_gear_key', 'parallel_key'); t.fix('lay_gear_key_in', 'lay_shaft.gear_key', 'lay_gear_key.base')
# The lay shaft is held endways by a bronze washer between its gear and the right case, and by a spacer between the left sprocket and the left bearing, 0.1 mm of clearance in all
t.use('lay_washer', 'bronze_washer'); t.fix('lay_washer_on', 'lay_axis', 'lay_washer.axis', off='0, 0, -66.9')
t.use('lay_spacer', 'thrust_washer', inner=12.1, outer=16, thick=4.5); t.fix('lay_spacer_on', 'lay_shaft.axis', 'lay_spacer.axis', off='0, 0, 73.5')
t.use('lay_screw', 'low_head_screw'); t.fix('lay_screw_in', 'lay_sprocket_left.screw_seat', 'lay_screw.seat')
t.a('  fit lay_screw_thread = threaded(lay_screw, lay_shaft, pitch: 1)')
t.use('lay_bearing_left', 'bearing', bore=12, outer=21, width=5); t.fix('lay_bearing_left_in', 'lay_bearing', 'lay_bearing_left.base')
t.use('lay_circlip', 'circlip', bore=21); t.fix('lay_circlip_in', 'lay_circlip_seat', 'lay_circlip.base')
t.use('lay_bearing_right', 'bearing', bore=15, outer=32, width=9); t.fix('lay_bearing_right_in', 'right_lay_bearing', 'lay_bearing_right.base')
# The guide and blade are drawn in the chain's own axes, so they go on the same frames as the chains (chainpath.py)
for cy in ('front', 'rear'):
    for n in ('chain', 'guide', 'blade', 'blade_face'):
        t.use('%s_%s' % (cy, n), {'chain': 'cam_chain'}.get(n, 'chain_' + n), **({'foot': CHAIN['foot_' + cy]} if n == 'guide' else {})); t.fix('%s_%s_on' % (cy, n), 'chain_' + cy, '%s_%s.base' % (cy, n))
    t.use(cy + '_face_pin', 'dowel_pin', d=CHAIN['blade']['pin'][1], length=10); t.fix(cy + '_face_pin_in', cy + '_blade.face_pin', cy + '_face_pin.joint_face')

# ---------------------------------------------------------------- cylinders, each in its own axes: origin on the case deck, Z up the bore
sys.path.insert(0, str(paths.GENERATORS)); import camgeom
CAM = camgeom.CAM                    # each camshaft's hand, turns per crank turn and angle at crank 0, defined once in model/generators/camgeom.py
PER_TURN = camgeom.PER_TURN          # mm of exhaust valve travel per turn of the rocker, defined once in model/generators/camgeom.py
def _rocker_at(cy):
    # Where the exhaust rocker stands with the crank at its starting angle. The valves are geared to the rocker from this pose, so it
    # must be the swing that the exhaust lobe really gives there, or the valves sit off their seats all the way round.
    # The lift curve is the one model/generators/camlobes.py drew the lobe from; full lift comes when the lobe points straight up the head.
    import json, re, numpy as np
    c = json.load(open(paths.GENERATORS / 'camlobes.json'))['exhaust']
    centre = float(re.search(r'param exhaust_centre: angle = ([\d.]+)', open(P + 'camshaft.part.txt').read()).group(1))
    hand, ratio, cam_at = CAM[cy]; a = (cam_at + hand * centre + 180) % 360 - 180          # cam angle from full exhaust lift
    lift = float(np.interp(abs(a), c['alpha_deg'], c['valve_lift_curve'], right=0))
    return round(-lift * 360 / PER_TURN, 3) + 0.0                                          # the + 0.0 turns a minus zero into zero
ROCK = {cy: _rocker_at(cy) for cy in ('front', 'rear')}
EX_BASE = camgeom.ex_base()       # the lift pin and the outline that the rocker follows both stand on the exhaust lobe's base circle
for part in ('camshaft', 'decomp_lift_pin'):
    drawn = float(re.search(r'param ex_base: length = ([\d.]+)', camgeom.read(part)).group(1))
    if drawn != EX_BASE: raise SystemExit('%s.part.txt has %s mm for the exhaust base circle, and the head and rocker leave %s mm: change param ex_base there' % (part, drawn, EX_BASE))
PAD_AT = camgeom.pad_at()         # the lift pin meets the roller from this direction
drawn = float(re.search(r'param pad_at: angle = ([\d.]+)', camgeom.read('camshaft')).group(1))
if drawn != PAD_AT: raise SystemExit('camshaft.part.txt has the roller at %s degrees, and the head and rocker put it at %s: change param pad_at there' % (drawn, PAD_AT))
INJ = {'front': (20, 1), 'rear': (20, 1)}   # injector boss angle about the bore, and connector side
def _let(part, name): return re.search(r'let %s = (-?[\d.]+)' % name, open(P + part + '.part.txt').read()).group(1)
FACE = float(_size('barrel', 'height')) + float(re.search(r'gasket = extrude\(plan, ([\d.]+)\)', open(P + 'head_gasket.part.txt').read()).group(1))     # the head's gasket face above the case deck
def cylinder(cy):
    hand, ratio, cam_at = CAM[cy]
    s = sub(cy, cy + '_cylinder', cy.capitalize() + ' cylinder',
            'Own axes: origin on the crankcase deck at the bore centre, Z up the bore, so sections on X and Y are on the cylinder axis. cam_turn is tied to the crank in main.asm')
    s.a('  param held: count = 0 in 0..1 "Decompressor: 1 as when starting, 0 as when running"')
    s.a('  param proud: length = 0.9 in 0.4..1.2 "Decompressor lift pin, height above the exhaust lobe\'s base circle when starting"')     # one figure for the pin and for the outline that the rocker follows
    s.use('barrel', 'barrel', hand=hand); s.fix('barrel_on', 'world', 'barrel.base')
    s.use('spigot_ring', 'spigot_ring'); s.fix('spigot_ring_in', 'barrel.ring_seat', 'spigot_ring.base')
    s.use('case_pin', 'dowel_pin'); s.fix('case_pin_in', 'barrel.case_pin', 'case_pin.joint_face')
    for nm, at in (('a', '44, 40.5'), ('b', '-44, -40.5')): s.use('head_dowel_' + nm, 'ring_dowel', outer=14, inner=10.6); s.fix('head_dowel_%s_in' % nm, 'barrel.top', 'head_dowel_%s.joint_face' % nm, off=at + ', 0.375')
    s.use('gasket', 'head_gasket'); s.fix('gasket_on', 'barrel.top', 'gasket.base')
    s.use('head', 'head', hand=hand); s.fix('head_on', 'barrel.top', 'head.base', off='0, 0, 0.75')
    s.use('oil_ring', 'oil_ring'); s.fix('oil_ring_in', 'barrel.oil_ring_seat', 'oil_ring.base')
    s.use('oil_jet', 'oil_jet'); s.fix('oil_jet_in', 'head.oil_jet_seat', 'oil_jet.seat')
    s.use('oil_plug', 'oil_plug_flush', d=6); s.fix('oil_plug_in', 'head.oil_plug_seat', 'oil_plug.seat'); s.a('  fit oil_plug_thread = threaded(oil_plug, head, pitch: 1)')
    for k in 'ab': s.use('bridge_plug_' + k, 'oil_plug_flush', d=6); s.fix('bridge_plug_%s_in' % k, 'head.bridge_plug_' + k, 'bridge_plug_%s.seat' % k); s.a('  fit bridge_plug_%s_thread = threaded(bridge_plug_%s, head, pitch: 1)' % (k, k))
    s.use('wall_plug', 'oil_plug_flush', d=6); s.fix('wall_plug_in', 'head.wall_plug', 'wall_plug.seat'); s.a('  fit wall_plug_thread = threaded(wall_plug, head, pitch: 1)')
    i = 0
    for sx in (44, -44):
        for sy in (40.5, -40.5):
            i += 1
            # the nut stands on a washer on the head's seat: the seats beside the inlet runner are higher than those on the cam box floor
            seat = FACE + float(_let('head', 'ex_nut_seat' if sy > 0 else 'in_nut_seat'))
            s.use('washer_%d' % i, 'head_washer'); s.fix('washer_%d_on' % i, 'barrel.base', 'washer_%d.seat' % i, off='%s, %s, %g' % (sx, sy, seat))
            s.use('stud_%d' % i, 'stud', nut_at=round(seat + float(_size('head_washer', 'thick')), 3)); s.fix('stud_%d_in' % i, 'barrel.base', 'stud_%d.base' % i, off='%s, %s, 0' % (sx, sy))
            s.use('stud_nut_%d' % i, 'stud_nut'); s.fix('stud_nut_%d_on' % i, 'barrel.base', 'stud_nut_%d.seat' % i, off='%s, %s, %g' % (sx, sy, seat + float(_size('head_washer', 'thick')))); s.a('  fit stud_nut_%d_thread = threaded(stud_nut_%d, stud_%d, pitch: 1.25)' % (i, i, i))
    def small_valve_parts(v, seat, tip, shim, guide, tall):
        # lengths along the valve, in mm above its face: spring seat, end of the stem, shim thickness, guide's lower end and length
        s.use(v + '_collets', 'valve_collets', seat=seat); s.fix(v + '_collets_on', v + '_valve.base', v + '_collets.base')
        s.use(v + '_shim', 'valve_shim', foot=tip, thick=shim); s.fix(v + '_shim_on', v + '_valve.base', v + '_shim.base')
        s.use(v + '_guide', 'valve_guide', foot=guide, tall=tall); s.fix(v + '_guide_in', 'head.' + v, v + '_guide.base')
        s.use(v + '_seal', 'stem_seal', top=guide + tall); s.fix(v + '_seal_on', 'head.' + v, v + '_seal.base')
    for v in ('in_a', 'in_b'):
        s.use(v + '_bucket', 'bucket')
        s.a('  joint %s_lift = prismatic(head.%s, %s_bucket.base, same_way: true, free: true, limit: -9..1, at: 0)' % (v, v, v))
        s.use(v + '_valve', 'valve'); s.fix(v + '_valve_in', v + '_bucket.base', v + '_valve.base')
        s.use(v + '_seat', 'valve_seat'); s.fix(v + '_seat_in', 'head.' + v, v + '_seat.base')
        s.use(v + '_retainer', 'retainer'); s.fix(v + '_retainer_on', v + '_valve.base', v + '_retainer.base')
        s.use(v + '_spring', 'valve_spring'); s.fix(v + '_spring_in', 'head.' + v, v + '_spring.base')
        small_valve_parts(v, 47, 77.7, 2.7, 28, 28)
    s.use('rocker', 'rocker')
    s.a('  joint rocker_swing = revolute(head.rocker_axis, rocker.pivot, same_way: true, free: true, limit: -14..2 deg, at: %s deg)' % ROCK[cy])
    s.use('rocker_roller', 'rocker_roller'); s.fix('rocker_roller_on', 'rocker.pad', 'rocker_roller.axis')
    s.use('roller_pin', 'roller_pin'); s.fix('roller_pin_in', 'rocker.pad', 'roller_pin.axis')
    for v in ('ex_a', 'ex_b'):
        s.use(v + '_seat', 'valve_seat', head_d=25, od=27, bore=21); s.fix(v + '_seat_in', 'head.' + v, v + '_seat.base')
        s.use(v + '_valve', 'valve', head_d=25, length=75.7)
        s.a('  joint %s_lift = prismatic(head.%s, %s_valve.base, same_way: true, follows: rocker_swing, per_turn: %g, limit: -9..1, at: %s)' % (v, v, v, PER_TURN, round(ROCK[cy] * PER_TURN / 360, 3)))
        s.use(v + '_retainer', 'retainer', seat=45); s.fix(v + '_retainer_on', v + '_valve.base', v + '_retainer.base')
        s.use(v + '_spring', 'valve_spring', seat=45, wire=3.2, coil_d=17, coils=4, lift=6.7); s.fix(v + '_spring_in', 'head.' + v, v + '_spring.base')
        small_valve_parts(v, 45, 75.7, 2.1, 22, 30)
    s.use('cam', 'camshaft', hand=hand, held='held', proud='proud', ex_base=EX_BASE, pad_at='%g deg' % PAD_AT)
    s.a('  joint cam_turn = revolute(head.cam_axis, cam.axis, same_way: true, free: true, at: %s deg)' % cam_at)
    for v in ('in_a', 'in_b'): s.a('  close %s_ride = rides(%s_bucket.axle, cam.rim_%s, radius: 3000)' % (v, v, v))
    s.a('  close rocker_ride = rides(rocker.pad, cam.rim_ex, radius: 7)')
    s.use('cam_sprocket', 'cam_sprocket'); s.fix('cam_sprocket_on', 'cam.sprocket_seat', 'cam_sprocket.axis')
    s.use('cam_screw', 'low_head_screw', d=10, length=20, head_d=16, head_h=5.8); s.fix('cam_screw_in', 'cam_sprocket.screw_seat', 'cam_screw.seat')
    s.a('  fit cam_screw_thread = threaded(cam_screw, cam, pitch: 1)')
    s.use('cam_pin', 'dowel_pin', d=3, length=5); s.fix('cam_pin_in', 'cam.timing_pin', 'cam_pin.joint_face')
    # Washers each side of the rocker take up the 1.5 mm by which it could slide along its pins
    for nm, at in (('a', 21.55), ('b', -22.95)): s.use('rocker_washer_' + nm, 'thrust_washer', inner=12.1, outer=18, thick=1.4); s.fix('rocker_washer_%s_on' % nm, 'head.rocker_axis', 'rocker_washer_%s.axis' % nm, off='0, 0, %s' % at)
    for nm, at in (('blade_pivot', 'blade_pivot'), ('guide_screw_a', 'guide_screw_a'), ('guide_screw_b', 'guide_screw_b')):
        s.use(nm, 'chain_screw'); s.fix(nm + '_in', 'barrel.' + at, nm + '.seat')
    s.use('tensioner', 'chain_tensioner'); s.fix('tensioner_on', 'head.tensioner_seat', 'tensioner.seat')
    s.use('plunger', 'tensioner_plunger', reach=CHAIN['reach_' + cy]); s.fix('plunger_in', 'head.tensioner_seat', 'plunger.axis')
    for nm in ('a', 'b'):
        s.use('tensioner_screw_' + nm, 'tensioner_screw'); s.fix('tensioner_screw_%s_in' % nm, 'tensioner.screw_' + nm, 'tensioner_screw_%s.seat' % nm)
    # The decompressor turns with the camshaft. held swaps it between its two rest positions; the angles and the lift are those of the parts' slots
    s.a('  let shaft_turn = (1 - held) * 85.403 deg')
    s.a('  let weight_turn = held * -28.2 deg')
    s.a('  let pin_in = (1 - held) * -1.38')
    s.use('decomp_shaft', 'decomp_shaft'); s.a('  joint decomp_shaft_in = fixed(cam.decomp, decomp_shaft.axis, same_way: true, offset_a: place(origin: [0, 0, 0], z: [0, 0, 1], x: [cos(shaft_turn), sin(shaft_turn), 0]))')
    s.use('decomp_lift_pin', 'decomp_lift_pin', proud='proud', ex_base=EX_BASE); s.a('  joint decomp_lift_pin_in = fixed(cam.decomp, decomp_lift_pin.axis, same_way: true, offset_a: place(origin: [pin_in, 0, 0], z: [0, 0, 1]))')
    s.use('decomp_weight', 'decomp_weight'); s.a('  joint decomp_weight_on = fixed(cam.decomp_pivot, decomp_weight.pivot, same_way: true, offset_a: place(origin: [0, 0, 0], z: [0, 0, 1], x: [cos(weight_turn), sin(weight_turn), 0]))')
    s.use('decomp_pivot_pin', 'decomp_pin'); s.fix('decomp_pivot_pin_in', 'cam.decomp_pivot', 'decomp_pivot_pin.axis')
    s.use('decomp_stop_pin', 'decomp_pin'); s.fix('decomp_stop_pin_in', 'cam.decomp_stop', 'decomp_stop_pin.axis')
    s.use('decomp_spring', 'decomp_spring'); s.fix('decomp_spring_on', 'cam.decomp_pivot', 'decomp_spring.axis')
    for sd, nm in ((1, 'a'), (-1, 'b')):
        s.use('rocker_pin_' + nm, 'rocker_pin', side=sd); s.fix('rocker_pin_%s_in' % nm, 'head.base', 'rocker_pin_%s.base' % nm)
        s.use('cam_cap_' + nm, 'cam_cap', side=sd); s.fix('cam_cap_%s_on' % nm, 'head.base', 'cam_cap_%s.base' % nm)
        for k in 'ab': s.use('cap_dowel_%s_%s' % (nm, k), 'dowel_pin', d=4); s.fix('cap_dowel_%s_%s_in' % (nm, k), 'cam_cap_%s.dowel_%s' % (nm, k), 'cap_dowel_%s_%s.joint_face' % (nm, k))
        for end in ('front', 'rear'):
            s.use('cap_screw_%s_%s' % (nm, end), 'cam_cap_screw'); s.fix('cap_screw_%s_%s_in' % (nm, end), 'cam_cap_%s.screw_%s' % (nm, end), 'cap_screw_%s_%s.seat' % (nm, end))
    s.use('cover', 'valve_cover'); s.fix('cover_on', 'head.base', 'cover.base')
    for i, length in enumerate((20, 20, 20, 20, 50), 1): s.use('cover_screw_%d' % i, 'cover_screw', length=length)
    s.use('cover_screw_6', 'low_head_screw')     # M6 x 16, under the low roof
    for i in range(1, 7): s.fix('cover_screw_%d_in' % i, 'cover.screw_%d' % i, 'cover_screw_%d.seat' % i); s.a('  fit cover_screw_%d_thread = threaded(cover_screw_%d, head, pitch: 1)' % (i, i))
    s.use('plug', 'spark_plug'); s.fix('plug_in', 'head.plug', 'plug.base')
    s.use('plug_tube', 'plug_tube'); s.fix('plug_tube_in', 'head.plug_tube', 'plug_tube.foot'); s.use('plug_o_ring', 'plug_o_ring'); s.fix('plug_o_ring_in', 'cover.plug_ring', 'plug_o_ring.base')
    s.use('plug_cap', 'plug_cap'); s.fix('plug_cap_on', 'head.plug', 'plug_cap.base'); s.use('plug_lead', 'plug_lead'); s.fix('plug_lead_in', 'head.plug', 'plug_lead.base')
    turn, side = INJ[cy]
    s.use('throttle', 'throttle_body', injector_turn='%s deg' % turn, plug_side=side); s.fix('throttle_on', 'head.inlet_face', 'throttle.base')
    # the spacer between head and throttle body takes its two bores from those parts, so each size is written in one place
    s.use('inlet_spacer', 'inlet_spacer', head_bore=_size('head', 'inlet_d'), throttle_bore=_size('throttle_body', 'bore')); s.fix('inlet_spacer_on', 'head.inlet_face', 'inlet_spacer.base')
    s.use('inlet_o_ring_head', 'inlet_o_ring'); s.fix('inlet_o_ring_head_in', 'inlet_spacer.base', 'inlet_o_ring_head.base')
    s.use('inlet_o_ring_throttle', 'inlet_o_ring'); s.fix('inlet_o_ring_throttle_in', 'inlet_spacer.throttle_face', 'inlet_o_ring_throttle.base')
    for nm in ('a', 'b'):
        s.use('inlet_screw_' + nm, 'inlet_screw'); s.fix('inlet_screw_%s_in' % nm, 'throttle.screw_' + nm, 'inlet_screw_%s.seat' % nm)
        s.a('  fit inlet_screw_%s_thread = threaded(inlet_screw_%s, head, pitch: 1)' % (nm, nm))
    s.use('injector', 'injector'); s.fix('injector_in', 'throttle.injector_seat', 'injector.seat')
    s.use('fuel_cap', 'fuel_cap'); s.fix('fuel_cap_on', 'throttle.injector_seat', 'fuel_cap.seat')
    s.use('fuel_cap_screw', 'fuel_cap_screw'); s.fix('fuel_cap_screw_in', 'fuel_cap.screw_seat', 'fuel_cap_screw.seat')
    s.a('  fit fuel_cap_screw_thread = threaded(fuel_cap_screw, throttle, pitch: 0.8)')
    s.a('  fit plug_thread = threaded(plug, head, pitch: 1)')
    for nm in ('blade_pivot', 'guide_screw_a', 'guide_screw_b'): s.a('  fit %s_thread = threaded(%s, barrel, pitch: 1)' % (nm, nm))
    for nm in ('a', 'b'):
        for end in ('front', 'rear'): s.a('  fit cap_screw_%s_%s_thread = threaded(cap_screw_%s_%s, head, pitch: 1)' % (nm, end, nm, end))
    for nm in ('a', 'b'): s.a('  fit tensioner_screw_%s_thread = threaded(tensioner_screw_%s, head, pitch: 1)' % (nm, nm))
    return s
cylinder('front'); cylinder('rear')

# ---------------------------------------------------------------- gearbox and clutch
g = sub('gearbox', 'gearbox', 'Gearbox and clutch',
        'Carried over from the RXV: shafts with the five gear pairs at the original tooth counts, primary 22 to 56. main_turn is tied to the crank in main.asm; the other ratios here are to the mainshaft',
        ('main_axis', 'out_axis', 'left_main_bearing', 'right_main_bearing', 'left_out_bearing', 'right_out_bearing', 'plate_seat', 'plate_tap_1', 'plate_tap_2', 'plate_tap_3', 'out_seal_seat', 'input_seal_seat', 'shifter_seal_seat',
         'selector_axis', 'drum_axis', 'carrier_axis', 'front_fork_axis', 'rear_fork_axis', 'left_drum_bearing', 'drum_keeper', 'gear_sensor_seat', 'spring_pin_seat', 'world'))
R_MAIN = -0.3928571
# Each gear pair, 1 to 5: teeth, module and tooth phase of the output gear, its place along the shaft and the output shaft's turns for one of the crank's
# why: the pairs stand in the original's order from the clutch side, 1, 5, 3, 4, 2 (documented). The first drafts had them in the order 5, 4, 3, 2, 1, which its selector forks do not fit
# why: in neutral the output shaft is drawn at almost no speed, because a joint's ratio here cannot be 0
# rough: the places are drawn to fit between the case walls. On photographs the original's gears take up 80 to 85 mm (scaled), against 76 mm here
PAIRS = ((31, 2.616, 0.526, -32.55, 0.1520737), (25, 2.9602, 11.628, 31.65, 0.2042857), (23, 2.9602, 12.639, 1.45, 0.2562112), (24, 2.616, 8.18, 18.15, 0.3110119), (22, 2.616, 8.924, -19.05, 0.375))
def by_gear(values): return '[%s][gear]' % ', '.join('%g' % v for v in values)      # neutral first, then the five gears
g.a('  // 0 is neutral. The drum, the forks, the sliding gears and the speed of every gear follow this one number')
g.a('  param gear: count = 1 in 0..5 "Gear selected"')
g.a('  let out_ratio = [%s][gear]' % ', '.join('%.7f' % r for r in [1e-6] + [p[4] / R_MAIN for p in PAIRS]))
g.a('  let low_fork = %s' % by_gear((0, -3.5, 0, 3.5, 0, 0)))
g.a('  let second_fork = %s' % by_gear((0, 0, 3.5, 0, 0, 0)))
g.a('  let high_fork = %s' % by_gear((0, 0, 0, 0, 3.5, -3.5)))
def along(x, slide=None): return 'offset_a: place(origin: [0, 0, %s], z: [0, 0, 1])' % (x if not slide else '%s + %s' % (x, slide))
g.use('mainshaft', 'mainshaft')
g.a('  joint main_turn = revolute(main_axis, mainshaft.axis, same_way: true, free: true, at: 0 deg)')
g.use('output_shaft', 'output_shaft')
g.a('  joint output_turn = revolute(out_axis, output_shaft.axis, same_way: true, follows: main_turn, ratio: out_ratio, at: 0 deg)')
for n in (1, 2, 3):
    tt, m, ph, x, r = PAIRS[n - 1]
    g.use('output_gear_%d' % n, 'output_gear', teeth=tt, pitch_size=m, phase='%s deg' % ph, side=-1 if n > 1 else 1)
    g.a('  joint output_gear_%d_turn = revolute(out_axis, output_gear_%d.axis, same_way: true, follows: main_turn, ratio: %.7f, at: 0 deg, %s)' % (n, n, r / R_MAIN, along(x)))
for n, slide, kw in ((4, 'second_fork', dict(side=-1, flange=1.8, flange_dog=0.8)), (5, 'low_fork', dict(side=1))):
    tt, m, ph, x, r = PAIRS[n - 1]
    g.use('output_gear_%d' % n, 'sliding_gear', teeth=tt, pitch_size=m, phase='%s deg' % ph, **kw)
    g.a('  joint output_gear_%d_turn = revolute(out_axis, output_gear_%d.axis, same_way: true, follows: main_turn, ratio: out_ratio, at: 0 deg, %s)' % (n, n, along(x, slide)))
g.use('main_gear_3', 'sliding_gear', teeth=15, pitch_size=2.9602, phase='0 deg', bore=20.05, side=-1, groove_r=18.8, hub=3.2, dog_in=12.5, dog_out=17)
g.a('  joint main_gear_3_slide = fixed(mainshaft.axis, main_gear_3.axis, same_way: true, %s)' % along(PAIRS[2][3], 'high_fork'))
for n, tt, m in ((4, 19, 2.616), (5, 21, 2.616)):
    x, r = PAIRS[n - 1][3:]
    g.use('main_gear_%d' % n, 'output_gear', teeth=tt, pitch_size=m, phase='0 deg', bore=20.05, side=1 if n == 5 else -1, dog_in=12.5, dog_out=17)
    g.a('  joint main_gear_%d_turn = revolute(main_axis, main_gear_%d.axis, same_way: true, follows: main_turn, ratio: out_ratio * %.7f, at: 0 deg, %s)' % (n, n, R_MAIN / r, along(x)))
g.use('main_gear_2', 'main_gear_2'); g.fix('main_gear_2_on', 'mainshaft.axis', 'main_gear_2.axis', off='0, 0, %s' % PAIRS[1][3])
g.use('output_collar', 'output_collar'); g.fix('output_collar_on', 'output_shaft.axis', 'output_collar.axis')
g.use('collar_o_ring', 'o_ring', inner=25.12, cord=1.78, r_in=12.51, r_out=13.93, tall=2); g.fix('collar_o_ring_in', 'output_collar.ring_seat', 'collar_o_ring.base')
g.use('output_sprocket', 'output_sprocket'); g.fix('sprocket_on', 'output_shaft.axis', 'output_sprocket.axis')
for n in ('clutch_spacer', 'spacer_o_ring', 'clutch_bush', 'clutch_basket', 'clutch_hub', 'clutch_pack', 'clutch_nut'):
    g.use(n, n); g.fix(n + '_on', 'mainshaft.axis', n + '.axis')
g.use('pressure_plate', 'pressure_plate')
g.a('  // 0 with the clutch engaged, 1.5 with it released, and -1 engaged on plates worn by 1 mm. covers.release_turn is the arm that moves it: 7.3 deg where it meets new plates, -17.6 deg released')
g.a('  joint clutch_lift = prismatic(mainshaft.axis, pressure_plate.axis, same_way: true, limit: -1..1.6, at: 0)')
g.use('lifter_plate', 'lifter_plate'); g.fix('lifter_plate_on', 'pressure_plate.axis', 'lifter_plate.axis')
for i in range(1, 7):
    g.use('clutch_spring_%d' % i, 'clutch_spring'); g.fix('clutch_spring_%d_on' % i, 'clutch_hub.spring_%d' % i, 'clutch_spring_%d.base' % i)
    g.use('clutch_screw_%d' % i, 'countersunk_screw'); g.fix('clutch_screw_%d_in' % i, 'lifter_plate.screw_%d' % i, 'clutch_screw_%d.seat' % i)
    g.a('  fit clutch_screw_%d_thread = threaded(clutch_screw_%d, pressure_plate, pitch: 1)' % (i, i))
g.use('release_bearing', 'release_bearing'); g.fix('release_bearing_in', 'lifter_plate.bearing_seat', 'release_bearing.base')
g.use('release_piece', 'release_piece')
g.a('  joint release_piece_turn = revolute(release_bearing.outer, release_piece.base, same_way: true, follows: main_turn, ratio: 1, at: 0 deg)')
g.use('main_bearing_left', 'bearing', bore=17, outer=47, width=14, corner=1); g.fix('main_bearing_left_in', 'left_main_bearing', 'main_bearing_left.base')
# why: with first gear at the clutch end, a ball bearing here would be overloaded in the hardest first-gear pull (tools/duty). It has one rib, so it takes no part of the clutch release's push
g.use('main_bearing_right', 'roller_bearing_nj'); g.fix('main_bearing_right_in', 'right_main_bearing', 'main_bearing_right.base')
g.use('out_bearing_left', 'roller_bearing'); g.fix('out_bearing_left_in', 'left_out_bearing', 'out_bearing_left.base')
g.use('out_bearing_right', 'bearing', bore=17, outer=47, width=14, corner=1); g.fix('out_bearing_right_in', 'right_out_bearing', 'out_bearing_right.base')
g.use('bearing_plate', 'bearing_plate'); g.fix('bearing_plate_on', 'plate_seat', 'bearing_plate.seat')
for i in (1, 2, 3):
    g.use('plate_screw_%d' % i, 'plate_screw'); g.fix('plate_screw_%d_in' % i, 'plate_tap_%d' % i, 'plate_screw_%d.seat' % i)
g.use('out_seal', 'oil_seal', inner=32, outer=40, width=5); g.fix('out_seal_in', 'out_seal_seat', 'out_seal.base')
g.use('input_seal', 'oil_seal', inner=30); g.fix('input_seal_in', 'input_seal_seat', 'input_seal.base')
g.use('shifter_seal', 'oil_seal', inner=15, outer=21, width=3); g.fix('shifter_seal_in', 'shifter_seal_seat', 'shifter_seal.base')
# ---- gear selector: the original's parts on a new plate
# why: the parts are carried over from the original engine. Only the plate and its screws are new. Everything except the shaft, its spring and the spring's pin goes in with the plate
g.use('selector_shaft', 'selector_shaft'); g.fix('selector_shaft_in', 'selector_axis', 'selector_shaft.axis')
g.use('shaft_circlip', 'shaft_circlip', shaft=15); g.fix('shaft_circlip_on', 'selector_shaft.circlip', 'shaft_circlip.base')
g.use('return_spring', 'return_spring'); g.fix('return_spring_on', 'selector_axis', 'return_spring.axis')
g.use('return_pin', 'spring_pin'); g.fix('return_pin_in', 'spring_pin_seat', 'return_pin.seat')
g.use('selector_plate', 'selector_plate'); g.fix('selector_plate_in', 'world', 'selector_plate.base')
for i in range(1, 5):
    g.use('selector_screw_%d' % i, 'low_head_screw', length=20); g.fix('selector_screw_%d_in' % i, 'selector_plate.screw_%d' % i, 'selector_screw_%d.seat' % i)
for i in (1, 2):
    g.use('selector_dowel_%d' % i, 'ring_dowel', outer=8, inner=6.2, length=8); g.fix('selector_dowel_%d_in' % i, 'selector_plate.dowel_%d' % i, 'selector_dowel_%d.joint_face' % i)
g.use('shift_drum', 'shift_drum'); g.a('  joint drum_turn = revolute(drum_axis, shift_drum.axis, same_way: true, at: %s * 1 deg)' % by_gear((0, -60, 60, 120, 180, 240)))
g.use('drum_bearing_right', 'bearing', bore=25, outer=42, width=9); g.fix('drum_bearing_right_in', 'selector_plate.drum_bearing', 'drum_bearing_right.base')
g.use('drum_bearing_left', 'bearing', bore=25, outer=37, width=7); g.fix('drum_bearing_left_in', 'left_drum_bearing', 'drum_bearing_left.base', off='0, 0, 3.5')
g.use('drum_keeper_right', 'plate_screw'); g.fix('drum_keeper_right_in', 'selector_plate.keeper', 'drum_keeper_right.seat')
g.use('drum_keeper_left', 'plate_screw'); g.fix('drum_keeper_left_in', 'drum_keeper', 'drum_keeper_left.seat')
g.use('shift_ratchet', 'shift_ratchet'); g.fix('shift_ratchet_on', 'shift_drum.axis', 'shift_ratchet.axis')
g.use('ratchet_roller', 'dowel_pin', d=4, length=7); g.fix('ratchet_roller_in', 'shift_drum.roller', 'ratchet_roller.joint_face', off='0, 0, -1.4')
g.use('ratchet_screw', 'ratchet_screw'); g.fix('ratchet_screw_in', 'shift_drum.axis', 'ratchet_screw.axis')
g.use('pawl_carrier', 'pawl_carrier'); g.fix('pawl_carrier_in', 'carrier_axis', 'pawl_carrier.axis')
for p in 'ab':
    for n, part in (('pawl', 'shift_pawl'), ('pawl_pillar', 'pawl_pillar'), ('pawl_spring', 'pawl_spring')):
        g.use('%s_%s' % (n, p), part); g.fix('%s_%s_in' % (n, p), 'pawl_carrier.pawl_%s' % p, '%s_%s.base' % (n, p))
g.use('carrier_bush', 'fork_bush'); g.fix('carrier_bush_on', 'pawl_carrier.bush', 'carrier_bush.base')
g.use('lock_plate', 'lock_plate'); g.fix('lock_plate_on', 'world', 'lock_plate.base')
for p in 'ab': g.use('lock_screw_' + p, 'low_head_screw', length=12); g.fix('lock_screw_%s_in' % p, 'lock_plate.screw_' + p, 'lock_screw_%s.seat' % p)
g.use('index_lever', 'index_lever'); g.fix('index_lever_on', 'world', 'index_lever.base')
g.use('index_washer', 'washer'); g.fix('index_washer_on', 'selector_plate.lever_face', 'index_washer.base')
g.use('index_screw', 'low_head_screw', length=14); g.fix('index_screw_in', 'selector_plate.lever_face', 'index_screw.seat', off='0, 0, 1')
g.use('index_spring', 'index_spring'); g.fix('index_spring_on', 'selector_plate.lever_axis', 'index_spring.axis')
for name, part, axis, slide, x in (('fork_low', 'fork_rear', 'rear_fork_axis', 'low_fork', -11.8), ('fork_second', 'fork_rear', 'rear_fork_axis', 'second_fork', 10.9), ('fork_high', 'fork_front', 'front_fork_axis', 'high_fork', -5.8)):
    g.use(name, part); g.a('  joint %s_slide = fixed(%s, %s.axis, same_way: true, %s)' % (name, axis, name, along(x, slide)))
    g.use(name + '_bush', 'fork_bush'); g.fix(name + '_bush_on', name + '.bush', name + '_bush.base')
g.use('fork_shaft_front', 'fork_shaft'); g.fix('fork_shaft_front_in', 'front_fork_axis', 'fork_shaft_front.axis')
g.use('fork_shaft_rear', 'fork_shaft', length=93); g.fix('fork_shaft_rear_in', 'rear_fork_axis', 'fork_shaft_rear.axis')
g.use('gear_sensor', 'gear_sensor'); g.fix('gear_sensor_in', 'gear_sensor_seat', 'gear_sensor.base')
g.use('sensor_o_ring', 'o_ring'); g.fix('sensor_o_ring_in', 'gear_sensor.ring_seat', 'sensor_o_ring.base')
for a, b in (('lock_screw_a', 'selector_plate'), ('lock_screw_b', 'selector_plate'), ('index_screw', 'selector_plate')): g.a('  fit %s_thread = threaded(%s, %s, pitch: 1)' % (a, a, b))
g.a('  fit drum_keeper_right_thread = threaded(drum_keeper_right, selector_plate, pitch: 0.8)'); g.a('  fit ratchet_screw_thread = threaded(ratchet_screw, shift_drum, pitch: 1.25)')
for p in 'ab': g.use('sensor_screw_' + p, 'plate_screw'); g.fix('sensor_screw_%s_in' % p, 'gear_sensor.screw_' + p, 'sensor_screw_%s.seat' % p)
g.use('sensor_contact', 'sensor_contact'); g.fix('sensor_contact_in', 'shift_drum.contact', 'sensor_contact.base')
g.use('sensor_spring', 'sensor_spring'); g.fix('sensor_spring_in', 'shift_drum.contact', 'sensor_spring.base')

# ---------------------------------------------------------------- lubrication
o = sub('lube', 'lubrication', 'Lubrication', 'Dry sump: pump in the right case, filter and tank unions. pump_turn is tied to the crank in main.asm',
        ('oil_pump_axis', 'filter_seat', 'feed_union_seat', 'return_union_seat', 'breather_seat', 'cooler_feed_seat', 'main_plug_seat', 'relief_seat', 'tank_vent_seat', 'crank_breather_seat', 'reed_seat', 'separator_seat', 'thermostat_seat', 'cooler_return_seat', 'cooler_seat', 'jet_valve_seat', 'front_jet_seat', 'rear_jet_seat', 'exhaust_valve_seat', 'front_exhaust_jet_seat', 'pipe_valve_seat', 'rear_exhaust_jet_seat', 'well_strainer', 'drain_strainer', 'world'))
o.use('oil_pump', 'oil_pump'); o.fix('oil_pump_in', 'oil_pump_axis', 'oil_pump.axis')
o.use('oil_pump_gear', 'oil_pump_gear')
o.a('  joint pump_turn = revolute(oil_pump_axis, oil_pump_gear.axis, same_way: true, free: true, at: 0 deg)')
o.a("  // The pump's rotors and plates, from the inner end outwards. The outer rotors turn 4 times for 5 turns of the shaft")
for n, (name, (at, wide)) in enumerate(PUMP['sets'].items()):
    o.use('pump_inner_' + name, 'oil_pump_inner', wide=wide); o.fix('pump_inner_%s_on' % name, 'oil_pump_gear.axis', 'pump_inner_%s.axis' % name, off='0, 0, %g' % at)
    o.use('pump_outer_' + name, 'oil_pump_outer', wide=wide)
    o.a('  joint pump_outer_%s_turn = revolute(oil_pump.rotor_axis, pump_outer_%s.axis, same_way: true, follows: pump_turn, ratio: 0.8, at: 0 deg, offset_a: place(origin: [0, 0, %g], z: [0, 0, 1]))' % (name, name, at))
    if n: o.use('pump_plate_%d' % n, 'oil_pump_plate_%d' % n); o.fix('pump_plate_%d_in' % n, 'oil_pump.axis', 'pump_plate_%d.axis' % n)
o.use('pump_cover', 'oil_pump_cover'); o.fix('pump_cover_on', 'oil_pump.cover_face', 'pump_cover.body_face')
for i in (1, 2, 3): o.use('pump_screw_%d' % i, 'low_head_screw', d=5, pitch=0.8, length=16, head_d=8.5, head_h=3.5); o.fix('pump_screw_%d_in' % i, 'pump_cover.screw_%d' % i, 'pump_screw_%d.seat' % i)
o.use('filter_element', 'filter_element'); o.fix('filter_element_in', 'filter_seat', 'filter_element.base')
o.use('filter_bypass', 'filter_bypass'); o.fix('filter_bypass_in', 'filter_element.outer_end', 'filter_bypass.seat')
o.use('filter_cap_o_ring', 'cap_o_ring'); o.fix('filter_cap_o_ring_in', 'filter_seat', 'filter_cap_o_ring.base')
o.use('filter_spring', 'filter_spring'); o.fix('filter_spring_in', 'filter_seat', 'filter_spring.base')
o.use('oil_filter', 'oil_filter'); o.fix('oil_filter_on', 'filter_seat', 'oil_filter.base')
o.use('feed_union', 'oil_spigot', reach=26, thread=18, bore=12); o.fix('feed_union_in', 'feed_union_seat', 'feed_union.base')
o.use('return_union', 'oil_spigot', reach=36); o.fix('return_union_in', 'return_union_seat', 'return_union.base')
o.use('main_feed_plug', 'oil_plug_flush', d=6); o.fix('main_feed_plug_in', 'main_plug_seat', 'main_feed_plug.seat')
o.use('relief_valve', 'relief_valve'); o.fix('relief_valve_in', 'relief_seat', 'relief_valve.seat')
o.a('  // Strainers over the three places that the scavenge rotors draw from')
o.use('crank_strainer', 'oil_strainer', d=12); o.fix('crank_strainer_in', 'well_strainer', 'crank_strainer.seat')
o.use('left_chest_strainer', 'oil_strainer', d=6.95, sunk=8, out=9, hole=2); o.fix('left_chest_strainer_in', 'drain_strainer', 'left_chest_strainer.seat')
o.use('right_chest_strainer', 'pickup_strainer'); o.fix('right_chest_strainer_in', 'pump_cover.strainer_seat', 'right_chest_strainer.seat')
o.a("  // The pistons' oil jets, two for each piston, and the valves that shut them below 200 kPa")
o.use('jet_valve', 'jet_valve'); o.fix('jet_valve_in', 'jet_valve_seat', 'jet_valve.seat')
o.use('exhaust_jet_valve', 'jet_valve'); o.fix('exhaust_jet_valve_in', 'exhaust_valve_seat', 'exhaust_jet_valve.seat')
o.use('jet_pipe', 'jet_pipe'); o.fix('jet_pipe_in', 'world', 'jet_pipe.world')
o.use('pipe_valve', 'pipe_valve'); o.fix('pipe_valve_in', 'pipe_valve_seat', 'pipe_valve.seat', off='0, 0, %g' % OIL['jet_pipe_eye'])
o.use('pipe_valve_ring', 'pipe_valve_ring'); o.fix('pipe_valve_ring_in', 'pipe_valve.seat', 'pipe_valve_ring.seat')
for which, jet in OIL['piston_jets'].items():
    o.use(which + '_piston_jet', 'piston_jet', reach=jet['reach'], turn='%s deg' % jet['turn']); o.fix(which + '_piston_jet_in', which + '_jet_seat', which + '_piston_jet.seat')
o.use('breather_union', 'oil_spigot', reach=16); o.fix('breather_union_in', 'breather_seat', 'breather_union.base')
o.a('  // The crank chamber breathes through its own valve into the hollow between the cylinders. The separator divides that hollow into two rooms. The oil tank vents into the first, and the second has the outlet')
o.use('tank_vent_union', 'oil_spigot', reach=16); o.fix('tank_vent_union_in', 'tank_vent_seat', 'tank_vent_union.base')
o.use('crank_breather_union', 'oil_spigot', reach=16); o.fix('crank_breather_union_in', 'crank_breather_seat', 'crank_breather_union.base')
o.use('reed_valve', 'reed_valve', port=OIL['reed_port'], screw_at=OIL['reed_screw'], drain_x=OIL['reed_drain'][0], drain_y=OIL['reed_drain'][1], drain=OIL['reed_drain'][2]); o.fix('reed_valve_on', 'reed_seat', 'reed_valve.base')
o.use('reed_screw_a', 'reed_screw'); o.fix('reed_screw_a_in', 'reed_valve.screw_a', 'reed_screw_a.seat')
o.use('reed_screw_b', 'reed_screw'); o.fix('reed_screw_b_in', 'reed_valve.screw_b', 'reed_screw_b.seat')
o.use('separator', 'breather_separator'); o.fix('separator_on', 'separator_seat', 'separator.seat')
o.use('separator_seal', 'breather_seal'); o.fix('separator_seal_on', 'separator_seat', 'separator_seal.seat')
for k in 'ab': o.use('separator_screw_' + k, 'reed_screw'); o.fix('separator_screw_%s_in' % k, 'separator.screw_' + k, 'separator_screw_%s.seat' % k)

o.a('  // Oil cooler: out from the pump after the relief valve, back into the filter tower ahead of the element. The thermostat valve closes the short way between the two')
o.use('thermostat', 'oil_thermostat'); o.fix('thermostat_in', 'thermostat_seat', 'thermostat.seat')
o.use('cooler_feed_union', 'oil_elbow_45'); o.fix('cooler_feed_union_in', 'cooler_feed_seat', 'cooler_feed_union.seat')
o.use('cooler_return_union', 'oil_spigot', reach=16, bore=7); o.fix('cooler_return_union_in', 'cooler_return_seat', 'cooler_return_union.base')
o.use('cooler_bracket', 'cooler_bracket'); o.fix('cooler_bracket_on', 'world', 'cooler_bracket.world')
o.use('cooler', 'oil_cooler'); o.fix('cooler_on', 'cooler_seat', 'cooler.base')
o.use('cooler_guard', 'cooler_guard'); o.fix('cooler_guard_on', 'cooler_seat', 'cooler_guard.base')
for i in (1, 2, 3, 4):
    o.use('cooler_screw_%d' % i, 'cooler_screw'); o.fix('cooler_screw_%d_in' % i, 'cooler_bracket.seat_%d' % i, 'cooler_screw_%d.seat' % i)
    o.use('cooler_mount_%d' % i, 'rubber_mount'); o.fix('cooler_mount_%d_on' % i, 'cooler.ear_%d' % i, 'cooler_mount_%d.base' % i)
    o.use('cooler_back_nut_%d' % i, 'flange_nut_m6'); o.fix('cooler_back_nut_%d_on' % i, 'cooler_mount_%d.stud' % i, 'cooler_back_nut_%d.seat' % i)
    o.use('cooler_front_nut_%d' % i, 'flange_nut_m6'); o.fix('cooler_front_nut_%d_on' % i, 'cooler_guard.nut_%d' % i, 'cooler_front_nut_%d.seat' % i)
o.use('cooler_shield', 'cooler_shield'); o.fix('cooler_shield_on', 'cooler_seat', 'cooler_shield.base')
o.use('cooler_elbow_in', 'cooler_elbow'); o.fix('cooler_elbow_in_on', 'cooler.left_port', 'cooler_elbow_in.seat')
o.use('cooler_elbow_out', 'cooler_elbow'); o.fix('cooler_elbow_out_on', 'cooler.right_port', 'cooler_elbow_out.seat')
o.use('cooler_hose_in', 'cooler_hose_in'); o.fix('cooler_hose_in_on', 'world', 'cooler_hose_in.world')
o.use('cooler_hose_out', 'cooler_hose_out'); o.fix('cooler_hose_out_on', 'world', 'cooler_hose_out.world')

# ---------------------------------------------------------------- cooling
PUMP_SCREWS = ((0.00, 25), (-23.78, 7.73), (-14.69, -20.23), (7.73, -23.78), (23.78, -7.73))          # behind and above the pump's axis; uneven, to clear a cover screw and the outlet neck
w = sub('cooling', 'cooling', 'Cooling', 'Water pump on the left case, driven from the lay shaft. pump_turn is tied to the crank in main.asm', ('pump_axis', 'world'))
w.use('water_pump', 'water_pump'); w.fix('water_pump_on', 'pump_axis', 'water_pump.axis')
w.use('water_pump_shaft', 'water_pump_shaft')
w.a('  joint pump_turn = revolute(pump_axis, water_pump_shaft.axis, same_way: true, free: true, at: 0 deg)')
w.use('water_pump_gear', 'water_pump_gear'); w.fix('water_pump_gear_on', 'water_pump_shaft.axis', 'water_pump_gear.axis')
w.use('water_pump_front', 'water_pump_front'); w.fix('water_pump_front_on', 'water_pump.axis', 'water_pump_front.axis')
w.use('water_pump_impeller', 'water_pump_impeller'); w.fix('water_pump_impeller_on', 'water_pump_shaft.axis', 'water_pump_impeller.axis')
w.a('  // why: two 61900 ball bearings in the pump body carry the shaft, so the gear no longer hangs on a bushless hole in the cover')
for k, x in (('a', 98.5), ('b', 108.5)): w.use('water_pump_bearing_' + k, 'bearing', bore=10, outer=22, width=6); w.fix('water_pump_bearing_%s_in' % k, 'water_pump.axis', 'water_pump_bearing_%s.base' % k, off='0, 0, %g' % x)
w.use('water_pump_spacer', 'water_pump_spacer'); w.fix('water_pump_spacer_in', 'water_pump.axis', 'water_pump_spacer.axis')
w.use('water_pump_bore_clip', 'circlip', bore=22); w.fix('water_pump_bore_clip_in', 'water_pump.axis', 'water_pump_bore_clip.base', off='0, 0, 94.47')
w.use('water_pump_shaft_clip', 'shaft_circlip'); w.fix('water_pump_shaft_clip_in', 'water_pump_shaft.axis', 'water_pump_shaft_clip.base', off='0, 0, 111.57')
w.a('  // why: one seal for the oil and one for the coolant, with an open drain between them')
w.use('water_pump_oil_seal', 'oil_seal', inner=10, outer=17, width=3); w.fix('water_pump_oil_seal_in', 'water_pump.axis', 'water_pump_oil_seal.base', off='0, 0, 113')
w.use('water_pump_spigot_ring', 'o_ring', inner=26.7, cord=1.78, r_in=13.22, r_out=14.51, tall=2.1); w.fix('water_pump_spigot_ring_in', 'water_pump.spigot_ring', 'water_pump_spigot_ring.base')
w.use('water_pump_front_ring', 'o_ring', inner=41, cord=1.5, r_in=20.65, r_out=22.3, tall=1.09); w.fix('water_pump_front_ring_in', 'water_pump.front_ring', 'water_pump_front_ring.base')
w.use('water_pump_seal', 'water_pump_seal'); w.fix('water_pump_seal_in', 'water_pump.axis', 'water_pump_seal.axis')
for i, at in enumerate(PUMP_SCREWS, 1): w.use('water_pump_screw_%d' % i, 'water_pump_screw'); w.fix('water_pump_screw_%d_in' % i, 'water_pump.axis', 'water_pump_screw_%d.seat' % i, off='%g, %g, 139' % at)
w.a('  // why: one hose from the pump to each barrel. The three hoses to the radiators are not drawn here, because the radiators are not chosen')
for k in ('front', 'rear'): w.use('coolant_hose_' + k, 'coolant_hose_' + k); w.fix('coolant_hose_%s_on' % k, 'world', 'coolant_hose_%s.world' % k)
for k, seat in COOLANT.items(): w.a('  frame clip_%s = %s' % (k, seat)); w.use('hose_clip_' + k, 'hose_clip'); w.fix('hose_clip_%s_on' % k, 'clip_' + k, 'hose_clip_%s.seat' % k)

# ---------------------------------------------------------------- starting and charging
e = sub('starting', 'starting_charging', 'Starting and charging',
        'The starter train stands still while the engine runs; the one-way clutch lets the crank turn inside the big gear. rotor_turn is tied to the crank in main.asm',
        ('rotor_seat', 'sprag_seat', 'idler_a', 'idler_b', 'starter_seat'))
e.use('rotor', 'rotor')
e.a('  joint rotor_turn = revolute(rotor_seat, rotor.axis, same_way: true, free: true, at: 0 deg)')
e.use('rotor_magnets', 'rotor_magnets'); e.fix('rotor_magnets_in', 'rotor.axis', 'rotor_magnets.axis')
e.use('stator', 'stator'); e.fix('stator_on', 'rotor_seat', 'stator.axis')
e.use('stator_winding', 'stator_winding'); e.fix('stator_winding_on', 'stator.axis', 'stator_winding.axis')
for i in range(3):
    e.use('stator_screw_%d' % (i + 1), 'stator_screw'); e.fix('stator_screw_%d_in' % (i + 1), 'stator.seat_face', 'stator_screw_%d.seat' % (i + 1), off='27 * cos(%d deg), 27 * sin(%d deg), 0' % (120 * i, 120 * i))
e.use('sprag_gear', 'sprag_gear'); e.fix('sprag_gear_on', 'sprag_seat', 'sprag_gear.axis')
e.use('sprag_cage', 'sprag_cage'); e.fix('sprag_cage_in', 'rotor.axis', 'sprag_cage.axis', off='0, 0, -12.25')
e.use('sprag_ring', 'sprag_ring'); e.fix('sprag_ring_on', 'rotor.axis', 'sprag_ring.axis', off='0, 0, -12')
for i in range(6):
    e.use('sprag_screw_%d' % (i + 1), 'sprag_screw'); e.fix('sprag_screw_%d_in' % (i + 1), 'rotor.outer_face', 'sprag_screw_%d.seat' % (i + 1), off='34 * cos(%d deg), 34 * sin(%d deg), 0' % (60 * i, 60 * i))
for i in range(1, 7): e.a('  fit sprag_screw_%d_thread = threaded(sprag_screw_%d, sprag_ring, pitch: 1)' % (i, i))
e.use('starter_needles', 'needle_cage'); e.fix('starter_needles_in', 'sprag_seat', 'starter_needles.axis', off='0, 0, 0.7')
e.use('thrust_inner', 'thrust_washer'); e.fix('thrust_inner_on', 'sprag_seat', 'thrust_inner.axis', off='0, 0, -1')
e.use('thrust_outer', 'thrust_washer'); e.fix('thrust_outer_on', 'sprag_seat', 'thrust_outer.axis', off='0, 0, 14.5')
e.use('rotor_nut', 'rotor_nut'); e.fix('rotor_nut_on', 'rotor.nut_seat', 'rotor_nut.axis')
for nm, run, press, tail in (('a', 16, 19, 1.2), ('b', 5.5, 5, 20)):
    e.use('idler_pin_' + nm, 'idler_pin', run=run, press=press, tail=tail); e.fix('idler_pin_%s_in' % nm, 'idler_' + nm, 'idler_pin_%s.axis' % nm)
    e.use('idler_clip_' + nm, 'idler_clip'); e.fix('idler_clip_%s_on' % nm, 'idler_pin_%s.clip' % nm, 'idler_clip_%s.axis' % nm)
e.use('starter_idler_a', 'starter_idler_a'); e.fix('idler_a_on', 'idler_a', 'starter_idler_a.axis')
e.use('starter_idler_b', 'starter_idler_b'); e.fix('idler_b_on', 'idler_b', 'starter_idler_b.axis')
e.use('starter', 'starter'); e.fix('starter_on', 'starter_seat', 'starter.axis')
e.use('starter_o_ring', 'starter_o_ring'); e.fix('starter_o_ring_in', 'starter.o_ring_seat', 'starter_o_ring.base')
for s in 'ab': e.use('starter_screw_' + s, 'cover_screw', length=16); e.fix('starter_screw_%s_in' % s, 'starter.screw_' + s, 'starter_screw_%s.seat' % s)

# ---------------------------------------------------------------- covers and guards
k = sub('covers', 'covers_guards', 'Covers and guards', None, ('guard_screw_a_seat', 'guard_screw_b_seat', 'top_mount'))
k.use('right_cover', 'right_cover'); k.fix('right_cover_on', 'world', 'right_cover.joint_face')
k.use('release_shaft', 'release_shaft')
k.a('  joint release_turn = revolute(right_cover.release_axis, release_shaft.axis, same_way: true, limit: -40 deg..30 deg, at: 7.3 deg)')
k.use('release_bearing_foot', 'bearing', bore=8, outer=12, width=10); k.fix('release_bearing_foot_in', 'right_cover.release_foot_seat', 'release_bearing_foot.base')
k.use('release_bush', 'bearing', bore=12, outer=14, width=10); k.fix('release_bush_in', 'right_cover.release_bush_seat', 'release_bush.base')
k.use('release_bearing_top', 'bearing', bore=12, outer=16, width=10); k.fix('release_bearing_top_in', 'right_cover.release_top_seat', 'release_bearing_top.base')
k.use('release_seal', 'oil_seal', inner=12, outer=19, width=5); k.fix('release_seal_in', 'right_cover.release_seal_seat', 'release_seal.base')
k.use('left_cover', 'left_cover'); k.fix('left_cover_on', 'world', 'left_cover.joint_face')
k.use('crank_sensor', 'crank_sensor'); k.fix('crank_sensor_in', 'left_cover.sensor_tip', 'crank_sensor.tip')
k.use('crank_sensor_nut', 'crank_sensor_nut'); k.fix('crank_sensor_nut_on', 'left_cover.sensor_face', 'crank_sensor_nut.seat')
k.a('  fit crank_sensor_thread = threaded(crank_sensor, left_cover, pitch: 1)')
k.a('  fit crank_sensor_nut_thread = threaded(crank_sensor, crank_sensor_nut, pitch: 1)')
k.use('stator_grommet', 'stator_grommet'); k.fix('stator_grommet_in', 'left_cover.lead_seat', 'stator_grommet.seat')
k.use('stator_lead', 'stator_lead'); k.fix('stator_lead_in', 'left_cover.lead_seat', 'stator_lead.seat')
COVERS = json.load(open(paths.GENERATORS / 'cover_screws.json'))     # how many screws and ring dowels each side cover has, written by cases.py
for side, length in (('right', 30), ('left', 25)):     # the left cover's screw 3 has 6 mm of metal behind it, then the way for the front cam chain
    for i in range(1, COVERS[side]['screws'] + 1):
        k.use('%s_screw_%d' % (side, i), 'cover_screw', length=16 if (side, i) == ('left', 3) else length); k.fix('%s_screw_%d_in' % (side, i), '%s_cover.screw_%d' % (side, i), '%s_screw_%d.seat' % (side, i))
    for i in range(1, COVERS[side]['dowels'] + 1):
        k.use('%s_dowel_%d' % (side, i), 'ring_dowel', outer=9, inner=7, length=10); k.fix('%s_dowel_%d_in' % (side, i), '%s_cover.dowel_%d' % (side, i), '%s_dowel_%d.joint_face' % (side, i))
k.use('sprocket_guard', 'sprocket_guard'); k.fix('guard_on', 'world', 'sprocket_guard.joint_face')
k.use('guard_screw_a', 'guard_screw'); k.fix('guard_screw_a_in', 'guard_screw_a_seat', 'guard_screw_a.seat')
k.use('guard_screw_b', 'guard_screw'); k.fix('guard_screw_b_in', 'guard_screw_b_seat', 'guard_screw_b.seat')
k.use('mount_spacer', 'mount_spacer'); k.fix('spacer_in', 'top_mount', 'mount_spacer.axis')

# ---------------------------------------------------------------- main
M = Asm('main', '77 degree V-twin engine, second pass',
        'Axes: origin at the crank centre, +X to the sprocket (left) side, front of the bike toward -Y, Z up as scanned')
M.use('case_left', 'case_left'); M.use('case_right', 'case_right')
M.fix('case_joint', 'case_left.world_fix', 'case_right.joint_face')
# Joint screws: positions and sizes come from cases.py. Length is chosen so that about two diameters of thread are in the right half
SCREWS = json.load(open(paths.GENERATORS / 'screws.json'))
M.a('  // Joint screws, from the left: seven M7 and ten M6')
for i, (y, z, d, seat) in enumerate(SCREWS, 1):
    length = {65: 80, 60: 75, 54.6: 70}[seat] + (5 if i in FITS['dowelled'] else 0)
    M.use('case_screw_%d' % i, 'case_screw_m%d' % d, length=length); M.fix('case_screw_%d_in' % i, 'case_left.joint_screw_%d' % i, 'case_screw_%d.seat' % i)
M.use('gallery_o_ring', 'gallery_seal'); M.fix('gallery_o_ring_in', 'case_right.gallery_seal', 'gallery_o_ring.base')
M.use('drain_o_ring', 'o_ring', inner=10, cord=1.5, r_in=4.95, r_out=6.6, tall=1.08); M.fix('drain_o_ring_in', 'case_right.drain_seal', 'drain_o_ring.base', off='0, 0, -0.55')
for i in FITS['dowelled']: M.use('case_dowel_%d' % i, 'ring_dowel', **(dict(zip(('outer', 'inner'), FITS['dowel_m7'])) if SCREWS[i - 1][2] == 7 else {})); M.fix('case_dowel_%d_in' % i, 'case_left.case_dowel_%d' % i, 'case_dowel_%d.joint_face' % i)
def use_sub(inst, on='case_left.world_fix', to=None):
    M.a('  use %s = assembly("%s.asm")' % (inst, SUBS[inst].fname))
    M.fix(inst + '_in', on, to or inst + '.world')
link_n = [0]
def couple(name, base, target, ratio, at=0):
    # A sub-assembly's own joint cannot follow a joint outside it, so a link with no shape follows the crank here and the sub-assembly's free joint is closed onto it
    M.a('  use %s_link = part("drive_link.part")' % name)
    M.a('  joint %s_drive = revolute(%s, %s_link.axis, same_way: true, follows: crank_train.spin, ratio: %s, at: %s deg)' % (name, base, name, ratio, at))
    M.a('  close %s_tie = fixed(%s_link.axis, %s, same_way: true)' % (name, name, target))
M.a(''); M.a('  // Crank train: its spin joint is the one that drives every other motion')
use_sub('crank_train')
M.a(''); M.a('  // Each moving sub-assembly below has one free joint of its own. A drive link with no shape follows the crank at the right ratio, and a close ties the sub-assembly to it')
use_sub('timing'); couple('lay', 'case_left.lay_axis', 'timing.lay_shaft.axis', -0.6578947)
use_sub('front', 'case_left.front_deck', 'front.barrel.base'); couple('front_cam', 'front.head.cam_axis', 'front.cam.axis', 0.5, -24.95)
use_sub('rear', 'case_left.rear_deck', 'rear.barrel.base'); couple('rear_cam', 'rear.head.cam_axis', 'rear.cam.axis', -0.5, 166.45)
use_sub('gearbox'); couple('mainshaft', 'case_left.main_axis', 'gearbox.mainshaft.axis', R_MAIN)
use_sub('lube'); couple('oil_pump', 'case_right.oil_pump_axis', 'lube.oil_pump_gear.axis', 1.1)
use_sub('cooling'); couple('water_pump', 'case_left.pump_axis', 'cooling.water_pump_shaft.axis', 1.3157895)
use_sub('starting')
M.a('  close rotor_tie = fixed(crank_train.crank.rotor_seat, starting.rotor.axis, same_way: true)')
use_sub('covers')
M.a('')
for cy, r, l in (('front', (1, 2), (3, 4)), ('rear', (3, 4), (1, 2))):
    for i in r: M.a('  fit %s_stud_%d_thread = threaded(%s.stud_%d, case_right, pitch: 1.25)' % (cy, i, cy, i))
    for i in l: M.a('  fit %s_stud_%d_thread = threaded(%s.stud_%d, case_left, pitch: 1.25)' % (cy, i, cy, i))
M.a('  fit feed_union_thread = threaded(lube.feed_union, case_right, pitch: 1.5)')
M.a('  fit return_union_thread = threaded(lube.return_union, case_right, pitch: 1.5)')
M.a('  fit cooler_feed_union_thread = threaded(lube.cooler_feed_union, case_right, pitch: 1.5)')
M.a('  fit cooler_return_union_thread = threaded(lube.cooler_return_union, case_left, pitch: 1.5)')
for k in ('in', 'out'): M.a('  fit cooler_elbow_%s_thread = threaded(lube.cooler_elbow_%s, lube.cooler, pitch: 1.5)' % (k, k))
M.a('  fit thermostat_thread = threaded(lube.thermostat, case_left, pitch: 1.5)')
for i in (1, 2, 3, 4): M.a('  fit cooler_screw_%d_thread = threaded(lube.cooler_screw_%d, case_right, pitch: 1)' % (i, i))
M.a('  fit main_feed_plug_thread = threaded(lube.main_feed_plug, case_right, pitch: 1)')
M.a('  fit relief_valve_thread = threaded(lube.relief_valve, case_right, pitch: 1.5)')
for i in (1, 2, 3): M.a('  fit pump_screw_%d_thread = threaded(lube.pump_screw_%d, case_right, pitch: 0.8)' % (i, i))
M.a('  fit jet_valve_thread = threaded(lube.jet_valve, case_left, pitch: 1)')
M.a('  fit exhaust_jet_valve_thread = threaded(lube.exhaust_jet_valve, case_right, pitch: 1)')
M.a('  fit pipe_valve_thread = threaded(lube.pipe_valve, case_left, pitch: 1)')
M.a('  fit breather_union_thread = threaded(lube.breather_union, case_right, pitch: 1.5)')
M.a('  fit tank_vent_union_thread = threaded(lube.tank_vent_union, case_right, pitch: 1.5)')
M.a('  fit crank_breather_union_thread = threaded(lube.crank_breather_union, case_left, pitch: 1.5)')
for k in 'ab': M.a('  fit reed_screw_%s_thread = threaded(lube.reed_screw_%s, case_right, pitch: 0.7)' % (k, k))
for k in 'ab': M.a('  fit separator_screw_%s_thread = threaded(lube.separator_screw_%s, case_left, pitch: 0.7)' % (k, k))
for i in range(1, len(PUMP_SCREWS) + 1): M.a('  fit water_pump_screw_%d_thread = threaded(cooling.water_pump_screw_%d, covers.left_cover, pitch: 0.8)' % (i, i))
M.a('  fit filter_cap_thread = threaded(lube.oil_filter, case_left, pitch: 1.5)')
for i in range(1, len(SCREWS) + 1): M.a('  fit case_screw_%d_thread = threaded(case_screw_%d, case_right, pitch: 1)' % (i, i))
for i in (1, 2, 3): M.a('  fit stator_screw_%d_thread = threaded(starting.stator_screw_%d, covers.left_cover, pitch: 0.8)' % (i, i))
for n in ('plate_screw_1', 'plate_screw_2', 'plate_screw_3', 'drum_keeper_left', 'sensor_screw_a', 'sensor_screw_b'): M.a('  fit %s_thread = threaded(gearbox.%s, case_left, pitch: 0.8)' % (n, n))
for i in (1, 2, 3, 4): M.a('  fit selector_screw_%d_thread = threaded(gearbox.selector_screw_%d, case_right, pitch: 1)' % (i, i))
M.a('  fit return_pin_thread = threaded(gearbox.return_pin, case_right, pitch: 1.25)')
for s in 'ab': M.a('  fit starter_screw_%s_thread = threaded(starting.starter_screw_%s, case_left, pitch: 1)' % (s, s))
for side in ('left', 'right'):
    for i in range(1, COVERS[side]['screws'] + 1): M.a('  fit %s_cover_screw_%d_thread = threaded(covers.%s_screw_%d, case_%s, pitch: 1)' % (side, i, side, i, side))
M.a('  fit guard_screw_a_thread = threaded(covers.guard_screw_a, case_left, pitch: 1)')
M.a('  fit guard_screw_b_thread = threaded(covers.guard_screw_b, case_left, pitch: 1)')
M.a('  pose front_top = [crank_train.spin: 49.9 deg]')
M.a('  pose rear_top = [crank_train.spin: 332.9 deg]')
for s in SUBS.values(): s.write()
M.write()
open(P + 'drive_link.part.txt', 'w').write('''partdown 2
part "Drive link (no shape)" {
  // why: a sub-assembly's joint cannot follow the crank from inside its own file, so main.asm hangs one of these on each driven axis and ties the sub-assembly's shaft to it
  frame axis = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
print('files', len(SUBS) + 1, 'bodies', sum(len(s.bodies) for s in SUBS.values()) + 2)
