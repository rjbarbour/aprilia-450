# Comparison of the three engine options

This document compares three ways to rework or replace the engine of the owner's Aprilia RXV 450, and recommends which one to work on first. It is a provisional comparison for issue #7, dated 2026-12-23. The owner makes the choice ([`INTENT.md`](../INTENT.md), section 6), and the choice is recorded under issue #30.

**Recommendation:** start by reworking the original engine (option 1). Treat fitting new internal parts (option 2) as the second stage of the same work. Keep the custom engine (option 3) as a design study, and as the fallback if the original engine cannot be saved. Nothing found so far rules out any of the three options.

- **Why options 1 and 2 score higher:** they already fit the motorcycle and they cost far less. They do not score higher on dependability or on service interval. All three options have the same score on both.
- **What could overturn the recommendation:** the owner's original cases might turn out to be impossible to seal, or the original crank might be impossible to reuse. One dealer lists both parts for the RXV 450 as no longer available (documented).
- **Why the result is provisional:** no part of the owner's engine has been measured. The [evidence review](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225) (#29) found that the evidence is good enough for provisional scores, but not for the final choice. This comparison includes the findings of that review.

## 1. The three options

| Option | What it is |
|---|---|
| 1. Reworked original | The original cases, crank, heads and gearbox are kept. They are resealed and rebuilt with standard or bought parts. The rev limit, the sprockets and the quantity of oil may change. No internal part is newly designed. |
| 2. New internals in the original cases | This is option 1 with newly made internal parts. The first are pistons that give a 12:1 compression ratio. New springs, rods or a crank follow only if they are needed. The original cases, heads and gearbox are kept. |
| 3. Custom engine | This is the engine drawn in [`model/`](../model/README.md). It has new cases, crank, barrels and heads, and it uses the original gearbox. `INTENT.md` calls this option the "clean-sheet replacement". |

The draft specification of the modified engine (decision [D-15](decisions.md)) covers parts of both option 1 and option 2. If the original pistons are sound, the work starts as option 1. It becomes option 2 when the new pistons are fitted.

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
| K2. Supply of essential parts | **Open** | **Open** | Open, for the gearbox only |
| K3. Strength | Open | Open | Open |
| K4. Sustained road speed | Open | Open | Open |
| K5. Oil change interval | Open | Open | Open |
| K6. Peak power | Open | Open | Open |
| K7. Known failures of the original engine | Open | Open | Open |
| K8. Original gearbox | Clear | Clear | Open |
| K9. Quotation | Open | Open | Open |

Rule K2, on the supply of essential parts, is the one most likely to decide the result for option 1. The custom engine does not remove the need for an original engine, because it still takes its gearbox from one.

Some of the calculations below use a **raised inlet pressure**. The cylinder model leaves out the tuning effect of the intake and exhaust pipes. To stand in for that effect, the model raises the inlet pressure until the original engine makes its claimed power. It applies the same rise at every engine speed, so the loads it gives are an upper estimate ([cylinder model results](../tools/cylinder/results.md)).

### K1. Fit in the frame

- **Options 1 and 2 (clear).** Both keep the original parts that carry the mounts and the output shaft (D-12).
- **Option 3 (open).** As drawn, the engine touches the motorcycle in two places:
  - The cases overlap the lower frame beam by up to 8 mm (measured on scans).
  - The front tyre reaches the valve cover at about 265 mm of the fork's 298 mm of travel (calculated).

  A reshaped case and a reshaped cover would clear both places on paper, by 1 to 7 mm. These new shapes have not been adopted. They make the lower mount thinner, and the strength of the thinner mount has not been checked ([#60](https://github.com/rjbarbour/aprilia-450/issues/60)).

### K2. Supply of essential parts

- **Option 1 (open).** This option needs sound original parts or used ones. One dealer lists the RXV 450 cases, crank, heads and both gearbox shafts as no longer available (documented, [`data/bom.md`](../data/bom.md)). Two other dealers list the pair of cases for the RXV 550 for sale. It has not been confirmed that they have the cases in stock, or that RXV 450 parts fit them ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)).
- **Option 2 (open).** A new crank could be made. The original cases, heads and gearbox are still needed.
- **Option 3 (open).** The only essential part in doubt is the gearbox, because it too comes from the original engine.

### K3. Strength

- **Option 1 (open).** No stress check of the original parts exists.
  - Lowering the rev limit from 11,500 to 10,000 rpm cuts the inertia load to 76% of its former value.
  - The lower rev limit does not reduce the largest load on the rod bearings, because that load occurs at 3,000 rpm. It is calculated as 36 kN ([modified engine results](../tools/modified/results.md)).
  - The 36 kN figure is too high. It was calculated with the raised inlet pressure, which gives a torque of about 48 Nm at 3,000 rpm (calculated). The published maximum torque is 42 Nm at any speed (documented, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)).
- **Option 2 (open).** The strength of the new pistons has to be checked around the piston pin. The remaining original parts are in the same position as in option 1.
- **Option 3 (open).** The bearing wall is the part of the case that supports the main bearings. It misses its fatigue target at the raised inlet pressure. The target is a fatigue factor of at least 1.5 (assumed). The fatigue factor is the calculated margin against fatigue failure.

  | Load on the bearing wall | Fatigue factor (calculated) | Meets the target of 1.5? |
  |---|---|---|
  | With the raised inlet pressure ([D-17](decisions.md)) | 1.11 | No |
  | At the published maximum torque of 42 Nm, by straight-line interpolation ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)) | About 1.26 | No |
  | Without the raised inlet pressure ([D-17](decisions.md)) | 1.52 | Yes |

  The load with the raised inlet pressure is too severe, for the reason given under option 1.

### K4. Sustained road speed

Holding 70 mph needs about 18 hp (calculated, [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-7968399105)). The power figures below are for full throttle at 7,600 rpm (calculated, [cylinder model results](../tools/cylinder/results.md)).

- **Options 1 and 2 (open).** Full throttle gives 31 to 49 hp. Heat has not been worked out, so the result for oil and coolant temperatures is not known.
- **Option 3 (open).** Full throttle gives 32 to 48 hp. No oil cooler is drawn, and the cooling capacity of the radiators is not known ([#13](https://github.com/rjbarbour/aprilia-450/issues/13)).

### K5. Oil change interval

- **Options 1 and 2 (open).** The proposed interval is longer than the one that Aprilia published. Oil analysis has to support the proposed figure, whether it is the one for sport use or the one for off-road use.

  | Use | Aprilia's interval | Proposed interval |
  |---|---|---|
  | Sport use | 15 hours (documented, [reference data, section 8](reference/engine-reference-data.md)) | 25 hours (calculated from the volume of oil, [D-15](decisions.md)) |
  | Off road, where Aprilia halves the interval | 7.5 hours | 12.5 hours (calculated by halving in the same way) |

  The 15-hour figure is documented. It is very likely the interval between repeated oil changes, but that meaning is inferred ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)).
- **Option 3 (open).** No interval has been worked out.

### K6. Peak power

All three options are compared with both thresholds: the 45 hp set before scoring, and the 41 hp that follows from the lower published figure.

- **Options 1 and 2 (open).** Peak power is about 49 to 54 hp, which is above both thresholds. The result stays open because this figure rests on the claimed 55 hp (calculated, [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-8007872385)).
- **Option 3 (open).** Power at 9,000 rpm is 36 to 52 hp (calculated, [cylinder model results](../tools/cylinder/results.md)). Both thresholds fall inside that range. The figures come from a model that has not yet been matched to a real engine.

### K7. Known failures of the original engine

In the original engine, coolant can get into the oil at the joint between the two case halves. This is the failure reported most often ([failure record](reference/failure-record.md)). The head gasket also crosses that joint (documented, Aprilia's 2003 course, p. 31).

- **Option 1 (open).** The case joint and the head gasket can both be resealed and checked. The split between the case halves cannot be removed ([failure record](reference/failure-record.md), [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)).
- **Option 2 (open).** The new pistons are meant to deal with the weakness of the early original pistons, once the area around the pin has been checked. They do nothing for the case joint.
- **Option 3 (open).** No coolant passage was found in the custom cases, so coolant should not get into the oil in that way. Nothing has been built to confirm it. The custom engine's oil passages cross its own case joint, and sealant alone seals them there.

### K8. Original gearbox

- **Options 1 and 2 (clear).** No evidence against either option was found.
- **Option 3 (open).** The gearbox shafts are drawn 56.3 mm apart, but the original gears need 53.75 mm (calculated from an inferred tooth size, [#17](https://github.com/rjbarbour/aprilia-450/issues/17)). The cases can be redrawn.

### K9. Quotation

- **Options 1 and 2 (open).** No quotation has been asked for.
- **Option 3 (open).** This option is the hardest of the three to get quoted. The owner's own estimate is "tens of thousands of pounds" for one engine (recalled, in the project conversation, 2026-12-23). No quotation supports that estimate.

## 5. Scores

Options 1 and 2 score 67% and 64%, and the custom engine scores 29%.

| Share of the highest total possible | 1. Reworked original | 2. New internals in the original cases | 3. Custom engine |
|---|---|---|---|
| With the weights in section 3 | 67% | 64% | 29% |
| With all outcomes weighted equally | 69% | 67% | 31% |
| With cost and risk left out | 63% | 63% | 35% |
| With dependability and service interval only | 33% | 33% | 33% |
| With the weights in section 3, and every score at the low end of its range | 28% | 28% | 1% |
| With the weights in section 3, and every score at the high end of its range | 90% | 88% | 81% |

### Score for each outcome

Each cell gives the score, followed by its range in brackets.

| Outcome | Weight | 1. Reworked original | 2. New internals in the original cases | 3. Custom engine |
|---|---|---|---|---|
| Fit in the frame and connections | 3 | 3 (2–3) | 3 (2–3) | 1 (0–3) |
| Use on road and lane | 3 | 2 (1–3) | 2 (1–3) | 1 (0–3) |
| Dependability | 3 | 1 (0–2) | 1 (0–2) | 1 (0–2) |
| Service interval | 3 | 1 (0–2) | 1 (0–2) | 1 (0–3) |
| Realistic to manufacture | 2 | 2 (0–3) | 2 (0–3) | 1 (0–2) |
| Cost | 2 | 3 (1–3) | 2 (1–3) | 0 (0–1) |
| Risk of ending without a running engine | 2 | 2 (1–3) | 2 (1–2) | 0 (0–1) |
| Mass | 1 | 3 (2–3) | 3 (2–3) | 1 (0–2) |
| Peak power | 1 | 2 (1–3) | 2 (1–3) | 1 (0–3) |
| Power-to-weight and response | 1 | 2 (1–3) | 2 (1–3) | 1 (0–3) |
| Cruising efficiency | 1 | 1 (0–3) | 1 (0–3) | 1 (0–3) |
| Bought parts | 1 | 2 (1–2) | 2 (1–2) | 2 (1–3) |
| Gearbox carried over | 1 | 3 (2–3) | 3 (2–3) | 1 (0–3) |

### Reasons for the scores

These reasons are judgements. They draw on the evidence in section 4 and on the sources named here.

- **Fit in the frame and connections.** The original engine already fits. The custom engine needs the changes described under rule K1, and probably its own air box.
- **Use on road and lane.** All three options have enough power for 70 mph on paper.
  - Slow running is unsolved in the custom engine. At 2,000 rpm, one firing carries more energy than the engine's rotating parts store (calculated, [#12](https://github.com/rjbarbour/aprilia-450/issues/12)).
  - Owners and one magazine test report vibration on the original RXV 450. The cause is unknown ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)).
- **Dependability.** The evidence differs between the original engine and the custom engine.
  - The worst failures of the original engine are known, but rebuilding it has no proven record. One engine locked up 60 hours after it had been resealed and given inlet buckets with a hard carbon (DLC) coating. The cause was not found (recalled by its owner on a forum, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)). The project owner's engine kept failing after a full rebuild ([`INTENT.md`](../INTENT.md)).
  - The custom engine is meant to avoid some of the original engine's worst failures. It also has unresolved faults of its own. No custom engine has been run, so any further faults have not been found.
- **Service interval.** No option has evidence that it can reach an interval halfway to that of a CRF300L. The custom engine has more freedom to carry extra oil.
- **Realistic to manufacture.** Options 1 and 2 need repair work, whereas the custom engine needs a full set of castings. The walls of the custom cases are as thin as 2.0 mm (measured in the [model](../model/README.md)), and no foundry has seen the design.
- **Cost.** Parts and outside services for option 2 are put at £3,000 to £5,000 (assumed; the breakdown is below). Option 1 leaves out the made-to-order pistons. The score for option 3 uses the owner's estimate given under rule K9.
- **Risk of ending without a running engine.** Options 1 and 2 start from an engine that has run. Every custom part would be new and untested.
- **Mass.** Options 1 and 2 add about 0.7 kg of oil and a larger oil tank (calculated, [modified engine results](../tools/modified/results.md)). The custom engine is 36.4 kg as drawn (measured in the [model](../model/README.md), with assumed densities). The claimed mass of the original engine is 32.4 kg (documented, [reference data, section 14](reference/engine-reference-data.md)).
- **Peak power.** Rule K6 in section 4 gives the evidence.
- **Power-to-weight and response.** This score follows from the scores for mass and peak power. Response has not been calculated.
- **Cruising efficiency.** No fuel consumption figure exists for any option.
- **Bought parts.** For the modified engine, 50 of the 55 lines in the parts list are standard or off the shelf, but some of those parts are no longer sold. For the custom engine, 62 of 91 lines are bought or carried over, and none has been confirmed to fit ([`data/bom.md`](../data/bom.md)).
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

- **Options 1 and 2 are not separated.** The difference of three percentage points is well inside the uncertainty. The two options are also two stages of the same engine.
- **The lead of options 1 and 2 over option 3 does not depend on the weights that were tried.** They still lead when all the weights are equal, and when cost and risk are left out.
- **Their lead does depend on the missing evidence.** If everything unknown went against options 1 and 2, they would fall to 28%. That is level with the 29% that the custom engine scores today. If everything unknown also went in favour of the custom engine, the custom engine would lead by a wide margin.
- **Dependability and service interval do not separate the options.** Both are among the four outcomes with the highest weight.
- **The comparison may be biased.** Claude recommended starting with the modified original engine earlier the same day (D-12), then wrote these rules and gave the scores. The evidence on the custom engine is also harsher, because more has been calculated for it.
- **An independent review has checked the comparison.** The evidence review ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)) recalculated the totals. It lowered the best case for options 1 and 2 on dependability. The order of the options did not change.

## 7. Proposed next steps if the owner agrees

These are proposals. The choice is still open.

1. **First stage: rework the original engine (option 1).**
   1. Find out what failed on the owner's engine and what its rebuild included.
   2. Inspect the engine.
   3. Seal the cases.
   4. Measure the height of the barrels.
   5. Fit DLC-coated buckets, new rod screws and the later type of seals.
   6. Set the rev limit to 10,000 rpm, and fit the 15/44 sprockets and the larger oil fill described in D-15.
   7. Keep the original pistons if they are sound and of the later type.
2. **Second stage: fit new internal parts (option 2).** Fit the 12:1 pistons. Fit other new internal parts only where a measurement shows that they are needed.
3. **Custom engine (option 3).** Carry on with the design without spending money outside the project. Do not ask for castings or quotations until the first stage has shown what the original engine can do, or has shown that it cannot be saved.

Agreeing to this decides which engine the design work puts first. Building an engine is outside the project unless the owner extends the project (`INTENT.md`, section 7).

## 8. Findings that would change the recommendation

| Finding | Effect |
|---|---|
| The cases cannot be sealed, or the crank is outside its limits, and no used 450 part can be found | Option 1 is excluded. If only the crank is bad, option 2 remains, with a new crank. If the cases are bad, the remaining choices are option 3 or a complete used engine |
| The owner's engine failed again for the same reason after its cases had been properly resealed | This counts heavily against options 1 and 2 under rule K7, because resealing is the main cure that they offer |
| The gearbox is worn beyond use and no replacement can be found | This counts against all three options |
| Oil analysis does not support an interval longer than that of the original engine | Options 1 and 2 are excluded under rule K5, unless the oil system can be changed further |
| The owner decides that a product with long-term production matters more than the existing motorcycle | The outcomes and weights change, and the comparison has to be done again. Options 1 and 2 cannot be produced in number, because one dealer lists their main parts as no longer available |
| A foundry and a machinist quote well below the owner's estimate | The scores of option 3 rise for cost and for being realistic to manufacture. Option 3 would still trail, because full marks on both would raise its total only to 43% |
| A measurement or a later correction changes a figure used here | The score concerned is revised, and the change is recorded on issue #7 |
