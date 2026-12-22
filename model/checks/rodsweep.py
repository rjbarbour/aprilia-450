# Least gap from each rod, its cap and bolts, and each piston, to the parts round them, through one crank turn.
# Run:  python3 gen/rodsweep.py [step in degrees]
import sys, subprocess, re, collections
step = int(sys.argv[1]) if len(sys.argv) > 1 else 30
pairs = []
for cy, other in (('front', 'rear'), ('rear', 'front')):
    pairs += ['crank_train.%s_rod:case_left,case_right,%s.barrel,crank_train.crank,crank_train.%s_rod,crank_train.%s_cap,crank_train.%s_piston' % (cy, cy, other, other, cy),
              'crank_train.%s_cap:case_left,case_right,%s.barrel,%s.barrel,crank_train.%s_cap' % (cy, cy, other, other),
              'crank_train.%s_bolt_a:case_left,case_right,%s.barrel,%s.barrel' % (cy, cy, other),
              'crank_train.%s_bolt_b:case_left,case_right,%s.barrel,%s.barrel' % (cy, cy, other),
              'crank_train.%s_piston:crank_train.crank,case_left,case_right' % cy]
least = collections.defaultdict(lambda: (1e9, None))
for a in range(0, 360, step):
    cmd = ['/home/claude/gen/cad', '/home/claude/cad-54f0/project', '--pose', 'crank_train.spin=%d' % a]
    for p in pairs: cmd += ['--gap', p]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    cur = None
    for line in out.split('\n'):
        m = re.match(r'GAP to (\S+) \(body \d+\): (-?[\d.]+) mm', line)
        if m:
            k = (cur, m.group(1)); v = float(m.group(2))
            if v < least[k][0]: least[k] = (v, a)
        m = re.match(r'(?:Gaps? (?:from|of)|GAPS? (?:from|of)|From) (\S+)', line)
        if m: cur = m.group(1).rstrip(':,')
    if a == 0: open('/home/claude/gen/q/rodsweep_raw0.txt', 'w').write(out)
for (a, b), (v, ang) in sorted(least.items(), key=lambda kv: kv[1][0]):
    print('%-28s to %-28s least %7.2f mm at %3d deg' % (a, b, v, ang))
