# Draft valve springs and lobe contact stress

Written by `tools/valvetrain/valve_springs.py`; do not edit by hand. Every figure is calculated, from inputs whose evidence status is in `inputs.json`. The valve gear is taken as rigid and gas force on the exhaust valve is left out. Nothing has been built or tested. The model draws these springs.

## Moving mass at one valve

| Part | Inlet, g | Exhaust, g |
|---|---|---|
| Valve | 34.1 | 27.3 |
| Bucket | 31.1 | – |
| Retainer | 4.7 | 4.7 |
| Shim and collets | 2.0 | – |
| Lash adjuster and collets | – | 2.0 |
| Half the rocker, as felt at a valve | – | 30.1 |
| Spring: a third of the working coils and one closed end | 8.5 | 6.7 |
| **Total** | **80** | **71** |

`tools/cam/inputs.json` uses 82 g for the inlet. The whole rocker is 145 g as drawn.

## Springs

Each is the spring with the least force at full lift that keeps 1.3 times the force needed at 9,000 rpm at every point of the lift curve, and meets the other targets.

| | Inlet | Exhaust | Target |
|---|---|---|---|
| Wire, mm | 3.3 | 3.0 |  |
| Mean coil diameter, mm | 18.50 | 17.00 |  |
| Working coils | 3.50 | 3.75 |  |
| Free length, mm | 29.2 | 30.6 |  |
| Rate, N/mm | 53.2 | 43.7 |  |
| Force, valve shut, N | 65 | 115 | at least 55 inlet, 39 exhaust |
| Force at full lift, N | 459 | 399 | least |
| Least force margin at 9,000 rpm | 1.31 | 1.30 | 1.3 |
| Greatest shear stress, MPa | 765 | 812 |  |
| Fatigue factor | 1.22 | 1.21 | 1.2 |
| Spring's own frequency over the camshaft's at 9,000 rpm | 13.2 | 13.2 | 13 |
| Travel left before the coils touch, mm | 2.5 | 4.2 | 1 |

Installed height 28 mm, from the model.

## Contact stress along the lobes

Slow is 1,000 crank rpm. A teaching source gives 600 to 750 MPa as the limit for a cam and follower, depending on materials.

| Lobe | Greatest, slow, MPa | Where, cam degrees from the nose | At the nose, slow | Greatest at 9,000 rpm | Where | Shortest contact line, mm |
|---|---|---|---|---|---|---|
| Inlet | 443 | 31 | 433 | 292 | 0 | 12.0 |
| Exhaust, 6 mm wide as drawn | 1089 | 3 | 1088 | 1054 | 42 | 6.0 |
| Exhaust, if it were 10 mm wide | 844 | 3 | 843 | 817 | 42 | 10.0 |

The bucket's face is round, so a contact line far from its centre is cut short; the last column gives the shortest. The exhaust lobe bears on both valves' springs through one pad, which is why its stress is higher. Cylinder pressure on the opening exhaust valve adds to it and is not included.
