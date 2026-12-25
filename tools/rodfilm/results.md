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
| 3,000 | 49 | 133 | 7.3 | 0.9 | 50 | 0.7 | 4.0 | 0.6 |
| 5,000 | 44 | 139 | 6.6 | 1.4 | 279 | 1.3 | 2.5 | 1.0 |
| 7,000 | 39 | 144 | 6.1 | 1.1 | 276 | 1.1 | 1.7 | 0.9 |
| 8,000 | 35 | 147 | 5.8 | 1.0 | 275 | 1.0 | 1.4 | 0.8 |
| 9,000 | 30 | 149 | 5.6 | 0.9 | 274 | 0.9 | 1.2 | 0.7 |

### Modified original

Clearance 15 µm on the radius, the middle of Aprilia's range. The rod is taken as steel, so the clearance stays the same when warm. The piston and rod masses are the custom model's earlier ones (assumed).

| rpm | Highest load, average cycle, MPa | Oil in the film, °C | Viscosity, mPa·s | Least film, average cycle, µm | At, degrees after firing top dead centre | Least film, strongest cycles, µm | Least film, no gas load, µm | Strongest cycles, oil arriving at 140 °C, µm |
|---|---|---|---|---|---|---|---|---|
| 2,000 | 55 | 138 | 6.7 | 0.6 | 50 | 0.5 | 4.5 | 0.4 |
| 3,000 | 52 | 144 | 6.1 | 0.9 | 51 | 0.8 | 3.2 | 0.6 |
| 5,000 | 46 | 153 | 5.3 | 1.2 | 279 | 1.1 | 1.9 | 1.0 |
| 7,000 | 38 | 160 | 4.7 | 0.9 | 274 | 0.9 | 1.3 | 0.7 |
| 8,000 | 33 | 164 | 4.4 | 0.8 | 272 | 0.8 | 1.1 | 0.6 |
| 9,000 | 35 | 168 | 4.2 | 0.7 | 270 | 0.7 | 0.9 | 0.6 |
| 10,000 | 43 | 171 | 4.0 | 0.6 | 267 | 0.6 | 0.8 | 0.5 |

## Full throttle on the upper estimate of the torque

The second load case of `tools/loadcases`: the upper end of the torque range that `tools/airflow` calculates, which is uncalibrated. The oil arrives at 120 °C. The film at 42 N m is beside it.

| Engine | rpm | Torque, N m | Least film, average cycle, µm | The same at 42 N m, µm | Least film, strongest cycles, µm | The same at 42 N m, µm |
|---|---|---|---|---|---|---|
| Custom | 2,000 | 38.5 | 0.64 | 0.59 | 0.53 | 0.49 |
| Custom | 3,000 | 42.7 | 0.89 | 0.90 | 0.73 | 0.74 |
| Custom | 5,000 | 46.0 | 1.41 | 1.44 | 1.17 | 1.28 |
| Custom | 7,000 | 48.0 | 1.10 | 1.14 | 1.06 | 1.10 |
| Custom | 8,000 | 46.9 | 0.99 | 1.01 | 0.95 | 0.97 |
| Custom | 9,000 | 44.8 | 0.89 | 0.91 | 0.85 | 0.87 |
| Modified original | 2,000 | 38.1 | 0.70 | 0.65 | 0.58 | 0.54 |
| Modified original | 3,000 | 42.2 | 0.94 | 0.94 | 0.78 | 0.78 |
| Modified original | 5,000 | 46.9 | 1.15 | 1.19 | 1.09 | 1.13 |
| Modified original | 7,000 | 48.7 | 0.88 | 0.92 | 0.84 | 0.87 |
| Modified original | 8,000 | 47.2 | 0.78 | 0.81 | 0.75 | 0.77 |
| Modified original | 9,000 | 44.7 | 0.69 | 0.72 | 0.66 | 0.68 |
| Modified original | 10,000 | 41.1 | 0.62 | 0.64 | 0.61 | 0.60 |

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
| Custom, sport | 6,994 | 16 | 142 | 1.4 | 210 | 157 | 1.1 | 5% | 113 |
| Custom, adventure | 6,676 | 20 | 142 | 1.4 | 196 | 157 | 1.1 | 6% | 112 |
| Modified original, sport | 6,994 | 21 | 158 | 1.1 | 209 | 171 | 0.9 | 23% | 85 |
| Modified original, adventure | 6,676 | 19 | 157 | 1.1 | 194 | 171 | 0.9 | 19% | 85 |

## Clearance

Least film in µm, by clearance on the radius when warm, with oil arriving at 120 °C. The temperature of the oil in the film is in brackets.

| Engine | Clearance, µm | 2,000 rpm, strongest cycles | Limiter, full throttle, average cycle | 70 mph, adventure |
|---|---|---|---|---|
| Custom | 10 | 0.6 (154 °C) | 1.0 (194 °C) | 1.4 (180 °C) |
| Custom | 15 | 0.6 (139 °C) | 1.0 (166 °C) | 1.5 (156 °C) |
| Custom | 20 | 0.5 (131 °C) | 0.9 (151 °C) | 1.4 (143 °C) |
| Custom | 25 | 0.4 (127 °C) | 0.8 (142 °C) | 1.3 (136 °C) |
| Custom | 30 | 0.4 (125 °C) | 0.7 (136 °C) | 1.2 (131 °C) |
| Modified original | 7 | 0.6 (173 °C) | 0.6 (237 °C) | 1.1 (211 °C) |
| Modified original | 15 | 0.5 (139 °C) | 0.6 (171 °C) | 1.1 (157 °C) |
| Modified original | 22.5 | 0.4 (129 °C) | 0.5 (150 °C) | 1.0 (140 °C) |

## Bending of the custom rod

The sums above take the bearing as rigid and round. Here the rod's big end bends under the film's own pressure and the rod's own mass, and the film is solved for the bent bore (`shaped.py`). How far the bore bends for each load comes from the finite element sum of the rod and its cap as one piece (`bore-shape.json`). The bolts' preload, the shell, the bolts' own mass and bending of the crankpin are left out. The closing across the joint is the change of the bore's diameter there that the loads would cause with the load spread as one wave of pressure round the bore.

| Case | Most that the bore closes across the joint, µm | Least film, rigid, µm | Least film with bending, µm | At, degrees after firing top dead centre | Highest oil pressure, MPa |
|---|---|---|---|---|---|
| 2,000 rpm, strongest cycles | 2 | 0.5 | 0.9 | 99 | 189 |
| 5,000 rpm, strongest cycles | 11 | 1.3 | 1.6 | 83 | 172 |
| 9,000 rpm, average cycle | 37 | 0.9 | 1.4 | 376 | 96 |
| 9,000 rpm, no gas load | 37 | 1.2 | 1.5 | 279 | 73 |
| 70 mph, adventure | 20 | 1.4 | 1.8 | 640 | 64 |

As a check, the same method with the rod made 1,000 times as stiff gives 0.9 µm at 9,000 rpm, where the mobility method gives 0.9 µm.

## What changes the answer

| Change | Case | Least film before, µm | After, µm |
|---|---|---|---|
| Torque limit of 36 N m in place of 42 | Custom, 2,000 rpm, strongest cycles | 0.49 | 0.56 |
| Piston and rod 75% of the assumed mass | Modified, 2,000 rpm, strongest cycles | 0.54 | 0.53 |
| The same | Modified, 10,000 rpm, average cycle | 0.64 | 0.82 |

## The original engine as Aprilia built it

The same bearing, masses and clearance as the modified original, at 13:1 on the same torque curve, up to its standard limiter. It is a yardstick for the other tables, because this bearing is already in service.

| rpm | Average cycle, µm | Strongest cycles, µm | Average cycle, 75% of the mass, µm | Strongest cycles, 75% of the mass, µm |
|---|---|---|---|---|
| 2,000 | 0.61 | 0.51 | 0.60 | 0.50 |
| 11,500 | 0.56 | 0.54 | 0.73 | 0.69 |

## Oil holes in the crankpin, custom engine

The cross drilling leaves the crankpin at two places, 61° either side of the outward end of the throw. A hole spoils the film where it passes over the thin part, and the sums above leave that out. The table gives the least film, in µm, while the thinnest spot lies in each part of the pin. Angles are from the outward end of the throw, positive the way the crank turns. The rows that hold an oil hole are marked.

| Part of the pin | 2,000 rpm, strongest cycles | 5,000 rpm, strongest cycles | 9,000 rpm, average cycle | 70 mph, adventure |
|---|---|---|---|---|
| -180° to -150° | 1.5 | 1.6 | 1.3 | 1.8 |
| -150° to -120° | 1.2 | 1.8 | 2.2 | 2.8 |
| -120° to -90° | 0.8 | 1.7 | 3.9 | 4.2 |
| -90° to -60° (oil hole) | 0.6 | 1.4 | 4.4 | 4.8 |
| -60° to -30° | 0.5 | 1.3 | 4.3 | 4.7 |
| -30° to 0° | 0.5 | 1.4 | 5.3 | 5.4 |
| 0° to 30° | 1.2 | 3.0 | 12.7 | 10.2 |
| 30° to 60° | 2.6 | 5.1 | 17.0 | 14.4 |
| 60° to 90° (oil hole) | 3.6 | 4.5 | 17.1 | 14.5 |
| 90° to 120° | 3.5 | 2.6 | 15.9 | 12.2 |
| 120° to 150° | 3.5 | 1.4 | 0.9 | 1.4 |
| 150° to 180° | 1.6 | 1.4 | 0.9 | 1.4 |
