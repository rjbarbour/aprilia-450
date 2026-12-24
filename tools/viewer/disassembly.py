"""Work out how the engine comes apart without one part passing through another.

The order is the Build it tab's assembly order, reversed. Each move goes back the
way it came in, unless the meshes say that way is blocked; then other straight
lines are tried, and a part that is still hemmed in waits until more has come off.

A part counts as blocked when its mesh, shrunk by SHRINK, meets another part
anywhere along the path. The shrink lets sliding fits and thread engagement
pass. Where two parts already meet by more than that as drawn, the pair is
listed in "fits" and left out of the test, so the test says nothing about it.
"""
import fcl
import numpy as np
from scipy.spatial import cKDTree

SHRINK = 0.6  # mm
SWEEP = 1.5  # mm between tested positions
NEAR = 0.3  # mm within which two faces count as meeting
GAP = 25.0  # mm a part travels past the point where it is clear
STACK = 8.0  # mm added each time a resting place is already taken
ROUNDS = 24  # tries at moving parked parts out of the way of later moves


class Solid:
    def __init__(self, vertices, normals, faces):
        self.low = vertices.min(0)
        self.high = vertices.max(0)
        self.fixed = model(vertices, faces)
        self.moving = model(vertices - SHRINK * inward(vertices, normals), faces)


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
                if boxes_meet(solid.low + off, solid.high + off, target.low, target.high) and hit(
                        solid.moving, off, target.fixed):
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
                    hit(solids[a].moving, (0, 0, 0), solids[b].fixed)
                    or hit(solids[b].moving, (0, 0, 0), solids[a].fixed)):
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


def crossings(solids, order, riders, distances, at, parked, soft):
    """[(unit number, part moving, parked part)] where a move passes through a part
    that an earlier move has already set down. Units move one at a time, in order.

    `at` is each part's offset before these moves and `parked` the parts already
    out; neither is changed.
    """
    at, parked, found = dict(at), set(parked), []
    for k, ((unit, d, _, _), distance) in enumerate(zip(order, distances)):
        parts = with_riders(unit, riders)
        others = sorted(parked - set(parts))
        steps = np.append(np.arange(SWEEP, distance, SWEEP), distance)
        for name in parts:
            solid, start = solids[name], at[name]
            end = start + d * distance
            low = np.minimum(solid.low + start, solid.low + end)
            high = np.maximum(solid.high + start, solid.high + end)
            for other in others:
                target, where = solids[other], at[other]
                if frozenset((name, other)) in soft:
                    continue
                if not boxes_meet(low, high, target.low + where, target.high + where):
                    continue
                for s in steps:
                    off = start + d * s
                    if boxes_meet(solid.low + off, solid.high + off, target.low + where,
                                  target.high + where) and hit(solid.moving, off, target.fixed, where):
                        found.append((k, name, other))
                        break
        for name in parts:
            at[name] = at[name] + d * distance
        parked.update(parts)
    return found


def make_way(solids, order, riders, distances, at, parked, soft):
    """Set a part down further out when a later move would pass through it.

    Returns the new distances and what still crosses.
    """
    distances = list(distances)
    best = None
    for attempt in range(ROUNDS):
        found = crossings(solids, order, riders, distances, at, parked, soft)
        if best is None or len(found) < len(best[1]):
            best = (list(distances), found)
        owner = {n: k for k, (unit, *_) in enumerate(order) for n in with_riders(unit, riders)}
        push = {owner[other] for k, _, other in found if owner.get(other, k) < k}
        if not push:
            break
        for k in push:
            distances[k] += STACK * (1 + attempt // 4)
    return best


def riding(moves, members, on):
    """carrier -> parts built on to it before it went on to the engine."""
    added = {n: k for k, (_, names, _) in enumerate(moves) for n in names}
    out = {}
    for part, carrier in on.items():
        if part in members and carrier in members and added[carrier] > added[part]:
            out.setdefault(carrier, []).append(part)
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

    units, blocked, taken = [], [], []
    at = {n: np.zeros(3) for n in members}
    parked = set()

    def level(group, base, inner):
        order = removal_order(solids, moves, group, fits | soft, base, inner, log)
        distances = resting_distances(solids, order, inner, taken)
        distances, crossed = make_way(solids, order, inner, distances, at, parked, fits | soft)
        for k, ((unit, d, _, found), distance) in enumerate(zip(order, distances)):
            found = found + sorted({other for n, _, other in crossed if n == k} - set(found))
            parts = with_riders(unit, inner)
            units.append({"parts": parts, "by": [round(float(v), 3) for v in d * distance]})
            for name in parts:
                at[name] = at[name] + d * distance
            parked.update(parts)
            if found:
                blocked.append({"parts": unit, "meets": found})

    level(members, (), riders)
    for carrier, passengers in riders.items():
        taken.clear()
        level([carrier, *passengers], (carrier,), {})
    return {"units": units, "blocked": blocked, "fits": sorted(sorted(pair) for pair in fits)}
