# Requirements and their evidence

Written by `python3 tools/requirements/matrix.py` from the records beside it. Do not edit it by hand; [`README.md`](README.md) says how to change it.

Nothing here has been built or tested. No entry means that a requirement is met: the best one says only that every result so far supports it.

## Summary

| | Requirement | Modified original | Custom engine |
|---|---|---|---|
| REQ001 | Fits the frame | Partial | Mixed: some against |
| REQ002 | Connects to the rest of the bike | Partial | Partial |
| REQ003 | Stays within the original outline | **No evidence** | Unclear |
| REQ004 | Holds 70 mph with power in reserve | Partial | Mixed: some against |
| REQ005 | Well behaved at low speed and idle | Unclear | Evidence against |
| REQ006 | Starts and runs dependably | **No evidence** | Mixed: some against |
| REQ007 | Service interval | Partial | **No evidence** |
| REQ008 | Longer life | Partial | Mixed: some against |
| REQ009 | Weight | Unclear | Unclear |
| REQ010 | Peak power | Partial | Unclear |
| REQ011 | Power-to-weight and throttle response | Partial | Unclear |
| REQ012 | Efficiency at cruising speed | Partial | Evidence against |
| REQ013 | Bought parts where they exist | Partial | Partial |
| REQ014 | Original gearbox carried over | Partial | Partial |
| REQ015 | Realistic to manufacture | **No evidence** | Evidence against |

## No evidence yet

- **Modified original**, 3 of 15: Stays within the original outline; Starts and runs dependably; Realistic to manufacture.
- **Custom**, 1 of 15: Service interval.

## Each requirement

### REQ001 Fits the frame

> The engine bolts into the standard frame in place of the original

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD003 | Modified original | **Keeps the original cases, heads and gearbox.** By decision D-12 this option keeps the parts that carry the mounts, ports and gearbox, so its fit should not change. No part of the owner's engine has been inspected. | Partly supports it | Documented | [`docs/decisions.md`](../docs/decisions.md) |
| EVD001 | Custom | **Mounts, shafts and port faces against the engine scan.** All 50 figures agree with the agreed interface within 0.5 mm. That interface was measured on an SXV 550 scan and is not confirmed on an RXV 450. Coolant and oil unions are not compared. Taken on model version `1798042194-40a8`. | Partly supports it | Calculated | [`tools/interface/README.md`](../tools/interface/README.md) |
| EVD002 | Custom | **Clearance to the frame and front tyre.** The cases overlap the lower frame beam by up to 8 mm (measured on scans). The front tyre reaches the front valve cover at about 265 mm of 298 mm fork travel (calculated). Smaller gaps are inside the 4 mm line-up error. Taken on model version `1798038305-8256`. | Counts against it | Measured | [#60](https://github.com/rjbarbour/aprilia-450/issues/60#issuecomment-7995344104) |

**Still needed:** Tape checks of the mounts on the RXV 450 (#2), and the custom engine reshaped where it overlaps the frame and tyre (#60).

### REQ002 Connects to the rest of the bike

> connects to the original intake, exhaust, cooling, oil and final-drive positions

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD003 | Modified original | **Keeps the original cases, heads and gearbox.** By decision D-12 this option keeps the parts that carry the mounts, ports and gearbox, so its fit should not change. No part of the owner's engine has been inspected. | Partly supports it | Documented | [`docs/decisions.md`](../docs/decisions.md) |
| EVD001 | Custom | **Mounts, shafts and port faces against the engine scan.** All 50 figures agree with the agreed interface within 0.5 mm. That interface was measured on an SXV 550 scan and is not confirmed on an RXV 450. Coolant and oil unions are not compared. Taken on model version `1798042194-40a8`. | Partly supports it | Calculated | [`tools/interface/README.md`](../tools/interface/README.md) |

**Still needed:** Positions of the coolant and oil unions on the original, which are not in the reference data, and the chain line (#2).

### REQ003 Stays within the original outline

> Mass and envelope do not grow beyond the original without a recorded decision.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD014 | Custom | **Mass as drawn.** 40.5 kg from the model's volumes and assumed densities, 25% above the 32.4 kg claimed for the original in a launch report (documented). What the claimed figure includes is not recorded. On the same list of parts, without an oil cooler, the custom engine is 6.7 kg (5.6 to 7.9) heavier (calculated with assumed allowances). The owner has set no limit. The working target is 39 kg, complete and dry with the oil cooler (decision D-43, chosen by Claude and not confirmed by the owner). The forecast is above it. Parts that are not drawn are estimated to add 0.3 to 1.6 kg (assumed), which would make it about 41.3 kg. The outline has not been compared. Taken on model version `1798138273-d8d2`. | Cannot be judged yet | Calculated | [`tools/budgets/results.md`](../tools/budgets/results.md), [`model/README.md`](../model/README.md), [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-7968399105) |

**Still needed:** The original engine's outline compared with the custom one, from the engine scan.

### REQ004 Holds 70 mph with power in reserve

> It holds 70 mph on a dual carriageway for tens of minutes with acceleration in reserve

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD005 | Modified original | **Power at 70 mph.** Full throttle gives 31 to 49 hp at 7,600 rpm, against about 18 hp to hold 70 mph (calculated from an assumed drag area, rolling resistance, weight and drivetrain loss). The upper figure is set to match a claimed power, not a measurement. | Partly supports it | Calculated | [`tools/cylinder/results.md`](../tools/cylinder/results.md), [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-7968399105) |
| EVD020 | Modified original | **Engine speed at 70 mph with a taller final drive.** A 15/44 final drive gives about 7,000 rpm at 70 mph, 70% of the draft 10,000 rpm limiter. Whether that sprocket fits the RXV hub is not known. | Partly supports it | Calculated | [#75](https://github.com/rjbarbour/aprilia-450/issues/75#issuecomment-8007873392) |
| EVD004 | Custom | **Power at 70 mph.** Full throttle gives 33 to 47 hp at 7,600 rpm, against about 18 hp to hold 70 mph (calculated from an assumed drag area, rolling resistance, weight and drivetrain loss). The cylinder model is uncalibrated. Nothing here covers heat over tens of minutes. Taken on model version `1798084603-bdfc`. | Partly supports it | Calculated | [`tools/cylinder/results.md`](../tools/cylinder/results.md), [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-7968399105) |
| EVD006 | Custom | **Engine speed at 70 mph on standard gearing.** 70 mph is about 7,500 to 7,800 rpm in top gear, 83% to 87% of the 9,000 rpm ceiling now in the model. A taller final drive is proposed but not chosen. | Counts against it | Calculated | [`docs/decisions.md`](../docs/decisions.md) |
| EVD027 | Custom | **Heat to carry at 70 mph.** About 10 kW to the coolant and 4.7 kW to the oil at 70 mph on 15/48 (calculated from an uncalibrated cylinder model and an assumed split). The coolant figure is the same as for the original engine at the same power, so the original radiators should serve if they do now; their capacity is unknown. The oil figure is more than twice what the drawn cases, covers and tank are estimated to shed, and no oil cooler is drawn. The original would face the same sum, so the split may be too high. Taken on model version `1798066010-f93a`. | Counts against it | Calculated | [`tools/budgets/results.md`](../tools/budgets/results.md) |

**Still needed:** The capacity of the original radiators, and where the oil's heat goes: both need a measurement on a running original engine (#24). A gearing choice (#8, #75).

### REQ005 Well behaved at low speed and idle

> is well behaved at low speed and at idle once on the lanes.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD021 | Modified original | **Added flywheel weight.** A weight of up to 250 g would allow about 1,765 rpm for the same idle steadiness. The crank taper may not carry the extra torque: its size, angle and friction are assumed. | Cannot be judged yet | Calculated | [#77](https://github.com/rjbarbour/aprilia-450/issues/77#issuecomment-8007874108) |
| EVD007 | Custom | **Flywheel energy at 2,000 rpm.** One firing at 2,000 rpm carries more energy than the crank, rotor and gears store (0.00498 kg m²), so slow running needs work before the inertia is settled. Taken on model version `1798065286-629b`. | Counts against it | Calculated | [#12](https://github.com/rjbarbour/aprilia-450/issues/12#issuecomment-7996373634), [`tools/cranktrain/results.md`](../tools/cranktrain/results.md) |

**Still needed:** A calculation of speed variation at idle and low speed, with the flywheel chosen (#12, #77), and of the effect of valve overlap (#11).

### REQ006 Starts and runs dependably

> It starts and runs dependably.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD008 | Custom | **Moving parts clear each other in the model.** No overlaps at the drawn pose or in the quick motion check. Valve to piston is 2.17 mm inlet and 2.54 mm exhaust, with rigid valve gear. The least piston skirt to case gap is 1.12 mm. Taken on model version `1798072148-e299`. | Partly supports it | Measured | [`model/README.md`](../model/README.md) |
| EVD009 | Custom | **Crank chamber vent and main bearing oil feed.** The vent to the gearbox would choke, and the left main bearing is fed 9° to 17° from its heaviest load. Neither has been redrawn. | Counts against it | Calculated | [#13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-7995599443), [#13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-7996373985) |
| EVD011 | Custom | **Crank balance.** With two tungsten alloy plugs in each web, the crank as drawn has 99% of the best counterweight. The calculated shaking force at 9,000 rpm is 3.9 kN, against 3.8 kN at best (decision D-35). The plugs' press fit is calculated to hold them endways and to leave the webs above the fatigue target (decision D-50), but no plug has been pressed in and pushed out. Taken on model version `1798089238-b311`. | Partly supports it | Calculated | [`tools/cranktrain/results.md`](../tools/cranktrain/results.md), [`model/README.md`](../model/README.md), [`docs/decisions.md`](../docs/decisions.md) |
| EVD030 | Custom | **Failure modes traced to checks.** Of 38 ways the engine could fail, 3 have a check that passes, 6 are partly checked, 10 fail a check as drawn and 19 have no check (judged by Claude, 2026-12-24, on calculated and assumed figures). No engine designer has reviewed the list. | Counts against it | Calculated | [#60](https://github.com/rjbarbour/aprilia-450/issues/60#issuecomment-8013058137) |
| EVD031 | Custom | **Oil supply to the bearings and heads.** The bearings and jets are calculated to need about 7.2 l/min at 70 mph, and a pump of 1.7 cm³ a turn would cover that and the heat. Both heads now have an oil feed, the tank feed is larger, and the main bearing shells are drawn with a press fit and a stop pin. The pump is still drawn as a plain block, and the piston jets are not drawn. Pressures, jet sizes, bearing fits and oil thickness are assumed. Taken on model version `1798086468-c6b7`. | Partly supports it | Calculated | [`tools/budgets/results.md`](../tools/budgets/results.md), [#59](https://github.com/rjbarbour/aprilia-450/issues/59#issuecomment-8017296111) |

**Still needed:** Checks for the failure modes that have none (#60), and a starting torque calculation.

### REQ007 Service interval

> Service intervals about halfway between the RXV's and a Honda CRF300L's.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD022 | Modified original | **Oil capacity and interval.** With 2.1 litres of oil in place of 1.25, the draft starts at 25 hours, then 2,500 km and about 5,000 km on the road, each step only if oil analysis supports it. It finds that 6,500 km is not supported at that capacity. Scaled from Aprilia's charts by oil volume. The 25 hours takes 15 hours as the repeat change in Aprilia's sport chart, which is inferred from the handbook and the technical course, and is not halved for off-road use. | Partly supports it | Calculated | [#76](https://github.com/rjbarbour/aprilia-450/issues/76#issuecomment-8007873763) |

**Still needed:** A figure for the target and an oil life estimate for the custom engine (#13). Only running an engine can confirm an interval.

### REQ008 Longer life

> in exchange for longer life

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD023 | Modified original | **Lower rev limit.** A 10,000 rpm limiter cuts the inertia load to 76% of that at 11,500. It does not relieve the big-end bearings, whose highest load is 36.0 kN from firing at 3,000 rpm. | Partly supports it | Calculated | [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-8007872385) |
| EVD009 | Custom | **Crank chamber vent and main bearing oil feed.** The vent to the gearbox would choke, and the left main bearing is fed 9° to 17° from its heaviest load. Neither has been redrawn. | Counts against it | Calculated | [#13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-7995599443), [#13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-7996373985) |
| EVD010 | Custom | **Rod and cap stress.** Rod and cap in titanium pass at 9,000 rpm (factors 1.86 and 1.95 against 1.5) and under the firing load (1.59), and fail at 10,500 rpm. The strengths and allowable stresses are assumed. Bolts and threads are not tested. Taken on model version `1798065286-629b`. | Partly supports it | Calculated | [`model/checks/results-1798065286-629b/criteria.md`](../model/checks/results-1798065286-629b/criteria.md) |
| EVD011 | Custom | **Crank balance.** With two tungsten alloy plugs in each web, the crank as drawn has 99% of the best counterweight. The calculated shaking force at 9,000 rpm is 3.9 kN, against 3.8 kN at best (decision D-35). The plugs' press fit is calculated to hold them endways and to leave the webs above the fatigue target (decision D-50), but no plug has been pressed in and pushed out. Taken on model version `1798089238-b311`. | Partly supports it | Calculated | [`tools/cranktrain/results.md`](../tools/cranktrain/results.md), [`model/README.md`](../model/README.md), [`docs/decisions.md`](../docs/decisions.md) |
| EVD012 | Custom | **Main bearing walls.** The second bearing wall, with reshaped notches, cuts the largest bearing tilt from 45 to 5.1 µm. The wall is 8 mm thick, with radii at its corners (decisions D-44 and D-47). On a fine mesh, with the main shells pressed in, the lowest factors are 1.70 left and 1.72 right on the 42 N m curve, and 1.54 and 1.58 on the upper torque estimate, against 1.5 (assumed). The fatigue strength is assumed, and no foundry has been asked. The tilt was not calculated again. Taken on model version `1798137135-009c`. | Partly supports it | Calculated | [`model/README.md`](../model/README.md) |
| EVD013 | Custom | **Inlet cam lift curve.** The valve seats at 0.32 m/s at 9,000 rpm against 1.01 m/s for the first lobe. The valve gear is taken as rigid. The shape over the nose has since been eased so that a lighter spring can hold the valve; see the valve spring record. Taken on model version `1798072148-e299`. | Partly supports it | Calculated | [`tools/cam/results.md`](../tools/cam/results.md) |
| EVD026 | Custom | **Valve springs and cam contact stress.** At 9,000 rpm the draft inlet and exhaust springs now drawn meet every target set for them (targets partly assumed). A roller on the exhaust rocker presses on its 6 mm wide lobe at up to 1,353 MPa, cylinder pressure included, against a documented limit of 2,055 MPa for rolling contact at HRC 58. The roller's bearing is calculated to last about 1,090 hours over the reference ride, with a calculated rating; no maker is chosen for its ring. Valve gear taken as rigid. Taken on model version `1798138273-d8d2`. | Partly supports it | Calculated | [`tools/valvetrain/results.md`](../tools/valvetrain/results.md) |
| EVD030 | Custom | **Failure modes traced to checks.** Of 38 ways the engine could fail, 3 have a check that passes, 6 are partly checked, 10 fail a check as drawn and 19 have no check (judged by Claude, 2026-12-24, on calculated and assumed figures). No engine designer has reviewed the list. | Counts against it | Calculated | [#60](https://github.com/rjbarbour/aprilia-450/issues/60#issuecomment-8013058137) |
| EVD031 | Custom | **Oil supply to the bearings and heads.** The bearings and jets are calculated to need about 7.2 l/min at 70 mph, and a pump of 1.7 cm³ a turn would cover that and the heat. Both heads now have an oil feed, the tank feed is larger, and the main bearing shells are drawn with a press fit and a stop pin. The pump is still drawn as a plain block, and the piston jets are not drawn. Pressures, jet sizes, bearing fits and oil thickness are assumed. Taken on model version `1798086468-c6b7`. | Partly supports it | Calculated | [`tools/budgets/results.md`](../tools/budgets/results.md), [#59](https://github.com/rjbarbour/aprilia-450/issues/59#issuecomment-8017296111) |

**Still needed:** A target figure for rebuild life, oil film calculations for the rod and main bearings, a crank stress test (#12), and fatigue data for the casting (#14).

### REQ009 Weight

> It may be heavier than the original, but not by much.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD025 | Modified original | **Added weight.** About 0.7 kg of oil and up to 0.25 kg of flywheel weight, plus a larger tank. No limit is set to judge it against. | Cannot be judged yet | Calculated | [#76](https://github.com/rjbarbour/aprilia-450/issues/76#issuecomment-8007873763), [#77](https://github.com/rjbarbour/aprilia-450/issues/77#issuecomment-8007874108) |
| EVD014 | Custom | **Mass as drawn.** 40.5 kg from the model's volumes and assumed densities, 25% above the 32.4 kg claimed for the original in a launch report (documented). What the claimed figure includes is not recorded. On the same list of parts, without an oil cooler, the custom engine is 6.7 kg (5.6 to 7.9) heavier (calculated with assumed allowances). The owner has set no limit. The working target is 39 kg, complete and dry with the oil cooler (decision D-43, chosen by Claude and not confirmed by the owner). The forecast is above it. Parts that are not drawn are estimated to add 0.3 to 1.6 kg (assumed), which would make it about 41.3 kg. The outline has not been compared. Taken on model version `1798138273-d8d2`. | Cannot be judged yet | Calculated | [`tools/budgets/results.md`](../tools/budgets/results.md), [`model/README.md`](../model/README.md), [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-7968399105) |

**Still needed:** A limit in kilograms, and the owner's engine weighed.

### REQ010 Peak power

> Peak power may fall by 5 to 10 hp, about 15%

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD024 | Modified original | **Expected peak power.** About 49 to 54 hp with a 10,000 rpm limiter, a loss of 1 to 6 hp from the claimed 55. The upper figures rest on that claim, not on a dyno curve. | Partly supports it | Calculated | [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-8007872385) |
| EVD015 | Custom | **Peak power.** 37 to 51 hp at 9,000 rpm. The allowance is 45 to 50 hp, taking 5 to 10 hp from the claimed 55 (documented), so the range runs from below it to above it. The cylinder model is uncalibrated. Taken on model version `1798084603-bdfc`. | Cannot be judged yet | Calculated | [`tools/cylinder/results.md`](../tools/cylinder/results.md), [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-7968399105) |

**Still needed:** A dyno curve of an RXV 450, or a cylinder model that includes pipe tuning (#57).

### REQ011 Power-to-weight and throttle response

> Good power-to-weight ratio and quick response to the throttle

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD024 | Modified original | **Expected peak power.** About 49 to 54 hp with a 10,000 rpm limiter, a loss of 1 to 6 hp from the claimed 55. The upper figures rest on that claim, not on a dyno curve. | Partly supports it | Calculated | [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-8007872385) |
| EVD014 | Custom | **Mass as drawn.** 40.5 kg from the model's volumes and assumed densities, 25% above the 32.4 kg claimed for the original in a launch report (documented). What the claimed figure includes is not recorded. On the same list of parts, without an oil cooler, the custom engine is 6.7 kg (5.6 to 7.9) heavier (calculated with assumed allowances). The owner has set no limit. The working target is 39 kg, complete and dry with the oil cooler (decision D-43, chosen by Claude and not confirmed by the owner). The forecast is above it. Parts that are not drawn are estimated to add 0.3 to 1.6 kg (assumed), which would make it about 41.3 kg. The outline has not been compared. Taken on model version `1798138273-d8d2`. | Cannot be judged yet | Calculated | [`tools/budgets/results.md`](../tools/budgets/results.md), [`model/README.md`](../model/README.md), [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-7968399105) |
| EVD015 | Custom | **Peak power.** 37 to 51 hp at 9,000 rpm. The allowance is 45 to 50 hp, taking 5 to 10 hp from the claimed 55 (documented), so the range runs from below it to above it. The cylinder model is uncalibrated. Taken on model version `1798084603-bdfc`. | Cannot be judged yet | Calculated | [`tools/cylinder/results.md`](../tools/cylinder/results.md), [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-7968399105) |

**Still needed:** A figure for response, and an acceleration calculation with the chosen flywheel.

### REQ012 Efficiency at cruising speed

> Somewhat better efficiency at cruising speed than the original.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD029 | Modified original | **Fuel at 70 mph.** About 2 to 3% less fuel than the original at the same power with the proposed 12:1 pistons and a 15/44 final drive, and about 1.5% more if the final drive stays at 15/48. Calculated from an uncalibrated cylinder model. Taken on model version `1798066010-f93a`. | Partly supports it | Calculated | [`tools/budgets/results.md`](../tools/budgets/results.md) |
| EVD028 | Custom | **Fuel at 70 mph.** About 3% more fuel than the original at the same power and gearing, because its compression is lower. A 15/44 final drive turns that into about 1% less, but would give the original 4% less. Calculated from an uncalibrated cylinder model. Taken on model version `1798084603-bdfc`. | Counts against it | Calculated | [`tools/budgets/results.md`](../tools/budgets/results.md) |

**Still needed:** A target in percent, and fuel use measured on a running engine at 70 mph (#24).

### REQ013 Bought parts where they exist

> Bought parts are used wherever they exist

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD017 | Modified original | **Sources in the parts file.** 50 of 55 lines are standard or off the shelf. Some of the parts it needs, such as the cam chain, are listed as no longer available. | Partly supports it | Documented | [`data/bom.md`](../data/bom.md) |
| EVD016 | Custom | **Sources in the parts file.** 62 of 91 lines are proposed as bought or carried over and 29 as custom. Many bought parts still have no maker's number, and none is confirmed to fit. Taken on model version `1798042194-40a8`. | Partly supports it | Assumed | [`data/bom.md`](../data/bom.md) |

**Still needed:** Makers' numbers and sizes for the parts still listed as missing in data/bom.md.

### REQ014 Original gearbox carried over

> The gearbox is carried over from the original

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD003 | Modified original | **Keeps the original cases, heads and gearbox.** By decision D-12 this option keeps the parts that carry the mounts, ports and gearbox, so its fit should not change. No part of the owner's engine has been inspected. | Partly supports it | Documented | [`docs/decisions.md`](../docs/decisions.md) |
| EVD018 | Custom | **Gearbox shaft spacing.** The mainshaft is drawn 56.3 mm from the output shaft. The original's is 55.9 mm from it, measured on the engine scan as the centre of the clutch cover, and photographs give 55.2 and 56.4 mm. The two agree within about 1 mm. No gearbox or bare case has been measured. The right output bearing is drawn at the original's size, 17 x 47 x 14 (#116). | Partly supports it | Measured | [#17](https://github.com/rjbarbour/aprilia-450/issues/17#issuecomment-7994973483) |

**Still needed:** The shaft spacing measured on an original gearbox or case (#17).

### REQ015 Realistic to manufacture

> The design is realistic to manufacture with specialist casting, machining, treatment and test services.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD019 | Custom | **Case wall thickness.** The thinnest case walls are 2.0 mm, below the 3 mm chosen for the check. No foundry or machinist has seen the design. Taken on model version `1798042194-40a8`. | Counts against it | Measured | [`model/README.md`](../model/README.md) |

**Still needed:** A casting review by a foundry, and quotations. Both are outside contact, so they need the owner.

`model/README.md` gives the model as version `1798138598-88ef`, with any exceptions. Evidence taken on another version says so, and may not describe what is there now.
