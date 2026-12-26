# Design basis: draft

What each engine is designed to do and the figures it is designed from, in engine-design order. Written for issue #8 on 2026-12-23, corrected on 2026-12-24 after the [independent review](https://github.com/rjbarbour/aprilia-450/issues/31#issuecomment-8014089418) (#146), and brought up to date on 2026-12-25 with the work that had closed by then. It covers the modified original engine and the custom engine and does not choose between them: that choice (#7) is the owner's.

Each figure carries its evidence status. "Calculated" here nearly always means calculated from assumed inputs, rank 4 in [`design-review-method.md`](design-review-method.md). Nothing has been built or tested, and a qualified engine designer must check the design before anything is made.

## 1. Main findings

1. **Neither engine is shown to reach the owner's service interval.** The target is about 6,500 km between oil changes. The modified engine starts at 25 hours, which is about 1,050 km, and the custom engine has no estimate of its own (section 2).
2. **Design for light load and many turns.** The reference ride needs 14 kW at 70 mph and under 2 kW on the lanes, yet the crank turns about 5.6 million times in 25 hours (calculated).
3. **Check strength on the load cases in section 3.** Full throttle at low speed sets the rod bearing load. The limiter sets the pull on the rods. The hardest pull in first gear sets the load on the gearbox output bearing. The highest torque that the pipe model allows, near 7,000 rpm, sets the load on the main bearings, their walls and the heads.
4. **The modified engine's gearbox bearings reach 500 hours in the calculation, on assumed riding.** The earlier figure of about 340 hours took the bearing beside the sprocket for a ball bearing. Aprilia fitted a roller bearing there (documented, reference data section 11). As fitted, the four bearings reach about 780 hours as a set at 48 N m, and about 1,380 with the roller bearing that D-30 adds at the clutch end of the input shaft (calculated, section 6). Harder riding than assumed would bring both figures below 500.
5. **The custom engine's oil and coolant passages are drawn, and some parts outside them are not** (#13 is closed). The oil pump's rotors and the piston oil jets are drawn as made parts (D-72), and the springs of the jets' valves are not calculated. The radiators and the thermostat are not chosen, so their hoses are not drawn (#297). The loss of pressure in the oil cooler's core is not known (sections 7 and 8).
6. **The custom engine's exhaust rocker now has a roller** (draft, D-41). The calculated contact stress is above the guide limit for a sliding follower and about two thirds of a documented limit for a rolling one. No catalogue roller fits, so its ring has to be made to order (D-49). The gentler inlet lobe and its spring, which meet the targets on paper (D-21), still need a cam grinder's and a spring maker's view.
7. **At the same road speed, both engines put no more heat into the coolant and oil than the original does.** This is a comparison on one model, not proof that the original's cooling is enough.
8. **The modified engine depends on the condition of its original parts.** Their shapes and alloys are not known. On assumed ones, the original rod carries less at 10,000 rpm on 12:1 than at the original's 11,500 on 13:1, but its big end still misses the target of 1.5, at 1.02 against 0.82 (calculated, [`crank_parts_fem.md`](../tools/modified/crank_parts_fem.md)). No 12:1 piston is shown to be strong enough, so D-57 proposes to keep sound original pistons for the first build.
9. **These material choices should be looked at again:** the piston alloy, and magnesium for covers that carry a joint or a bearing (section 13).
10. **An adventure tuning is proposed beside the sport one.** It would make an oil cooler necessary on both engines for hours at 70 mph, and would need planned renewal of the modified engine's pistons (section 15). The owner has not confirmed its figures.
11. **These parts of the custom engine are calculated to be below their strength target, or have almost nothing in hand.** The factors are calculated and the target of 1.5 is assumed. The section named in each line gives the sources:
   - The piston needs oil jets on both sides of its pin, which are now drawn (D-72). With them its lowest fatigue factor is 1.57, in the pin bores at 9,000 rpm, against 1.5, and the roots of the ring grooves are at 1.61 (calculated, D-73). Without the jets the grooves are at 1.33 at 9,000 rpm. The piston drawn before 26 December 2026 reached only 1.35 there.
   - The primary gears have about 1% in hand against pitting of the tooth faces over 500 hours. In bending they reach 1.60 (D-54, section 10).
   - The rod cap has a fatigue factor of 1.34 beside each bolt's head, with 32.3 kN in the bolt. With 24 kN in the bolt it has 1.50 (#317, section 4).
   - The alternator rotor's joint passes 1.12 times its highest torque by friction, and 1.48 times with retaining compound (D-52, section 4).
   - The left end wall of the gearbox, now thicker, has a fatigue factor of 1.51 in second gear at 47.5 N m, against 1.5 (D-63, section 9).
   - Two pockets in the side chests of the cases had square corners below the target. With the radii now drawn, the lowest factor is 1.56 on the left and 1.82 on the right. A solve of the whole case on the drawn shape still has to confirm the 1.56 (#14, [record](../model/checks/results-14/chest_pockets.txt)).
   - The top of the left main bearing's wall had a factor of 1.0 beside the oil tube. With the corner now filled, the lowest factor there is 1.53 (#14, [record](../model/checks/results-14/left_wall_ridge.txt)).
   - The lower rear mounts have a fatigue factor of 1.32 on the left and 1.40 on the right if a hard landing is repeated without limit (#14, section 9).
   - The right upper mount lug is not shown to carry its load on any frame stiffness tried (D-42, section 9).

**How far to trust each section.** The figures come from results that are merged on the main branch. The work on the valve gear (#11, #98), the crank and rods (#12, #258, #259, #299), the separate oils (#138), the gearbox output bearing (#116), the oil and coolant passages (#13), the heads (#249) and the cylinder studs (#252) has closed, and sections 4 to 10 include its results. These parts of the custom engine are still being worked on, so what is said about them is unsettled:

| Unsettled part | Issue | Where it matters |
|---|---|---|
| Relief valve, thermostat valve and the springs of the piston oil jets' valves | #296 | Section 7 |
| Rod bolts' force, or the shape of the rod cap's bolt pocket | #317 | Section 4 |
| Radiators, thermostat and their hoses | #297 | Section 8 |
| Cases: lower rear mounts, and a solve of the whole case with the firing loads on the drawn shape | #14 | Section 9 |
| Piston: it meets the fatigue target only with the cooling by the oil jets, which is calculated for a flat plate (D-72, D-73). The oil cooler's core must not take more than about 80 kPa from the jets | #250, #316 | Section 13 |
| Alternator: its winding's temperature, a series regulator, and tests of the rotor's joint and of the crank position sensor (D-52, D-74) | no issue yet | Sections 4 and 11 |

Sections 10 to 12 are short because their parts are bought or carried over.

**What can be run again.** `tools/checks.sh` rebuilds every result quoted from `tools/`, except those of [`tools/strength`](../tools/strength/README.md). That folder holds the stress scripts for the bearing walls, crank, rods, heads, rocker and upper mount lugs. They need the 3D Builds command and up to 11 GB of memory, so their results are saved by hand in `model/checks`. The scripts for the piston, studs, gears and rod bolts are in [`model/checks`](../model/checks). The oil film sum for the main bearings has no script in this repository. Its results are recorded in `model/checks` and on #13.

## 2. Requirements and duty cycle

The requirements are the owner's, in [`INTENT.md`](../INTENT.md), and their evidence is in [`requirements/matrix.md`](../requirements/matrix.md). They are not repeated here. The table adds the working figures that the design needs and the requirements do not give. Sections 2 to 13 describe the sport tuning; section 15 adds an adventure tuning.

| Item | Modified original | Custom engine | Status |
|---|---|---|---|
| Limiter | 10,000 rpm | 9,000 rpm | chosen, D-15; draft value from the safety review (#23) |
| Final drive | 15/44 | not decided; 15/44 used here | chosen, D-15; assumed |
| Compression ratio | 12:1 | 11.3:1 | chosen, D-15; measured in the model, D-27 |
| First oil interval | 25 h | 25 h, to compare like with like | chosen, D-15; assumed |
| Working life of cases, crank and rods | 500 h, about 21,000 km | the same | assumed here, see below |

**The custom engine's compression ratio fell from 11.78:1 to 11.32:1** when the valve seats were drawn (D-27). The pressures, loads, heat and powers in this document are worked out at 11.32:1, except where a paragraph says otherwise.

**Service interval.** The owner asks for intervals about halfway between the RXV's and a Honda CRF300L's ([`INTENT.md`](../INTENT.md)). Neither engine is shown to reach that.

| | Target | Modified original | Custom engine |
|---|---|---|---|
| Oil change | about 6,500 km (calculated as the literal halfway point, `tools/modified`) | 25 hours to start, about 1,050 km on the ride below (calculated). D-15 allows longer steps, to about 5,000 km on the road, only if oil analysis supports them, and says that 6,500 km is not supported with 2.1 litres | no estimate; the 25 hours above is assumed |
| Valve clearance check | about 17,300 km (calculated from the two makers' 9,000 and 25,600 km) | no estimate; Aprilia's chart gives 9,000 km on the road or 90 hours in sport (documented for the SXV, reference data section 8) | no estimate |

The first oil interval is therefore about a sixth of the target. What would close the gap is oil analysis from the owner's engine, more oil, and clean, cool oil (sections 7 and 8). `requirements/matrix.md` records the custom engine's lack of evidence as open.

**Working life.** 500 hours is a design figure, to give fatigue and bearing sums something to be judged against. Asked whether it is acceptable, the owner said on 2026-12-24 that these will not be high-mileage motorcycles. That is read here as accepting 500 hours for the sport tuning (inferred). The owner can change it. Section 15 proposes a longer life for an adventure tuning. Reports have original engines failing at 15 to 105 hours, and others reaching 312 and about 600 hours on major original parts (reported, [failure record](reference/failure-record.md)), so 500 hours is near the best reported. It does not apply to pistons and rings, which Aprilia renews at 9,000 km or 90 hours (documented, [reference data](reference/engine-reference-data.md), section 8).

### Reference ride

No ride by the owner has been logged, so the ride below is assumed. It averages 42 km/h. The sums and all inputs are in [`tools/duty`](../tools/duty/README.md). Figures are for the modified original; at the same gearing the custom engine is within 0.8 kW and 0.4 MPa of them.

| State | Share of time (assumed) | rpm | Crank power, kW | Peak cylinder pressure, MPa | Heat to coolant, kW | Heat to oil, kW |
|---|---|---|---|---|---|---|
| Dual carriageway, 70 mph | 22% | 6,994 | 13.7 | 4.3 | 9.6 | 4.3 |
| Overtaking, full throttle in fourth | 3% | 7,485 | 35.3 | 7.9 | 16.9 | 6.0 |
| Lane, firm and level, 25 km/h | 40% | 2,849 | 0.9 | 1.6 | 2.1 | 1.0 |
| Lane, soft climb, 17 km/h | 25% | 2,602 | 1.9 | 2.2 | 2.6 | 1.0 |
| Standing at idle | 10% | 1,900 | 0 | 1.2 | 1.1 | 0.5 |

All but the shares are calculated ([`results.md`](../tools/duty/results.md)). The full-throttle row uses the raised inlet pressure that matches the original's claimed power, so it is an upper figure.

### What follows from it

1. **Cruising is 22% of the time and 41% of the turns** (calculated). It sets the wear. Full throttle sets the stress. Full throttle at low speed sets the rod bearing load (section 6), although this ride never goes there.
2. **Final drive.** At 70 mph, 15/44 puts the modified original at 70% of its limiter and the custom engine at 78%. On the standard 15/48 the custom engine would run at 85% (calculated). So the custom engine has the stronger need for the taller drive.
3. **Reserve at 70 mph.** Fifth gear offers 21 to 34 kW against the 13.7 kW needed, enough for 1.1 to 2.8 m/s² (calculated). The low end leaves out all pipe tuning. No dyno curve is held to say where in the range the engine falls.
4. **Fatigue.** A part stressed once for each firing sees 10 million cycles in about 90 hours, and about 56 million in 500 hours (calculated). Parts must therefore be judged on long-life fatigue strength. Aluminium has no true endurance limit (recalled), so a strength quoted at 500 million cycles is the right kind to use.
5. **Fuel.** At 70 mph the model gives 4.6 l/100 km for the original on 15/48, 4.4 for the modified engine and 4.5 for the custom one on 15/44, and 4.7 for the custom one on 15/48 (calculated). The gain comes from the gearing. The differences are small against the model's uncertainty. [`tools/budgets`](../tools/budgets/results.md) gives 4.9 to 5.2 because it keeps the mixture 10% rich; this section assumes a chemically correct mixture at part load.

## 3. Gas pressures and power

Both options keep the original's bore and stroke, which are defined in [D-02](decisions.md). The engine size is therefore settled. This section gives the cylinder pressures and torque used to check the other parts.

| Set, full throttle, middle burn | Custom, 3,000 rpm | Custom, 9,000 rpm | Original at 13:1, 3,000 rpm | Original at 13:1, 11,500 rpm |
|---|---|---|---|---|
| Untuned: peak pressure, torque | 5.7 MPa, 32 N m | 5.8 MPa, 30 N m | 6.1 MPa, 31 N m | 6.1 MPa, 24 N m |
| Raised inlet: peak pressure, torque | 7.5 MPa, 46 N m | 7.3 MPa, 41 N m | 8.5 MPa, 48 N m | 7.6 MPa, 34 N m |

All calculated ([`tools/cylinder`](../tools/cylinder/results.md)). The untuned set has no pipe tuning. The raised set lifts the inlet pressure until the original makes a claimed 55 hp. Single strong cycles are taken as 1.2 times the average peak (assumed). At 12:1 the modified engine's peak falls from 8.5 to 8.0 MPa at 3,000 rpm (calculated, [`tools/modified`](../tools/modified/results.md)).

### Full-throttle curve

**Use a torque of no more than 42 N m at every speed.** The highest published torque for an RXV 450 that agrees with its published power is 42 N m at 8,500 rpm (documented as a claim, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)). The raised set exceeds that from 2,000 to 8,000 rpm. The curve below lowers the inlet pressure at each speed until the torque is 42 N m, or keeps the raised set where it gives less. Keep the raised set as the upper bound until a dyno curve or a pressure trace replaces both.

**Check against the pipe model (issue #172).** [`tools/airflow`](../tools/airflow/results.md) calculates the full-throttle torque with pressure waves in the pipes. The custom engine peaks at 43 N m at 6,000 rpm (10 to 90% range 37 to 48) and gives 35 N m at 2,000 rpm (30 to 38). The modified engine peaks at 43 N m between 6,000 and 7,000 rpm (36 to 49). So 42 N m is higher than the calculated range at 2,000 rpm, where the bearing load is greatest. Between about 5,000 and 8,000 rpm the engines could exceed it by up to about 7 N m. The 42 N m case is kept, and the upper end of that range is a second load case (#226).

| Custom engine, rpm | 2,000 | 3,000 | 5,000 | 7,000 | 9,000 |
|---|---|---|---|---|---|
| Torque, N m | 42 | 42 | 42 | 42 | 41 |
| Peak pressure, average cycle, MPa | 7.0 | 6.9 | 6.9 | 7.1 | 7.3 |
| Rod bearing, average cycle, MPa | 51 | 49 | 44 | 39 | 30 |
| Rod bearing, strongest cycles, MPa | 62 | 60 | 55 | 49 | 41 |
| Higher main bearing load, kN | 19.0 | 18.5 | 18.1 | 17.8 | 17.1 |

**Upper torque estimate (#226).** The table below uses the upper end of the calculated range at each speed. It is uncalibrated, and it is not the torque to expect. For the custom engine it is the higher of the engine as drawn and a trial with the valve pockets opened out.

| Custom engine, rpm | 2,000 | 3,000 | 5,000 | 6,000 | 7,000 | 9,000 |
|---|---|---|---|---|---|---|
| Torque, N m | 38 | 42 | 46 | 48 | 48 | 45 |
| Peak pressure, average cycle, MPa | 6.5 | 6.9 | 7.5 | 7.8 | 7.9 | 7.9 |
| Rod bearing, average cycle, MPa | 48 | 49 | 48 | 48 | 44 | 34 |
| Rod bearing, strongest cycles, MPa | 58 | 60 | 60 | 60 | 56 | 46 |
| Higher main bearing load, kN | 17.6 | 18.6 | 19.5 | 20.1 | 19.9 | 18.7 |

Use the case that loads each part more:

| Part | 42 N m case | Upper torque estimate | Case to use |
|---|---|---|---|
| Rod bearing, strongest cycles | 62 MPa custom, 67 modified, at 2,000 rpm | 60 MPa custom, 64 modified, from 3,000 to 6,000 rpm | 42 N m |
| Highest main bearing load, custom | 19.0 kN at 2,000 rpm | 20.1 kN at 6,000 rpm | Upper estimate, by about 6% |
| Highest peak pressure, average cycle | 7.3 MPa custom, 7.7 modified | 7.9 MPa custom, from 7,000 to 9,000 rpm; 8.3 modified, from 6,000 to 8,000 rpm | Upper estimate |
| Torque at the clutch | 107 N m | 122 N m custom, 125 modified | Upper estimate |
| Gearbox bearings as a set, reference ride | 3,154 hours custom, 1,936 modified with D-30 | 2,382 hours custom, 1,381 modified with D-30 | Upper estimate |
| Hardest pull in first gear, sport | 6.0 kN at the chain | the same, because the tyre slips at 35 N m | Either |

The crank meets the 1.5 target on the average cycle with either case: its lowest factor is 1.56 with the upper estimate and 1.70 at 42 N m, with the webs of D-66 (calculated, [record](../model/checks/results-1798161279-c80a/crank_fatigue.txt)). The bearing walls, now 8 mm thick with radii at their corners (D-44 and D-47), meet it with either case. On a fine mesh the lowest factor is 1.54 on the left and 1.58 on the right with the upper estimate, and 1.70 and 1.72 at 42 N m (calculated, [record](../model/checks/results-1798137135-009c/case_strength.txt)). The upper estimate is therefore the case to use for both. In the strongest cycles on the upper estimate, the crank's lowest factor is 1.29 at 7,000 rpm (calculated, the same record). The proposal under "Load cases" below asks for more than 1.0 there. Round the balance plugs, with their press fit of D-50, the lowest factor is 2.04 with the upper estimate, at 9,000 rpm (calculated, the same record).

Both sets are calculated ([`tools/loadcases`](../tools/loadcases/results.md), which also gives the modified engine).

### Load cases

Each part is judged by the case that loads it most. The targets are assumed unless marked.

| Case | Speed | Load | Parts judged | Target |
|---|---|---|---|---|
| A. Full throttle, average cycle | 2,000 rpm to the limiter | the two curves above | crank, rods, bearing walls, mounts | fatigue factor 1.5 |
| B. Full throttle, strongest cycles | 2,000 rpm to the limiter | 1.2 times the average pressure | rod shells; head studs and gasket | shell rating 10 to 15% above the load (documented, King); the joint stays closed |
| C. Limiter, no gas load | 9,000 custom, 10,000 modified | inertia only | rods, caps and rod bolts | fatigue factor 1.5 |
| D. Missed downshift, rare | 10% over the limiter | inertia only | rods, valves and springs | no yielding, and the valve stays clear of the piston |
| E. Hardest pull in first gear | tyre about to slip | chain pull of about 6.0 kN on 15/44 | gearbox output bearing, case, mounts | load below the static rating |
| F. Reference ride | section 2 | section 2 | gearbox bearings, wear, heat | 500 hours |

The crank is judged on case A. Strong cycles are rare, so 1.5 is not asked of the crank in case B, but its factor should stay above 1.0 there (proposal). It is calculated at 1.29 (section 4).

Cases A and B start at 2,000 rpm because full throttle below that is not expected (assumed). The crank and the bearing walls have been run on both curves from 2,000 to 9,000 rpm. The rods have been run on the upper torque estimate from 3,000 to 9,000 rpm, in the strongest cycles.

**Basis**

1. **Power against the owner's allowance.** `INTENT.md` accepts 5 to 10 hp less than the original. On the same set, the custom engine gives about 2 to 4 hp less than the original: 37 against 39 hp untuned, and 51 against 55 raised. The modified engine gives 37 against 39, and 55 against 55 (calculated, each at its limiter, `tools/cylinder` and `tools/modified`). Both are inside the allowance. The better published figure for the original is 51.3 hp (documented as a claim, #29).
2. **Mean piston speed** is 14.9 m/s at 9,000 rpm and 16.5 m/s at 10,000, against 19.0 at the original's 11,500 (calculated from D-02; `tools/modified`).

## 4. Configuration, crank and balance

Both engines keep the original's V angle ([README](../README.md)), with both rods on one crankpin. The firing intervals are 283° and 437° (documented, reference data section 4), so the engine turns 437° without a firing once in every two turns. The flywheel inertia has to carry the crank through that gap at low speed.

| Quantity | Custom engine | Modified original |
|---|---|---|
| Counterweight against the best value | 98%, with two tungsten alloy plugs in each web (D-35) | not known; the crank has not been measured |
| Shaking force at 9,000 rpm | 4.2 kN; it would be 3.8 kN with the best counterweight | not known |
| Lowest crank fatigue factor, average cycle; target 1.5 (assumed) | 1.56 on the upper torque estimate, at 7,000 rpm; 1.70 at 42 N m, at 2,000 rpm | not known |
| The same in the strongest cycles; proposed limit 1.0 | 1.29 on the upper torque estimate, at 7,000 rpm | not known |
| Lowest factor at the edges of the oil holes (D-66) | 3.17 on the upper torque estimate, at the hole in the crankpin | not applicable |
| Lowest factor round the balance plugs, with their press fit (D-50) | 2.04 on the upper torque estimate, at 9,000 rpm | not applicable |
| Lowest factor of the rod with its cap, strongest cycles; target 1.5 (assumed) | 2.03 on the upper torque estimate, at 9,000 rpm | inertia load cut to 76% of that at 11,500 rpm |
| The same at 9,900 rpm with no gas load | 2.27 | not worked out |
| Lowest factor of the cap where a bolt's head sits in it, average cycle; target 1.5 (assumed) | 1.34 on the upper torque estimate, at 9,000 rpm, with the 32.3 kN of D-60 in each bolt ([record](../model/checks/results-318/rod_joint.txt)). This is below the target, and #317 is open for it | not worked out |
| Rod bolts, fatigue factor (D-60) | 2.0 at 9,000 rpm, 1.6 at 9,900 rpm | not worked out |

All are calculated: balance in [`tools/cranktrain`](../tools/cranktrain/results.md); the crank on the average cycle, in the strongest cycles and [round the plugs](../model/checks/results-1798161279-c80a/crank_fatigue.txt), and [at the oil holes](../model/checks/results-1798161279-c80a/crank_oil_holes.txt); the [rod in the strongest cycles](../model/checks/results-1798156838-e9d7/rod_fatigue.txt) and, as drawn before D-60, [at 9,900 rpm](../model/checks/results-1798089238-b311/rod_fatigue.txt); the [rod bolts](../model/checks/results-1798156838-e9d7/rod_bolts.txt); and the modified engine in [`tools/modified`](../tools/modified/results.md). The strengths are assumed or recalled.

**Basis**

1. **The custom engine needs a firm rev limiter at 9,000 rpm.** A missed downshift that takes the engine 10% over (assumed, as in D-15) raises the inertia loads on the rods by 21% (calculated, load rising with the square of speed). The rod keeps a factor of 2.27 there, and the rod bolts keep 1.6 (table above). An earlier and simpler test, which allows a repeated pull of 0.33 of the yield strength (assumed), gives the rod 1.86 at 9,000 rpm and 1.36 at 10,500, which is below the target (calculated, [criteria](../model/checks/results-1798065286-629b/criteria.md)). The limiter stays at 9,000 rpm until a titanium supplier's fatigue figure is held (proposal).
2. **The crank is weakest at the grooves beside the crankpin.** The oil drilling passes close under one of them. On the crank before the plugs, a 5 mm drilling gave a factor of 1.42 and the 3 mm drilling now drawn gave 1.53, in the same load case (calculated, [drillings compared](../model/checks/results-1798071962-5505/crank_drilling.txt), D-20). These figures come from meshes that lost part of the drillings and of the grooves round the main journals, so they are about 0.2 too high. The crank then drawn gave 1.37 on the upper torque estimate once the mesh was corrected (#299). Wider webs and smaller grooves at the main journals now bring it to 1.56 (D-66, calculated).
3. **The custom crank has a twisting resonance inside its speed range, and it sets the strength that the rotor's joint needs.** The alternator rotor twists against the crank at about 1,035 Hz. Pulses of the gas pressure meet that frequency near 7,760, 8,280 and 8,880 rpm (calculated, [`twist.md`](../tools/cranktrain/twist.md)).
   - *Load.* At full throttle with the raised inlet, the torque between the rotor and the crank peaks at 161 to 246 N m, for damping of 4% to 1% (assumed). With a rigid shaft it would be at most 106 N m. In the strongest cycles at 42 N m it reaches 304 N m with 1% damping.
   - *Strength.* With 200 N m on its larger nut, the rotor's taper can pass 342 to 501 N m by friction (D-52). Retaining compound adds about 108 N m. The shaft itself has a fatigue factor of about 2.1 there, on assumed strength and stress figures.
   - *Rotor (D-52).* The rotor is drawn as a made part of 2,007 kg mm², because no maker publishes a rotor that fits this joint. Friction alone passes at least 1.12 times the 304 N m, and friction and compound together 1.48 times (calculated). A sample joint still has to be twisted before the figures are relied on.
   - *Modified engine.* It cannot be calculated until its crank is measured, so the same sum was run with the flywheel and shaft drawn in [`model/original`](../model/original/README.md) and the custom crank's webs. A 250 g flywheel weight raises the torque at the taper by 17% to 19%, and friction then holds 0.78 of it in the middle case (calculated, [`tools/modified`](../tools/modified/loads.md)). D-30 therefore proposes no weight for the first build.

   The figures for the custom engine are calculated in [`tools/cranktrain`](../tools/cranktrain/twist.md).
4. **A new piston changes the modified engine's balance.** D-15 allows a new piston to be up to 15% heavier than the original. That adds about 43 g to each cylinder. At 10,000 rpm the two cylinders together then add up to about 1.5 kN of unbalanced force (calculated, [`tools/loadcases`](../tools/loadcases/results.md), using the custom model's piston in place of the unweighed original). Ask the piston maker for the original's weight first. If the maker cannot match it, have the crank rebalanced.
5. **Low-speed running has no settled target yet.** The owner wants good behaviour at low speed and at idle. The custom engine's crank, rotor and gears hold 0.0053 kg m² (measured in the model, with the balance plugs). Within one cycle the speed swings by about 17% at a 1,900 rpm idle, 12% on a firm lane and 21% on a soft climb (calculated, [`tools/loadcases`](../tools/loadcases/results.md)). At full throttle, or with a tenth of the throttle open, at 2,000 and 3,000 rpm the swing is calculated as far above 30%, which means that the inertia is too small for the sum to hold (`tools/cranktrain`). These figures leave out the clutch basket, which always turns with the crank, so the real swing should be smaller.

**Proposal for the custom engine:** idle at 1,900 rpm, inside the original's 1,800 to 2,000 (documented, reference data section 2). Allow no less than the 0.0050 kg m² that the crank had before the plugs (D-35). Aim for a swing of 15% or less at idle and on the soft climb, which needs about 40% more inertia (calculated from the 21%, as swing falls in proportion to inertia). The clutch basket, once chosen, supplies part of that. Leave the rest out until riding shows that it is needed (D-35).

If more inertia is needed, it should not go on the rotor. The tools work out the case of half as much again. On the rotor, it would raise the torque at the joint at 2% damping from 189 to 376 N m, more than friction in the taper is sure to pass. On the crank webs, it would lower that torque to 160 N m (calculated, [`tools/cranktrain`](../tools/cranktrain/twist.md)). D-35 found no room in the crank chamber for a larger counterweight, so where to put it is not settled. The original's own inertia has not been measured, so whether the custom engine's equals it is not known.

## 5. Chamber, valves and cam drive

The custom engine's heads, cam lobes, springs and rockers are drawn, and their issues are closed (#249, #11, #98, #248). The chamber and the ports were measured before the last change to the heads (D-58), which does not mention a change to either.

| Item | Custom engine | Modified original |
|---|---|---|
| Compression ratio | 11.32:1 (11.18 to 11.46) as drawn (measured in the model, [chamber check](../model/checks/results-1798084603-bdfc/chamber.txt)) | 12:1 (chosen, D-15) |
| Valve lift | 7.5 mm inlet (chosen, [`tools/cam`](../tools/cam/results.md)); 6.7 mm exhaust (assumed, [`camshaft.part.txt`](../model/source/camshaft.part.txt)) | not known |
| Valve head diameter | `in_valve` and `ex_valve` in [`head.part.txt`](../model/source/head.part.txt) (as drawn) | not known |
| Valve timing | from the lobes as drawn, [`lobe-centres.md`](../tools/cylinder/lobe-centres.md) | reference data section 2 (documented) |
| Smallest port area | 940 mm² inlet, 689 mm² exhaust (measured in the model, [port check](../model/checks/results-1798126819-3b4d/port_area.txt)) | not known |
| Least gap, valve to piston | 2.17 mm inlet, 2.54 mm exhaust (calculated with rigid valve gear, [gap check](../model/checks/results-1798072148-e299/gaps_after.txt)); targets 2.0 and 2.5 mm (assumed) | to be checked with the new piston |
| Cam drive | 25 to 38 teeth, then 19 to 25 by chain (as drawn, [`model/source`](../model/source): `timing_gear`, `lay_gear`, `lay_shaft` and `cam_sprocket`) | 22 to 40 (documented, reference data section 4), then 20 to 22 by chain (inferred) |

**Springs, custom engine.** Each spring must hold the valve gear on the cam with 1.3 times the force needed at 9,000 rpm, and reach a fatigue factor of 1.2 (both assumed). Calculated in [`tools/valvetrain`](../tools/valvetrain/results.md):

| | Inlet | Exhaust |
|---|---|---|
| Force shut and at full lift, N | 65 and 459 | 125 and 470 |
| Force margin at 9,000 rpm | 1.31 | 1.30 |
| Fatigue factor | 1.22 | 1.22 |

**Basis**

1. **Inlet lobe: the gentler one from #98 is now drawn** (draft, D-21). It has about 1% less area under its lift curve (calculated, D-21), and its spring meets both targets. No spring tried met both with the lobe it replaced (D-21).
2. **Exhaust lobe: a 14 mm roller on the rocker replaces the sliding pad** (draft, D-41 and D-49). The 6 mm wide lobe reaches about 1,350 MPa with cylinder pressure included (calculated, [`tools/valvetrain`](../tools/valvetrain/results.md)). RBC Bearings gives 2,055 MPa as the limit for unlimited life of rolling contact at a hardness of HRC 58 (documented). Both the lobe and the roller must be at least that hard. The teaching source's limit of 600 to 750 MPa for a sliding follower would not be met even by a sliding pad on a 10 mm wide lobe, which would reach about 850 MPa from the springs alone (calculated, D-41). The roller's bearing is calculated to last about 1,090 hours over the reference ride, with a calculated rating of 2,970 N, and about 160 hours at 9,000 rpm and full throttle. The rocker's fatigue factor is about 1.7 with its pin free to turn and to bend, and 1.55 if the pin is taken as rigid (calculated, strength assumed, [record](../model/checks/results-1798138273-d8d2/rocker_stress.txt)). The roller's ring has to be made to order, and no maker has been asked (#233).
3. **At 10% over the limiter the spring margin falls to about 1.08** (calculated). The valves should still follow the cam. The remaining margin for spring vibration, which has not been calculated, is small.
4. **The lobe centres have been moved apart** (draft, D-21). The calculation gives 2 to 4% more torque at part throttle, and less leftover exhaust gas at small throttle openings ([`lobe-centres.md`](../tools/cylinder/lobe-centres.md)).
5. **The custom head's valve pockets hold back the air at full lift.** Opening them out is calculated to add about 3.2 N m at 9,000 rpm and to take away 1 to 2 N m below 5,000 rpm, because the compression ratio would fall to about 10.2:1 ([`tools/airflow`](../tools/airflow/README.md)). A higher piston crown could restore the ratio, and has not been studied. No change is proposed.
6. **Modified engine:** the original springs stay for a first build if they measure within limits (D-15). The inlet buckets are to be DLC-coated and the oil jets cleaned (draft, D-18).

## 6. Bearings

### Rod and main bearings

Both engines use plain shells on a 35 mm crankpin and 38 mm main journals (documented for the original, reference data section 10; as drawn for the custom engine).

| Quantity | Rod bearing | Main bearing | Source |
|---|---|---|---|
| Highest load, custom, full throttle, raised inlet, average cycle, 3,000 rpm | 31.8 kN, 54 MPa | 20.1 kN, 22 MPa | calculated, [`cranktrain`](../tools/cranktrain/results.md) |
| The same, strongest single cycles | 38.6 kN, 65 MPa | 24.2 kN, 27 MPa | calculated, same |
| Modified original, 12:1, average cycle, 3,000 rpm | 33.7 kN, 58 MPa over 16.5 mm | not worked out; about 23 kN, 25 MPa for the original at 5,000 rpm | calculated, [`modified`](../tools/modified/results.md) and `cranktrain` |
| Highest load on the 42 N m curve, strongest cycles, 2,000 rpm | 62 MPa custom, 67 MPa modified | average cycle, custom: 19.0 kN, 21 MPa | calculated, [`tools/loadcases`](../tools/loadcases/results.md) |
| Highest load on the upper torque estimate, custom, strongest cycles | 60 MPa, from 3,000 to 6,000 rpm | 24.5 kN, 27 MPa, at 6,000 and 7,000 rpm; average cycle 20.1 kN | calculated, same, and [strongest cycles](../model/checks/results-1798116223-cf5a/crank_rod_strongest.txt) |
| Least oil film, custom, 3,000 rpm, oil at 7 mPa·s (assumed for the main bearing; from a heat balance for the rod bearing) | 0.9 µm, and 0.7 µm in the strongest cycles ([`tools/rodfilm`](../tools/rodfilm/results.md)) | 1.7 to 1.8 µm with the half groove (D-20), at 31 µm of clearance on the radius, close to the 29 µm of the warm case. 1.0 µm with the full groove drawn before, at 25 µm | calculated, [film at each clearance](../model/checks/results-1798071962-5505/oil_film_warm.txt) and [#13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-8011854075) |
| Tilt of the housing across the bearing, custom | not worked out | 5.1 µm | calculated, D-20 |

Pressures are load over projected area. The shell's oil groove, feed hole and chamfers reduce that area and are not allowed for. The raised inlet stands for the original's claimed power; at 3,000 rpm the real inlet is unlikely to be helped that much (inferred), and without it the custom rod bearing sees 40 MPa. The film figures for the main bearing predate the crank change of D-16, which moves the loads by about 4% at 3,000 rpm (calculated, [#13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-8011854075)). They also assume no tilt and an oil viscosity of 7 mPa·s. At 4.5 mPa·s the least film at 31 µm falls to about 1.2 µm (calculated, same record). The main bearing's film has not been calculated on the two torque curves of section 3.

**Shell material.** One maker, King, [rates its materials](https://www.minimania.com/pdfile/Engine_Bearing_Materials.pdf) and asks for at least 10 to 15% in hand (documented; the table was partly garbled in the copy read, so confirm it with the maker). Converted from psi:

| Material, King's code | Rated load, MPa | In hand over the strongest cycles on the 42 N m curve (62 MPa custom, 67 MPa modified) |
|---|---|---|
| Aluminium-tin, AM | 40 | too weak |
| Aluminium-silicon, SI and HP | 55 | too weak |
| Tri-metal, CP | 60 | too weak |
| Tri-metal, stronger layers, SX | 66 | 6% custom, none modified: too little |
| Tri-metal, hardened overlay, XP | 70 | 12% custom: just within what the maker asks; 4% modified: too little |
| Tri-metal, lead-free overlay, GP | 120 | about 80 to 95%: enough for both |

Basis for either engine:

1. **Rod shells:** rated at 71 MPa or more in the custom engine and 77 MPa or more in the modified one. That leaves 15% over the strongest cycles on the 42 N m curve; 10% would need 68 and 73 MPa (calculated, [`tools/loadcases`](../tools/loadcases/results.md)). The upper torque estimate asks for less, 66 to 69 MPa and 70 to 73 MPa, because its torque is lower at 2,000 rpm. If the raised set stays as the load, the strongest cycles at 3,000 rpm reach 65 MPa and about 71 MPa, and 15% over them needs 75 and 82 MPa (calculated). The strength of Aprilia's own shells is not known. The Kawasaki shells that owners fit (reported, reference data) need their rating found before they are recommended.
2. **Main shells:** every material in the table carries the load. The film decides. The same source prefers aluminium-silicon to tri-metal shells with a thin overlay where the film is often 1.5 µm or less, and the custom engine's film was 1.0 µm with the full groove. The half groove of D-20 and the present clearance bring it to 1.7 to 1.8 µm, only just above that limit (calculated, table above).
3. **A lower limiter does not relieve the rod bearing, and limiting torque at low speed barely does.** Its worst load is full throttle at the lowest speed. On the 42 N m curve its average-cycle load is 51 MPa at 2,000 rpm and still 44 MPa at 5,000 (calculated, custom). On the upper torque estimate the load stays between 48 and 50 MPa from 2,000 to 6,000 rpm. The shell has to be strong enough. The reference ride never uses full throttle that low.
4. **Main bearing clearance.** The custom main bearings are drawn with 15 µm on the radius when cold, which is 30 µm on the diameter (D-29). That is inside the original's grading of 9 to 32 µm on the diameter (calculated from sizes reported by an owner, reference data section 10). The aluminium case grows more than the steel shells and crank, so the clearance opens to about 29 µm when the case is warm (calculated, [`tools/budgets`](../tools/budgets/results.md)). The first drawing had 25 µm cold, which would have opened to 46 µm and thinned the film to 1.1 to 1.2 µm (calculated, [film at each clearance](../model/checks/results-1798071962-5505/oil_film_warm.txt)). Whether the shaft still turns freely in frost has not been checked. The shells are pressed in with 0.070 mm of interference, so that they should stay held when the case is warm (D-29).
5. **Dirt.** Coolant in the oil is the commonest route to bearing failure in the owners' accounts (failure record, failure 1). No figure above allows for it.
6. **Rod bearing oil film.** It is thinner than wanted in both engines over most of the full-throttle curve (calculated, [`tools/rodfilm`](../tools/rodfilm/results.md), #196). The next part gives the figures and what follows from them.

### Rod bearing oil film

The film wanted is 1.5 µm, because King says that mixed lubrication, with some metal contact, occurs frequently at that thickness or less (documented, same source as the shell table above). The oil is taken to reach the bearing at 120 °C, the temperature proposed in section 7. Its viscosity comes from the data sheet of one 10W-60 oil (documented, in the tool's inputs). The bearing's own friction then warms the oil in the film to between 130 °C and 169 °C at full throttle (calculated).

| Least film, µm | Custom | Modified original |
|---|---|---|
| Full throttle, 2,000 rpm, average cycle | 0.6 | 0.6 |
| The same, strongest cycles | 0.5 | 0.5 |
| Full throttle, 5,000 rpm, average cycle | 1.5 | 1.2 |
| Full throttle, 8,000 rpm, the adventure limiter | 1.0 | 0.8 |
| Full throttle at the sport limiter | 0.9 | 0.7 |
| Steady 70 mph, both tunings | 1.4 | 1.1 |
| The same, with oil arriving at 140 °C | 1.1 | 0.9 |

All are calculated. The clearance on the radius when warm is 21 µm in the custom engine and 15 µm in the modified one, the middle of Aprilia's range. Both tunings give the same film at the same speed and torque. On six published cases the method gives films 5% to 16% thinner than the published calculation. The sum takes the bearing as rigid, round, parallel and always full of oil. Tilt and a poor oil supply would make the film thinner. Oil thickens under pressure, which would make the film thicker (recalled).

A second sum lets the custom rod's big end bend under the oil's pressure and the rod's own mass (issue #259). Its bore then closes by up to 37 µm across the joint at 9,000 rpm. The film gets thicker, because the bent bore follows the crankpin more closely and spreads the load. All of the figures below are calculated.

| Least film in the custom engine, µm | Rigid rod | Rod that bends |
|---|---|---|
| Full throttle, 2,000 rpm, strongest cycles | 0.5 | 0.9 |
| Full throttle, 5,000 rpm, strongest cycles | 1.3 | 1.6 |
| Full throttle, 9,000 rpm, average cycle | 0.9 | 1.4 |
| 9,000 rpm, no gas load | 1.2 | 1.5 |
| Steady 70 mph, adventure tuning | 1.4 | 1.9 |

The second sum leaves out the bolts, the shell and bending of the crankpin, and it was not compared with a published case of a bending rod. The points below therefore use the rigid figures, which are the lower ones.

1. **Compare the figures with the original's.** The same sum gives the unmodified original 0.6 µm at 2,000 rpm and 0.6 µm at 11,500 rpm in the average cycle (calculated). The custom engine's film is therefore about as thin as that of a bearing already in service, but neither engine reaches the 1.5 µm wanted.
2. **Hours at 70 mph need cool oil.** With a rigid rod, the custom engine reaches 1.5 µm there if the oil arrives at about 113 °C or less. With a rod that bends, it reaches 1.9 µm with oil at 120 °C (both calculated). The modified engine would need about 87 °C, which is lower than such an engine is likely to run (inferred). **Proposal:** size the custom engine's oil cooler to deliver oil at 115 °C or less at a steady 70 mph, and not the 120 °C of section 7.
3. **The two demands on the shell material conflict.** King prefers aluminium-silicon where the film is often 1.5 µm or less, but rates it at 55 MPa, below the load at low speed. **Proposal:** ask the maker for a shell of the strength in point 1 of the basis above that also tolerates frequent metal contact, and send these film figures with the enquiry.
4. **A tighter clearance does not solve it.** Between 10 and 30 µm warm, the custom engine's least film at 2,000 rpm changes only from 0.6 to 0.4 µm. A tighter bearing runs much hotter: at the limiter the oil in the film reaches 192 °C at 10 µm, against 150 °C at 20 µm (calculated). **Proposal:** keep the custom engine's clearance as drawn, 25 µm cold, until a shell maker has answered.
5. **The custom crankpin now has one oil hole, 40° ahead of the throw** (D-66). It had two, 61° either side of the throw. In the strongest cycles at 2,000 rpm the thinnest film passes beside the trailing one, and the film's pressure there reaches 91 MPa, so that hole lets oil out of the film. The one hole at 40° passes 24% to 73% of the oil that the film loses at its sides, and the two at 61° passed 18% to 37% (calculated). **Because the hole does not replace the whole loss, the real film is thinner than the table above says.** By how much has not been calculated.
6. **More torque in the middle of the range changes the film little.** On the upper torque estimate, the least film from 5,000 rpm upwards is up to 0.04 µm thinner in the average cycle and up to 0.11 µm thinner in the strongest cycles than at 42 N m (calculated, same tool). At 2,000 rpm it is about 0.05 µm thicker. The conclusions above stay the same.

### Gearbox bearings

Both engines carry over the gearbox. The custom engine's input shaft has a larger left bearing. The four bearings differ in kind and in their positions along the shafts, so each engine has its own column. The lives are for about 45 N m at full throttle.

| Bearing | Size | Modified engine, with D-30: kind, rating, basic life over the reference ride | Custom engine, as drawn |
|---|---|---|---|
| Input shaft, left | 17 x 40 x 12; custom engine 17 x 47 x 14 | ball, 9.95 kN, about 2,240 h | ball, 14.3 kN, about 6,220 h (decision D-71) |
| Input shaft, clutch side | 25 x 52 x 15 | roller, 32.5 kN, about 34,700 h; as Aprilia fitted it: ball, 14.8 kN, about 1,620 h | roller, 32.5 kN, about 34,520 h |
| Output shaft, sprocket side | 25 x 52 x 15 | roller, 32.5 kN, about 6,490 h | roller, 32.5 kN, about 8,400 h |
| Output shaft, right | 17 x 47 x 14 | ball, 14.3 kN, about 14,630 h | ball, 14.3 kN, about 11,200 h |

The lives are calculated by ISO 281 with a shock factor of 1.5 (assumed), in [`tools/duty`](../tools/duty/results.md) and, for the bearings as Aprilia fitted them, [`tools/modified`](../tools/modified/loads.md). Sizes are documented (reference data, section 11). Ratings are documented for standard SKF bearings of those sizes; that Aprilia's match is inferred. The modified engine's positions are those drawn in [`model/original`](../model/original/README.md), which are partly assumed, and the custom engine's are those drawn in its own model. In the modified engine the input shaft's left bearing has stood 56 mm from the centre plane since #282 (scaled, 53 to 60 mm), against 47.9 mm before. The distance between the shafts was measured on the engine scan, from the centre of the clutch cover to the output shaft (#17; section 10 says where the figure is held). That the clutch cover is centred on the input shaft is assumed. The custom model draws the shafts within about 1 mm of the scan's positions (#17). The sprocket's position comes from the same scan (reference data, section 6). Moving the bearings by 6 to 7.5 mm changed the lives at the custom engine's positions by a fifth to a half (calculated), so measured positions matter.

**Aprilia fitted a roller bearing beside the sprocket.** The parts catalogue calls it a ball bearing, but the service manual's photographs show its rollers (documented, reference data section 11). Earlier versions of this document took it for a ball bearing. An ordinary ball bearing of the same size (6205) there would bring the modified engine's set down to about 350 hours at 48 N m (calculated, [`gearbox.md`](../tools/modified/gearbox.md)). **Basis:** match Aprilia's part number or the marking on the ring when this bearing is renewed, and do not fit a ball bearing.

**Life of the four as a set.** This is the time at which the chance that at least one has failed reaches 10%. The modified engine's figures are from [`gearbox.md`](../tools/modified/gearbox.md), and all are calculated:

| Bearings | At 42 N m | At 45 N m | At 48 N m, the upper torque estimate |
|---|---|---|---|
| Modified engine, as Aprilia fitted them | 1,000 h | 880 h | 780 h |
| Modified engine, with D-30's roller bearing at the clutch end | 1,940 h | 1,630 h | 1,380 h |

The custom engine's set reaches about 3,150 hours at 42 N m and 2,380 on its upper torque estimate (calculated, [`tools/loadcases`](../tools/loadcases/results.md)). It has the same two roller bearings since decision D-61. That decision also put its gears in the original's order. With a ball bearing at the clutch end the set would reach about 980 hours on the upper estimate (calculated, [`gearbox.md`](../tools/modified/gearbox.md)).

**Ways to lengthen the modified engine's life.** Each was worked out in [`gearbox.md`](../tools/modified/gearbox.md):

| Way | Result at 48 N m | Conclusion |
|---|---|---|
| Roller bearing at the clutch end of the input shaft, D-30 | 780 to 1,380 h | **Chosen.** It also cures the low static rating at this place in the hardest pull, described below |
| Ball bearing with more balls at the clutch end (15.8 kN, documented, NSK) | 780 to 850 h | Too small a gain |
| Roller bearing at the input shaft's left end (20 kN, documented, SKF) | 780 to 1,160 h alone, or 1,380 to 3,790 h with D-30 | Not needed for 500 hours. What holds the shaft endways would have to be settled first |
| Torque limit in the lower gears | None on this ride, whose full throttle is all in fourth. If the full throttle is spread over first to fourth (assumed), 36 N m in first and second lifts the set from 530 to 690 h as fitted, and from 860 to 1,330 h with D-30 | Not needed with D-30. Keep it in reserve for hard riding in low gears |
| Other rear sprockets, 42 to 48 teeth | 760 to 820 h as fitted, 1,370 to 1,410 h with D-30 | Almost no effect |
| Renewing all four bearings at 250 h | The chance of a failure within 500 h falls from 6.3% to 5.8% as fitted | Almost no effect on fatigue. Renew at a rebuild, for wear and dirt |

**What this depends on.** Full throttle for 6% of the time instead of 3% brings the set to about 460 hours as fitted and 740 with D-30. A shock factor of 2 instead of 1.5 brings it to 330 and 570. Both inputs are assumed. A log of real rides would settle the first. The lives also assume clean oil. In a wet clutch gearbox that shares its oil with clutch debris they will be shorter (recalled). **Basis:** renew all four bearings at any rebuild, and change the gearbox oil on the engine oil's schedule, as Aprilia's charts do (documented, reference data section 8).

**The hardest pull in first gear.** With the tyre about to slip on the 15/44 final drive, the chain pulls about 6.0 kN. Only 35 N m at the crank is needed for that, so either engine can do it. The load on the output bearing beside the sprocket is then about 8.7 kN, or 13.1 kN with the shock factor (calculated, [`tools/duty`](../tools/duty/results.md)). On the standard 15/48 the chain pull is 5.5 kN, because the larger rear sprocket needs less pull for the same force at the tyre. These loads are the custom engine's, which has first gear at the clutch end, as the original has (decision D-61). A standard ball bearing of this size has a static rating of 7.8 kN (documented, SKF 6205), so it would be overloaded. The clutch-side input bearing carries 6.5 kN, or 9.8 kN with the shock factor, so a ball bearing would be overloaded there too. Both places have a roller bearing with a static rating of 27 kN (calculated, [`tools/duty`](../tools/duty/results.md)).

The pull assumes that the rear wheel carries all the weight.

**The modified engine in the same pull.** The original has first gear at the clutch end (documented, reference data section 4). The roller bearing beside the sprocket carries 7.9 kN, and its static rating is 2.27 times the load with the shock factor, against a target of 1.5. The clutch-side input bearing carries 6.3 kN. The ball bearing that Aprilia fitted there has 0.83 of the load as its static rating, against a target of 1. The roller bearing of D-30 has 2.87, against 1.5 (all calculated, [`loads.md`](../tools/modified/loads.md)). This is the second reason for D-30's bearing.

The engine scan limits where the sprocket can be, although the sprocket was not on the scanned engine. The output shaft has a collar, and the sprocket has to sit between that collar and the end of the shaft (measured, reference data section 6). A sprocket of the thickness drawn in the model (assumed) that seats against the collar has its middle 102.4 mm from the centre plane (calculated). At the end of the shaft its middle would be at 111.9 mm, and the bearing load would be 11.8 kN. The original bearing's position has not been measured, so the position drawn in the custom model is used. If the bearing were directly behind the oil seal, at 68.6 mm, it would carry 10.7 kN (calculated, [`tools/duty`](../tools/duty/results.md)).

The load is therefore above a ball bearing's static rating in all three of these cases. **Basis:** the custom engine has a cylindrical roller bearing here, as the original does. It is SKF NUP 205 ECP, which fits the same 25 x 52 x 15 space. Its static rating is 27 kN and its dynamic rating 32.5 kN (documented, [RS 2101450](https://uk.rs-online.com/web/p/roller-bearings/2101450)), so the static rating is 2.4 times the load, or 1.6 times with the shock factor (calculated, #116). For a ball bearing, moving it closer to the sprocket would not be enough. In the original the bearing is drawn 68.6 mm from the centre plane (calculated, reference data section 11), and it still has to be measured. An earlier version of the model had it at 52.5 mm. The conclusions for the modified engine hold at both positions (calculated).

The custom model draws the collar and seats the sprocket against it, so the sprocket's middle is at 102.4 mm. Its right output bearing is the original's size, 17 x 47 x 14 (#116).

## 7. Lubrication

**Part of the custom engine's oil circuit is unsettled.** The passages are drawn and open (checked in the model, #13). The pump's rotors and the piston oil jets are drawn too (D-72). The relief valve and the thermostat valve are not chosen. The list at the end of this section names what is open.

Both engines have a dry sump: a feed pump, a scavenge pump on the same shaft, and the oil tank in the frame. The oil is SAE 10W-60 (documented for the original, reference data section 2; taken for the custom engine).

| Item | Modified original | Custom engine |
|---|---|---|
| Oil volume at a change | 2.1 litres (chosen, D-15), against 1.25 (documented, reference data section 8) | at least the same (proposal) |
| Heat into the oil at 70 mph | 4.3 kW (calculated, [`tools/duty`](../tools/duty/results.md)) | 4.3 kW (calculated, same) |
| Oil flow needed to carry the heat for a 20 °C rise | not worked out | 8 l/min at 70 mph on 15/48, 12 l/min at 9,000 rpm (calculated, [`tools/budgets`](../tools/budgets/results.md)) |
| Oil that the bearings, heads and piston jets take | not worked out | 1.9 l/min at idle, 8.9 l/min at 9,000 rpm (calculated, same). Two jets of 1.25 mm for each piston take 4.1 of the 8.9 (D-72) |
| Feed pump | not known | 1.7 cm³ a turn, which gives 12.3 l/min at 9,000 rpm (calculated, same). The drawn rotors sweep 1.77 cm³ (calculated from their shapes, D-72) |
| Relief valve | not known | 6 bar (assumed, D-72, [`model/README.md`](../model/README.md)) |
| Scavenge against feed | 2.4 to 1 (calculated from the 19 mm and 8 mm rotor pairs in [`data/bom.md`](../data/bom.md); that the longer pair is the scavenge pump is inferred) | about 3.3 to 1, because the relief valve spills into the pump's inlet (D-64). The ratio comes from the scavenge sets sized in [`tools/budgets`](../tools/budgets/results.md) (calculated) |
| Oil filter | original | about 71 cm² of paper (calculated from the drawn size), which passes 0.14 l/min for each cm² at 9,000 rpm (calculated, [`tools/budgets`](../tools/budgets/results.md)). Usual car filters pass 0.06 to 0.1 (recalled, [`inputs.json`](../tools/budgets/inputs.json)). **Proposal:** keep this size and change it at every oil change (D-64) |

**Basis, custom engine.** These requirements are drawn:

1. **Feed the main bearings on the unloaded side, with the groove in that half only** (D-20). This doubles the least film at 3,000 rpm: at a clearance of 25 µm it rises from 1.0 to between 2.0 and 2.2 µm (calculated, [#13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-8011854075)). Section 6 gives the film at the present clearance. Housing tilt of 5.1 µm over the bearing is not in that figure, so the bearing should be recalculated with it.
2. **Keep the rod bearings fed all the way round.** With a half groove, a single drilling supplies the rod bearing for only half of each turn. The crank is therefore cross-drilled (D-20). The oil has to be pushed to the middle of the crank against its own spin, which takes 131 kPa at 9,000 rpm, and about 465 kPa is calculated to reach the main bearings there ([`tools/budgets`](../tools/budgets/results.md)).
3. **Keep the crank chamber closed to the gearbox, with a one-way valve on its breather** (D-20). The vent drawn before choked, wasted 60 to 110 W and pushed engine oil into the gearbox (calculated, #13). The side chests have their own pair of scavenge rotors, so that no drain lets air back into the crank chamber (D-24). The breather gas leaves through an oil separator in the hollow between the cylinders, and each side chest has a vent to that hollow (D-59).
4. **Keep the engine and gearbox oils apart** with seals on the input and selector shafts, and give each space its own breather (D-22). The clutch runs in the engine oil.
5. **Feed both cylinder heads through drillings, each with a 1.1 mm jet** (D-24). The two heads take 1.3 to 2.1 l/min (calculated, [`tools/budgets`](../tools/budgets/results.md)).
6. **Let oil past a blocked filter.** A valve in the filter element opens at 100 kPa (proposed, not tested, D-36). It stands in for a bought valve that has not been chosen.
7. **Cool the oil with air** (D-37). The owner requires an oil cooler. The core drawn is calculated to pass about 49 W/K with air at 5 m/s (assumed), against the 45 W/K of section 15.

These points are **unsettled**:

1. **The oil pump's rotors are made parts, not bought ones.** They are drawn with their ports and plates (D-72). No published rotor set fits the case. The springs of the jets' valves are calculated but not drawn.
2. **The relief valve is not chosen.** It now spills into the pump's inlet (D-64). With oil near 0 °C at high speed, the pressure at the pump would rise by up to 165 kPa above the valve's setting (calculated, [`tools/budgets`](../tools/budgets/results.md)).
3. **The loss of pressure in the cooler's core is not known.** The way round it is calculated to lose 66 kPa at 9,000 rpm, without the core, against a first allowance of 50 kPa (assumed). The relief valve is set to 600 kPa to make up for it (D-72). The piston jets need the core to take less than about 80 kPa (calculated). Wider unions and elbows would still help. No bought thermostat valve of the size drawn has been found ([`model/README.md`](../model/README.md#oil-cooler-issue-156)).
4. **The oil galleries cross the case joint with only sealant between them.** A leak there would starve the bearings (inferred). The seal belongs with the joint's tightening on #14.
5. **The crankpin has one oil hole, 40° ahead of the throw** (D-66, section 6).
6. **The design oil temperature is still a proposal:** 120 °C in the tank at a steady 70 mph (assumed), or 115 °C where the oil reaches the rod bearings (section 6). The rod bearing's film is calculated with the viscosity of a 10W-60 oil at the temperature in the bearing. The main bearing's film still uses an assumed 7 mPa·s.

**Basis, modified engine.** Keep Aprilia's circuit. Renew the pump shaft seals if the rebuild did not, clean the head jets (draft, D-18), and fit the larger oil volume. Start from 25 hours between changes, with an oil sample at about 12 (D-15).

## 8. Cooling

**Part of the custom engine's coolant circuit is unsettled** (#297). The water pump, the barrel jackets (D-32), the head jackets with a drilling that lets their air out (D-58), and the hoses from the pump to the barrels (D-69) are drawn. The radiators and the thermostat are not chosen, and the hoses to them are not drawn. With the motorcycle leaning 12° on its side stand, about 7 cm³ of air stays in the front head, so the coolant has to be filled with the motorcycle upright (calculated, [#13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-8056089903)). The circuit's resistance is calculated for the drawn parts and assumed for the radiators, the thermostat and their hoses.

### Heat to be carried

The split between coolant, oil and exhaust is assumed (#13). On that issue its range moves the full-power coolant heat by about -17% to +21% (calculated, [`tools/budgets`](../tools/budgets/results.md)).

| Case | Modified original | Custom engine | Original, 15/48 |
|---|---|---|---|
| 70 mph, heat to coolant | 9.6 kW | 9.5 kW | 10.1 kW |
| 70 mph, heat to oil | 4.3 kW | 4.3 kW | 4.8 kW |
| Soft climb at 17 km/h, heat to coolant | 2.6 kW | 2.5 kW | 2.7 kW |
| Limiter at full throttle, heat to coolant | 21.1 kW | 19.2 kW | 23.5 kW |
| Limiter at full throttle, heat to oil | 8.6 kW | 7.4 kW | 10.5 kW |

All are calculated in [`tools/duty`](../tools/duty/results.md). The whole-engine budgets in `tools/budgets` give 9.8 to 9.9 kW to coolant at 70 mph on 15/44, from the same model with a round 14 kW of power and a richer mixture.

**Reading.** Each engine puts less heat into coolant and oil than the original in every case. The original's radiators and tank should therefore serve either engine at least as well as they serve the original, provided the air reaches them as before (inferred). Whether they serve the original well is not known: neither their size nor any temperature has been measured.

### Basis

| Item | Figure | Status |
|---|---|---|
| Steady cooling point | 12 kW to coolant at 70 mph in 35 °C air with coolant at 100 °C: 185 W/K from the radiators | calculated from the 9.6 kW above with 25% in hand (chosen) |
| Low-speed point | 3 kW at 17 km/h with the fan, same temperatures: 46 W/K | calculated from the 2.6 kW above, rounded up |
| Water pump | 41 l/min at 10,000 rpm; 38 l/min at 9,000 rpm | calculated for a rise of 8 °C (assumed). Flow is taken as proportional to speed, so at 5,000 rpm and full throttle the custom engine's coolant would rise about 10 °C, and at 3,000 rpm about 12 °C (calculated from the heat on #13) |
| Pressure from the custom engine's water pump | 74 to 117 kPa at 9,000 rpm, against about 68 kPa (48 to 97) for the circuit | calculated for the 28 mm impeller of D-36 at an assumed efficiency of 35% to 55%, and for the circuit with 10 kPa assumed for the radiators and 10 kPa for the thermostat. The two ranges overlap, so the flow is not certain, [`tools/budgets`](../tools/budgets/results.md) |
| Coolant | 50% antifreeze, 1.1 litres | mixture documented, service manual; volume documented, SXV handbook 2008, and taken for the RXV (inferred) |
| Boiling margin | 7 °C above the 100 °C limit before cap pressure is counted | documented boiling point of 107 °C for a 50% mixture by volume ([source](https://engineeringtoolbox.com/ethylene-glycol-d_146.html)) |

1. **Full power is treated as a burst.** If the radiators shed only half of the overtaking heat, the coolant warms by about 32 °C a minute (calculated, with 12 kg of metal warming alongside, assumed). An overtake of ten seconds is covered. Minutes at the limiter are not, and would need 295 to 324 W/K.
2. **The lanes may run the engine too cold.** The lane state gives the coolant only 2.1 kW. Radiators that pass the steady point, taken at half their conductance at lane speed (assumed), would shed that with the coolant about 23 °C above the air (calculated). Cold running lets fuel and water collect in the oil (recalled), which works against a longer oil interval. A search of the service manual's text and the SXV handbook found no thermostat (documented as absent from the text; drawings not checked). **Proposal:** fit a thermostat to the custom engine, and look for one on the owner's.
3. **Oil heat.** At 70 mph 4.3 kW has to leave through the tank and cases. The owner requires an oil cooler (2026-12-24); an air cooler is drawn, calculated to pass about 49 W/K with air at 5 m/s, a speed that is assumed (issue #156, decision D-37). [`tools/budgets`](../tools/budgets/results.md) estimates that the cases, covers and tank shed only 0.7 to 2.1 kW (calculated from assumed air cooling), which would leave half of the heat or more for the coolant or a cooler. The original faces the same sum with slightly more heat, so either it runs hot or the assumed split is too high (inferred). With some heat passing to the coolant, the modified engine's oil would settle at about 162 °C at 70 mph, with a range of 118 to 331 °C (calculated, [`tools/modified`](../tools/modified/loads.md)). **Proposal for the modified engine:** fit an oil cooler of about 45 W/K with a thermostat (D-30), unless a reading on an original engine shows that it stays at 120 °C or less.
4. **Keep coolant away from the case joint.** This is the original's commonest reported failure. The custom engine has no coolant passage in its cases (checked in the model, failure record), and that is to be kept. The modified engine keeps the original joint. The owner regards sealing it as a solved problem (recalled by the owner, D-18).

## 9. Cases, barrels and heads as structures

The firing forces act out to the ring where the gasket seals. They are given for the 77 mm opening in the gasket as drawn, which is the smallest that ring can be. The gasket maker's sealing diameter should replace it.

| Load | Figure | Status |
|---|---|---|
| Firing force on a head, 42 N m curve, 3,000 rpm: average, strongest cycles | 32 kN, 38 kN | calculated, [`tools/loadcases`](../tools/loadcases/results.md) |
| The same with the raised set | 35 kN, 42 kN | calculated, same |
| On the upper torque estimate, 8,000 rpm | 37 kN, 44 kN | calculated, same |
| Main bearing load | section 6 | calculated |
| Chain pull on the output bearing, case and mounts | about 6.0 kN in first gear on 15/44, limited by tyre grip | calculated, `tools/budgets` |

| Check, custom engine | Result | Target |
|---|---|---|
| Bearing wall fatigue factor, upper torque estimate, 2,000 to 9,000 rpm in steps of 1,000 | 1.54 or more left, 1.58 or more right | 1.5 (assumed) |
| The same on the 42 N m curve | 1.70 or more left, 1.72 or more right | 1.5 |
| Bearing tilt over 24 mm | 5.1 µm | none set |
| Top of the barrel's bore wall, fatigue factor, average cycle | 2.62; the wall moves out by 16 µm on the radius | 1.5 (assumed) |
| Cylinder stud thread in the case, M12 with 27.75 mm engaged, factor on yield | 1.66 at full throttle; 1.32 in the worst case, or 1.19 if heat takes 10% of the case's yield (calculated, D-53, [record](../model/checks/results-1798171408-44dd/stud_clamp.txt)) | 1.5, and 1.2 in the worst case (assumed) |
| Left end wall of the gearbox, lowest fatigue factor at 47.5 N m | 1.51 in second gear, 1.64 in first, and 1.74 beside the sprocket guard's upper boss when the engine fires as well (calculated, D-63, [record](../model/checks/results-207/end_wall.txt)) | 1.5 (assumed) |
| Cylinder head, lowest fatigue factor with the studs' hot pull | 1.65 at full throttle, 2.01 with all metal at 100 °C (calculated, D-58, [record](../model/checks/results-1798171408-44dd/head_strength.txt)) | 1.5 (assumed) |
| Least metal between a port and the coolant, and between the inlet port and the cam box | 4.09 mm and 3.37 mm, measured before the change of D-58 | 4 mm is a sand casting's usual least wall, and 2 mm can be reached (documented, [aluminium-guide.com](https://aluminium-guide.com/aluminum-sand-casting/)) |

The bearing wall factors are calculated for the walls of D-44 with the radii of D-47, on a fine mesh, with the bearing shells pressed in and the case both cold and 100 K warmer ([record](../model/checks/results-1798137135-009c/case_strength.txt)). The tilt is calculated for the thinner walls of D-20 and has not been calculated again ([tilt](../model/checks/results-1798071962-5505/bearing_tilt.txt)). The barrel is calculated by hand ([record](../model/checks/results-1798089238-b311/hand_stress.txt)). The metal beside the ports is measured in the model ([record](../model/checks/results-1798126819-3b4d/portwalls.txt)). Every casting strength is assumed or recalled, except the head's, which comes from published tests (D-48).

**Basis**

1. **The bearing walls meet the target only just.** The walls were made 8 mm thick (D-44), and radii and solid metal then took away three weak corners (D-47). The lowest factor is now 1.54 at every speed from 2,000 rpm, on both torque curves (calculated). A foundry's fatigue figure (section 13) is still needed, because the strength is assumed. The case halves have since become lighter (D-63) and have new studs (D-53). Firing gives 1.5 or more on an earlier shape of the lighter halves (calculated, D-63), and a new solve of the whole case still has to confirm it (#14).
2. **The stud clamp is now calculated, and the barrel height still needs a tolerance.** Each stud is tightened to 21 kN and pulls with about 29.3 kN at full throttle, because the aluminium grows more than the steel (calculated, decision D-53). The highest strongest-cycle force, 44 kN, then leaves at least 48 N/mm at the edge of the bore when cold, against a need of 30 N/mm. The gasket is assumed to put half of the clamp there, and its maker has to confirm that. A wrong barrel height is the reported cause of the original's gasket failures (failure record, failure 2).
3. **On a hard landing, the lower rear mounts are below the target.** A place reaches a fatigue factor of 1.5 when the rear wheel force in this list is repeated without limit. With the groove now drawn along the roof of the recess for the frame's lug, the forces are 5.7 kN at the left lower rear mount and 6.1 kN at the right one (calculated on two mesh sizes, [record](../model/checks/results-14/rear_mounts.txt)). They were 4.9 and 5.6 kN. They are 5.4 kN at the left upper lug and 7.1 kN at the right one (calculated, D-55). At 6.5 kN the left lower mount has a factor of 1.32 and the right one 1.40. The left one would yield in a single landing at about 13.8 kN (calculated, same record). The stress there is compression, and the sum gives no credit for that. The sum gives the case the whole load of the swingarm's shaft, although the frame's side plates hold the same shaft and should carry part of it. No measured landing load was found. A force of 6.5 kN, three times the weight of a 220 kg motorcycle and rider, is a working figure for a hard landing (assumed). The chain pull was solved separately and has not been added. Under that alone, the lower rear mount and the swingarm pivot wall meet the target, and also under the shaking force ([issue #14](https://github.com/rjbarbour/aprilia-450/issues/14#issuecomment-8016376765), calculated). Each upper mount lug carries 1.3 kN or more fore and aft at that target ([calculated](../model/checks/results-1798103462-e7ac/lug_load.txt)), against a rough need of 0.65 to 1.3 kN that rests on an assumed frame stiffness (decisions D-23 and D-42). That estimate leaves out resonance, and the next part gives higher forces.
4. **Mass** is 40.3 kg as drawn (measured in model version 1798175547-90c2, with assumed densities), with an oil cooler, and about 41.0 kg, from 40.7 to 41.5, with the parts not yet drawn (assumed); both are in [`tools/budgets`](../tools/budgets/results.md). The original is claimed at 32.4 kg (documented, for the SXV 4.5 in a launch report cited in reference data section 14; what that includes is unknown). On the same list of parts, without the cooler, the custom engine is 6.3 kg (5.5 to 7.3) heavier (calculated in the same file). The working target is 39 kg for the complete, dry engine with its oil cooler (decision D-43). Claude chose that figure and the owner has not confirmed it. The changes proposed in the same file would bring it to about 40.3 kg, so they do not reach the target.
5. **The case joint has a stated tightening, and its sealing is not worked out** (#14). The M6 screws are tightened to 9 N m and the M7 screws to 15 N m (calculated, decision D-55). Ring dowels are meant to carry the sliding force where friction is too low. No draft is drawn, because the halves are to be cast with printed sand cores, and no foundry has been asked.
6. **Cylinder heads.** The heads reach their strength target by calculation, with the shape of D-58 and the studs of D-53. The heads, barrels and case grow more than the steel studs as they warm, so each stud pulls with 29.3 kN at 9,000 rpm and full throttle and 27.5 kN with all metal at 100 °C, from 21 kN cold. The lowest fatigue factor is then 1.65 at full throttle and 2.01 at 100 °C, and 1.62 at full throttle if the studs are tightened 15% more (calculated, [record](../model/checks/results-1798171408-44dd/head_strength.txt)). Two meshes agree, and a separate check with its own mesh gave 1.56 before the weakest corner had a larger radius. The heads of D-51 had 1.28, because the studs of that version pulled with about 34.7 kN when hot. The figures rest on the strengths from published bending tests of the alloy in D-48. With the strengths from tension tests the lowest factor is 1.41. They also rest on a calculated share of the clamp at the bore's edge, 58% at full throttle, for an assumed gasket; if all of it lay there, the factor would be 1.39. The metal between the exhaust valves is calculated to reach 260 °C and to yield each time the engine warms fully, so the drawing has to limit pores there (D-48). The coolant flow through the changed space has not been simulated. About 150 cm² of the walls is thinner than 3.5 mm, and no foundry has said whether it can cast them.
7. **Modified engine:** its castings are used within the original's own limits. Its lower rev limit cuts inertia loads, and 12:1 cuts the peak pressure by about 6% at 3,000 rpm (calculated). A casting that is already cracked or corroded may still fail, so the castings have to be inspected before they are reused.

### Vibration of the custom engine on its mounts

The scripts in [`tools/resonance`](../tools/resonance/results.md) work out how the cases, barrels, heads and covers vibrate, with the frame as a spring at each of the six mount lugs (#184). All frequencies, forces and stresses here are calculated, at full throttle with the raised inlet and with damping of 2% (assumed). They were worked out again on model version 1798177608-8e28, after the case halves and heads were lightened (#207). The crank's own twisting is in section 4.

| Spring at each lug (assumed range) | Lowest frequency | Engine speed at which the shaking force meets it | Largest repeated force on one upper lug, to 9,000 rpm |
|---|---|---|---|
| 10 kN/mm | 94 Hz | 5,640 rpm; the next frequency at 8,540 rpm | 27 kN |
| 20 kN/mm | 126 Hz | 7,530 rpm | 7.8 kN |
| 30 kN/mm | 147 Hz | 8,830 rpm, just below the limiter | 6.8 kN |
| 50 kN/mm | 177 Hz | above the limiter | 7.4 kN |
| 100 kN/mm | 217 Hz | above the limiter | 4.1 kN |
| 300 kN/mm | 271 Hz | above the limiter | 2.8 kN |

1. **The frame has to hold the engine stiffly.** Below about 32 kN/mm at each lug, the shaking force meets a natural frequency of the engine on its mounts inside the speed range. The figure of 27 kN shows a resonance and is not a load to design for, because it depends on the assumed damping. Nobody has measured the frame's stiffness. **Proposal:** aim for a lowest frequency of at least 180 Hz, a fifth above the 150 Hz of the shaking force at 9,000 rpm (assumed margin). That needs about 55 kN/mm at each lug. If a frame of 50 kN/mm is only a fifth as stiff sideways, the lowest frequency falls to 127 Hz, which the shaking force meets near 7,600 rpm. The shaking force acts mostly fore and aft and up and down. The lug forces for that case have not been calculated. Measure the frequency on the owner's motorcycle with a tap test when measurements resume.
2. **The right upper mount lug is not shown to be strong enough on any frame in the range, and the left one only on a stiff frame.** The crank's balance plugs (D-35) lower the force. With 200 to 300 kN/mm at each lug, an upper lug now sees 2.7 to 2.8 kN, most of it up and down. It was 2.4 to 2.5 kN before the engine's parts were changed, and 3.8 to 4.0 kN before the plugs. At the 1.5 target the left lug carries 2.7 to 3.1 kN up and down and the right lug 1.8 to 2.4 kN ([calculated](../model/checks/results-1798103462-e7ac/lug_load.txt)). The range comes from three mesh sizes, and the finest gives the lowest figure. The left lug therefore just meets the target on a frame of that stiffness, and the right lug is not shown to. A limiter of 8,000 rpm lowers the force to between 2.6 and 3.7 kN for springs of 50 kN/mm and more. **Proposal:** settle the frame's stiffness first. The right lug has no room for more metal on its weak side, because it already stands 1.4 mm from the front barrel. More strength there needs a different mount, which is the owner's decision.
3. **On the stiffest frame, vibration adds little stress to the castings.** With 300 kN/mm at each lug it raises the largest repeated stress in the left case half by up to 5 MPa, from 63 to 68 MPa, and in the right half, the barrels and the heads by about 1 MPa or less. With 100 kN/mm it raises the left half by 8 MPa at 8,750 rpm, from 63 to 71. The larger rise that the earlier shape showed at the front barrel's foot has gone. These stresses come from a coarse mesh and are only meant to show what vibration adds. The strength of the case is worked out on finer meshes, without vibration (#14), so a rise of 5 to 8 MPa has to be added there once the frame's stiffness is known.
4. **The stator's weight sets the alternator cover's lowest frequency.** On the engine it is about 425 Hz, or about 395 Hz if the joints hold only near their screws. Gas pulses meet it at several speeds, for example at three times crank speed near 8,500 rpm. Thinning the cover's plate (#167) hardly changes it: the cover alone gives 576 Hz with either plate. These figures are for a stator of 0.80 kg. The one chosen since, in D-74, is 0.29 kg lighter, so the frequency should be higher; it has not been calculated again. The repeated stress in either side cover stays at or below 12 MPa even with 1% damping, so the frequency can stay in the speed range as far as the cover's strength is concerned (judgement). **Alternative:** an end wall of 6 mm in place of 4 mm raises the cover alone from 576 to 826 Hz and adds 45 g.

The engine's parts are joined all over their joint faces in this sum, and bolts that slip would add damping. The oil cooler is left out, because it stands on rubber mounts. The frame's own mass, the chain pull and shocks from the road are left out.

## 10. Gearbox, clutch and primary drive

The gearbox is carried over on both engines (D-06), so only its interface is set here.

| Item | Figure | Status |
|---|---|---|
| Primary drive | 22 to 56 teeth | documented, reference data section 3 |
| Primary gears, custom engine | Case-hardened steel of ISO 6336-5 grade MQ, 12 mm face. Lowest factor 1.60 in bending (target 1.5) and 1.01 against pitting over 500 hours (target 1.0), on the upper torque estimate | strength documented, D-54; factors calculated, `tools/strength` |
| Distance between the gearbox shafts | from `mainshaft` in [`tools/duty/inputs.json`](../tools/duty/inputs.json) to the output shaft in reference data section 6 | measured on the engine scan, #17; the custom model agrees within about 1 mm |
| Output shaft position | unchanged | an interface point, D-04 and reference data section 6 |
| Torque at the clutch | 107 N m at 42 N m of engine torque; 125 N m at 49, the upper torque estimate for the modified engine | calculated from the torques in section 3 and the primary drive |
| Clutch capacity to ask a supplier for | 180 N m or more | proposal. This is about 1.5 times the 122 N m that the custom engine reaches on the upper torque estimate, and 1.44 times the modified engine's 125 N m (calculated). The factor of 1.5 is assumed. The custom engine's clutch springs are sized for 180 N m (D-40), so the figure is kept. In a low-friction oil they are calculated to hold 191 N m with new plates and 174 with worn ones ([`model/README.md`](../model/README.md#clutch-release-and-springs-issue-183)) |
| Gearbox oil | 75W-90, kept apart from the engine oil | documented, reference data section 2 |

A Rekluse automatic clutch stays possible and none is adopted (D-15). Inspect third and fifth gears first in any used gearbox: one owner reports wear there (failure record, failure 12). Bearing life is in section 6.

## 11. Starting, charging and engine management

| Item | Modified original | Custom engine | Status |
|---|---|---|---|
| Starter | original, 480 W | 480 W through gears of 34 to 1; the Yamaha WR450F's motor is the first choice and does not fit yet (D-75) | original documented, reference data section 2; custom a proposal, with the motor's power documented |
| Decompressor | original, kept free | a pin in each exhaust lobe, meant to let go at about 1,540 rpm (D-22) | failure record, failure 8; calculated |
| Crank position sensor | original | Bosch Motorsport IS-C inductive sensor in the alternator cover, reading eleven teeth and one gap on the rotor (D-52) | drawn, not tried; [`build.txt`](../model/checks/results-1798158310-d662/build.txt) |
| Generator | 350 W | 372 W (254 to 538) at idle, and more than the highest load at 9,000 rpm | original documented, reference data section 2; custom calculated for the stator and magnets of D-74, [`tools/alternator`](../tools/alternator/results.md) |
| Electrical load at speed | not worked out | 259 W (178 to 360) | calculated from assumed loads, `tools/budgets` |
| Electrical load at idle, against what the generator gives there | not worked out | 195 W (134 to 267) against 372 W (254 to 538) | load calculated from assumed loads, `tools/budgets`; output calculated, `tools/alternator` |
| Injector size | original | 105 g/min or more each | calculated, `tools/budgets` |
| Fuel pressure | about 3.6 bar | the same (proposal) | documented, reference data section 15 |
| Engine computer | original, with a new map and the 10,000 rpm limiter | programmable, with knock and mixture control | D-15; proposal, [improvements survey](reference/improvements-since-2006.md) |

1. **The custom engine's generator should cover the load at idle,** except with the highest estimate of the load and the lowest of the output, where it falls 13 W short (D-74). It needs a regulator that opens the circuit. One that shorts the winding would overheat it. Measure the output at idle on a running engine.
2. **Ask the maker whether the engine computer supports uneven firing before buying it.** At least one maker lists it as "application dependent" (documented, same survey).
3. **Whether the original computer accepts a new rev limit is not confirmed.** If it does not, the modified engine needs another computer or another way to hold 10,000 rpm.
4. **The custom engine's starter has little in hand when cold.** With 14 N m of drag (assumed) the 480 W motor is calculated to stop for a moment and then go on, with two turns in up to 2.0 s. With 18 N m it may not turn the engine ([`cranking.txt`](../model/checks/results-209/cranking.txt), D-75). Measure the drag of a cold engine before buying a motor. Nothing has been calculated for the original's starter.

## 12. Purchased parts

The list, with sources, prices and availability on the day they were read, is [`data/bom.md`](../data/bom.md). It is not repeated here. These points follow from this basis:

1. **Modified engine: check the irreplaceable parts first.** One dealer lists the cases, crank, heads and both gearbox shafts as no longer available (documented, `data/bom.md`). Confirm that the originals are sound before ordering pistons.
2. **Custom engine: choose each bought part before drawing the parts that fit it.** The model already breaks this rule. No main bought part has been chosen: `data/bom.md` calls its sources proposals. The dimensions in the table below are therefore provisional, and none should be sent to a maker yet.
3. **Send this basis with each enquiry:** shells with the loads of section 6, pistons with the pressures of section 3 and the alloy question of section 13, springs with the table of section 5.

| Bought part not chosen | Drawn dimensions that wait for it |
|---|---|
| Piston, pin and rings | Rod length and small-end bore, barrel height, valve pockets, compression ratio, counterweight |
| Rod and main bearing shells | Crankpin and main journal diameters and widths, bores in the rods and cases, oil grooves and feed holes |
| Clutch | Primary gear, input shaft splines, clutch chest and right cover |
| Valve springs | Spring seats and pockets in the head, retainers, cam lobes |
| Alternator and its rotor | Taper and nut on the crank, starter clutch, trigger teeth for the crank sensor, stator mounting |
| Starter drive | Rotor and one-way clutch, idler positions, bosses in the case and left cover |

One lead for the piston, JE 284718, has a crown about 5 mm shorter than the model's piston (calculated from a documented height, `data/bom.md`). It would need a longer rod or a shorter barrel. Choose the piston first, because the most other dimensions depend on it.

## 13. Materials and manufacturing route

The custom engine's materials are as drawn in the model and listed with their processes in [`data/bom.md`](../data/bom.md). The modified engine keeps Aprilia's parts, most of whose alloys are not known. The table holds only the points that affect a design decision.

| Part | Material now | Governing point | Basis |
|---|---|---|---|
| Heads and barrels | Heads AlSi7Cu0.5Mg0.3-T7 (D-48, D-58), barrels A356-T6 (custom) | Strength when hot, and pores in the metal between the exhaust valves. Lowest fatigue factor of the head 1.65 with the studs' hot pull, against a target of 1.5 (calculated from documented strengths, [record](../model/checks/results-1798171408-44dd/head_strength.txt)). In the related T7 temper, yield falls from 211 MPa cold to 184 at 150 °C, 158 at 200 °C and 122 at 250 °C, and cylinder heads reach up to 250 °C (documented, [PMC7085052](https://pmc.ncbi.nlm.nih.gov/articles/PMC7085052/)) | Check the head with the strength at its own temperature. Room-temperature figures overstate it. A first conduction sum gives 209 to 368 °C between the exhaust valves at 70 mph, which is too hot at its upper end (calculated on assumed heat, not calibrated, [`model/README.md`](../model/README.md), "Corrected cylinder head") |
| Cases | A356-T6 (custom) | Fatigue at the bearing wall. Lowest factor 1.54 on the upper torque estimate, against a target of 1.5, and 1.51 at the gearbox's left end wall (calculated on an assumed strength, section 9) | Ask a foundry for the fatigue strength of its own castings and whether it can cast the radii of D-47. Unknown alloy on the original |
| Piston | 2618 (custom); 12:1 forging not chosen (modified) | Life against strength. 4032 has about 12% silicon, wears less and needs less cold clearance, because 2618 expands about 15% more. 2618 is stronger and more tolerant of knock (documented, [JE Pistons](https://info.jepistons.com/2618-vs.-4032-material-differences)) | **Custom:** 2618, because its hot fatigue strength is documented and none was found for 4032 (D-73). **Proposal, modified:** ask for 4032 first, as the ride is lightly loaded. With two oil jets under each piston (#296), the custom piston's lowest fatigue factors at 9,000 rpm are 1.61 at the roots of the ring grooves, 1.57 in the pin bores and 1.83 elsewhere, against 1.5. Without jets the ring grooves are at 1.33 and the pin bores at 1.50 (calculated on documented strengths and published heat flows, [record](../model/checks/results-1798161279-c80a/piston_pin.txt)) |
| Crank | 32CrMoV13, nitrided (custom); original forging kept (modified) | Fatigue factor 1.56 on the upper torque estimate, against 1.5 (calculated on assumed strengths, section 4). Strong tri-metal shells also call for a hard journal (recalled) | A supplier's fatigue figure is needed. Do not regrind a nitrided journal without renewing the case (recalled) |
| Rods | Titanium 6Al-4V (custom); original kept (modified) | Titanium wears against steel | Coated side faces are required (D-16). A copper alloy bush in the small end is drawn (D-35) |
| Valves | 21-4N steel (custom); titanium, not to be ground (original, documented, Aprilia's 2003 course) | Mass against wear | The inlet valve and bucket are the heaviest moving parts at the valve (34.1 and 31.1 g, calculated in `tools/valvetrain`), so lighter ones would ease the spring. Steel stays until a spring maker has answered |
| Covers | AZ91 magnesium (custom); magnesium on the original's head, clutch and flywheel covers (documented, same course) | AZ alloys lose strength and creep above about 120 °C (documented, [review](https://www.hereon.de/imperia/md/content/gkss/zentrale_einrichtungen/bibliothek/journals/2018/mo_36063.pdf)), so bolted joints relax. Hot oil can come near that (recalled) | **Proposal:** magnesium only for covers that seal splash. Use aluminium where a cover carries a bearing, an oil feed or coolant |
| Buckets | Case-hardened steel with DLC (custom); chrome plated on the inlet side (original, reported) | Flaking chrome is a repeated fault (failure record, failure 3) | DLC on both engines |

**Manufacturing route, custom engine.** Cases, heads and barrels are sand castings, heat-treated and then machined. [Printed sand cores](reference/improvements-since-2006.md) suit one-off and short runs. The crank and rods are forged, then machined and finished; for one or two engines, machining from bar is the likely substitute (recalled), and its fatigue strength must be stated separately. No supplier has seen the design.

**Manufacturing route, modified engine.** Only the pistons, sprocket, any flywheel weight and possibly the tank are new, and all are machined or bought. The case joint, barrel heights and bearing classes need inspection, not manufacture.

## 14. What is not confirmed

| Assumption | What rests on it | What would settle it |
|---|---|---|
| The shape of the ride | Heat, bearing life, turns | A log of speed and rpm from a few of the owner's rides |
| Cylinder pressures, uncalibrated, and the 42 N m limit on torque | Every load and heat figure | A dyno curve; a measured pressure trace |
| Drag, weight and tyre size | Power and rpm at 70 mph | A coast-down test; the rolling circumference |
| How the heat splits between coolant, oil and exhaust | Section 8 | Coolant flow and temperatures on the original |
| Radiator and tank capacity | Whether either engine stays cool | Size and temperatures of the original's |
| Fatigue strengths of the casting, the crank steel and the titanium, and the effect of nitriding | Every fatigue factor in sections 4 and 9. In nitrided 4340 the crank's factor would be about 15% lower (calculated for the crank before the balance plugs, [criteria](../model/checks/results-1798065286-629b/criteria.md)) | Figures from the foundry, the steel supplier and the titanium supplier |
| The frame's stiffness at the mounts, and the damping | Whether the engine resonates on its mounts, and the load on the upper lugs (section 9) | A tap test on the motorcycle with the engine in the frame |
| Oil temperature, and the viscosity of the oil that is chosen | Bearing films | The original's oil temperature after a steady run; the chosen oil's data sheet |
| Positions of the bearings and gears along the gearbox shafts | Gearbox bearing lives and the load in the hardest pull | Measurements from an opened gearbox |
| The adventure tuning: its ride, life, service interval, limiter, torque limit and 70 mph as the motorway speed | Section 15 | The owner's view; a log of a loaded trip |
| Shell material and rating | Rod bearing margin | A shell maker's data for the chosen part |

The measurements on the motorcycle are parked for now (owner, 2026-12-23), so the figures that depend on them stay unconfirmed.

## 15. Sport and adventure tunings

This section compares two draft tunings of each engine, for issue #166. The **sport tuning** is for the owner's low-mileage motorcycle, and is the one that sections 2 to 13 describe. The **adventure tuning** is for long trips such as the Trans Euro Trail, a mostly unpaved route across Europe, with luggage and hours on the motorway.

The owner said on 2026-12-24 that the motorcycles will not cover high mileages, that a light adventure motorcycle for that trail is one possible use, and that such a motorcycle must be able to use motorways. **The owner has not confirmed any adventure figure below.** They are proposals. Unless a figure is marked otherwise, it is calculated in [`tools/tunings`](../tools/tunings/results.md) from an uncalibrated model and mostly assumed inputs.

### What the adventure use rules out

| Part or choice | Engine | Why it does not suit the adventure use | Proposal |
|---|---|---|---|
| No oil cooler | Modified | At a steady 70 mph the oil takes in 4.3 kW, and the cases and tank are calculated to shed only 1.4 kW of it (0.7 to 2.1) | Fit one. D-30 proposes it for the sport tuning too (section 8) |
| Standard 15/48 final drive | Both | 70 mph needs 7,629 rpm, which is 95% of the proposed limiter | 15/42 |
| 25 hours between oil changes | Both | It is about 1,500 km on the ride below, so a trip of 6,500 km would need four changes on the road | See "Service interval" below |
| Pistons kept for the whole life | Modified | Aprilia renews them at 9,000 km (documented, reference data section 8), against a proposed life of about 60,000 km | Plan to renew them, or accept a shorter life |
| 1,000 hours without a rebuild | Modified | The best reported life on major original parts is about 600 hours (reported, section 2), and new crankcases, cranks and heads are no longer listed (section 12) | Open and inspect the engine at 500 hours |
| 2618 alloy for the piston | Custom, as drawn | It wears faster than 4032 (section 13) | 4032, if a maker shows its hot fatigue strength |
| Output bearing beside the sprocket | Custom | The hardest pull with luggage loads it to 10.5 kN, against 8.7 kN in the sport tuning and a static rating of 7.8 kN (section 6) | The custom engine's roller bearing has a static rating of 27 kN, 2.6 times this load and 1.7 times it with the shock factor (calculated, #116). The modified engine has the same size of bearing, so measure its position before using this tuning (section 6) |

The adventure use does not rule out the crank, rods, bore, stroke, V angle or gearbox ratios of either engine. The mounts still have to be checked with its harder pull in first gear (last table below). That is a result of the sums made so far, not proof that they will last.

These other choices in the custom engine become more doubtful with a longer life. None is ruled out yet.

1. **The clutch runs in the engine oil** (D-22). Clutch debris then collects in the oil that feeds the crank bearings, which works against a long oil interval (recalled).
2. **The rods are titanium.** Their side faces and small ends depend on a coating and a bush (D-16), and no wear life has been found for either.
3. **The magnesium covers** are closer to their temperature limit when the oil stays hot for hours (section 13).
4. **The alternator rotor's joint to the crank** has a twisting resonance at 7,766 rpm (section 4). In fifth gear on 15/42, that speed is about 131 km/h (calculated), so holding 130 km/h would keep the engine close to it. The torque there has been calculated only at full throttle.
5. **The exhaust rocker's roller** is calculated to last about 1,090 hours over the sport ride (section 5). That is little more than the 1,000 hours proposed here, and its life over the adventure ride, which has a higher average engine speed, has not been calculated.

### Settings

| Setting | Sport | Adventure (proposal, unconfirmed) | What has to change between them |
|---|---|---|---|
| Limiter | 10,000 rpm modified, 9,000 custom (section 2) | 8,000 rpm, both | The engine computer's settings, if it accepts them (section 11) |
| Torque limit | 42 N m, the load case of section 3 | 42 N m as the working figure; 36 N m is compared below | The engine may reach 48 or 49 N m between 5,000 and 8,000 rpm (upper torque estimate, section 3), so either limit needs a map with a throttle that the computer controls or with later ignition. A fixed restrictor acts mainly at high speed (recalled), so it would not protect the engine at low speed |
| Highest power | 54 hp modified, 51 hp custom | 47 hp, both; 40 hp at 36 N m | Follows from the two settings above |
| Final drive | 15/44 | 15/42 | Rear sprocket and chain length |
| Camshafts | as section 5 | the same to begin with | Nothing. Cams with a shorter open period could help at low speed, and have not been studied |
| Valve springs | made for 9,000 rpm in the custom engine; originals in the modified engine | the same to begin with | Nothing. A spring for 8,000 rpm needs 79% of the force |
| Compression ratio | 12:1 modified, 11.3:1 custom | the same | Nothing. A different ratio needs different pistons. At 11:1 the custom engine's rod load falls by about 4% and its fuel use at 70 mph rises by 1 to 2%, which does not justify a second piston |
| Oil at a change | 2.1 litres (D-15) | 2.1 litres modified; about 2.9 litres custom | A larger tank, if the frame has room. This has not been checked |
| Oil cooler | required on the custom engine (owner); proposed on the modified one (D-30) | required on both (proposal) | Cooler and hoses |
| Crank inertia | as drawn, or up to half as much again (section 4) | the same crank | Nothing |

**Fuel and ignition (issue #197).** The compression ratios can stay as they are if the ignition is later at low speed. At full throttle with 45 °C air and 95 RON fuel, the modified engine is calculated to need later ignition up to about 4,000 rpm, and the custom engine up to about 3,000. The torque lost is up to about 2% at 2,000 rpm and 1% or less above it. At a steady 70 mph both have a margin of 24 octane numbers or more. The method is not adjusted to a measurement of either engine and was compared with test engines only at 600 and 900 rpm ([`tools/airflow`](../tools/airflow/README.md#knock-margin)).

**Calculated power (issue #172).** The powers in the table assume that the engine reaches the torque limit. With pressure waves in the pipes, the sport tuning gives 52 hp modified (10 to 90% range 46 to 58) and 47 hp custom (42 to 52). The adventure tuning gives 47 hp modified (40 to 47) and 45 hp custom (39 to 47). These figures come from [`tools/airflow`](../tools/airflow/results.md), rest on assumed pipe dimensions, and are matched to the original's published figures.

**Torque limit.** 42 N m is the working figure, because it keeps the loss of power within the owner's allowance. `INTENT.md` allows peak power to fall by 5 to 10 hp, and the original's better published figure is 51.3 hp (documented as a claim, section 3). At 42 N m the adventure tuning gives about 47 hp. At 36 N m it gives about 40 hp, which is about 11 hp less than the original. The choice of figure changes only the map, so it is easy to reverse. The owner has confirmed neither figure.

| Adventure tuning | 42 N m (working figure) | 36 N m |
|---|---|---|
| Highest power | 47 hp | 40 hp |
| Rod bearing, strongest cycles | 62 MPa custom, 67 modified | 55 MPa custom, 59 modified |
| Rod shell rating to ask for, 10 to 15% above that | 68 to 71 MPa custom, 73 to 77 modified | 60 to 63 MPa custom, 65 to 68 modified |
| Highest main bearing load, custom | 19.0 kN | 16.7 kN |
| Bearing wall fatigue factor, custom; target 1.5 | 1.70 left, 1.72 right (D-47) | not calculated for the walls of D-47; higher than at 42 N m |
| Chain pull, hardest in first gear | 7.2 kN | 6.2 kN |
| Load on the output bearing in that pull | 9.5 kN modified, 10.5 kN custom | 8.1 kN modified, 9.0 kN custom |
| Gearbox bearings as a set | about 2,180 hours modified with D-30, 3,130 custom | 2,770 hours modified with D-30, 3,760 custom |
| Acceleration in reserve at 70 mph on 15/42 | 1.6 m/s² | 1.1 m/s² |

The lower limit would therefore reduce the loads on the crank bearings and their walls by about 12%, and the hardest chain pull by 14%. It makes almost no difference to heat, fuel or engine speed. No difference in piston or ring life can be given, because no wear life has been calculated for them. At 42 N m the adventure tuning loads the crank bearings and their walls as hard as the sport tuning does, for twice as long.

### Adventure ride, life and service interval

All three are proposals that the owner has not confirmed. No ride has been logged.

**Ride.** It averages 60 km/h with 30 kg of luggage. One rider reports carrying 29 to 30 kg on a Honda CRF300 Rally on the trail (reported, [Kriega](https://kriega.com/stories/2025/laramajateteurope)).

| State | Share of time (assumed) | Gear | rpm | Crank power, kW |
|---|---|---|---|---|
| Motorway, 70 mph | 20% | 5 | 6,676 | 15.9 |
| Main road, 90 km/h | 20% | 5 | 5,333 | 8.6 |
| Overtaking, full throttle | 2% | 4 | 7,145 | 31.4 |
| Gravel track, 45 km/h | 30% | 3 | 3,903 | 2.5 |
| Rough lane, 22 km/h | 12% | 2 | 2,393 | 1.0 |
| Loaded climb, 15 km/h | 8% | 1 | 2,192 | 2.2 |
| Standing at idle | 8% | none | 1,900 | 0 |

**Life.** 1,000 hours for the cases, crank and rods, which is about 60,000 km. The sport tuning's 500 hours is about 21,000 km. Each cylinder would fire about 130 million times, against 56 million. Section 2 already asks for fatigue strengths at 500 million cycles, so the longer life does not change that requirement.

**Service interval.**

| Work | Adventure (proposal, unconfirmed) | Basis |
|---|---|---|
| Oil and filter | Start at 25 hours, about 1,500 km. Go to 2,500 km and then about 4,700 km, only if oil analysis supports each step | D-15's steps. Aprilia's 3,000 km for road use, scaled by oil volume and crank turns, gives about 4,700 km with 2.1 litres |
| The same, halved for dust, wet or off-road use as Aprilia asks | about 2,400 km | the same sum. Half of this ride's time is off the road |
| Valve clearance | First check at 4,500 km, then every 9,000 km if nothing has moved | half of Aprilia's 9,000 km for the first check (assumed); 9,000 km documented for road use |
| Pistons, modified engine | Inspect or renew at about 8,400 km | Aprilia's 9,000 km, scaled by crank turns |
| Pistons, custom engine | No estimate | No wear figure exists for the piston as drawn |
| Gearbox bearings, modified engine | None planned for fatigue with D-30. Renew at a rebuild | The set is calculated to last about 2,180 hours with D-30 and 870 as Aprilia fitted it ([`gearbox.md`](../tools/modified/gearbox.md)) |
| Gearbox bearings, custom engine | None planned for fatigue. Renew at a rebuild | The set is calculated to last about 3,130 hours with the roller bearing of D-61 at the clutch end, and 920 with a ball bearing there (same source). Renewal at half time would do little, because these failures come mostly at random |

**Neither engine is shown to reach the owner's oil interval target of about 6,500 km in this tuning.** Scaling Aprilia's road interval gives it with 2.9 litres of oil. If the interval is halved for off-road use, it would take 5.8 litres, which is not practical on this motorcycle (inferred). Oil analysis is therefore the only route shown here to 6,500 km.

**Fuel range.** The original's 7.8 litre tank (documented, [secondary source](https://www.motorcyclespecs.co.za/model/aprilia/aprilia-rxv-450-06.html)) gives about 190 km on this ride until it is empty. One guide to the trail calls 200 km or more comfortable and asks for 250 to 300 km on remote sections (reported, [Gravelface](https://gravelface.com/blogs/bike-recommender/how-hard-is-the-trans-euro-trail-tet-and-which-bike-fits-where)). More fuel would have to be carried. That affects the motorcycle and not the engine.

### Motorway at a steady 70 mph

The owner requires the adventure motorcycle to be able to use motorways. 70 mph (113 km/h) held for hours is assumed, because the owner has given no speed. The figures include luggage and a larger drag area (assumed), but no headwind or hills.

| Fifth gear, custom engine | 15/48 | 15/44 | 15/42 | 15/42 at 130 km/h |
|---|---|---|---|---|
| Engine speed, rpm | 7,629 | 6,994 | 6,676 | 7,704 |
| Share of the 8,000 rpm limiter | 95% | 87% | 83% | 96% |
| Power needed, kW | 15.9 | 15.9 | 15.9 | 23.8 |
| Acceleration in reserve, m/s² | 2.2 | 1.8 | 1.6 | 1.1 |
| Mean piston speed, m/s | 12.6 | 11.5 | 11.0 | 12.7 |
| Heat to coolant, kW | 10.8 | 10.2 | 10.0 | 13.3 |
| Heat to oil, kW | 4.9 | 4.4 | 4.2 | 5.5 |
| Oil heat left for a cooler, kW | 3.5 (2.8 to 4.2) | 3.0 (2.3 to 3.7) | 2.8 (2.1 to 3.5) | 4.1 (3.4 to 4.8) |
| Rod bearing, average cycle, MPa | 19 | 18 | 20 | 24 |
| Gearbox bearings as a set, hours at this speed alone, with the shock factor of 1.5 and without it | 1,861 and 6,507 | 1,551 and 5,427 | 1,406 and 4,923 | 543 and 1,906 |

The modified engine is within 0.2 kW and 6 MPa of these figures. With D-30, its gearbox bearings have a shorter life as a set: 1,660, 1,387, 1,259 and 490 hours with the shock factor (calculated, [`tools/tunings`](../tools/tunings/results.md)).

1. **Engine speed.** The five-speed gearbox has no taller gear for the motorway. 15/42 lowers the engine speed by 12% from the standard 15/48. A 16-tooth front sprocket stays set aside, because of a report that it touches the swingarm (D-15).
2. **Coolant.** The radiators have to pass about 155 W/K. With the 25% in hand of section 8 that becomes about 195 W/K, a little above the sport tuning's 185. The capacity of the original's radiators is not known.
3. **Oil.** A cooler has to pass about 35 W/K (26 to 44), with the oil at 110 °C in 30 °C air (both assumed, `tools/budgets`). **Proposal:** size it for 45 W/K at 70 mph, with a thermostat so that the oil still warms up on the lanes.
4. **Crank bearings.** The load on the rod bearing is about 40% of its highest average-cycle load at full throttle. Hours of hot, thin oil are the greater concern. With oil arriving at 120 °C the least film is 1.4 µm in the custom engine and 1.1 µm in the modified one, against the 1.5 µm wanted (calculated, section 6). These figures do not give a wear life.
5. **Pistons.** The mean piston speed is well below the 14.9 and 16.5 m/s that the engines reach at the sport limiters (section 3). No wear life has been calculated for the pistons or rings. Aprilia's 9,000 km on the standard sprockets has the same number of crank turns as 10,300 km at this speed on 15/42.
6. **Gearbox bearings.** In the custom engine the input shaft's left bearing is the shortest-lived of the four in the sport tuning, and the output shaft's right bearing in the adventure tuning. In the modified engine with D-30 it is the output shaft's right bearing. The shock factor is harsh for steady running (inferred), so the true life should lie nearer the longer figure. A taller final drive shortens these lives, because the gearbox has to carry more torque at the same speed.
7. **130 km/h** is too close to the limiter to be used as a steady speed, because the engine runs at 96% of it. In the calculation, the modified engine needs help from inlet tuning to hold it.

### Parts sized for the harder tuning

If one engine has to accept either tuning, each part needs the higher of the two requirements.

| Part | Harder tuning | Size it for |
|---|---|---|
| Rods, caps, rod bolts, valves and springs | Sport | The sport limiter, and 10% over it. At 8,000 rpm the inertia load is 79% of the custom engine's sport load, and 64% of the modified engine's |
| Crank, bearing walls, head studs and gasket | Equal at 42 N m | 42 N m from 2,000 rpm. The adventure tuning applies the same torque for a longer life. The bearing walls' lowest fatigue factor is 1.70 in both, against a target of 1.5 |
| Rod shells | Equal at 42 N m | 68 to 71 MPa custom, 73 to 77 modified (section 6) |
| Alternator rotor joint | Sport | 189 N m at 2% damping, against 173 below 8,000 rpm |
| Pistons, rings, cam lobes, valve seats and shells, for wear | Adventure | 1,000 hours and about 260 million crank turns, against about 112 million |
| Output bearing, chain, case and mounts, hardest pull in first gear | Adventure | 7.2 kN at the chain, against 6.0. At the bearing, 9.5 kN modified and 10.5 kN custom, against 7.9 and 8.7. With luggage the tyre grips more. The mounts and the swingarm pivot wall were checked with a chain pull that repeats from 0 to 8.3 kN ([issue #14](https://github.com/rjbarbour/aprilia-450/issues/14#issuecomment-8016376765)), which is more than 7.2 kN. The lowest factors were 4.8 at the lower rear mount and 2.3 at the pivot, against 1.5 (calculated) |
| Gearbox bearings, for life | Adventure | 1,000 hours |
| Clutch | Sport, because the adventure tuning limits the torque | 180 N m (section 10) |
| Radiators | Sport for short full-power bursts, adventure for steady running | 195 W/K at 70 mph |
| Oil cooler | Adventure | 45 W/K at 70 mph |
| Crank inertia | Adventure | The speed swings by 35% within a cycle on the loaded climb at 2,192 rpm, against 21% on the sport ride's soft climb. Half as much inertia again would leave about 23%, so the rider would also have to slip the clutch or climb faster |
