# Four loads on the modified engine: results

Written by `loads.py`; do not edit by hand. Every figure is calculated unless marked, from uncalibrated pressures and mostly assumed inputs. Nothing has been built or measured.

## Checks

| Check |  |
|---|---|
| With a rigid shaft, the rotor's torque is its share of the crank torque by inertia | pass |
| The weight drawn on the flywheel's rim adds the moment of inertia of a plain ring of that mass | pass |
| The heat lost at the settled oil temperature equals the heat taken in | pass |
| A cooler of the size found holds the oil at the temperature asked for | pass |

## Crank taper

The torque between the alternator rotor and the crank, with the twisting vibration of the shaft included, at full throttle with the raised inlet on the average cycle. The flywheel, the starter clutch, the shaft and the taper are those drawn in the model of the original engine ([`model/original`](../../model/original/README.md)), mostly scaled from a drawing or assumed. The flywheel's moment of inertia is 2,383 kg mm² and the clutch ring's 592. The weight is drawn on the rim. The rest of the crank is the custom engine's, which stands in. The key is not counted.

| Engine | Limiter, rpm | Peak torque at 2% damping, N m at rpm | Range over the damping and shaft stiffness, N m | What friction can hold, N m | Middle factor | Range of factor |
|---|---|---|---|---|---|---|
| Original | 11,500 | 400 at 11,450 | 236 to 698 | 215 to 315 | 0.66 | 0.31 to 1.33 |
| Modified, no weight | 10,000 | 299 at 8,800 | 223 to 652 | 215 to 315 | 0.89 | 0.33 to 1.42 |
| Modified, 250 g weight | 10,000 | 350 at 8,300 | 262 to 756 | 215 to 315 | 0.76 | 0.28 to 1.20 |

Target factor 1.5 (assumed). The damping runs from 1% to 4% of critical and the shaft from 0.7 to 1.3 times the stiffness of the shaft as drawn, both assumed.

Because the damping and the stiffness are the same unknowns for each engine, the differences between the engines are more use than the levels. For the same damping and stiffness, the weight changes the modified engine's torque by +16% to +18%. Against the original, the modified engine carries -34% to -6% without the weight and -23% to +11% with it.

The shape of the starter clutch ring is assumed. Without the ring, the middle factors in the table would be 0.99, 1.05, 0.85, from top to bottom.

The levels are probably too high. They put the original's own joint short of its target, although the fault Aprilia records there is a nut that was not tight enough (documented, technical note 007-2006). Measuring the taper and the rotor would settle the level.

## Gearbox bearings

The two bearings of 25 x 52 x 15 mm in the hardest first-gear pull: all the weight of motorcycle and rider on the rear wheel and the tyre about to slip. The positions of the gears, bearings and sprocket are those drawn in the model of the original engine. First gear is at the clutch end there, as the service manual shows it (documented, reference data section 4, item 17). The exact positions of the gears and bearings are assumed.

| Bearing | Engine and sprockets | Kind | Chain pull, kN | Load, kN | Load with the shock factor of 1.5, kN | Static rating, kN | Factor with shock | Target | Factor without shock | Rating life over the ride, h |
|---|---|---|---|---|---|---|---|---|---|---|
| Output shaft, sprocket side | Original, 15/48 | ball, as fitted | 5.5 | 8.4 | 12.6 | 7.8 | 0.62 | 1 | 0.93 | 406 |
| Output shaft, sprocket side | Modified original, 15/44 | ball, as fitted | 6.0 | 9.2 | 13.8 | 7.8 | 0.57 | 1 | 0.85 | 408 |
| Output shaft, sprocket side | Modified original, 15/44 | roller, NUP 205 ECP | 6.0 | 9.2 | 13.8 | 27 | 1.96 | 1.5 | 2.94 | 6,488 |
| Input shaft, clutch side | Original, 15/48 | ball, as fitted | 5.5 | 5.7 | 8.5 | 7.8 | 0.91 | 1 | 1.37 | 1,929 |
| Input shaft, clutch side | Modified original, 15/44 | ball, as fitted | 6.0 | 6.2 | 9.3 | 7.8 | 0.84 | 1 | 1.26 | 1,775 |
| Input shaft, clutch side | Modified original, 15/44 | roller, NUP 205 ECP | 6.0 | 6.2 | 9.3 | 27 | 2.90 | 1.5 | 4.35 | 38,788 |

The targets are a bearing maker's least figures for normal running (documented), set against the load with the shock factor. The same maker asks for 1.5 on a ball bearing and 3 on a roller bearing under impact load. Those compare with the factor without shock.

**The output bearing's position is uncertain.** The table takes the bearing beside the sprocket at 52.5 mm from the centre plane, where the model of the case has its seat. The spacer's length puts it at 69.4 mm instead, if the spacer touches both the bearing and the sprocket (assumed). The load on 15/44 would then be 7.9 kN, and the factor with shock 0.66 for the ball bearing and 2.28 for the roller bearing.

With the sprocket at the far end of its shaft the load beside it is 9.8 kN, and the roller bearing's factor with shock is 1.83.

The static rating marks the load that starts to dent the bearing's tracks, not the load that breaks it. A bearing past it runs rougher and wears out sooner.

Rating life of the ball bearings in the modified engine over the ride:

| Bearing | Life, h |
|---|---|
| Output shaft, sprocket side | 408 |
| Output shaft, right | 14,626 |
| Input shaft, left | 1,766 |
| Input shaft, clutch side | 1,775 |
| The four as a set | 299 |
| The set, with roller bearings beside the sprocket and at the clutch | 1,336 |

`tools/duty` gives other lives for the modified engine, because it uses the positions drawn in the custom engine, where first gear is at the sprocket end.

## Oil temperature

The temperature at which the oil settles, with air at 35 °C, coolant at 100 °C and no oil cooler. The oil loses heat to the air through the cases and tank, and to metal cooled by the coolant. The factor is the rise above the air that a limit of 130 °C allows, over the calculated rise, so 1 is just at the limit and is the target (assumed). The limit is documented for another engine; Aprilia's was not found.

| Engine | State | Heat into the oil, kW | Oil settles at, °C (range) | Factor | Range of factor |
|---|---|---|---|---|---|
| Original | Dual carriageway, 70 mph | 4.8 | 177 (125 to 376) | 0.67 | 0.28 to 1.05 |
| Original | Lane, firm and level | 1.1 | 121 (105 to 191) | 1.10 | 0.61 to 1.35 |
| Original | Lane, soft climb | 1.1 | 125 (108 to 202) | 1.05 | 0.57 to 1.31 |
| Modified original | Dual carriageway, 70 mph | 4.3 | 162 (118 to 331) | 0.75 | 0.32 to 1.15 |
| Modified original | Lane, firm and level | 1.0 | 117 (103 to 178) | 1.16 | 0.67 to 1.39 |
| Modified original | Lane, soft climb | 1.0 | 122 (106 to 190) | 1.09 | 0.61 to 1.34 |

**More oil hardly changes the temperature.** In the modified engine at 70 mph, going from 1.25 to 2.1 litres lowers the settled temperature from 167 to 162 °C, and only because a larger tank has more surface (assumed). The oil goes from 90 to 130 °C in 3 minutes with 1.25 litres and 3 with 2.1.

| Modified engine at a steady 70 mph with an oil cooler | Middle (range) |
|---|---|
| Cooler that holds the oil at 120 °C, W/K | 25 (0 to 49) |
| Cooler that holds the oil at 130 °C, W/K | 17 (0 to 42) |
| Oil temperature with a cooler of 45 W/K, °C | 102 (90 to 125) |
| Factor with that cooler | 1.43 (1.06 to 1.73) |

**The sum has not been checked against an engine.** It puts the original above the limit as well. For the original to settle at 130 °C with the middle heat, its oil would have to pass 105 W/K to the coolant, against 30 assumed. So either the original runs hot at a steady 70 mph, or its oil takes in less heat or loses more than is assumed here. A reading of its oil temperature would show which.
