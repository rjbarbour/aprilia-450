# Bending and contact stress in the starter's gears, and the torque on its one-way clutch. Reads the gears from the part files. Run:  python3 model/checks/starter_gears.py
# Two loads: the motor held still by a stuck engine, and the engine firing early and turning backwards against the motor. All results are calculated; "assumed" and "recalled" lines are not checked.
import contextlib, io, math, re
with contextlib.redirect_stdout(io.StringIO()):
    import cranking as ck

E_STEEL, NU = 206e3, .3            # MPa: recalled
ROOT_NOTCH = 1.6                   # stress at the tooth's rounded root over the plain bending stress: assumed
BEND, TOUCH = 860, 1500            # MPa, case-hardened steel, at the root and at the flank for long life: recalled, ISO 6336-5 class MQ or ME
STRONG = 4 * 480 / (14000 * math.pi / 30)         # N m at the motor held still, if it gives all of its 480 W and turns at 14,000 rpm unloaded: assumed, the highest that this check allows for
EARLY = 40.                        # bar in the cylinder when it fires early while cranking: assumed
CLUTCH = 333.                      # N m, GMN FE 8038 Z 13 on tracks of 38.09 and 54.75 mm: documented, https://www.ahrinternational.com/PDF_catalogues/GMN/Freilaeufe_Klemmkoerper400-8000_eng.pdf, page 18

def gears(part):
    """(teeth, module, profile shift) for each gear in a part, in the order of the file."""
    return [(int(z), float(m), float(s or 0)) for z, m, s in re.findall(r'\bgear\((\d+), module: ([\d.]+)(?:, shift: (-?[\d.]+))?', ck.dc.text(part))]

inv = lambda a: math.tan(a) - a
def root(z, m, x, width, force):
    """MPa at the root with the whole force at the tip of one tooth: a beam of the tooth's own outline, at its worst height."""
    al = math.radians(20); r, rb = m * z / 2, m * z / 2 * math.cos(al); tip, foot = r + m * (1 + x), r - m * (1.25 - x)
    def half(q):          # half the tooth's thickness at radius q; straight below the base circle
        q = max(q, rb); return q * (math.pi / (2 * z) + 2 * x * math.tan(al) / z + inv(al) - inv(math.acos(rb / q)))
    return ROOT_NOTCH * max(6 * force * (tip - q) / (width * (2 * half(q)) ** 2) for q in [foot + k * (tip - foot) / 400 for k in range(400)]), foot

def flank(one, two, width, force):
    """MPa where the flanks touch at the pitch point."""
    al = math.radians(20); r1, r2 = (g[0] * g[1] / 2 * math.sin(al) for g in (one, two))
    return math.sqrt(force / math.cos(al) / width * (1 / r1 + 1 / r2) / (2 * math.pi * (1 - NU ** 2) / E_STEEL))

(pinion,), (big, small), (idler,), (driven,) = map(gears, ('starter', 'starter_idler_a', 'starter_idler_b', 'sprag_gear'))
WIDE = {'first': 5.5, 'second': 9.}          # mm of tooth that touches, as drawn
dc = ck.dc
def kick():
    """N m that the clutch carries at worst if a cylinder fires early: the crank and the motor's armature share the gas torque by their inertia."""
    gas = max(abs((EARLY - 1) * 1e5 * (dc.volume(a + .5) - dc.volume(a - .5)) * 1e-9 / math.radians(1)) * min(1, (dc.volume(15) / dc.volume(a)) ** 1.3) for a in range(1, 90))
    held = ck.ARMATURE * ck.RATIO ** 2; return gas, gas * held / (held + ck.INERTIA)

if __name__ == '__main__':
    print('Printed by model/checks/starter_gears.py. Every figure is calculated, unless the script marks it assumed, recalled or documented.\n')
    gas, back = kick(); at_crank = STRONG * ck.RATIO
    print('Motor held still: %.2f N m at the motor, %.0f N m at the clutch without losses. Early firing at %.0f bar: %.0f N m on the crank, %.0f N m of it through the clutch.' % (STRONG, at_crank, EARLY, gas, back))
    print('Clutch: %.0f N m allowed by its maker, which is %.1f times the first and %.1f times the second.\n' % (CLUTCH, CLUTCH / at_crank, CLUTCH / back))
    print('| Gear | Teeth, module, shift | Force, N | Root, MPa | Share of %d MPa | Flank, MPa | Root, early firing, MPa |\n|---|---|---|---|---|---|---|' % BEND)
    ratio2 = driven[0] / small[0]
    for name, g, mate, width, torque, turns in (('Motor pinion', pinion, idler, WIDE['first'], at_crank / ratio2 * pinion[0] / big[0], 0), ('Single idler', idler, big, WIDE['first'], None, 1),
                                                ('Double idler, large', big, idler, WIDE['first'], at_crank / ratio2, 0), ('Double idler, small', small, driven, WIDE['second'], at_crank / ratio2, 0), ('Clutch gear', driven, small, WIDE['second'], at_crank, 0)):
        force = STRONG * 2000 / (pinion[0] * pinion[1]) if torque is None else torque * 2000 / (g[0] * g[1])
        s, foot = root(*g, width, force)
        print('| %s | %d, %g, %+g | %.0f | %.0f | %.0f%% | %.0f | %.0f |' % (name, *g, force, s, 100 * s / BEND, flank(g, mate, width, force), s * back / at_crank))
    print('\nThe single idler\'s teeth bend both ways in each turn, so their long-life limit is about 0.7 of the others\' (recalled). The long-life limit for the flank is about %d MPa (recalled).' % TOUCH)
    print('Metal between the small gear\'s root and its 9.02 mm bore: %.2f mm.' % (root(*small, 9, 1)[1] - 4.51))
