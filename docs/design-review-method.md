# Third-pass design review: method

How the draft engine is reviewed from requirements down to parts and back up to the whole engine, what a specialist reviewer would expect to find for each item, and what counts as justification. Written 2026-12-23 for issue #56. Tasks and status are in that issue and the issues it lists, not here.

## Name

"Design review" is the usual engineering term for a structured check of a design against its requirements before anything is made. "Third pass" continues the project's count: the first pass was a concept, the second a draft model. It is not called verification, because nothing here is tested.

## Order of work

A part cannot be judged without its loads, and its loads come from the system it sits in. So the review goes down once and up once.

Down, setting requirements and loads:

1. Whole engine: what it must do, in which use, within which mass and service limits.
2. Gas and heat: the pressures, temperatures, heat flows and air flow that follow.
3. Each system: the loads, flows and motions it hands to its parts.

Up, checking:

4. Each part against the checklist below.
5. Each assembly: does it go together, and stay clear in motion?
6. Each system: does it do its job with those parts?
7. Integration: does the engine fit, and do its budgets close?

## Levels and their issues

| Level | Question | Analysis | Issue |
|---|---|---|---|
| Whole engine | What must it do? | Duty cycle, gearing, rev range, power and mass budgets | #8 |
| Gas and heat | What pressures, heat and air flow? | Cylinder model against crank angle (decision D-09) | #57 |
| Cranktrain | Bearing loads, balance, flywheel | Force balance over the cycle; stress tests | #12, #50 |
| Valve train | Lift curve, spring, drive loads | Lift curve tool; then a spring and mass model | #11, #53 |
| Lubrication and cooling | Flow, pressure, film thickness, heat carried | Pipe network sums; bearing sums; heat balance | #13 |
| Structure and sealing | Clamp loads; stress at bearings and mounts | Bolted-joint sums; stress tests; wall checks | #14, #52 |
| Intake, exhaust and fuel | Port areas and blends, injector size | Area schedule; pipe-wave model later | #58 |
| Each part | Does it pass the checklist? | Stress, wall, draft, fits | #32, #17 |
| Assembly | Does it go together and stay clear? | Motion sweep, build-order check, tolerance stacks | #59 |
| Integration | Does it fit, and do the budgets close? | Frame match; mass, heat and oil balances; failure modes | #60, #2, #24 |

## What a reviewer expects for each part and system

A specialist would look for these nine things. Where one is missing, the review records it as missing instead of filling it with prose.

1. **Function.** What it is for, traced to a requirement one level up.
2. **Interfaces.** What it receives and what it provides, as defined below.
3. **Loads and duty.** Which load cases, where each figure comes from, and how often it occurs.
4. **The choice made.** What was chosen, what else was considered, and why this one.
5. **Analysis.** The method, its inputs with their evidence status, the acceptance criterion and where that criterion comes from, the result and the margin.
6. **Failure modes.** How it can fail, the effect, what in the design is meant to prevent it, and which check would detect it.
7. **Making and inspection.** Process, material specification, the dimensions that matter and how they would be measured.
8. **Assembly and service.** How it goes in, in what order, with what tool, and how it comes out again.
9. **Precedent.** What the original engine and comparable engines do at this point, and whether this differs.

## Interfaces as contracts

The comparison with software contracts holds, with one difference: a mechanical interface cannot hide what is behind it. Heat, vibration, oil and wear debris cross a joint whether or not the drawing mentions them. Automotive practice deals with this by listing four kinds of exchange at every interface: physical contact, energy, material and information. It draws them on a boundary diagram and tabulates them in an interface matrix before failure modes are written.

For this engine an interface definition states:

- **Geometry:** the mating surfaces, their datums, fits and tolerances.
- **Loads:** forces and moments across the joint, for each load case.
- **Flows:** oil, coolant, air, fuel or exhaust gas, with flow, pressure and temperature.
- **Heat:** what passes across, and the temperature each side must tolerate.
- **Motion:** relative movement, speed and the lubrication it needs.
- **Signals:** sensor and actuator connections.
- **Owner:** which side's definition governs, so the dimension is defined once.

The external interface (three frame mounts, output shaft, shifter shaft, port faces, unions) is defined in [`reference/engine-reference-data.md`](reference/engine-reference-data.md). No interface between the engine's own sub-assemblies is defined yet. No part carries a tolerance. Both are gaps this review has to close before the assembly level can be done.

## Basis of justification

Every statement about the design should be a claim with an argument and evidence behind it:

- **Claim:** for example, "the rod and cap are estimated to carry the inertia load at 9,000 rpm" (calculated from assumed inputs; [`criteria.md`](../model/checks/results-1797979430-1568/criteria.md) holds the method, the inputs and the solver output).
- **Argument:** the method and the acceptance criterion.
- **Evidence:** the inputs and the recorded output.

Four things feed that chain, and they are different in kind.

1. **Requirements** say what must be achieved. They come from the owner and are cited to where he stated them ([`INTENT.md`](../INTENT.md)).
2. **Physical principles** bound what is possible. They are necessary and never sufficient: wear, fatigue scatter and lubrication are known mainly from experience.
3. **Standard methods and standards** supply an accepted way to calculate and an accepted criterion. They are not evidence about this engine. A criterion without a stated source is an assumption.
4. **Evidence** is ranked by how directly it bears on the part in question:

| Rank | Evidence | Status word used in this repository |
|---|---|---|
| 1 | Measurement on the part or engine itself | measured |
| 2 | Measurement or field record of the original engine or a comparable one | documented, with its source |
| 3 | Calculation calibrated against a measurement of rank 1 or 2 | calculated, naming the calibration |
| 4 | Calculation by a standard method with assumed inputs | calculated from assumed inputs |
| 5 | Rule of thumb or precedent remembered but not looked up | recalled |
| 6 | Judgement | assumed |

Nothing in the project is at rank 1, because nothing has been built. Most results so far are at rank 4. The review states the rank of each result and what measurement would raise it; the validation plan (issue #24) collects those.

## Balances that must close

Holtzapple and Reece's *Foundations of Engineering* treats each conservation law as an account: choose a system and a period, then input minus output, plus generation minus consumption, equals accumulation (the equation's form is recalled from the book, not checked against a copy). The method suits this review because an error shows up as an account that does not close.

| Quantity | System | Account | What it sizes or checks | Issue |
|---|---|---|---|---|
| Air and fuel mass | One cylinder; the engine | Air in plus fuel in equals exhaust out plus blow-by | Port areas, injector flow, breather | #57, #58 |
| Oil mass | Pressure circuit; crankcase | Pump delivery equals bearing, jet and cam flows plus relief flow; scavenge out at least equals feed in | Pump, relief valve, scavenge, tank | #13 |
| Coolant mass | Coolant circuit | Pump flow equals the sum of the branch flows | Pump and passages | #13 |
| Energy | The engine, over a cycle | Fuel energy equals brake work plus heat to coolant, heat to oil, exhaust energy, heat lost direct to the surroundings and unburnt fuel. Friction is not a separate term: it is work turned to heat inside the boundary, and leaves in the oil and coolant | Cooling and oil heat loads; the cylinder model's own closure test | #57, #13, #60 |
| Work | The crank train, over a cycle | Indicated work on the pistons equals brake work plus friction work | Friction estimate; mechanical efficiency | #57, #12 |
| Linear momentum | Pistons and rods; the engine on its mounts | Net force equals the rate of change of momentum of the moving parts | Balance, bearing loads, mount reactions | #12, #60 |
| Angular momentum | The crank and everything geared to it | Gas torque less load, friction and drive torques equals inertia times angular acceleration | Flywheel inertia, idle, the dyno pull, torque reaction at the mounts | #12, #19 |
| Charge | Electrical system | Generator current equals the loads plus battery charging | Generator against injection, ignition, fuel pump and lights | #60 |
| Entropy | The cycle | Not a design budget here. It limits efficiency and shows where the fuel's capacity to do work is lost | A check on the cylinder model | #57 |
| Money | | Outside this project: the finished product is a design study ([`INTENT.md`](../INTENT.md)) | | |

Two quantities are not conserved in the physical sense but are budgeted the same way: the engine's mass, where the parts must sum to the total (#60), and length, where a tolerance stack must sum to the gap it leaves (#59).

Every flow in an interface definition appears in two accounts, once as an output and once as an input. If the two disagree, one of the interface definitions is wrong.

Accounts say whether quantities balance. They do not say whether a part is strong enough or how fast it wears. Those need rate and material laws, a criterion and evidence, as in the section above.

## Methods and standards to apply

Recalled, not yet checked against the documents themselves. Each is to be confirmed before a result cites it.

| Subject | Method or standard |
|---|---|
| Bolted joints | VDI 2230 |
| Rolling bearing life | ISO 281 |
| Plain bearings | Mobility method for dynamically loaded journal bearings; ISO 7902 for steady load |
| Gears | ISO 6336 |
| Fits and geometric tolerances | ISO 286, ISO 1101 |
| Fatigue strength of machined parts | FKM guideline |
| Failure modes | AIAG and VDA FMEA handbook: boundary diagram, interface matrix, parameter diagram, then the failure-mode table |
| Cam and valve train | Norton, Cam Design and Manufacturing Handbook; Blair, Design and Simulation of Four-Stroke Engines |
| Engine layout and system order | Hoag and Dondlinger, Vehicular Engine Design |
| Conservation accounts | Holtzapple and Reece, Foundations of Engineering, section IV (Accounting for mass, charge, linear momentum, angular momentum, energy, entropy and money; chapter list documented, https://www.mheducation.com/highered/product/foundations-engineering-holtzapple-reece/1264161549.html, read 2026-12-23) |
| Gas exchange, combustion, heat transfer, friction | Heywood, Internal Combustion Engine Fundamentals |

## Who reviews

An engine programme would put a specialist on each of these: architecture and packaging; cranktrain and balance; valve train; tribology (bearings, piston and rings, cam and follower); lubrication; cooling and thermal; combustion and performance; structures and durability; sealing and joints; materials and manufacture.

Here each level is reviewed by a reviewer that did not do the work, as the safety review was (#23), and code by Codex on each pull request. That is weaker than a qualified engineer in the specialism, and each level's issue records which of the two took place.

## Where findings go

- A fault becomes an issue, or a comment on the level's issue.
- A figure goes in `model/README.md` with its status, and its printed output under `model/checks/results-<version>/`.
- A decision goes in [`decisions.md`](decisions.md).

There is no separate register file.

## The same sums on the original engine

Wherever the original's dimensions are documented, each calculation is also run on them. That shows whether Aprilia's own parts pass the criteria used here. It tests the criteria, and it bears on the project's question: whether the engine's shortcomings were intrinsic or came from particular choices.

## What this review does not establish

It checks that the design is consistent with its requirements and with accepted methods, on assumed inputs. It does not show that a built engine would run, last or be safe. Only tests on hardware do that, and none are in this project's scope.

## Sources for the practice described

- Boundary diagram, interface matrix and parameter diagram: PTC Windchill Risk and Reliability reference, https://support.ptc.com/help/wrr/r13.0.1.0/en/wrr/ReferenceGuide/fmea/boundary_diagrams.html and https://support.ptc.com/help/wrr/r13.0.0.0/en/wrr/ReferenceGuide/fmea/p_diagram_overview.html (read 2026-12-23).
- Interface exchanges of energy, material and information: Henshall and others, on failure mode avoidance in automotive systems engineering, https://designsociety.org/download-publication/36007/ (abstract read 2026-12-23).
