# Comparison of the three engine options

Provisional comparison for issue #7, 2026-12-23. The choice belongs to the owner ([`INTENT.md`](../INTENT.md), section 6) and is recorded under issue #30.

**Recommendation:** take the reworked original (option 1) first and treat new internals (option 2) as its second stage. Keep the custom engine (option 3) as a design study and as the fallback. Nothing found so far rules any option out.

- Options 1 and 2 lead because they already fit the bike and cost far less. They do not lead on dependability or service interval, where all three options score the same.
- One fact could overturn this: whether the owner's original cases can be sealed and the crank reused. One dealer lists both parts for the RXV 450 as no longer available (documented).
- The result is provisional. No part of the owner's engine has been measured. The [review of the evidence](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225) (#29) found it good enough for provisional scores, not for the final choice. Its findings are included here.

## 1. The options

| Option | What it is |
|---|---|
| 1. Reworked original | The original cases, crank, heads and gearbox, resealed and rebuilt with standard or bought parts. The rev limit, sprockets and oil quantity may change. No internal part is newly designed. |
| 2. New internals in the original cases | Option 1 with newly made internal parts: 12:1 pistons first, then springs, rods or a crank if they are needed. The cases, heads and gearbox stay. |
| 3. Clean-sheet replacement | The custom engine in [`model/`](../model/README.md): new cases, crank, barrels and heads, with the original gearbox. |

The draft specification in D-15 sits across options 1 and 2. If the original pistons are sound it starts as option 1, and becomes option 2 when the new pistons go in.

## 2. What would rule an option out

These rules and the scoring method in section 3 were written before any option was scored. The evidence had already been read, so they are not blind. To limit that bias, each rule comes from `INTENT.md` or a recorded decision. Where neither gives a figure, the table says so.

An option is ruled out only when both of these are true:

- the evidence is measured, documented, or calculated from inputs that have been confirmed on a real part; and
- no change that stays within the option would cure the problem.

Otherwise the result is "open", with what would settle it.

| No. | An option is ruled out if | Taken from |
|---|---|---|
| K1 | it cannot be fitted on the three frame mounts, with the output shaft in line, without altering the frame, or it must touch the frame or the front tyre | Bolts into the standard frame |
| K2 | a part it cannot do without can be neither bought, repaired nor made | Realistic to manufacture; the reversal condition of D-12 |
| K3 | a main part (cases, crank, rods, pistons) stays below its strength or fatigue target at the option's own rev limit and cylinder pressure | Starts and runs dependably |
| K4 | it cannot hold 70 mph for 30 minutes with power in reserve and with oil and coolant temperatures steady. The 30 minutes is assumed; the owner said "tens of minutes" | Use |
| K5 | its oil change interval cannot be made longer than the original's own published interval for the same use | Service intervals. This is a floor. The aim is about halfway to a CRF300L, and no figure is agreed |
| K6 | its peak power cannot reach 45 hp, which is the claimed 55 hp less the 10 hp the owner accepts losing | Peak power |
| K7 | one of the failures that wrecks the original engine remains likely, and can be neither prevented nor found by inspection before it does harm | Starts and runs dependably |
| K8 | the original gearbox cannot be used in it | Gearbox carried over |
| K9 | no specialist will quote for the work it needs, or the quotation is more than the owner will spend. The owner has set no limit | Realistic to manufacture; cost |

**Note on K6, added after scoring.** The evidence review found lower published figures for the RXV 450: about 52 PS, or 51.3 hp, in two MOTORRAD data tables (documented, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)). On that claim the threshold would be about 41 hp. The original 45 hp is left as it was set, and both are shown in section 4. The choice between them changes no result.

Mass has no rule, because the owner has set no figure. It is scored instead.

## 3. How the options are scored

Each outcome gets a score for each option:

| Score | Meaning |
|---|---|
| 0 | The evidence counts against it |
| 1 | Doubtful, or it needs a change that has not been worked out |
| 2 | Likely to meet it, with something still to confirm |
| 3 | Meets it on present evidence |

Each score also has a range, which is how far it could move when the missing evidence arrives. The scores are judgements. The evidence they rest on is given beside them.

Weights, chosen by Claude from the emphasis in `INTENT.md`:

- **3:** fit in the frame, use on road and lane, dependability, service interval. These are the purpose of the project.
- **2:** realistic to manufacture, cost, risk.
- **1:** mass, peak power, power-to-weight and response, cruising efficiency, bought parts, gearbox carried over.

The total is the sum of score times weight, as a share of the most it could be. Two checks follow: whether the order changes with equal weights, and whether it changes when each option takes the end of its range that suits it least. A total cannot save an option that section 2 rules out.

## 4. Does any rule exclude an option?

No. "Clear" means no evidence against the option was found. "Open" means the rule could still exclude it.

| Rule | 1. Reworked original | 2. New internals | 3. Clean-sheet |
|---|---|---|---|
| K1 Fit | Clear: keeps the parts that carry the mounts and output shaft (D-12) | Clear, for the same reason | Open. As drawn, the cases overlap the lower frame beam by up to 8 mm (measured on scans), and the front tyre reaches the valve cover at about 265 of 298 mm of fork travel (calculated). A reshaped case and cover clear both on paper, by 1 to 7 mm. They are not adopted, and the thinner lower mount has not been checked for strength ([#60](https://github.com/rjbarbour/aprilia-450/issues/60)) |
| K2 Parts it cannot do without | **Open, and the rule most likely to decide.** One dealer lists the 450 cases, crank, heads and both gearbox shafts as no longer available (documented, [`data/bom.md`](../data/bom.md)). Two other dealers list the RXV 550 case pair for sale, but its stock, and whether 450 parts fit it, are unconfirmed ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)). The option needs sound originals or used parts | **Open.** A new crank could be made, but the cases, heads and gearbox are still needed | Open for the gearbox only, which is also the original |
| K3 Strength | Open. The 10,000 rpm limit cuts the inertia load to 76% of that at 11,500. The largest rod bearing load, at 3,000 rpm, stays. It is calculated as 36 kN ([results](../tools/modified/results.md)), which is too high: the raised inlet pressure used gives about 48 Nm there (calculated), against a published maximum of 42 Nm at any speed (documented, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)). No stress check of the original parts exists | Open. New pistons need a check at the pin; the remaining original parts are as option 1 | Open. The bearing wall has a fatigue factor of 1.11 with the raised inlet pressure and 1.52 without it, against a target of 1.5 (calculated, target assumed, [D-17](decisions.md)). The raised inlet case is too severe. At the published 42 Nm the factor would be about 1.26 (calculated, by straight-line interpolation, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)), still short |
| K4 Road use | Open. Full throttle gives 31 to 49 hp at 7,600 rpm ([results](../tools/cylinder/results.md)) against about 18 hp needed at 70 mph ([#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-7968399105); both calculated). Heat has not been worked out | Open, as option 1 | Open. 32 to 48 hp against the same 18 hp (calculated, same sources). No oil cooler is drawn, and the radiators' capacity is not known ([#13](https://github.com/rjbarbour/aprilia-450/issues/13)) |
| K5 Oil interval | Open. 25 hours is proposed against Aprilia's 15 (calculated from oil volume, [D-15](decisions.md); Aprilia's chart is in [reference data, section 8](reference/engine-reference-data.md)). That 15 is for sport use and is very likely the repeat change (documented figure, inferred meaning, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)). Aprilia halves it off road, to 7.5 hours; halving the proposal in the same way gives 12.5 (calculated). Oil analysis has to support either | Open, as option 1 | Open. No interval has been worked out |
| K6 Power | Open. About 49 to 54 hp, above both 45 and 41, but this rests on the claimed 55 (calculated, [#8](https://github.com/rjbarbour/aprilia-450/issues/8#issuecomment-8007872385)) | Open, the same | Open. 36 to 52 hp at 9,000 rpm, a range that includes both 45 and 41, from a model not yet matched to a real engine (calculated, [results](../tools/cylinder/results.md)) |
| K7 Known failures | Open. The commonest reported failure is coolant entering the oil at the case joint. The head gasket also crosses the joint between the case halves (documented, Aprilia's 2003 course, p. 31). Both can be resealed and checked, but the split cannot be removed ([failure record](reference/failure-record.md), [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)) | Open. New pistons are meant to deal with the early piston's weakness, once their pin area has been checked. They do nothing for the case joint | Open. No coolant passage was found in its cases, so it should not fail in that way; nothing has been built to confirm it. Its oil galleries cross the joint with sealant alone |
| K8 Gearbox | Clear | Clear | Open. The shafts are drawn 56.3 mm apart and the original gears need 53.75 (calculated, tooth size inferred, [#17](https://github.com/rjbarbour/aprilia-450/issues/17)). The cases can be redrawn |
| K9 Quotation | Open. No quotation has been asked for | Open | Open, and the hardest of the three. The owner's own estimate is "tens of thousands of pounds" for one engine (recalled, in the project conversation, 2026-12-23), and no quotation supports it |

The clean-sheet engine does not remove the need for an original engine. It still takes the gearbox from one.

## 5. Scores

The number in front is the score; the range follows in brackets. The reasons are judgements drawn from the evidence in section 4 and the sources named here.

| Outcome (weight) | 1 | 2 | 3 | Reason |
|---|---|---|---|---|
| Fits the frame and connections (3) | 3 (2–3) | 3 (2–3) | 1 (0–3) | The original fits already. The custom engine needs the changes in K1 and probably its own air box |
| Road and lane use (3) | 2 (1–3) | 2 (1–3) | 1 (0–3) | All have power for 70 mph on paper. In the custom engine, one firing at 2,000 rpm carries more energy than its rotating parts store (calculated, [#12](https://github.com/rjbarbour/aprilia-450/issues/12)), so slow running is unsolved. Owners and one magazine test report vibration on the original 450, cause unknown ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)) |
| Dependability (3) | 1 (0–2) | 1 (0–2) | 1 (0–2) | The original's worst failures are known, but rebuilding has no proven record. One engine that had been resealed and given DLC buckets locked up 60 hours later, cause not found (recalled by its owner on a forum, [#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)). The owner's engine kept failing after a full rebuild ([`INTENT.md`](../INTENT.md)). The custom engine is meant to avoid some of them, and has open faults of its own, and no engine has run to find the rest |
| Service interval (3) | 1 (0–2) | 1 (0–2) | 1 (0–3) | No option has evidence for halfway to a CRF300L. The custom engine has more freedom to carry extra oil |
| Realistic to manufacture (2) | 2 (0–3) | 2 (0–3) | 1 (0–2) | Repair work against a full set of castings. The custom cases have walls down to 2.0 mm (measured in the [model](../model/README.md)), and no foundry has seen them |
| Cost (2) | 3 (1–3) | 2 (1–3) | 0 (0–1) | Parts and outside services for option 2 are put at £3,000 to £5,000 (assumed; breakdown below the table). Option 1 leaves out the made-to-order pistons. Option 3 is the owner's estimate in K9 |
| Risk of ending without a running engine (2) | 2 (1–3) | 2 (1–2) | 0 (0–1) | Options 1 and 2 start from an engine that has run. Every custom part would be new and untested |
| Mass (1) | 3 (2–3) | 3 (2–3) | 1 (0–2) | Options 1 and 2 add about 0.7 kg of oil and a larger tank (calculated, [results](../tools/modified/results.md)). The custom engine is 36.4 kg as drawn (measured in the [model](../model/README.md), densities assumed), against 32.4 kg claimed for the original (documented, [reference data, section 14](reference/engine-reference-data.md)) |
| Peak power (1) | 2 (1–3) | 2 (1–3) | 1 (0–3) | See K6 |
| Power-to-weight and response (1) | 2 (1–3) | 2 (1–3) | 1 (0–3) | Follows from the two rows above. Response has not been calculated |
| Cruising efficiency (1) | 1 (0–3) | 1 (0–3) | 1 (0–3) | No fuel figure exists for any option |
| Bought parts (1) | 2 (1–2) | 2 (1–2) | 2 (1–3) | 50 of 55 lines standard or off the shelf for the modified engine, some no longer sold. 62 of 91 bought or carried over for the custom one, none confirmed to fit ([`data/bom.md`](../data/bom.md)) |
| Gearbox carried over (1) | 3 (2–3) | 3 (2–3) | 1 (0–3) | See K8 |

**How the £3,000 to £5,000 is made up.** It is Claude's allowance for option 2, not a quotation. Whether the dealer prices include VAT was not recorded.

| Item | Amount | Status |
|---|---|---|
| Lines marked renew or replace that have a price, times quantity, in [`data/parts.csv`](../data/parts.csv) | €2,258, about £1,960 | Prices documented, sum calculated |
| Four big-end half-shells at €36.86, from the note on their line in the same file | €147, about £130 | The same |
| Pair of forged pistons, using the [price for the 550](https://t12tech.com/products/aprilia%20sxv) | €500, about £440 | Price documented; its use for a 450 is assumed |
| Replating two barrels at [about £210 each](https://sjtrials.com/products/cylinder-plating-service) | £420 | Price documented |
| Items with no price: rod screws, valve springs, oil tank, flywheel weight, DLC coating, engine map | Up to about £2,050 | Assumed |
| Total | About £2,950 before the last line, £5,000 with it | Calculated at £0.87 to the euro (assumed) |

It leaves out labour, case or crank repair, dyno time, and any part found to be worn that the parts file marks as kept. Option 1 costs less by the difference between new pistons and keeping sound ones.

| Total, share of the most possible | 1 | 2 | 3 |
|---|---|---|---|
| Weighted, as set in section 3 | 67% | 64% | 29% |
| All outcomes weighted equally | 69% | 67% | 31% |
| Cost and risk left out | 63% | 63% | 35% |
| Dependability and service interval only | 33% | 33% | 33% |
| Weighted, every score at the low end | 28% | 28% | 1% |
| Weighted, every score at the high end | 90% | 88% | 81% |

## 6. How far the result can be trusted

- **Options 1 and 2 are not separated.** Three points is well inside the uncertainty. They are two stages of the same engine.
- **The lead over option 3 does not depend on the weights tried.** It stands with equal weights and with cost and risk left out.
- **It does depend on the missing evidence.** If everything unknown went against options 1 and 2, they would fall to 28%, level with the custom engine's 29% today. If everything also went in favour of the custom engine, it would lead by a wide margin.
- **The two outcomes that matter most do not separate the options.** The comparison says which engine is the cheaper and surer to try. It does not say which would be the more dependable.
- **Possible bias:** Claude recommended starting with the modified original earlier the same day (D-12), wrote these rules and gave the scores. The evidence on the custom engine is also harsher because more has been calculated for it. The independent review ([#29](https://github.com/rjbarbour/aprilia-450/issues/29#issuecomment-8013063225)) rechecked the totals and lowered the best case for options 1 and 2 on dependability. It changed no order.

## 7. What follows if the owner agrees

These are proposals. The choice is still open.

1. **First stage, option 1:** find out what failed on the owner's engine and what its rebuild included; inspect it; seal the cases; measure barrel height; fit DLC-coated buckets, new rod screws and the later seals; set the 10,000 rpm limit, 15/44 sprockets and larger oil fill of D-15. Keep the original pistons if they are sound and of the later type.
2. **Second stage, option 2:** 12:1 pistons, and other new internals only where a measurement asks for them.
3. **Custom engine:** carry on with the design at no outside cost. Ask for no castings or quotations until the first stage has shown what the original can do, or that it cannot be saved.

This settles which engine the design work puts first. Building one is outside the project unless the owner extends it (`INTENT.md`, section 7).

## 8. What would change the recommendation

| Finding | Effect |
|---|---|
| The cases cannot be sealed, or the crank is out of limits, and no used 450 part can be found | Rules out option 1. A bad crank leaves option 2, with a new crank. Bad cases leave option 3 or a complete used engine |
| The owner's engine failed again after its cases had been properly resealed, for the same reason | Counts heavily against options 1 and 2 under K7, because resealing is the main cure they offer |
| The gearbox is worn beyond use and no replacement can be found | Counts against all three |
| Oil analysis does not support an interval longer than the original's | Rules out options 1 and 2 under K5, unless the oil system can be changed further |
| The owner puts a product with long-term production ahead of the existing motorcycle | The outcomes and weights change, and the comparison has to be done again. Options 1 and 2 cannot be produced in number, because one dealer lists their main parts as no longer available |
| A foundry and machinist quote well below the owner's estimate | Raises option 3 on cost and manufacture. It would still trail: full marks on both would take it to 43% |
| A measurement or a later correction changes a figure used here | The score concerned is revised, and the change recorded on #7 |
