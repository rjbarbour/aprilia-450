# Bearing loads and balance: results

Written by `bearing_loads.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json` and the uncalibrated pressures in `tools/cylinder`. The original's piston, rod and crank masses are assumed.

## Checks

| Check | Result | |
|---|---|---|
| Firing order | Rear top dead centre in the model is 283.0° after the front; documented 283° | pass |
| Momentum | Sum of bearing, bore and head forces against the rate of change of momentum: largest gap 5e-11 of the peak | pass |
| Gas load cancels | Gas pressure adds 3e-16 of itself to the shaking force; it should add nothing | pass |
| Work | Mean torque against the work done by the gas: gap 3e-15 | pass |
| Hand formula | Rod load at top dead centre with no gas, 9,000 rpm: 15,277 N, two-mass formula 15,277 N | pass |
| Long-rod limit | Very long rod, massless, pistons balanced by one piston's worth of counterweight: a steady 0.2250 of one piston's force is left; cos 77° = 0.2250 | pass |
| Missing status | An input without evidence status stops the script | pass |

## Balance

Unbalance is mass times distance from the crank's axis, on the side away from the crankpin.

| Item | g mm |
|---|---|
| Needed for the rotating ends of both rods | 11,648 |
| Needed as well for the pistons and upper rod ends (77° V: one cylinder's worth) | 9,188 |
| Best value found, smallest peak shaking force | 19,700 |
| Crank as drawn | 14,254 (72% of the best value) |

One rod with cap, shells and bolts is 324 g, mass centre 28.4 mm from the big end; 88 g counts as reciprocating and 235 g as rotating. One piston with pin, rings and clips is 283 g.

| Speed | Shaking force as drawn, N | With the best counterweight, N | Rocking couple as drawn, N m |
|---|---|---|---|
| 3,000 | 935 | 402 | 11.7 |
| 5,000 | 2,598 | 1,116 | 32.6 |
| 7,600 | 6,002 | 2,579 | 75.2 |
| 9,000 | 8,417 | 3,616 | 105.5 |

The crank is short by 5,446 g mm. Heavy-metal plugs centred 45 mm from the axis would need 12.5 cm³ in all, replacing steel, and would add 121 g (calculated from a recalled density).

## Custom engine, as drawn

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 3,000 | full throttle, untuned | 24.6 (41) | 15.5 (17) | 15.5 (17) | 2.6 | 2.1 |
| 3,000 | full throttle, raised inlet | 33.0 (55) | 20.5 (22) | 20.5 (22) | 3.3 | 2.8 |
| 3,000 | full throttle, raised inlet, fast early burn | 40.5 (68) | 25.1 (28) | 25.1 (28) | 3.5 | 2.8 |
| 3,000 | strongest cycle, raised inlet | 40.0 (67) | 24.8 (27) | 24.8 (27) | 3.9 | 3.4 |
| 3,000 | no gas load | 1.7 (3) | 0.6 (1) | 0.6 (1) | 0.4 | 0.1 |
| 5,000 | full throttle, untuned | 22.3 (38) | 14.9 (16) | 14.9 (16) | 2.9 | 2.0 |
| 5,000 | full throttle, raised inlet | 30.6 (52) | 19.9 (22) | 19.9 (22) | 3.7 | 2.7 |
| 5,000 | full throttle, raised inlet, fast early burn | 38.3 (64) | 24.6 (27) | 24.6 (27) | 3.9 | 2.7 |
| 5,000 | strongest cycle, raised inlet | 37.7 (63) | 24.3 (27) | 24.2 (27) | 4.3 | 3.3 |
| 5,000 | no gas load | 4.7 (8) | 1.5 (2) | 1.5 (2) | 1.1 | 0.3 |
| 7,600 | full throttle, untuned | 16.7 (28) | 13.1 (14) | 13.1 (14) | 3.6 | 1.6 |
| 7,600 | full throttle, raised inlet | 24.3 (41) | 17.7 (20) | 17.7 (20) | 4.3 | 2.3 |
| 7,600 | full throttle, raised inlet, fast early burn | 31.7 (53) | 22.3 (24) | 22.3 (24) | 4.5 | 2.3 |
| 7,600 | strongest cycle, raised inlet | 31.3 (53) | 22.0 (24) | 22.0 (24) | 4.9 | 2.9 |
| 7,600 | no gas load | 10.9 (18) | 3.5 (4) | 3.5 (4) | 2.5 | 0.8 |
| 9,000 | full throttle, untuned | 15.3 (26) | 11.7 (13) | 11.7 (13) | 4.2 | 1.4 |
| 9,000 | full throttle, raised inlet | 19.4 (33) | 15.9 (17) | 15.9 (17) | 4.8 | 1.9 |
| 9,000 | full throttle, raised inlet, fast early burn | 26.4 (44) | 20.3 (22) | 20.3 (22) | 5.0 | 2.0 |
| 9,000 | strongest cycle, raised inlet | 26.2 (44) | 20.1 (22) | 20.1 (22) | 5.3 | 2.5 |
| 9,000 | no gas load | 15.3 (26) | 5.0 (5) | 5.0 (5) | 3.5 | 1.1 |

## Custom engine, best counterweight

Peak load in kN, with the average pressure over the bearing's projected area in MPa. Fast and slow burns are in `cases.csv`.

| Speed | Case | Rod bearing | Left main | Right main | Main, mean over cycle, MPa | Piston side thrust, kN |
|---|---|---|---|---|---|---|
| 3,000 | full throttle, untuned | 24.6 (41) | 15.7 (17) | 15.7 (17) | 2.5 | 2.1 |
| 3,000 | full throttle, raised inlet | 33.0 (55) | 20.8 (23) | 20.8 (23) | 3.3 | 2.8 |
| 3,000 | full throttle, raised inlet, fast early burn | 40.5 (68) | 25.4 (28) | 25.4 (28) | 3.5 | 2.8 |
| 3,000 | strongest cycle, raised inlet | 40.0 (67) | 25.1 (28) | 25.1 (28) | 3.9 | 3.4 |
| 3,000 | no gas load | 1.7 (3) | 0.3 (0) | 0.3 (0) | 0.2 | 0.1 |
| 5,000 | full throttle, untuned | 22.3 (38) | 15.6 (17) | 15.6 (17) | 2.8 | 2.0 |
| 5,000 | full throttle, raised inlet | 30.6 (52) | 20.6 (23) | 20.6 (23) | 3.5 | 2.7 |
| 5,000 | full throttle, raised inlet, fast early burn | 38.3 (64) | 25.3 (28) | 25.3 (28) | 3.8 | 2.7 |
| 5,000 | strongest cycle, raised inlet | 37.7 (63) | 25.0 (27) | 25.0 (27) | 4.1 | 3.3 |
| 5,000 | no gas load | 4.7 (8) | 0.8 (1) | 0.8 (1) | 0.5 | 0.3 |
| 7,600 | full throttle, untuned | 16.7 (28) | 14.7 (16) | 14.7 (16) | 3.1 | 1.6 |
| 7,600 | full throttle, raised inlet | 24.3 (41) | 19.4 (21) | 19.4 (21) | 3.9 | 2.3 |
| 7,600 | full throttle, raised inlet, fast early burn | 31.7 (53) | 23.9 (26) | 23.9 (26) | 4.1 | 2.3 |
| 7,600 | strongest cycle, raised inlet | 31.3 (53) | 23.6 (26) | 23.6 (26) | 4.5 | 2.9 |
| 7,600 | no gas load | 10.9 (18) | 1.8 (2) | 1.8 (2) | 1.1 | 0.8 |
| 9,000 | full throttle, untuned | 15.3 (26) | 14.0 (15) | 14.0 (15) | 3.4 | 1.4 |
| 9,000 | full throttle, raised inlet | 19.4 (33) | 18.2 (20) | 18.2 (20) | 4.0 | 1.9 |
| 9,000 | full throttle, raised inlet, fast early burn | 26.4 (44) | 22.6 (25) | 22.6 (25) | 4.3 | 2.0 |
| 9,000 | strongest cycle, raised inlet | 26.2 (44) | 22.3 (24) | 22.3 (24) | 4.6 | 2.5 |
| 9,000 | no gas load | 15.3 (26) | 2.6 (3) | 2.6 (3) | 1.6 | 1.1 |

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

The feed hole is at -138° (rearward is 0°, up is 90°). The table gives the highest bearing pressure while the load points within 30° of the hole, and the share of the cycle spent there with more than a quarter of the peak load. Custom engine, full throttle, raised inlet.

| Build | Speed | Left: MPa, share | Right: MPa, share | Left peak points to | Right peak points to |
|---|---|---|---|---|---|
| as drawn | 3,000 | 22.5, 10% | 14.5, 7% | -121° | -44° |
| as drawn | 5,000 | 21.8, 10% | 14.2, 7% | -121° | -44° |
| as drawn | 7,600 | 19.5, 10% | 12.9, 8% | -122° | -45° |
| as drawn | 9,000 | 17.4, 13% | 11.8, 7% | -123° | -46° |
| best counterweight | 3,000 | 22.8, 10% | 14.8, 8% | -121° | -44° |
| best counterweight | 5,000 | 22.6, 10% | 15.0, 8% | -121° | -43° |
| best counterweight | 7,600 | 21.2, 10% | 14.7, 8% | -120° | -43° |
| best counterweight | 9,000 | 19.9, 10% | 14.2, 9% | -120° | -43° |

## Flywheel

Crank, rotor and gears have 0.00498 kg m² (measured in the model). Swing in speed over a cycle, highest to lowest, as a share of the mean speed. The clutch basket, which always turns with the crank, is left out. Above about 30% the formula is only a sign that the swing is very large.

| Speed | A tenth of the throttle's area open | Full throttle, untuned |
|---|---|---|
| 2,000 | far above 30% | far above 30% |
| 3,000 | far above 30% | far above 30% |
| 5,000 | 13.0% | 19.4% |

The loads assume a steady crank speed, so at 2,000 rpm they are less exact than at high speed.
