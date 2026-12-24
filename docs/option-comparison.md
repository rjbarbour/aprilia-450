# Comparison of the three engine options

This document compares three ways to rework or replace the engine of the owner's Aprilia RXV 450, and recommends which one to work on first. It is a provisional comparison for issue #7, dated 2026-12-23 and updated on 2026-12-24 with the owner's account of the existing engine, a corrected gearbox measurement, and new power estimates. The owner makes the choice ([`INTENT.md`](../INTENT.md), section 6), and the choice is recorded under issue #30.

**Recommendation:** start by reworking the original engine (option 1). Treat fitting new internal parts (option 2) as the second stage of the same work. Keep the custom engine (option 3) as a design study, and as the fallback if the original engine cannot be saved. Nothing found so far rules out any of the three options.

- **Why options 1 and 2 score higher:** they already fit the motorcycle and they cost far less. They do not score higher on dependability or on service interval. All three options have the same score on both.
- **What the owner's account changes:** a specialist has rebuilt the engine and repaired its crank, and seals the case joint with a proven technique (recalled by the owner, 2026-12-24). This removes the two main doubts about options 1 and 2.
- **What could still overturn the recommendation:** the engine cranks but does not start, and the cause has not been found. The owner suspects an electrical fault. If the cause were in the original engine and could not be cured, the case for options 1 and 2 would be much weaker.
- **Why the result is provisional:** the owner's account has not been checked against the specialist's records, and this project has no measurement of the engine. The [evidence review](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225) (#29) found that the evidence is good enough for provisional scores, but not for the final choice. This comparison includes the findings of that review.

## 1. The three options

| Option | What it is |
|---|---|
| 1. Reworked original | The original cases, crank, heads and gearbox are kept. They are resealed and rebuilt with standard or bought parts. The rev limit, the sprockets and the quantity of oil may change. No internal part is newly designed. |
| 2. New internals in the original cases | This is option 1 with newly made internal parts. The first are pistons that give a 12:1 compression ratio. New springs, rods or a crank follow only if they are needed. The original cases, heads and gearbox are kept. |
| 3. Custom engine | This is the engine drawn in [`model/`](../model/README.md). It has new cases, crank, barrels and heads, and it uses the original gearbox. `INTENT.md` calls this option the "clean-sheet replacement". |

The draft specification of the modified engine (decision [D-15](decisions.md)) covers parts of both option 1 and option 2. If the original pistons are sound and of the later type, the work starts as option 1 ([D-18](decisions.md) rules out reusing the early type). It becomes option 2 when the new pistons are fitted.

### What the owner reports about the existing engine

The owner gave this account on 2026-12-24. All of it is recalled.

- An oil leak or a lack of maintenance damaged the crank and the big end. Metal was lost from the crank.
- The specialist who rebuilt the engine had metal sprayed back onto the crank and had the crank ground to its specified size.
- The specialist has a proven technique for sealing the joint between the case halves, and uses it on every engine serviced. The owner regards this fault as solved and does not want it treated as a risk. The other known rebuilder can also cure it.
- The engine now cranks but does not start. It may be firing on one cylinder. The same symptoms have come back before: the engine worked when it returned from the specialist, ran for a few months and then stopped again.
- The owner thinks that the cause is probably electrical, such as a ground or a contact. This has not been confirmed.

## 2. Rules for excluding an option

The rules in this section and the scoring method in section 3 were written before any option was scored. However, Claude had already read the evidence when writing them, so the rules are not blind. To limit that bias, each rule comes from `INTENT.md` or from a recorded decision. Where neither source gives a figure, the table says so.

An option is excluded only when both of these statements are true:

- The evidence against it is measured, documented, or calculated from inputs that have been confirmed on a real part.
- No change that stays within the option would cure the problem.

If either statement is not true, the result is "open", and the comparison says what would settle it.

| Rule | An option is excluded if | Source of the rule |
|---|---|---|
| K1. Fit in the frame | It cannot be fitted on the three frame mounts, with the output shaft in line, without altering the frame. It is also excluded if it must touch the frame or the front tyre. | `INTENT.md`: bolts into the standard frame |
| K2. Supply of essential parts | It needs a part that cannot be bought, repaired or made. | `INTENT.md`: realistic to manufacture. Decision D-12: the condition for reversing it |
| K3. Strength | A main part (cases, crank, rods or pistons) stays below its strength or fatigue target at that option's own rev limit and cylinder pressure. | `INTENT.md`: starts and runs dependably |
| K4. Sustained road speed | It cannot hold 70 mph for 30 minutes with power in reserve and with steady oil and coolant temperatures. The 30 minutes is assumed, because the owner said "tens of minutes". | `INTENT.md`: use |
| K5. Oil change interval | Its oil change interval cannot be made longer than the interval that Aprilia published for the original engine in the same use. | `INTENT.md`: service intervals. This rule sets a minimum. The aim is an interval about halfway to that of a Honda CRF300L, and no figure has been agreed |
| K6. Peak power | Its peak power cannot reach 45 hp. That is the claimed 55 hp less the 10 hp that the owner accepts losing. | `INTENT.md`: peak power |
| K7. Known failures of the original engine | One of the failures that wrecks the original engine remains likely in this option, and that failure can be neither prevented nor found by inspection before it does harm. | `INTENT.md`: starts and runs dependably |
| K8. Original gearbox | The original gearbox cannot be used in it. | `INTENT.md`: gearbox carried over |
| K9. Quotation | No specialist will quote for the work it needs, or the quotation is more than the owner will spend. The owner has not set a limit. | `INTENT.md`: realistic to manufacture; cost |

**Note on rule K6, added after scoring.** The evidence review found lower published power figures for the RXV 450. Two MOTORRAD data tables give about 52 PS, which is 51.3 hp (documented, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)). If that figure replaced the claimed 55 hp, the threshold would be about 41 hp. The rule keeps the 45 hp that was set before scoring, and section 4 compares each option with both figures. No result changes with the figure used.

There is no rule for mass, because the owner has not set a figure. Mass is scored instead.

## 3. Scoring method

Each option gets a score for each outcome that the project wants:

| Score | Meaning |
|---|---|
| 0 | The evidence counts against the option meeting this outcome |
| 1 | It is doubtful that the option meets this outcome, or the option needs a change that has not been worked out |
| 2 | The option is likely to meet this outcome, but something still has to be confirmed |
| 3 | The option meets this outcome on present evidence |

Each score also has a range. The range shows how far the score could move when the missing evidence arrives. The scores are judgements, and section 5 gives the evidence behind each one.

Claude chose these weights from the emphasis in `INTENT.md`:

- **Weight 3:** fit in the frame, use on road and lane, dependability, and service interval. These four outcomes are the purpose of the project.
- **Weight 2:** realistic to manufacture, cost, and risk of ending without a running engine.
- **Weight 1:** mass, peak power, power-to-weight and response, cruising efficiency, bought parts, and gearbox carried over.

To calculate an option's total, each score is multiplied by its weight and the results are added. The total is shown as a percentage of the highest total possible. Two checks follow. The first asks whether the order of the options changes when all the weights are equal. The second asks whether it changes when each option takes the end of its range that suits it least. A high total cannot save an option that section 2 excludes.

## 4. Results of the exclusion rules

No rule excludes any option on present evidence.

- **Clear** means that no evidence against the option was found.
- **Open** means that the rule could still exclude the option.

| Rule | 1. Reworked original | 2. New internals in the original cases | 3. Custom engine |
|---|---|---|---|
| K1. Fit in the frame | Clear | Clear | Open |
| K2. Supply of essential parts | Clear, on the owner's account | Clear, on the owner's account | Open, for the gearbox only |
| K3. Strength | Open | Open | Open |
| K4. Sustained road speed | Open | Open | Open |
| K5. Oil change interval | Open | Open | Open |
| K6. Peak power | Open | Open | Open |
| K7. Known failures of the original engine | Clear, on the owner's account | Clear, on the owner's account | Open |
| K8. Original gearbox | Clear | Clear | Open |
| K9. Quotation | Open | Open | Open |

Before the owner's account, rules K2 and K7 were open for options 1 and 2. The custom engine does not remove the need for an original engine, because it still takes its gearbox from one.

Some of the calculations below use a **raised inlet pressure**. The cylinder model leaves out the tuning effect of the intake and exhaust pipes. To stand in for that effect, the model raises the inlet pressure until the original engine makes its claimed power. It applies the same rise at every engine speed, so the loads it gives are an upper estimate ([cylinder model results](../tools/cylinder/results.md)).

### K1. Fit in the frame

- **Options 1 and 2 (clear).** Both keep the original parts that carry the mounts and the output shaft (D-12).
- **Option 3 (open).** As drawn, the engine touches the motorcycle in two places:
  - The cases overlap the lower frame beam by up to 8 mm (measured on scans).
  - The front tyre reaches the valve cover at about 265 mm of the fork's 298 mm of travel (calculated).

  A reshaped case and a reshaped cover would clear both places on paper, by 1 to 7 mm. These new shapes have not been adopted. They make the lower mount thinner, and the strength of the thinner mount has not been checked ([#60](https://github.com/rjbarbour/aprilia-450/issues/60)).

### K2. Supply of essential parts

- **Option 1 (clear, on the owner's account).** The engine has been rebuilt with its crank repaired, so it does not need another set of cases or another crank now. A later failure would be harder to repair, because new parts are scarce. One dealer lists the RXV 450 cases, crank, heads and both gearbox shafts as no longer available (documented, [`data/bom.md`](../data/bom.md)). Two other dealers list the pair of cases for the RXV 550 for sale. It has not been confirmed that they have the cases in stock, or that RXV 450 parts fit them ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)).
- **Option 2 (clear, on the owner's account).** The position is the same as in option 1. A new crank could also be made if one were ever needed.
- **Option 3 (open).** The only essential part in doubt is the gearbox, because it too comes from the original engine.

### K3. Strength

- **Option 1 (open).** No stress check of the original parts exists. The crank has been built up with sprayed metal and reground, and the owner reports no further problem with it. The specialist's record of its final size has not been seen.
  - Lowering the rev limit from 11,500 to 10,000 rpm cuts the inertia load to 76% of its former value.
  - The lower rev limit does not reduce the largest load on the rod bearings, because that load occurs at 3,000 rpm. It is calculated as 36 kN ([modified engine results](../tools/modified/results.md)).
  - The 36 kN figure is too high. It was calculated with the raised inlet pressure, which gives a torque of about 48 Nm at 3,000 rpm (calculated). The published maximum torque is 42 Nm at any speed (documented, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)).
- **Option 2 (open).** The strength of the new pistons has to be checked around the piston pin. The remaining original parts are in the same position as in option 1.
- **Option 3 (open).** The bearing wall is the part of the case that supports the main bearings. It misses its fatigue target at the raised inlet pressure. The target is a fatigue factor of at least 1.5 (assumed). The fatigue factor is the calculated margin against fatigue failure.

  | Load on the bearing wall | Fatigue factor (calculated) | Meets the target of 1.5? |
  |---|---|---|
  | At 3,000 rpm with the raised inlet pressure | 1.14 | No |
  | At 2,000 rpm, with torque held to the published maximum of 42 Nm | 1.21 | No |
  | At 3,000 rpm without the raised inlet pressure | 1.51 | Yes |

  These are the lowest factors for the weaker wall, in the left case half ([wall results by speed](../model/checks/results-1798085895-1e16/wall_by_speed.txt)).

  The load with the raised inlet pressure is too severe, for the reason given under option 1.

### K4. Sustained road speed

Holding 70 mph needs about 18 hp (calculated, [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-7968399105)). In fifth gear that is about 7,600 rpm with the standard 15/48 sprockets, and about 7,000 rpm with the 15/44 sprockets proposed in [D-15](decisions.md) (calculated, [modified engine results](../tools/modified/results.md)). The table gives the power at full throttle at 7,000 and 8,000 rpm, which cover those speeds (calculated, [torque and power results](../tools/airflow/results.md)). Each cell gives the middle estimate and the 10 to 90% range. On these estimates, every option has at least about twice the power that 70 mph needs.

| Engine speed | 1. Reworked original | 2. New internals in the original cases | 3. Custom engine |
|---|---|---|---|
| 7,000 rpm | 43 hp (37 to 49) | 42 hp (36 to 48) | 42 hp (36 to 46) |
| 8,000 rpm | 48 hp (41 to 54) | 47 hp (40 to 53) | 45 hp (40 to 50) |

- **Options 1 and 2 (open).** Without an oil cooler, the oil of the modified engine would settle at about 162 °C at a steady 70 mph, against an assumed limit of 130 °C (calculated, [D-30](decisions.md)). With the oil cooler that D-30 proposes, it would settle at about 102 °C (calculated). An oil cooler is therefore needed for this use, and none has been chosen. The coolant temperature has not been measured.
- **Option 3 (open).** The owner requires an oil cooler (2026-12-24), and one is now drawn ([D-37](decisions.md)). Its cooling rate is calculated from an assumed air speed. The cooling capacity of the radiators is not known ([#13](https://github.com/rjbarbour/aprilia-450/issues/13)).

### K5. Oil change interval

- **Options 1 and 2 (open).** The proposed interval for sport use is 25 hours. It is longer than one of the two intervals that Aprilia published and shorter than the other, so whether it passes this rule depends on which one applies.

  | Source | Aprilia's interval for sport use | Proposed interval | The same, halved for off-road use |
  |---|---|---|---|
  | SXV handbook, 2008 | 15 hours (documented, [reference data, section 8](reference/engine-reference-data.md)) | 25 hours (calculated from the 15 hours and the larger volume of oil, [D-15](decisions.md)) | Aprilia 7.5 hours, proposed 12.5 hours (calculated) |
  | Dealer training course, 2003 | 30 hours (documented, [reference data, section 15](reference/engine-reference-data.md)). The course gives 15 hours for competition use | No interval has been proposed from this figure. Scaling it by the volume of oil in the same way would give about 50 hours (calculated) | Aprilia 15 hours, scaled 25 hours (calculated) |

  - This comparison uses the handbook's figure. The handbook is later and names oil and filter among the jobs due. The course does not say which jobs fall due at its intervals.
  - It is very likely that the handbook's 15 hours is the interval between repeated oil changes, but that meaning is inferred ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)).
  - If the course's 30 hours is an oil change interval for the same use, the proposed 25 hours does not meet this rule. The engine would then need an interval longer than 30 hours. Oil analysis has to support any interval longer than Aprilia's.
- **Option 3 (open).** No interval has been worked out.

### K6. Peak power

All three options are compared with both thresholds: the 45 hp set before scoring, and the 41 hp that follows from the lower published figure.

The estimates below come from one model of the air and gas flow, with the same assumed inputs for every engine ([torque and power results](../tools/airflow/results.md)). They replace the earlier figures, which were not comparable. Nothing has been measured. The model is matched to the original engine's published 51.3 hp and 42 Nm, so its figure for the original engine is not a prediction.

| Option | Speed at the rev limit | Highest power, middle estimate (calculated) | 10 to 90% range (calculated) |
|---|---|---|---|
| 1. Reworked original | 10,000 rpm | 53 hp | 47 to 59 hp |
| 2. New internals in the original cases | 10,000 rpm | 52 hp | 46 to 58 hp |
| 3. Custom engine | 9,000 rpm | 47 hp | 41 to 52 hp |

The differences between the engines are more reliable than the figures themselves, because an error in an input that the engines share largely cancels. At 9,000 rpm the custom engine gives about 2.9 Nm less torque than option 2, with a range of 1.4 to 5.0 Nm (calculated). That is about 4 hp less. Option 2 also gains power by running to a higher speed.

- **Options 1 and 2 (open).** The whole range is above both thresholds. The result stays open because the estimate rests on the published figures, and the owner's engine has not been tested.
- **Option 3 (open).** The middle estimate is above both thresholds, but the 45 hp threshold falls inside the range. The straight pockets round the inlet valves hold the engine back at high speed. Opening them out would raise the estimate at 9,000 rpm to about 51 hp and lower the compression ratio, which costs torque at low speed (calculated).

### K7. Known failures of the original engine

In the original engine as first built, coolant could get into the oil at the joint between the two case halves. This is the failure reported most often ([failure record](reference/failure-record.md)). The head gasket also crosses that joint (documented, Aprilia's 2003 course, p. 31).

- **Option 1 (clear, on the owner's account).** The owner reports that the case joint is reliably sealed by the specialist's technique, and that the fault is solved. The other failures in the failure record can be guarded against at a rebuild or by inspection (inferred from its last column). The failure of the owner's own crank followed an oil leak or missed maintenance, so checking the oil level matters. The current starting fault is not one of the failures that this rule covers, because it is not known to damage the engine. It is counted under dependability.
- **Option 2 (clear, on the owner's account).** The position is the same as in option 1. The new pistons are also meant to deal with the weakness of the early original pistons, once the area around the pin has been checked.
- **Option 3 (open).** No coolant passage was found in the custom cases, so coolant should not get into the oil in that way. Nothing has been built to confirm it. The custom engine's oil passages cross its own case joint, and sealant alone seals them there.

### K8. Original gearbox

- **Options 1 and 2 (clear).** No evidence against either option was found.
- **Option 3 (open).** The distance between the gearbox shafts agrees with the original within about 1 mm. It is 56.2 mm in the custom engine (calculated from the shaft positions in [`gearbox.asm.txt`](../model/source/gearbox.asm.txt); issue #17 gives it as 56.3 mm) and 55.9 mm in the original (measured on the engine scan, [#17](https://github.com/rjbarbour/aprilia-450/issues/17#issuecomment-7994973483)). An earlier finding that the custom distance was wrong has been withdrawn. The right output bearing is now drawn at the original's size, 17 x 47 x 14 mm (documented, [#116](https://github.com/rjbarbour/aprilia-450/issues/116)). One point keeps the result open: no gearbox or bare case has been measured.

### K9. Quotation

- **Options 1 and 2 (open).** No quotation has been asked for. A specialist has already rebuilt this engine, so the skills exist. The owner knows of only one specialist in Europe who will work on these engines (recalled by the owner, 2026-12-24), so both options depend on that person.
- **Option 3 (open).** This option is the hardest of the three to get quoted. The owner's own estimate is "tens of thousands of pounds" for one engine (recalled, in the project conversation, 2026-12-23). No quotation supports that estimate.

## 5. Scores

Options 1 and 2 score 69% and 64%, and the custom engine scores 32%. Before the changes of 2026-12-24, they scored 67%, 64% and 29%. The owner's account raised option 1. The corrected gearbox measurement and the new power estimate raised the custom engine.

| Share of the highest total possible | 1. Reworked original | 2. New internals in the original cases | 3. Custom engine |
|---|---|---|---|
| With the weights in section 3 | 69% | 64% | 32% |
| With all outcomes weighted equally | 72% | 67% | 36% |
| With cost and risk left out | 67% | 63% | 38% |
| With dependability and service interval only | 33% | 33% | 33% |
| With the weights in section 3, and every score at the low end of its range | 36% | 31% | 3% |
| With the weights in section 3, and every score at the high end of its range | 94% | 92% | 81% |

### Score for each outcome

Each cell gives the score, followed by its range in brackets.

| Outcome | Weight | 1. Reworked original | 2. New internals in the original cases | 3. Custom engine |
|---|---|---|---|---|
| Fit in the frame and connections | 3 | 3 (2–3) | 3 (2–3) | 1 (0–3) |
| Use on road and lane | 3 | 2 (1–3) | 2 (1–3) | 1 (0–3) |
| Dependability | 3 | 1 (0–3) | 1 (0–3) | 1 (0–2) |
| Service interval | 3 | 1 (0–2) | 1 (0–2) | 1 (0–3) |
| Realistic to manufacture | 2 | 3 (2–3) | 2 (1–3) | 1 (0–2) |
| Cost | 2 | 3 (2–3) | 2 (1–3) | 0 (0–1) |
| Risk of ending without a running engine | 2 | 2 (1–3) | 2 (1–2) | 0 (0–1) |
| Mass | 1 | 3 (2–3) | 3 (2–3) | 1 (0–2) |
| Peak power | 1 | 2 (1–3) | 2 (1–3) | 2 (0–3) |
| Power-to-weight and response | 1 | 2 (1–3) | 2 (1–3) | 1 (0–3) |
| Cruising efficiency | 1 | 1 (0–3) | 1 (0–3) | 1 (0–3) |
| Bought parts | 1 | 2 (1–2) | 2 (1–2) | 2 (1–3) |
| Gearbox carried over | 1 | 3 (2–3) | 3 (2–3) | 2 (1–3) |

### Reasons for the scores

These reasons are judgements. They draw on the evidence in section 4 and on the sources named here.

- **Fit in the frame and connections.** The original engine already fits. The custom engine needs the changes described under rule K1, and probably its own air box.
- **Use on road and lane.** All three options have enough power for 70 mph on paper.
  - Slow running is unsolved in the custom engine. At 2,000 rpm, one firing carries more energy than the engine's rotating parts store (calculated, [#12](https://github.com/rjbarbour/aprilia-450/issues/12)).
  - Owners and one magazine test report vibration on the original RXV 450. The cause is unknown ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)).
- **Dependability.** The evidence differs between the original engine and the custom engine.
  - The owner's account answers the earlier doubts about the crank and the case joint. The engine still does not start, however, and the fault has come back after earlier visits to the specialist. The score therefore stays at 1 until the cause is found. It should rise to 2 when the fault has been cured and the engine has kept running for longer than the few months it managed before. The top of the range rises from 2 to 3.
  - If the fault is in the wiring, the engine computer or another part that stays on the motorcycle, a custom engine that uses the same part would inherit it.
  - Reports from other owners are mixed. One engine locked up 60 hours after it had been resealed and given inlet buckets with a hard carbon (DLC) coating, and the cause was not found (recalled by its owner on a forum, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)). One 2007 RXV 450 passed 20,000 km without being rebuilt first, and another had coolant in its engine after 51 miles (both recalled on a forum, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013297900)).
  - The custom engine is meant to avoid some of the original engine's worst failures. It also has unresolved faults of its own. No custom engine has been run, so any further faults have not been found.
- **Service interval.** Aprilia's two published intervals for sport use differ, as rule K5 explains. If the longer one applies, the interval proposed for options 1 and 2 is no improvement. The low end of their range, 0, already allows for that, so their score does not change. No option has evidence that it can reach an interval halfway to that of a CRF300L. The custom engine has more freedom to carry extra oil.
- **Realistic to manufacture.** Option 1 needs repair work of a kind that a specialist has already done on this engine, so its score rises from 2 to 3. Option 2 also needs new pistons, which nobody has yet agreed to make. By contrast, the custom engine needs a full set of castings. The walls of the custom cases are as thin as 2.0 mm (measured in the [model](../model/README.md)), and no foundry has seen the design.
- **Cost.** Parts and outside services for option 2 are put at £3,000 to £5,000 (assumed; the breakdown is below). Option 1 leaves out the made-to-order pistons, and the rebuild may already have covered some of the listed work. The score for option 3 uses the owner's estimate given under rule K9.
- **Risk of ending without a running engine.** Options 1 and 2 start from an engine that has run since its rebuild, although it does not start at present. Every custom part would be new and untested.
- **Mass.** Options 1 and 2 add about 0.7 kg of oil and a larger oil tank (calculated, [modified engine results](../tools/modified/results.md)). The custom engine is 40.2 kg as drawn (measured in the [model](../model/README.md), with assumed densities), and about 41.1 kg with the parts that are not yet drawn (assumed, [budgets](../tools/budgets/results.md)). The claimed mass of the original engine is 32.4 kg (documented, [reference data, section 14](reference/engine-reference-data.md)).
- **Peak power.** Rule K6 in section 4 gives the evidence. The score of the custom engine rises from 1 to 2, because its middle estimate is now above both thresholds on the same basis as the other options. The low end of its range stays at 0, because no custom engine has been run and part of the estimated range is below 45 hp.
- **Power-to-weight and response.** The custom engine is estimated to make about 5 hp less than option 2 and to be about 8.6 kg heavier than the claimed mass of the original engine, so its score stays at 1. Response has not been calculated.
- **Cruising efficiency.** At a steady 70 mph with 15/44 sprockets, option 2 is estimated to use 4.4 litres per 100 km and the custom engine 4.5 (calculated, [design basis](design-basis.md)). The difference is small against the uncertainty of the model, and no fuel consumption has been measured.
- **Bought parts.** For the modified engine, 51 of the 56 lines in the parts list are standard or off the shelf, but some of those parts are no longer sold. For the custom engine, 77 of 115 lines are bought or carried over, and none has been confirmed to fit ([`data/bom.md`](../data/bom.md)).
- **Gearbox carried over.** Rule K8 in section 4 gives the evidence.

### Cost breakdown for option 2

The £3,000 to £5,000 is Claude's allowance for option 2. It is not a quotation. The records do not say whether the dealers' prices include VAT.

| Item | Amount | Status |
|---|---|---|
| Lines in [`data/parts.csv`](../data/parts.csv) that are marked renew or replace and have a price, multiplied by quantity | €2,258, about £1,960 | Prices documented, sum calculated |
| Four big-end bearing half-shells at €36.86 each, from the note on their line in the same file | €147, about £130 | Price documented, sum calculated |
| One pair of forged pistons, using the [price for the 550](https://t12tech.com/products/aprilia%20sxv) | €500, about £440 | Price documented; its use for a 450 is assumed |
| Replating two barrels at [about £210 each](https://sjtrials.com/products/cylinder-plating-service) | £420 | Price documented |
| Items for which no price was found: rod screws, valve springs, oil tank, flywheel weight, DLC coating and engine map | Up to about £2,050 | Assumed |
| Total | About £2,950 without the items that have no price, £5,000 with them | Calculated at £0.87 to the euro (assumed) |

The allowance leaves out labour, repairs to the cases or crank, and dyno time. It also leaves out any part that the parts file marks as kept but that is found to be worn. Option 1 costs less than option 2 by the difference between buying new pistons and keeping sound ones.

## 6. Confidence in the result

The comparison shows which engine would cost less to try and would carry less risk of ending without a running engine. It does not show which engine would be the most dependable.

- **Options 1 and 2 are not separated.** The difference of five percentage points is well inside the uncertainty. The two options are also two stages of the same engine.
- **The lead of options 1 and 2 over option 3 does not depend on the weights that were tried.** They still lead when all the weights are equal, and when cost and risk are left out.
- **Their lead does depend on the missing evidence.** If everything unknown went against options 1 and 2, they would fall to 36% and 31%. The custom engine scores 32% today, so option 1 would be a little above it and option 2 a little below it. If everything unknown also went in favour of the custom engine, the custom engine would lead by a wide margin.
- **Dependability and service interval do not separate the options.** Both are among the four outcomes with the highest weight.
- **The comparison may be biased.** Claude recommended starting with the modified original engine earlier the same day (D-12), then wrote these rules and gave the scores. The evidence on the custom engine is also harsher, because more has been calculated for it.
- **An independent review has checked the comparison.** The evidence review ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)) recalculated the totals. It lowered the best case for options 1 and 2 on dependability, and the owner's account has since raised it again. The order of the options did not change. The changes made on 2026-12-24 have not had an independent review.
- **The owner's account carries much of the weight.** The clear results for K2 and K7 rest on it. The owner does not want the details of the repair followed up (2026-12-24), so this comparison does not depend on getting them.

## 7. Proposed next steps if the owner agrees

These are proposals. The choice is still open.

1. **First stage: rework the original engine (option 1).**
   1. Find out why the engine does not start, and cure the fault, before any design change.
   2. Set the rev limit to 10,000 rpm, and fit the 15/44 sprockets and the larger oil fill described in D-15.
   3. When the engine is next opened, check which of these it already has and fit the others: DLC-coated buckets and the later type of seals. Fit new rod screws every time a rod is opened, whatever the rebuild included ([D-18](decisions.md)).
   4. Keep the original pistons if they are sound and of the later type.
2. **Second stage: fit new internal parts (option 2).** Fit the 12:1 pistons. Fit other new internal parts only where a measurement shows that they are needed.
3. **Custom engine (option 3).** Carry on with the design without spending money outside the project. Do not ask for castings or quotations until the first stage has shown what the original engine can do, or has shown that it cannot be saved.

Agreeing to this decides which engine the design work puts first. Building an engine is outside the project unless the owner extends the project (`INTENT.md`, section 7).

## 8. Findings that would change the recommendation

| Finding | Effect |
|---|---|
| The starting fault is traced to the wiring, a sensor or another electrical part, and is cured | The dependability score of options 1 and 2 rises to 2 once the engine has kept running |
| The starting fault is inside the original engine and cannot be cured | This counts heavily against options 1 and 2 |
| The specialist stops working on these engines | Options 1 and 2 lose their main source of repair, and rule K9 becomes the most serious one for them |
| The gearbox is worn beyond use and no replacement can be found | This counts against all three options |
| Oil analysis does not support an interval longer than that of the original engine | Options 1 and 2 are excluded under rule K5, unless the oil system can be changed further |
| The 30 hours in Aprilia's 2003 course proves to be an oil change interval for the same use | Options 1 and 2 need an interval longer than 30 hours to pass rule K5, and the 25 hours proposed in D-15 has to be worked out again |
| A power measurement on the owner's engine differs from the published figures | The model has to be matched again, and the power estimates for all three options change |
| The owner decides that a product with long-term production matters more than the existing motorcycle | The outcomes and weights change, and the comparison has to be done again. Options 1 and 2 cannot be produced in number, because one dealer lists their main parts as no longer available |
| A foundry and a machinist quote well below the owner's estimate | The scores of option 3 rise for cost and for being realistic to manufacture. Option 3 would still trail, because full marks on both would raise its total only to 46% |
| A measurement or a later correction changes a figure used here | The score concerned is revised, and the change is recorded on issue #7 |
