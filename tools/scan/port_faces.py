"""Screw lugs and socket at the inlet and exhaust faces of both cylinder heads, read from the engine scan's point cloud.
Run an.py and cloud.py first. Positions are in the model's own frames for those faces (inlet_face and exhaust_face in
head.part), so they can be drawn there: x and y across the face, z out of it, mm."""
import json
import re
import sys

import numpy as np
from paths import HERE, OUT, need

sys.path.insert(0, str(HERE.parent / 'interface'))
from check_interface import REFERENCE, ROOT, agreed  # noqa: E402

Q = np.load(need(OUT / 'cloud.npy'))
PORTS = agreed((ROOT / REFERENCE).read_text(encoding='utf-8'))
HEAD = (ROOT / 'model/source/head.part.txt').read_text(encoding='utf-8')
LEAN = {'front': (-49.9, -1), 'rear': (27.1, 1)}   # each bore axis from the vertical, degrees, and which way the head faces across the engine


def on_face(port, cylinder):
    """The point cloud in one face's frame."""
    m = re.search(rf'frame {port}_face = place\(origin: \[.*?\], z: \[(.*?)\], x: \[(.*?)\]\)', HEAD)
    z, x = (np.array([float(v) for v in t.split(',')]) for t in m.groups())
    lean, side = LEAN[cylinder]
    up = np.array([0, np.sin(np.radians(lean)), np.cos(np.radians(lean))])
    across = np.array([side, 0, 0])
    head = np.stack([across, np.cross(up, across), up], 1)
    z = head @ z / np.linalg.norm(z)
    x = head @ x
    x -= z * (x @ z)
    x /= np.linalg.norm(x)
    return (Q - np.array(PORTS[f'{port} {cylinder}'][:3], float)) @ np.stack([x, np.cross(z, x), z], 1)


# The screw centres and the lug radius the model uses. They were read by eye from the points; this checks them against the points.
LUG = 8.5
SHARED = json.loads((ROOT / 'model/shared.json').read_text(encoding='utf-8'))['dimensions']
SCREWS = {port: (SHARED[port + '_screw_x']['value'], SHARED[port + '_screw_y']['value']) for port in ('in', 'ex')}
for port, low, high, inner, screw in (('inlet', -8, -0.5, 29, SCREWS['in']), ('exhaust', 1, 10, 25, SCREWS['ex'])):
    for cylinder in LEAN:
        p = on_face(port, cylinder)
        r = np.hypot(p[:, 0], p[:, 1])
        for side in (1, -1):
            x, y = side * np.array(screw)
            near = np.hypot(p[:, 0] - x, p[:, 1] - y)
            rim = near[(p[:, 2] > low) & (p[:, 2] < high) & (r > inner) & (abs(near - LUG) < 1.5)] - LUG
            top = p[(near < 7) & (near > 4) & (p[:, 2] > low + 1)][:, 2]
            print(f'{port} {cylinder}: {len(rim)} points on the rim of the lug at ({x}, {y}); middle one {np.median(rim):+.1f} from {LUG} mm radius, '
                  f'nine in ten within {np.percentile(abs(rim), 90):.1f}; lug face {np.median(top):.1f} above the port face')
        if port == 'exhaust':
            wall = r[(p[:, 2] > 1) & (p[:, 2] < 5) & (r > 17.5) & (r < 20.5)]
            rim = p[(r > 20) & (r < 22) & (p[:, 2] > 3) & (p[:, 2] < 8)][:, 2]
            print(f'{port} {cylinder}: socket {2 * np.median(wall):.1f} across, {np.median(rim):.1f} deep')
