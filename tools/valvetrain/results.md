# Draft valve springs and lobe contact stress

Written by `tools/valvetrain/valve_springs.py`; do not edit by hand. Every figure is calculated, from inputs whose evidence status is in `inputs.json`. The valve gear is taken as rigid. Gas force on the exhaust valves is left out except in the section on the roller. Nothing has been built or tested. The model draws these springs.

## Moving mass at one valve

| Part | Inlet, g | Exhaust, g |
|---|---|---|
| Valve | 34.5 | 27.6 |
| Bucket | 31.1 | – |
| Retainer | 5.4 | 5.4 |
| Shim and collets | 2.0 | – |
| Lash adjuster and collets | – | 2.0 |
| Half the rocker, as felt at a valve | – | 34.0 |
| Spring: a third of the working coils and one closed end | 8.5 | 7.3 |
| **Total** | **81** | **76** |

`tools/cam/inputs.json` uses 82 g for the inlet. The whole rocker is 156 g as drawn.

## Springs

Each is the spring with the least force at full lift that keeps 1.3 times the force needed at 9,000 rpm at every point of the lift curve, and meets the other targets.

| | Inlet | Exhaust | Target |
|---|---|---|---|
| Wire, mm | 3.3 | 3.1 |  |
| Mean coil diameter, mm | 18.50 | 18.00 |  |
| Working coils | 3.50 | 3.50 |  |
| Free length, mm | 29.3 | 31.0 |  |
| Rate, N/mm | 53.2 | 45.0 |  |
| Force, valve shut, N | 70 | 135 | at least 55 inlet, 39 exhaust |
| Force at full lift, N | 464 | 427 | least |
| Least force margin at 9,000 rpm | 1.32 | 1.30 | 1.3 |
| Greatest shear stress, MPa | 773 | 830 |  |
| Fatigue factor | 1.21 | 1.20 | 1.2 |
| Spring's own frequency over the camshaft's at 9,000 rpm | 13.2 | 13.1 | 13 |
| Travel left before the coils touch, mm | 2.5 | 4.4 | 1 |

Installed height 28 mm, from the model.

## Contact stress along the lobes

Slow is 1,000 crank rpm. For a follower that slides, as the inlet bucket does, a teaching source gives 600 to 750 MPa as the limit, depending on materials. The exhaust lobe has a roller, whose limit is in the next section.

| Lobe | Greatest, slow, MPa | Where, cam degrees from the nose | At the nose, slow | Greatest at 9,000 rpm | Where | Shortest contact line, mm |
|---|---|---|---|---|---|---|
| Inlet | 447 | 31 | 436 | 293 | 0 | 12.0 |
| Exhaust, 6 mm wide as drawn | 1108 | 1 | 1108 | 1040 | 42 | 6.0 |
| Exhaust, if it were 7 mm wide | 1026 | 1 | 1026 | 963 | 42 | 7.0 |

The bucket's face is round, so a contact line far from its centre is cut short; the last column gives the shortest. The exhaust lobe bears on both valves' springs through one roller, which is why its stress is higher. Cylinder pressure on the opening exhaust valves adds to it, and is included only in the next section.

## The exhaust rocker's roller

The roller is 14 mm in diameter and rolls on a 6 mm wide lobe. The figures below add the cylinder pressure that the exhaust valves open against. They use the highest pressure of the cylinder model's cases at each speed, on the whole valve head, so they are on the high side.

For rolling contact a bearing maker, RBC, gives 2,055 MPa at a surface hardness of HRC 58 as the greatest stress for unlimited life of a track and its roller (documented, `inputs.json`).

| Crank rpm, full throttle | Greatest force on the roller, N | Greatest contact stress, MPa | Where, cam degrees from the nose | Limit over stress | Roller speed, rpm | Bearing life, h |
|---|---|---|---|---|---|---|
| 1,000 | 1249 | 1301 | 90 | 1.58 | 1022 | 2387 |
| 4,000 | 1342 | 1349 | 90 | 1.52 | 4088 | 489 |
| 6,000 | 1367 | 1361 | 90 | 1.51 | 6132 | 259 |
| 9,000 | 1333 | 1344 | 90 | 1.53 | 9198 | 102 |

The lowest speed uses the cylinder model's pressures at its own lowest speed, 2,000 rpm.

**Bearing life over the reference ride: about 720 hours** (`tools/duty/results.md`), against a working life of 500 hours for the engine. One roller in ten is expected to fail by then. The rating used is 2,510 N, that of a catalogue roller of nearly the same size, because no supplier part is chosen. Its static rating is 2,500 N, 1.8 times the greatest force. RBC also keeps the load within half the dynamic rating, so the roller that is chosen has to be rated at 2,800 N or more, which this one is not. The lives assume clean oil and no slip. The roller will slip on the base circle, where the valve clearance takes the load off it; the effect is not calculated.

The roller's pin, 6 mm in diameter, bends to about 170 MPa under the greatest force, taken at the middle of the pin.
