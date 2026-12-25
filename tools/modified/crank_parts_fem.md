# Stress in the piston and the rod of the modified engine

Written by `crank_parts_fem.py`; do not edit by hand. Every figure is calculated, from uncalibrated pressures and mostly assumed inputs (`crank-parts-inputs.json`). The shapes are those drawn in `model/original`, most of them assumed. Nothing has been built or tested.

The target for a fatigue factor is 1.5 (assumed). The original engine is worked out the same way, on the same assumed shape and alloy, as a yardstick.

## Piston

Half the piston, with a 3 mm radius where the bosses meet the crown (assumed; the model draws a sharp corner). The pin is a beam that presses on 4 lengths of each boss, and the sum works out how the load divides between them. The alloy is forged 2618-T6 (assumed), with its documented fatigue strength when hot. The metal is at 200 °C round the pin and 280 °C at the crown (assumed). The mean stress is set against the yield strength left after long heating. The stress from uneven heating is left out. Places that stay squeezed through the whole cycle are left out, because a crack should not open there. The trial shape has bosses of 12.5 mm radius round the pin in place of 11, which widen from 25 to 42 mm where they meet the crown, with a 4 mm radius on the inner face. It is not drawn in the model.

| Piston | Mass, g | Cycle | Worst speed and curve | Lowest factor in the pin bore | Lowest factor elsewhere | Pin bore, strength as forged | Elsewhere, strength as forged |
|---|---|---|---|---|---|---|---|
| Original, 13:1 | 156 | average | 11,500, upper | 0.77 | 0.27 | 0.80 | 0.27 |
| Original, 13:1 | 156 | strongest | 11,500, upper | 0.64 | 0.23 | 0.64 | 0.23 |
| Modified, 12:1 | 152 | average | 7,000, upper | 0.78 | 0.28 | 0.83 | 0.28 |
| Modified, 12:1 | 152 | strongest | 7,000, upper | 0.65 | 0.23 | 0.69 | 0.23 |
| Modified, 12:1, trial shape | 166 | average | 7,000, upper | 0.80 | 0.55 | 0.80 | 0.71 |
| Modified, 12:1, trial shape | 166 | strongest | 7,000, upper | 0.65 | 0.45 | 0.65 | 0.58 |

Where the average cycle gives the lowest factors. Places are mm from the middle of the pin: along the pin, across it and up towards the crown.

| Piston | Zone | Place | Factor | Highest pull at firing, MPa | Highest squeeze at firing, MPa | Temperature, °C |
|---|---|---|---|---|---|---|
| Original, 13:1 | pin bore | [11.9, 8.0, -0.8] | 0.77 | 3 | -33 | 200 |
| Original, 13:1 | pin bore | [11.9, -7.7, -2.1] | 0.78 | 6 | -23 | 200 |
| Original, 13:1 | pin bore | [13.9, 0.0, 8.0] | 0.80 | -59 | -222 | 200 |
| Original, 13:1 | elsewhere | [10.6, -11.1, 9.5] | 0.27 | -0 | -446 | 210 |
| Original, 13:1 | elsewhere | [10.5, 11.2, 9.8] | 0.28 | -3 | -446 | 212 |
| Original, 13:1 | elsewhere | [14.6, -12.1, 11.0] | 0.39 | -0 | -316 | 220 |
| Modified, 12:1 | pin bore | [10.7, 5.3, 6.0] | 0.78 | 151 | -159 | 200 |
| Modified, 12:1 | pin bore | [10.7, -5.3, 6.0] | 0.78 | 151 | -161 | 200 |
| Modified, 12:1 | pin bore | [13.9, 0.0, 8.0] | 0.85 | -84 | -233 | 200 |
| Modified, 12:1 | elsewhere | [10.5, -11.2, 9.8] | 0.28 | 1 | -518 | 212 |
| Modified, 12:1 | elsewhere | [10.5, 11.2, 9.8] | 0.28 | -4 | -514 | 212 |
| Modified, 12:1 | elsewhere | [14.6, -12.1, 11.0] | 0.38 | -5 | -371 | 220 |
| Modified, 12:1, trial shape | pin bore | [13.9, -0.2, 8.0] | 0.80 | -109 | -235 | 200 |
| Modified, 12:1, trial shape | pin bore | [10.7, -2.9, 7.5] | 0.85 | -23 | -217 | 200 |
| Modified, 12:1, trial shape | pin bore | [10.7, 2.9, 7.5] | 0.88 | -19 | -212 | 200 |
| Modified, 12:1, trial shape | elsewhere | [11.5, 0.4, 19.0] | 0.55 | 129 | -8 | 274 |
| Modified, 12:1, trial shape | elsewhere | [7.7, -2.5, 19.0] | 0.59 | 118 | -8 | 274 |
| Modified, 12:1, trial shape | elsewhere | [8.1, 3.2, 19.0] | 0.60 | 117 | -8 | 274 |

## Piston pin

Bending at the middle of the pin with the load where the piston sum puts it. The last column is the share of a boss's load on each length, from the rod outwards.

| Piston | Cycle | Bending, MPa | Fatigue factor | Share of the load |
|---|---|---|---|---|
| Original, 13:1 | average | 442 | 1.60 | 60%, 23%, 11%, 6% |
| Original, 13:1 | strongest | 551 | 1.31 | 60%, 23%, 11%, 6% |
| Modified, 12:1 | average | 501 | 1.52 | 58%, 23%, 10%, 9% |
| Modified, 12:1 | strongest | 610 | 1.26 | 58%, 23%, 10%, 9% |
| Modified, 12:1, trial shape | average | 483 | 1.57 | 60%, 26%, 5%, 8% |
| Modified, 12:1, trial shape | strongest | 588 | 1.30 | 60%, 26%, 5%, 8% |

## Rod

Half the original rod with its cap as one piece, over the whole cycle, by the method of `tools/strength/crank/rod.py`. The outline is assumed. The steel is taken at 350 MPa reversed fatigue strength and 900 MPa tensile strength (assumed). The screws' clamp is left out.

| Engine | Cycle | Lowest factor, small end and shank | Lowest factor, big end above the joint | Lowest factor, cap and joint |
|---|---|---|---|---|
| Original, 13:1 | average | 1.20 (11,500 rpm, upper) | 0.82 (11,500 rpm, upper) | 0.61 (11,500 rpm, upper) |
| Original, 13:1 | strongest | 1.17 (11,500 rpm, upper) | 0.77 (11,500 rpm, upper) | 0.54 (11,500 rpm, upper) |
| Modified, 12:1 | average | 1.55 (10,000 rpm, upper) | 1.02 (10,000 rpm, upper) | 0.71 (10,000 rpm, upper) |
| Modified, 12:1 | strongest | 1.47 (7,000 rpm, upper) | 0.91 (10,000 rpm, upper) | 0.62 (10,000 rpm, upper) |
| Modified, piston 15% heavier | average | 1.39 (10,000 rpm, upper) | 0.97 (10,000 rpm, upper) | 0.71 (10,000 rpm, upper) |
| Modified, piston 15% heavier | strongest | 1.36 (10,000 rpm, upper) | 0.90 (10,000 rpm, upper) | 0.62 (10,000 rpm, upper) |
