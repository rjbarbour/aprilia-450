# Sport and adventure tunings: results

Written by `tunings.py`; do not edit by hand. Every figure is calculated, from the uncalibrated cylinder model and inputs that are mostly assumed. The adventure tuning is a proposal that the owner has not confirmed. It is shown with its working torque limit and with a lower one. Nothing has been built or tested.

## Settings

|  | Modified original, sport | Modified original, adventure | Modified original, adventure at 36 N m | Custom, sport | Custom, adventure | Custom, adventure at 36 N m |
|---|---|---|---|---|---|---|
| Limiter, rpm | 10,000 | 8,000 | 8,000 | 9,000 | 8,000 | 8,000 |
| Torque limit, N m | 42 | 42 | 36 | 42 | 42 | 36 |
| Final drive | 15/44 | 15/42 | 15/42 | 15/44 | 15/42 | 15/42 |
| Compression ratio | 12 | 12 | 12 | 11.32 | 11.32 | 11.32 |
| Motorcycle, rider and luggage, kg | 205 | 235 | 235 | 205 | 235 | 235 |
| Drag area, m² | 0.6 | 0.7 | 0.7 | 0.6 | 0.7 | 0.7 |

## Adventure ride, custom engine

Average speed 60 km/h.

| State | Share of time | Speed, km/h | Gear | rpm | Crank power, kW | Heat to coolant, kW | Heat to oil, kW |
|---|---|---|---|---|---|---|---|
| Motorway, 70 mph | 20% | 113 | 5 | 6,676 | 15.9 | 10.0 | 4.2 |
| Main road, 90 km/h | 20% | 90 | 5 | 5,333 | 8.6 | 6.6 | 2.8 |
| Overtaking, full throttle | 2% | 100 | 4 | 7,145 | 31.4 | 15.3 | 5.4 |
| Gravel track | 30% | 45 | 3 | 3,903 | 2.5 | 3.4 | 1.6 |
| Rough lane | 12% | 22 | 2 | 2,393 | 1.0 | 2.0 | 0.8 |
| Loaded climb, soft ground | 8% | 15 | 1 | 2,192 | 2.2 | 2.5 | 0.9 |
| Standing at idle | 8% | 0 | none | 1,900 | 0.0 | 1.1 | 0.5 |

## What each tuning asks of the engine

Over the whole ride of that tuning. The gearbox figures carry the shock factor of `tools/duty`.

|  | Modified original, sport | Modified original, adventure | Modified original, adventure at 36 N m | Custom, sport | Custom, adventure | Custom, adventure at 36 N m |
|---|---|---|---|---|---|---|
| Average speed, km/h | 42 | 60 | 60 | 42 | 60 | 60 |
| Average rpm | 3,743 | 4,330 | 4,330 | 3,743 | 4,330 | 4,330 |
| Crank turns for each km | 5,343 | 4,340 | 4,340 | 5,343 | 4,340 | 4,340 |
| Working life, h | 500 | 1,000 | 1,000 | 500 | 1,000 | 1,000 |
| The same, km | 21,017 | 59,871 | 59,871 | 21,017 | 59,871 | 59,871 |
| Firings of each cylinder in that life, millions | 56 | 130 | 130 | 56 | 130 | 130 |
| Gearbox bearings as a set, h | 1,936 | 2,181 | 2,765 | 1,688 | 2,004 | 2,615 |
| Shortest of the four, h | 2,742 | 4,007 | 5,989 | 2,315 | 3,431 | 5,186 |
| Mean heat to oil, kW | 1.8 | 2.2 | 2.2 | 1.8 | 2.2 | 2.2 |
| Mean heat to coolant, kW | 4.2 | 5.2 | 5.2 | 4.2 | 5.2 | 5.1 |
| Fuel, l/100 km | 4.6 | 4.2 | 4.1 | 4.7 | 4.2 | 4.2 |
| Distance on 7.8 litres, km | 169 | 187 | 189 | 167 | 184 | 186 |

## Highest loads in each tuning

Full throttle from 2,000 rpm to the limiter, unless the row says otherwise. The bearing walls' factors are the lowest of the present case halves on the 42 N m curve, from `model/checks/results-1798137135-009c/case_strength.txt`.

|  | Modified original, sport | Modified original, adventure | Modified original, adventure at 36 N m | Custom, sport | Custom, adventure | Custom, adventure at 36 N m |
|---|---|---|---|---|---|---|
| Highest power, hp | 54 | 47 | 40 | 51 | 47 | 40 |
| Rod bearing, strongest cycles, MPa | 67 | 67 | 59 | 62 | 62 | 55 |
| Rod shell rating with 10 to 15% in hand, MPa | 73 to 77 | 73 to 77 | 65 to 68 | 68 to 72 | 68 to 72 | 60 to 63 |
| Main bearing, highest, kN | not worked out | not worked out | not worked out | 19.0 | 19.0 | 16.7 |
| Bearing wall fatigue factor, left and right | not worked out | not worked out | not worked out | 1.70 and 1.72 | 1.70 and 1.72 | more than 1.70 and 1.72 |
| Inertia load at the limiter, against sport | 100% | 64% | 64% | 100% | 79% | 79% |
| Rotor to crank torque, 2% damping, raised inlet, N m | not worked out | not worked out | not worked out | 186 | 175 | 175 |
| Chain pull, hardest in first gear, kN | 6.0 | 7.2 | 6.2 | 6.0 | 7.2 | 6.2 |
| Crank torque for it, N m | 35 | 42 | 36 | 35 | 42 | 36 |
| The same if only the tyre limited it, kN | 6.0 at 35 N m | 7.3 at 42 N m | 7.3 at 42 N m | 6.0 at 35 N m | 7.3 at 42 N m | 7.3 at 42 N m |
| Output bearing beside the sprocket, kN | 7.9 | 9.5 | 8.1 | 8.7 | 10.5 | 9.0 |

## Speed swing at low speed, custom engine

As in `tools/loadcases`: crank, rotor and gears alone, without the clutch basket.

| Tuning | State | rpm | Swing within one cycle |
|---|---|---|---|
| Sport | Lane, firm and level | 2,849 | 12% |
| Sport | Lane, soft climb | 2,602 | 21% |
| Sport | Standing at idle | 1,900 | 17% |
| Adventure | Rough lane | 2,393 | 19% |
| Adventure | Loaded climb, soft ground | 2,192 | 34% |
| Adventure | Standing at idle | 1,900 | 17% |
| Adventure at 36 N m | Rough lane | 2,393 | 19% |
| Adventure at 36 N m | Loaded climb, soft ground | 2,192 | 34% |
| Adventure at 36 N m | Standing at idle | 1,900 | 17% |

## Motorway held for hours, adventure tuning

With luggage, in fifth gear. The spare acceleration is full throttle within the 42 N m limit. The oil's heat is what is left after the cases, covers and tank have shed their share, by the film figures of `tools/budgets`.

| Engine | Final drive and speed | rpm | Share of limiter | Power needed, kW | Spare acceleration, m/s² | Mean piston speed, m/s | Rod bearing, MPa | Heat to coolant, kW | Radiators needed, W/K | Heat to oil, kW | Left for an oil cooler, kW (range) | Fuel, l/100 km |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Modified original | 15/48, 113 km/h | 7,629 | 95% | 15.9 | 2.2 | 12.6 | 25 | 10.9 | 168 | 5.0 | 3.6 (2.9 to 4.3) | 5.2 |
| Modified original | 15/44, 113 km/h | 6,994 | 87% | 15.9 | 1.8 | 11.5 | 21 | 10.3 | 159 | 4.5 | 3.1 (2.4 to 3.8) | 5.0 |
| Modified original | 15/42, 113 km/h | 6,676 | 83% | 15.9 | 1.6 | 11.0 | 19 | 10.1 | 155 | 4.3 | 2.9 (2.2 to 3.6) | 4.9 |
| Custom | 15/48, 113 km/h | 7,629 | 95% | 15.9 | 2.2 | 12.6 | 19 | 10.8 | 166 | 4.9 | 3.5 (2.8 to 4.2) | 5.2 |
| Custom | 15/44, 113 km/h | 6,994 | 87% | 15.9 | 1.8 | 11.5 | 18 | 10.2 | 158 | 4.4 | 3.0 (2.3 to 3.7) | 5.0 |
| Custom | 15/42, 113 km/h | 6,676 | 83% | 15.9 | 1.6 | 11.0 | 20 | 10.0 | 154 | 4.2 | 2.8 (2.1 to 3.5) | 4.9 |
| Modified original | 15/42, 130 km/h | 7,704 | 96% | 23.8 | 1.1 | 12.7 | 25 | 13.2 | 203 | 5.5 | 4.1 (3.4 to 4.8) | 6.1 |
| Custom | 15/42, 130 km/h | 7,704 | 96% | 23.8 | 1.1 | 12.7 | 24 | 13.3 | 205 | 5.5 | 4.1 (3.4 to 4.8) | 6.1 |

An oil cooler would have to pass 26, 35, 44 W/K at 113 km/h on 15/42, for the low, middle and high share left over in the custom engine, with the oil 80 K hotter than the air.

Life if the motorcycle did nothing else. The gearbox figures are ISO 281 rating lives. `tools/duty` raises every load by 1.5 for shock, which is harsh for steady running, so the life without it is given beside it. Life falls as the third power of the load in a ball bearing and as the 10/3 power in a roller bearing.

| Engine | Final drive and speed | Crank turns for each km | Gearbox bearings as a set, h, with and without shock | Shortest of the four, h, the same way | km for the crank turns of Aprilia's 3,000 km oil interval | km for the crank turns of its 9,000 km piston interval |
|---|---|---|---|---|---|---|
| Modified original | 15/48, 113 km/h | 4,063 | 1,660 and 5,742 | 2,233 and 7,537 (output, right) | 3,000 | 9,000 |
| Modified original | 15/44, 113 km/h | 3,725 | 1,387 and 4,803 | 1,877 and 6,336 (output, right) | 3,273 | 9,818 |
| Modified original | 15/42, 113 km/h | 3,556 | 1,259 and 4,362 | 1,710 and 5,770 (output, right) | 3,429 | 10,286 |
| Custom | 15/48, 113 km/h | 4,063 | 1,766 and 6,164 | 2,569 and 8,670 (output, right) | 3,000 | 9,000 |
| Custom | 15/44, 113 km/h | 3,725 | 1,473 and 5,142 | 2,158 and 7,283 (output, right) | 3,273 | 9,818 |
| Custom | 15/42, 113 km/h | 3,556 | 1,336 and 4,667 | 1,966 and 6,634 (output, right) | 3,429 | 10,286 |
| Modified original | 15/42, 130 km/h | 3,556 | 490 and 1,700 | 677 and 2,286 (output, right) | 3,429 | 10,286 |
| Custom | 15/42, 130 km/h | 3,556 | 517 and 1,810 | 779 and 2,629 (output, right) | 3,429 | 10,286 |

Aprilia's intervals are taken as the crank turns of the same distance in fifth gear on the standard sprockets, 4,063 a km. Lower gears make more turns, so this is the least the chart can stand for.

| Whole adventure ride | Crank turns for each km | km for the crank turns of the 3,000 km oil interval | km for the crank turns of the 9,000 km piston interval |
|---|---|---|---|
| Modified original | 4,340 | 2,809 | 8,428 |
| Custom | 4,340 | 2,809 | 8,428 |

With 2.1 litres of oil in place of 1.25, and the interval taken in proportion to the oil, the adventure ride gives 4,719 km, or 2,360 km if halved for dust, wet or off-road use as Aprilia asks. 6,500 km would need 2.9 litres, or 5.8 if halved.

## Lower compression in the custom engine

Adventure tuning, at the same 42 N m.

| Compression ratio | Peak pressure at 3,000 rpm, full throttle, MPa | Rod bearing, strongest cycles, MPa | Fuel on the motorway, l/100 km | Heat to coolant there, kW |
|---|---|---|---|---|
| 11.32:1 | 6.9 | 62 | 4.94 | 10.0 |
| 11:1 | 6.7 | 61 | 4.97 | 10.0 |

## Valve springs in the custom engine

The force a spring needs follows speed squared, so a spring made for 8,000 rpm needs 79% of the force. Contact stress on the cam follows the square root of force: 89%.
