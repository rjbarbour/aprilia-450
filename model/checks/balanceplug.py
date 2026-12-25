# The press fit that holds the crank's balance plugs: how much interference is left hot, and how hard a plug is to push out endways.
# A ring sum (Lame), with the ring as thick as the thinnest metal beside a plug, so the pressure is a low estimate. The ring leaves out the second
# plug, so its hoop stress is low between the two plugs of a web: tools/strength/crank/crank.py --press gives the stress there.
# Run:  python3 model/checks/balanceplug.py [project folder]
import math, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else paths.PROJECT)
crank, plug = ((root / (n + '.part.txt')).read_text() for n in ('crank', 'balance_plug'))
par = lambda s, n: float(re.search(r'param %s: \w+ = ([\d.]+)' % n, s).group(1))
d, long, y, z = par(plug, 'd'), par(plug, 'long'), par(crank, 'plug_y'), par(crank, 'plug_z')
density = float(re.search(r'density: ([\d.]+)', plug).group(1))
STEEL, TUNGSTEN = (205000, 0.30, 11.8e-6), (330000, 0.28, 5.2e-6)          # modulus MPa, Poisson's ratio, expansion per K (recalled)
FIT = (0.020, 0.035)         # interference on the diameter when cold, mm (chosen, D-50)
HOT = 130 - 20               # K over the temperature it is measured at (assumed)
GRIP = 0.12                  # friction, oily steel (assumed, a low value)
SHAKE = 100                  # endways shaking to resist, in g (assumed: no measurement of this engine exists)
beside = 2 * y - d; outer = d + 2 * beside; k = (outer ** 2 + d ** 2) / (outer ** 2 - d ** 2)
soft = (k + STEEL[1]) / STEEL[0] + (1 - TUNGSTEN[1]) / TUNGSTEN[0]
mass = density * math.pi / 4 * d * d * long
print('Plug %.1f x %.1f mm, %.0f g. Thinnest metal beside it %.1f mm, between the two plugs of a web' % (d, long, mass, beside))
lost = (STEEL[2] - TUNGSTEN[2]) * HOT * d
print('The steel grows more than the plug: %.3f mm of the fit is lost %.0f K hotter' % (lost, HOT))
for name, fit in zip(('loosest', 'tightest'), FIT):
    cold, hot = (max(0, f) / d / soft for f in (fit, fit - lost))
    print('%s fit, %.3f mm: %.0f MPa cold and %.0f MPa hot; hoop stress in the steel %.0f MPa cold; push needed to move the plug, hot, %.1f kN' % (name, fit, cold, hot, k * cold, GRIP * hot * math.pi * d * long / 1000))
print('Endways shaking of %d g needs %.0f N' % (SHAKE, mass / 1000 * SHAKE * 9.81))
for rpm in (9000, 10500):
    w = rpm * math.pi / 30; print('At %d rpm the web carries the plug outward with %.1f kN. That push alone gives %.0f N of grip endways' % (rpm, mass / 1000 * w * w * math.hypot(y, z) / 1e6, GRIP * mass / 1000 * w * w * math.hypot(y, z) / 1000))
