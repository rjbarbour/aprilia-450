#!/usr/bin/env python3
"""Ways to lengthen the life of the modified engine's gearbox bearings (issue #263).

The rating life of the four bearings over the reference ride of tools/duty, at three torques: with the bearings Aprilia
fitted, with the roller bearing of decision D-30, and with other bearings, gearing, torque limits and planned renewal.

Run from the repository root:
    python3 tools/modified/gearbox.py     writes gearbox.md beside this script
Needs what tools/cylinder needs. Every result is calculated from inputs with the status given in the inputs files, many
of them assumed. Nothing has been built or measured.
"""
import copy
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools" / t) for t in ("duty", "modified", "loadcases", "tunings", "cranktrain", "cylinder")]
import bearing_loads as bl  # noqa: E402
import duty  # noqa: E402
import loadcases as lc  # noqa: E402
import loads  # noqa: E402
import original  # noqa: E402
import tunings  # noqa: E402

SPEC = json.loads((HERE / "gearbox-inputs.json").read_text())
PLANES = original.shaft_planes()
PLACES = [("main", 0), ("main", 1), ("out", 0), ("out", 1)]
NAMES = ["Input shaft, left", "Input shaft, clutch side", "Output shaft, sprocket side", "Output shaft, right"]
FULL = next(i for i, s in enumerate(duty.STATES) if s.get("full"))
FITTED, D30 = [["out", 0]], [["out", 0], ["main", 1]]


def get(name):
    return bl.value(SPEC.get(name), name)


def at_torque(runs, torque):
    """The ride with its full-throttle state at another torque."""
    return [r | {"torque": torque} if i == FULL else r for i, r in enumerate(runs)]


def lives(build, runs, rollers, ratings=None, planes=PLANES, shock=None, share=None):
    """Hours of rating life of each bearing over the ride. `ratings` replaces a bearing's dynamic rating (kN) and exponent."""
    build = copy.copy(build)
    build.rollers, build.planes = rollers, planes
    states = duty.STATES
    if share is not None:                                            # the other states shrink or grow in proportion
        rest = (1 - share) / (1 - states[FULL]["share"])
        states = [s | {"share": share if i == FULL else s["share"] * rest} for i, s in enumerate(states)]
    usual, rating_of = duty.BOX["shock"], duty.rating_of
    try:
        duty.BOX["shock"] = shock or usual
        duty.rating_of = lambda b, *place: (ratings or {}).get(place) or rating_of(b, *place)
        found = duty.bearing_life(build, runs, states)
    finally:
        duty.BOX["shock"], duty.rating_of = usual, rating_of
    return [found[p][0] for p in PLACES]


def spread(build, runs, rollers, torques):
    """Hours of life of the set with the full-throttle time spread over the gears, each at its own torque, at the same engine speed."""
    full, states, held = duty.STATES[FULL], [], []
    for i, (s, r) in enumerate(zip(duty.STATES, runs)):
        if i != FULL:
            states.append(s)
            held.append(r)
    for gear, (part, torque) in enumerate(zip(get("gears"), torques), 1):
        if part:
            states.append(full | {"gear": gear, "share": full["share"] * part})
            held.append({"rpm": runs[FULL]["rpm"], "torque": torque})
    build = copy.copy(build)
    build.rollers = rollers
    return duty.set_life([h for h, _ in duty.bearing_life(build, held, states).values()])


def torque_for(target, life):
    """Torque in N m at which a life that falls with torque comes down to the target."""
    lo, hi = 20.0, 200.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if life(mid) > target else (lo, mid)
    return mid


def failing(hours, life, slope, interval=None):
    """Chance that at least one bearing of the set fails within these hours, with the set renewed at each interval."""
    spells = hours / interval if interval else 1
    return 1 - math.exp(spells * math.log(0.9) * (hours / spells / life) ** slope)


def tilt(forces, bearings, d):
    """Angle in minutes of arc between a plain round shaft of diameter d and its housing, at each of its two bearings."""
    left, right = bearings
    x = np.linspace(min(min(p for _, p in forces), right) - 1, max(max(p for _, p in forces), left) + 1, 20001)
    step, bend = x[1] - x[0], get("shaft_steel") * 1e3 * math.pi * d ** 4 / 64
    found = []
    for axis in (0, 1):
        f = [(v[axis], p) for v, p in forces]
        on_left = -sum(v * (p - right) for v, p in f) / (left - right)
        f += [(on_left, left), (-sum(v for v, _ in f) - on_left, right)]
        moment = sum(v * np.clip(x - p, 0, None) for v, p in f)
        slope = np.cumsum(moment) * step / bend
        height = np.interp(bearings, x, np.cumsum(slope) * step)
        found.append(np.interp(bearings, x, slope) - (height[0] - height[1]) / (left - right))
    return np.degrees(np.hypot(*found)) * 60


def checks(runs, build):
    """Results known without this script."""
    # The input shaft's left bearing, by hand from its load in each state and ISO 281
    used = 0
    for s, r in zip(duty.STATES, runs):
        if s["gear"]:
            load = duty.BOX["shock"] * duty.shaft_loads(s["gear"], r["torque"], build.sprockets[0], PLANES)["main"][0]
            used += s["share"] * r["rpm"] * duty.PRIMARY[0] / duty.PRIMARY[1] * 60 / 1e6 / (duty.BOX["ratings"]["main"][0] * 1000 / load) ** 3
    # A plain shaft with 1 kN half way between bearings 100 mm apart tilts by PL²/16EI at each
    plain = math.degrees(1000 * 100 ** 2 / 16 / (get("shaft_steel") * 1e3 * math.pi * 25 ** 4 / 64)) * 60
    bent = tilt([(np.array([1000.0, 0.0]), 0.0)], (50.0, -50.0), 25)
    a, b = lives(build, runs, FITTED), [h for h, _ in duty.bearing_life(build, runs).values()]
    res = [("The life of the input shaft's left bearing agrees with a sum by hand", abs(lives(build, runs, FITTED)[0] * used - 1) < 1e-9),
           ("With the bearings of the modified engine in tools/duty, the lives are those of tools/duty", np.allclose(lives(build, runs, build.rollers), b)),
           ("A roller bearing at the clutch end changes that bearing's life and no other", np.flatnonzero(~np.isclose(a, b)).tolist() == [1]),
           ("A plain shaft with a central load tilts at its bearings by PL²/16EI", np.allclose(bent, plain, rtol=2e-3)),
           ("One failure in ten at the rating life", abs(failing(700, 700, 1.1) - 0.1) < 1e-9)]
    if not all(ok for _, ok in res):
        raise SystemExit(f"a check failed; nothing written: {[n for n, ok in res if not ok]}")
    return [[n, "pass"] for n, _ in res]


def ride(build):
    runs = []
    for s in duty.STATES:
        rpm = duty.crank_speed(s, build.__dict__)
        runs.append({"rpm": rpm, "torque": 0.0} if s.get("full") else build.hold(rpm, duty.road_power(s)))
    return runs


def main():
    builds, *_ = lc.engine_builds()
    upper_by_engine = lc.upper_torque()
    b, target = builds["Modified original"], get("target")
    part, rpm = ride(b), duty.crank_speed(duty.STATES[FULL], b.__dict__)
    raised = b.e.cycle(rpm, 1.0, b.burn, b.centre, b.tables, b.raised)["torque"]
    upper = upper_by_engine["Modified original"]
    torques = [float(lc.CAP), raised, upper(rpm)]
    top = torques[-1]
    runs = at_torque(part, top)
    tests = checks(runs, b)
    show = lambda h: f"{h:,.0f}"  # noqa: E731
    whole = duty.set_life
    roller, ball = duty.BOX["roller"], duty.BOX["ratings"]["main"][1]
    state = duty.STATES[FULL]
    ordinary = {("out", 0): (ball, 3)}
    ways = [("Ordinary ball bearing beside the sprocket, not Aprilia's", [], None),
            ("As Aprilia fitted them", FITTED, None),
            ("Roller bearing at the clutch end, D-30", D30, None),
            (f"Ball bearing with more balls at the clutch end, {get('maximum_ball'):g} kN", FITTED, {("main", 1): (get("maximum_ball"), 3)}),
            (f"Roller bearing at the input shaft's left end only, {get('small_roller'):g} kN", FITTED, {("main", 0): (get("small_roller"), roller["exponent"])}),
            (f"D-30, and a roller bearing at the input shaft's left end, {get('small_roller'):g} kN", D30, {("main", 0): (get("small_roller"), roller["exponent"])})]
    table, text = duty.table, []
    fitted, stronger = (lives(b, runs, r) for r in (FITTED, D30))
    old = lives(b, runs, [])
    out = ["# Gearbox bearings of the modified engine: results", "",
           "Written by `gearbox.py`; do not edit by hand. Every figure is calculated unless marked, from uncalibrated torques and many assumed inputs. Nothing has been built or measured.", "",
           f"**The bearings Aprilia fitted reach {whole(fitted):,.0f} h as a set at {top:.0f} N m, against a target of {target} h.** With D-30's roller bearing at the clutch end of the input shaft they reach {whole(stronger):,.0f} h. "
           f"The earlier figure of about 340 h took the bearing beside the sprocket for a ball bearing and used the custom engine's positions along the shafts. Aprilia fitted a roller bearing there (documented, reference data section 11).", "", "## Checks", ""]
    out += table(["Check", ""], tests)
    out += ["## Bearings", "",
            f"Hours of rating life (ISO 281) over the reference ride of `tools/duty`, with its shock factor of {duty.BOX['shock']:g} (assumed). The ride spends {state['share']:.0%} of its time at full throttle, in gear {state['gear']} at {rpm:,.0f} rpm (assumed). "
            f"The torque there is the {lc.CAP} N m working limit, the raised inlet of `tools/duty`, or the upper estimate of `tools/airflow`. The four bearings are a set, whose life ends when the chance that one has failed reaches 10%.", ""]
    out += table(["Bearings", *(f"Set at {t:.0f} N m, h" for t in torques), *(f"{n}, at {top:.0f} N m, h" for n in NAMES)],
                 [[name, *(show(whole(lives(b, at_torque(part, t), r, c))) for t in torques), *(show(h) for h in lives(b, runs, r, c))] for name, r, c in ways])
    out += [f"The two bearings of the input shaft now set the life. An ordinary ball bearing in place of Aprilia's roller bearing would become the weakest by far, and would bring the set down to {whole(old):,.0f} h. "
            "The parts catalogue names Aprilia's bearing \"Ball bearing\" (documented), so the replacement has to be matched by part number or by the marking on the ring.", ""]

    # Torque limit and gears
    needs = [torque_for(target, lambda t, r=r: whole(lives(b, at_torque(part, t), r))) for r in ([], FITTED, D30)]
    out += ["## Torque limit", "",
            f"The set reaches {target} h as long as the torque in the ride's full-throttle state stays below {needs[1]:.0f} N m with Aprilia's bearings and {needs[2]:.0f} N m with D-30's. The limit would be {needs[0]:.0f} N m with an ordinary ball bearing beside the sprocket. "
            f"A limit in the lower gears alone changes none of these lives, because the ride's full throttle is all in gear {state['gear']}. The table shows what each gear costs: the hours of full throttle in that gear alone, at {top:.0f} N m and {rpm:,.0f} rpm, that use up the set's rating life.", ""]
    rows = []
    for gear in range(1, 6):
        alone = [{**state, "gear": gear, "share": 1.0}]
        found = []
        for rollers in (FITTED, D30):
            c = copy.copy(b)
            c.rollers = rollers
            found.append([duty.bearing_life(c, [{"rpm": rpm, "torque": top}], alone)[p][0] for p in PLACES])
        load = duty.shaft_loads(gear, top, b.sprockets[0], PLANES)
        rows.append([gear, show(whole(found[0])), NAMES[int(np.argmin(found[0]))], show(whole(found[1])), NAMES[int(np.argmin(found[1]))], *(f"{load[s][i] / 1000:.1f}" for s, i in PLACES)])
    out += table(["Gear", "Set, as fitted, h", "Shortest", "Set with D-30, h", "Shortest", *(f"{n}, load, kN" for n in NAMES)], rows)

    grip, rows = duty.hardest_pull(b.sprockets, PLANES)[1], []
    for limit in (None, *get("low_limits")):
        t = [min(limit or top, grip), limit or top, top, top, top]
        rows.append([f"{limit} N m in first and second" if limit else "none", *(show(spread(b, runs, r, t)) for r in (FITTED, D30))])
    parts = ", ".join(f"{x:.0%}" for x in get("gears"))
    out += [f"**The gear in which the engine is used hard matters as much as the torque.** The next table spreads the same {state['share']:.0%} of full throttle over the gears instead of keeping it in gear {state['gear']}: {parts} of it from first gear to fifth (assumed), at the same engine speed. "
            f"First gear is held to {grip:.0f} N m, at which the tyre slips.", ""]
    out += table(["Torque limit, with full throttle spread over the gears", "Set, as fitted, h", "Set with D-30, h"], rows)

    # Gearing
    rows, front = [], b.sprockets[0]
    for rear in get("rear_sprockets"):
        c = copy.copy(b)
        c.sprockets = [front, rear]
        at = duty.crank_speed(duty.STATES[FULL], c.__dict__)
        r = at_torque(ride(c), upper(at))
        rows.append([f"{front}/{rear}", f"{at:,.0f}", f"{upper(at):.1f}", *(show(whole(lives(c, r, k))) for k in (FITTED, D30))])
    out += ["## Gearing", "", "The same road speeds with another rear sprocket, at the upper estimate of the torque. A larger rear sprocket raises the engine's speed and lowers its torque at each steady speed.", ""]
    out += table(["Sprockets", "Engine speed at full throttle, rpm", "Torque there, N m", "Set, as fitted, h", "Set with D-30, h"], rows)

    # Planned renewal
    low = whole(lives(b, runs, FITTED, shock=max(get("shocks"))))
    rows = []
    for name, life in ((f"As fitted, {whole(fitted):,.0f} h", whole(fitted)), (f"D-30, {whole(stronger):,.0f} h", whole(stronger)), (f"As fitted, with a shock factor of {max(get('shocks')):g}, {low:,.0f} h", low)):
        for slope in get("slopes"):
            rows.append([name, f"{slope:.2f}", f"{failing(target, life, slope):.1%}", f"{failing(target, life, slope, target / 2):.1%}"])
    slope = get("slopes")[0]
    out += ["## Planned renewal", "", f"Most of these failures come at random and not from age, because the Weibull slope is close to 1 (recalled). New bearings at half time therefore remove little of the risk of fatigue. Renewal still makes sense for wear, dirt and damage, which this sum leaves out.", ""]
    out += table(["Bearings and life of the set", "Weibull slope", f"Chance of a failure within {target} h", f"The same, with all four renewed at {target / 2:g} h"], rows)

    # Adventure tuning, and the custom engine
    c = builds["Custom"]
    at = upper_by_engine["Custom"](duty.crank_speed(state, c.__dict__))
    sport = [lives(c, at_torque(ride(c), at), r, planes=duty.PLANES) for r in (FITTED, D30)]
    rows = [[f"Custom, sport, at {at:.0f} N m", *(show(whole(h)) for h in sport)]]
    for engine in ("Modified original", "Custom"):
        found = []
        for r in (FITTED, D30):
            t = tunings.Tuning("Adventure", engine, builds[engine], None, None)
            t.build.rollers = r
            found.append(show(t.ride()["set"]))
        rows.append([f"{engine}, adventure, at {t.cap:g} N m", *found])
    out += ["## Adventure tuning, and the custom engine", "", f"The adventure rows use the ride of `tools/tunings`, whose working life is {t.life:,} h (proposal). The custom engine is drawn with a roller bearing beside the sprocket and a ball bearing at the clutch end, so its first column is the engine as drawn.", ""]
    out += table(["Engine and tuning", "Roller beside the sprocket only, h", "Roller at the clutch end as well, h"], rows)

    # Sensitivity
    near = loads.near_seat()
    cases = [("As above", {}, {})]
    cases += [(f"Full throttle for {x:.0%} of the time", {"share": x}, {}) for x in get("full_shares")]
    cases += [(f"Shock factor {x:g}", {"shock": x}, {}) for x in get("shocks")]
    cases += [(f"Roller bearings rated at {get('low_roller'):g} kN", {}, {"rated": get("low_roller")}), (f"Bearing beside the sprocket at {near:.1f} mm, not {PLANES['out'][0]:g}", {"planes": PLANES | {"out": (near, PLANES["out"][1])}}, {}),
              ("Gears and bearings where the custom engine draws them", {"planes": duty.PLANES}, {})]
    rows = []
    for name, change, other in cases:
        line = [name]
        for r in (FITTED, D30):
            c = {tuple(p): (other["rated"], roller["exponent"]) for p in r} if "rated" in other else None
            h = whole(lives(b, runs, r, c, **change))
            line += [show(h), "yes" if h >= target else "**no**"]
        rows.append(line)
    out += ["## What the result depends on", "", f"One input changed at a time, at {top:.0f} N m.", ""]
    out += table(["Change", "Set, as fitted, h", f"Reaches {target} h", "Set with D-30, h", f"Reaches {target} h"], rows)

    # Tilt
    hard = grip
    rows = []
    for name, key in (("Input shaft", "main"), ("Output shaft", "out")):
        for case, gear, torque in ((f"Hardest first-gear pull, {hard:.0f} N m", 1, hard), (f"Full throttle in gear {state['gear']}, {top:.0f} N m", state["gear"], top)):
            forces, bearings = duty.shaft_forces(gear, torque, b.sprockets[0], PLANES)[key]
            v = [tilt(forces, bearings, d) for d in get("shaft_solid")]
            rows.append([name, case, *(f"{v[1][i]:.1f} to {v[0][i]:.1f}" for i in (0, 1))])
    out += ["## Tilt of the shafts in the bearings", "", f"A roller bearing stands less tilt than a ball bearing. SKF's guide for a roller bearing of this series is {get('tilt_guide')} minutes of arc (documented), and SKF gives no figure for the NUP type. "
            f"The shafts are taken as plain bars of {get('shaft_solid')[1]} and {get('shaft_solid')[0]} mm (assumed), without the stiffness of the gears. The results are in minutes of arc.", ""]
    out += table(["Shaft", "Load", "Left bearing", "Right bearing"], rows)
    out += ["The tilt at the clutch end of the input shaft, where D-30 puts the NUP bearing, is in the right-hand column. The roller bearing beside the sprocket is in the left-hand column of the output shaft. "
            "The hardest pull puts that bearing past SKF's guide, for a short time. Aprilia fitted a roller bearing there all the same.", ""]
    (HERE / "gearbox.md").write_text("\n".join(out).rstrip() + "\n")
    print("written", (HERE / "gearbox.md").relative_to(ROOT))


if __name__ == "__main__":
    main()
