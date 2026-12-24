# Least gap from each valve to its piston through the overlap, from the build tool's gap between the two bodies.
# Both cylinders are swept at 10 degree steps of crank angle, then at 1 degree steps round each least gap.
# Run: python3 gen/valvegap.py [project folder]
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
root = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/cad-54f0/project'
VALVES = ('in_a', 'in_b', 'ex_a', 'ex_b')
def gap(job):
    cyl, spin, v = job
    o = subprocess.run(['/home/claude/gen/cad', root, '--pose', 'crank_train.spin=%g' % spin, '--gap', '%s.%s_valve:crank_train.%s_piston' % (cyl, v, cyl)], capture_output=True, text=True).stdout
    m = re.search(r'^GAP to .*?: (-?[\d.]+) mm', o, re.M)
    if not m: sys.exit('no gap found for %s %s at %g:\n%s' % (cyl, v, spin, o[-1500:]))
    return float(m.group(1))
def fill(rows, cyl, spins):
    jobs = [(cyl, s, v) for s in spins if s not in rows for v in VALVES]
    with ThreadPoolExecutor(3) as pool: found = dict(zip(jobs, pool.map(gap, jobs)))
    for s in spins:
        if s not in rows: rows[s] = [found[cyl, s, v] for v in VALVES]
print('Least gap from each valve to its piston through the overlap, mm, from the build tool (calculated on the model; nothing is built).')
print('%-6s %5s  %s' % ('cyl', 'spin', '  '.join('%6s' % v for v in VALVES)))
for cyl, first in (('front', 10), ('rear', 293)):
    rows = {}; fill(rows, cyl, range(first, first + 81, 10))
    for col in (0, 2):
        near = min(rows, key=lambda s: rows[s][col])
        fill(rows, cyl, range(near - 6, near + 7))
    for s in sorted(rows): print('%-6s %5d  %s' % (cyl, s, '  '.join('%6.3f' % g for g in rows[s])))
    for k, v in enumerate(VALVES):
        s = min(rows, key=lambda s: rows[s][k]); print('least, %s %s: %.3f mm at %d' % (cyl, v, rows[s][k], s))
