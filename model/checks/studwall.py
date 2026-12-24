# Metal between each side pocket and the head stud hole above it: probes down each stud's axis from inside the hole, every 0.1 mm, and reports the run of metal below the hole's end
import pathlib, sys, numpy as np, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
P = sys.argv[1] if len(sys.argv) > 1 else str(paths.PROJECT)
import re
_src = open(P + '/case_left.part.txt').read()                       # cylinder angles and offsets are read from the case source, not repeated here
_af, _ar = (float(re.search(r'let %s = ([\d.]+) deg' % k, _src).group(1)) for k in ('af', 'ar'))
_xf, _xr = (float(re.search(r'frame %s_deck = place\(origin: \[(-?[\d.]+),' % k, _src).group(1)) for k in ('front', 'rear'))
bores = {'front': (float('%g' % (90 + _af)), _xf), 'rear': (float('%g' % (90 - _ar)), _xr)}
for body, sgn in (('case_left', 1), ('case_right', -1)):
    rows = []; pts = []
    for name, (turn, xb) in bores.items():
        t = math.radians(turn); ax = (math.cos(t), math.sin(t)); ac = (ax[1], -ax[0])
        for dx in (-44, 44):
            xs = xb + dx
            if xs * sgn <= 0: continue
            for c in (-40.5, 40.5):
                for off in (0.0, 3.0, -3.0):        # on the axis, and 3 mm either side across the bore, to catch a pocket corner beside the hole
                    al = np.arange(100, 70, -0.1)
                    pts.append(np.c_[np.full(al.size, xs), al * ax[0] + (c + off) * ac[0], al * ax[1] + (c + off) * ac[1]]); rows.append((name, xs, c, off))
    f = paths.scratch('studwall_%s.txt' % body); np.savetxt(f, np.vstack(pts), fmt='%.3f')
    paths.probe(f, P, '--only', body + '.part')
    d = np.loadtxt(f + '.out', usecols=0).reshape(len(rows), -1)
    for (name, xs, c, off), line in zip(rows, d):
        ins = line < 0; i = 0
        while i < len(ins) and not ins[i]: i += 1      # leave the hole
        j = i
        while j < len(ins) and ins[j]: j += 1          # run of metal below it
        print('%s, %s bore stud at x %.1f, across %+.1f, line %+.0f mm aside: hole ends %.1f mm up the bore axis; metal below it %s' % (body, name, xs, c, off, 100 - i * 0.1, ('%.1f mm' % ((j - i) * 0.1)) if j < len(ins) else 'over %.0f mm' % ((j - i) * 0.1)))
