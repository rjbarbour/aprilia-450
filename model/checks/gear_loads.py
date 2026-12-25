# Loads on the four gearbox bearings of the custom engine in each gear, with its gears where the model draws them, and with the
# order of the first drafts, 5, 4, 3, 2, 1 from the clutch side. The forces come from tools/duty. No shock factor.
# Also whether the clutch release's push and the gears' load on the input shaft's left ball bearing can add up to too much.
# Run:  python3 model/checks/gear_loads.py     (a second)
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/duty'))
import duty

SPROCKET = duty.FINAL_DRIVES['chosen'][0]
EARLIER = dict(duty.PLANES, gears=[30, 16, 2, -12, -26])       # version 1798158310-d662
FULL = 47.5                                                     # N m at the crank, the upper estimate in tools/loadcases
PUSH = 2.27                                                     # kN: the release's push (clutch.txt)
STATIC = {'6203': 4.75, '6303': 6.55}                           # kN: static ratings (SKF, documented); the 6303 is drawn, the 6203 is the original's size
_, grip, _ = duty.hardest_pull(duty.FINAL_DRIVES['chosen'])
print('Loads in kN. IL and IR: input shaft, left and clutch side. OL and OR: output shaft, sprocket side and clutch side')
for title, planes in (('Gears as drawn now', duty.PLANES), ('Gears in the first drafts\' order', EARLIER)):
    print('\n%s: first to fifth at x = %s' % (title, ', '.join('%g' % x for x in planes['gears'])))
    print('  %-26s %5s %5s %5s %5s' % ('', 'IL', 'IR', 'OL', 'OR'))
    for name, gear, torque in [('first, tyre about to slip', 1, grip)] + [('gear %d at %g N m' % (g, FULL), g, FULL) for g in range(1, 6)]:
        load = duty.shaft_loads(gear, torque, SPROCKET, planes)
        print('  %-26s %5.1f %5.1f %5.1f %5.1f' % (name, *(v / 1000 for shaft in ('main', 'out') for v in load[shaft])))
print('\nInput shaft\'s left bearing: equivalent static load 0.6 Fr + 0.5 Fa, at least Fr, against %s' % ' and '.join('%.2f kN for a %s' % (v, k) for k, v in STATIC.items()))
print('The gears load it only with the torque that the clutch passes, and the release pushes only with what the clutch no longer holds.')
for g in range(1, 6):
    radial = duty.shaft_loads(g, FULL, SPROCKET)['main'][0] / 1000
    worst = max(max(0.6 * radial * s + 0.5 * PUSH * (1 - s), radial * s) for s in (i / 100 for i in range(101)))
    print('  gear %d: radial %.2f kN at full torque, worst over a clutch take-up %.2f kN, rating over load %s' % (g, radial, worst, ', '.join('%.2f for a %s' % (v / worst, k) for k, v in STATIC.items())))
