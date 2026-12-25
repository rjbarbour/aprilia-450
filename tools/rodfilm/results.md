# Rod bearing oil film: results

Written by `rodfilm.py`; do not edit by hand. Every figure is calculated unless marked, from uncalibrated cylinder pressures and mostly assumed inputs. The bearing is taken as rigid, round, parallel and always full of oil. Nothing has been built or tested.

**Limits used.** 1.5 µm is the film wanted: a shell maker, King, says that at this thickness or less some metal contact occurs frequently (documented). 0.5 µm is the thinnest film that the same maker reports in engine bearings (documented); it is not a safe figure.

## Comparison with published figures

### Mobility of a very narrow bearing

Clayton's table 3.1 (1990) gives 36 values that can be compared, for loads at 10° to 160° from the direction in which the shaft is off centre. The values here differ from them by -1.2% to +1.6%.

### Least film over a whole engine cycle

Front main bearing of a Ricardo Hydra single-cylinder research engine at 15 N m, from the same thesis. It tabulates the load every 10° and plots the least film calculated by the mobility method. The published figures are calculated, not measured.

| rpm | Clearance on the diameter, µm | Oil, °C | Viscosity, mPa·s | Published least film, µm | Here, µm | Difference |
|---|---|---|---|---|---|---|
| 3,000 | 50 | 116.5 | 6.2 | 2.42 | 2.30 | -5% |
| 3,000 | 88 | 100.4 | 8.9 | 2.55 | 2.39 | -6% |
| 3,000 | 120 | 97.3 | 9.7 | 2.37 | 2.16 | -9% |
| 5,500 | 50 | 135.5 | 4.2 | 1.48 | 1.35 | -9% |
| 5,500 | 88 | 108.4 | 7.4 | 1.64 | 1.47 | -10% |
| 5,500 | 120 | 101.3 | 8.7 | 1.57 | 1.31 | -16% |

The films here are 5% to 16% thinner than the published ones. The cause was not found. The thesis uses curve fits for the mobility and does not state every step, and its films and temperatures had to be read from graphs.

Following the shaft in steps a quarter as long changes the last film above by less than 0.1%.

## Oil

A 10W-60 oil by its data sheet. The figure in the film allows for the thinning at high shear rate, which is documented at 150 °C and assumed to be the same share at other temperatures.

| Oil in the film, °C | Viscosity without that thinning, mPa·s | Viscosity in the film, mPa·s |
|---|---|---|
| 100 | 18.9 | 14.8 |
| 120 | 12.1 | 9.5 |
| 130 | 9.9 | 7.8 |
| 140 | 8.3 | 6.5 |
| 150 | 7.0 | 5.5 |
| 160 | 6.0 | 4.7 |
| 170 | 5.2 | 4.1 |

## Full throttle, 2,000 rpm to the limiter

On the 42 N m curve of `tools/loadcases`. The two tunings have the same loads at the same speed; the adventure tuning stops at 8,000 rpm. "Strongest" is a single cycle with 1.2 times the average pressure. The oil reaches the bearing at 120 °C and is warmed there by the bearing's own friction.

### Custom

Clearance 21 µm on the radius when warm: 25 µm as drawn, less what the titanium rod loses to the steel crankpin when both warm by 100 K.

| rpm | Highest load, average cycle, MPa | Oil in the film, °C | Viscosity, mPa·s | Least film, average cycle, µm | At, degrees after firing top dead centre | Least film, strongest cycles, µm | Least film, no gas load, µm | Strongest cycles, oil arriving at 140 °C, µm |
|---|---|---|---|---|---|---|---|---|
| 2,000 | 51 | 130 | 7.8 | 0.6 | 47 | 0.5 | 5.5 | 0.4 |
| 3,000 | 49 | 133 | 7.4 | 0.9 | 51 | 0.7 | 4.0 | 0.6 |
| 5,000 | 44 | 139 | 6.7 | 1.5 | 279 | 1.3 | 2.5 | 1.0 |
| 7,000 | 39 | 143 | 6.2 | 1.2 | 277 | 1.1 | 1.7 | 0.9 |
| 8,000 | 35 | 146 | 5.9 | 1.0 | 275 | 1.0 | 1.4 | 0.8 |
| 9,000 | 30 | 148 | 5.7 | 0.9 | 274 | 0.9 | 1.2 | 0.7 |

### Modified original

Clearance 15 µm on the radius, the middle of Aprilia's range. The rod is taken as steel, so the clearance stays the same when warm. The piston and rod masses are the custom model's earlier ones (assumed).

| rpm | Highest load, average cycle, MPa | Oil in the film, °C | Viscosity, mPa·s | Least film, average cycle, µm | At, degrees after firing top dead centre | Least film, strongest cycles, µm | Least film, no gas load, µm | Strongest cycles, oil arriving at 140 °C, µm |
|---|---|---|---|---|---|---|---|---|
| 2,000 | 55 | 138 | 6.7 | 0.6 | 50 | 0.5 | 4.5 | 0.4 |
| 3,000 | 52 | 143 | 6.1 | 0.9 | 51 | 0.8 | 3.2 | 0.6 |
| 5,000 | 46 | 152 | 5.3 | 1.2 | 279 | 1.1 | 1.9 | 1.0 |
| 7,000 | 38 | 159 | 4.7 | 0.9 | 274 | 0.9 | 1.3 | 0.7 |
| 8,000 | 33 | 163 | 4.5 | 0.8 | 272 | 0.8 | 1.1 | 0.7 |
| 9,000 | 35 | 166 | 4.3 | 0.7 | 270 | 0.7 | 0.9 | 0.6 |
| 10,000 | 43 | 169 | 4.1 | 0.7 | 267 | 0.6 | 0.8 | 0.5 |

## Full throttle on the upper estimate of the torque

The second load case of `tools/loadcases`: the upper end of the torque range that `tools/airflow` calculates, which is uncalibrated. The oil arrives at 120 °C. The film at 42 N m is beside it.

| Engine | rpm | Torque, N m | Least film, average cycle, µm | The same at 42 N m, µm | Least film, strongest cycles, µm | The same at 42 N m, µm |
|---|---|---|---|---|---|---|
| Custom | 2,000 | 38.5 | 0.64 | 0.59 | 0.53 | 0.49 |
| Custom | 3,000 | 42.3 | 0.90 | 0.90 | 0.73 | 0.74 |
| Custom | 5,000 | 46.0 | 1.41 | 1.45 | 1.18 | 1.29 |
| Custom | 7,000 | 47.7 | 1.11 | 1.15 | 1.07 | 1.11 |
| Custom | 8,000 | 46.9 | 1.00 | 1.03 | 0.96 | 0.99 |
| Custom | 9,000 | 45.1 | 0.91 | 0.93 | 0.86 | 0.89 |
| Modified original | 2,000 | 38.0 | 0.71 | 0.65 | 0.59 | 0.54 |
| Modified original | 3,000 | 42.0 | 0.95 | 0.95 | 0.78 | 0.78 |
| Modified original | 5,000 | 47.1 | 1.15 | 1.19 | 1.10 | 1.14 |
| Modified original | 7,000 | 48.5 | 0.89 | 0.93 | 0.85 | 0.89 |
| Modified original | 8,000 | 47.3 | 0.80 | 0.82 | 0.76 | 0.78 |
| Modified original | 9,000 | 44.8 | 0.70 | 0.74 | 0.68 | 0.69 |
| Modified original | 10,000 | 41.4 | 0.64 | 0.66 | 0.63 | 0.62 |

## At a fixed viscosity

The same strongest cycles with the viscosities that issue #13 used for the main bearings, so that the two bearings can be compared.

| Engine | rpm | 4.5 mPa·s, µm | 7 mPa·s, µm | 10 mPa·s, µm |
|---|---|---|---|---|
| Custom | 2,000 | 0.3 | 0.4 | 0.6 |
| Custom | 9,000 | 0.7 | 1.1 | 1.5 |
| Modified original | 2,000 | 0.4 | 0.6 | 0.8 |
| Modified original | 10,000 | 0.7 | 1.1 | 1.5 |

## Steady 70 mph, held for hours

In fifth gear on level road. The last column is the hottest oil that may reach the bearing while the least film stays at the wanted figure.

| Engine and tuning | rpm | Highest load, MPa | Oil in the film, arriving at 120 °C, °C | Least film, µm | Heat made in one bearing, W | Oil in the film, arriving at 140 °C, °C | Least film, µm | Share of the cycle under 1.5 µm, oil arriving at 120 °C | Hottest oil that may arrive for a least film of 1.5 µm, °C |
|---|---|---|---|---|---|---|---|---|---|
| Custom, sport | 6,994 | 16 | 142 | 1.4 | 211 | 156 | 1.1 | 5% | 114 |
| Custom, adventure | 6,676 | 20 | 141 | 1.4 | 197 | 156 | 1.1 | 5% | 113 |
| Modified original, sport | 6,994 | 21 | 157 | 1.1 | 211 | 170 | 0.9 | 22% | 87 |
| Modified original, adventure | 6,676 | 19 | 157 | 1.1 | 196 | 170 | 0.9 | 19% | 87 |

## Clearance

Least film in µm, by clearance on the radius when warm, with oil arriving at 120 °C. The temperature of the oil in the film is in brackets.

| Engine | Clearance, µm | 2,000 rpm, strongest cycles | Limiter, full throttle, average cycle | 70 mph, adventure |
|---|---|---|---|---|
| Custom | 10 | 0.6 (154 °C) | 1.0 (192 °C) | 1.5 (179 °C) |
| Custom | 15 | 0.6 (138 °C) | 1.0 (164 °C) | 1.5 (155 °C) |
| Custom | 20 | 0.5 (131 °C) | 0.9 (150 °C) | 1.4 (143 °C) |
| Custom | 25 | 0.4 (127 °C) | 0.8 (141 °C) | 1.3 (136 °C) |
| Custom | 30 | 0.4 (125 °C) | 0.8 (135 °C) | 1.2 (131 °C) |
| Modified original | 7 | 0.6 (173 °C) | 0.6 (235 °C) | 1.1 (210 °C) |
| Modified original | 15 | 0.5 (139 °C) | 0.7 (169 °C) | 1.1 (157 °C) |
| Modified original | 22.5 | 0.4 (129 °C) | 0.6 (148 °C) | 1.0 (140 °C) |

## Bending of the custom rod

The sums above take the bearing as rigid and round. Here the rod's big end bends under the film's own pressure and the rod's own mass, and the film is solved for the bent bore (`shaped.py`). How far the bore bends for each load comes from the finite element sum of the rod and its cap as one piece (`bore-shape.json`). The bolts' preload, the shell, the bolts' own mass and bending of the crankpin are left out. The closing across the joint is the change of the bore's diameter there that the loads would cause with the load spread as one wave of pressure round the bore.

| Case | Most that the bore closes across the joint, µm | Least film, rigid, µm | Least film with bending, µm | At, degrees after firing top dead centre | Highest oil pressure, MPa |
|---|---|---|---|---|---|
| 2,000 rpm, strongest cycles | 2 | 0.5 | 0.9 | 99 | 189 |
| 5,000 rpm, strongest cycles | 11 | 1.3 | 1.6 | 83 | 172 |
| 9,000 rpm, average cycle | 37 | 0.9 | 1.4 | 374 | 96 |
| 9,000 rpm, no gas load | 37 | 1.2 | 1.5 | 279 | 72 |
| 70 mph, adventure | 20 | 1.4 | 1.9 | 640 | 63 |

As a check, the same method with the rod made 1,000 times as stiff gives 1.0 µm at 9,000 rpm, where the mobility method gives 0.9 µm.

## What changes the answer

| Change | Case | Least film before, µm | After, µm |
|---|---|---|---|
| Torque limit of 36 N m in place of 42 | Custom, 2,000 rpm, strongest cycles | 0.49 | 0.56 |
| Piston and rod 75% of the assumed mass | Modified, 2,000 rpm, strongest cycles | 0.54 | 0.53 |
| The same | Modified, 10,000 rpm, average cycle | 0.66 | 0.84 |

## The original engine as Aprilia built it

The same bearing, masses and clearance as the modified original, at 13:1 on the same torque curve, up to its standard limiter. It is a yardstick for the other tables, because this bearing is already in service.

| rpm | Average cycle, µm | Strongest cycles, µm | Average cycle, 75% of the mass, µm | Strongest cycles, 75% of the mass, µm |
|---|---|---|---|---|
| 2,000 | 0.62 | 0.51 | 0.61 | 0.50 |
| 11,500 | 0.57 | 0.56 | 0.76 | 0.71 |

## Oil hole in the crankpin, custom engine

The oil leaves the crankpin through one hole, 40° ahead of the outward end of the throw. Before D-66 there were two, 61° either side of it. A hole spoils the film where it passes over the thin part. The table gives the least film of a rigid bearing, in µm, while the thinnest spot lies in each part of the pin. Angles are from the outward end of the throw, positive the way the crank turns.

| Part of the pin | 2,000 rpm, strongest cycles | 5,000 rpm, strongest cycles | 9,000 rpm, average cycle | 70 mph, adventure |
|---|---|---|---|---|
| -180° to -150° | 1.5 | 1.6 | 1.3 | 1.8 |
| -150° to -120° | 1.2 | 1.8 | 2.3 | 2.8 |
| -120° to -90° | 0.8 | 1.7 | 3.9 | 4.3 |
| -90° to -60° (trailing hole before) | 0.6 | 1.4 | 4.5 | 4.8 |
| -60° to -30° | 0.5 | 1.3 | 4.4 | 4.8 |
| -30° to 0° | 0.5 | 1.4 | 5.4 | 5.4 |
| 0° to 30° | 1.2 | 3.0 | 12.9 | 10.4 |
| 30° to 60° (oil hole) | 2.6 | 5.1 | 16.3 | 13.9 |
| 60° to 90° (leading hole before) | 3.6 | 4.5 | never there | 15.0 |
| 90° to 120° | 3.5 | 2.6 | 15.8 | 12.2 |
| 120° to 150° | 3.5 | 1.4 | 0.9 | 1.4 |
| 150° to 180° | 1.6 | 1.4 | 1.0 | 1.4 |

### Oil that the holes pass

The film's own pressure pushes oil out of the sides of the bearing. The holes have to replace it. The table gives the share of that loss that each layout passes over a whole cycle, for the bent bore. Oil that is pushed back into a hole is taken off. Each hole is drilled 4 mm and its rounded mouth is taken as 5.6 mm. The oil spreads from the hole through the gap there to both open edges, and what the moving surface drags along with it is left out.

| Layout | 2,000 rpm, strongest cycles | 5,000 rpm, strongest cycles | 9,000 rpm, average cycle | 9,000 rpm, no gas load | 70 mph, adventure |
|---|---|---|---|---|---|
| Loss at the sides, l/min | 0.05 | 0.20 | 0.53 | 0.50 | 0.33 |
| One hole at 40° (D-66) | 24% | 30% | 59% | 73% | 36% |
| One hole at 61° | 17% | 15% | 22% | 22% | 16% |
| Two holes at 61° and -61° (before) | 32% | 21% | 27% | 37% | 18% |
| Two holes at 40° and -40° | 50% | 59% | 109% | 159% | 69% |
| One hole at 30° | 27% | 38% | 81% | 106% | 49% |
| One hole at 50° | 20% | 22% | 39% | 44% | 25% |

The layouts that spoil no thin film do not replace the whole loss that the film sums assume. The real film is therefore only partly full of oil over part of the cycle. It then loses less at its sides, and it is thinner than the sums above say by an amount that is not worked out here.

Highest film pressure over a hole, MPa. Where it is high, the hole lets the load press oil out of the film.

| Layout | 2,000 rpm, strongest cycles | 5,000 rpm, strongest cycles | 9,000 rpm, average cycle | 9,000 rpm, no gas load | 70 mph, adventure |
|---|---|---|---|---|---|
| One hole at 40° (D-66) | 43 | 33 | 11 | 1 | 12 |
| One hole at 61° | 20 | 13 | 4 | 4 | 1 |
| Two holes at 61° and -61° (before) | 91 | 75 | 48 | 11 | 28 |
| Two holes at 40° and -40° | 165 | 143 | 76 | 4 | 47 |
| One hole at 30° | 64 | 53 | 19 | 0 | 18 |
| One hole at 50° | 30 | 22 | 4 | 1 | 6 |
