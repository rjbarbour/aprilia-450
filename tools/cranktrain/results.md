# Bearing loads and balance: results

Written by `bearing_loads.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json` and the uncalibrated pressures in `tools/cylinder`. The original's piston, rod and crank masses are assumed.

## Checks

| Check | Result | |
|---|---|---|
| Firing order | Rear top dead centre in the model is 283.0° after the front; documented 283° | pass |
| Momentum | Sum of bearing, bore and head forces against the rate of change of momentum: largest gap under 1e-09 of the peak | pass |
| Gas load cancels | Gas pressure adds under 1e-09 of itself to the shaking force; it should add nothing | pass |
| Work | Mean torque against the work done by the gas: gap under 1e-06 | pass |
| Hand formula | Rod load at top dead centre with no gas, 9,000 rpm: 15,971 N, two-mass formula 15,971 N | pass |
| Long-rod limit | Very long rod, massless, pistons balanced by one piston's worth of counterweight: a steady 0.2250 of one piston's force is left; cos 77° = 0.2250 | pass |
| Missing status | An input without evidence status stops the script | pass |

## Balance

Unbalance is mass times distance from the crank's axis, on the side away from the crankpin.

| Item | g mm |
|---|---|
| Needed for the rotating ends of both rods | 11,851 |
| Needed as well for the pistons and upper rod ends (77° V: one cylinder's worth) | 9,737 |
| Best value found, smallest peak shaking force | 20,350 |
| Crank as drawn | 19,898 (98% of the best value) |

One rod with cap, shells and bolts is 333 g, mass centre 29.2 mm from the big end; 93 g counts as reciprocating and 239 g as rotating. One piston with pin, rings and clips is 300 g.

| Speed | Shaking force as drawn, N | With the best counterweight, N | Rocking couple as drawn, N m |
|---|---|---|---|
| 3,000 | 469 | 425 | 12.4 |
| 5,000 | 1,304 | 1,181 | 34.5 |
| 7,600 | 3,013 | 2,728 | 79.7 |
| 9,000 | 4,225 | 3,826 | 111.8 |

The crank is short by 452 g mm. Heavy-metal plugs centred 45 mm from the axis would need 1.0 cm³ in all, replacing steel, and would add 10 g (calculated from a recalled density).

## Custom engine, as drawn

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 3,000 | full throttle, untuned | 23.7 (40) | 15.1 (17) | 15.1 (17) | 2.5 | 2.0 |
| 3,000 | full throttle, raised inlet | 31.8 (54) | 20.1 (22) | 20.1 (22) | 3.2 | 2.7 |
| 3,000 | full throttle, raised inlet, fast early burn | 39.0 (66) | 24.5 (27) | 24.5 (27) | 3.4 | 2.7 |
| 3,000 | strongest cycle, raised inlet | 38.6 (65) | 24.2 (26) | 24.2 (26) | 3.8 | 3.3 |
| 3,000 | no gas load | 1.8 (3) | 0.3 (0) | 0.3 (0) | 0.2 | 0.1 |
| 5,000 | full throttle, untuned | 21.2 (36) | 14.9 (16) | 14.9 (16) | 2.7 | 1.9 |
| 5,000 | full throttle, raised inlet | 29.3 (49) | 19.8 (22) | 19.8 (22) | 3.5 | 2.6 |
| 5,000 | full throttle, raised inlet, fast early burn | 36.5 (61) | 24.2 (27) | 24.2 (27) | 3.7 | 2.6 |
| 5,000 | strongest cycle, raised inlet | 36.1 (61) | 24.0 (26) | 24.0 (26) | 4.1 | 3.2 |
| 5,000 | no gas load | 4.9 (8) | 0.9 (1) | 0.9 (1) | 0.6 | 0.3 |
| 7,600 | full throttle, untuned | 15.3 (26) | 13.9 (15) | 13.9 (15) | 3.1 | 1.5 |
| 7,600 | full throttle, raised inlet | 22.7 (38) | 18.4 (20) | 18.4 (20) | 3.8 | 2.2 |
| 7,600 | full throttle, raised inlet, fast early burn | 29.6 (50) | 22.7 (25) | 22.7 (25) | 4.0 | 2.2 |
| 7,600 | strongest cycle, raised inlet | 29.5 (50) | 22.5 (25) | 22.5 (25) | 4.4 | 2.8 |
| 7,600 | no gas load | 11.4 (19) | 2.1 (2) | 2.1 (2) | 1.3 | 0.8 |
| 9,000 | full throttle, untuned | 15.9 (27) | 13.1 (14) | 13.1 (14) | 3.4 | 1.5 |
| 9,000 | full throttle, raised inlet | 17.6 (30) | 17.1 (19) | 17.1 (19) | 4.0 | 1.8 |
| 9,000 | full throttle, raised inlet, fast early burn | 24.1 (40) | 21.3 (23) | 21.3 (23) | 4.2 | 1.9 |
| 9,000 | strongest cycle, raised inlet | 24.2 (41) | 21.1 (23) | 21.1 (23) | 4.6 | 2.4 |
| 9,000 | no gas load | 16.0 (27) | 2.9 (3) | 2.9 (3) | 1.8 | 1.1 |

## Custom engine, best counterweight

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 3,000 | full throttle, untuned | 23.7 (40) | 15.1 (17) | 15.1 (17) | 2.5 | 2.0 |
| 3,000 | full throttle, raised inlet | 31.8 (54) | 20.1 (22) | 20.1 (22) | 3.2 | 2.7 |
| 3,000 | full throttle, raised inlet, fast early burn | 39.0 (66) | 24.5 (27) | 24.5 (27) | 3.4 | 2.7 |
| 3,000 | strongest cycle, raised inlet | 38.6 (65) | 24.2 (27) | 24.2 (27) | 3.8 | 3.3 |
| 3,000 | no gas load | 1.8 (3) | 0.3 (0) | 0.3 (0) | 0.2 | 0.1 |
| 5,000 | full throttle, untuned | 21.2 (36) | 15.0 (16) | 15.0 (16) | 2.7 | 1.9 |
| 5,000 | full throttle, raised inlet | 29.3 (49) | 19.9 (22) | 19.9 (22) | 3.5 | 2.6 |
| 5,000 | full throttle, raised inlet, fast early burn | 36.5 (61) | 24.3 (27) | 24.3 (27) | 3.7 | 2.6 |
| 5,000 | strongest cycle, raised inlet | 36.1 (61) | 24.1 (26) | 24.1 (26) | 4.1 | 3.2 |
| 5,000 | no gas load | 4.9 (8) | 0.8 (1) | 0.8 (1) | 0.5 | 0.3 |
| 7,600 | full throttle, untuned | 15.3 (26) | 14.0 (15) | 14.0 (15) | 3.1 | 1.5 |
| 7,600 | full throttle, raised inlet | 22.7 (38) | 18.5 (20) | 18.5 (20) | 3.8 | 2.2 |
| 7,600 | full throttle, raised inlet, fast early burn | 29.6 (50) | 22.9 (25) | 22.9 (25) | 4.0 | 2.2 |
| 7,600 | strongest cycle, raised inlet | 29.5 (50) | 22.7 (25) | 22.7 (25) | 4.4 | 2.8 |
| 7,600 | no gas load | 11.4 (19) | 1.9 (2) | 1.9 (2) | 1.2 | 0.8 |
| 9,000 | full throttle, untuned | 15.9 (27) | 13.3 (14) | 13.3 (14) | 3.4 | 1.5 |
| 9,000 | full throttle, raised inlet | 17.6 (30) | 17.3 (19) | 17.3 (19) | 4.0 | 1.8 |
| 9,000 | full throttle, raised inlet, fast early burn | 24.1 (40) | 21.5 (24) | 21.5 (24) | 4.2 | 1.9 |
| 9,000 | strongest cycle, raised inlet | 24.2 (41) | 21.3 (23) | 21.3 (23) | 4.6 | 2.4 |
| 9,000 | no gas load | 16.0 (27) | 2.7 (3) | 2.7 (3) | 1.7 | 1.1 |

## Original engine, masses x 0.75, best counterweight

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 5,000 | full throttle, untuned | 23.5 (40) | 16.3 (18) | 16.3 (18) | 2.8 | 2.0 |
| 5,000 | full throttle, raised inlet | 34.4 (58) | 23.0 (25) | 23.0 (25) | 3.8 | 2.9 |
| 5,000 | full throttle, raised inlet, fast early burn | 43.2 (73) | 28.4 (31) | 28.4 (31) | 4.0 | 2.9 |
| 5,000 | strongest cycle, raised inlet | 42.2 (71) | 27.7 (30) | 27.7 (30) | 4.4 | 3.6 |
| 5,000 | no gas load | 4.6 (8) | 0.7 (1) | 0.7 (1) | 0.4 | 0.3 |
| 9,000 | full throttle, untuned | 15.0 (25) | 14.9 (16) | 14.9 (16) | 3.3 | 1.5 |
| 9,000 | full throttle, raised inlet | 22.8 (38) | 20.4 (22) | 20.4 (22) | 4.2 | 2.2 |
| 9,000 | full throttle, raised inlet, fast early burn | 30.9 (52) | 25.5 (28) | 25.5 (28) | 4.4 | 2.3 |
| 9,000 | strongest cycle, raised inlet | 30.3 (51) | 25.0 (27) | 25.0 (27) | 4.8 | 2.8 |
| 9,000 | no gas load | 15.0 (25) | 2.2 (2) | 2.2 (2) | 1.4 | 1.0 |
| 11,000 | full throttle, untuned | 22.4 (38) | 13.6 (15) | 13.6 (15) | 3.7 | 1.6 |
| 11,000 | full throttle, raised inlet | 22.3 (38) | 17.9 (20) | 17.9 (20) | 4.3 | 1.8 |
| 11,000 | full throttle, raised inlet, fast early burn | 22.3 (38) | 22.6 (25) | 22.6 (25) | 4.6 | 1.8 |
| 11,000 | strongest cycle, raised inlet | 22.3 (38) | 22.2 (24) | 22.2 (24) | 4.9 | 2.2 |
| 11,000 | no gas load | 22.4 (38) | 3.3 (4) | 3.3 (4) | 2.1 | 1.4 |
| 11,500 | full throttle, untuned | 24.5 (41) | 13.2 (14) | 13.2 (14) | 3.8 | 1.7 |
| 11,500 | full throttle, raised inlet | 24.4 (41) | 17.2 (19) | 17.2 (19) | 4.4 | 1.9 |
| 11,500 | full throttle, raised inlet, fast early burn | 24.4 (41) | 21.9 (24) | 21.9 (24) | 4.6 | 1.9 |
| 11,500 | strongest cycle, raised inlet | 24.4 (41) | 21.4 (24) | 21.4 (24) | 5.0 | 2.0 |
| 11,500 | no gas load | 24.5 (41) | 3.6 (4) | 3.6 (4) | 2.3 | 1.6 |

## Original engine, masses x 1, best counterweight

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 5,000 | full throttle, untuned | 22.0 (37) | 16.1 (18) | 16.1 (18) | 2.9 | 1.9 |
| 5,000 | full throttle, raised inlet | 32.9 (55) | 22.7 (25) | 22.7 (25) | 3.8 | 2.8 |
| 5,000 | full throttle, raised inlet, fast early burn | 41.7 (70) | 28.2 (31) | 28.2 (31) | 4.1 | 2.9 |
| 5,000 | strongest cycle, raised inlet | 40.8 (68) | 27.5 (30) | 27.5 (30) | 4.5 | 3.5 |
| 5,000 | no gas load | 6.2 (10) | 0.9 (1) | 0.9 (1) | 0.6 | 0.4 |
| 9,000 | full throttle, untuned | 20.0 (34) | 14.2 (16) | 14.2 (16) | 3.6 | 1.5 |
| 9,000 | full throttle, raised inlet | 19.9 (34) | 19.7 (22) | 19.7 (22) | 4.4 | 2.0 |
| 9,000 | full throttle, raised inlet, fast early burn | 26.1 (44) | 24.8 (27) | 24.8 (27) | 4.6 | 2.1 |
| 9,000 | strongest cycle, raised inlet | 25.6 (43) | 24.3 (27) | 24.3 (27) | 5.0 | 2.6 |
| 9,000 | no gas load | 20.0 (34) | 3.0 (3) | 3.0 (3) | 1.9 | 1.3 |
| 11,000 | full throttle, untuned | 29.8 (50) | 12.5 (14) | 12.5 (14) | 4.1 | 2.1 |
| 11,000 | full throttle, raised inlet | 29.8 (50) | 16.8 (18) | 16.8 (18) | 4.7 | 2.2 |
| 11,000 | full throttle, raised inlet, fast early burn | 29.8 (50) | 21.5 (24) | 21.5 (24) | 5.0 | 2.2 |
| 11,000 | strongest cycle, raised inlet | 29.8 (50) | 21.1 (23) | 21.1 (23) | 5.3 | 2.3 |
| 11,000 | no gas load | 29.9 (50) | 4.5 (5) | 4.5 (5) | 2.8 | 1.9 |
| 11,500 | full throttle, untuned | 32.6 (55) | 12.0 (13) | 12.0 (13) | 4.2 | 2.2 |
| 11,500 | full throttle, raised inlet | 32.6 (55) | 16.1 (18) | 16.1 (18) | 4.8 | 2.3 |
| 11,500 | full throttle, raised inlet, fast early burn | 32.6 (55) | 20.7 (23) | 20.7 (23) | 5.1 | 2.3 |
| 11,500 | strongest cycle, raised inlet | 32.6 (55) | 20.2 (22) | 20.2 (22) | 5.4 | 2.4 |
| 11,500 | no gas load | 32.7 (55) | 4.9 (5) | 4.9 (5) | 3.0 | 2.1 |

## Main bearing load against the oil feed hole

The feed hole is at 172° (rearward is 0°, up is 90°). The table gives the highest bearing pressure while the load points within 30° of the hole, and the share of the cycle spent there with more than a quarter of the peak load. Custom engine, full throttle, raised inlet.

| Build | Speed | Left: MPa, share | Right: MPa, share | Left peak points to | Right peak points to |
|---|---|---|---|---|---|
| as drawn | 3,000 | 0.1, 0% | 0.0, 0% | -121° | -44° |
| as drawn | 5,000 | 0.5, 0% | 2.0, 0% | -121° | -44° |
| as drawn | 7,600 | 1.1, 0% | 4.2, 0% | -121° | -43° |
| as drawn | 9,000 | 1.6, 0% | 5.2, 1% | -121° | -43° |
| best counterweight | 3,000 | 0.2, 0% | 0.0, 0% | -121° | -44° |
| best counterweight | 5,000 | 0.5, 0% | 1.7, 0% | -121° | -43° |
| best counterweight | 7,600 | 1.3, 0% | 4.0, 0% | -120° | -43° |
| best counterweight | 9,000 | 1.9, 0% | 5.0, 1% | -120° | -43° |

## Flywheel

Crank, rotor and gears have 0.00526 kg m² (measured in the model). Swing in speed over a cycle, highest to lowest, as a share of the mean speed. The clutch basket, which always turns with the crank, is left out. Above about 30% the formula is only a sign that the swing is very large.

| Speed | A tenth of the throttle's area open | Full throttle, untuned |
|---|---|---|
| 2,000 | far above 30% | far above 30% |
| 3,000 | far above 30% | far above 30% |
| 5,000 | 12.1% | 18.1% |

The loads assume a steady crank speed, so at 2,000 rpm they are less exact than at high speed.
