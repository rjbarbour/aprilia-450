# Comparison of the three engine options

Provisional comparison for issue #7, 2026-12-23. The choice belongs to the owner ([`INTENT.md`](../INTENT.md), section 6) and is recorded under issue #30.

**Recommendation:** take the reworked original (option 1) first and treat new internals (option 2) as its second stage. Keep the custom engine (option 3) as a design study and as the fallback. Nothing found so far rules any option out.

- Options 1 and 2 lead because they already fit the bike and cost far less. They do not lead on dependability or service interval, where all three options score the same.
- One fact could overturn this: whether the owner's original cases can be sealed and the crank reused. One dealer lists both parts for the RXV 450 as no longer available (documented).
- The result is provisional. No part of the owner's engine has been measured, and the review of the evidence (#29) is not done.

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
| K2 Parts it cannot do without | **Open, and the rule most likely to decide.** One dealer lists the 450 cases, crank, heads and both gearbox shafts as no longer available (documented, [`data/bom.md`](../data/bom.md)). The option needs sound originals or used parts | **Open.** A new crank could be made, but the cases, heads and gearbox are still needed | Open for the gearbox only, which is also the original |
| K3 Strength | Open. The 10,000 rpm limit cuts the inertia load to 76% of that at 11,500. The largest rod bearing load, about 36 kN at 3,000 rpm, stays (calculated, [results](../tools/modified/results.md)). No stress check of the original parts exists | Open. New pistons need a check at the pin; the remaining original parts are as option 1 | Open. The bearing wall has a fatigue factor of 1.11 with the raised inlet pressure and 1.52 without it, against a target of 1.5 (calculated, target assumed, D-17) |
| K4 Road use | Open. Full throttle gives 31 to 49 hp at 7,600 rpm against about 18 hp needed at 70 mph (calculated). Heat has not been worked out | Open, as option 1 | Open. 32 to 48 hp against the same 18 hp (calculated). No oil cooler is drawn, and the radiators' capacity is not known ([#13](https://github.com/rjbarbour/aprilia-450/issues/13)) |
| K5 Oil interval | Open. 25 hours is proposed against Aprilia's 15 (calculated from oil volume, D-15). It would be about 5 if Aprilia's "every 3 hours" heading is literal. Oil analysis has to support it | Open, as option 1 | Open. No interval has been worked out |
| K6 Power | Open. About 49 to 54 hp, but this rests on the claimed 55 (calculated) | Open, the same | Open. 36 to 52 hp at 9,000 rpm, from a model not yet matched to a real engine (calculated) |
| K7 Known failures | Open. The commonest reported failure is coolant entering the oil at the case joint. It depends on resealing the owner's cases ([failure record](reference/failure-record.md)) | Open. New pistons deal with the early piston's weakness, but not with the case joint | Open. No coolant passage was found in its cases, which avoids that failure. Its oil galleries cross the joint with sealant alone |
| K8 Gearbox | Clear | Clear | Open. The shafts are drawn 56.3 mm apart and the original gears need 53.75 (calculated, tooth size inferred, [#17](https://github.com/rjbarbour/aprilia-450/issues/17)). The cases can be redrawn |
| K9 Quotation | Open. No quotation has been asked for | Open | Open, and the hardest of the three. The owner's own estimate is "tens of thousands of pounds" for one engine, and no quotation supports it |

The clean-sheet engine does not remove the need for an original engine. It still takes the gearbox from one.

## 5. Scores

The number in front is the score; the range follows in brackets. The reasons are judgements drawn from the evidence in section 4 and the sources named here.

| Outcome (weight) | 1 | 2 | 3 | Reason |
|---|---|---|---|---|
| Fits the frame and connections (3) | 3 (2–3) | 3 (2–3) | 1 (0–3) | The original fits already. The custom engine needs the changes in K1 and probably its own air box |
| Road and lane use (3) | 2 (1–3) | 2 (1–3) | 1 (0–3) | All have power for 70 mph on paper. In the custom engine, one firing at 2,000 rpm carries more energy than its rotating parts store (calculated, [#12](https://github.com/rjbarbour/aprilia-450/issues/12)), so slow running is unsolved |
| Dependability (3) | 1 (0–3) | 1 (0–3) | 1 (0–2) | The original's worst failures are known and look curable, but only if its cases seal. The custom engine avoids some of them and has open faults of its own, and no engine has run to find the rest |
| Service interval (3) | 1 (0–2) | 1 (0–2) | 1 (0–3) | No option has evidence for halfway to a CRF300L. The custom engine has more freedom to carry extra oil |
| Realistic to manufacture (2) | 2 (0–3) | 2 (0–3) | 1 (0–2) | Repair work against a full set of castings. The custom cases have walls down to 2.0 mm (measured in the model), and no foundry has seen them |
| Cost (2) | 3 (1–3) | 2 (1–3) | 0 (0–1) | Parts and outside services for option 2 are put at £3,000 to £5,000 (assumed, from dealer prices and allowances, without labour, case or crank repair, or dyno time). Option 1 leaves out the made-to-order pistons. Option 3 is the owner's estimate in K9 |
| Risk of ending without a running engine (2) | 2 (1–3) | 2 (1–2) | 0 (0–1) | Options 1 and 2 start from an engine that has run. Every custom part would be new and untested |
| Mass (1) | 3 (2–3) | 3 (2–3) | 1 (0–2) | About 0.7 kg more oil and a larger tank (calculated), against 36.4 kg as drawn for the custom engine (measured in the model, densities assumed) and 32.4 kg claimed for the original (documented) |
| Peak power (1) | 2 (1–3) | 2 (1–3) | 1 (0–3) | See K6 |
| Power-to-weight and response (1) | 2 (1–3) | 2 (1–3) | 1 (0–3) | Follows from the two rows above. Response has not been calculated |
| Cruising efficiency (1) | 1 (0–3) | 1 (0–3) | 1 (0–3) | No fuel figure exists for any option |
| Bought parts (1) | 2 (1–2) | 2 (1–2) | 2 (1–3) | 50 of 55 lines standard or off the shelf for the modified engine, some no longer sold. 62 of 91 bought or carried over for the custom one, none confirmed to fit ([`data/bom.md`](../data/bom.md)) |
| Gearbox carried over (1) | 3 (2–3) | 3 (2–3) | 1 (0–3) | See K8 |

| Total, share of the most possible | 1 | 2 | 3 |
|---|---|---|---|
| Weighted, as set in section 3 | 67% | 64% | 29% |
| All outcomes weighted equally | 69% | 67% | 31% |
| Cost and risk left out | 63% | 63% | 35% |
| Dependability and service interval only | 33% | 33% | 33% |
| Weighted, every score at the low end | 28% | 28% | 1% |
| Weighted, every score at the high end | 94% | 92% | 81% |

## 6. How far the result can be trusted

- **Options 1 and 2 are not separated.** Three points is well inside the uncertainty. They are two stages of the same engine.
- **The lead over option 3 does not depend on the weights tried.** It stands with equal weights and with cost and risk left out.
- **It does depend on the missing evidence.** If everything unknown went against options 1 and 2, they would fall to 28%, level with the custom engine's 29% today. If everything also went in favour of the custom engine, it would lead by a wide margin.
- **The two outcomes that matter most do not separate the options.** The comparison says which engine is the cheaper and surer to try. It does not say which would be the more dependable.
- **Possible bias:** Claude recommended starting with the modified original earlier the same day (D-12), wrote these rules and gave the scores. The evidence on the custom engine is also harsher because more has been calculated for it. An independent review should test both.

## 7. What follows if the owner agrees

These are proposals. The choice is still open.

1. **First stage, option 1:** inspect the engine; seal the cases; measure barrel height; fit DLC-coated buckets, new rod screws and the later seals; set the 10,000 rpm limit, 15/44 sprockets and larger oil fill of D-15. Keep the original pistons if they are sound and of the later type.
2. **Second stage, option 2:** 12:1 pistons, and other new internals only where a measurement asks for them.
3. **Custom engine:** carry on with the design at no outside cost. Ask for no castings or quotations until the first stage has shown what the original can do, or that it cannot be saved.

This settles which engine the design work puts first. Building one is outside the project unless the owner extends it (`INTENT.md`, section 7).

## 8. What would change the recommendation

| Finding | Effect |
|---|---|
| The cases cannot be sealed, or the crank is out of limits, and no used 450 part can be found | Rules out option 1. A bad crank leaves option 2, with a new crank. Bad cases leave option 3 or a complete used engine |
| The gearbox is worn beyond use and no replacement can be found | Counts against all three |
| Oil analysis does not support an interval longer than the original's | Rules out options 1 and 2 under K5, unless the oil system can be changed further |
| The owner puts a product with long-term production ahead of the existing motorcycle | The outcomes and weights change, and the comparison has to be done again. Options 1 and 2 cannot be produced in number, because one dealer lists their main parts as no longer available |
| A foundry and machinist quote well below the owner's estimate | Raises option 3 on cost and manufacture. It would still trail: full marks on both would take it to 43% |
| The evidence review (#29) corrects a figure used here | The score concerned is revised, and the change recorded on #7 |
