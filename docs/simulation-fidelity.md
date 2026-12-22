# Simulation fidelity for this project

Which level of simulation answers which question about the draft engine, what each level needs as input, and which level the project uses now. It applies the general guide in [`resources/simulation/`](../resources/simulation/README.md) to this engine. Written 2026-12-22 for issue #20.

## Recommendation

1. **Dyno pull and throttle control in Try it (issue #19): level 1**, a torque-map replay. It is labelled in the scene as illustrated, because the torque map is assumed.
2. **Load checks in the Model and checks milestone (issues #11, #12 and the stress tests): level 2**, a crank-angle cylinder model run as a script outside the 3D Builds design. It supplies cylinder pressure against crank angle, which level 1 cannot.
3. **Levels 3 and 4 wait.** Level 3 needs intake and exhaust dimensions that the project does not have. Level 4 is commissioned work and belongs after the option decision (issue #7).

The reason for the split is in the guide's fourth test: two pressure curves with the same mean indicated torque, 35.78 N·m, gave peak big-end reactions of 16.22 kN and 37.92 kN (calculated, synthetic single cylinder). A torque curve can drive a dyno display. It cannot size a rod or a bearing.

## Levels

| Level | Model | Answers | Does not answer |
|---|---|---|---|
| 0 | Joints and motion only: the present Try it scene | Phasing, firing order, clearances through the cycle, what turns what | Anything about power, load or heat |
| 1 | Torque map against speed and throttle, shaft inertia, a brake load | How a pull looks and sounds; how inertia and gearing change response | Whether the engine makes that torque; any internal load |
| 2 | Crank-angle cylinder model: volume from the mechanism, valve flow from lift and a discharge coefficient, a prescribed burn rate, wall heat loss | Pressure against crank angle; gas force on piston, rod and bearings; indicated torque and its ripple; sensitivity to compression ratio and valve timing | Wave tuning in the pipes; knock; whether the assumed burn rate is right |
| 3 | Level 2 cylinders joined to one-dimensional intake and exhaust pipes | Torque curve shape from pipe lengths; interaction of the two cylinders at their uneven firing intervals (documented, [`engine-reference-data.md`](reference/engine-reference-data.md) §4) | Flow detail inside ports; anything the pipe dimensions do not capture |
| 4 | Three-dimensional flow, finite-element structure, lubricated bearing and ring models | Port flow coefficients, stress at fillets and joints, film thickness | Nothing without measured inputs to calibrate against |

## What each level needs

Status of each input in this project: held, assumed or missing.

| Input | Level | Status |
|---|---|---|
| Bore, stroke, V angle | 0 up | Held (documented): [`engine-reference-data.md`](reference/engine-reference-data.md) §2 |
| Rod length, piston and rod masses, crank inertia | 1 up | Held as drawn in the model (measured in the model); no part has been weighed |
| Compression ratio | 2 up | Held (calculated from chamber volumes measured in the model): [`model/README.md`](../model/README.md) |
| Valve timing | 2 up | Held for the original (documented): [`engine-reference-data.md`](reference/engine-reference-data.md) §2. The model's cams have no ramps yet (issue #11) |
| Valve lift against cam angle | 2 up | Held as drawn; changes with #11 |
| Valve head and seat diameters | 2 up | Held as drawn; the original's are not yet read from a source |
| Discharge coefficient against lift | 2 up | Assumed from textbook ranges until a flow bench or level 4 supplies it |
| Burn rate (start, duration, shape) | 2 up | Assumed; a family of curves, not one |
| Wall heat-loss correlation | 2 up | Assumed (a published correlation at its default constants) |
| Brake torque or power of the original | 1 up | Missing: no figure has been read from a source in this project |
| Friction against speed | 1 up | Assumed |
| Throttle body bore | 1 up | Held for the original (documented): [`engine-reference-data.md`](reference/engine-reference-data.md) §2. The model's value is a parameter of `model/source/throttle_body.part.txt` |
| Inlet face diameter at the head | 2 up | Held (measured, engine scan): [`engine-reference-data.md`](reference/engine-reference-data.md) §6. Port geometry, separate from the throttle bore |
| Intake tract and airbox dimensions | 3 | Missing |
| Exhaust pipe lengths and diameters | 3 | Missing; only the exhaust face diameter is held (measured, engine scan): [`engine-reference-data.md`](reference/engine-reference-data.md) §6 |
| Measured cylinder pressure | calibration of 2 up | Missing; needs a running original engine with a pressure transducer |

## How the levels connect

1. A level 2 script computes pressure against crank angle at each speed and throttle point, for several assumed burn rates.
2. From those it writes two things: a torque map, and the full pressure history against crank angle for every case. It does not reduce a history to a peak.
3. The torque map goes into the Try it scene (level 1). Until the script exists, the scene uses a torque map built from the assumed brake mean effective pressure recorded in [`model/README.md`](../model/README.md), with an assumed fall-off either side of peak torque.
4. The pressure histories go to a force balance for the rod, pin and bearing checks (issue #12). At each crank angle it combines gas force with the inertia of the reciprocating and rotating masses and keeps the signed, time-ordered result. The largest load in each direction over all cases then goes to the 3D Builds stress tests. The worst tension on a rod comes at high speed with little gas load, away from peak pressure, so a peak gas force alone would miss it. [`load_path.py`](../resources/simulation/examples/load_path.py) in the guide is the pattern.
5. The valve-train check in issue #11 is separate and needs no gas model to start: cam acceleration, the equivalent mass of valve and follower, and spring force give the speed at which the follower would leave the cam.

The script uses NumPy and SciPy and lives under `tools/`. Each input carries its evidence status in the input file, and the script refuses to run with a critical input missing instead of falling back to a default. Both rules come from the guide.

## What this does not establish

No level here predicts what the engine will do. Every result from levels 1 and 2 rests on assumed burn rates, discharge coefficients and friction, and stays "calculated from assumed inputs" until a measurement on a running engine replaces them. The validation plan (issue #24) says which measurement replaces which assumption.
