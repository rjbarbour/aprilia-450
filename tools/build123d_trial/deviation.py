"""Check two STEP solids against each other without a Boolean operation.

Usage: python deviation.py A.step B.step [SPACING_MM] [--one-way]

--one-way checks A against B only, so that the two directions can run at once.

Samples points on every face of each solid and measures how far each is from
the other's surface. Points more than 0.01 mm away are reported by face. A
difference smaller than the spacing can fall between the points.
"""
import math
import sys

from build123d import Vertex, import_step

ARGS = [a for a in sys.argv[1:] if a != "--one-way"]
SPACING = float(ARGS[2]) if len(ARGS) > 2 else 2.0
FAR = 0.01


def samples(face):
    """Points on a face: its edges, and a grid over it."""
    for edge in face.edges():
        for i in range(max(2, math.ceil(edge.length / SPACING)) + 1):
            yield edge.position_at(i / max(2, math.ceil(edge.length / SPACING)))
    size = face.bounding_box().size
    n = max(2, min(400, math.ceil(max(size.X, size.Y, size.Z) * 1.6 / SPACING)))
    for i in range(1, n):
        for j in range(1, n):
            point = face.position_at(i / n, j / n)
            if face.is_inside(point):
                yield point


def check(a, b):
    others = []
    for f in b.faces():
        bb = f.bounding_box()
        others.append((f, ((bb.min.X, bb.min.Y, bb.min.Z), (bb.max.X, bb.max.Y, bb.max.Z))))
    count, bad, last = 0, [], None
    for face in a.faces():
        worst, far = 0.0, []
        for p in samples(face):
            count += 1
            vertex, best = Vertex(p.X, p.Y, p.Z), math.inf
            # Neighbouring points usually land on the same face, so try it first
            for index in ([last] if last is not None else []) + list(range(len(others))):
                other, bb = others[index]
                gap = math.hypot(*(max(lo - v, 0, v - hi) for v, lo, hi in zip((p.X, p.Y, p.Z), *bb)))
                if gap < min(best, 10):
                    best = min(best, vertex.distance_to(other))
                    if best < FAR:
                        last = index
                        break
            if best >= FAR:
                far.append((p.X, p.Y, p.Z))
                worst = max(worst, best)
        if far:
            bad.append((worst, far))
    return count, bad


solids = [import_step(path).solids()[0] for path in ARGS[:2]]
directions = [("first against second", *solids), ("second against first", *solids[::-1])]
for name, x, y in directions[:1] if "--one-way" in sys.argv else directions:
    count, bad = check(x, y)
    print(f"{name}: {count} points, {sum(len(f) for _, f in bad)} more than {FAR} mm away, "
          f"on {len(bad)} faces")
    for worst, far in sorted(bad, key=lambda b: -b[0]):
        worst = "over 10" if math.isinf(worst) else f"{worst:.3f}"
        lo, hi = [min(c) for c in zip(*far)], [max(c) for c in zip(*far)]
        print(f"  up to {worst} mm, {len(far)} points, all within x {lo[0]:.1f}..{hi[0]:.1f} "
              f"y {lo[1]:.1f}..{hi[1]:.1f} z {lo[2]:.1f}..{hi[2]:.1f}")
