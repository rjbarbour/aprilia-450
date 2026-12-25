"""Measure the compression ratio, and the least gap between valves and piston, in a built original engine.

    ENGINE_CAD=COMMAND python3 model/original/measure.py unmodified|modified PROJECT_FOLDER

It needs the 3D Builds command (model/README.md, "Set up the build tool") and numpy. PROJECT_FOLDER is one that
generate.py wrote. The gas space is counted on a grid, by the distance from each point to the nearest metal.
"""
import argparse
import math
import pathlib
import re
import sys
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import generate as gen  # noqa: E402
import paths  # noqa: E402

STEP = 0.75  # mm, the grid


def top(d, cylinder, firing):
    """Crank angle at the top of the stroke, with the valves closed (firing) or both a little open."""
    # The front cylinder fires in the second turn of spin and the rear one in the first
    if cylinder == 'front':
        return d['front_lean'] + (360 if firing else 0)
    return 360 - d['rear_lean'] + (-360 if firing else 0)


def gas_space(d, project, cylinder):
    """Volume above the piston at firing top dead centre, in cc."""
    r = d['bore'] / 2
    xs = np.arange(-r - 1, r + 1 + 1e-9, STEP)
    zs = np.arange(-7, 14 + 1e-9, STEP)
    x, y, z = np.meshgrid(xs, xs, zs, indexing='ij')
    ex, ey, ez = (np.array(gen.world(d, cylinder, v, vector=True)) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    points = np.array(gen.world(d, cylinder, (0, 0, 0))) + x[..., None] * ex + y[..., None] * ey + z[..., None] * ez
    file = paths.scratch(f'original_{project.parent.name}_{cylinder}.txt')
    np.savetxt(file, points.reshape(-1, 3), fmt='%.3f')
    names = ['head', 'barrel', 'gasket', 'plug', 'piston', 'ring_top'] + [f'{k}_valve_{s}' for k in ('inlet', 'exhaust') for s in 'ab']
    out = paths.probe(file, project, '--pose', f'spin={top(d, cylinder, True):g}', of=','.join(f'{cylinder}_{n}' for n in names))
    far = np.loadtxt(out, usecols=0).reshape(x.shape)
    free = far > 0
    # No gas counts behind a closed valve's face, nor below the piston's top ring
    for vx, vy, a, head in ((d['in_x'], -d['in_seat_y'], -d['in_angle'], d['in_head_d']), (d['ex_x_v'], d['ex_seat_y'], d['ex_angle'], d['ex_head_d'])):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        for side in (1, -1):
            px, py, pz = x - side * vx, y - vy, z - d['seat_z']
            along = py * s + pz * c
            across = np.sqrt(px ** 2 + (py - along * s) ** 2 + (pz - along * c) ** 2)
            free &= ~((along > 0.3) & (across < head / 2 + 1.5))
    crown = d['stroke'] / 2 + d['rod_len'] + d['comp_h'] - d['deck']
    free &= z > crown - 6
    seen = np.zeros(free.shape, bool)
    middle = len(xs) // 2
    start = (middle, middle, next(k for k in range(len(zs)) if free[middle, middle, k] and zs[k] > crown - 5))
    queue = deque([start])
    seen[start] = True
    while queue:
        p = queue.popleft()
        for axis in range(3):
            for way in (1, -1):
                q = list(p)
                q[axis] += way
                q = tuple(q)
                if 0 <= q[axis] < free.shape[axis] and free[q] and not seen[q]:
                    seen[q] = True
                    queue.append(q)
    if seen[0].any() or seen[-1].any() or seen[:, 0].any() or seen[:, -1].any() or seen[:, :, -1].any():
        raise SystemExit(f'{cylinder}: the gas space is open to the outside, so its volume means nothing')
    # A cell at a wall counts in part, by its distance from the wall
    near = np.zeros_like(seen)
    for axis in range(3):
        for way in (1, -1):
            near |= np.roll(seen, way, axis=axis)
    part = np.clip(0.5 + far / STEP, 0, 1)
    return float((part * (seen | (near & ~free))).sum()) * STEP ** 3 / 1000


def valve_gap(project, cylinder, valve, spin):
    printed = paths.cad(project, '--pose', f'spin={spin:g}', '--gap', f'{cylinder}_{valve}_valve_a:{cylinder}_piston')
    found = re.search(r'^GAP to .*?: (-?[\d.]+) mm', printed, re.M)
    if not found:
        raise SystemExit(f'no gap found:\n{printed[-1500:]}')
    return float(found.group(1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('variant', choices=gen.TITLES)
    p.add_argument('project', type=pathlib.Path)
    args = p.parse_args()
    project = args.project.resolve()
    d = gen.names(gen.register(args.variant))
    swept = math.pi / 4 * d['bore'] ** 2 * d['stroke'] / 1000
    print(f"Asked for: {d['ratio']}:1. Swept volume of one cylinder: {swept:.1f} cc.")
    for cylinder in ('front', 'rear'):
        room = gas_space(d, project, cylinder)
        print(f'{cylinder}: {room:.2f} cc above the piston, which gives {1 + swept / room:.2f}:1 (measured in the model, {STEP} mm grid)')
    jobs = [(c, v, top(d, c, False) + a) for c in ('front', 'rear') for v, angles in (('inlet', range(0, 41, 10)), ('exhaust', range(-40, 1, 10))) for a in angles]
    with ThreadPoolExecutor(3) as pool:
        gaps = dict(zip(jobs, pool.map(lambda j: valve_gap(project, *j), jobs)))
    for c in ('front', 'rear'):
        for v in ('inlet', 'exhaust'):
            gap, spin = min((g, j[2]) for j, g in gaps.items() if j[:2] == (c, v))
            print(f'{c} {v} valve to piston: least gap {gap:.2f} mm, at crank angle {spin:.1f} (measured in the model at 10 degree steps)')


if __name__ == '__main__':
    main()
