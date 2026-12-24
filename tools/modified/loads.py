#!/usr/bin/env python3
"""Four loads on the modified original engine against their limits (issue #178, items 3 to 5).

The torque through the crank taper with a flywheel weight, the loads on the gearbox bearings beside the sprocket and at
the clutch with the chosen sprockets, and the oil temperature with more oil and no cooler. Each is also worked out for the original as Aprilia built it.

Run from the repository root:
    python3 tools/modified/loads.py     writes loads.md beside this script
Needs what tools/cylinder needs, and pressures.npz beside this script. Every result is calculated from inputs with the
status given in the inputs files, most of them assumed. Nothing has been built or measured.
"""
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools" / t) for t in ("duty", "modified", "cranktrain", "cylinder")]
import bearing_loads as bl  # noqa: E402
import cylinder as cy  # noqa: E402
import duty  # noqa: E402
import modified as mod  # noqa: E402
import original  # noqa: E402
import twist  # noqa: E402

SPEC = json.loads((HERE / "loads-inputs.json").read_text())
SIDE, CLUTCH = "Output shaft, sprocket side", "Input shaft, clutch side"
PLANES = original.shaft_planes()


def get(group, name):
    return bl.value(SPEC[group].get(name), f"{group}.{name}")


# Crank taper

NOW, NEW = f"{mod.RATIO_NOW:g}", f"{mod.get('piston', 'new_ratio'):g}"
PRESSURES = np.load(HERE / "pressures.npz")
TRAIN, _ = mod.train()
STIFF = original.taper_stiffness(twist.T["shear_modulus"], twist.T["taper_grip"]) / twist.model()[2][0]


def extra_inertia(ring, clutch=True):
    """What the original's flywheel, with `ring` g added to its rim, and its starter clutch have over the custom engine's rotor side, kg mm2."""
    return original.flywheel(ring) + clutch * original.clutch_ring() - twist.T["rotor_side"]


@lru_cache(None)
def harmonics(ratio, rpm):
    """Harmonics of each rod's torque at full throttle with the raised inlet, pressures taken between the speeds held."""
    speeds = sorted(int(k.split("|")[2]) for k in PRESSURES.files if k.startswith(f"{ratio}|raised inlet|"))
    p = lambda n: PRESSURES[f"{ratio}|raised inlet|{n}"][:bl.N].astype(float)  # noqa: E731
    low, high = max(s for s in speeds if s <= rpm), min(s for s in speeds if s >= rpm)
    f = 0 if high == low else (rpm - low) / (high - low)
    rods = TRAIN.loads((1 - f) * p(low) + f * p(high), rpm)["rod"]
    return np.fft.rfft([bl.cross(TRAIN.r * TRAIN.pin, rod) for rod in rods], axis=1)


def taper_torque(ratio, limiter, ring, damping, left, clutch=True):
    """Highest torque in N m between rotor and crank up to the limiter, and its speed. `ring` is the added weight in g."""
    J, K, _ = twist.model(left=left * STIFF, rotor=extra_inertia(ring, clutch))
    speeds = range(get("taper", "from_rpm"), limiter + 1, 50)
    return max((twist.response(J, K, None, n, damping, harmonics(ratio, n))[0], n) for n in speeds)


def taper():
    low, high = mod.taper_capacity()
    damp, stiff, target = twist.T["damping"], get("taper", "stiffness"), get("taper", "target")
    now, new = mod.get("speed", "limiter_now"), mod.get("speed", "limiter_new")
    ring = mod.get("flywheel", "ring_masses")[0]
    cases = [("Original", NOW, now, 0), ("Modified, no weight", NEW, new, 0), (f"Modified, {ring} g weight", NEW, new, ring)]
    grid = {c[0]: {(z, s): taper_torque(*c[1:], z, s) for z in damp for s in stiff} for c in cases}
    mid = (damp[1], 1.0)
    rows = []
    for name, _, limiter, _ in cases:
        t = [v[0] for v in grid[name].values()]
        peak, at = grid[name][mid]
        rows.append([name, f"{limiter:,}", f"{peak:.0f} at {at:,}", f"{min(t):.0f} to {max(t):.0f}", f"{low:.0f} to {high:.0f}", f"{(low + high) / 2 / peak:.2f}", f"{low / max(t):.2f} to {high / min(t):.2f}"])
    a, b, c = (grid[x[0]] for x in cases)
    more = lambda x, y: [x[k][0] / y[k][0] - 1 for k in x]  # noqa: E731
    show = lambda v: f"{min(v):+.0%} to {max(v):+.0%}"  # noqa: E731
    out = ["## Crank taper", "",
           "The torque between the alternator rotor and the crank, with the twisting vibration of the shaft included, at full throttle with the raised inlet on the average cycle. "
           f"The flywheel, the starter clutch, the shaft and the taper are those drawn in the model of the original engine ([`model/original`](../../model/original/README.md)), mostly scaled from a drawing or assumed. "
           f"The flywheel's moment of inertia is {original.flywheel():,.0f} kg mm² and the clutch ring's {original.clutch_ring():,.0f}. The weight is drawn on the rim. The rest of the crank is the custom engine's, which stands in. The key is not counted.", ""]
    out += mod.table(["Engine", "Limiter, rpm", f"Peak torque at {mid[0]:.0%} damping, N m at rpm", "Range over the damping and shaft stiffness, N m", "What friction can hold, N m", "Middle factor", "Range of factor"], rows)
    out += [f"Target factor {target:g} (assumed). The damping runs from {damp[0]:.0%} to {damp[-1]:.0%} of critical and the shaft from {min(stiff):g} to {max(stiff):g} times the stiffness of the shaft as drawn, both assumed.", "",
            f"Because the damping and the stiffness are the same unknowns for each engine, the differences between the engines are more use than the levels. For the same damping and stiffness, the weight changes the modified engine's torque by {show(more(c, b))}. "
            f"Against the original, the modified engine carries {show(more(b, a))} without the weight and {show(more(c, a))} with it.", "",
            f"The shape of the starter clutch ring is assumed. Without the ring, the middle factors in the table would be {', '.join(f'{(low + high) / 2 / taper_torque(*c[1:], *mid, clutch=False)[0]:.2f}' for c in cases)}, from top to bottom.", "",
            "The levels are probably too high. They put the original's own joint short of its target, although the fault Aprilia records there is a nut that was not tight enough (documented, technical note 007-2006). Measuring the taper and the rotor would settle the level.", ""]
    return out, dict(low=low, high=high, grid=grid, names=[c[0] for c in cases])


# Gearbox bearings

PLACES = {SIDE: ("out", 0), "Output shaft, right": ("out", 1), "Input shaft, left": ("main", 0), CLUTCH: ("main", 1)}


def rating_life(build, runs, place, dynamic, power):
    """Hours of rating life of one gearbox bearing over the ride, as in duty.bearing_life. `place` is its shaft and side."""
    shaft, side = place
    damage = 0
    for s, r in zip(duty.STATES, runs):
        if s["gear"]:
            a, b = duty.TEETH[s["gear"] - 1]
            rpm = r["rpm"] * duty.PRIMARY[0] / duty.PRIMARY[1] * (a / b if shaft == "out" else 1)
            load = duty.BOX["shock"] * duty.shaft_loads(s["gear"], r["torque"], build.sprockets[0], PLANES)[shaft][side]
            damage += s["share"] * rpm * 60 / 1e6 * (load / dynamic / 1000) ** power
    return 1 / damage


def bearing(builds, runs):
    shock = duty.BOX["shock"]
    dynamic, roller = get("bearing", "roller")
    ball = lambda place: duty.BOX["ratings"][place[0]][place[1]]  # noqa: E731
    rows, factors = [], {}
    for where in (SIDE, CLUTCH):
        kinds = [("ball, as fitted", ball(PLACES[where]), duty.BOX["static_rating"], 3, get("bearing", "ball_target")),
                 ("roller, NUP 205 ECP", dynamic, roller, get("bearing", "roller_exponent"), get("bearing", "roller_target"))]
        for name in ("Original", "Modified original"):
            b = builds[name]
            pull, _, loads = duty.hardest_pull(b.sprockets, PLANES)
            load = loads[where] / 1000
            for kind, c, c0, power, target in kinds[:1] if name == "Original" else kinds:
                factors[where, name, kind] = c0 / load / shock
                rows.append([where, f"{name}, {b.sprockets[0]}/{b.sprockets[1]}", kind, f"{pull / 1000:.1f}", f"{load:.1f}", f"{load * shock:.1f}", f"{c0:g}", f"{c0 / load / shock:.2f}", f"{target:g}", f"{c0 / load:.2f}", f"{rating_life(b, runs[name], PLACES[where], c, power):,.0f}"])
    b = builds["Modified original"]
    most = original.D["out_end"] - (PLANES["sprocket"] - original.D["collar_end"])
    worst = duty.hardest_pull(b.sprockets, PLANES | {"sprocket": most})[2][SIDE] / 1000
    # The spacer runs from the bearing to the sprocket's seat, if it touches both
    near = original.D["collar_end"] - get("bearing", "spacer") - float(original.D["out_brg_left"].split("x")[2]) / 2
    closer = duty.hardest_pull(b.sprockets, PLANES | {"out": (near, PLANES["out"][1])})[2][SIDE] / 1000
    seat, factors["near"] = PLANES["out"][0], roller / closer / shock
    ball_near = duty.BOX["static_rating"] / closer / shock
    lives = {name: rating_life(b, runs["Modified original"], place, ball(place), 3) for name, place in PLACES.items()}
    rollers = [rating_life(b, runs["Modified original"], place, dynamic, get("bearing", "roller_exponent")) if name in (SIDE, CLUTCH) else lives[name] for name, place in PLACES.items()]
    out = ["## Gearbox bearings", "",
           "The two bearings of 25 x 52 x 15 mm in the hardest first-gear pull: all the weight of motorcycle and rider on the rear wheel and the tyre about to slip. The positions of the gears, bearings and sprocket are those drawn in the model of the original engine. "
           "First gear is at the clutch end there, as the service manual shows it (documented, reference data section 4, item 17). The exact positions of the gears and bearings are assumed.", ""]
    out += mod.table(["Bearing", "Engine and sprockets", "Kind", "Chain pull, kN", "Load, kN", f"Load with the shock factor of {shock:g}, kN", "Static rating, kN", "Factor with shock", "Target", "Factor without shock", "Rating life over the ride, h"], rows)
    out += [f"The targets are a bearing maker's least figures for normal running (documented), set against the load with the shock factor. The same maker asks for {get('bearing', 'ball_impact'):g} on a ball bearing and {get('bearing', 'roller_impact'):g} on a roller bearing under impact load. Those compare with the factor without shock.", "",
            f"**The output bearing's position is uncertain.** The table takes the bearing beside the sprocket at {seat:g} mm from the centre plane, where the model of the case has its seat. The spacer's length puts it at {near:.1f} mm instead, if the spacer touches both the bearing and the sprocket (assumed). "
            f"The load on 15/44 would then be {closer:.1f} kN, and the factor with shock {ball_near:.2f} for the ball bearing and {factors['near']:.2f} for the roller bearing.", "",
            f"With the sprocket at the far end of its shaft the load beside it is {worst:.1f} kN, and the roller bearing's factor with shock is {roller / worst / shock:.2f}.", "",
            "The static rating marks the load that starts to dent the bearing's tracks, not the load that breaks it. A bearing past it runs rougher and wears out sooner.", "",
            "Rating life of the ball bearings in the modified engine over the ride:", ""]
    out += mod.table(["Bearing", "Life, h"], [[n, f"{h:,.0f}"] for n, h in lives.items()] + [["The four as a set", f"{duty.set_life(list(lives.values())):,.0f}"], ["The set, with roller bearings beside the sprocket and at the clutch", f"{duty.set_life(rollers):,.0f}"]])
    out += ["`tools/duty` gives other lives for the modified engine, because it uses the positions drawn in the custom engine, where first gear is at the sprocket end.", ""]
    return out, factors


# Oil temperature

BUD = {k: bl.value(duty.BUD["heat"][k], k) for k in ("case_area", "tank_area", "air_film", "oil_heat", "split_low", "split", "split_high")}
AIR, COOLANT = duty.COOL["air"], duty.COOL["hot"]
CRUISE = duty.STATES[0]["kmh"]


def paths(i, kmh, litres):
    """Conductance in W/K from oil to air and to coolant, for the low, middle or high figure i. A tank of the same shape grows in area with volume to the power 2/3."""
    now = mod.get("oil", "change_now")
    area = BUD["case_area"] + BUD["tank_area"] * (litres / now) ** (2 / 3)
    return BUD["air_film"][i] * area * (kmh / CRUISE) ** get("oil", "air_power"), get("oil", "to_coolant")[i]


def settled(watts, air, coolant, cooler=0):
    """Temperature in C at which the oil loses as much heat as it takes in."""
    return (watts + (air + cooler) * AIR + coolant * COOLANT) / (air + cooler + coolant)


def minutes(watts, air, coolant, litres, to, start):
    """Minutes for the oil to warm from `start` to `to`, or infinity."""
    end, store = settled(watts, air, coolant), litres * BUD["oil_heat"] * 1000 + get("oil", "warm_metal") * duty.COOL["metal_heat"] * 1000
    return store / (air + coolant) * math.log((end - start) / (end - to)) / 60 if end > to else math.inf


def needed(watts, air, coolant, at):
    """Conductance in W/K of a cooler that holds the oil at the temperature `at`."""
    return max(0, (watts - air * (at - AIR) - coolant * (at - COOLANT)) / (at - AIR))


def oil(builds, heat):
    limit, target, start, cooler = (get("oil", k) for k in ("limit", "target", "start", "cooler"))
    now = mod.get("oil", "change_now")
    litres = {"Original": now, "Modified original": now + mod.get("oil", "extra")}
    show = lambda v: f"{v[1]:.0f} ({min(v):.0f} to {max(v):.0f})"  # noqa: E731
    time = lambda v: f"{v:.0f}" if math.isfinite(v) else "never"  # noqa: E731
    rows, found = [], {}
    for name, v in litres.items():
        for j, s in enumerate(duty.STATES):
            if s.get("full") or not s["gear"]:
                continue
            # Coolest: least heat and best cooling. Hottest: most heat and worst cooling
            temps = [settled(heat[name][i][j], *paths(2 - i, s["kmh"], v)) for i in range(3)]
            found[name, j] = temps
            rows.append([name, s["name"], f"{heat[name][1][j] / 1000:.1f}", show(temps), f"{(limit - AIR) / (temps[1] - AIR):.2f}", f"{(limit - AIR) / (temps[2] - AIR):.2f} to {(limit - AIR) / (temps[0] - AIR):.2f}"])
    out = ["## Oil temperature", "", f"The temperature at which the oil settles, with air at {AIR} °C, coolant at {COOLANT} °C and no oil cooler. The oil loses heat to the air through the cases and tank, and to metal cooled by the coolant. "
           f"The factor is the rise above the air that a limit of {limit} °C allows, over the calculated rise, so 1 is just at the limit and is the target (assumed). The limit is documented for another engine; Aprilia's was not found.", ""]
    out += mod.table(["Engine", "State", "Heat into the oil, kW", "Oil settles at, °C (range)", "Factor", "Range of factor"], rows)
    q, v = [heat["Modified original"][i][0] for i in range(3)], litres["Modified original"]
    # The same original engine and heat, with only the oil volume changed
    same = [settled(q[1], *paths(1, CRUISE, x)) for x in litres.values()]
    warm = [minutes(q[1], *paths(1, CRUISE, x), x, limit, start) for x in litres.values()]
    out += [f"**More oil hardly changes the temperature.** In the modified engine at 70 mph, going from {now:g} to {v:g} litres lowers the settled temperature from {same[0]:.0f} to {same[1]:.0f} °C, and only because a larger tank has more surface (assumed). The oil goes from {start} to {limit} °C in {time(warm[0])} minutes with {now:g} litres and {time(warm[1])} with {v:g}.", ""]
    needs = {t: [needed(q[i], *paths(2 - i, CRUISE, v), t) for i in range(3)] for t in (target, limit)}
    cooled = [settled(q[i], *paths(2 - i, CRUISE, v), cooler) for i in range(3)]
    found["cooled"] = cooled
    out += mod.table(["Modified engine at a steady 70 mph with an oil cooler", "Middle (range)"], [
        [f"Cooler that holds the oil at {t} °C, W/K", show(x)] for t, x in needs.items()] + [[f"Oil temperature with a cooler of {cooler} W/K, °C", show(cooled)], ["Factor with that cooler", f"{(limit - AIR) / (cooled[1] - AIR):.2f} ({(limit - AIR) / (cooled[2] - AIR):.2f} to {(limit - AIR) / (cooled[0] - AIR):.2f})"]])
    o = heat["Original"][1][0]
    link = (o - paths(1, CRUISE, now)[0] * (limit - AIR)) / (limit - COOLANT)
    out += [f"**The sum has not been checked against an engine.** It puts the original above the limit as well. For the original to settle at {limit} °C with the middle heat, its oil would have to pass {link:.0f} W/K to the coolant, against {get('oil', 'to_coolant')[1]} assumed. So either the original runs hot at a steady 70 mph, or its oil takes in less heat or loses more than is assumed here. A reading of its oil temperature would show which.", ""]
    return out, found


def checks():
    """Results known without this script."""
    F = harmonics(NEW, 5000)
    J, K, _ = twist.model()
    rigid = twist.response(J, K * 1e5, None, 5000, 0.02, F)[0]
    total = F.sum(0)
    total[0] = 0
    plain = float(np.abs(np.fft.irfft(total, bl.N)).max() * J[0] / J.sum())
    t = settled(4000, 20, 30)
    balance = 20 * (t - AIR) + 30 * (t - COOLANT)
    held = settled(4000, 20, 30, needed(4000, 20, 30, 120))
    ring = mod.get("flywheel", "ring_masses")[0]
    rim = original.D["fly_r"], original.D["fly_r"] + original.sizes(ring)["added"]
    by_hand = ring * (rim[0] ** 2 + rim[1] ** 2) / 2000
    res = [("With a rigid shaft, the rotor's torque is its share of the crank torque by inertia", abs(rigid / plain - 1) < 1e-3),
           ("The weight drawn on the flywheel's rim adds the moment of inertia of a plain ring of that mass", abs((original.flywheel(ring) - original.flywheel()) / by_hand - 1) < 1e-3),
           ("The heat lost at the settled oil temperature equals the heat taken in", abs(balance / 4000 - 1) < 1e-9),
           ("A cooler of the size found holds the oil at the temperature asked for", abs(held - 120) < 1e-6)]
    if not all(ok for _, ok in res):
        raise SystemExit("a check failed; nothing written")
    return [[n, "pass"] for n, _ in res]


def run():
    shared = {k: cy.value(v, k) for k, v in duty.CYL["shared"].items()}
    tables, lean = cy.gas_tables(shared["equivalence_ratio"]), cy.gas_tables(duty.get("part_load_mixture"))
    base = cy.Engine(mod.ENGINE, duty.CYL, shared)
    raised = cy.match_power(base, *base.claim, shared["burn_family"][1], shared["burn_centre"], tables)
    builds = {b["name"]: duty.Build(b, shared, tables, lean, raised) for b in duty.BUILDS if b["name"] in ("Original", "Modified original")}
    runs, heat, middle = {}, {}, dict(duty.HEAT)
    for name, b in builds.items():
        heat[name] = []
        for split in ("split_low", "split", "split_high"):
            duty.HEAT.update(zip(middle, BUD[split]))
            r = [b.full(duty.crank_speed(s, b.__dict__), raised) if s.get("full") else b.hold(duty.crank_speed(s, b.__dict__), duty.road_power(s)) for s in duty.STATES]
            heat[name].append([x["oil"] * 1000 for x in r])
            if split == "split":
                runs[name] = r
        duty.HEAT.update(middle)
    return builds, runs, heat


def main():
    tests = checks()
    builds, runs, heat = run()
    out = ["# Four loads on the modified engine: results", "",
           "Written by `loads.py`; do not edit by hand. Every figure is calculated unless marked, from uncalibrated pressures and mostly assumed inputs. Nothing has been built or measured.", "", "## Checks", ""]
    out += mod.table(["Check", ""], tests)
    for part in (taper()[0], bearing(builds, runs)[0], oil(builds, heat)[0]):
        out += part
    (HERE / "loads.md").write_text("\n".join(out).rstrip() + "\n")
    print("written", (HERE / "loads.md").relative_to(ROOT))


if __name__ == "__main__":
    main()
