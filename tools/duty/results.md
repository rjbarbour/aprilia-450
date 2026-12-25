# Reference ride: results

Written by `duty.py`; do not edit by hand. Every figure is calculated from `inputs.json`, where most entries are assumed, and from the uncalibrated cylinder model. Nothing has been built or tested.

## Checks

| Check | Result |  |
|---|---|---|
| Shares of running time add up to one | 1.000 | pass |
| Power at 70 mph, against the figure of about 14 kW on issue #8 | 13.7 kW | pass |
| Engine speed at 70 mph, 15/48, against 7,629 rpm in tools/modified | 7,629 rpm | pass |
| Set life of two equal bearings, against 2^(-0.9) of one | 536 h | pass |
| Chain pull times chain speed equals the crank power, every gear | agrees | pass |

## The ride

Average speed 42 km/h.

| State | Share of time | Speed, km/h | Gear | Crank power needed, kW |
|---|---|---|---|---|
| Dual carriageway, 70 mph | 22% | 113 | 5 | 13.7 |
| Overtaking, full throttle | 3% | 100 | 4 | all it has |
| Lane, firm and level | 40% | 25 | 2 | 0.9 |
| Lane, soft climb | 25% | 17 | 1 | 1.9 |
| Standing at idle | 10% | 0 | none | 0.0 |

## Original, final drive 15/48, 13:1

| State | rpm | Share of limiter | Power, kW | Throttle area open | Peak pressure, MPa | Fuel, kW | To coolant, kW | To oil, kW |
|---|---|---|---|---|---|---|---|---|
| Dual carriageway, 70 mph | 7,629 | 66% | 13.7 | 15.9% | 4.3 | 47.1 | 10.1 | 4.8 |
| Overtaking, full throttle | 8,166 | 71% | 37.9 | 100.0% | 8.4 | 117.3 | 18.2 | 6.7 |
| Lane, firm and level | 3,108 | 27% | 0.9 | 0.6% | 1.7 | 6.2 | 2.3 | 1.1 |
| Lane, soft climb | 2,839 | 25% | 1.9 | 0.9% | 2.3 | 8.5 | 2.7 | 1.1 |
| Standing at idle | 1,900 | 17% | 0.0 | 0.2% | 1.3 | 2.1 | 1.1 | 0.5 |
| Limiter, full throttle, held | 11,500 | 100% | 40.8 | 100.0% | 7.6 | 141.6 | 23.5 | 10.5 |

## Modified original, final drive 15/44, 12:1

| State | rpm | Share of limiter | Power, kW | Throttle area open | Peak pressure, MPa | Fuel, kW | To coolant, kW | To oil, kW |
|---|---|---|---|---|---|---|---|---|
| Dual carriageway, 70 mph | 6,994 | 70% | 13.7 | 16.4% | 4.3 | 45.8 | 9.6 | 4.3 |
| Overtaking, full throttle | 7,485 | 75% | 35.3 | 100.0% | 7.9 | 110.5 | 16.9 | 6.0 |
| Lane, firm and level | 2,849 | 28% | 0.9 | 0.6% | 1.6 | 5.9 | 2.1 | 1.0 |
| Lane, soft climb | 2,602 | 26% | 1.9 | 0.9% | 2.2 | 8.3 | 2.6 | 1.0 |
| Standing at idle | 1,900 | 19% | 0.0 | 0.2% | 1.2 | 2.1 | 1.1 | 0.5 |
| Limiter, full throttle, held | 10,000 | 100% | 40.1 | 100.0% | 7.5 | 132.9 | 21.1 | 8.6 |

## Custom, final drive 15/44, 11.32:1

| State | rpm | Share of limiter | Power, kW | Throttle area open | Peak pressure, MPa | Fuel, kW | To coolant, kW | To oil, kW |
|---|---|---|---|---|---|---|---|---|
| Dual carriageway, 70 mph | 6,994 | 78% | 13.7 | 14.7% | 4.0 | 46.5 | 9.5 | 4.3 |
| Overtaking, full throttle | 7,485 | 83% | 34.5 | 100.0% | 7.5 | 108.0 | 16.5 | 5.8 |
| Lane, firm and level | 2,849 | 32% | 0.9 | 0.6% | 1.5 | 6.0 | 2.1 | 1.0 |
| Lane, soft climb | 2,602 | 29% | 1.9 | 0.9% | 2.0 | 8.4 | 2.5 | 1.0 |
| Standing at idle | 1,900 | 21% | 0.0 | 0.2% | 1.1 | 2.1 | 1.1 | 0.5 |
| Limiter, full throttle, held | 9,000 | 100% | 38.3 | 100.0% | 7.3 | 124.2 | 19.2 | 7.4 |

## Custom, standard gearing, final drive 15/48, 11.32:1

| State | rpm | Share of limiter | Power, kW | Throttle area open | Peak pressure, MPa | Fuel, kW | To coolant, kW | To oil, kW |
|---|---|---|---|---|---|---|---|---|
| Dual carriageway, 70 mph | 7,629 | 85% | 13.7 | 14.8% | 3.9 | 48.5 | 10.1 | 4.7 |
| Overtaking, full throttle | 8,166 | 91% | 36.4 | 100.0% | 7.4 | 115.5 | 17.7 | 6.5 |
| Lane, firm and level | 3,108 | 35% | 0.9 | 0.6% | 1.5 | 6.4 | 2.3 | 1.1 |
| Lane, soft climb | 2,839 | 32% | 1.9 | 0.9% | 2.0 | 8.7 | 2.6 | 1.1 |
| Standing at idle | 1,900 | 21% | 0.0 | 0.2% | 1.1 | 2.1 | 1.1 | 0.5 |
| Limiter, full throttle, held | 9,000 | 100% | 38.3 | 100.0% | 7.3 | 124.2 | 19.2 | 7.4 |

## What the ride asks of each engine

Averages are over the whole ride. A stress cycle is one firing of one cylinder, which is two turns of the crank.

| Engine | Final drive | Average rpm | Million turns in 25 h | Hours to 10 million stress cycles | Hours to 500 million | Mean heat to oil, kW | Mean heat to coolant, kW | Fuel at 70 mph, l/100 km | Efficiency at 70 mph |
|---|---|---|---|---|---|---|---|---|---|
| Original | 15/48 | 4,066 | 6.1 | 82 | 4,099 | 2.0 | 4.5 | 4.6 | 29% |
| Modified original | 15/44 | 3,743 | 5.6 | 89 | 4,452 | 1.8 | 4.2 | 4.4 | 30% |
| Custom | 15/44 | 3,743 | 5.6 | 89 | 4,452 | 1.8 | 4.2 | 4.5 | 29% |
| Custom, standard gearing | 15/48 | 4,066 | 6.1 | 82 | 4,099 | 2.0 | 4.4 | 4.7 | 28% |

## Reserve at 70 mph

Full throttle in fifth: the low figure has no pipe tuning, the high one matches the original's claimed power.

| Engine | Final drive | Needed, kW | Available, kW | Acceleration, m/s² |
|---|---|---|---|---|
| Original | 15/48 | 13.7 | 23 to 36 | 1.4 to 3.2 |
| Modified original | 15/44 | 13.7 | 21 to 34 | 1.1 to 2.8 |
| Custom | 15/44 | 13.7 | 23 to 33 | 1.3 to 2.7 |
| Custom, standard gearing | 15/48 | 13.7 | 25 to 35 | 1.6 to 3.0 |

## Cooling

Flow for a rise of 8 K across the engine. The radiators' conductance is the heat they must shed for each kelvin between coolant at 100 °C and air at 35 °C. The last column is how fast the coolant warms if the radiators fall short by 50% of the heat.

| Engine | State | Heat, kW | Flow, l/min | Flow for each 1,000 rpm, l/min | Conductance needed, W/K | Warming, K a minute |
|---|---|---|---|---|---|---|
| Modified original | Dual carriageway, 70 mph | 9.6 | 19 | 2.7 | 148 | 18 |
| Modified original | Overtaking, full throttle | 16.9 | 33 | 4.4 | 260 | 32 |
| Modified original | Lane, firm and level | 2.1 | 4 | 1.5 | 33 | 4 |
| Modified original | Lane, soft climb | 2.6 | 5 | 1.9 | 39 | 5 |
| Modified original | Standing at idle | 1.1 | 2 | 1.1 | 16 | 2 |
| Modified original | Limiter, full throttle, held | 21.1 | 41 | 4.1 | 324 | 40 |
| Custom | Dual carriageway, 70 mph | 9.5 | 19 | 2.7 | 146 | 18 |
| Custom | Overtaking, full throttle | 16.5 | 32 | 4.3 | 254 | 31 |
| Custom | Lane, firm and level | 2.1 | 4 | 1.5 | 33 | 4 |
| Custom | Lane, soft climb | 2.5 | 5 | 1.9 | 39 | 5 |
| Custom | Standing at idle | 1.1 | 2 | 1.1 | 16 | 2 |
| Custom | Limiter, full throttle, held | 19.2 | 38 | 4.2 | 295 | 37 |

## Gearbox bearings, both engines

Basic rating life (90% of bearings reach it) by ISO 281 over the ride, with every load raised by 1.5 for shock. The set life uses the spread of lives of ball bearings for all four, roller bearings included. The modified engine uses the positions along the shafts drawn in `model/original` and the custom engine those drawn in `model/source`. Clean oil is assumed. Dirt, water and preload shorten it and are not included.

| Engine | Bearing | Kind | Rating, kN | Life, h | Most of the damage |
|---|---|---|---|---|---|
| Modified original | Input shaft, left | ball | 9.95 | 2,240 | Overtaking, full throttle, 97% |
| Modified original | Input shaft, clutch side | roller | 32.5 | 34,737 | Overtaking, full throttle, 48% |
| Modified original | Output shaft, sprocket side | roller | 32.5 | 10,603 | Overtaking, full throttle, 88% |
| Modified original | Output shaft, right | ball | 14.3 | 9,394 | Dual carriageway, 70 mph, 70% |
| Custom | Input shaft, left | ball | 9.95 | 2,028 | Overtaking, full throttle, 97% |
| Custom | Input shaft, clutch side | roller | 32.5 | 34,950 | Dual carriageway, 70 mph, 53% |
| Custom | Output shaft, sprocket side | roller | 32.5 | 8,401 | Overtaking, full throttle, 87% |
| Custom | Output shaft, right | ball | 14.3 | 11,203 | Dual carriageway, 70 mph, 72% |

The life of the four as a set is the time at which the chance that at least one has failed reaches 10%:

| Engine | Life of the set, h |
|---|---|
| Modified original | 1,625 |
| Custom | 1,500 |

## Gearbox bearings, hardest pull

First gear on 15/44, with all the weight of bike and rider on the rear wheel and the tyre about to slip. The chain pulls 6.0 kN, which takes 35 N m at the crank. On 15/48 it would pull 5.5 kN at 32 N m. The sprocket is taken to seat against the collar on the output shaft, which puts its middle 102.4 mm from the centre plane. With its outer face level with the end of the shaft, its middle would be at 111.9 mm and the load on the bearing beside it 9.3 kN. The bearing is taken where the custom model draws it, 62.5 mm from the centre plane. Directly behind the oil seal, at 68.6 mm, it would carry 8.3 kN. These positions are the custom engine's. The table gives the modified engine at its own positions.

| Bearing | Engine | Kind | Load, kN | With the shock factor of 1.5, kN | Static rating, kN | Rating over load, without and with shock |
|---|---|---|---|---|---|---|
| Output shaft, sprocket side | Modified original | roller | 7.9 | 11.9 | 27 | 3.40 and 2.27 |
| Output shaft, sprocket side | Custom | roller | 8.7 | 13.1 | 27 | 3.09 and 2.06 |
| Input shaft, clutch side | Modified original | roller | 6.3 | 9.4 | 27 | 4.31 and 2.87 |
| Input shaft, clutch side | Custom | roller | 6.5 | 9.8 | 27 | 4.13 and 2.75 |
