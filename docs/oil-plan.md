# Oil filter and oil analysis plan for the modified original engine

Draft of 2026-12-25 for issue [#76](https://github.com/rjbarbour/aprilia-450/issues/76), written by Claude. The owner has not reviewed it. Nothing here has been bought, fitted or tested.

**Keep Aprilia's paper filter element and fit a new one at every oil change. Send an oil sample to a laboratory at 12 and 25 hours. Lengthen the 25-hour interval only after three good samples in a row.** Two points stay open because they need the motorcycle: the shape of the larger oil tank, and whether oil can get past a blocked filter.

The volume of 2.1 litres and the intervals of 25 hours, 2,500 km and about 5,000 km come from decision D-15. Figures marked calculated are in [`tools/modified/oilplan.md`](../tools/modified/oilplan.md).

## 1. Filter

**The original filter is one paper element, Aprilia 9150166, in a housing on the clutch side.** A spring, 9150167, holds it against its seat (documented, parts catalogue 2006-07, group 29.39). Two copies are on sale:

| Element | Outside x length | Price on 2026-12-25 |
|---|---|---|
| [MAHLE OX 805](https://moto.autodoc.co.uk/mahle-original/11804109) | 44 x 47.4 mm (documented, retailer) | £8.99 |
| [HifloFiltro HF563](https://moto.autodoc.co.uk/hiflofiltro/13759540) | 45 x 49 mm (documented, retailer) | £8.29 |

**The element is large enough for hot oil.** It has about 150 to 320 cm² of paper (calculated; the number of folds is assumed). At the rev limit each cm² would pass about 0.04 to 0.08 l/min (calculated, with the custom engine's pump flow standing in). Usual car filters pass 0.06 to 0.1 (recalled). A larger filter is therefore not proposed.

**No bypass valve is listed for it.** A bypass valve lets oil past a filter that is blocked, so that the bearings still get oil. Usual ones open at 55 to 103 kPa (documented, [FRAM](https://www.fram.com/vehicle-maintenance-center/post/the-role-of-the-oil-filter-bypass-valve-in-engine-protection)). The catalogue lists a pressure adjusting piston and an anti-return valve, but no bypass valve. The spring may do that job by letting the element lift off its seat, but nothing read so far says so.

This matters most with cold oil. Near 0 °C even a clean element would lose about 70 to 140 kPa (calculated, with an assumed oil thickness and flow). Until the engine is warm, keep the engine speed low.

**To settle the bypass at the next oil change,** without opening the engine:

1. Note which way the oil flows through the element, and whether the element could move against the spring.
2. Measure the diameter of its seat, and the force of the spring at its fitted length.
3. Compare the force with the table in [`oilplan.md`](../tools/modified/oilplan.md). If the pressure acts on the 19 mm hole, a spring of 16 to 29 N would act as a usual bypass valve. If it acts on the whole end, the figure is 84 to 157 N (calculated).

If oil cannot get past the element, it needs a bypass valve before the interval goes beyond 25 hours. A new filter cover that carries one is the first route to look at (proposed, not checked for space).

**Magnetic drain plugs** in the engine and the tank stay in the draft. The catalogue does not say whether the original plugs are magnetic.

## 2. Oil tank

The added 0.85 litres of oil weighs 0.7 kg, and a separate aluminium box for it about 0.5 to 0.6 kg with its ports, brackets and hose. Together that is about 1.2 to 1.3 kg (calculated for a plain box; its sides, wall and fittings are assumed). A single larger tank in place of the original could weigh less. The shape and place wait for the space on the motorcycle to be measured (#78).

## 3. When to take samples

**Start with fresh oil once the starting fault is cured.** An engine that cranks without firing, or fires on one cylinder, washes petrol into its oil (inferred). Change the oil and filter then, and count the hours from there. Keep a sample of the new oil from the same batch, because the laboratory needs its thickness to compare with.

| Sample | When | What else to do |
|---|---|---|
| 0 | New oil, from the bottle | Send it with sample 1 |
| 1 | 12 hours | Fit a new filter element, top up the oil, and cut the old element open |
| 2 | 25 hours, at the oil change | Cut the filter open |
| 3 | 25 hours after that, at the next change | Cut the filter open |
| Later | At every change, and half way through the first interval of each longer step | Cut the filter open |

The sample at 12 hours is Aprilia's 15-hour interval scaled for the extra oil and halved for off-road use (calculated, D-15).

**How to take one:**

1. Warm the engine on a ride. A sample taken after a cold start can show more petrol than there is ([documented](https://www.raceyear.app/blog/race-engine-oil-analysis)).
2. Clean round the tank's drain plug. Let the first oil run away and catch the sample from the middle of the flow.
3. Write down the hours and kilometres on the oil, the hours on the engine, and the oil added since the last change.
4. Take it from the same place in the same way each time.

**Cutting the filter open** is needed as well as the sample. The usual laboratory method for metals does not see particles larger than about 5 µm ([documented](https://www.azom.com/article.aspx?ArticleID=3394); the page prints the unit as mm, taken here as a misprint). Unfold the paper, wash it in clean solvent and run a magnet through what comes out. Photograph it each time.

## 4. Which laboratory

Use the [engine oil analysis kit from oilsampling.co.uk](https://www.oilsampling.co.uk/store/Engine-Oil-Analysis-Kit-p170994399), at £35.75 a sample. It covers metals, magnetic debris, thickness at 40 °C, water, petrol and soot (documented, read 2026-12-25). The page does not say whether VAT is included. The three samples needed before the first longer step cost about £107, plus one more kit for the new oil.

The [Millers kit](https://www.northamptonmotorsport.com/product/millers-oils-analysis-kit-vision-oils/) costs £39.95 plus VAT. Its page does not say that it measures petrol in the oil. Use one laboratory throughout, because results from two may differ (inferred).

## 5. How to read the result

**No limits for this engine were found.** The metal limits below are general ones for engines, from [Petro-Canada Lubricants](https://petrocanadalubricants.com/en-gb/lube-source-handbook/automotive/introduction/used-oil-analysis) (documented). They are a starting point. The change from one sample to the next matters more, and at least three samples are needed to see one ([documented](https://www.stle.org/files/TLTArchives/2012/05_May/Cover_Story.aspx)).

For the metals, "good" means that a steady rise would still be inside the limit at the end of the next, longer interval. All figures are parts per million.

| Metal | Limit | Good at 12 hours, for 25 hours | Good at 25 hours, for 2,500 km | Good at 2,500 km, for 5,000 km | Where it may come from (inferred) |
|---|---|---|---|---|---|
| Iron | 100 | up to 48 | up to 40 | up to 50 | Crank, camshafts, buckets, timing gears, chains, oil pump |
| Copper | 20 | 9 | 8 | 10 | Main and rod bearing shells, bushes |
| Lead | 25 | 12 | 10 | 12 | Bearing shells |
| Tin | 10 | 4 | 4 | 5 | Bearing shells |
| Aluminium | 20 | 9 | 8 | 10 | Pistons, cases |
| Chromium | 10 | 4 | 4 | 5 | Piston rings |
| Silicon | 20 | 9 | 8 | 10 | Dust past the air filter; also silicone sealant after a rebuild |

The "good" columns are calculated at an average of 40 km/h (assumed) and rounded down. That speed makes 2,500 km about 62 hours and 5,000 km 125 hours.

| Test | Good | Watch | Act | Basis of the limits |
|---|---|---|---|---|
| Petrol in the oil | under 2% | 2 to 5% | over 5% | 2%: laboratory guide in the article above. 5%: Petro-Canada |
| Thickness at 40 °C, against the new oil | within 10% | 10 to 25% | over 25% | 10%: the same article. 25%: Petro-Canada |
| Water | under 0.1% | 0.1 to 0.3% | over 0.3% | 0.1%: Petro-Canada. 0.3%: the same article |
| Each metal | up to the "good" figure | between that and the limit | over the limit | Petro-Canada, and the sum above |
| Filter and magnet | Fine grey paste only | More than last time | Flakes or slivers that can be picked up | Chosen here |

If oil was added between changes, correct each metal first: multiply it by 1.06 for 0.25 litres, 1.12 for 0.5 litres or 1.24 for 1 litre (calculated).

**One comparison is available.** A Honda CRF450L showed 29 of iron, 6 of copper, 20 of aluminium and 11 of silicon after 1,000 miles, with 2% petrol ([documented, Blackstone report](https://pyr8moto.com/docs/2019%20CRF450L%20-%20NetMagi%20Oil%20Analysis.pdf)). The laboratory put the aluminium down to running in. Its average for that model at about 580 miles has 24 of copper, which is over the general limit. So a high first reading of one metal is a reason to sample again, not proof of a fault.

## 6. What to do with it

**Lengthen the interval by one step** when all of these hold:

1. The last three samples are good in every row. For the step from 25 hours to 2,500 km these are samples 1, 2 and 3. For the step to 5,000 km they are all taken on the 2,500 km interval.
2. No metal has risen, for the same hours on the oil, in two samples running.
3. The filters and magnets are good.
4. The question of the filter bypass in section 1 is settled.

The 5,000 km step is for road use only. For off-road, wet or dusty riding stay at 2,500 km, as Aprilia asks for half its intervals there (documented, reference data section 8).

**Keep the interval** when anything is in the "watch" column. Take the next sample half way through the interval. Two "watch" results running for the same row count as "act".

**Shorten the interval** when anything is in the "act" column. Change the oil and filter now, and make the next interval half as long. Then look for the cause:

| Result | First things to check |
|---|---|
| Petrol, or oil that has thinned | A cylinder that misfires, a leaking injector, short cold rides |
| Oil that has thickened | Oil too hot: read its temperature on a 70 mph ride (D-30) |
| Silicon with aluminium or iron | Air filter, its seal and the inlet joints |
| Iron alone | Camshaft lobes, buckets and rockers, through the head covers |
| Copper, lead and tin together | Oil pressure when hot. Do not ride until it is known |
| Water | Short cold rides first, then the water pump seals (D-18) |

**Stop the engine and do not ride** if the filter holds flakes or slivers, or if the oil pressure warning light comes on when the oil is hot. Find the source before the engine runs again.

After any work that opens the engine, go back to sample 1.

## 7. What would change this plan

- An Aprilia limit, or samples from another RXV or SXV engine, would replace the general limits.
- An oil temperature above 130 °C on the road would hold the interval at 25 hours or less, whatever the first samples say, until the oil cooler of D-30 is fitted (proposed).
- A measured spring and seat would settle the filter bypass.
