"""Work out how the engine comes apart without one part passing through another.

The order is the Build it tab's assembly order, reversed. Each move goes back the
way it came in, unless the meshes say that way is blocked; then other straight
lines are tried, and a part that is still hemmed in waits until more has come off.

A part counts as blocked when, somewhere along the path, a point of it lies
more than DEPTH inside another part, or the other way round. Shallower overlaps
pass, so that sliding fits and thread engagement do. A first, quick test with
the moving mesh shrunk by SHRINK picks out the places worth measuring. Where two
parts already overlap by more than DEPTH as drawn, the pair is listed in "fits"
and left out of the test, so the test says nothing about it.
"""
import fcl
import numpy as np
import trimesh
from scipy.spatial import cKDTree

SHRINK = 0.6  # mm the moving mesh is shrunk for the quick test
DEPTH = 0.4  # mm of overlap that counts as passing through (assumed)
SAMPLE = 500, 200000  # fewest and most surface points sampled on a part, about 1 per mm2
CHECKED = 4000  # most points measured for one pair at one position
SWEEP = 1.5  # mm between tested positions
NEAR = 0.3  # mm within which two faces count as meeting
GAP = 25.0  # mm a part travels past the point where it is clear
STACK = 8.0  # mm added each time a resting place is already taken
ROUNDS = 300  # tries at moving parked parts out of the way of later moves
PATIENCE = 100  # rounds without fewer crossing moves before giving up


class Solid:
    def __init__(self, vertices, normals, faces):
        self.low = vertices.min(0)
        self.high = vertices.max(0)
        self.fixed = model(vertices, faces)
        self.moving = model(vertices - SHRINK * inward(vertices, normals), faces)
        self.surface = vertices, faces
        self._mesh = self._spread = self._points = self._near = None

    @property
    def mesh(self):
        if self._mesh is None:
            self._mesh = trimesh.Trimesh(*self.surface, process=False)
            self._mesh.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=3)
        return self._mesh

    @property
    def spread(self):
        """Points spread over the faces, and the face each one is on."""
        if self._spread is None:
            count = int(np.clip(self.mesh.area, *SAMPLE))
            self._spread = trimesh.sample.sample_surface(self.mesh, count, seed=1)
        return self._spread

    @property
    def points(self):
        """The corners and the spread points, in a fixed shuffled order."""
        if self._points is None:
            points = np.vstack([self.mesh.vertices, self.spread[0]])
            self._points = points[np.random.default_rng(1).permutation(len(points))]
        return self._points

    @property
    def near(self):
        """(tree of the spread points, the outward normal at each)."""
        if self._near is None:
            points, faces = self.spread
            self._near = cKDTree(points), self.mesh.face_normals[faces]
        return self._near


def inward(vertices, normals):
    """For each vertex, a step that moves every face meeting there by one unit.

    A mesh repeats a vertex for each face on a sharp edge, each with its own
    normal. Stepping each copy along its own normal would leave the edge itself
    where it was, so the copies are moved together.
    """
    unit = normals / np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
    # Neighbours within NEAR count as meeting: the meshes do not always share the
    # exact point where two faces join.
    around = cKDTree(vertices).query_ball_point(vertices, NEAR)
    steps = np.zeros((len(vertices), 3))
    for k, group in enumerate(around):
        meeting = np.unique(np.round(unit[group], 1), axis=0)
        step = np.linalg.lstsq(meeting, np.ones(len(meeting)), rcond=0.2)[0]
        steps[k] = step * min(1.0, 2.0 / max(np.linalg.norm(step), 1e-9))
    return steps


def model(vertices, faces):
    mesh = fcl.BVHModel()
    mesh.beginModel(len(faces), len(vertices))
    mesh.addSubModel(vertices, faces)
    mesh.endModel()
    return mesh


def hit(moving, offset, still, still_offset=(0, 0, 0)):
    a = fcl.CollisionObject(moving, fcl.Transform(np.asarray(offset, dtype=float)))
    b = fcl.CollisionObject(still, fcl.Transform(np.asarray(still_offset, dtype=float)))
    return fcl.collide(a, b, fcl.CollisionRequest(), fcl.CollisionResult()) > 0


def reaches_into(a, offset, b):
    """Whether a point of `a`, moved by `offset` from `b`, lies more than DEPTH inside `b`."""
    points = a.points + offset
    points = points[np.all((points > b.low + DEPTH) & (points < b.high - DEPTH), 1)][:CHECKED]
    if not len(points):
        return False
    # Quick sieve: a point within DEPTH of the surface cannot be deeper than DEPTH,
    # and one in front of the nearest face is outside.
    tree, normals = b.near
    away, index = tree.query(points)
    behind = np.einsum("ij,ij->i", points - tree.data[index], normals[index]) < -0.3 * away
    points = points[(away > DEPTH) & behind]
    # Then measure what is left. Ray counting and the true distance both have to
    # agree, because either can be wrong near a sharp edge or a gap in a mesh.
    for start in range(0, len(points), 50):
        some = points[start:start + 50]
        some = some[b.mesh.contains(some)]
        if len(some) and (trimesh.proximity.closest_point(b.mesh, some)[1] > DEPTH).any():
            return True
    return False


def overlaps(a, offset, b, offset_b=(0, 0, 0)):
    """Whether solid `a` at `offset` passes through solid `b` at `offset_b`."""
    if not hit(a.moving, offset, b.fixed, offset_b):
        return False
    relative = np.asarray(offset, dtype=float) - np.asarray(offset_b, dtype=float)
    return reaches_into(a, relative, b) or reaches_into(b, -relative, a)


def boxes_meet(a_low, a_high, b_low, b_high):
    return bool(np.all(a_low <= b_high) and np.all(b_low <= a_high))


def clear_distance(solids, unit, rest, d):
    """How far the unit travels along d before its box has left the others' box."""
    if not rest:
        return 0.0
    low = np.min([solids[n].low for n in unit], 0)
    high = np.max([solids[n].high for n in unit], 0)
    rest_low = np.min([solids[n].low for n in rest], 0)
    rest_high = np.max([solids[n].high for n in rest], 0)
    best = np.inf
    for axis in range(3):
        if d[axis] > 1e-6:
            best = min(best, (rest_high[axis] - low[axis]) / d[axis])
        elif d[axis] < -1e-6:
            best = min(best, (high[axis] - rest_low[axis]) / -d[axis])
    return float(max(best, 0.0))


def blockers(solids, unit, rest, d, fits, stop_at_first=True):
    """The parts in `rest` that the unit meets on its way out along d."""
    travel = clear_distance(solids, unit, rest, d)
    found = []
    steps = np.arange(SWEEP, travel + SWEEP, SWEEP)
    for name in unit:
        solid = solids[name]
        ends = np.array([solid.low, solid.high, solid.low + d * travel, solid.high + d * travel])
        swept_low, swept_high = ends.min(0), ends.max(0)
        for other in rest:
            target = solids[other]
            if other in found or frozenset((name, other)) in fits:
                continue
            if not boxes_meet(swept_low, swept_high, target.low, target.high):
                continue
            for s in steps:
                off = d * s
                if boxes_meet(solid.low + off, solid.high + off, target.low, target.high) and overlaps(
                        solid, off, target):
                    found.append(other)
                    break
            if found and stop_at_first:
                return found, travel
    return found, travel


def directions(preferred, unit, solids):
    out = [] if preferred is None else [preferred]
    for axis in (0, 1, 2):
        for sign in (1, -1):
            v = np.zeros(3)
            v[axis] = sign
            out.append(v)
    centre = np.mean([(solids[n].low + solids[n].high) / 2 for n in unit], 0)
    radial = np.array([0.0, centre[1], centre[2]])
    if np.linalg.norm(radial) > 1:
        out.insert(1, radial / np.linalg.norm(radial))
    return out


def fitted_pairs(solids, members):
    fits = set()
    for i, a in enumerate(members):
        for b in members[i + 1:]:
            if boxes_meet(solids[a].low, solids[a].high, solids[b].low, solids[b].high) and (
                    overlaps(solids[a], (0, 0, 0), solids[b]) or overlaps(solids[b], (0, 0, 0), solids[a])):
                fits.add(frozenset((a, b)))
    return fits


def with_riders(unit, riders):
    """The unit and every part built on to it, directly or through another part."""
    out = list(unit)
    for name in out:
        out.extend(p for p in riders.get(name, ()) if p not in out)
    return out


def removal_order(solids, moves, members, fits, base=(), riders=None, log=None):
    """[(unit, direction, travel, blockers)] in the order the parts come off.

    Parts in `base` stay where they are. `riders` maps a part to the parts
    already built on to it, which leave with it and are taken off it later.
    """
    riders = riders or {}
    carried = {p for passengers in riders.values() for p in passengers}
    wanted = set(members) - set(base) - carried  # a rider comes off its carrier later, not here
    pending = []
    for _, names, preferred in reversed(moves):
        unit = [n for n in names if n in wanted]
        if unit:
            pending.append((unit, preferred))
    left = set(members) - carried
    done = []
    stuck = {}  # (unit, direction) -> a part that was in the way; still is while that part is on

    def others(unit):
        """What is still in the way: a rider stays fitted until its carrier has left."""
        return sorted(set(with_riders(left, riders)) - set(with_riders(unit, riders)))

    def key(unit, d):
        return tuple(unit), tuple(np.round(d, 4))

    def attempt(unit, preferred):
        rest = others(unit)
        for d in directions(preferred, unit, solids):
            if stuck.get(key(unit, d)) in rest:
                continue
            found, travel = blockers(solids, with_riders(unit, riders), rest, d, fits)
            if not found:
                return d, travel
            stuck[key(unit, d)] = found[0]
        return None

    def take(unit, d, travel, found=()):
        if log:
            log(f"{len(left)} left: {unit} {'meets ' + str(found) if found else 'free'}")
        done.append((unit, d, travel, list(found)))
        left.difference_update(unit)

    while pending:
        for k, (unit, preferred) in enumerate(pending):
            result = attempt(unit, preferred)
            if result:
                take(unit, *result)
                pending.pop(k)
                break
            if len(unit) > 1:
                single = None
                for name in unit:
                    result = attempt([name], preferred)
                    if result:
                        single = name
                        break
                if single:
                    take([single], *result)
                    pending[k] = ([n for n in unit if n != single], preferred)
                    break
        else:
            # Nothing can move freely: take the one that meets fewest parts, and say so.
            # Only the next few are compared: a full search of every part takes hours.
            worst = []
            for k, (unit, preferred) in enumerate(pending[:6]):
                rest = others(unit)
                for d in directions(preferred, unit, solids):
                    found, travel = blockers(solids, with_riders(unit, riders), rest, d, fits, stop_at_first=False)
                    worst.append((len(found), k, len(worst), d, travel, found))
            _, k, _, d, travel, found = min(worst)
            unit, _ = pending.pop(k)
            take(unit, d, travel, found)
    return done


def resting_distances(solids, order, riders, taken):
    """How far each unit ends up, so that no two exploded parts share a place.

    `taken` holds the boxes of places already filled, and gains these.
    """
    out = [0.0] * len(order)
    for k in range(len(order) - 1, -1, -1):
        unit, d, travel, _ = order[k]
        parts = with_riders(unit, riders)
        distance = max(travel, 0.0) + GAP
        for _ in range(200):
            off = d * distance
            boxes = [(solids[n].low + off, solids[n].high + off) for n in parts]
            if not any(boxes_meet(a, b, c, e) for a, b in boxes for c, e in taken):
                break
            distance += STACK
        taken.extend(boxes)
        out[k] = distance
    return out


def crossings(solids, moving, distances, soft, seen=None):
    """[(move number, part moving, parked part)] where a move passes through a part
    that an earlier move has already set down. `moving` is [(parts, direction)],
    one move at a time, in order. `seen` keeps answers from one call for the next:
    most moves are unchanged between rounds.
    """
    seen = {} if seen is None else seen
    at, parked, found = {}, set(), []
    for k, ((parts, d), distance) in enumerate(zip(moving, distances)):
        others = sorted(parked - set(parts))
        steps = np.append(np.arange(SWEEP, distance, SWEEP), distance)
        for name in parts:
            solid, start = solids[name], at.get(name, np.zeros(3))
            end = start + d * distance
            low = np.minimum(solid.low + start, solid.low + end)
            high = np.maximum(solid.high + start, solid.high + end)
            for other in others:
                target, where = solids[other], at[other]
                if frozenset((name, other)) in soft:
                    continue
                if not boxes_meet(low, high, target.low + where, target.high + where):
                    continue
                key = name, start.tobytes(), end.tobytes(), other, where.tobytes()
                if key not in seen:
                    offsets = (start + d * s for s in steps)
                    seen[key] = any(
                        boxes_meet(solid.low + off, solid.high + off, target.low + where, target.high + where)
                        and overlaps(solid, off, target, where) for off in offsets)
                if seen[key]:
                    found.append((k, name, other))
        for name in parts:
            at[name] = at.get(name, np.zeros(3)) + d * distance
        parked.update(parts)
    return found


def make_way(solids, moving, distances, soft):
    """Set a part down further out when a later move would pass through it.

    Only the earliest move that crosses something is dealt with in each round:
    a later set-down often moves with an earlier one, and pushing both at once
    keeps them the same distance apart. Returns the distances and what still
    crosses.
    """
    distances = list(distances)
    pushed, seen = {}, {}
    best = None
    for turn in range(ROUNDS):
        found = crossings(solids, moving, distances, soft, seen)
        count = len({k for k, _, _ in found})
        if best is None or count < best[0]:
            best = (count, list(distances), found, turn)
        elif turn - best[3] > PATIENCE:
            break
        owners = {}  # move number -> earlier moves that set down what it meets
        for k, _, other in found:
            earlier = [j for j in range(k) if other in moving[j][0]]
            if earlier:
                owners.setdefault(k, set()).add(earlier[-1])
        if not owners:
            break
        for j in owners[min(owners)]:
            distances[j] += STACK * 2 ** min(pushed.get(j, 0), 4)
            pushed[j] = pushed.get(j, 0) + 1
    return best[1], best[2]


def riding(moves, members, on):
    """carrier -> parts built on to it before it went on to what holds it.

    The carrier of a part is the nearest thing under it, in what Build it adds it
    to, that is itself added later. So a valve seal pressed on to a guide that is
    already in a loose head leaves the engine with the head, and an impeller
    screwed to a shaft already in its pump belongs to the pump, not the shaft.
    """
    added = {n: k for k, (_, names, _) in enumerate(moves) for n in names}
    out = {}
    for part, carrier in on.items():
        seen = set()
        while part in members and carrier in members and carrier not in seen:
            if added[carrier] > added[part]:
                out.setdefault(carrier, []).append(part)
                break
            seen.add(carrier)
            carrier = on.get(carrier)
    return out


def plan(meshes, moves, members, on, flexible, label=""):
    """The moves that take `members` apart, each with the offset it gives its parts.

    A part's place when exploded is the sum of the offsets of the moves that list
    it. `on` maps a part to the part Build it adds it to. `flexible` parts give
    way as they are fitted, so they neither block nor are blocked.
    """
    solids = {n: Solid(*meshes[n]) for n in members}
    fits = fitted_pairs(solids, members)
    soft = {frozenset((a, b)) for a in members if a in flexible for b in members if a != b}
    riders = riding(moves, set(members), on)
    log = (lambda m: print(f"[{label}] {m}", flush=True)) if label else None

    moving, distances, found_by, taken = [], [], [], []

    def level(group, base, inner):
        order = removal_order(solids, moves, group, fits | soft, base, inner, log)
        for (unit, d, _, found), distance in zip(order, resting_distances(solids, order, inner, taken)):
            moving.append((with_riders(unit, inner), d))
            distances.append(distance)
            found_by.append((unit, list(found)))

    level(members, (), riders)
    # A carrier that itself rides is taken apart after what it rides on, or its
    # passengers would be carried off a second time by that later move.
    on_top = {p: carrier for carrier, passengers in riders.items() for p in passengers}

    def height(part):
        return 1 + height(on_top[part]) if part in on_top else 0

    for carrier, passengers in sorted(riders.items(), key=lambda item: height(item[0])):
        taken.clear()
        # Parts built on to a passenger stay on it here; they come off in its own turn.
        deeper = with_riders(passengers, riders)
        inner = {p: riders[p] for p in deeper if p in riders}
        level([carrier, *deeper], (carrier,), inner)

    distances, crossed = make_way(solids, moving, distances, fits | soft)
    units, blocked = [], []
    for k, ((parts, d), (unit, found), distance) in enumerate(zip(moving, found_by, distances)):
        found += sorted({other for n, _, other in crossed if n == k} - set(found))
        units.append({"parts": parts, "by": [round(float(v), 3) for v in d * distance]})
        if found:
            blocked.append({"parts": unit, "meets": found})
    return {"units": units, "blocked": blocked, "fits": sorted(sorted(pair) for pair in fits)}
