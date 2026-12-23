# Engine figures read from the model source, so that a check script does not define them a second time.
# Each function takes the project folder and returns a dict. A figure that is not found stops the script with the name it looked for.
import re, math, os, subprocess
ROOT = '/home/claude/cad-54f0/project'
def _src(root, part): return open((root or ROOT).rstrip('/') + '/' + part + '.part.txt').read()
def _num(src, pattern, what):
    m = re.search(pattern, src)
    if not m: raise SystemExit('dims.py: could not find %s in the model source' % what)
    return [float(g) for g in m.groups()] if m.lastindex > 1 else float(m.group(1))
def _param(src, name): return _num(src, r'param %s: \w+ = (-?[\d.]+)' % name, 'param ' + name)
def _let(src, name): return _num(src, r'let %s = (-?[\d.]+)' % name, 'let ' + name)

def banks(root=None):
    """Each cylinder's lean from upright, degrees, and its offset along the crank, from the left case half."""
    s = _src(root, 'case_left')
    return dict(front=dict(lean=_num(s, r'let af = ([\d.]+) deg', 'let af'), x=_num(s, r'frame front_deck = place\(origin: \[(-?[\d.]+),', 'frame front_deck')),
                rear=dict(lean=_num(s, r'let ar = ([\d.]+) deg', 'let ar'), x=_num(s, r'frame rear_deck = place\(origin: \[(-?[\d.]+),', 'frame rear_deck')))
def crank_train(root=None):
    """Crank throw and rod centre distance, mm."""
    return dict(throw=_param(_src(root, 'crank'), 'stroke') / 2, rod=_param(_src(root, 'rod'), 'length'))
def piston(root=None):
    """Crown, top ring groove and valve pocket figures, mm, as piston.part draws them."""
    s = _src(root, 'piston'); r = _param(s, 'bore') / 2 - _num(s, r'let r = bore / 2 - ([\d.]+)', 'let r')
    gw, gh, gx, gz = _num(s, r'top = rect\(([\d.]+), ([\d.]+), center: \[r - ([\d.]+), comp_h - ([\d.]+)\]\)', 'the top ring groove')
    ix, iy, back, up = _num(s, r'frame pocket_a = place\(origin: \[([\d.]+), (-?[\d.]+) - ([\d.]+) \* su, comp_h \+ ([\d.]+) \+ [\d.]+ \* cu\]', 'frame pocket_a')
    ex, ey = _num(s, r'frame ex_stem_a = place\(origin: \[([\d.]+), (-?[\d.]+) \+', 'frame ex_stem_a')
    comp_h = _param(s, 'comp_h')
    return dict(r=r, comp_h=comp_h, dome_h=_param(s, 'dome_h'), dome_r=_param(s, 'dome_r'), dome_ramp=_num(s, r'\[dome_r \+ ([\d.]+), comp_h\]', 'the crown ramp'),
                valve_angle=_param(s, 'valve_angle'), groove_top=comp_h - gz + gh / 2, groove_inner_r=r - gx - gw / 2,
                in_x=ix, in_y=iy, ex_x=ex, ex_y=ey, pocket_back=back, pocket_up=up,
                in_gap=_param(s, 'pocket_gap'), ex_gap=_param(s, 'ex_pocket_gap'), in_pocket_d=_param(s, 'in_pocket_d'),
                ex_pocket_d=_num(s, r'pocket_ex_a = hole\(ex_stem_a, at: \[\[0, 0\]\], d: ([\d.]+),', 'the exhaust pocket diameter'),
                pocket_extra=_num(s, r'pocket_in_a = hole\(pocket_a, at: \[\[0, 0\]\], d: in_pocket_d, depth: pocket_gap \+ ([\d.]+)\)', 'the pocket depth'))
def head(root=None):
    """Valve positions, seat height and valve angle, as head.part draws them."""
    s = _src(root, 'head'); return dict(valve_angle=_param(s, 'valve_angle'), **{k: _let(s, k) for k in ('in_x', 'in_y', 'ex_x', 'ex_y', 'seat_z')})
def stack(root=None):
    """Heights up the cylinder axis, mm: case deck, barrel, head gasket."""
    return dict(deck=_param(_src(root, 'case_left'), 'deck'), barrel=_param(_src(root, 'barrel'), 'height'),
                gasket=_num(_src(root, 'head_gasket'), r'extrude\(\w+, ([\d.]+)\)', 'the head gasket thickness'))
def valve_heads(root=None):
    """Valve head diameters, mm: the inlet is valve.part's own, the exhaust is the size the cylinder assembly passes."""
    r = (root or ROOT).rstrip('/')
    return dict(inlet=_param(_src(root, 'valve'), 'head_d'), exhaust=_num(open(r + '/front_cylinder.asm.txt').read(), r'use ex_a_valve = part\("valve.part", head_d: ([\d.]+)', 'the exhaust valve head'))
def probe(args, points_file):
    """Run the build tool's probe and return the path of the distances it wrote. A probe that fails would leave the last
    run's distances in place, so the old file is removed first and the script stops if no new one appears."""
    out = points_file + '.out'
    if os.path.exists(out): os.remove(out)
    run = subprocess.run(['/home/claude/gen/cad'] + list(args), capture_output=True, text=True)
    if not os.path.exists(out): raise SystemExit('the probe wrote no distances (exit %s): %s' % (run.returncode, (run.stderr or run.stdout)[-600:]))
    return out
