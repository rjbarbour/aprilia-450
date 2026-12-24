# Validation plan

What simulation, tests on parts, a running original engine, a dyno and a qualified engine designer would still have to prove before either engine could be trusted, and which measurement replaces which assumption. Written 2026-12-23 for issue #24.

It covers the modified original and the custom engine. It lists what has to be shown, not who does it or when: tasks stay in GitHub Issues. Building and running an engine is outside this project unless the owner extends it ([`INTENT.md`](../INTENT.md), section 7), so most of this is written for whoever takes the design further.

## 1. Main points

1. **Nothing about either engine has been measured on hardware.** Nearly every load, heat and life figure rests on a cylinder model that has never been compared with a real engine.
2. **The cheapest useful step is to measure a running original engine.** Eight measurements (section 3) would replace the assumptions behind most figures for both engines. Three of them (M3, M6 and M7) need only temperature probes, a clamp meter and a scale.
3. **Simulation can rule a design out. It can't show that one will last.** Wear, sealing, casting quality and assembly are known only from running engines.
4. **The two engines need different amounts of proof.** The modified original changes a few parts in an engine with a service record, so its tests centre on those parts. The custom engine has to prove everything outside its carried-over gearbox.
5. **The rebuild life can't be proved yet, because no figure is set.** Section 6 proposes one way to state and test it.

## 2. How each item is written

An item has a claim, the method that would show it, a limit to judge it by, and the assumption it replaces. Every limit is marked:

- **documented:** from Aprilia or a published source;
- **project:** already used in this repository, and assumed there;
- **proposed:** drafted here, for a qualified designer to confirm or replace.

The durations, speeds and loads that describe how a test is run are proposed here too, unless marked otherwise.

"Both", "Mod" and "Cust" say which engine an item applies to.

## 3. Measure on a running original engine

These need no new parts. They apply to both engines because both are calculated from the same model.

| Id | Measure | Replaces | How good it has to be |
|---|---|---|---|
| M1 | Cylinder pressure against crank angle, at three speeds from 3,000 rpm upward, at full and part throttle | Burn rate, heat loss and friction in `tools/cylinder`. These set the loads on the piston, rod, crank, bearings and case | Crank position correct to 0.1°: an error of 1° shifts the mean pressure by 3 to 10% (documented, [1]) |
| M2 | Power and torque against speed on a dyno | The claimed power that sets the "raised inlet" loads. Published test figures are lower than the claim, so those loads may be too severe (#29) | Corrected to a stated standard, ISO 4106 for motorcycles [2] |
| M3 | Oil temperature in the tank and coolant temperature at the radiators, at a steady 70 mph and in slow running | The assumed 110 °C oil and 90 °C coolant. It shows whether the original gets rid of its oil heat, not how much heat that is | Held until steady, 20 minutes or more (proposed) |
| M4 | Fuel used at a steady 70 mph | The fuel figures for both engines (`tools/budgets`) | Measured by weight over 30 minutes or more (proposed) |
| M5 | Oil pressure at the main gallery, and oil flow in two places, against speed, hot and cold | Pump output, which is undocumented. Pressure alone does not give it, because the relief valve returns some of the flow | A gauge at the gallery; a flow meter in the scavenge return to the tank for what the engine uses; the pump alone on a bench, at the measured pressures and speeds, for its total delivery |
| M6 | Generator current at idle and at speed, with the lights and fan on | The electrical account, which may not close at idle (#60) | Clamp meter |
| M7 | Weight of the engine, with a list of what is on it | The claimed 32.4 kg (documented, launch report quoted in [the reference data](reference/engine-reference-data.md), section 13). What it includes is unknown | Within 0.2 kg (proposed) |
| M8 | Heat carried by the coolant and by the oil, on the dyno at the 70 mph load and at full power | The assumed split of heat between coolant, oil and exhaust (#13), and the oil heat that has no route in the custom engine (#60) | For each fluid: flow from a meter in the line, times its heat capacity, times the temperature change between the engine's outlet and inlet. The sum of power, coolant, oil and exhaust heat agrees with the fuel's energy within 10% (proposed) |

Then rerun the cylinder model with M1 and M2. Until the model matches both, treat every stress and bearing figure as a comparison between designs, not a prediction. A match within 5% on mean pressure and peak pressure is proposed.

If the model can't be made to match, the loads on every part have to be worked out again before any part is ordered.

## 4. Show by simulation

These come after section 3 where they can, because better inputs matter more than a finer model. The present state is on the issue named.

| Id | Engine | Claim to show | Method | Limit | State on 2026-12-23 |
|---|---|---|---|---|---|
| S1 | Both | Torque suits slow lanes and 70 mph | One-dimensional gas flow with the real intake and exhaust lengths | Beats or matches the original below 6,000 rpm (proposed) | Not started. Pipe dimensions missing |
| S2 | Both | The mixture does not knock on pump fuel | Knock model fitted to M1 | No knock at full load with the hottest expected intake air (proposed) | First estimate made, not fitted to M1 ([`tools/airflow`](../tools/airflow/README.md#knock-margin), #197) |
| S3 | Cust | Crank fatigue at the crankpin and drillings | Stress over the whole cycle, two mesh sizes | 1.5 (project) | Being redrawn, #13 |
| S4 | Cust | Case walls round the main bearings | As S3, with the casting strength from B1 | 1.5 (project) | Lowest 1.11 at the raised inlet loads (calculated from assumed strengths, [`model/README.md`](../model/README.md)) |
| S5 | Cust | Mounts and output bearing under chain pull | Stress with about 6.0 kN of chain pull (calculated from an assumed limit of tyre grip, [`tools/budgets/results.md`](../tools/budgets/results.md)), and a shock case the designer sets | 1.5 (project) | Being solved, #14 |
| S6 | Both | The crank's twisting frequencies stay clear of the firing pulses | Mass and spring model, including the rotor, the primary gear and any added flywheel | No resonance in the working range, or its stress shown to be low (proposed) | Custom only: a resonance near 8,280 rpm; the shaft has a fatigue factor of about 2.0 and the rotor's taper joint is marginal (calculated on assumed damping and strengths, [`tools/cranktrain`](../tools/cranktrain/twist.md)). Not started for the modified engine |
| S7 | Cust | Main and rod bearing films | Bearing model with a flexible housing and tilt | Least film above the combined roughness of shaft and shell; the designer sets it | Rigid model only: least film 1.0 µm as drawn and 2.0 to 2.2 µm proposed, at 3,000 rpm (calculated from an assumed oil viscosity, [#13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-8011854075)). It leaves out the bearing's 5.3 µm tilt (calculated, [`model/README.md`](../model/README.md)) |
| S8 | Both | Valve gear follows the cam | Flexible valve gear model up to 10% over the rev limit | No loss of contact, no spring coils touching (proposed) | Rigid sums only |
| S9 | Both | Piston crown, pin bosses and ring lands | Heat and stress together | 1.5 on fatigue (project) and the alloy's strength at temperature | Not started. The original's early pistons broke here |
| S10 | Cust | Head temperature between the valve seats, and coolant flow | Coolant flow and heat model of the real jackets | Set by the head alloy; no boiling (proposed) | A conduction model of the custom head gives 209 to 368 °C between the exhaust valves at 70 mph (calculated on assumed heat, not calibrated, [`headwater.txt`](../model/checks/results-1798084603-bdfc/headwater.txt)). Coolant flow is not modelled |
| S11 | Cust | Case, head and barrel joints stay clamped | Bolted-joint sums, then stress with heat | No joint opens at peak pressure, hot or cold (proposed) | Not started |
| S12 | Cust | Oil reaches every bearing, and drains back when tilted | Pipe network sums; then tank and well at steep angles | Pressure at each bearing above the designer's minimum | Route not settled, #13 |

## 5. Test parts on the bench

Each is cheaper to fail here than in an engine.

| Id | Engine | Test | What it proves | Passes if |
|---|---|---|---|---|
| B1 | Cust | Strength bars cut from a trial casting, and a CT scan of the first case and head | The strengths assumed in S4 and S10 | Measured fatigue strength is at least the value assumed |
| B2 | Both | Pressure-test water jackets and oil galleries, cold and hot | Case joint and gallery seals. The original's commonest reported failure starts here | No loss of pressure, and no path between oil and coolant |
| B3 | Both | Rod bolt stretch against torque, with the chosen lubricant, tightened several times | Clamp load on the rod | Scatter small enough that the lowest clamp load still holds the cap (designer sets it) |
| B4 | Cust | Rods pulled and pushed to a set number of cycles | Fatigue strength of the titanium rod and its threads, assumed in the rod checks on #12 | No crack after the test load, which stands above the working load by a margin the designer sets |
| B5 | Both | Flow bench on the head | Flow coefficients in the cylinder model | Within 5% of the values used (proposed) |
| B6 | Both | Head turned by a motor at up to 10% over the rev limit | S8, and wear of lobes, buckets and rocker | No float; no flaking after 20 hours (proposed) |
| B7 | Cust | Oil pump, relief valve, filter bypass and drains with hot oil on a tilting rig | S12 | Feed holds at the steepest lane angle the owner expects, and the crank chamber stays clear |
| B8 | Both | Crank balance, and weight of each piston and rod | The balance sums | Within the values in `tools/cranktrain` |
| B9 | Cust | Gearbox and clutch turned under load before the engine runs | Shaft centres, seals between the two oils, clutch torque | Tooth contact pattern accepted by the designer; no oil passes either way |

## 6. Run it on a dyno

In this order. Each step has to pass before the next.

| Id | Step | Watch for | Passes if |
|---|---|---|---|
| D1 | Turn the engine with a motor, plugs out, then in | Oil pressure, leaks, timing, noise | Pressure at every tapping before any fuel is used |
| D2 | First start and idle, short runs | Oil and coolant temperature, metal in the filter | Steady temperatures; clean filter |
| D3 | Run in, then strip and measure | Contact marks on shells, pistons, lobes and gears | Even contact; wear inside the limits in [the reference data](reference/engine-reference-data.md), section 9, where the part is the same |
| D4 | Map fuel and ignition from low load upward, with knock and cylinder pressure measured | Peak pressure against the design load | Peak pressure at or below the load used in S3 and S4. If it is above, stop and repeat them |
| D5 | Full-throttle sweep from 3,000 rpm to the rev limit, corrected to the same standard as M2 | Peak power and torque, and where they fall | Greatest power is no more than 5 to 10 hp, about 15%, below the greatest measured in M2 (owner's requirement) |
| D6 | Fuel used at the 70 mph load | Fuel by weight, at the engine speed the chosen gearing gives | Less than M4, at the same power at the wheel |
| D7 | Heat: one hour at the 70 mph load, then the slow-running load with only the fan | Oil and coolant temperature | Both steady, inside the oil maker's limit, and warm enough in slow running to drive fuel and water out of the oil |
| D8 | Low speed: idle, snap throttle, slow pulls from 2,000 rpm | Stalling and speed swing | No stall in 50 snaps (proposed); the owner judges the feel on the bike |
| D9 | Rev limiter held on, no load | Overshoot | Never passes the speed the rods and valve gear were tested to |
| D10 | Endurance, section 7 | Everything above | Section 7 |

The modified original can skip D1's motoring if its lower end has not been opened, and needs D3 only for the parts that changed.

## 7. Service interval and rebuild life

**What is wanted.** Intervals about halfway between the RXV's and a Honda CRF300L's (owner). No figure is set for rebuild life. Aprilia asks for new pistons and rings at 9,000 km on the restricted road version, 90 hours for hobby sport and 75 hours in competition (documented; reference data, section 8).

**What a test can show.** A published test code for motorcycle engines runs 60 hours for reliability and 100 hours for durability (documented, [3], read from an extract). One engine passing 100 hours shows that nothing fails early. It doesn't prove a life, because owners' reports of the original run from 15 to about 600 hours (recalled by owners, [failure record](reference/failure-record.md)). That spread is wider than one test can see.

**Two targets are needed.** The crank, rods and cases are meant to outlast several rebuilds. The draft design basis (#8) judges them against 500 hours (assumed), which only fatigue sums and part tests can address. The wearing parts set the rebuild.

**Proposed way to state the rebuild target:** the hours at the owner's own mix of road and lanes after which every wearing part is still inside its limit. Proposed first figure: 150 hours before the pistons are changed. That is about 1.7 times Aprilia's hobby figure and rests on nothing but judgement (assumed). The owner sets it.

**Proposed test:**

1. Record speed, throttle and temperature on the owner's normal rides, and build the test cycle from that record.
2. Run 100 hours: about 60 at the road load, 30 on the lane cycle and 10 at full power, with a cold start every 10 hours.
3. Every 10 hours, send an oil sample for metals, water and thickness, and record compression, leakage and valve clearance.
4. Strip and measure. Extend the wear seen to 150 hours. Continue the test if any part would run out before then.
5. Repeat on a second engine before anyone else relies on the result.

The oil change interval follows from step 3: extend it only while thickness and metals stay inside the oil maker's limits.

**Stop the test** on falling oil pressure, rising metal in the oil, coolant in the oil, a new noise, or crankcase pressure that rises from one check to the next.

## 8. What needs a qualified engine designer

A calculation or a test can't settle these. Each needs judgement by someone who has taken engines to production.

1. Confirm or replace every limit marked "project" or "proposed" here, above all the 1.5 fatigue factor on cast aluminium and titanium.
2. Set the load cases that nothing here covers: a missed gear, landing with the throttle open, a fall, a cold start at -10 °C, a rider who holds it on the limiter.
3. Set tolerances and surface finishes. No part carries any.
4. Accept the castings: alloy, treatment, draft, cores and inspection.
5. Accept the bearing shells, rings, seals and coatings, with their makers.
6. Decide whether titanium rods are right for an engine meant to have a long life.
7. Set guarding, containment and stop controls for the first run. Nobody should stand in line with the crank.
8. Sign the design off for a first run. Nothing in this repository does that.

## 9. Which item answers which requirement

| Requirement ([matrix](../requirements/matrix.md)) | Shown by |
|---|---|
| REQ001, REQ002: fits the frame and connections | Tape checks on the bike (#2), then a trial fit |
| REQ003: stays within the original outline | Comparison with the engine scan; no test needed |
| REQ004: holds 70 mph with power in reserve | M2, M3, M8, S1, D5, D7 |
| REQ005: well behaved at low speed and idle | S1, S6, D8 |
| REQ006: starts and runs dependably | B2, B7, D1, D2, D10 |
| REQ007: service interval | D10 with oil samples |
| REQ008: longer life | S3 to S9, B1 to B6, D3, D10 |
| REQ009: weight | M7, then the new engine on the same scale |
| REQ010: peak power within 5 to 10 hp of the original | M2, D5 |
| REQ011: quick response | S6, D8 |
| REQ012: better efficiency at cruise | M4, D6 |
| REQ013: bought parts where they exist | The parts file; no test needed |
| REQ014: carried-over gearbox | B9, D3 |
| REQ015: realistic to make | B1, and a foundry's and machinist's review |

The failure modes these items have to cover are in [the integration review on issue #60](https://github.com/rjbarbour/aprilia-450/issues/60#issuecomment-8013058137).

## 10. Limits of this plan

- Claude wrote it from general practice and the project's own findings. No engine designer has reviewed it.
- The oil items (M5, S7, S12, B7) will change when #13 settles the oil route. The frame items wait for #2.
- It gives no costs. None has been quoted.

## 11. Sources

1. P. Tunestål, "TDC Offset Estimation from Motored Cylinder Pressure Data based on Heat Release Shaping", *Oil & Gas Science and Technology* 66 (2011), no. 4, which cites the 3 to 10% from an earlier work, https://ogst.ifpenergiesnouvelles.fr/articles/ogst/pdf/2011/04/ogst110021.pdf (read in summary, 2026-12-23).
2. ISO 4106:2026, Motorcycles, engine test code, net power, https://webstore.ansi.org/preview-pages/ISO/preview_ISO+4106-2026.pdf (preview only; its accuracy limits were not read).
3. GB/T 5363-2025, motorcycle engine bench tests, English extract, https://www.chinesestandard.net/PDF-EN/GBT5363-2025EN-P10P-H8370H-201620.pdf (extract only; its load tables and pass limits were not read).
