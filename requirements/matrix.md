# Requirements and their evidence

Written by `python3 tools/requirements/matrix.py` from the records beside it. Do not edit it by hand; [`README.md`](README.md) says how to change it.

Nothing here has been built or tested. No entry means that a requirement is met: the best one says only that every result so far supports it.

## Summary

| | Requirement | Modified original | Custom engine |
|---|---|---|---|
| REQ001 | Fits the frame | Partial | Mixed: some against |
| REQ002 | Connects to the rest of the bike | Partial | Partial |
| REQ003 | Stays within the original outline | **No evidence** | Evidence against |
| REQ004 | Holds 70 mph with power in reserve | Partial | Mixed: some against |
| REQ005 | Well behaved at low speed and idle | **No evidence** | Evidence against |
| REQ006 | Starts and runs dependably | **No evidence** | Mixed: some against |
| REQ007 | Service interval | **No evidence** | **No evidence** |
| REQ008 | Longer life | **No evidence** | Mixed: some against |
| REQ009 | Weight | **No evidence** | Unclear |
| REQ010 | Peak power | **No evidence** | Unclear |
| REQ011 | Power-to-weight and throttle response | **No evidence** | Unclear |
| REQ012 | Efficiency at cruising speed | **No evidence** | **No evidence** |
| REQ013 | Bought parts where they exist | Partial | Partial |
| REQ014 | Original gearbox carried over | Partial | Evidence against |
| REQ015 | Realistic to manufacture | **No evidence** | Evidence against |

## No evidence yet

- **Modified original**, 10 of 15: Stays within the original outline; Well behaved at low speed and idle; Starts and runs dependably; Service interval; Longer life; Weight; Peak power; Power-to-weight and throttle response; Efficiency at cruising speed; Realistic to manufacture.
- **Custom**, 2 of 15: Service interval; Efficiency at cruising speed.

## Each requirement

### REQ001 Fits the frame

> The engine bolts into the standard frame in place of the original

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD003 | Modified original | **Keeps the original cases, heads and gearbox.** By decision D-12 this option keeps the parts that carry the mounts, ports and gearbox, so its fit should not change. No part of the owner's engine has been inspected. | Partly supports it | Documented | [`docs/decisions.md`](../docs/decisions.md) |
| EVD001 | Custom | **Mounts, shafts and port faces against the engine scan.** All 50 figures agree with the agreed interface within 0.5 mm. That interface was measured on an SXV 550 scan and is not confirmed on an RXV 450. Coolant and oil unions are not compared. | Partly supports it | Calculated | [`tools/interface/README.md`](../tools/interface/README.md) |
| EVD002 | Custom | **Clearance to the frame and front tyre.** The cases overlap the lower frame beam by up to 8 mm (measured on scans). The front tyre reaches the front valve cover at about 265 mm of 298 mm fork travel (calculated). Smaller gaps are inside the 4 mm line-up error. Taken on model version `1798038305-8256`. | Counts against it | Measured | [#60](https://github.com/rjbarbour/aprilia-450/issues/60#issuecomment-7995344104) |

**Still needed:** Tape checks of the mounts on the RXV 450 (#2), and the custom engine reshaped where it overlaps the frame and tyre (#60).

### REQ002 Connects to the rest of the bike

> connects to the original intake, exhaust, cooling, oil and final-drive positions

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD003 | Modified original | **Keeps the original cases, heads and gearbox.** By decision D-12 this option keeps the parts that carry the mounts, ports and gearbox, so its fit should not change. No part of the owner's engine has been inspected. | Partly supports it | Documented | [`docs/decisions.md`](../docs/decisions.md) |
| EVD001 | Custom | **Mounts, shafts and port faces against the engine scan.** All 50 figures agree with the agreed interface within 0.5 mm. That interface was measured on an SXV 550 scan and is not confirmed on an RXV 450. Coolant and oil unions are not compared. | Partly supports it | Calculated | [`tools/interface/README.md`](../tools/interface/README.md) |

**Still needed:** Positions of the coolant and oil unions on the original, which are not in the reference data, and the chain line (#2).

### REQ003 Stays within the original outline

> Mass and envelope do not grow beyond the original without a recorded decision.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD016 | Custom | **Mass growth has no recorded decision.** The model is 36.6 kg against a claimed 32.4 kg for the original (documented), and docs/decisions.md records no decision to accept it. The outline has not been compared. | Counts against it | Calculated | [`model/README.md`](../model/README.md) |

**Still needed:** The original engine's outline compared with the custom one, from the engine scan.

### REQ004 Holds 70 mph with power in reserve

> It holds 70 mph on a dual carriageway for tens of minutes with acceleration in reserve

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD005 | Modified original | **Power at 70 mph.** Full throttle gives 33 to 49 hp at 7,600 rpm, against about 18 hp needed to hold 70 mph. The upper figure is set to match a claimed power, not a measurement. | Partly supports it | Calculated | [`tools/cylinder/results.md`](../tools/cylinder/results.md) |
| EVD004 | Custom | **Power at 70 mph.** Full throttle gives 36 to 48 hp at 7,600 rpm, against about 18 hp needed to hold 70 mph. The cylinder model is uncalibrated. Nothing here covers heat over tens of minutes. Taken on model version `1798033873-c4ae`. | Partly supports it | Calculated | [`tools/cylinder/results.md`](../tools/cylinder/results.md) |
| EVD006 | Custom | **Engine speed at 70 mph on standard gearing.** 70 mph is about 7,500 to 7,800 rpm in top gear, 83% to 87% of the 9,000 rpm ceiling now in the model. A taller final drive is proposed but not chosen. | Counts against it | Calculated | [#8](https://github.com/rjbarbour/aprilia-450/issues/8) |

**Still needed:** A heat balance at 70 mph: heat from the engine against what the radiators and oil can carry (#60). A gearing choice (#8, #75).

### REQ005 Well behaved at low speed and idle

> is well behaved at low speed and at idle once on the lanes.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD007 | Custom | **Flywheel energy at 2,000 rpm.** One firing at 2,000 rpm carries more energy than the crank, rotor and gears store (0.00475 kg m²), so slow running needs work before the inertia is settled. Taken on model version `1798033873-c4ae`. | Counts against it | Calculated | [#12](https://github.com/rjbarbour/aprilia-450/issues/12#issuecomment-7996373634) |

**Still needed:** A calculation of speed variation at idle and low speed, with the flywheel chosen (#12, #77), and of the effect of valve overlap (#11).

### REQ006 Starts and runs dependably

> It starts and runs dependably.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD008 | Custom | **Moving parts clear each other in the model.** No overlaps at the drawn pose or in the quick motion check. Valve to piston is 2.04 mm inlet and 2.52 mm exhaust, with rigid valve gear. The least piston skirt to case gap is 1.12 mm. | Partly supports it | Measured | [`model/README.md`](../model/README.md) |
| EVD009 | Custom | **Crank chamber vent and main bearing oil feed.** The vent to the gearbox would choke, and the left main bearing is fed 9° to 17° from its heaviest load. Neither has been redrawn. | Counts against it | Calculated | [#13](https://github.com/rjbarbour/aprilia-450/issues/13) |
| EVD011 | Custom | **Crank balance.** The crank as drawn has 31% of the best counterweight, and shakes with 21.2 kN at 9,000 rpm against 4.2 kN at best. Options are on the issue, waiting for a choice. Taken on model version `1798033873-c4ae`. | Counts against it | Calculated | [#12](https://github.com/rjbarbour/aprilia-450/issues/12#issuecomment-7997607639) |

**Still needed:** A failure-mode list traced to checks (#60), the failure record of the original (#5), and a starting torque calculation.

### REQ007 Service interval

> Service intervals about halfway between the RXV's and a Honda CRF300L's.

Quoted from [`INTENT.md`](../INTENT.md).

**Still needed:** A figure for the target, Aprilia's own schedule, and an oil life estimate (#13, #76). Only running an engine can confirm an interval.

### REQ008 Longer life

> in exchange for longer life

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD009 | Custom | **Crank chamber vent and main bearing oil feed.** The vent to the gearbox would choke, and the left main bearing is fed 9° to 17° from its heaviest load. Neither has been redrawn. | Counts against it | Calculated | [#13](https://github.com/rjbarbour/aprilia-450/issues/13) |
| EVD010 | Custom | **Rod and cap stress.** Rod and cap pass at 9,000 rpm (factors 1.77 and 1.84 against 1.5) and fail at 10,500 rpm. The steel and the allowable stress are assumed. Bolts and threads are not tested. Taken on model version `1797979430-1568`. | Partly supports it | Calculated | [`model/checks/results-1797979430-1568/criteria.md`](../model/checks/results-1797979430-1568/criteria.md) |
| EVD011 | Custom | **Crank balance.** The crank as drawn has 31% of the best counterweight, and shakes with 21.2 kN at 9,000 rpm against 4.2 kN at best. Options are on the issue, waiting for a choice. Taken on model version `1798033873-c4ae`. | Counts against it | Calculated | [#12](https://github.com/rjbarbour/aprilia-450/issues/12#issuecomment-7997607639) |
| EVD012 | Custom | **Main bearing walls.** With the second bearing wall, bearing tilt falls from 45 to 6 µm and most of the wall passes. The notch ends read 0.99 to 1.25 against an assumed target of 1.5. The change is in pull request 71, not yet in model/. Taken on model version `1798043944-db66`. | Counts against it | Calculated | [#14](https://github.com/rjbarbour/aprilia-450/issues/14#issuecomment-8000645260) |
| EVD013 | Custom | **Inlet cam lift curve.** The valve seats at 0.32 m/s at 9,000 rpm against 1.01 m/s for the first lobe. The valve gear is taken as rigid and the valve spring is not designed. Taken on model version `1798038162-7e1d`. | Partly supports it | Calculated | [`tools/cam/results.md`](../tools/cam/results.md) |

**Still needed:** A target figure for rebuild life, oil film calculations for the rod and main bearings, a crank stress test (#12), and fatigue data for the casting (#14).

### REQ009 Weight

> It may be heavier than the original, but not by much.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD014 | Custom | **Mass as drawn.** 36.6 kg from the model's volumes and assumed densities, against a claimed 32.4 kg for the original (documented): 13% more. No limit is set, so it cannot be judged. | Cannot be judged yet | Calculated | [`model/README.md`](../model/README.md) |

**Still needed:** A limit in kilograms, and the owner's engine weighed.

### REQ010 Peak power

> Peak power may fall by 5 to 10 hp, about 15%

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD015 | Custom | **Peak power.** 40 to 53 hp at 9,000 rpm. The allowance is 45 to 50 hp, taking 5 to 10 hp from the claimed 55, so the range runs from below it to above it. The cylinder model is uncalibrated. Taken on model version `1798033873-c4ae`. | Cannot be judged yet | Calculated | [`tools/cylinder/results.md`](../tools/cylinder/results.md) |

**Still needed:** A dyno curve of an RXV 450, or a cylinder model that includes pipe tuning (#57).

### REQ011 Power-to-weight and throttle response

> Good power-to-weight ratio and quick response to the throttle

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD014 | Custom | **Mass as drawn.** 36.6 kg from the model's volumes and assumed densities, against a claimed 32.4 kg for the original (documented): 13% more. No limit is set, so it cannot be judged. | Cannot be judged yet | Calculated | [`model/README.md`](../model/README.md) |
| EVD015 | Custom | **Peak power.** 40 to 53 hp at 9,000 rpm. The allowance is 45 to 50 hp, taking 5 to 10 hp from the claimed 55, so the range runs from below it to above it. The cylinder model is uncalibrated. Taken on model version `1798033873-c4ae`. | Cannot be judged yet | Calculated | [`tools/cylinder/results.md`](../tools/cylinder/results.md) |

**Still needed:** A figure for response, and an acceleration calculation with the chosen flywheel.

### REQ012 Efficiency at cruising speed

> Somewhat better efficiency at cruising speed than the original.

Quoted from [`INTENT.md`](../INTENT.md).

**Still needed:** Fuel use at 70 mph for each engine at the same power, from the cylinder model.

### REQ013 Bought parts where they exist

> Bought parts are used wherever they exist

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD018 | Modified original | **Sources in the parts file.** 50 of 55 lines are standard or off the shelf. Some of the parts it needs, such as the cam chain, are listed as no longer available. | Partly supports it | Documented | [`data/bom.md`](../data/bom.md) |
| EVD017 | Custom | **Sources in the parts file.** 62 of 91 lines are proposed as bought or carried over and 29 as custom. Many bought parts still have no maker's number, and none is confirmed to fit. | Partly supports it | Assumed | [`data/bom.md`](../data/bom.md) |

**Still needed:** Makers' numbers and sizes for the parts still listed as missing in data/bom.md.

### REQ014 Original gearbox carried over

> The gearbox is carried over from the original

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD003 | Modified original | **Keeps the original cases, heads and gearbox.** By decision D-12 this option keeps the parts that carry the mounts, ports and gearbox, so its fit should not change. No part of the owner's engine has been inspected. | Partly supports it | Documented | [`docs/decisions.md`](../docs/decisions.md) |
| EVD019 | Custom | **Gearbox shaft spacing.** The mainshaft is drawn 56.3 mm from the output shaft. The original gears need 53.75 mm (module inferred), and a photograph gives 53.6 mm. | Counts against it | Calculated | [#17](https://github.com/rjbarbour/aprilia-450/issues/17#issuecomment-7994973483) |

**Still needed:** The shaft spacing measured on an original gearbox or case (#17).

### REQ015 Realistic to manufacture

> The design is realistic to manufacture with specialist casting, machining, treatment and test services.

Quoted from [`INTENT.md`](../INTENT.md).

| | Engine | Evidence | Result | Status | Source |
|---|---|---|---|---|---|
| EVD020 | Custom | **Case wall thickness.** The thinnest case walls are 2.0 mm, below the 3 mm chosen for the check. No foundry or machinist has seen the design. | Counts against it | Measured | [`model/README.md`](../model/README.md) |

**Still needed:** A casting review by a foundry, and quotations. Both are outside contact, so they need the owner.

The model in `model/` is version `1798042194-40a8`. Evidence taken on another version says so, and may not describe this one.
