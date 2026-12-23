# Comparison of the three engine options

Provisional comparison for issue #7. The choice belongs to the owner (`INTENT.md`, section 6) and is recorded under issue #30.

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
