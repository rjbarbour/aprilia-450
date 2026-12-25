"""How far each rod bolt's head reaches from the crank's axis, in every direction, against the case groove it runs in.

    python3 model/checks/boltreach.py [largest head diameter, mm: 13]

The rods' positions repeat every crank turn, so one turn covers two. Sizes come from the model; the groove comes from
model/generators/cases.py. The head's outline is taken as round, with the 0.5 mm bevel of rod_bolt.part. Crank, rod and bearings are
taken as rigid.
"""
import math
import pathlib
import re
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths

WANTED = 1.5        # mm of running clearance, assumed


def number(part, pattern):
    return float(re.search(pattern, (paths.PROJECT / part).read_text(encoding="utf-8")).group(1))


def groove():
    """Radius of the groove in each whole degree from the rear horizontal, upward positive, -180 to 179."""
    text = (paths.GENERATORS / "cases.py").read_text(encoding="utf-8")
    small = float(re.search(r"BOLT_GROOVE_R = '([\d.]+)'", text).group(1))
    big, wide, high, y, z, turn = map(float, re.search(
        r"BOLT_GROOVE = .*circle\(r: ([\d.]+)\) - rect\(([\d.]+), ([\d.]+), center: \[(-?[\d.]+), (-?[\d.]+)\], turn: (-?[\d.]+) deg", text).groups())
    a, r = np.radians(np.arange(-180, 180) + .5), np.arange(small, big + .01, .02)
    p, t = np.stack([np.outer(np.cos(a), r) - y, np.outer(np.sin(a), r) - z]), math.radians(turn)
    kept = (np.abs(p[0]*math.cos(t) + p[1]*math.sin(t)) > wide/2) | (np.abs(p[1]*math.cos(t) - p[0]*math.sin(t)) > high/2)
    open_to = np.where(kept.all(1), big, small)
    for i in np.where(~kept.all(1))[0]:        # the groove ends at the first radius that the kept land covers
        open_to[i] = r[np.argmin(kept[i])]
    return open_to


def reach(diameter):
    """Farthest point of any bolt head from the crank's axis in the same directions, mm."""
    throw, length = number("crank.part.txt", r"param stroke: length = ([\d.]+)")/2, number("rod.part.txt", r"param length: length = ([\d.]+)")
    bolt, seat = number("rod.part.txt", r"let bolt_y = ([\d.]+)"), -number("rod.part.txt", r"let seat_z = (-[\d.]+)")
    high = number("rod_bolt.part.txt", r"let head_h = ([\d.]+)")
    corners = [(diameter/2, 0), (diameter/2, high - .5), (diameter/2 - .5, high), (.5 - diameter/2, high)]
    outline = [(bolt + a + (c - a)*k/20, seat + b + (d - b)*k/20) for (a, b), (c, d) in zip(corners, corners[1:]) for k in range(21)]
    turned, best = np.radians(np.arange(0, 360, .1)), np.zeros(360)
    pin = throw*np.c_[-np.sin(turned), np.cos(turned)]                      # the crank turns from up toward the front, -y
    leans = [number("crank_train.asm.txt", r"let af = ([\d.]+)"), -number("crank_train.asm.txt", r"let ar = ([\d.]+)")]
    for lean in map(math.radians, leans):
        along, across = np.array([-math.sin(lean), math.cos(lean)]), np.array([math.cos(lean), math.sin(lean)])
        small_end = (pin @ along + np.sqrt(length**2 - (pin @ across)**2))[:, None]*along
        up = (small_end - pin)/length
        side = np.c_[up[:, 1], -up[:, 0]]
        for hand in (1, -1):
            for y, z in outline:
                p = pin + hand*y*side - z*up
                np.maximum.at(best, np.floor(np.degrees(np.arctan2(p[:, 1], p[:, 0]))).astype(int) % 360, np.hypot(*p.T))
    return np.roll(best, 180)


if __name__ == "__main__":
    widest = float((sys.argv[1:] or [13])[0])
    room, good = groove(), True
    for d in (number("rod_bolt.part.txt", r"param head_d: length = ([\d.]+)"), widest):
        far = reach(d)
        i = int(np.argmin(room - far))
        good &= room[i] - far[i] >= WANTED - .02
        print(f"head {d:g} mm across: reaches {far.max():.2f} mm; least gap to the groove's floor {room[i]-far[i]:.2f} mm, {i-180} degrees from the rear horizontal; {WANTED:g} wanted")
    if not good:
        raise SystemExit("too close")
