# Cylinder model results

Written by `cylinder.py`. Do not edit by hand. Every figure below is calculated from assumed inputs (`inputs.json`), except where marked. Nothing has been built or tested.

## Numerical checks

| Check | Result | |
|---|---|---|
| Closed adiabatic compression, end temperature | 1489.91 K against 1489.91 K by separate integration | pass |
| Constant-volume burn from 700 K and 2 MPa | 2932 K, 9.17 MPa against 2932 K, 9.17 MPa | pass |
| Halving the step at 9,000 rpm | peak pressure 6.357 and 6.354 MPa, work 250.24 and 250.10 J | pass |
| Energy account, 9,000 rpm | closes to -0.00% of the fuel energy (tolerance 0.5%) | pass |

## How to read the pressures

Two sets at full throttle. **Untuned** has atmospheric pressure at the throttle. **Raised inlet** lifts that pressure until the original makes its claimed power at 11,000 rpm, as a stand-in for the pipe tuning the model lacks. The raised set is applied at every speed, which overstates the pressure away from the tuned speed, so it is an upper estimate for loads. The custom engine uses the RXV's ratio.

Each peak is for the average cycle with the middle burn, then the range from slow to fast burn, then the fast burn timed 5° too early. Single cycles vary: multiply by 1.2 (assumed) for the strongest.

## Custom engine as drawn

**Untuned**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 6.3 | 6.0 to 6.8 | 7.7 | 35.1 | 7.3 (10) | 0.83 | 5.0 |
| 3,000 | 6.3 | 6.1 to 6.8 | 7.7 | 35.8 | 11.2 (15) | 0.82 | 6.1 |
| 4,000 | 6.4 | 6.1 to 6.9 | 7.8 | 36.1 | 15.1 (20) | 0.82 | 7.0 |
| 5,000 | 6.4 | 6.1 to 6.9 | 7.8 | 35.8 | 18.8 (25) | 0.82 | 8.0 |
| 6,000 | 6.4 | 6.2 to 6.9 | 7.8 | 35.2 | 22.1 (30) | 0.81 | 8.9 |
| 7,000 | 6.4 | 6.1 to 6.9 | 7.8 | 34.3 | 25.2 (34) | 0.81 | 9.8 |
| 7,600 | 6.4 | 6.1 to 6.9 | 7.8 | 33.7 | 26.8 (36) | 0.81 | 10.3 |
| 8,000 | 6.4 | 6.1 to 6.9 | 7.8 | 33.2 | 27.8 (37) | 0.81 | 10.7 |
| 9,000 | 6.4 | 6.1 to 6.8 | 7.7 | 31.8 | 29.9 (40) | 0.80 | 11.5 |

**Raised inlet, ratio 1.133**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 7.9 | 7.5 to 8.5 | 9.6 | 46.9 | 9.8 (13) | 1.21 | 6.2 |
| 3,000 | 8.0 | 7.6 to 8.6 | 9.8 | 48.7 | 15.3 (21) | 1.15 | 7.4 |
| 4,000 | 8.1 | 7.7 to 8.7 | 9.8 | 49.0 | 20.5 (28) | 1.11 | 8.5 |
| 5,000 | 8.1 | 7.7 to 8.7 | 9.9 | 48.6 | 25.4 (34) | 1.09 | 9.6 |
| 6,000 | 8.1 | 7.7 to 8.6 | 9.8 | 47.7 | 29.9 (40) | 1.07 | 10.6 |
| 7,000 | 8.0 | 7.6 to 8.6 | 9.8 | 46.3 | 34.0 (46) | 1.05 | 11.6 |
| 7,600 | 8.0 | 7.6 to 8.5 | 9.7 | 45.2 | 36.0 (48) | 1.04 | 12.2 |
| 8,000 | 7.9 | 7.6 to 8.5 | 9.7 | 44.4 | 37.2 (50) | 1.03 | 12.6 |
| 9,000 | 7.8 | 7.4 to 8.3 | 9.5 | 42.0 | 39.5 (53) | 1.00 | 13.4 |


## Original 45.2, RXV timing

**Untuned**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 6.3 | 6.0 to 6.8 | 7.7 | 32.2 | 6.8 (9) | 0.77 | 4.9 |
| 3,000 | 6.3 | 6.0 to 6.7 | 7.7 | 32.5 | 10.2 (14) | 0.74 | 5.8 |
| 4,000 | 6.4 | 6.1 to 6.8 | 7.8 | 32.8 | 13.8 (18) | 0.74 | 6.8 |
| 5,000 | 6.4 | 6.1 to 6.9 | 7.9 | 32.7 | 17.1 (23) | 0.74 | 7.7 |
| 6,000 | 6.4 | 6.2 to 6.9 | 7.9 | 32.2 | 20.2 (27) | 0.74 | 8.6 |
| 7,000 | 6.4 | 6.2 to 6.9 | 7.9 | 31.5 | 23.1 (31) | 0.74 | 9.4 |
| 7,600 | 6.4 | 6.2 to 6.9 | 7.9 | 31.0 | 24.6 (33) | 0.74 | 10.0 |
| 8,000 | 6.4 | 6.2 to 6.9 | 7.9 | 30.6 | 25.6 (34) | 0.74 | 10.3 |
| 9,000 | 6.4 | 6.1 to 6.8 | 7.9 | 29.4 | 27.7 (37) | 0.73 | 11.2 |
| 10,000 | 6.4 | 6.1 to 6.8 | 7.8 | 28.0 | 29.3 (39) | 0.72 | 12.0 |
| 11,000 | 6.3 | 6.0 to 6.7 | 7.7 | 26.4 | 30.4 (41) | 0.71 | 12.7 |
| 11,500 | 6.2 | 6.0 to 6.6 | 7.6 | 25.4 | 30.6 (41) | 0.70 | 13.1 |

**Raised inlet, ratio 1.133**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 8.2 | 7.8 to 8.8 | 10.0 | 45.5 | 9.5 (13) | 1.33 | 6.2 |
| 3,000 | 8.4 | 8.0 to 9.0 | 10.3 | 48.0 | 15.1 (20) | 1.22 | 7.5 |
| 4,000 | 8.5 | 8.1 to 9.1 | 10.4 | 48.9 | 20.5 (27) | 1.16 | 8.6 |
| 5,000 | 8.5 | 8.2 to 9.2 | 10.5 | 48.8 | 25.6 (34) | 1.12 | 9.7 |
| 6,000 | 8.6 | 8.2 to 9.2 | 10.5 | 48.2 | 30.3 (41) | 1.09 | 10.8 |
| 7,000 | 8.5 | 8.1 to 9.1 | 10.5 | 46.9 | 34.4 (46) | 1.06 | 11.7 |
| 7,600 | 8.4 | 8.1 to 9.0 | 10.4 | 45.9 | 36.5 (49) | 1.04 | 12.3 |
| 8,000 | 8.4 | 8.0 to 9.0 | 10.3 | 45.0 | 37.7 (51) | 1.02 | 12.7 |
| 9,000 | 8.2 | 7.9 to 8.8 | 10.1 | 42.4 | 40.0 (54) | 0.98 | 13.5 |
| 10,000 | 8.0 | 7.6 to 8.5 | 9.8 | 39.2 | 41.1 (55) | 0.94 | 14.2 |
| 11,000 | 7.6 | 7.3 to 8.2 | 9.4 | 35.6 | 41.0 (55) | 0.89 | 14.8 |
| 11,500 | 7.5 | 7.2 to 8.0 | 9.2 | 34.1 | 41.0 (55) | 0.87 | 15.1 |


## Original 45.2, SXV timing

**Untuned**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 5.7 | 5.5 to 6.1 | 7.0 | 28.4 | 6.0 (8) | 0.70 | 4.5 |
| 3,000 | 5.8 | 5.5 to 6.2 | 7.1 | 29.2 | 9.2 (12) | 0.69 | 5.4 |
| 4,000 | 5.9 | 5.7 to 6.3 | 7.3 | 29.9 | 12.5 (17) | 0.70 | 6.3 |
| 5,000 | 6.0 | 5.8 to 6.4 | 7.4 | 30.2 | 15.8 (21) | 0.70 | 7.2 |
| 6,000 | 6.1 | 5.8 to 6.5 | 7.5 | 30.0 | 18.9 (25) | 0.71 | 8.1 |
| 7,000 | 6.1 | 5.9 to 6.5 | 7.5 | 29.6 | 21.7 (29) | 0.71 | 9.0 |
| 7,600 | 6.1 | 5.9 to 6.6 | 7.5 | 29.3 | 23.3 (31) | 0.71 | 9.5 |
| 8,000 | 6.1 | 5.9 to 6.6 | 7.5 | 29.0 | 24.3 (33) | 0.71 | 9.9 |
| 9,000 | 6.2 | 5.9 to 6.6 | 7.6 | 28.2 | 26.6 (36) | 0.71 | 10.7 |
| 10,000 | 6.2 | 5.9 to 6.6 | 7.5 | 27.2 | 28.5 (38) | 0.70 | 11.6 |
| 11,000 | 6.1 | 5.9 to 6.5 | 7.5 | 26.0 | 29.9 (40) | 0.70 | 12.4 |
| 11,500 | 6.1 | 5.9 to 6.5 | 7.5 | 25.3 | 30.5 (41) | 0.70 | 12.8 |

**Raised inlet, ratio 1.176**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 7.6 | 7.3 to 8.2 | 9.4 | 41.9 | 8.8 (12) | 1.29 | 5.8 |
| 3,000 | 8.0 | 7.6 to 8.6 | 9.8 | 45.1 | 14.2 (19) | 1.18 | 7.1 |
| 4,000 | 8.2 | 7.8 to 8.8 | 10.1 | 46.6 | 19.5 (26) | 1.13 | 8.2 |
| 5,000 | 8.3 | 7.9 to 8.9 | 10.2 | 47.1 | 24.7 (33) | 1.10 | 9.3 |
| 6,000 | 8.4 | 8.0 to 9.0 | 10.3 | 47.0 | 29.5 (40) | 1.08 | 10.4 |
| 7,000 | 8.4 | 8.0 to 9.0 | 10.3 | 46.4 | 34.0 (46) | 1.06 | 11.4 |
| 7,600 | 8.4 | 8.0 to 9.0 | 10.3 | 45.9 | 36.5 (49) | 1.05 | 12.1 |
| 8,000 | 8.4 | 8.0 to 9.0 | 10.3 | 45.4 | 38.0 (51) | 1.04 | 12.5 |
| 9,000 | 8.3 | 7.9 to 8.9 | 10.2 | 43.7 | 41.2 (55) | 1.01 | 13.4 |
| 10,000 | 8.2 | 7.8 to 8.7 | 10.0 | 41.5 | 43.4 (58) | 0.98 | 14.3 |
| 11,000 | 8.0 | 7.6 to 8.5 | 9.8 | 38.9 | 44.8 (60) | 0.94 | 15.1 |
| 11,500 | 7.9 | 7.5 to 8.4 | 9.7 | 37.4 | 45.1 (60) | 0.93 | 15.5 |


Worst energy error over all cases: 0.00% of fuel energy; worst drift between cycles: 0.001%.
