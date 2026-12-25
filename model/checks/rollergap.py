# Least gaps from the exhaust rocker, its roller and the roller's pin to the parts round them, through two crank turns.
# Run: python3 model/checks/rollergap.py STEP_DEG          needs the 3D Builds command (see model/README.md)
# Works on copies: once as the engine runs, and once with the decompressor's lift pin out, as when it is started.
import concurrent.futures, os, pathlib, re, shutil, sys, tempfile
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths, compare
STEP = float(sys.argv[1])
ROUND = 'head cover cam cam_cap_a cam_cap_b in_a_bucket in_b_bucket plug plug_tube cap_screw_a_front cap_screw_a_rear cap_screw_b_front cap_screw_b_rear'
FROM = 'rocker rocker_roller roller_pin'

def sweep(project, cylinders=('front', 'rear')):
    def pose(angle):
        wanted = {'%s.%s' % (c, f): ' '.join('%s.%s' % (c, r) for r in ROUND.split()) for c in cylinders for f in FROM.split()}
        ask = [x for name, others in wanted.items() for x in ('--gap', '%s:%s' % (name, ','.join(others.split())))]
        printed = paths.cad(project, '--pose', 'crank_train.spin=%g' % angle, *ask)
        return angle, compare.gaps(printed, wanted), compare.overlaps(printed)
    least, laps = {}, []
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        for angle, found, over in pool.map(pose, np.arange(0, 720, STEP)):
            laps += ['%g: %s' % (angle, o) for o in over]
            for pair, gap in found.items():
                if pair not in least or gap < least[pair][0]: least[pair] = (gap, angle)
    return least, laps

with tempfile.TemporaryDirectory(dir=paths.SCRATCH) as folder:
    for held, title in ((0, 'Running, lift pin in'), (1, 'Starting, lift pin out')):
        copy = pathlib.Path(folder) / ('held_%d' % held)
        shutil.copytree(paths.PROJECT, copy, ignore=shutil.ignore_patterns('*.mesh.txt', '*.stress.txt', '*.test.txt', '*.tab.txt'))
        for c in ('front', 'rear'):
            part = copy / ('%s_cylinder.asm.txt' % c)
            changed, n = re.subn(r'(param held: count = )\d', r'\g<1>%d' % held, part.read_text(encoding='utf-8'))
            if n != 1: raise SystemExit('%s_cylinder.asm.txt no longer has the parameter held' % c)
            part.write_text(changed, encoding='utf-8')
        least, laps = sweep(copy)
        print('%s: least gap at %g crank angles over two turns, mm' % (title, len(np.arange(0, 720, STEP))))
        for pair, (gap, angle) in sorted(least.items(), key=lambda x: x[1][0]):
            if gap < 5: print('  %-42s %6.2f  crank at %g' % (pair, gap, angle))
        print('  overlapping bodies: ' + ('; '.join(laps) or 'none'))
