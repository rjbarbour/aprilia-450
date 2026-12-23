# Draft valve springs and lobe contact stress

Written by `tools/valvetrain/valve_springs.py`; do not edit by hand. Every figure is calculated, from inputs whose evidence status is in `inputs.json`. The valve gear is taken as rigid and gas force on the exhaust valve is left out. Nothing has been built or tested, and the model still draws its earlier placeholder spring.

## Moving mass at one valve

| Part | Inlet, g | Exhaust, g |
|---|---|---|
| Valve | 34.5 | 27.6 |
| Bucket | 31.1 | – |
| Retainer | 6.0 | 6.0 |
| Shim and collets | 2.0 | – |
| Lash adjuster and collets | – | 2.0 |
| Half the rocker, as felt at a valve | – | 30.1 |
| A third of the spring | 5.0 | 3.6 |
| **Total** | **79** | **69** |

`tools/cam/inputs.json` assumes 55 g for the inlet. The whole rocker is 145 g as drawn.

## Springs

Each is the spring with the least force at full lift that keeps 1.3 times the force needed at 9,000 rpm at every point of the lift curve, and meets the other targets.

| | Inlet, present lobe | Inlet, proposed lobe | Exhaust | Target |
|---|---|---|---|---|
| Wire, mm | 3.4 | 3.2 | 3.0 |  |
| Mean coil diameter, mm | 18.00 | 17.50 | 17.50 |  |
| Working coils | 3.75 | 3.75 | 3.50 |  |
| Free length, mm | 30.6 | 29.2 | 30.7 |  |
| Rate, N/mm | 60.7 | 51.8 | 42.9 |  |
| Force, valve shut, N | 155 | 60 | 115 | at least 55 inlet, 39 exhaust |
| Force at full lift, N | 604 | 444 | 394 | least |
| Least force margin at 9,000 rpm | 1.31 | 1.31 | 1.32 | 1.3 |
| Greatest shear stress, MPa | 910 | 773 | 820 |  |
| Fatigue factor | 1.07 | 1.20 | 1.20 | 1.2 |
| Spring's own frequency over the camshaft's at 9,000 rpm | 13.4 | 13.3 | 13.4 | 13 |
| Travel left before the coils touch, mm | 1.1 | 2.2 | 5.0 | 1 |

**For the inlet's present lobe, no spring in the search meets every target.** The one shown comes nearest on fatigue and meets the rest.

Installed height 28 mm, from the model.

## Contact stress along the lobes

Slow is 1,000 crank rpm. Each inlet lobe is taken with its own spring, then with the same spring for both. A teaching source gives 600 to 750 MPa as the limit for a cam and follower, depending on materials.

| Lobe | Spring | Greatest, slow, MPa | Where, cam degrees from the nose | At the nose, slow | Greatest at 9,000 rpm | Where | Shortest contact line, mm |
|---|---|---|---|---|---|---|---|
| Inlet, present | for the present lobe | 541 | 48 | 478 | 375 | 0 | 10.0 |
| Inlet, proposed | for the proposed lobe | 436 | 31 | 426 | 287 | 0 | 12.0 |
| Inlet, present | for the proposed lobe | 426 | 48 | 409 | 283 | 0 | 10.0 |
| Exhaust, 6 mm wide as drawn | exhaust | 1082 | 4 | 1081 | 1047 | 42 | 6.0 |
| Exhaust, if it were 10 mm wide | exhaust | 838 | 4 | 838 | 811 | 42 | 10.0 |

The bucket's face is round, so a contact line far from its centre is cut short; the last column gives the shortest. The exhaust lobe bears on both valves' springs through one pad, which is why its stress is higher. Cylinder pressure on the opening exhaust valve adds to it and is not included.
