# Cylinder model results

Written by `cylinder.py`. Do not edit by hand. Every figure below is calculated from assumed inputs (`inputs.json`), except where marked. Nothing has been built or tested.

## Numerical checks

| Check | Result | |
|---|---|---|
| Closed adiabatic compression, end temperature | 1478.81 K against 1478.82 K by separate integration | pass |
| Constant-volume burn from 700 K and 2 MPa | 2932 K, 9.17 MPa against 2932 K, 9.17 MPa | pass |
| Halving the step at 9,000 rpm | peak pressure 5.811 and 5.808 MPa, work 228.14 and 227.94 J | pass |
| Energy account, 9,000 rpm | closes to -0.00% of the fuel energy (tolerance 0.5%) | pass |

## How to read the pressures

Two sets at full throttle. **Untuned** has atmospheric pressure at the throttle. **Raised inlet** lifts that pressure until the original makes its claimed power at 11,000 rpm, as a stand-in for the pipe tuning the model lacks. The raised set is applied at every speed, which overstates the pressure away from the tuned speed, so it is an upper estimate for loads. The custom engine uses the RXV's ratio.

Each peak is for the average cycle with the middle burn, then the range from slow to fast burn, then the fast burn timed 5° too early. Single cycles vary: multiply by 1.2 (assumed) for the strongest.

## Custom engine as drawn

**Untuned**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 5.8 | 5.5 to 6.2 | 7.0 | 31.6 | 6.6 (9) | 0.77 | 4.7 |
| 3,000 | 5.7 | 5.5 to 6.2 | 7.0 | 31.8 | 10.0 (13) | 0.75 | 5.7 |
| 4,000 | 5.8 | 5.5 to 6.2 | 7.0 | 32.0 | 13.4 (18) | 0.75 | 6.7 |
| 5,000 | 5.8 | 5.6 to 6.2 | 7.1 | 31.8 | 16.6 (22) | 0.75 | 7.7 |
| 6,000 | 5.8 | 5.6 to 6.2 | 7.1 | 31.2 | 19.6 (26) | 0.75 | 8.7 |
| 7,000 | 5.8 | 5.6 to 6.2 | 7.1 | 30.5 | 22.3 (30) | 0.74 | 9.6 |
| 7,600 | 5.8 | 5.6 to 6.2 | 7.1 | 29.9 | 23.8 (32) | 0.74 | 10.2 |
| 8,000 | 5.8 | 5.6 to 6.2 | 7.1 | 29.5 | 24.7 (33) | 0.74 | 10.5 |
| 9,000 | 5.8 | 5.6 to 6.2 | 7.1 | 28.4 | 26.7 (36) | 0.73 | 11.4 |

**Raised inlet, ratio 1.144**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 7.6 | 7.3 to 8.2 | 9.3 | 45.9 | 9.6 (13) | 1.34 | 6.1 |
| 3,000 | 7.8 | 7.4 to 8.4 | 9.5 | 48.0 | 15.1 (20) | 1.23 | 7.4 |
| 4,000 | 7.9 | 7.5 to 8.4 | 9.6 | 48.6 | 20.3 (27) | 1.17 | 8.7 |
| 5,000 | 7.9 | 7.5 to 8.5 | 9.6 | 48.3 | 25.3 (34) | 1.14 | 9.8 |
| 6,000 | 7.9 | 7.5 to 8.4 | 9.6 | 47.4 | 29.8 (40) | 1.10 | 10.9 |
| 7,000 | 7.8 | 7.4 to 8.4 | 9.5 | 45.9 | 33.6 (45) | 1.07 | 12.0 |
| 7,600 | 7.7 | 7.4 to 8.3 | 9.4 | 44.8 | 35.6 (48) | 1.05 | 12.6 |
| 8,000 | 7.7 | 7.3 to 8.2 | 9.4 | 43.9 | 36.8 (49) | 1.03 | 13.0 |
| 9,000 | 7.5 | 7.2 to 8.1 | 9.2 | 41.4 | 39.0 (52) | 1.00 | 13.9 |


## Original 45.2, RXV timing

**Untuned**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 6.2 | 5.9 to 6.6 | 7.6 | 30.4 | 6.4 (9) | 0.75 | 4.8 |
| 3,000 | 6.1 | 5.9 to 6.6 | 7.5 | 30.6 | 9.6 (13) | 0.72 | 5.8 |
| 4,000 | 6.2 | 5.9 to 6.6 | 7.6 | 30.9 | 12.9 (17) | 0.72 | 6.8 |
| 5,000 | 6.2 | 6.0 to 6.7 | 7.7 | 30.8 | 16.1 (22) | 0.72 | 7.8 |
| 6,000 | 6.3 | 6.0 to 6.7 | 7.7 | 30.4 | 19.1 (26) | 0.72 | 8.7 |
| 7,000 | 6.3 | 6.0 to 6.7 | 7.7 | 29.7 | 21.8 (29) | 0.71 | 9.7 |
| 7,600 | 6.3 | 6.0 to 6.7 | 7.7 | 29.2 | 23.3 (31) | 0.71 | 10.2 |
| 8,000 | 6.3 | 6.0 to 6.7 | 7.7 | 28.9 | 24.2 (32) | 0.71 | 10.6 |
| 9,000 | 6.2 | 6.0 to 6.7 | 7.7 | 27.8 | 26.2 (35) | 0.71 | 11.5 |
| 10,000 | 6.2 | 6.0 to 6.6 | 7.6 | 26.6 | 27.8 (37) | 0.70 | 12.4 |
| 11,000 | 6.2 | 5.9 to 6.6 | 7.5 | 25.1 | 28.9 (39) | 0.69 | 13.2 |
| 11,500 | 6.1 | 5.9 to 6.5 | 7.5 | 24.3 | 29.2 (39) | 0.69 | 13.6 |

**Raised inlet, ratio 1.144**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 8.3 | 7.9 to 8.9 | 10.1 | 45.1 | 9.5 (13) | 1.40 | 6.3 |
| 3,000 | 8.5 | 8.1 to 9.1 | 10.4 | 47.9 | 15.0 (20) | 1.27 | 7.7 |
| 4,000 | 8.6 | 8.2 to 9.2 | 10.6 | 48.8 | 20.4 (27) | 1.20 | 8.9 |
| 5,000 | 8.6 | 8.3 to 9.3 | 10.6 | 48.8 | 25.6 (34) | 1.15 | 10.1 |
| 6,000 | 8.6 | 8.2 to 9.3 | 10.6 | 48.1 | 30.2 (41) | 1.11 | 11.2 |
| 7,000 | 8.6 | 8.2 to 9.2 | 10.5 | 46.7 | 34.2 (46) | 1.07 | 12.3 |
| 7,600 | 8.5 | 8.1 to 9.1 | 10.4 | 45.6 | 36.3 (49) | 1.05 | 12.9 |
| 8,000 | 8.4 | 8.1 to 9.0 | 10.4 | 44.7 | 37.5 (50) | 1.03 | 13.3 |
| 9,000 | 8.3 | 7.9 to 8.8 | 10.1 | 42.2 | 39.8 (53) | 0.99 | 14.2 |
| 10,000 | 8.0 | 7.7 to 8.6 | 9.8 | 39.2 | 41.0 (55) | 0.95 | 15.0 |
| 11,000 | 7.7 | 7.4 to 8.2 | 9.5 | 35.6 | 41.0 (55) | 0.90 | 15.7 |
| 11,500 | 7.6 | 7.3 to 8.1 | 9.3 | 34.0 | 40.9 (55) | 0.88 | 16.1 |


## Original 45.2, SXV timing

**Untuned**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 5.6 | 5.3 to 6.0 | 6.9 | 25.8 | 5.4 (7) | 0.68 | 4.3 |
| 3,000 | 5.6 | 5.4 to 6.0 | 6.9 | 26.6 | 8.3 (11) | 0.66 | 5.3 |
| 4,000 | 5.7 | 5.5 to 6.1 | 7.0 | 27.3 | 11.4 (15) | 0.67 | 6.3 |
| 5,000 | 5.8 | 5.6 to 6.2 | 7.1 | 27.6 | 14.4 (19) | 0.67 | 7.3 |
| 6,000 | 5.9 | 5.6 to 6.3 | 7.2 | 27.5 | 17.3 (23) | 0.68 | 8.3 |
| 7,000 | 5.9 | 5.7 to 6.3 | 7.3 | 27.2 | 19.9 (27) | 0.68 | 9.2 |
| 7,600 | 5.9 | 5.7 to 6.3 | 7.3 | 26.9 | 21.4 (29) | 0.68 | 9.8 |
| 8,000 | 5.9 | 5.7 to 6.3 | 7.3 | 26.7 | 22.4 (30) | 0.68 | 10.2 |
| 9,000 | 6.0 | 5.7 to 6.4 | 7.3 | 25.9 | 24.5 (33) | 0.68 | 11.1 |
| 10,000 | 6.0 | 5.7 to 6.4 | 7.3 | 25.1 | 26.2 (35) | 0.68 | 12.1 |
| 11,000 | 5.9 | 5.7 to 6.3 | 7.3 | 24.0 | 27.6 (37) | 0.67 | 13.0 |
| 11,500 | 5.9 | 5.7 to 6.3 | 7.3 | 23.4 | 28.1 (38) | 0.67 | 13.4 |

**Raised inlet, ratio 1.200**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 7.8 | 7.5 to 8.4 | 9.6 | 40.8 | 8.5 (11) | 1.39 | 5.8 |
| 3,000 | 8.2 | 7.8 to 8.8 | 10.0 | 44.4 | 13.9 (19) | 1.25 | 7.2 |
| 4,000 | 8.4 | 8.0 to 9.0 | 10.3 | 46.1 | 19.3 (26) | 1.19 | 8.5 |
| 5,000 | 8.5 | 8.1 to 9.1 | 10.4 | 46.8 | 24.5 (33) | 1.15 | 9.8 |
| 6,000 | 8.5 | 8.1 to 9.1 | 10.5 | 46.8 | 29.4 (39) | 1.12 | 11.0 |
| 7,000 | 8.5 | 8.2 to 9.2 | 10.5 | 46.3 | 33.9 (46) | 1.09 | 12.2 |
| 7,600 | 8.5 | 8.1 to 9.1 | 10.5 | 45.6 | 36.3 (49) | 1.07 | 12.9 |
| 8,000 | 8.5 | 8.1 to 9.1 | 10.5 | 45.1 | 37.8 (51) | 1.06 | 13.3 |
| 9,000 | 8.4 | 8.1 to 9.0 | 10.3 | 43.5 | 41.0 (55) | 1.03 | 14.4 |
| 10,000 | 8.3 | 7.9 to 8.9 | 10.2 | 41.4 | 43.3 (58) | 0.99 | 15.4 |
| 11,000 | 8.1 | 7.8 to 8.7 | 10.0 | 38.9 | 44.8 (60) | 0.96 | 16.4 |
| 11,500 | 8.0 | 7.7 to 8.6 | 9.8 | 37.5 | 45.2 (61) | 0.94 | 16.8 |


Worst energy error over all cases: 0.00% of fuel energy; worst drift between cycles: 0.000%.
