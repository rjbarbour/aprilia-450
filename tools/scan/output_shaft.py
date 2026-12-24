"""Steps along the end of the gearbox output shaft, read from the engine scan's point cloud. Run an.py and cloud.py first.

The sprocket is not on the scanned shaft, so the shoulder it seats against and the end of the shaft limit where it can be.
Distances are from the centre plane, mm, left positive."""
import sys

import numpy as np
from paths import HERE, OUT, need

sys.path.insert(0, str(HERE.parent / 'interface'))
from check_interface import REFERENCE, ROOT, agreed  # noqa: E402

Q = np.load(need(OUT / 'cloud.npy'))
_, *AXIS, _ = agreed((ROOT / REFERENCE).read_text(encoding='utf-8'))['output']   # aft and up of the shaft's end
r = np.hypot(Q[:, 1] - AXIS[0], Q[:, 2] - AXIS[1])


def across(inner, outer, start, stop):
    """Points between two radii and two distances from the centre plane."""
    m = (r > inner) & (r < outer) & (Q[:, 0] > start) & (Q[:, 0] < stop)
    return Q[m, 0], r[m]


x, rad = across(12, 18, 85, 95)
print(f'collar diameter {2 * np.median(rad):.1f} from {len(x)} points')
x, rad = across(13, 15, 96, 102)
print(f'collar outer face (sprocket shoulder) at {np.median(x):.1f}, middle half {np.percentile(x, 25):.1f} to {np.percentile(x, 75):.1f}, from {len(x)} points')
x, rad = across(8, 14, 101, 111)
print(f'spline outside diameter about {2 * np.percentile(rad, 95):.1f} from {len(x)} points')
x, rad = across(9, 10, 112, 120)
print(f'shaft end at {np.median(x):.1f} from {len(x)} points')
x, rad = across(20, 22.5, 76, 90)
print(f'case face round the seal at {np.median(x):.1f} from {len(x)} points')
