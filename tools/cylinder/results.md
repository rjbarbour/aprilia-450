# Cylinder model results

Written by `cylinder.py`. Do not edit by hand. Every figure below is calculated from assumed inputs (`inputs.json`), except where marked. Nothing has been built or tested.

## Numerical checks

| Check | Result | |
|---|---|---|
| Closed adiabatic compression, end temperature | 1484.10 K against 1484.11 K by separate integration | pass |
| Constant-volume burn from 700 K and 2 MPa | 2932 K, 9.17 MPa against 2932 K, 9.17 MPa | pass |
| Halving the step at 9,000 rpm | peak pressure 6.028 and 6.025 MPa, work 237.92 and 237.74 J | pass |
| Energy account, 9,000 rpm | closes to 0.00% of the fuel energy (tolerance 0.5%) | pass |

## How to read the pressures

Two sets at full throttle. **Untuned** has atmospheric pressure at the throttle. **Raised inlet** lifts that pressure until the original makes its claimed power at 11,000 rpm, as a stand-in for the pipe tuning the model lacks. The raised set is applied at every speed, which overstates the pressure away from the tuned speed, so it is an upper estimate for loads. The custom engine uses the RXV's ratio.

Each peak is for the average cycle with the middle burn, then the range from slow to fast burn, then the fast burn timed 5° too early. Single cycles vary: multiply by 1.2 (assumed) for the strongest.

## Custom engine as drawn

**Untuned**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 5.8 | 5.6 to 6.3 | 7.1 | 31.6 | 6.6 (9) | 0.78 | 4.7 |
| 3,000 | 5.9 | 5.6 to 6.3 | 7.2 | 32.4 | 10.2 (14) | 0.77 | 5.8 |
| 4,000 | 6.0 | 5.7 to 6.4 | 7.3 | 32.9 | 13.8 (18) | 0.77 | 6.8 |
| 5,000 | 6.0 | 5.7 to 6.4 | 7.3 | 32.9 | 17.2 (23) | 0.77 | 7.8 |
| 6,000 | 6.0 | 5.8 to 6.5 | 7.3 | 32.5 | 20.4 (27) | 0.77 | 8.8 |
| 7,000 | 6.0 | 5.8 to 6.5 | 7.4 | 31.8 | 23.3 (31) | 0.77 | 9.7 |
| 7,600 | 6.0 | 5.8 to 6.5 | 7.4 | 31.3 | 24.9 (33) | 0.77 | 10.3 |
| 8,000 | 6.0 | 5.8 to 6.5 | 7.4 | 30.9 | 25.9 (35) | 0.77 | 10.7 |
| 9,000 | 6.0 | 5.8 to 6.4 | 7.3 | 29.9 | 28.2 (38) | 0.76 | 11.6 |

**Raised inlet, ratio 1.144**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 7.5 | 7.2 to 8.1 | 9.2 | 44.2 | 9.3 (12) | 1.22 | 5.9 |
| 3,000 | 7.7 | 7.3 to 8.3 | 9.4 | 46.5 | 14.6 (20) | 1.15 | 7.3 |
| 4,000 | 7.8 | 7.4 to 8.4 | 9.5 | 47.2 | 19.8 (27) | 1.11 | 8.5 |
| 5,000 | 7.8 | 7.5 to 8.4 | 9.5 | 47.1 | 24.7 (33) | 1.09 | 9.6 |
| 6,000 | 7.8 | 7.5 to 8.4 | 9.5 | 46.4 | 29.2 (39) | 1.06 | 10.8 |
| 7,000 | 7.8 | 7.4 to 8.3 | 9.5 | 45.2 | 33.1 (44) | 1.04 | 11.8 |
| 7,600 | 7.7 | 7.4 to 8.3 | 9.4 | 44.1 | 35.1 (47) | 1.02 | 12.4 |
| 8,000 | 7.7 | 7.3 to 8.2 | 9.3 | 43.3 | 36.3 (49) | 1.01 | 12.8 |
| 9,000 | 7.5 | 7.2 to 8.1 | 9.2 | 41.1 | 38.7 (52) | 0.98 | 13.8 |


## Original 45.2, RXV timing

**Untuned**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 6.2 | 5.9 to 6.6 | 7.6 | 30.4 | 6.4 (9) | 0.75 | 4.8 |
| 3,000 | 6.1 | 5.9 to 6.6 | 7.5 | 30.6 | 9.6 (13) | 0.72 | 5.8 |
| 4,000 | 6.2 | 5.9 to 6.6 | 7.6 | 30.9 | 13.0 (17) | 0.72 | 6.8 |
| 5,000 | 6.2 | 6.0 to 6.7 | 7.7 | 30.9 | 16.2 (22) | 0.72 | 7.8 |
| 6,000 | 6.3 | 6.0 to 6.7 | 7.7 | 30.4 | 19.1 (26) | 0.72 | 8.7 |
| 7,000 | 6.3 | 6.0 to 6.7 | 7.7 | 29.8 | 21.8 (29) | 0.71 | 9.7 |
| 7,600 | 6.3 | 6.0 to 6.7 | 7.7 | 29.3 | 23.3 (31) | 0.71 | 10.2 |
| 8,000 | 6.3 | 6.0 to 6.7 | 7.7 | 28.9 | 24.2 (32) | 0.71 | 10.6 |
| 9,000 | 6.3 | 6.0 to 6.7 | 7.7 | 27.9 | 26.3 (35) | 0.71 | 11.5 |
| 10,000 | 6.2 | 6.0 to 6.6 | 7.6 | 26.6 | 27.9 (37) | 0.70 | 12.4 |
| 11,000 | 6.2 | 5.9 to 6.6 | 7.5 | 25.1 | 28.9 (39) | 0.69 | 13.2 |
| 11,500 | 6.1 | 5.9 to 6.5 | 7.5 | 24.3 | 29.2 (39) | 0.69 | 13.6 |

**Raised inlet, ratio 1.144**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 8.3 | 7.9 to 8.9 | 10.1 | 45.1 | 9.4 (13) | 1.40 | 6.2 |
| 3,000 | 8.5 | 8.1 to 9.1 | 10.4 | 47.9 | 15.0 (20) | 1.26 | 7.7 |
| 4,000 | 8.6 | 8.2 to 9.2 | 10.6 | 48.8 | 20.4 (27) | 1.19 | 8.9 |
| 5,000 | 8.6 | 8.3 to 9.3 | 10.6 | 48.8 | 25.6 (34) | 1.15 | 10.1 |
| 6,000 | 8.6 | 8.2 to 9.3 | 10.6 | 48.1 | 30.2 (41) | 1.11 | 11.2 |
| 7,000 | 8.5 | 8.2 to 9.2 | 10.5 | 46.7 | 34.2 (46) | 1.07 | 12.3 |
| 7,600 | 8.5 | 8.1 to 9.1 | 10.4 | 45.5 | 36.2 (49) | 1.04 | 12.9 |
| 8,000 | 8.4 | 8.1 to 9.0 | 10.4 | 44.7 | 37.4 (50) | 1.03 | 13.3 |
| 9,000 | 8.2 | 7.9 to 8.8 | 10.1 | 42.1 | 39.7 (53) | 0.99 | 14.2 |
| 10,000 | 8.0 | 7.7 to 8.6 | 9.8 | 39.1 | 41.0 (55) | 0.95 | 15.0 |
| 11,000 | 7.7 | 7.4 to 8.2 | 9.5 | 35.6 | 41.0 (55) | 0.90 | 15.7 |
| 11,500 | 7.6 | 7.3 to 8.1 | 9.3 | 33.9 | 40.8 (55) | 0.88 | 16.0 |


## Original 45.2, SXV timing

**Untuned**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 5.6 | 5.3 to 6.0 | 6.8 | 25.8 | 5.4 (7) | 0.68 | 4.3 |
| 3,000 | 5.6 | 5.4 to 6.0 | 6.9 | 26.6 | 8.3 (11) | 0.66 | 5.3 |
| 4,000 | 5.7 | 5.5 to 6.1 | 7.0 | 27.3 | 11.4 (15) | 0.67 | 6.3 |
| 5,000 | 5.8 | 5.6 to 6.2 | 7.2 | 27.6 | 14.5 (19) | 0.67 | 7.3 |
| 6,000 | 5.9 | 5.6 to 6.3 | 7.2 | 27.6 | 17.3 (23) | 0.68 | 8.3 |
| 7,000 | 5.9 | 5.7 to 6.3 | 7.3 | 27.3 | 20.0 (27) | 0.68 | 9.2 |
| 7,600 | 5.9 | 5.7 to 6.3 | 7.3 | 27.0 | 21.5 (29) | 0.68 | 9.8 |
| 8,000 | 6.0 | 5.7 to 6.4 | 7.3 | 26.7 | 22.4 (30) | 0.68 | 10.2 |
| 9,000 | 6.0 | 5.7 to 6.4 | 7.3 | 26.0 | 24.5 (33) | 0.68 | 11.1 |
| 10,000 | 6.0 | 5.7 to 6.4 | 7.3 | 25.1 | 26.3 (35) | 0.68 | 12.1 |
| 11,000 | 6.0 | 5.7 to 6.4 | 7.3 | 24.0 | 27.7 (37) | 0.67 | 13.0 |
| 11,500 | 5.9 | 5.7 to 6.3 | 7.3 | 23.4 | 28.2 (38) | 0.67 | 13.4 |

**Raised inlet, ratio 1.200**

| rpm | Peak, MPa | Range | Early | Brake torque, N m | Brake power, kW (hp) | Volumetric efficiency | Heat to walls, kW |
|---|---|---|---|---|---|---|---|
| 2,000 | 7.8 | 7.5 to 8.4 | 9.6 | 40.7 | 8.5 (11) | 1.39 | 5.8 |
| 3,000 | 8.2 | 7.8 to 8.8 | 10.0 | 44.4 | 13.9 (19) | 1.25 | 7.2 |
| 4,000 | 8.4 | 8.0 to 9.0 | 10.3 | 46.1 | 19.3 (26) | 1.19 | 8.5 |
| 5,000 | 8.5 | 8.1 to 9.1 | 10.4 | 46.8 | 24.5 (33) | 1.15 | 9.8 |
| 6,000 | 8.5 | 8.2 to 9.1 | 10.5 | 46.8 | 29.4 (39) | 1.12 | 11.0 |
| 7,000 | 8.5 | 8.2 to 9.2 | 10.5 | 46.3 | 34.0 (46) | 1.09 | 12.2 |
| 7,600 | 8.5 | 8.2 to 9.1 | 10.5 | 45.7 | 36.4 (49) | 1.07 | 12.9 |
| 8,000 | 8.5 | 8.1 to 9.1 | 10.5 | 45.2 | 37.8 (51) | 1.06 | 13.3 |
| 9,000 | 8.4 | 8.1 to 9.0 | 10.3 | 43.5 | 41.0 (55) | 1.03 | 14.4 |
| 10,000 | 8.3 | 7.9 to 8.9 | 10.2 | 41.3 | 43.3 (58) | 0.99 | 15.4 |
| 11,000 | 8.1 | 7.8 to 8.7 | 10.0 | 38.8 | 44.7 (60) | 0.96 | 16.4 |
| 11,500 | 8.0 | 7.7 to 8.6 | 9.8 | 37.5 | 45.1 (61) | 0.94 | 16.8 |


Worst energy error over all cases: 0.00% of fuel energy; worst drift between cycles: 0.001%.
