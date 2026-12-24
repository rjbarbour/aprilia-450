# Torque and power results

Written by `airflow.py` from `samples.csv`. Every figure is calculated unless it is marked otherwise. No engine has been measured.

## Checks

| Check | Result | Pass |
|---|---|---|
| Shock tube (Sod), pressure and speed behind the shock | 30.31 kPa and 293.4 m/s against 30.31 kPa and 293.3 m/s exactly | yes |
| One metre pipe closed at one end, time between pressure reversals | 5.74 ms against 5.75 ms | yes |
| Energy account of each cylinder, 7,000 rpm | closes to 0.01% of the fuel energy | yes |
| Pipe cells halved from 12 to 6 mm, 7,000 rpm | torque 41.3 and 41.2 N m | yes |

## Comparison with a measured engine

The KTM 510 single of a university race car, from a published thesis (`ktm510.json` gives the source). Nothing was adjusted to its torque. It was measured on a chassis dynamometer and the driveline loss was not removed.

| Friction formula | Inlet length | Mean error, 5,500 to 7,200 rpm | Typical error at one speed (root mean square) | Largest error |
|---|---|---|---|---|
| the thesis | as published | +2% | 7% | 13% |
| tools/cylinder, unscaled | as published | -3% | 8% | 10% |
| the thesis | 350 mm instead | +1% | 4% | 9% |

| rpm | Measured, N m | Calculated, N m |
|---|---|---|
| 5,500 | 45.2 | 50.7 |
| 5,800 | 43.7 | 49.1 |
| 6,100 | 45.1 | 46.9 |
| 6,400 | 48.2 | 46.2 |
| 6,700 | 48.7 | 47.3 |
| 7,000 | 48.5 | 47.4 |

## Match with the published figures for the original

Before any weighting, the 96 sets of inputs give the original 35 to 50 N m at 8,500 rpm (middle 43.3) against a published 42, and 47 to 69 hp at 10,000 rpm (middle 57.3) against a published 51.3. Sets that come closer to both figures then count for more. The weighting leaves the equivalent of 37 equal sets. 23 sets are within 3 N m and 3 hp of both.

## Full-throttle torque, N m

Middle estimate, with the 10 to 90% range in brackets. The range includes the input ranges and the model's own error of 8%.

| rpm | Original RXV 450, 13:1 | Modified original, 12:1 | Custom engine as drawn, 11.78:1 | Custom engine, valve pockets opened out, 10.7:1 |
|---|---|---|---|---|
| 2,000 | 34.7 (29 to 39) | 34.4 (28 to 39) | 37.5 (33 to 41) | 34.5 (29 to 38) |
| 3,000 | 38.1 (33 to 43) | 37.6 (33 to 43) | 40.3 (36 to 45) | 37.4 (32 to 42) |
| 4,000 | 39.8 (34 to 45) | 39.3 (34 to 44) | 41.5 (37 to 46) | 38.2 (34 to 43) |
| 5,000 | 42.7 (37 to 48) | 42.0 (36 to 47) | 41.4 (37 to 46) | 40.9 (35 to 46) |
| 6,000 | 44.8 (39 to 50) | 44.0 (38 to 50) | 41.1 (37 to 46) | 43.2 (37 to 49) |
| 7,000 | 44.4 (38 to 50) | 43.5 (37 to 49) | 39.0 (34 to 43) | 43.9 (38 to 49) |
| 8,000 | 43.1 (37 to 48) | 42.3 (36 to 47) | 35.0 (30 to 40) | 42.6 (37 to 48) |
| 8,500 | 41.5 (37 to 46) | 40.5 (36 to 45) | 32.3 (27 to 37) | 41.3 (37 to 47) |
| 9,000 | 40.7 (36 to 45) | 39.8 (35 to 44) | 29.3 (25 to 34) | 40.5 (36 to 45) |
| 10,000 | 37.5 (33 to 42) | 36.5 (32 to 41) |  |  |
| 11,000 | 33.6 (29 to 39) |  |  |  |

## Full-throttle power, hp

| rpm | Original RXV 450, 13:1 | Modified original, 12:1 | Custom engine as drawn, 11.78:1 | Custom engine, valve pockets opened out |
|---|---|---|---|---|
| 2,000 | 9.7 (8 to 11) | 9.6 (8 to 11) | 10.5 (9 to 12) | 9.7 (8 to 11) |
| 3,000 | 16.1 (14 to 18) | 15.8 (14 to 18) | 17.0 (15 to 19) | 15.8 (13 to 18) |
| 4,000 | 22.4 (19 to 25) | 22.1 (19 to 25) | 23.3 (21 to 26) | 21.5 (19 to 24) |
| 5,000 | 30.0 (26 to 34) | 29.5 (25 to 33) | 29.1 (26 to 32) | 28.7 (25 to 32) |
| 6,000 | 37.8 (33 to 42) | 37.1 (32 to 42) | 34.6 (31 to 39) | 36.4 (31 to 41) |
| 7,000 | 43.6 (37 to 49) | 42.8 (36 to 48) | 38.3 (34 to 43) | 43.1 (37 to 48) |
| 8,000 | 48.5 (42 to 54) | 47.5 (41 to 53) | 39.3 (34 to 45) | 47.9 (42 to 53) |
| 8,500 | 49.6 (44 to 55) | 48.4 (43 to 54) | 38.5 (33 to 44) | 49.3 (44 to 56) |
| 9,000 | 51.5 (46 to 58) | 50.3 (45 to 56) | 37.1 (31 to 43) | 51.1 (46 to 57) |
| 10,000 | 52.7 (46 to 59) | 51.3 (45 to 57) |  |  |
| 11,000 | 51.9 (45 to 61) |  |  |  |

## Differences between the engines

Each set of inputs is applied to every engine, so an error that they share largely cancels here. The ranges are 10 to 90% of the sets and leave out the model's own error.

| rpm | Modified less original, N m | Custom less modified, N m | Custom with pockets opened out less custom as drawn, N m |
|---|---|---|---|
| 2,000 | -0.3 (-0.4 to -0.2) | +2.7 (+1.3 to +7.8) | -3.1 (-6.9 to -1.3) |
| 3,000 | -0.5 (-0.6 to -0.3) | +2.8 (-0.8 to +5.6) | -3.4 (-6.2 to -0.2) |
| 4,000 | -0.5 (-0.6 to -0.4) | +2.6 (-0.3 to +5.5) | -3.4 (-5.4 to -0.6) |
| 5,000 | -0.7 (-0.8 to -0.6) | -1.1 (-2.8 to +3.0) | -0.4 (-4.1 to +1.6) |
| 6,000 | -0.7 (-0.8 to -0.6) | -2.7 (-5.1 to +0.8) | +2.1 (-0.7 to +4.1) |
| 7,000 | -0.8 (-0.9 to -0.7) | -5.0 (-8.5 to -0.7) | +4.6 (+0.6 to +7.1) |
| 8,000 | -0.8 (-0.9 to -0.7) | -7.5 (-10.5 to +0.4) | +8.6 (+1.9 to +10.9) |
| 8,500 | -0.9 (-1.0 to -0.8) | -9.3 (-12.2 to -3.2) | +10.4 (+4.5 to +12.5) |
| 9,000 | -0.9 (-1.1 to -0.8) | -10.6 (-14.0 to -5.2) | +12.1 (+6.8 to +14.1) |
| 10,000 | -1.0 (-1.1 to -0.9) |  |  |
| 11,000 |  |  |  |

## Sport and adventure tunings

The adventure tuning holds torque to 42 N m. The last column is the highest power if the torque limit of 42 N m could be held up to the limiter, which is the assumption in the design basis.

| Engine and tuning | Limiter, rpm | Highest torque, N m | Highest power, hp | Power at a constant 42 N m, hp |
|---|---|---|---|---|
| Modified, sport | 10,000 | 44.0 (38 to 50) at 6,000 | 51 (45 to 57) at 10,000 | 59 |
| Modified, adventure | 8,000 | 42.0 (36 to 42) at 5,250 | 47 (41 to 47) at 8,000 | 47 |
| Custom, sport | 9,000 | 41.5 (37 to 46) at 4,000 | 39 (34 to 45) at 8,000 | 53 |
| Custom, adventure | 8,000 | 41.5 (37 to 42) at 4,000 | 39 (34 to 45) at 8,000 | 47 |

## Inlet length outside the head

Custom engine with the valve pockets opened out. Mean torque of the 12 sets that match the published figures best, with only this length changed.

| rpm | 130 mm | 200 mm | 300 mm | 400 mm |
|---|---|---|---|---|
| 2,000 | 34.1 | 33.7 | 32.9 | 32.6 |
| 3,000 | 38.1 | 37.7 | 36.9 | 37.1 |
| 4,000 | 37.5 | 37.8 | 38.7 | 39.7 |
| 5,000 | 39.1 | 39.5 | 42.7 | 45.9 |
| 6,000 | 41.9 | 42.3 | 46.3 | 42.9 |
| 7,000 | 42.1 | 44.5 | 43.0 | 44.5 |
| 8,000 | 42.1 | 44.8 | 43.0 | 41.3 |
| 8,500 | 42.8 | 43.1 | 41.7 | 39.1 |
| 9,000 | 41.5 | 40.7 | 39.7 | 37.0 |
