# Valve-to-piston clearance: the method tried on the model

Written by `valve_clearance.py`; do not edit by hand. The method and the criterion are in [`docs/valve-clearance-method.md`](../../docs/valve-clearance-method.md). Every figure is calculated from the model of the original engine in [`model/original`](../../model/original/README.md). **The valve lift and the depth of the valve pockets there are assumed, and the pockets were drawn to leave about 1.5 mm. The gaps below therefore say nothing about a real engine.** The modified engine's pockets and valves are the same as the original's.

## Readings at each crank angle

Crank angles count from top dead centre at the end of the exhaust stroke. Distances are in mm along the valve.

| Crank angle | Inlet: free travel | Inlet: valve lift | Inlet: gap | Exhaust: free travel | Exhaust: valve lift | Exhaust: gap |
| --- | --- | --- | --- | --- | --- | --- |
| -40 | 11.29 | 0.02 | 11.27 | 11.16 | 5.13 | 6.03 |
| -35 | 9.71 | 0.13 | 9.59 | 9.60 | 4.84 | 4.76 |
| -30 | 8.31 | 0.31 | 7.99 | 8.22 | 4.53 | 3.69 |
| -25 | 7.09 | 0.56 | 6.52 | 7.02 | 4.21 | 2.81 |
| -20 | 6.07 | 0.87 | 5.20 | 6.01 | 3.86 | 2.15 |
| -15 | 5.26 | 1.21 | 4.05 | 5.22 | 3.50 | 1.71 |
| -10 | 4.68 | 1.58 | 3.10 | 4.64 | 3.13 | 1.51 |
| -5 | 4.33 | 1.97 | 2.36 | 4.30 | 2.76 | 1.54 |
| 0 | 4.21 | 2.37 | 1.84 | 4.18 | 2.37 | 1.81 |
| +5 | 4.33 | 2.77 | 1.55 | 4.30 | 2.00 | 2.30 |
| +10 | 4.68 | 3.17 | 1.51 | 4.64 | 1.62 | 3.02 |
| +15 | 5.26 | 3.57 | 1.69 | 5.22 | 1.27 | 3.95 |
| +20 | 6.07 | 3.95 | 2.12 | 6.01 | 0.94 | 5.08 |
| +25 | 7.09 | 4.32 | 2.77 | 7.02 | 0.64 | 6.38 |
| +30 | 8.31 | 4.67 | 3.64 | 8.22 | 0.38 | 7.84 |
| +35 | 9.71 | 5.00 | 4.71 | 9.60 | 0.18 | 9.43 |
| +40 | 11.29 | 5.31 | 5.98 | 11.16 | 0.05 | 11.11 |

## Least gap against the criterion

| Valve | Least gap, mm | At crank angle | Gap at the usual checking angle, mm | Target, mm | Floor, mm | Result for the drawn pocket |
| --- | --- | --- | --- | --- | --- | --- |
| Inlet | 1.50 | +8.5 | 1.51 at +10 | 1.5 | 1.3 | meets the target |
| Exhaust | 1.49 | -8 | 1.51 at -10 | 2 | 1.8 | below the floor |

As a check on the arithmetic, the 3D model's own measurement gives 1.48 mm as the least gap of any valve, at 10° steps ([`model/original/README.md`](../../model/original/README.md)). It measures the shortest distance in any direction, while this sum follows the valve's own line.

## Effect of camshaft timing

Least gap, mm, with the camshaft turned. A worn chain makes the camshaft later.

| Valve | 4° earlier | 2° earlier | 2° later | 4° later |
| --- | --- | --- | --- | --- |
| Inlet | 1.18 | 1.34 | 1.66 | 1.82 |
| Exhaust | 1.80 | 1.65 | 1.34 | 1.19 |

One tooth on the 22-tooth camshaft sprocket is 32.7 crank degrees. In the model that leaves:

- camshaft one tooth late: inlet, 3.91 mm left; exhaust, the valve meets the piston, by 0.71 mm
- camshaft one tooth early: inlet, the valve meets the piston, by 0.85 mm; exhaust, 3.80 mm left

## What closes the gap when the engine runs

| Cause | Inlet, mm | Exhaust, mm |
| --- | --- | --- |
| Camshaft timing off by 2 crank degrees | 0.16 | 0.15 |
| Play in the main, rod and piston pin bearings | 0.15 | 0.15 |
| Stretch of the rod at 10% overspeed | 0.05 | 0.05 |
| Difference in expansion between the case, barrel, rod, piston and valve | 0.10 | 0.10 |
| Error of the measurement | 0.10 | 0.10 |
| **Sum, if all act together** | 0.56 | 0.55 |
| Target | 1.50 | 2.00 |
| **Left for a valve that does not follow its cam** | 0.94 | 1.45 |

The effect of a valve that leaves its cam at high speed is not calculated, because the original's springs have not been measured.

## What a deeper pocket costs

To meet the target, the drawn pockets would have to be 0.51 mm deeper for the exhaust valves. That adds up to 0.63 cm³ to each combustion chamber, which would take 12:1 down to 11.67:1 unless the crown is made higher elsewhere. The figure takes each pocket as a full circle, so it is an upper limit.
