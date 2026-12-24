# Load cases: results

Written by `loadcases.py`; do not edit by hand. Every figure is calculated, from uncalibrated pressures and the inputs of the tools it reads. Nothing has been built or tested.

## Full-throttle curve and bearing loads

At each speed the inlet pressure ratio is the raised set's 1.144, or the lower one that brings the torque down to 42 N m. Loads are the highest over the cycle. "Strongest" is a single cycle at 1.2 times the average pressure.

### Custom, 11.32:1

| rpm | Inlet pressure ratio | Torque, N m | Power, hp | Peak pressure, MPa | Rod bearing, average, kN (MPa) | Rod bearing, strongest, kN (MPa) | Left main, kN | Right main, kN | Highest main, MPa |
|---|---|---|---|---|---|---|---|---|---|
| 2,000 | 1.100 | 42.0 | 12 | 7.0 | 30.7 (52) | 37.0 (62) | 18.9 | 18.9 | 21 |
| 3,000 | 1.066 | 42.0 | 18 | 6.9 | 29.2 (49) | 35.5 (60) | 18.2 | 18.2 | 20 |
| 4,000 | 1.061 | 42.0 | 24 | 6.9 | 28.0 (47) | 34.2 (58) | 17.8 | 17.8 | 20 |
| 5,000 | 1.070 | 42.0 | 29 | 6.9 | 26.6 (45) | 32.9 (55) | 17.5 | 17.5 | 19 |
| 6,000 | 1.086 | 42.0 | 35 | 7.0 | 25.1 (42) | 31.4 (53) | 17.1 | 17.1 | 19 |
| 7,000 | 1.107 | 42.0 | 41 | 7.1 | 23.3 (39) | 29.8 (50) | 16.7 | 16.6 | 18 |
| 8,000 | 1.133 | 42.0 | 47 | 7.3 | 21.3 (36) | 27.9 (47) | 16.2 | 16.2 | 18 |
| 9,000 | 1.144 | 40.6 | 51 | 7.3 | 18.2 (31) | 24.8 (42) | 15.2 | 15.2 | 17 |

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
| Custom | 2,000 | 62 | 68 to 72 |
| Modified original | 2,000 | 67 | 73 to 77 |

## Force on the head

Pressure acts out to the ring where the gasket seals. The gasket's opening as drawn is the smallest that ring can be; the real one comes from the gasket maker.

| Case, custom engine, 3,000 rpm | Pressure, MPa | Force over the bore, kN | Force over the 77 mm opening, kN |
|---|---|---|---|
| 42 N m, average | 6.9 | 31 | 32 |
| 42 N m, strongest | 8.3 | 37 | 38 |
| Raised set, average | 7.5 | 34 | 35 |
| Raised set, strongest | 9.0 | 41 | 42 |

## Low-speed running

Speed swing over one cycle, highest to lowest, as a share of the mean, for the crank, rotor and gears alone (0.00498 kg m² in the custom engine, measured in the model). The clutch basket and the pull of the drive are left out. Above about 30% the figure only shows that the inertia is too small for the sum to hold.

| Custom engine, state | rpm | Peak pressure, MPa | Speed swing |
|---|---|---|---|
| Lane, firm and level | 2,849 | 1.5 | 13% |
| Lane, soft climb | 2,602 | 2.0 | 22% |
| Standing at idle | 1,900 | 1.1 | 18% |

## Heavier pistons in the modified engine

Pistons 15% heavier add 43 g to each cylinder. At 10,000 rpm, with the crank not rebalanced, one adds up to 1.4 kN and the two together up to 1.5 kN of unbalanced force.
