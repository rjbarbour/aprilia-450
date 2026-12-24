# Three loads on the modified engine: results

Written by `loads.py`; do not edit by hand. Every figure is calculated unless marked, from uncalibrated pressures and mostly assumed inputs. Nothing has been built or measured.

## Checks

| Check |  |
|---|---|
| With a rigid shaft, the rotor's torque is its share of the crank torque by inertia | pass |
| The heat lost at the settled oil temperature equals the heat taken in | pass |
| A cooler of the size found holds the oil at the temperature asked for | pass |

## Crank taper

The torque between the alternator rotor and the crank, with the twisting vibration of the shaft included, at full throttle with the raised inlet on the average cycle. The original's crank and rotor have not been measured, so the custom engine's stand in for them. The taper is also assumed. The key is not counted.

| Engine | Limiter, rpm | Peak torque at 2% damping, N m at rpm | Range over the damping and shaft stiffness, N m | What friction can hold, N m | Middle factor | Range of factor |
|---|---|---|---|---|---|---|
| Original | 11,500 | 253 at 9,550 | 186 to 611 | 158 to 237 | 0.78 | 0.26 to 1.28 |
| Modified, no weight | 10,000 | 237 at 9,550 | 163 to 571 | 158 to 237 | 0.83 | 0.28 to 1.46 |
| Modified, 250 g weight | 10,000 | 297 at 8,800 | 222 to 701 | 158 to 237 | 0.67 | 0.23 to 1.07 |

Target factor 1.5 (assumed). The damping runs from 1% to 4% of critical and the shaft from 0.5 to 1.3 times the stand-in's stiffness, both assumed.

Because the damping and the stiffness are the same unknowns for each engine, the differences between the engines are more use than the levels. For the same damping and stiffness, the weight changes the modified engine's torque by +23% to +59%. Against the original, the modified engine carries -24% to -6% without the weight and +15% to +21% with it.

The levels are probably too high. They put the original's own joint past what friction can hold, although the fault Aprilia records there is a nut that was not tight enough (documented, technical note 007-2006). Measuring the taper and the rotor would settle the level.

## Gearbox output bearing

The bearing beside the sprocket in the hardest first-gear pull: all the weight of motorcycle and rider on the rear wheel and the tyre about to slip. The bearing's position in the original case is not known, so it is taken where the custom model draws it.

| Engine and sprockets | Bearing | Chain pull, kN | Load, kN | Load with the shock factor of 1.5, kN | Static rating, kN | Factor with shock | Target | Factor without shock | Rating life over the ride, h |
|---|---|---|---|---|---|---|---|---|---|
| Original, 15/48 | ball, as fitted | 5.5 | 10.4 | 15.6 | 7.8 | 0.50 | 1 | 0.75 | 710 |
| Modified original, 15/44 | ball, as fitted | 6.0 | 11.3 | 17.0 | 7.8 | 0.46 | 1 | 0.69 | 701 |
| Modified original, 15/44 | roller, NUP 205 ECP | 6.0 | 11.3 | 17.0 | 27 | 1.59 | 1.5 | 2.38 | 12,234 |

The targets are a bearing maker's least figures for normal running (documented), set against the load with the shock factor. The same maker asks for 1.5 on a ball bearing and 3 on a roller bearing under impact load. Set against the load without the shock factor, neither bearing reaches its figure.

With the sprocket at the far end of its shaft the load is 11.8 kN, and the roller bearing's factor with shock is 1.52.

The static rating marks the load that starts to dent the bearing's tracks, not the load that breaks it. A bearing past it runs rougher and wears out sooner.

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
