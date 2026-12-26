# Load cases: results

Written by `loadcases.py`; do not edit by hand. Every figure is calculated, from uncalibrated pressures and the inputs of the tools it reads. Nothing has been built or tested.

## Full-throttle curve and bearing loads

At each speed the inlet pressure ratio is the raised set's 1.144, or the lower one that brings the torque down to 42 N m. Loads are the highest over the cycle. "Strongest" is a single cycle at 1.2 times the average pressure.

### Custom, 11.32:1

| rpm | Inlet pressure ratio | Torque, N m | Power, hp | Peak pressure, MPa | Rod bearing, average, kN (MPa) | Rod bearing, strongest, kN (MPa) | Left main, kN | Right main, kN | Highest main, MPa |
|---|---|---|---|---|---|---|---|---|---|
| 2,000 | 1.100 | 42.0 | 12 | 7.0 | 30.6 (51) | 37.0 (62) | 19.0 | 19.0 | 21 |
| 3,000 | 1.066 | 42.0 | 18 | 6.9 | 29.1 (49) | 35.4 (60) | 18.5 | 18.5 | 20 |
| 4,000 | 1.061 | 42.0 | 24 | 6.9 | 27.8 (47) | 34.1 (57) | 18.2 | 18.2 | 20 |
| 5,000 | 1.070 | 42.0 | 29 | 6.9 | 26.4 (44) | 32.7 (55) | 18.1 | 18.1 | 20 |
| 6,000 | 1.086 | 42.0 | 35 | 7.0 | 24.7 (42) | 31.1 (52) | 17.9 | 17.9 | 20 |
| 7,000 | 1.107 | 42.0 | 41 | 7.1 | 22.9 (38) | 29.3 (49) | 17.8 | 17.8 | 20 |
| 8,000 | 1.133 | 42.0 | 47 | 7.3 | 20.7 (35) | 27.3 (46) | 17.7 | 17.7 | 19 |
| 9,000 | 1.144 | 40.6 | 51 | 7.3 | 17.5 (29) | 24.1 (41) | 17.1 | 17.1 | 19 |

### Modified original, 12:1

The original's piston and rod masses are not held. The custom model's earlier masses stand in, with the best counterweight (assumed), so the main bearing loads are left out.

| rpm | Inlet pressure ratio | Torque, N m | Power, hp | Peak pressure, MPa | Rod bearing, average, kN (MPa) | Rod bearing, strongest, kN (MPa) |
|---|---|---|---|---|---|---|
| 2,000 | 1.081 | 42.0 | 12 | 7.3 | 31.9 (55) | 38.5 (67) |
| 3,000 | 1.045 | 42.0 | 18 | 7.2 | 30.1 (52) | 36.6 (63) |
| 4,000 | 1.049 | 42.0 | 24 | 7.2 | 28.5 (49) | 35.0 (61) |
| 5,000 | 1.061 | 42.0 | 29 | 7.3 | 26.6 (46) | 33.2 (58) |
| 6,000 | 1.077 | 42.0 | 35 | 7.3 | 24.5 (42) | 31.2 (54) |
| 7,000 | 1.098 | 42.0 | 41 | 7.5 | 22.0 (38) | 28.8 (50) |
| 8,000 | 1.122 | 42.0 | 47 | 7.6 | 19.2 (33) | 26.1 (45) |
| 9,000 | 1.144 | 41.3 | 52 | 7.7 | 19.9 (35) | 22.7 (39) |
| 10,000 | 1.144 | 38.3 | 54 | 7.5 | 24.6 (43) | 24.6 (43) |

## Rod shell rating

The rating that leaves 10% to 15% over the strongest cycles.

| Engine | Worst speed | Strongest cycles, MPa | Rating needed, MPa |
|---|---|---|---|
| Custom | 2,000 | 62 | 68 to 71 |
| Modified original | 2,000 | 67 | 73 to 77 |

## Upper estimate of the torque, from the pipe model

The torque at each speed is the upper end of the 10 to 90% range in `tools/airflow`. For the custom engine it is the higher of the engine as drawn and the engine with its valve pockets opened out. The curve is uncalibrated, and it is an upper estimate and not the expected torque. The inlet pressure is set at each speed to reach it. The 42 N m case is beside it.

### Custom

| rpm | Torque, N m | Inlet pressure ratio | Peak pressure, MPa | The same at 42 N m | Rod bearing, average, MPa | The same at 42 N m | Rod bearing, strongest, MPa | The same at 42 N m | Highest main, average, kN | The same at 42 N m |
|---|---|---|---|---|---|---|---|---|---|---|
| 2,000 | 38.5 | 1.036 | 6.5 | 7.0 | 48 | 51 | 58 | 62 | 17.6 | 19.0 |
| 3,000 | 42.3 | 1.071 | 6.9 | 6.9 | 49 | 49 | 60 | 60 | 18.6 | 18.5 |
| 4,000 | 43.6 | 1.085 | 7.1 | 6.9 | 48 | 47 | 59 | 57 | 18.8 | 18.2 |
| 5,000 | 46.0 | 1.130 | 7.5 | 6.9 | 48 | 44 | 60 | 55 | 19.5 | 18.1 |
| 6,000 | 48.0 | 1.177 | 7.8 | 7.0 | 48 | 42 | 60 | 52 | 20.1 | 17.9 |
| 7,000 | 47.7 | 1.193 | 7.9 | 7.1 | 44 | 38 | 56 | 49 | 19.9 | 17.8 |
| 8,000 | 46.9 | 1.204 | 7.9 | 7.3 | 40 | 35 | 52 | 46 | 19.5 | 17.7 |
| 9,000 | 45.1 | 1.206 | 7.9 | 7.3 | 34 | 29 | 46 | 41 | 18.7 | 17.1 |

### Modified original

| rpm | Torque, N m | Inlet pressure ratio | Peak pressure, MPa | The same at 42 N m | Rod bearing, average, MPa | The same at 42 N m | Rod bearing, strongest, MPa | The same at 42 N m |
|---|---|---|---|---|---|---|---|---|
| 2,000 | 38.0 | 1.017 | 6.8 | 7.3 | 51 | 55 | 61 | 67 |
| 3,000 | 42.0 | 1.045 | 7.2 | 7.2 | 52 | 52 | 63 | 63 |
| 4,000 | 43.4 | 1.062 | 7.4 | 7.2 | 51 | 49 | 62 | 61 |
| 5,000 | 47.1 | 1.123 | 7.9 | 7.3 | 51 | 46 | 64 | 58 |
| 6,000 | 49.1 | 1.170 | 8.3 | 7.3 | 50 | 42 | 63 | 54 |
| 7,000 | 48.5 | 1.182 | 8.3 | 7.5 | 45 | 38 | 58 | 50 |
| 8,000 | 47.3 | 1.191 | 8.3 | 7.6 | 39 | 33 | 52 | 45 |
| 9,000 | 44.8 | 1.187 | 8.2 | 7.7 | 35 | 35 | 44 | 39 |
| 10,000 | 41.4 | 1.178 | 7.9 | 7.5 | 43 | 43 | 43 | 43 |

The rod shell rating that leaves 10% to 15% over the strongest cycles of this curve:

| Engine | Worst speed | Strongest cycles, MPa | Rating needed, MPa | Highest torque on the curve, N m |
|---|---|---|---|---|
| Custom | 3,000 | 60 | 66 to 69 | 48 |
| Modified original | 5,000 | 64 | 70 to 73 | 49 |

## Gearbox bearings and clutch, by torque at full throttle

Rating life over the reference ride of `tools/duty`, on the same method and shock factor. Only the ride's full-throttle state changes.

| Engine | Torque used at full throttle | Torque in the ride's full-throttle state, N m | Shortest of the four, h | All four as a set, h |
|---|---|---|---|---|
| Custom | 42 N m limit | 42.0 | 7,095 | 3,154 |
| Custom | Upper estimate | 47.3 | 5,005 | 2,382 |
| Custom | Raised inlet, as in `tools/duty` | 44.0 | 6,215 | 2,844 |
| Modified original | 42 N m limit | 42.0 | 2,742 | 1,936 |
| Modified original | Upper estimate | 47.9 | 1,867 | 1,381 |
| Modified original | Raised inlet, as in `tools/duty` | 45.0 | 2,240 | 1,625 |

The upper estimate's highest torque puts 122 N m on the clutch (custom), 125 N m on the clutch (modified original), against 107 N m at 42 N m. The hardest pull in first gear does not change in the sport tuning: the tyre slips at 6.0 kN of chain pull, which needs only 35 N m at the crank.

## Force on the head

Pressure acts out to the ring where the gasket seals. The gasket's opening as drawn is the smallest that ring can be; the real one comes from the gasket maker.

| Case, custom engine | Pressure, MPa | Force over the bore, kN | Force over the 77 mm opening, kN |
|---|---|---|---|
| 42 N m, 3,000 rpm, average | 6.9 | 31 | 32 |
| 42 N m, 3,000 rpm, strongest | 8.3 | 37 | 38 |
| Raised set, 3,000 rpm, average | 7.5 | 34 | 35 |
| Raised set, 3,000 rpm, strongest | 9.0 | 41 | 42 |
| Upper torque estimate, 8,000 rpm, average | 7.9 | 36 | 37 |
| Upper torque estimate, 8,000 rpm, strongest | 9.5 | 43 | 44 |

## Low-speed running

Speed swing over one cycle, highest to lowest, as a share of the mean, for the crank, rotor and gears alone (0.00526 kg m² in the custom engine, measured in the model). The clutch basket and the pull of the drive are left out. Above about 30% the figure only shows that the inertia is too small for the sum to hold.

| Custom engine, state | rpm | Peak pressure, MPa | Speed swing |
|---|---|---|---|
| Lane, firm and level | 2,849 | 1.5 | 12% |
| Lane, soft climb | 2,602 | 2.0 | 21% |
| Standing at idle | 1,900 | 1.1 | 17% |

## Heavier pistons in the modified engine

Pistons 15% heavier add 43 g to each cylinder. At 10,000 rpm, with the crank not rebalanced, one adds up to 1.4 kN and the two together up to 1.5 kN of unbalanced force.
