# Bearing loads and balance: results

Written by `bearing_loads.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json` and the uncalibrated pressures in `tools/cylinder`. The original's piston, rod and crank masses are assumed.

## Checks

| Check | Result | |
|---|---|---|
| Firing order | Rear top dead centre in the model is 283.0° after the front; documented 283° | pass |
| Momentum | Sum of bearing, bore and head forces against the rate of change of momentum: largest gap 2e-11 of the peak | pass |
| Gas load cancels | Gas pressure adds 4e-16 of itself to the shaking force; it should add nothing | pass |
| Work | Mean torque against the work done by the gas: gap 6e-15 | pass |
| Hand formula | Rod load at top dead centre with no gas, 9,000 rpm: 20,005 N, two-mass formula 20,005 N | pass |
| Long-rod limit | Very long rod, massless, pistons balanced by one piston's worth of counterweight: a steady 0.2250 of one piston's force is left; cos 77° = 0.2250 | pass |
| Missing status | An input without evidence status stops the script | pass |

## Balance

Unbalance is mass times distance from the crank's axis, on the side away from the crankpin.

| Item | g mm |
|---|---|
| Needed for the rotating ends of both rods | 18,335 |
| Needed as well for the pistons and upper rod ends (77° V: one cylinder's worth) | 10,787 |
| Best value found, smallest peak shaking force | 27,750 |
| Crank as drawn | 8,596 (31% of the best value) |

One rod with cap, shells and bolts is 522 g, mass centre 30.3 mm from the big end; 152 g counts as reciprocating and 370 g as rotating. One piston with pin, rings and clips is 284 g.

| Speed | Shaking force as drawn, N | With the best counterweight, N | Rocking couple as drawn, N m |
|---|---|---|---|
| 3,000 | 2,361 | 471 | 13.8 |
| 5,000 | 6,559 | 1,308 | 38.2 |
| 7,600 | 15,153 | 3,023 | 88.3 |
| 9,000 | 21,250 | 4,239 | 123.8 |

The crank is short by 19,154 g mm. Heavy-metal plugs centred 45 mm from the axis would need 44.1 cm³ in all, replacing steel, and would add 426 g (calculated from a recalled density).

## Custom engine, as drawn

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 3,000 | full throttle, untuned | 26.2 (44) | 16.0 (18) | 16.0 (18) | 3.1 | 2.2 |
| 3,000 | full throttle, raised inlet | 33.9 (57) | 20.7 (23) | 20.7 (23) | 3.8 | 2.9 |
| 3,000 | full throttle, raised inlet, fast early burn | 41.8 (70) | 25.5 (28) | 25.5 (28) | 4.0 | 2.9 |
| 3,000 | strongest cycle, raised inlet | 41.1 (69) | 25.1 (28) | 25.1 (28) | 4.4 | 3.5 |
| 3,000 | no gas load | 2.2 (4) | 1.3 (1) | 1.3 (1) | 1.1 | 0.1 |
| 5,000 | full throttle, untuned | 22.9 (38) | 14.2 (16) | 14.2 (16) | 4.1 | 2.1 |
| 5,000 | full throttle, raised inlet | 30.4 (51) | 18.7 (20) | 18.7 (20) | 4.8 | 2.7 |
| 5,000 | full throttle, raised inlet, fast early burn | 38.3 (64) | 23.5 (26) | 23.5 (26) | 5.0 | 2.7 |
| 5,000 | strongest cycle, raised inlet | 37.7 (63) | 23.2 (25) | 23.2 (25) | 5.4 | 3.3 |
| 5,000 | no gas load | 6.2 (10) | 3.5 (4) | 3.5 (4) | 3.1 | 0.4 |
| 7,600 | full throttle, untuned | 15.3 (26) | 9.9 (11) | 9.9 (11) | 7.0 | 1.6 |
| 7,600 | full throttle, raised inlet | 22.3 (37) | 14.1 (16) | 14.1 (16) | 7.4 | 2.2 |
| 7,600 | full throttle, raised inlet, fast early burn | 29.8 (50) | 18.7 (20) | 18.6 (20) | 7.6 | 2.3 |
| 7,600 | strongest cycle, raised inlet | 29.5 (50) | 18.5 (20) | 18.5 (20) | 7.9 | 2.8 |
| 7,600 | no gas load | 14.3 (24) | 8.2 (9) | 8.2 (9) | 7.3 | 0.9 |
| 9,000 | full throttle, untuned | 20.0 (34) | 11.5 (13) | 11.7 (13) | 9.3 | 1.6 |
| 9,000 | full throttle, raised inlet | 20.0 (34) | 11.5 (13) | 11.7 (13) | 9.6 | 1.8 |
| 9,000 | full throttle, raised inlet, fast early burn | 23.1 (39) | 14.8 (16) | 14.8 (16) | 9.8 | 1.9 |
| 9,000 | strongest cycle, raised inlet | 23.0 (39) | 14.9 (16) | 14.8 (16) | 9.9 | 2.4 |
| 9,000 | no gas load | 20.0 (34) | 11.5 (13) | 11.5 (13) | 10.2 | 1.3 |

## Custom engine, best counterweight

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 3,000 | full throttle, untuned | 26.2 (44) | 16.9 (19) | 16.9 (19) | 2.8 | 2.2 |
| 3,000 | full throttle, raised inlet | 33.9 (57) | 21.6 (24) | 21.6 (24) | 3.5 | 2.9 |
| 3,000 | full throttle, raised inlet, fast early burn | 41.8 (70) | 26.4 (29) | 26.4 (29) | 3.7 | 2.9 |
| 3,000 | strongest cycle, raised inlet | 41.1 (69) | 26.0 (28) | 26.0 (28) | 4.1 | 3.5 |
| 3,000 | no gas load | 2.2 (4) | 0.3 (0) | 0.3 (0) | 0.2 | 0.1 |
| 5,000 | full throttle, untuned | 22.9 (38) | 16.6 (18) | 16.6 (18) | 3.0 | 2.1 |
| 5,000 | full throttle, raised inlet | 30.4 (51) | 21.2 (23) | 21.2 (23) | 3.7 | 2.7 |
| 5,000 | full throttle, raised inlet, fast early burn | 38.3 (64) | 26.1 (29) | 26.1 (29) | 3.9 | 2.7 |
| 5,000 | strongest cycle, raised inlet | 37.7 (63) | 25.7 (28) | 25.7 (28) | 4.3 | 3.3 |
| 5,000 | no gas load | 6.2 (10) | 0.9 (1) | 0.9 (1) | 0.6 | 0.4 |
| 7,600 | full throttle, untuned | 15.3 (26) | 15.5 (17) | 15.5 (17) | 3.4 | 1.6 |
| 7,600 | full throttle, raised inlet | 22.3 (37) | 19.7 (22) | 19.8 (22) | 4.1 | 2.2 |
| 7,600 | full throttle, raised inlet, fast early burn | 29.8 (50) | 24.5 (27) | 24.5 (27) | 4.3 | 2.3 |
| 7,600 | strongest cycle, raised inlet | 29.5 (50) | 24.2 (26) | 24.2 (26) | 4.7 | 2.8 |
| 7,600 | no gas load | 14.3 (24) | 2.1 (2) | 2.1 (2) | 1.3 | 0.9 |
| 9,000 | full throttle, untuned | 20.0 (34) | 14.5 (16) | 14.5 (16) | 3.7 | 1.6 |
| 9,000 | full throttle, raised inlet | 20.0 (34) | 18.4 (20) | 18.4 (20) | 4.3 | 1.8 |
| 9,000 | full throttle, raised inlet, fast early burn | 23.1 (39) | 23.0 (25) | 23.0 (25) | 4.5 | 1.9 |
| 9,000 | strongest cycle, raised inlet | 23.0 (39) | 22.7 (25) | 22.7 (25) | 4.9 | 2.4 |
| 9,000 | no gas load | 20.0 (34) | 3.0 (3) | 3.0 (3) | 1.9 | 1.3 |

## Original engine, masses x 0.75, best counterweight

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 5,000 | full throttle, untuned | 24.2 (41) | 16.8 (18) | 16.8 (18) | 2.9 | 2.1 |
| 5,000 | full throttle, raised inlet | 34.0 (57) | 22.7 (25) | 22.7 (25) | 3.7 | 2.9 |
| 5,000 | full throttle, raised inlet, fast early burn | 42.7 (72) | 28.1 (31) | 28.1 (31) | 4.0 | 2.9 |
| 5,000 | strongest cycle, raised inlet | 41.7 (70) | 27.4 (30) | 27.4 (30) | 4.4 | 3.5 |
| 5,000 | no gas load | 4.6 (8) | 0.7 (1) | 0.7 (1) | 0.4 | 0.3 |
| 9,000 | full throttle, untuned | 15.0 (25) | 15.3 (17) | 15.3 (17) | 3.4 | 1.5 |
| 9,000 | full throttle, raised inlet | 22.6 (38) | 20.3 (22) | 20.3 (22) | 4.1 | 2.2 |
| 9,000 | full throttle, raised inlet, fast early burn | 30.7 (52) | 25.4 (28) | 25.4 (28) | 4.4 | 2.3 |
| 9,000 | strongest cycle, raised inlet | 30.1 (50) | 24.9 (27) | 24.9 (27) | 4.8 | 2.8 |
| 9,000 | no gas load | 15.0 (25) | 2.2 (2) | 2.2 (2) | 1.4 | 1.0 |
| 11,000 | full throttle, untuned | 22.4 (38) | 13.9 (15) | 13.9 (15) | 3.7 | 1.7 |
| 11,000 | full throttle, raised inlet | 22.3 (38) | 17.7 (19) | 17.7 (19) | 4.3 | 1.8 |
| 11,000 | full throttle, raised inlet, fast early burn | 22.3 (38) | 22.4 (25) | 22.4 (25) | 4.5 | 1.8 |
| 11,000 | strongest cycle, raised inlet | 22.3 (38) | 21.9 (24) | 21.9 (24) | 4.9 | 2.2 |
| 11,000 | no gas load | 22.4 (38) | 3.3 (4) | 3.3 (4) | 2.1 | 1.4 |
| 11,500 | full throttle, untuned | 24.4 (41) | 13.5 (15) | 13.5 (15) | 3.8 | 1.8 |
| 11,500 | full throttle, raised inlet | 24.4 (41) | 17.1 (19) | 17.1 (19) | 4.4 | 1.9 |
| 11,500 | full throttle, raised inlet, fast early burn | 24.4 (41) | 21.7 (24) | 21.7 (24) | 4.6 | 1.9 |
| 11,500 | strongest cycle, raised inlet | 24.4 (41) | 21.2 (23) | 21.2 (23) | 4.9 | 2.0 |
| 11,500 | no gas load | 24.5 (41) | 3.6 (4) | 3.6 (4) | 2.3 | 1.6 |

## Original engine, masses x 1, best counterweight

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 5,000 | full throttle, untuned | 22.8 (38) | 16.6 (18) | 16.6 (18) | 2.9 | 2.0 |
| 5,000 | full throttle, raised inlet | 32.5 (55) | 22.5 (25) | 22.5 (25) | 3.8 | 2.8 |
| 5,000 | full throttle, raised inlet, fast early burn | 41.2 (69) | 27.8 (30) | 27.8 (30) | 4.0 | 2.8 |
| 5,000 | strongest cycle, raised inlet | 40.2 (68) | 27.2 (30) | 27.2 (30) | 4.4 | 3.4 |
| 5,000 | no gas load | 6.2 (10) | 0.9 (1) | 0.9 (1) | 0.6 | 0.4 |
| 9,000 | full throttle, untuned | 20.0 (34) | 14.6 (16) | 14.6 (16) | 3.7 | 1.5 |
| 9,000 | full throttle, raised inlet | 20.0 (34) | 19.6 (22) | 19.6 (22) | 4.4 | 1.9 |
| 9,000 | full throttle, raised inlet, fast early burn | 25.9 (44) | 24.7 (27) | 24.7 (27) | 4.6 | 2.1 |
| 9,000 | strongest cycle, raised inlet | 25.4 (43) | 24.1 (26) | 24.1 (26) | 5.0 | 2.6 |
| 9,000 | no gas load | 20.0 (34) | 3.0 (3) | 3.0 (3) | 1.9 | 1.3 |
| 11,000 | full throttle, untuned | 29.8 (50) | 12.8 (14) | 12.8 (14) | 4.1 | 2.1 |
| 11,000 | full throttle, raised inlet | 29.8 (50) | 16.6 (18) | 16.7 (18) | 4.7 | 2.2 |
| 11,000 | full throttle, raised inlet, fast early burn | 29.8 (50) | 21.3 (23) | 21.3 (23) | 4.9 | 2.2 |
| 11,000 | strongest cycle, raised inlet | 29.8 (50) | 20.9 (23) | 20.9 (23) | 5.3 | 2.3 |
| 11,000 | no gas load | 29.9 (50) | 4.5 (5) | 4.5 (5) | 2.8 | 1.9 |
| 11,500 | full throttle, untuned | 32.6 (55) | 12.3 (14) | 12.3 (14) | 4.3 | 2.2 |
| 11,500 | full throttle, raised inlet | 32.6 (55) | 15.9 (17) | 15.9 (17) | 4.8 | 2.3 |
| 11,500 | full throttle, raised inlet, fast early burn | 32.6 (55) | 20.5 (22) | 20.5 (22) | 5.0 | 2.3 |
| 11,500 | strongest cycle, raised inlet | 32.6 (55) | 20.1 (22) | 20.1 (22) | 5.4 | 2.5 |
| 11,500 | no gas load | 32.7 (55) | 4.9 (5) | 4.9 (5) | 3.0 | 2.1 |

## Main bearing load against the oil feed hole

The feed hole is at -138° (rearward is 0°, up is 90°). The table gives the highest bearing pressure while the load points within 30° of the hole, and the share of the cycle spent there with more than a quarter of the peak load. Custom engine, full throttle, raised inlet.

| Build | Speed | Left: MPa, share | Right: MPa, share | Left peak points to | Right peak points to |
|---|---|---|---|---|---|
| as drawn | 3,000 | 22.7, 10% | 14.4, 7% | -121° | -44° |
| as drawn | 5,000 | 20.5, 11% | 12.8, 7% | -123° | -46° |
| as drawn | 7,600 | 15.5, 21% | 9.2, 10% | -129° | -51° |
| as drawn | 9,000 | 11.7, 22% | 9.5, 14% | 61° | 152° |
| best counterweight | 3,000 | 23.7, 10% | 15.4, 8% | -121° | -44° |
| best counterweight | 5,000 | 23.2, 10% | 15.5, 8% | -121° | -43° |
| best counterweight | 7,600 | 21.7, 10% | 15.1, 8% | -120° | -43° |
| best counterweight | 9,000 | 20.2, 10% | 14.6, 9% | -120° | -43° |

## Flywheel

Crank, rotor and gears have 0.00475 kg m² (measured in the model). Swing in speed over a cycle, highest to lowest, as a share of the mean speed. The clutch basket, which always turns with the crank, is left out. Above about 30% the formula is only a sign that the swing is very large.

| Speed | A tenth of the throttle's area open | Full throttle, untuned |
|---|---|---|
| 2,000 | far above 30% | far above 30% |
| 3,000 | far above 30% | far above 30% |
| 5,000 | 13.7% | 21.6% |

The loads assume a steady crank speed, so at 2,000 rpm they are less exact than at high speed.
