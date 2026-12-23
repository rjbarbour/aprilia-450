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
| Spring: a third of the working coils and one closed end | 9.1 | 7.2 |
| **Total** | **83** | **73** |

`tools/cam/inputs.json` assumes 55 g for the inlet. The whole rocker is 145 g as drawn.

## Springs

Each is the spring with the least force at full lift that keeps 1.3 times the force needed at 9,000 rpm at every point of the lift curve, and meets the other targets.

| | Inlet, present lobe | Inlet, proposed lobe | Exhaust | Target |
|---|---|---|---|---|
| Wire, mm | 3.4 | 3.3 | 3.1 |  |
| Mean coil diameter, mm | 18.00 | 18.50 | 18.50 |  |
| Working coils | 3.75 | 3.50 | 3.25 |  |
| Free length, mm | 30.8 | 29.3 | 30.7 |  |
| Rate, N/mm | 60.7 | 53.2 | 44.6 |  |
| Force, valve shut, N | 170 | 70 | 120 | at least 55 inlet, 39 exhaust |
| Force at full lift, N | 619 | 464 | 410 | least |
| Least force margin at 9,000 rpm | 1.31 | 1.31 | 1.30 | 1.3 |
| Greatest shear stress, MPa | 932 | 773 | 813 |  |
| Fatigue factor | 1.05 | 1.21 | 1.21 | 1.2 |
| Spring's own frequency over the camshaft's at 9,000 rpm | 13.4 | 13.2 | 13.3 | 13 |
| Travel left before the coils touch, mm | 1.1 | 2.5 | 5.2 | 1 |

**For the inlet's present lobe, no spring in the search meets every target.** The one shown comes nearest on fatigue and meets the rest.

Installed height 28 mm, from the model.

## Contact stress along the lobes

Slow is 1,000 crank rpm. Each inlet lobe is taken with its own spring, then with the same spring for both. A teaching source gives 600 to 750 MPa as the limit for a cam and follower, depending on materials.

| Lobe | Spring | Greatest, slow, MPa | Where, cam degrees from the nose | At the nose, slow | Greatest at 9,000 rpm | Where | Shortest contact line, mm |
|---|---|---|---|---|---|---|---|
| Inlet, present | for the present lobe | 554 | 48 | 484 | 376 | 0 | 10.0 |
| Inlet, proposed | for the proposed lobe | 447 | 31 | 436 | 292 | 0 | 12.0 |
| Inlet, present | for the proposed lobe | 440 | 48 | 418 | 288 | 0 | 10.0 |
| Exhaust, 6 mm wide as drawn | exhaust | 1104 | 4 | 1103 | 1071 | 42 | 6.0 |
| Exhaust, if it were 10 mm wide | exhaust | 855 | 4 | 854 | 829 | 42 | 10.0 |

The bucket's face is round, so a contact line far from its centre is cut short; the last column gives the shortest. The exhaust lobe bears on both valves' springs through one pad, which is why its stress is higher. Cylinder pressure on the opening exhaust valve adds to it and is not included.
