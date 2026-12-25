# Torque and power results

Written by `airflow.py` from `samples.csv`. Every figure is calculated unless it is marked otherwise. No engine has been measured.

## Checks

| Check | Result | Pass |
|---|---|---|
| Shock tube (Sod), pressure and speed behind the shock | 30.31 kPa and 293.4 m/s against 30.31 kPa and 293.3 m/s exactly | yes |
| One metre pipe closed at one end, time between pressure reversals | 5.74 ms against 5.75 ms | yes |
| Energy account of each cylinder, 7,000 rpm | closes to 0.02% of the fuel energy | yes |
| Pipe cells halved from 12 to 6 mm, 7,000 rpm | torque 43.3 and 43.3 N m | yes |

## Comparison with a measured engine

The KTM 510 single of a university race car, from a published thesis (`ktm510.json` gives the source). Nothing was adjusted to its torque. It was measured on a chassis dynamometer and the driveline loss was not removed.

| Friction formula | Inlet length | Mean error, 5,500 to 7,200 rpm | Typical error at one speed (root mean square) | Largest error |
|---|---|---|---|---|
| the thesis | as published | +2% | 7% | 14% |
| tools/cylinder, unscaled | as published | -3% | 8% | 10% |
| the thesis | 350 mm instead | +0% | 4% | 8% |

| rpm | Measured, N m | Calculated, N m |
|---|---|---|
| 5,500 | 45.2 | 50.9 |
| 5,800 | 43.7 | 49.5 |
| 6,100 | 45.1 | 46.9 |
| 6,400 | 48.2 | 45.9 |
| 6,700 | 48.7 | 47.2 |
| 7,000 | 48.5 | 47.6 |

## Match with the published figures for the original

Before any weighting, the 96 sets of inputs give the original 34 to 50 N m at 8,500 rpm (middle 43.5) against a published 42, and 46 to 70 hp at 10,000 rpm (middle 58.2) against a published 51.3. Sets that come closer to both figures then count for more. The weighting leaves the equivalent of 32 equal sets. 15 sets are within 3 N m and 3 hp of both.

## Full-throttle torque, N m

Middle estimate, with the 10 to 90% range in brackets. The range includes the input ranges and the model's own error of 8%.

| rpm | Original RXV 450, 13:1 | Modified original, 12:1 | Custom engine as drawn, 11.3:1 | Custom engine, valve pockets opened out, 10.2:1 |
|---|---|---|---|---|
| 2,000 | 33.9 (28 to 38) | 33.6 (27 to 38) | 34.6 (30 to 38) | 33.8 (28 to 37) |
| 3,000 | 37.2 (32 to 43) | 36.6 (32 to 42) | 37.4 (33 to 42) | 36.0 (31 to 41) |
| 4,000 | 39.1 (34 to 44) | 38.6 (33 to 43) | 39.3 (35 to 44) | 37.2 (33 to 42) |
| 5,000 | 42.3 (36 to 48) | 41.7 (36 to 47) | 41.1 (36 to 46) | 39.9 (34 to 45) |
| 6,000 | 43.7 (38 to 50) | 42.9 (37 to 49) | 42.8 (37 to 48) | 42.1 (36 to 48) |
| 7,000 | 43.9 (37 to 49) | 43.0 (36 to 49) | 41.7 (37 to 47) | 41.9 (37 to 48) |
| 8,000 | 42.8 (36 to 48) | 42.0 (35 to 47) | 39.8 (35 to 45) | 42.1 (36 to 47) |
| 8,500 | 41.1 (36 to 46) | 40.3 (36 to 45) | 39.0 (34 to 43) | 40.9 (36 to 46) |
| 9,000 | 41.0 (36 to 46) | 40.1 (36 to 45) | 37.1 (33 to 41) | 40.3 (36 to 45) |
| 10,000 | 38.0 (33 to 42) | 37.1 (33 to 41) |  |  |
| 11,000 | 34.3 (29 to 40) |  |  |  |

## Full-throttle power, hp

| rpm | Original RXV 450 | Modified original | Custom engine as drawn | Custom engine, valve pockets opened out |
|---|---|---|---|---|
| 2,000 | 9.5 (8 to 11) | 9.4 (8 to 11) | 9.7 (8 to 11) | 9.5 (8 to 11) |
| 3,000 | 15.7 (14 to 18) | 15.4 (13 to 18) | 15.8 (14 to 18) | 15.2 (13 to 17) |
| 4,000 | 22.0 (19 to 25) | 21.7 (19 to 24) | 22.1 (20 to 24) | 20.9 (18 to 23) |
| 5,000 | 29.7 (26 to 34) | 29.3 (25 to 33) | 28.8 (25 to 32) | 28.0 (24 to 31) |
| 6,000 | 36.8 (32 to 42) | 36.2 (31 to 41) | 36.0 (31 to 40) | 35.5 (30 to 40) |
| 7,000 | 43.1 (36 to 49) | 42.3 (36 to 48) | 41.0 (36 to 46) | 41.2 (36 to 47) |
| 8,000 | 48.1 (41 to 54) | 47.2 (40 to 53) | 44.8 (39 to 50) | 47.3 (41 to 53) |
| 8,500 | 49.0 (44 to 55) | 48.1 (43 to 54) | 46.5 (41 to 52) | 48.8 (43 to 55) |
| 9,000 | 51.8 (46 to 58) | 50.7 (45 to 57) | 46.9 (42 to 52) | 50.9 (45 to 57) |
| 10,000 | 53.4 (47 to 59) | 52.1 (46 to 58) |  |  |
| 11,000 | 53.0 (45 to 62) |  |  |  |

## Differences between the engines

Each set of inputs is applied to every engine, so an error that they share largely cancels here. The ranges are 10 to 90% of the sets and leave out the model's own error.

| rpm | Modified less original, N m | Custom less modified, N m | Custom with pockets opened out less custom as drawn, N m |
|---|---|---|---|
| 2,000 | -0.3 (-0.4 to -0.2) | +0.9 (-0.4 to +3.0) | -1.3 (-1.7 to -0.7) |
| 3,000 | -0.4 (-0.6 to -0.3) | +0.5 (-0.4 to +2.5) | -1.7 (-2.7 to -0.9) |
| 4,000 | -0.5 (-0.6 to -0.4) | +0.4 (-0.6 to +2.0) | -1.9 (-2.5 to -1.2) |
| 5,000 | -0.6 (-0.8 to -0.6) | -0.4 (-1.4 to +0.7) | -1.2 (-2.5 to -0.5) |
| 6,000 | -0.7 (-0.8 to -0.6) | -0.6 (-1.9 to +0.8) | -0.4 (-1.2 to +0.5) |
| 7,000 | -0.8 (-0.9 to -0.7) | -1.3 (-2.6 to +0.9) | +0.5 (-0.5 to +1.4) |
| 8,000 | -0.8 (-0.9 to -0.7) | -1.6 (-2.9 to +1.0) | +1.8 (-0.4 to +2.8) |
| 8,500 | -0.9 (-1.0 to -0.8) | -1.8 (-3.9 to -0.3) | +2.7 (+0.5 to +3.5) |
| 9,000 | -0.9 (-1.1 to -0.8) | -2.6 (-4.8 to -1.2) | +3.2 (+1.4 to +4.4) |
| 10,000 | -0.9 (-1.0 to -0.8) |  |  |
| 11,000 |  |  |  |

## Sport and adventure tunings

The adventure tuning holds torque to 42 N m. The last column is the highest power if the torque limit of 42 N m could be held up to the limiter, which is the assumption in the design basis.

| Engine and tuning | Limiter, rpm | Highest torque, N m | Highest power, hp | Power at a constant 42 N m, hp |
|---|---|---|---|---|
| Modified, sport | 10,000 | 43.0 (36 to 49) at 7,000 | 52 (46 to 58) at 10,000 | 59 |
| Modified, adventure | 8,000 | 42.0 (36 to 42) at 5,250 | 47 (40 to 47) at 8,000 | 47 |
| Custom, sport | 9,000 | 42.8 (37 to 48) at 6,000 | 47 (42 to 52) at 9,000 | 53 |
| Custom, adventure | 8,000 | 42.0 (37 to 42) at 5,750 | 45 (39 to 47) at 8,000 | 47 |

## Inlet length outside the head

Custom engine with the valve pockets opened out. Mean torque of the 12 sets that match the published figures best, with only this length changed.

| rpm | 130 mm | 200 mm | 300 mm | 400 mm |
|---|---|---|---|---|
| 2,000 | 33.8 | 33.3 | 32.6 | 32.0 |
| 3,000 | 36.3 | 35.8 | 35.4 | 35.5 |
| 4,000 | 36.5 | 37.0 | 37.8 | 39.2 |
| 5,000 | 37.7 | 38.3 | 41.9 | 44.9 |
| 6,000 | 40.1 | 40.7 | 44.9 | 41.4 |
| 7,000 | 40.1 | 42.5 | 41.3 | 43.5 |
| 8,000 | 41.0 | 43.8 | 42.0 | 40.0 |
| 8,500 | 41.8 | 42.2 | 41.0 | 37.9 |
| 9,000 | 40.3 | 39.7 | 39.1 | 35.9 |
