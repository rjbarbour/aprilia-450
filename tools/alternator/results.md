# Alternator of the custom engine: results

Written by `alternator.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json` and from the sizes in `model/source`. Nothing has been built or tested.

## Output

18 coils of 11 turns of 1.12 mm wire on a core 14 mm long, 12 magnets, three phases in star, charging a battery at 14 V. The low case has the weakest magnets that the maker allows, the hottest magnets and copper, a rotor steel that is harder to magnetise, and more voltage lost in the regulator.

| Crank speed, rpm | Output, W | Charge, A | Phase current in the middle case, A rms | Heat in the copper in the middle case, W |
|---|---|---|---|---|
| 1,300 | 22 (2 to 84) | 1.6 (0.1 to 6.0) | 1.7 | 1 |
| 1,900 | 360 (247 to 516) | 25.7 (17.7 to 36.8) | 20.1 | 110 |
| 2,500 | 707 (553 to 898) | 50.5 (39.5 to 64.1) | 37.7 | 386 |
| 3,500 | 1,015 (853 to 1,217) | 72.5 (60.9 to 86.9) | 53.4 | 774 |
| 5,000 | 1,203 (1,029 to 1,415) | 85.9 (73.5 to 101.1) | 63.3 | 1087 |
| 7,000 | 1,300 (1,123 to 1,518) | 92.8 (80.2 to 108.4) | 68.7 | 1278 |
| 9,000 | 1,342 (1,163 to 1,559) | 95.9 (83.1 to 111.4) | 71.1 | 1370 |

| Load against output | Load, W | Output, W |
|---|---|---|
| At 9,000 rpm | 259 (178 to 360) | 1,342 (1,163 to 1,559) |
| At idle, 1,900 rpm | 195 (134 to 267) | 360 (247 to 516) |

These are the greatest outputs, with the regulator passing everything. It is to pass only what the loads take: the copper could not lose the heat of the greatest output at speed. The output at idle sets the size of the core and the number of turns.

Flux linkage of a phase 10.7, 11.2, 11.7 mWb at its peak, inductance 115, 105, 95 µH and resistance 97, 90, 83 milliohm in the low, middle and high case. The greatest flux density in a tooth is 1.72 T.

## Heat

| At the rev limit, middle case | W |
|---|---|
| Copper, when the regulator passes only the middle load | 86 |
| Copper, when it passes only the highest load | 167 |
| Copper, with a regulator that shorts the winding | 1535 |
| Core | 74 |

The regulator has to be of the series kind, which opens the circuit. One that shorts the winding would keep 75 A in each phase at any speed, and the copper would then give off 18 times as much heat.

With the middle load the winding would run about 32 to 97 K above the oil, for a heat transfer of 300 to 100 W/m² K to oil spray (assumed) over 166 cm². The heat that leaves through the cover's pads is left out.

Core 435 g without its screw holes, copper 91 g.

## Magnets

At 9,000 rpm the magnets press outwards on the rotor's shell with 0.97 MPa, so the shell carries them. The glue has three other loads:

| Load on the glue | MPa |
|---|---|
| Pull towards the core with the engine stopped | 0.22 |
| Shaking of the crank, 138,000 rad/s² when the rotor's joint passes 304 N m | 0.15 |
| Drag of the magnets at the greatest output | 0.016 |
| All together | 0.28 |

The glue carries 8 MPa in shear at 180 °C on mild steel, 29 times as much. That figure is for a fresh joint, not one that has aged in hot oil.

| Magnet temperature | Least flux density in a magnet with the winding shorted, T | Field against it, kA/m | Field that it bears, kA/m |
|---|---|---|---|
| 150 °C | 0.40 | 491 | 929 |
| 180 °C | 0.36 | 481 | 592 |

The last column is the least intrinsic coercivity of the grade at that temperature.

## Crank position sensor

The sensor's voltage follows the rate at which the flux in its pin changes. The table gives the greatest rate as a tooth arrives. The field is solved in one plane, so the figures serve to compare one arrangement with another.

| Arrangement | Greatest rate, mT for each degree | Against the sensor alone |
|---|---|---|
| Sensor's own magnet only | 12.6 | 100% |
| With the rotor's magnets as drawn: teeth and magnet gaps 0 degrees apart | 12.0 and 13.1, at teeth in turn | 96% and 104% |
| With the rotor's magnets as drawn before #286: 10 degrees apart | 10.2 and 14.2, at teeth in turn | 81% and 113% |
| With the rotor's magnets and no teeth at all, which overstates the gap of the missing tooth | 3.7 | 30% |

The voltage grows with speed. At 195 rpm, the slowest that the starter is calculated to turn a warm engine, the peak at the weaker teeth would be 0.11 to 0.22 V. A cold engine is calculated to stop for a moment at the first compressions, and the sensor gives no voltage while the crank stands still. If the motor gives all of its 480 W, a cold engine keeps turning at 70 rpm or more, and the peak would be 0.04 to 0.08 V. The speeds are from `model/checks/results-209/cranking.txt`. That assumes 1,789 to 3,578 turns in its coil, estimated from its inductance. The magnets' share of the signal does not change with speed.
