# Least gap from each rod, its cap and bolts, and each piston, to the parts round them, through one crank turn.
# These parts take the same places in every turn, so one turn covers two.
# Run:  python3 model/checks/rodsweep.py [step in degrees]
import pathlib, sys, re, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
step = int(sys.argv[1]) if len(sys.argv) > 1 else 30
pairs = []
for cy, other in (('front', 'rear'), ('rear', 'front')):
    pairs += ['crank_train.%s_rod:case_left,case_right,%s.barrel,crank_train.crank,crank_train.%s_rod,crank_train.%s_cap,crank_train.%s_piston' % (cy, cy, other, other, cy),
              'crank_train.%s_cap:case_left,case_right,%s.barrel,%s.barrel,crank_train.%s_cap' % (cy, cy, other, other),
              *('crank_train.%s_bolt_%s:case_left,case_right,%s.barrel,%s.barrel,crank_train.crank,crank_train.%s_piston,crank_train.%s_rod,crank_train.%s_cap' % (cy, ab, cy, other, cy, other, other) for ab in 'ab'),
              'crank_train.%s_piston:crank_train.crank,case_left,case_right' % cy]
least = collections.defaultdict(lambda: (1e9, None))
for a in range(0, 360, step):
    cmd = [paths.PROJECT, '--pose', 'crank_train.spin=%d' % a]
    for p in pairs: cmd += ['--gap', p]
    out = paths.cad(*cmd)
    cur = None
    for line in out.split('\n'):
        m = re.match(r'GAP to (\S+) \(body \d+\): (-?[\d.]+) mm', line)
        if m:
            k = (cur, m.group(1)); v = float(m.group(2))
            if v < least[k][0]: least[k] = (v, a)
        m = re.match(r'(?:Gaps? (?:from|of)|GAPS? (?:from|of)|From) (\S+)', line)
        if m: cur = m.group(1).rstrip(':,')
    if a == 0: open(paths.scratch('rodsweep_raw0.txt'), 'w').write(out)
for (a, b), (v, ang) in sorted(least.items(), key=lambda kv: kv[1][0]):
    print('%-28s to %-28s least %7.2f mm at %3d deg' % (a, b, v, ang))
