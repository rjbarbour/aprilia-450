# Gaps round the clutch and its release in five positions, measured on the drawn parts. Run from the repository's root:
#   ENGINE_CAD=... python3 model/checks/clutch_gaps.py
# The build turns the release shaft and moves the plate one at a time, so each position sets both. The angles and lifts are those clutch.py calculates
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
POSITIONS = (('arm at rest, new plates', 28, 0), ('engaged, new plates', 7.3, 0), ('released, new plates', -17.6, 1.5), ('engaged, plates worn by 1 mm', 24.3, -1), ('released, plates worn by 1 mm', -0.9, 0.5))
PAIRS = (('gearbox.lifter_plate', 'covers.right_cover'), ('gearbox.pressure_plate', 'gearbox.clutch_basket'), ('gearbox.release_piece', 'covers.release_shaft'), ('gearbox.lifter_plate', 'gearbox.clutch_nut'), ('covers.release_shaft', 'covers.right_cover'))
print('Gaps round the clutch, mm, measured on the drawn parts with the 3D Builds --gap command. Curved faces may be off by a few tenths\n')
for name, turn, lift in POSITIONS:
    out = paths.cad(paths.PROJECT, '--minutes', 4, '--pose', 'covers.release_turn=%g' % turn, '--pose', 'gearbox.clutch_lift=%g' % lift, *(a for one, other in PAIRS for a in ('--gap', '%s:%s' % (one, other))))
    print('%s: release_turn %g degrees, clutch_lift %g mm' % (name, turn, lift))
    found = re.findall(r'^GAP to (\S+) \(body \d+\): (-?[\d.]+) mm', out, re.M)
    if len(found) != len(PAIRS): raise SystemExit('expected %d gaps, found %d' % (len(PAIRS), len(found)))
    for (one, other), (to, gap) in zip(PAIRS, found):
        if to != other: raise SystemExit('gaps came back in another order: %s, not %s' % (to, other))
        print('  %-24s to %-24s %6.2f' % (one, other, round(float(gap), 2) + 0.0))
    print('  overlaps: ' + ('; '.join(re.findall(r'^OVERLAP (.{0,160})', out, re.M)) or 'none'))
