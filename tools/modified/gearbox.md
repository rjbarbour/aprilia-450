# Gearbox bearings of the modified engine: results

Written by `gearbox.py`; do not edit by hand. Every figure is calculated unless marked, from uncalibrated torques and many assumed inputs. Nothing has been built or measured.

**The bearings Aprilia fitted reach 778 h as a set at 48 N m, against a target of 500 h.** With D-30's roller bearing at the clutch end of the input shaft they reach 1,381 h. The earlier figure of about 340 h took the bearing beside the sprocket for a ball bearing and used the custom engine's positions along the shafts. Aprilia fitted a roller bearing there (documented, reference data section 11).

## Checks

| Check |  |
|---|---|
| The life of the input shaft's left bearing agrees with a sum by hand | pass |
| With the bearings of the modified engine in tools/duty, the lives are those of tools/duty | pass |
| A roller bearing at the clutch end changes that bearing's life and no other | pass |
| A plain shaft with a central load tilts at its bearings by PL²/16EI | pass |
| One failure in ten at the rating life | pass |

## Bearings

Hours of rating life (ISO 281) over the reference ride of `tools/duty`, with its shock factor of 1.5 (assumed). The ride spends 3% of its time at full throttle, in gear 4 at 7,485 rpm (assumed). The torque there is the 42 N m working limit, the raised inlet of `tools/duty`, or the upper estimate of `tools/airflow`. The four bearings are a set, whose life ends when the chance that one has failed reaches 10%.

| Bearings | Set at 42 N m, h | Set at 45 N m, h | Set at 48 N m, h | Input shaft, left, at 48 N m, h | Input shaft, clutch side, at 48 N m, h | Output shaft, sprocket side, at 48 N m, h | Output shaft, right, at 48 N m, h |
|---|---|---|---|---|---|---|---|
| Ordinary ball bearing beside the sprocket, not Aprilia's | 470 | 404 | 350 | 1,867 | 1,485 | 542 | 8,928 |
| As Aprilia fitted them | 1,004 | 882 | 778 | 1,867 | 1,485 | 8,812 | 8,928 |
| Roller bearing at the clutch end, D-30 | 1,936 | 1,625 | 1,381 | 1,867 | 31,230 | 8,812 | 8,928 |
| Ball bearing with more balls at the clutch end, 15.8 kN | 1,109 | 969 | 852 | 1,867 | 1,807 | 8,812 | 8,928 |
| Roller bearing at the input shaft's left end only, 20 kN | 1,402 | 1,274 | 1,158 | 25,074 | 1,485 | 8,812 | 8,928 |
| D-30, and a roller bearing at the input shaft's left end, 20 kN | 4,899 | 4,312 | 3,803 | 25,074 | 31,230 | 8,812 | 8,928 |

The two bearings of the input shaft now set the life. An ordinary ball bearing in place of Aprilia's roller bearing would become the weakest by far, and would bring the set down to 350 h. The parts catalogue names Aprilia's bearing "Ball bearing" (documented), so the replacement has to be matched by part number or by the marking on the ring.

## Torque limit

The set reaches 500 h as long as the torque in the ride's full-throttle state stays below 58 N m with Aprilia's bearings and 69 N m with D-30's. The limit would be 41 N m with an ordinary ball bearing beside the sprocket. A limit in the lower gears alone changes none of these lives, because the ride's full throttle is all in gear 4. The table shows what each gear costs: the hours of full throttle in that gear alone, at 48 N m and 7,485 rpm, that use up the set's rating life.

| Gear | Set, as fitted, h | Shortest | Set with D-30, h | Shortest | Input shaft, left, load, kN | Input shaft, clutch side, load, kN | Output shaft, sprocket side, load, kN | Output shaft, right, load, kN |
|---|---|---|---|---|---|---|---|---|
| 1 | 7 | Input shaft, clutch side | 32 | Output shaft, right | 1.2 | 8.6 | 10.8 | 6.2 |
| 2 | 12 | Input shaft, left | 13 | Input shaft, left | 4.9 | 3.6 | 10.9 | 1.7 |
| 3 | 28 | Input shaft, clutch side | 64 | Input shaft, left | 2.5 | 5.0 | 7.7 | 2.9 |
| 4 | 34 | Input shaft, left | 48 | Input shaft, left | 3.1 | 3.9 | 7.1 | 1.9 |
| 5 | 31 | Input shaft, clutch side | 113 | Output shaft, right | 1.1 | 5.2 | 4.9 | 3.2 |

**The gear in which the engine is used hard matters as much as the torque.** The next table spreads the same 3% of full throttle over the gears instead of keeping it in gear 4: 10%, 30%, 30%, 30%, 0% of it from first gear to fifth (assumed), at the same engine speed. First gear is held to 35 N m, at which the tyre slips.

| Torque limit, with full throttle spread over the gears | Set, as fitted, h | Set with D-30, h |
|---|---|---|
| none | 536 | 862 |
| 42 N m in first and second | 616 | 1,079 |
| 36 N m in first and second | 693 | 1,331 |

## Gearing

The same road speeds with another rear sprocket, at the upper estimate of the torque. A larger rear sprocket raises the engine's speed and lowers its torque at each steady speed.

| Sprockets | Engine speed at full throttle, rpm | Torque there, N m | Set, as fitted, h | Set with D-30, h |
|---|---|---|---|---|
| 15/42 | 7,145 | 48.3 | 766 | 1,387 |
| 15/44 | 7,485 | 47.9 | 778 | 1,381 |
| 15/46 | 7,826 | 47.6 | 789 | 1,375 |
| 15/48 | 8,166 | 46.7 | 816 | 1,405 |

## Planned renewal

Most of these failures come at random and not from age, because the Weibull slope is close to 1 (recalled). New bearings at half time therefore remove little of the risk of fatigue. Renewal still makes sense for wear, dirt and damage, which this sum leaves out.

| Bearings and life of the set | Weibull slope | Chance of a failure within 500 h | The same, with all four renewed at 250 h |
|---|---|---|---|
| As fitted, 778 h | 1.11 | 6.2% | 5.8% |
| As fitted, 778 h | 1.50 | 5.3% | 3.8% |
| D-30, 1,381 h | 1.11 | 3.3% | 3.1% |
| D-30, 1,381 h | 1.50 | 2.3% | 1.6% |
| As fitted, with a shock factor of 2, 326 h | 1.11 | 15.6% | 14.5% |
| As fitted, with a shock factor of 2, 326 h | 1.50 | 18.1% | 13.2% |

## Adventure tuning, and the custom engine

The adventure rows use the ride of `tools/tunings`, whose working life is 1,000 h (proposal). The custom engine is drawn with a roller bearing beside the sprocket and a ball bearing at the clutch end, so its first column is the engine as drawn.

| Engine and tuning | Roller beside the sprocket only, h | Roller at the clutch end as well, h |
|---|---|---|
| Custom, sport, at 47 N m | 653 | 2,311 |
| Modified original, adventure, at 42 N m | 872 | 2,181 |
| Custom, adventure, at 42 N m | 693 | 2,702 |

## What the result depends on

One input changed at a time, at 48 N m.

| Change | Set, as fitted, h | Reaches 500 h | Set with D-30, h | Reaches 500 h |
|---|---|---|---|---|
| As above | 778 | yes | 1,381 | yes |
| Full throttle for 6% of the time | 465 | **no** | 742 | yes |
| Full throttle for 10% of the time | 302 | **no** | 458 | **no** |
| Shock factor 1 | 2,649 | yes | 4,756 | yes |
| Shock factor 2 | 326 | **no** | 573 | yes |
| Roller bearings rated at 28.6 kN | 751 | yes | 1,272 | yes |
| Bearing beside the sprocket at 69.4 mm, not 68.6 | 778 | yes | 1,380 | yes |
| Gears and bearings where the custom engine draws them | 636 | yes | 2,249 | yes |

## Tilt of the shafts in the bearings

A roller bearing stands less tilt than a ball bearing. SKF's guide for a roller bearing of this series is 4 minutes of arc (documented), and SKF gives no figure for the NUP type. The shafts are taken as plain bars of 25 and 21 mm (assumed), without the stiffness of the gears. The results are in minutes of arc.

| Shaft | Load | Left bearing | Right bearing |
|---|---|---|---|
| Input shaft | Hardest first-gear pull, 35 N m | 1.4 to 2.9 | 2.1 to 4.2 |
| Input shaft | Full throttle in gear 4, 48 N m | 2.8 to 5.6 | 2.0 to 4.0 |
| Output shaft | Hardest first-gear pull, 35 N m | 4.4 to 8.8 | 2.5 to 5.1 |
| Output shaft | Full throttle in gear 4, 48 N m | 3.4 to 6.9 | 3.0 to 6.1 |

The tilt at the clutch end of the input shaft, where D-30 puts the NUP bearing, is in the right-hand column. The roller bearing beside the sprocket is in the left-hand column of the output shaft. The hardest pull puts that bearing past SKF's guide, for a short time. Aprilia fitted a roller bearing there all the same.
