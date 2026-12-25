# Gearbox bearings of the modified engine: results

Written by `gearbox.py`; do not edit by hand. Every figure is calculated unless marked, from uncalibrated torques and many assumed inputs. Nothing has been built or measured.

**The bearings Aprilia fitted reach 734 h as a set at 48 N m, against a target of 500 h.** With D-30's roller bearing at the clutch end of the input shaft they reach 1,158 h. The earlier figure of about 340 h took the bearing beside the sprocket for a ball bearing and used the custom engine's positions along the shafts. Aprilia fitted a roller bearing there (documented, reference data section 11).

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
| Ordinary ball bearing beside the sprocket, not Aprilia's | 462 | 396 | 341 | 1,467 | 1,637 | 541 | 8,919 |
| As Aprilia fitted them | 961 | 839 | 734 | 1,467 | 1,637 | 8,780 | 8,919 |
| Roller bearing at the clutch end, D-30 | 1,642 | 1,371 | 1,158 | 1,467 | 35,050 | 8,780 | 8,919 |
| Ball bearing with more balls at the clutch end, 15.8 kN | 1,047 | 909 | 792 | 1,467 | 1,991 | 8,780 | 8,919 |
| Roller bearing at the input shaft's left end only, 20 kN | 1,487 | 1,355 | 1,231 | 19,179 | 1,637 | 8,780 | 8,919 |
| D-30, and a roller bearing at the input shaft's left end, 20 kN | 4,798 | 4,210 | 3,693 | 19,179 | 35,050 | 8,780 | 8,919 |

The two bearings of the input shaft now set the life. An ordinary ball bearing in place of Aprilia's roller bearing would become the weakest by far, and would bring the set down to 341 h. The parts catalogue names Aprilia's bearing "Ball bearing" (documented), so the replacement has to be matched by part number or by the marking on the ring.

## Torque limit

The set reaches 500 h as long as the torque in the ride's full-throttle state stays below 57 N m with Aprilia's bearings and 65 N m with D-30's. The limit would be 40 N m with an ordinary ball bearing beside the sprocket. A limit in the lower gears alone changes none of these lives, because the ride's full throttle is all in gear 4. The table shows what each gear costs: the hours of full throttle in that gear alone, at 48 N m and 7,485 rpm, that use up the set's rating life.

| Gear | Set, as fitted, h | Shortest | Set with D-30, h | Shortest | Input shaft, left, load, kN | Input shaft, clutch side, load, kN | Output shaft, sprocket side, load, kN | Output shaft, right, load, kN |
|---|---|---|---|---|---|---|---|---|
| 1 | 8 | Input shaft, clutch side | 32 | Output shaft, right | 1.4 | 8.5 | 10.9 | 6.2 |
| 2 | 10 | Input shaft, left | 10 | Input shaft, left | 5.3 | 3.3 | 10.9 | 1.7 |
| 3 | 28 | Input shaft, clutch side | 56 | Input shaft, left | 2.7 | 4.8 | 7.7 | 2.9 |
| 4 | 31 | Input shaft, left | 39 | Input shaft, left | 3.3 | 3.7 | 7.1 | 1.9 |
| 5 | 32 | Input shaft, clutch side | 111 | Output shaft, right | 1.2 | 5.2 | 4.9 | 3.2 |

**The gear in which the engine is used hard matters as much as the torque.** The next table spreads the same 3% of full throttle over the gears instead of keeping it in gear 4: 10%, 30%, 30%, 30%, 0% of it from first gear to fifth (assumed), at the same engine speed. First gear is held to 35 N m, at which the tyre slips.

| Torque limit, with full throttle spread over the gears | Set, as fitted, h | Set with D-30, h |
|---|---|---|
| none | 492 | 715 |
| 42 N m in first and second | 576 | 905 |
| 36 N m in first and second | 660 | 1,127 |

## Gearing

The same road speeds with another rear sprocket, at the upper estimate of the torque. A larger rear sprocket raises the engine's speed and lowers its torque at each steady speed.

| Sprockets | Engine speed at full throttle, rpm | Torque there, N m | Set, as fitted, h | Set with D-30, h |
|---|---|---|---|---|
| 15/42 | 7,145 | 48.5 | 721 | 1,158 |
| 15/44 | 7,485 | 48.0 | 734 | 1,158 |
| 15/46 | 7,826 | 47.5 | 746 | 1,157 |
| 15/48 | 8,166 | 46.6 | 772 | 1,183 |

## Planned renewal

Most of these failures come at random and not from age, because the Weibull slope is close to 1 (recalled). New bearings at half time therefore remove little of the risk of fatigue. Renewal still makes sense for wear, dirt and damage, which this sum leaves out.

| Bearings and life of the set | Weibull slope | Chance of a failure within 500 h | The same, with all four renewed at 250 h |
|---|---|---|---|
| As fitted, 734 h | 1.11 | 6.6% | 6.2% |
| As fitted, 734 h | 1.50 | 5.7% | 4.1% |
| D-30, 1,158 h | 1.11 | 4.1% | 3.8% |
| D-30, 1,158 h | 1.50 | 2.9% | 2.1% |
| As fitted, with a shock factor of 2, 308 h | 1.11 | 16.5% | 15.4% |
| As fitted, with a shock factor of 2, 308 h | 1.50 | 19.6% | 14.3% |

## Adventure tuning, and the custom engine

The adventure rows use the ride of `tools/tunings`, whose working life is 1,000 h (proposal). The custom engine is drawn with a roller bearing beside the sprocket and a ball bearing at the clutch end, so its first column is the engine as drawn.

| Engine and tuning | Roller beside the sprocket only, h | Roller at the clutch end as well, h |
|---|---|---|
| Custom, sport, at 47 N m | 649 | 2,297 |
| Modified original, adventure, at 42 N m | 864 | 1,925 |
| Custom, adventure, at 42 N m | 693 | 2,702 |

## What the result depends on

One input changed at a time, at 48 N m.

| Change | Set, as fitted, h | Reaches 500 h | Set with D-30, h | Reaches 500 h |
|---|---|---|---|---|
| As above | 734 | yes | 1,158 | yes |
| Full throttle for 6% of the time | 431 | **no** | 615 | yes |
| Full throttle for 10% of the time | 277 | **no** | 378 | **no** |
| Shock factor 1 | 2,498 | yes | 3,970 | yes |
| Shock factor 2 | 308 | **no** | 482 | **no** |
| Roller bearings rated at 28.6 kN | 710 | yes | 1,082 | yes |
| Bearing beside the sprocket at 69.4 mm, not 68.6 | 734 | yes | 1,157 | yes |
| Gears and bearings where the custom engine draws them | 634 | yes | 2,243 | yes |

## Tilt of the shafts in the bearings

A roller bearing stands less tilt than a ball bearing. SKF's guide for a roller bearing of this series is 4 minutes of arc (documented), and SKF gives no figure for the NUP type. The shafts are taken as plain bars of 25 and 21 mm (assumed), without the stiffness of the gears. The results are in minutes of arc.

| Shaft | Load | Left bearing | Right bearing |
|---|---|---|---|
| Input shaft | Hardest first-gear pull, 35 N m | 1.3 to 2.7 | 1.9 to 3.8 |
| Input shaft | Full throttle in gear 4, 48 N m | 2.2 to 4.4 | 1.5 to 3.0 |
| Output shaft | Hardest first-gear pull, 35 N m | 4.4 to 8.8 | 2.5 to 5.1 |
| Output shaft | Full throttle in gear 4, 48 N m | 3.4 to 6.9 | 3.0 to 6.1 |

The tilt at the clutch end of the input shaft, where D-30 puts the NUP bearing, is in the right-hand column. The roller bearing beside the sprocket is in the left-hand column of the output shaft. The hardest pull puts that bearing past SKF's guide, for a short time. Aprilia fitted a roller bearing there all the same.
