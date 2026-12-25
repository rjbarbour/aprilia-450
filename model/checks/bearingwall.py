"""Metal left round and behind the input shaft's left bearing in the left case half (issue #294).

Probes the part along lines that leave the bearing seat, every 3 degrees and every millimetre along the shaft, in steps of 0.1 mm, and prints the shortest run of metal.
Run:  python3 model/checks/bearingwall.py <project folder>
"""
import json, pathlib, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
root = sys.argv[1] if len(sys.argv) > 1 else str(paths.PROJECT)
SIZE = {k: v["value"] for k, v in json.load(open(paths.GENERATORS.parent / "shared.json"))["dimensions"].items()}
Y, Z, R = SIZE["main_y"], SIZE["main_z"], SIZE["input_left_d"] / 2
INNER = 40                                      # the seat's inner end, as in cases.py
OUTER = INNER + SIZE["input_left_w"]
STEP, REACH = 0.1, 8.0
runs = np.arange(STEP, REACH + STEP / 2, STEP)
angles = np.radians(np.arange(0, 360, 3))


def shortest(starts, ways):
    """Length of metal in mm from each start point along its unit direction."""
    points = (starts[:, None, :] + ways[:, None, :] * runs[None, :, None]).reshape(-1, 3)
    f = paths.scratch("bearingwall.txt"); np.savetxt(f, points, fmt="%.3f")
    paths.probe(f, root, "--only", "case_left.part")
    air = (np.loadtxt(f + ".out", usecols=0) > 0).reshape(len(starts), -1)
    return np.where(air.any(axis=1), runs[air.argmax(axis=1)], REACH)


def report(name, starts, ways):
    d = shortest(starts, ways); k = d.argmin()
    print("%-46s least %.1f mm at [%.1f, %.1f, %.1f]; under 4 mm on %.0f%% of the lines" % (name, d[k], *starts[k], 100 * (d < 4).mean()))


round_ = np.array([(0, np.cos(a), np.sin(a)) for a in angles])
seat = [(np.array([x, Y, Z]) + R * w, w) for x in np.arange(INNER + 0.5, OUTER, 1.0) for w in round_]
report("Round the bearing", np.array([s for s, _ in seat]), np.array([w for _, w in seat]))
floor = np.array([(OUTER, Y + r * w[1], Z + r * w[2]) for r in np.arange(16, 23.4, 1.0) for w in round_])
report("Behind the bearing's outer ring", floor, np.tile([1.0, 0, 0], (len(floor), 1)))
relief = np.array([(OUTER + 1, Y + r * w[1], Z + r * w[2]) for r in np.arange(0, 15, 1.0) for w in round_])
report("Behind the shaft's end, in the relief", relief, np.tile([1.0, 0, 0], (len(relief), 1)))
