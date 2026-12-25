# Piston, pin, rod, rod screws and rod shells of the modified engine: hand sums

Written by `crank_parts.py`; do not edit by hand. Every figure is calculated, from uncalibrated pressures and mostly assumed inputs (`crank-parts-inputs.json`). The shapes and masses are those drawn in `model/original`, most of them assumed. Nothing has been built or tested.

The target for a fatigue factor is 1.5 (assumed). The original engine is worked out the same way, as a yardstick.

## Loads

Piston, pin and rings: 224 g in the original, 219 g in the modified engine and 252 g if 15% heavier, the most that D-15 allows. The rod with cap, shells and screws is 353 g. `tools/loadcases` uses heavier stand-ins, 284 g and 522 g.

Greatest force on the pin at full throttle, average cycle. "Upper" is the upper torque estimate of `tools/airflow`, made for the modified engine and used here for both.

| Engine | rpm | Peak pressure, MPa | The same, upper | Push on the pin, kN | The same, upper | Pull on the pin, kN | Rod shells, MPa | The same, upper | Rod shells, strongest cycles, either curve, MPa |
|---|---|---|---|---|---|---|---|---|---|
| Original, 13:1 | 2,000 | 7.8 | 7.2 | 34.5 | 31.9 | 0.3 | 59 | 55 | 71 |
| Original, 13:1 | 3,000 | 7.6 | 7.6 | 33.4 | 33.6 | 0.7 | 57 | 57 | 69 |
| Original, 13:1 | 5,000 | 7.7 | 8.4 | 32.5 | 35.6 | 1.9 | 52 | 58 | 71 |
| Original, 13:1 | 7,000 | 7.9 | 8.9 | 31.8 | 36.1 | 3.8 | 47 | 54 | 68 |
| Original, 13:1 | 9,000 | 8.2 | 8.6 | 30.9 | 32.6 | 6.2 | 40 | 43 | 57 |
| Original, 13:1 | 11,500 | 7.6 | 8.6 | 24.1 | 28.9 | 10.2 | 41 | 41 | 42 |
| Modified, 12:1 | 2,000 | 7.3 | 6.8 | 32.5 | 29.9 | 0.3 | 56 | 51 | 67 |
| Modified, 12:1 | 3,000 | 7.2 | 7.2 | 31.5 | 31.6 | 0.7 | 53 | 53 | 65 |
| Modified, 12:1 | 5,000 | 7.2 | 7.9 | 30.6 | 33.6 | 1.9 | 49 | 54 | 67 |
| Modified, 12:1 | 7,000 | 7.5 | 8.4 | 29.9 | 34.0 | 3.7 | 44 | 51 | 64 |
| Modified, 12:1 | 9,000 | 7.7 | 8.1 | 28.6 | 30.7 | 6.1 | 36 | 40 | 52 |
| Modified, 12:1 | 10,000 | 7.5 | 7.8 | 26.2 | 28.0 | 7.5 | 31 | 32 | 44 |
| Modified, piston 15% heavier | 2,000 | 7.3 | 6.8 | 32.4 | 29.9 | 0.4 | 56 | 51 | 67 |
| Modified, piston 15% heavier | 3,000 | 7.2 | 7.2 | 31.4 | 31.5 | 0.8 | 53 | 53 | 65 |
| Modified, piston 15% heavier | 5,000 | 7.2 | 7.9 | 30.4 | 33.3 | 2.2 | 48 | 54 | 66 |
| Modified, piston 15% heavier | 7,000 | 7.5 | 8.4 | 29.4 | 33.5 | 4.2 | 43 | 50 | 63 |
| Modified, piston 15% heavier | 9,000 | 7.7 | 8.1 | 27.7 | 29.8 | 7.0 | 35 | 38 | 51 |
| Modified, piston 15% heavier | 10,000 | 7.5 | 7.8 | 25.2 | 26.9 | 8.7 | 33 | 33 | 42 |

## Piston pin

A pin of 16 mm with a 9.5 mm bore, 52 mm long, bent between the rod and the bosses. The higher stress is for bosses that press along half their length, the lower for a third.

| Engine | Cycle | Push, kN | Pressure on the bosses, MPa | Pressure in the rod's small end, MPa | Bending, MPa | Fatigue factor |
|---|---|---|---|---|---|---|
| Original, 13:1 | average | 36.1 | 74 | 112 | 551 to 681 | 1.03 to 1.28 |
| Original, 13:1 | strongest | 44.1 | 90 | 136 | 673 to 833 | 0.86 to 1.07 |
| Modified, 12:1 | average | 34.0 | 69 | 105 | 519 to 642 | 1.12 to 1.39 |
| Modified, 12:1 | strongest | 41.6 | 85 | 129 | 635 to 786 | 0.93 to 1.15 |
| Modified, piston 15% heavier | average | 33.5 | 68 | 104 | 511 to 632 | 1.12 to 1.39 |
| Modified, piston 15% heavier | strongest | 41.1 | 84 | 127 | 627 to 776 | 0.93 to 1.15 |

## Land between the ring grooves

The original has one compression ring over one oil ring (documented). The gas over the top ring bends the 1.9 mm of metal below its groove (assumed, as drawn). The metal there is taken to be at 224 °C (assumed), with the strength that is left after long heating. The full pressure is taken above the land and none below, which overstates the load.

| Engine | Cycle | Peak pressure, MPa | Stress at the groove's root, MPa | Fatigue factor | Height for a factor of 1.5, mm |
|---|---|---|---|---|---|
| Original, 13:1 | average | 8.9 | 130 | 0.81 | 2.6 |
| Original, 13:1 | strongest | 10.6 | 156 | 0.67 | 2.8 |
| Modified, 12:1 | average | 8.4 | 123 | 0.85 | 2.5 |
| Modified, 12:1 | strongest | 10.1 | 147 | 0.71 | 2.8 |

## Rod screws

The documented tightening is 15 N m and then 48 to 50°. The torque alone gives a pull of about 12 to 16 kN. The turn would add about 78 kN if the screw stayed elastic, but a class 12.9 screw yields at about 43 kN. The tightening should therefore stretch the screw past its yield point, so its strength sets the clamp and a used screw should not be used again (inferred from this sum).

| Engine | rpm | Pull on the joint, kN | Clamp of each screw, kN | Factor against the joint opening | Fatigue factor of the screw |
|---|---|---|---|---|---|
| Original, 13:1 | 11,500 | 19.8 | 34 | 2.9 | 1.5 |
| Original, 13:1 | 12,650 | 23.9 | 34 | 2.4 | 1.3 |
| Modified, 12:1 | 10,000 | 14.8 | 34 | 3.8 | 2.0 |
| Modified, 12:1 | 11,000 | 17.9 | 34 | 3.2 | 1.7 |
| Modified, piston 15% heavier | 10,000 | 15.9 | 34 | 3.6 | 1.9 |
| Modified, piston 15% heavier | 11,000 | 19.3 | 34 | 2.9 | 1.6 |

## Rod shells

The bearing is 35 mm across and 16.5 mm wide (documented). The rating is the one that leaves 10% to 15% over the strongest cycles, on whichever of the two torque curves is worse. The masses are those of the drawn parts, which are lighter than the stand-ins of `tools/loadcases`.

| Engine | Worst speed | Strongest cycles, MPa | Rating needed, MPa |
|---|---|---|---|
| Original, 13:1 | 2,000 | 71 | 79 to 82 |
| Modified, 12:1 | 2,000 | 67 | 74 to 77 |
| Modified, piston 15% heavier | 2,000 | 67 | 74 to 77 |

Least oil film on the 42 N m curve, by the method of `tools/rodfilm`, with oil arriving at 120 °C and the middle of Aprilia's clearance range. The film wanted is 1.5 µm.

| Engine | rpm | Highest load, average cycle, MPa | Strongest cycles, MPa | Least film, average cycle, µm | Strongest cycles, µm |
|---|---|---|---|---|---|
| Original, 13:1 | 2,000 | 59 | 71 | 0.61 | 0.50 |
| Original, 13:1 | 11,500 | 41 | 41 | 0.76 | 0.72 |
| Modified, 12:1 | 2,000 | 56 | 67 | 0.64 | 0.53 |
| Modified, 12:1 | 10,000 | 31 | 41 | 0.88 | 0.83 |
| Modified, piston 15% heavier | 2,000 | 56 | 67 | 0.64 | 0.53 |
| Modified, piston 15% heavier | 10,000 | 33 | 39 | 0.86 | 0.80 |
