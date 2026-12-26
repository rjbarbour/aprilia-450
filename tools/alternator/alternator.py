#!/usr/bin/env python3
"""The custom engine's alternator: output against speed, losses, the magnets' joint and the crank position sensor (issue #286).

Run from the repository root:
    python3 tools/alternator/alternator.py        writes results.md and output.json beside this script

field.py solves the magnetic field and circuit.py follows the winding, its diodes and the battery against time. tools/budgets reads
output.json. Every result is calculated from inputs whose status is in inputs.json. Nothing has been built or tested.
"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools" / "cranktrain"), str(ROOT / "tools" / "budgets")]
import budgets  # noqa: E402
import circuit  # noqa: E402
from bearing_loads import value  # noqa: E402
from field import MU0, Machine  # noqa: E402

SPEC = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
I = {k: value(v, k) for k, v in SPEC.items() if k != "_note"}
CASES = ("low", "middle", "high")
PAIRS = int(I["poles"] / 2)
COILS = int(I["teeth"] / 3)            # coils in a phase, all in series
CORE = I["core"] / 1e3
WIRE_AREA = math.pi * (I["wire"] / 1e3) ** 2 / 4
RATED = 25                             # A, peak phase current at which the inductance is taken


def warm(name, slope, temperature):
    return name * (1 + slope * (temperature - 20))


def tooth_place(magnet_turn):
    """How far the middle of a rotor tooth stands from the middle of a gap between magnets, degrees."""
    pitch = 360 / I["poles"]
    off = (-I["trigger_turn"] - magnet_turn) % pitch
    return min(off, pitch - off)


def machine(case=1, magnet_turn=None, temperature=None):
    """The drawn alternator, with the magnets and steel of one case."""
    turn = I["magnet_turn"] if magnet_turn is None else magnet_turn
    pitch = 360 / I["poles"]
    shape = {"stator_bore": I["bore"], "slot_bottom": I["slot_bottom"], "tip_inner": I["tip_inner"], "stator_r": I["outside"] / 2, "tooth_w": I["tooth_w"],
             "opening": I["opening"], "slots": int(I["teeth"]), "poles": int(I["poles"]), "magnet_r": I["magnet_in"], "shell_in": I["magnet_out"], "magnet_gap": I["magnet_gap"],
             "shell_out": I["shell_out"], "tooth_out": I["trigger_r"], "trigger_w": I["trigger_w"], "sensor_r": I["sensor_r"], "edge": 85,
             "tooth_turn": math.radians((-I["trigger_turn"] - turn - pitch / 2) % pitch)}
    br = warm(I["remanence"][case], I["remanence_slope"], I["magnet_temp"][case] if temperature is None else temperature)
    rotor = [[b, h * I["rotor_hard"][case]] for b, h in I["rotor_steel"]]
    return Machine(shape, {"stator": I["sheet"], "rotor": rotor}, (br, I["recoil"]))


def turning(m, amps=0.0, ahead=0.0, places=24):
    """Flux through one turn on each tooth for a metre of core while the rotor turns two poles, with a balanced current in step with it."""
    out = []
    step = m.cells // places
    for g in range(places // 2):                      # one pole further on, the same field is found the other way round
        now = [amps * math.cos(2 * math.pi * g / places + m.phase[k] + ahead) for k in range(3)] if amps else (0, 0, 0)
        out.append(m.solve(g * step, now).linkage())
    out += [-x for x in out]
    return np.fft.rfft(np.array(out), axis=0) / (places / 2)


def electrical(case):
    """Flux linkage of a phase by harmonic (Wb), its inductance (H) and its resistance (ohm)."""
    m = machine(case)
    m.phase = (0, 0, 0)
    open_ = turning(m)
    m.phase = np.angle(open_[1])
    unit = open_[1, 0] / abs(open_[1, 0])
    turns, load = I["turns"], I["turns"] * RATED
    flux = {k: float((open_[k, 0] / unit ** k).real) * CORE * COILS * turns for k in (1, 5, 7)}
    # The rotor's places are the same as without current. With six, the fifth and seventh harmonics would be counted in the first.
    across, against = (turning(m, load, a)[1, 0] for a in (math.pi / 2, math.pi))
    each = [abs(x - open_[1, 0]) / load for x in (across, against)]                         # H per turn squared and metre
    core_l = sum(each) / 2 * CORE
    long, end = coil_wire()
    end_l = I["end_leakage"][case] * MU0 * end
    ohm = I["copper_ohm"] * (1 + I["copper_slope"] * (I["copper_temp"][case] - 20))
    return {"flux": flux, "henry": COILS * turns ** 2 * (core_l + end_l), "ohm": ohm * COILS * long / WIRE_AREA, "axes": [x * CORE for x in each], "end": end_l, "machine": m}


def coil_wire():
    """Length of wire in one coil, and the length of its mean turn that lies outside the core, m. The coil has two layers."""
    inner = math.ceil(I["turns"] / 2)
    length = 0.0
    for layer, count in ((0, inner), (1, int(I["turns"]) - inner)):
        reach = I["insulation"] + (layer + 0.5) * I["wire"] * 1.085          # the enamel adds 8.5% (recalled, grade 2)
        length += count * (2 * (I["core"] + I["tooth_w"]) + 2 * math.pi * reach) / 1e3
    return length, length / I["turns"] - 2 * CORE


def output(case, found=None):
    e = found or electrical(case)
    amps, rms, peak = circuit.run(e["flux"], PAIRS, I["speeds"], e["henry"], e["ohm"], I["volts"], I["drop"][case])
    return {"amps": amps, "watts": amps * I["volts"], "rms": rms, "peak": peak, "copper": 3 * e["ohm"] * rms ** 2, "diodes": 2 * I["drop"][case] * amps}


def iron_loss(m, rpm):
    """Loss in the core with no current, W, from the highest flux density that each place sees, and the core's mass, kg."""
    most = np.zeros(m.slot.shape)
    for g in range(0, m.cells, m.cells // 24):
        f = m.solve(g)
        most = np.maximum(most, f.cells(f.b))
    t = I["sheet_loss"]
    hertz = rpm / 60 * PAIRS
    logs = [np.interp(np.log(np.maximum(most, 0.05)), np.log(t["tesla"]), np.log(t[k])) for k in ("400", "1000")]
    steep = (np.log(t["1000"][-1]) - np.log(t["1000"][-2])) / math.log(t["tesla"][-1] / t["tesla"][-2])
    past = np.maximum(np.log(np.maximum(most, 0.05) / t["tesla"][-1]), 0) * steep
    share = (math.log(hertz) - math.log(400)) / math.log(1000 / 400)
    each = np.exp(logs[0] + (logs[1] - logs[0]) * share + past)
    weight = m._cell_area() * m.iron * I["teeth"] / 3 * CORE * I["sheet_density"]
    return I["built_loss"] * float((each * weight).sum()), float(weight.sum()), float(most[m.tooth_iron].max())


def loads():
    """Electrical loads at the rev limit and at idle, W: low, middle and high."""
    return budgets.electrical_loads()[2:]


def magnets(e, o):
    """Pressure on the magnets, stress in their glue, and how near they come to losing magnetism."""
    r, thick = (I["magnet_in"] + I["magnet_out"]) / 2e3, (I["magnet_out"] - I["magnet_in"]) / 1e3
    omega = max(I["speeds"]) * math.pi / 30
    heavy = I["magnet_density"] * thick
    alpha = I["joint_torque"] / (I["rotor_inertia"] * 1e-6)
    m = e["machine"]
    f = m.solve(0)
    inside = m.magnet & (np.abs(m.r_mid[:, None] - I["magnet_in"] / 1e3) < 0.7e-3)
    pull = float((f.radial()[inside] ** 2).mean() / (2 * MU0))
    face = math.pi * 2 * r * I["magnet_long"] / 1e3 * (1 - I["poles"] * I["magnet_gap"] / (2 * math.pi * r * 1e3))
    out = {"push": heavy * omega ** 2 * r / 1e6, "pull": pull / 1e6, "shake": heavy * alpha * r / 1e6, "alpha": alpha}
    out["drag"] = float(((o["watts"] + o["copper"] + o["diodes"]) / (np.array(I["speeds"]) * math.pi / 30)).max()) / r / face / 1e6
    out["glue"] = math.hypot(out["pull"], out["shake"] + out["drag"])
    hot = {}
    for temperature in (150, 180):
        k = machine(1, temperature=temperature)
        k.phase = m.phase
        short = e["flux"][1] / e["henry"] * I["turns"]
        worst = 9.9
        for g in range(0, k.cells, k.cells // 6):
            now = [short * math.cos(2 * math.pi * g / k.cells + k.phase[p] + math.pi) for p in range(3)]
            field = k.solve(g, now)
            along = field.radial() * np.where((((np.arange(k.cells) - g) % k.cells) // (k.cells // 2)) % 2, -1, 1)[None, :]
            worst = min(worst, float(np.quantile(along[k.magnet], 0.01)))
        hot[temperature] = {"tesla": worst, "against": (k.br - worst) / (MU0 * I["recoil"]) / 1e3,
                            "bears": I["coercivity"] * (1 + I["coercivity_slope"] * (temperature - 20)), "short": short}
    out["hot"] = hot
    return out


def trace(turn, teeth, rotor):
    """Flux density in the sensor's pin at 30 places while the rotor turns two poles, T."""
    m = machine(magnet_turn=turn)
    m.add_sensor((m.cells // 2 + 0.5) * m.step, 2 * I["sensor_pin"], I["sensor_magnet"])
    return np.array([m.solve(g, teeth=teeth, magnets=rotor).pin_flux() for g in range(0, m.cells, 8)])


def sensor(traces):
    """How fast the flux density in the sensor's pin rises as a tooth arrives, T per radian, with and without the rotor's magnets."""
    apart = 2 * math.pi / I["poles"] * 2 / 30             # crank angle between two positions of the trace, radians

    def edges(x):
        """Steepest rise at each of the two teeth, T per radian. The sensor's voltage follows it."""
        rise = np.diff(np.r_[x, x[0]]) / apart
        half = len(rise) // 2
        middle = int(np.argmax(rise))
        rise = np.roll(rise, half // 2 - middle)
        return sorted((float(rise[:half].max()), float(rise[half:].max())))

    alone, both, before, bare = traces
    steep = edges(both)[0]
    area = math.pi * (I["sensor_pin"] / 1e3) ** 2
    turns = [math.sqrt(I["sensor_inductance"] * 1e-3 / (p * 1e-9)) for p in I["sensor_permeance"]]
    volts = [[t * area * steep * rpm * math.pi / 30 for t in sorted(turns)] for rpm in (I["cold_cranking"], I["warm_cranking"])]
    return {"alone": edges(alone)[0], "both": edges(both), "before": edges(before), "gap": edges(bare)[1], "turns": sorted(turns), "volts": volts}


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


def three(values, digits=0):
    return f"{values[1]:,.{digits}f} ({min(values):,.{digits}f} to {max(values):,.{digits}f})"


def main():
    drawn = I["magnet_turn"]
    with ProcessPoolExecutor() as pool:                     # the cases do not depend on one another
        waiting = [pool.submit(trace, *x) for x in ((drawn, True, False), (drawn, True, True), (0.0, True, True), (drawn, False, True))]
        found = list(pool.map(electrical, range(3)))
        traces = [w.result() for w in waiting]
    out = [output(c, e) for c, e in enumerate(found)]
    speeds = [int(s) for s in I["speeds"]]
    idle, top = speeds.index(int(I["idle"])), len(speeds) - 1
    fast, slow = loads()
    e, o = found[1], out[1]
    iron, core_mass, tooth = iron_loss(e["machine"], speeds[top])
    mag, sen = magnets(e, o), sensor(traces)
    wire, end = coil_wire()
    copper_mass = wire * I["teeth"] * WIRE_AREA * 8960
    need = [w / I["volts"] for w in (fast[1], fast[2])]
    share = o["rms"][top] / o["amps"][top] * I["part_load"]
    part = [3 * e["ohm"] * (n * share) ** 2 for n in need]
    short = e["flux"][1] / e["henry"] / math.sqrt(2)
    shunt = 3 * e["ohm"] * short ** 2
    r_out = I["outside"] / 2e3
    surface = 2 * math.pi * r_out * (CORE + end) + 2 * math.pi * (r_out ** 2 - (I["slot_bottom"] / 1e3) ** 2)
    rise = [(part[0] + iron) / h / surface for h in I["film"]]
    text = ["# Alternator of the custom engine: results", "",
            "Written by `alternator.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json` and from the sizes in `model/source`. Nothing has been built or tested.", "",
            "## Output", "",
            f"{int(I['teeth'])} coils of {int(I['turns'])} turns of {I['wire']:g} mm wire on a core {I['core']:g} mm long, {int(I['poles'])} magnets, three phases in star, charging a battery at {I['volts']:g} V. "
            "The low case has the weakest magnets that the maker allows, the hottest magnets and copper, a rotor steel that is harder to magnetise, and more voltage lost in the regulator.", ""]
    text += table(["Crank speed, rpm", "Output, W", "Charge, A", "Phase current in the middle case, A rms", "Heat in the copper in the middle case, W"],
                  [[f"{s:,}", three([x["watts"][k] for x in out]), three([x["amps"][k] for x in out], 1), f"{o['rms'][k]:.1f}", f"{o['copper'][k]:.0f}"] for k, s in enumerate(speeds)])
    text += table(["Load against output", "Load, W", "Output, W"], [[f"At {speeds[top]:,} rpm", three(fast), three([x["watts"][top] for x in out])],
                                                               [f"At idle, {speeds[idle]:,} rpm", three(slow), three([x["watts"][idle] for x in out])]])
    text += ["These are the greatest outputs, with the regulator passing everything. It is to pass only what the loads take: the copper could not lose the heat of the greatest output at speed. The output at idle sets the size of the core and the number of turns.", "",
             f"Flux linkage of a phase {', '.join(f'{x['flux'][1] * 1e3:.1f}' for x in found)} mWb at its peak, inductance {', '.join(f'{x['henry'] * 1e6:.0f}' for x in found)} µH and resistance "
             f"{', '.join(f'{x['ohm'] * 1e3:.0f}' for x in found)} milliohm in the low, middle and high case. The greatest flux density in a tooth is {tooth:.2f} T.", "",
             "## Heat", ""]
    text += table(["At the rev limit, middle case", "W"], [["Copper, when the regulator passes only the middle load", f"{part[0]:.0f}"], ["Copper, when it passes only the highest load", f"{part[1]:.0f}"],
                                              ["Copper, with a regulator that shorts the winding", f"{shunt:.0f}"], ["Core", f"{iron:.0f}"]])
    text += [f"The regulator has to be of the series kind, which opens the circuit. One that shorts the winding would keep {short:.0f} A in each phase at any speed, and the copper would then give off {shunt / part[0]:.0f} times as much heat.", "",
             f"With the middle load the winding would run about {rise[1]:.0f} to {rise[0]:.0f} K above the oil, for a heat transfer of {I['film'][1]} to {I['film'][0]} W/m² K to oil spray (assumed) over {surface * 1e4:.0f} cm². The heat that leaves through the cover's pads is left out.", "",
             f"Core {core_mass * 1e3:.0f} g without its screw holes, copper {copper_mass * 1e3:.0f} g.", "",
             "## Magnets", "",
             f"At {speeds[top]:,} rpm the magnets press outwards on the rotor's shell with {mag['push']:.2f} MPa, so the shell carries them. The glue has three other loads:", ""]
    text += table(["Load on the glue", "MPa"], [["Pull towards the core with the engine stopped", f"{mag['pull']:.2f}"],
                                               [f"Shaking of the crank, {mag['alpha'] / 1e3:.0f},000 rad/s² when the rotor's joint passes {I['joint_torque']} N m", f"{mag['shake']:.2f}"], ["Drag of the magnets at the greatest output", f"{mag['drag']:.3f}"], ["All together", f"{mag['glue']:.2f}"]])
    text += [f"The glue carries {I['glue'][2]} MPa in shear at 180 °C on mild steel, {I['glue'][2] / mag['glue']:.0f} times as much. That figure is for a fresh joint, not one that has aged in hot oil.", ""]
    text += table(["Magnet temperature", "Least flux density in a magnet with the winding shorted, T", "Field against it, kA/m", "Field that it bears, kA/m"],
                  [[f"{t} °C", f"{h['tesla']:.2f}", f"{h['against']:.0f}", f"{h['bears']:.0f}"] for t, h in mag["hot"].items()])
    text += ["The last column is the least intrinsic coercivity of the grade at that temperature.", "",
             "## Crank position sensor", "",
             "The sensor's voltage follows the rate at which the flux in its pin changes. The table gives the greatest rate as a tooth arrives. The field is solved in one plane, so the figures serve to compare one arrangement with another.", ""]
    rate = lambda *x: " and ".join(f"{math.radians(y) * 1e3:.1f}" for y in x)
    part_of = lambda *x: " and ".join(f"{100 * y / sen['alone']:.0f}%" for y in x)
    text += table(["Arrangement", "Greatest rate, mT for each degree", "Against the sensor alone"], [
        ["Sensor's own magnet only", rate(sen["alone"]), "100%"],
        [f"With the rotor's magnets as drawn: teeth and magnet gaps {tooth_place(I['magnet_turn']):.0f} degrees apart", rate(*sen["both"]) + ", at teeth in turn", part_of(*sen["both"])],
        [f"With the rotor's magnets as drawn before #286: {tooth_place(0):.0f} degrees apart", rate(*sen["before"]) + ", at teeth in turn", part_of(*sen["before"])],
        ["With the rotor's magnets and no teeth at all, which overstates the gap of the missing tooth", rate(sen["gap"]), part_of(sen["gap"])]])
    v = sen["volts"]
    text += [f"The voltage grows with speed. At {I['warm_cranking']:.0f} rpm, the slowest that the starter is calculated to turn a warm engine, the peak at the weaker teeth would be {v[1][0]:.2f} to {v[1][1]:.2f} V. "
             "A cold engine is calculated to stop for a moment at the first compressions, and the sensor gives no voltage while the crank stands still. "
             f"If the motor gives all of its 480 W, a cold engine keeps turning at {I['cold_cranking']:.0f} rpm or more, and the peak would be {v[0][0]:.2f} to {v[0][1]:.2f} V. The speeds are from `model/checks/results-209/cranking.txt`. "
             f"That assumes {sen['turns'][0]:,.0f} to {sen['turns'][1]:,.0f} turns in its coil, estimated from its inductance. The magnets' share of the signal does not change with speed.", ""]
    (HERE / "results.md").write_text("\n".join(text).rstrip() + "\n", encoding="utf-8")
    status = "calculated: tools/alternator/alternator.py, low, middle and high case"
    (HERE / "output.json").write_text(json.dumps({"idle": {"value": [round(float(x["watts"][idle])) for x in out], "unit": "W", "status": status},
                                                  "limit": {"value": [round(float(x["watts"][top])) for x in out], "unit": "W", "status": status}}, indent=2) + "\n", encoding="utf-8")
    print("wrote tools/alternator/results.md and output.json")


if __name__ == "__main__":
    main()
