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
| 3,000 | full throttle, untuned | 23.5 (40) | 14.4 (16) | 14.4 (16) | 2.8 | 2.0 |
| 3,000 | full throttle, raised inlet | 32.9 (55) | 20.1 (22) | 20.1 (22) | 3.7 | 2.8 |
| 3,000 | full throttle, raised inlet, fast early burn | 40.5 (68) | 24.7 (27) | 24.7 (27) | 3.9 | 2.8 |
| 3,000 | strongest cycle, raised inlet | 40.0 (67) | 24.4 (27) | 24.4 (27) | 4.3 | 3.4 |
| 3,000 | no gas load | 2.2 (4) | 1.3 (1) | 1.3 (1) | 1.1 | 0.1 |
| 5,000 | full throttle, untuned | 20.1 (34) | 12.5 (14) | 12.5 (14) | 3.9 | 1.8 |
| 5,000 | full throttle, raised inlet | 29.5 (50) | 18.2 (20) | 18.2 (20) | 4.7 | 2.7 |
| 5,000 | full throttle, raised inlet, fast early burn | 37.1 (62) | 22.8 (25) | 22.8 (25) | 4.9 | 2.7 |
| 5,000 | strongest cycle, raised inlet | 36.7 (62) | 22.6 (25) | 22.6 (25) | 5.3 | 3.3 |
| 5,000 | no gas load | 6.2 (10) | 3.5 (4) | 3.5 (4) | 3.1 | 0.4 |
| 7,600 | full throttle, untuned | 14.3 (24) | 8.4 (9) | 8.4 (9) | 6.8 | 1.4 |
| 7,600 | full throttle, raised inlet | 21.3 (36) | 13.6 (15) | 13.5 (15) | 7.4 | 2.2 |
| 7,600 | full throttle, raised inlet, fast early burn | 28.5 (48) | 17.8 (20) | 17.8 (20) | 7.6 | 2.2 |
| 7,600 | strongest cycle, raised inlet | 28.3 (48) | 17.8 (20) | 17.8 (20) | 7.8 | 2.8 |
| 7,600 | no gas load | 14.3 (24) | 8.2 (9) | 8.2 (9) | 7.3 | 0.9 |
| 9,000 | full throttle, untuned | 20.0 (34) | 11.5 (13) | 11.6 (13) | 9.2 | 1.5 |
| 9,000 | full throttle, raised inlet | 19.9 (34) | 11.5 (13) | 11.7 (13) | 9.5 | 1.8 |
| 9,000 | full throttle, raised inlet, fast early burn | 21.7 (36) | 14.0 (15) | 14.0 (15) | 9.7 | 1.9 |
| 9,000 | strongest cycle, raised inlet | 21.8 (37) | 14.2 (16) | 14.1 (16) | 9.8 | 2.4 |
| 9,000 | no gas load | 20.0 (34) | 11.5 (13) | 11.5 (13) | 10.2 | 1.3 |

## Custom engine, best counterweight

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 3,000 | full throttle, untuned | 23.5 (40) | 15.3 (17) | 15.3 (17) | 2.5 | 2.0 |
| 3,000 | full throttle, raised inlet | 32.9 (55) | 21.0 (23) | 21.0 (23) | 3.4 | 2.8 |
| 3,000 | full throttle, raised inlet, fast early burn | 40.5 (68) | 25.6 (28) | 25.6 (28) | 3.6 | 2.8 |
| 3,000 | strongest cycle, raised inlet | 40.0 (67) | 25.3 (28) | 25.3 (28) | 4.0 | 3.4 |
| 3,000 | no gas load | 2.2 (4) | 0.3 (0) | 0.3 (0) | 0.2 | 0.1 |
| 5,000 | full throttle, untuned | 20.1 (34) | 15.0 (16) | 15.0 (16) | 2.8 | 1.8 |
| 5,000 | full throttle, raised inlet | 29.5 (50) | 20.7 (23) | 20.7 (23) | 3.6 | 2.7 |
| 5,000 | full throttle, raised inlet, fast early burn | 37.1 (62) | 25.4 (28) | 25.4 (28) | 3.9 | 2.7 |
| 5,000 | strongest cycle, raised inlet | 36.7 (62) | 25.0 (28) | 25.0 (28) | 4.3 | 3.3 |
| 5,000 | no gas load | 6.2 (10) | 0.9 (1) | 0.9 (1) | 0.6 | 0.4 |
| 7,600 | full throttle, untuned | 14.3 (24) | 13.9 (15) | 13.9 (15) | 3.2 | 1.4 |
| 7,600 | full throttle, raised inlet | 21.3 (36) | 19.1 (21) | 19.1 (21) | 4.0 | 2.2 |
| 7,600 | full throttle, raised inlet, fast early burn | 28.5 (48) | 23.7 (26) | 23.7 (26) | 4.2 | 2.2 |
| 7,600 | strongest cycle, raised inlet | 28.3 (48) | 23.4 (26) | 23.4 (26) | 4.6 | 2.8 |
| 7,600 | no gas load | 14.3 (24) | 2.1 (2) | 2.1 (2) | 1.3 | 0.9 |
| 9,000 | full throttle, untuned | 20.0 (34) | 13.0 (14) | 13.0 (14) | 3.5 | 1.5 |
| 9,000 | full throttle, raised inlet | 19.9 (34) | 17.8 (20) | 17.8 (20) | 4.2 | 1.8 |
| 9,000 | full throttle, raised inlet, fast early burn | 21.7 (36) | 22.1 (24) | 22.1 (24) | 4.4 | 1.9 |
| 9,000 | strongest cycle, raised inlet | 21.8 (37) | 21.9 (24) | 21.9 (24) | 4.8 | 2.4 |
| 9,000 | no gas load | 20.0 (34) | 3.0 (3) | 3.0 (3) | 1.9 | 1.3 |

## Original engine, masses x 0.75, best counterweight

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 5,000 | full throttle, untuned | 23.5 (39) | 16.3 (18) | 16.3 (18) | 2.8 | 2.0 |
| 5,000 | full throttle, raised inlet | 34.4 (58) | 23.0 (25) | 23.0 (25) | 3.8 | 2.9 |
| 5,000 | full throttle, raised inlet, fast early burn | 43.2 (73) | 28.4 (31) | 28.4 (31) | 4.0 | 2.9 |
| 5,000 | strongest cycle, raised inlet | 42.2 (71) | 27.8 (30) | 27.8 (30) | 4.4 | 3.6 |
| 5,000 | no gas load | 4.6 (8) | 0.7 (1) | 0.7 (1) | 0.4 | 0.3 |
| 9,000 | full throttle, untuned | 15.0 (25) | 14.9 (16) | 14.9 (16) | 3.3 | 1.5 |
| 9,000 | full throttle, raised inlet | 22.8 (38) | 20.4 (22) | 20.4 (22) | 4.2 | 2.2 |
| 9,000 | full throttle, raised inlet, fast early burn | 31.0 (52) | 25.6 (28) | 25.6 (28) | 4.4 | 2.3 |
| 9,000 | strongest cycle, raised inlet | 30.3 (51) | 25.0 (27) | 25.0 (27) | 4.8 | 2.8 |
| 9,000 | no gas load | 15.0 (25) | 2.2 (2) | 2.2 (2) | 1.4 | 1.0 |
| 11,000 | full throttle, untuned | 22.4 (38) | 13.6 (15) | 13.6 (15) | 3.7 | 1.6 |
| 11,000 | full throttle, raised inlet | 22.3 (38) | 17.9 (20) | 17.9 (20) | 4.3 | 1.8 |
| 11,000 | full throttle, raised inlet, fast early burn | 22.3 (38) | 22.7 (25) | 22.7 (25) | 4.6 | 1.8 |
| 11,000 | strongest cycle, raised inlet | 22.3 (38) | 22.2 (24) | 22.2 (24) | 4.9 | 2.2 |
| 11,000 | no gas load | 22.4 (38) | 3.3 (4) | 3.3 (4) | 2.1 | 1.4 |
| 11,500 | full throttle, untuned | 24.5 (41) | 13.2 (14) | 13.2 (14) | 3.8 | 1.7 |
| 11,500 | full throttle, raised inlet | 24.4 (41) | 17.3 (19) | 17.3 (19) | 4.4 | 1.9 |
| 11,500 | full throttle, raised inlet, fast early burn | 24.4 (41) | 21.9 (24) | 21.9 (24) | 4.6 | 1.9 |
| 11,500 | strongest cycle, raised inlet | 24.4 (41) | 21.5 (24) | 21.5 (24) | 5.0 | 2.0 |
| 11,500 | no gas load | 24.5 (41) | 3.6 (4) | 3.6 (4) | 2.3 | 1.6 |

## Original engine, masses x 1, best counterweight

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 5,000 | full throttle, untuned | 22.0 (37) | 16.1 (18) | 16.1 (18) | 2.9 | 1.9 |
| 5,000 | full throttle, raised inlet | 32.9 (55) | 22.7 (25) | 22.8 (25) | 3.8 | 2.8 |
| 5,000 | full throttle, raised inlet, fast early burn | 41.7 (70) | 28.2 (31) | 28.2 (31) | 4.1 | 2.9 |
| 5,000 | strongest cycle, raised inlet | 40.8 (68) | 27.5 (30) | 27.5 (30) | 4.5 | 3.5 |
| 5,000 | no gas load | 6.2 (10) | 0.9 (1) | 0.9 (1) | 0.6 | 0.4 |
| 9,000 | full throttle, untuned | 20.0 (34) | 14.2 (16) | 14.2 (16) | 3.6 | 1.5 |
| 9,000 | full throttle, raised inlet | 19.9 (34) | 19.7 (22) | 19.7 (22) | 4.4 | 2.0 |
| 9,000 | full throttle, raised inlet, fast early burn | 26.1 (44) | 24.8 (27) | 24.8 (27) | 4.6 | 2.1 |
| 9,000 | strongest cycle, raised inlet | 25.6 (43) | 24.3 (27) | 24.3 (27) | 5.0 | 2.6 |
| 9,000 | no gas load | 20.0 (34) | 3.0 (3) | 3.0 (3) | 1.9 | 1.3 |
| 11,000 | full throttle, untuned | 29.8 (50) | 12.5 (14) | 12.5 (14) | 4.1 | 2.1 |
| 11,000 | full throttle, raised inlet | 29.8 (50) | 16.9 (18) | 16.9 (18) | 4.7 | 2.2 |
| 11,000 | full throttle, raised inlet, fast early burn | 29.8 (50) | 21.6 (24) | 21.6 (24) | 5.0 | 2.2 |
| 11,000 | strongest cycle, raised inlet | 29.8 (50) | 21.1 (23) | 21.1 (23) | 5.3 | 2.3 |
| 11,000 | no gas load | 29.9 (50) | 4.5 (5) | 4.5 (5) | 2.8 | 1.9 |
| 11,500 | full throttle, untuned | 32.6 (55) | 12.0 (13) | 12.0 (13) | 4.2 | 2.2 |
| 11,500 | full throttle, raised inlet | 32.6 (55) | 16.1 (18) | 16.1 (18) | 4.8 | 2.3 |
| 11,500 | full throttle, raised inlet, fast early burn | 32.6 (55) | 20.7 (23) | 20.7 (23) | 5.1 | 2.3 |
| 11,500 | strongest cycle, raised inlet | 32.6 (55) | 20.3 (22) | 20.3 (22) | 5.4 | 2.4 |
| 11,500 | no gas load | 32.7 (55) | 4.9 (5) | 4.9 (5) | 3.0 | 2.1 |

## Main bearing load against the oil feed hole

The feed hole is at -138° (rearward is 0°, up is 90°). The table gives the highest bearing pressure while the load points within 30° of the hole, and the share of the cycle spent there with more than a quarter of the peak load. Custom engine, full throttle, raised inlet.

| Build | Speed | Left: MPa, share | Right: MPa, share | Left peak points to | Right peak points to |
|---|---|---|---|---|---|
| as drawn | 3,000 | 22.0, 10% | 14.0, 7% | -121° | -44° |
| as drawn | 5,000 | 20.0, 11% | 12.4, 7% | -123° | -46° |
| as drawn | 7,600 | 14.9, 21% | 8.9, 10% | -129° | -52° |
| as drawn | 9,000 | 11.4, 22% | 9.5, 14% | 61° | 152° |
| best counterweight | 3,000 | 23.0, 10% | 15.0, 7% | -121° | -44° |
| best counterweight | 5,000 | 22.7, 10% | 15.1, 8% | -121° | -43° |
| best counterweight | 7,600 | 21.0, 10% | 14.7, 8% | -120° | -43° |
| best counterweight | 9,000 | 19.5, 10% | 14.2, 10% | -120° | -43° |

## Flywheel

Crank, rotor and gears have 0.00475 kg m² (measured in the model). Swing in speed over a cycle, highest to lowest, as a share of the mean speed. The clutch basket, which always turns with the crank, is left out. Above about 30% the formula is only a sign that the swing is very large.

| Speed | A tenth of the throttle's area open | Full throttle, untuned |
|---|---|---|
| 2,000 | far above 30% | far above 30% |
| 3,000 | far above 30% | far above 30% |
| 5,000 | 13.1% | 19.8% |

The loads assume a steady crank speed, so at 2,000 rpm they are less exact than at high speed.
