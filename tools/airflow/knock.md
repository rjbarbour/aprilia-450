# Knock margin results

Written by `knock.py`. Every figure is calculated. No engine has been measured, and no constant was adjusted to a measurement.

## Comparison with published test-engine results

In each case the test engine was measured to knock lightly on the fuel given, so the octane number that the method asks for should equal the fuel's.

| Case | Compression ratio | Fuel | Method asks for | Difference |
|---|---|---|---|---|
| Iso-octane, research octane test | 7.55 | 100 | 111.9 | +11.9 |
| Gasoline, spark 10, inlet 50 C | 7.47 | 95 | 94.7 | -0.3 |
| Gasoline, spark 10, inlet 80 C | 7.12 | 95 | 96.0 | +1.0 |
| Gasoline, spark 10, inlet 110 C | 6.92 | 95 | 98.1 | +3.1 |
| Gasoline, spark 10, inlet 140 C | 6.7 | 95 | 99.7 | +4.7 |
| Gasoline, spark 30, inlet 50 C | 6.11 | 95 | 98.1 | +3.1 |
| Gasoline, spark 30, inlet 80 C | 5.86 | 95 | 98.4 | +3.4 |
| Gasoline, spark 30, inlet 110 C | 5.5 | 95 | 96.7 | +1.7 |
| Gasoline, spark 30, inlet 140 C | 5.41 | 95 | 98.2 | +3.2 |

The differences run from -0.3 to +11.9. The method asks for too much octane in 8 of 9 cases, so it is more likely to report knock where there is none than to miss it. The test engine ran at 600 and 900 rpm. Nothing here checks the method above that speed.

## Air at 25 °C, full throttle

The octane column is the middle of 6 sets of inputs with half the fuel burned at 8° after top dead centre, and the range in brackets covers all of them. The other columns give the burn centre that makes the most torque without knock on each fuel, and the torque lost against the best of the burn centres tried.

| Engine | rpm | Octane needed at 8° | Margin on 95 | Margin on 98 | 95 RON: burn centre, torque lost | 98 RON: burn centre, torque lost |
|---|---|---|---|---|---|---|
| Original RXV 450, 13:1 | 2,000 | 117 (114 to 121) | -22 | -19 | 22°, 3% | 20°, 2% |
| Original RXV 450, 13:1 | 3,000 | 108 (104 to 111) | -12 | -10 | 16°, 1% | 14°, none |
| Original RXV 450, 13:1 | 4,000 | 103 (100 to 106) | -8 | -5 | 13°, 1% | 11°, 1% |
| Original RXV 450, 13:1 | 5,000 | 100 (95 to 103) | -4 | -2 | 11°, none | 9°, none |
| Original RXV 450, 13:1 | 6,000 | 99 (93 to 102) | -4 | -1 | 11°, none | 9°, none |
| Original RXV 450, 13:1 | 7,000 | 96 (93 to 102) | -1 | +2 | 9°, none | 8°, none |
| Original RXV 450, 13:1 | 8,000 | 96 (93 to 98) | -1 | +2 | 9°, none | 8°, none |
| Original RXV 450, 13:1 | 9,000 | 91 (86 to 95) | +4 | +7 | 8°, none | 8°, none |
| Original RXV 450, 13:1 | 10,000 | 87 (81 to 91) | +8 | +11 | 8°, none | 8°, none |
| Modified original, 12:1 | 2,000 | 111 (108 to 115) | -16 | -13 | 19°, 2% | 17°, 1% |
| Modified original, 12:1 | 3,000 | 102 (98 to 106) | -7 | -4 | 13°, none | 11°, none |
| Modified original, 12:1 | 4,000 | 98 (94 to 100) | -3 | +0 | 10°, none | 8°, none |
| Modified original, 12:1 | 5,000 | 94 (90 to 97) | +1 | +4 | 8°, none | 8°, none |
| Modified original, 12:1 | 6,000 | 94 (88 to 97) | +1 | +4 | 8°, none | 8°, none |
| Modified original, 12:1 | 7,000 | 91 (88 to 97) | +4 | +7 | 8°, none | 8°, none |
| Modified original, 12:1 | 8,000 | 91 (88 to 93) | +4 | +7 | 8°, none | 8°, none |
| Modified original, 12:1 | 9,000 | 86 (81 to 91) | +9 | +12 | 8°, none | 8°, none |
| Modified original, 12:1 | 10,000 | 82 (77 to 86) | +13 | +16 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 2,000 | 107 (104 to 110) | -12 | -9 | 16°, 1% | 14°, none |
| Custom engine as drawn, 11.3:1 | 3,000 | 98 (95 to 101) | -3 | -0 | 10°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 4,000 | 94 (91 to 97) | +1 | +4 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 5,000 | 91 (86 to 94) | +4 | +7 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 6,000 | 90 (85 to 93) | +5 | +8 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 7,000 | 86 (85 to 92) | +9 | +12 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 8,000 | 85 (84 to 87) | +10 | +13 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 9,000 | 80 (76 to 85) | +15 | +18 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 2,000 | 99 (95 to 102) | -4 | -1 | 14°, none | 14°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 3,000 | 90 (88 to 94) | +5 | +8 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 4,000 | 87 (83 to 88) | +8 | +11 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 5,000 | 84 (79 to 87) | +11 | +14 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 6,000 | 84 (78 to 87) | +12 | +14 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 7,000 | 82 (79 to 88) | +13 | +16 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 8,000 | 82 (79 to 84) | +13 | +16 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 9,000 | 78 (74 to 83) | +17 | +20 | 8°, none | 8°, none |

## Air at 45 °C, full throttle

The octane column is the middle of 6 sets of inputs with half the fuel burned at 8° after top dead centre, and the range in brackets covers all of them. The other columns give the burn centre that makes the most torque without knock on each fuel, and the torque lost against the best of the burn centres tried.

| Engine | rpm | Octane needed at 8° | Margin on 95 | Margin on 98 | 95 RON: burn centre, torque lost | 98 RON: burn centre, torque lost |
|---|---|---|---|---|---|---|
| Original RXV 450, 13:1 | 2,000 | 120 (115 to 124) | -25 | -22 | 24°, 4% | 22°, 3% |
| Original RXV 450, 13:1 | 3,000 | 110 (106 to 113) | -15 | -12 | 17°, 2% | 15°, 1% |
| Original RXV 450, 13:1 | 4,000 | 105 (103 to 108) | -10 | -7 | 15°, 2% | 13°, 1% |
| Original RXV 450, 13:1 | 5,000 | 101 (97 to 104) | -6 | -3 | 12°, 1% | 10°, none |
| Original RXV 450, 13:1 | 6,000 | 100 (95 to 104) | -5 | -2 | 12°, 1% | 9°, none |
| Original RXV 450, 13:1 | 7,000 | 98 (92 to 104) | -3 | +0 | 10°, 1% | 8°, none |
| Original RXV 450, 13:1 | 8,000 | 97 (95 to 100) | -2 | +1 | 10°, 1% | 8°, none |
| Original RXV 450, 13:1 | 9,000 | 94 (90 to 98) | +1 | +4 | 8°, none | 8°, none |
| Original RXV 450, 13:1 | 10,000 | 88 (83 to 94) | +7 | +10 | 8°, none | 8°, none |
| Modified original, 12:1 | 2,000 | 114 (109 to 118) | -19 | -16 | 21°, 2% | 19°, 1% |
| Modified original, 12:1 | 3,000 | 104 (101 to 108) | -9 | -6 | 14°, none | 12°, none |
| Modified original, 12:1 | 4,000 | 100 (97 to 102) | -5 | -2 | 11°, 1% | 9°, none |
| Modified original, 12:1 | 5,000 | 96 (92 to 99) | -1 | +2 | 8°, none | 8°, none |
| Modified original, 12:1 | 6,000 | 94 (90 to 99) | +0 | +4 | 8°, none | 8°, none |
| Modified original, 12:1 | 7,000 | 93 (87 to 99) | +2 | +5 | 8°, none | 8°, none |
| Modified original, 12:1 | 8,000 | 92 (90 to 94) | +3 | +6 | 8°, none | 8°, none |
| Modified original, 12:1 | 9,000 | 89 (85 to 93) | +6 | +9 | 8°, none | 8°, none |
| Modified original, 12:1 | 10,000 | 84 (79 to 90) | +12 | +14 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 2,000 | 110 (106 to 113) | -14 | -12 | 18°, 1% | 16°, 1% |
| Custom engine as drawn, 11.3:1 | 3,000 | 100 (97 to 103) | -6 | -2 | 12°, 1% | 10°, none |
| Custom engine as drawn, 11.3:1 | 4,000 | 96 (93 to 99) | -1 | +2 | 9°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 5,000 | 92 (88 to 95) | +3 | +6 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 6,000 | 91 (86 to 94) | +4 | +7 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 7,000 | 88 (84 to 94) | +6 | +10 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 8,000 | 87 (85 to 90) | +8 | +11 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 9,000 | 83 (79 to 87) | +12 | +15 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 2,000 | 101 (98 to 104) | -6 | -3 | 14°, none | 14°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 3,000 | 92 (90 to 96) | +3 | +6 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 4,000 | 88 (86 to 91) | +7 | +10 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 5,000 | 85 (81 to 88) | +10 | +13 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 6,000 | 84 (80 to 88) | +11 | +14 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 7,000 | 84 (78 to 90) | +11 | +14 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 8,000 | 83 (81 to 86) | +12 | +15 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 9,000 | 80 (77 to 85) | +14 | +18 | 8°, none | 8°, none |

## Steady 70 mph

6,676 rpm and 15.9 kW, part throttle, burn centre 8°.

| Engine | Air | Octane needed | Margin on 95 | Margin on 98 |
|---|---|---|---|---|
| Original RXV 450, 13:1 | 25 °C | 71 (66 to 78) | +24 | +27 |
| Original RXV 450, 13:1 | 45 °C | 74 (69 to 82) | +21 | +24 |
| Modified original, 12:1 | 25 °C | 68 (62 to 74) | +27 | +30 |
| Modified original, 12:1 | 45 °C | 71 (66 to 78) | +24 | +27 |
| Custom engine as drawn, 11.3:1 | 25 °C | 64 (60 to 70) | +31 | +34 |
| Custom engine as drawn, 11.3:1 | 45 °C | 68 (64 to 74) | +27 | +30 |
| Custom engine, valve pockets opened out, 10.2:1 | 25 °C | 60 (56 to 67) | +35 | +38 |
| Custom engine, valve pockets opened out, 10.2:1 | 45 °C | 64 (60 to 71) | +31 | +34 |
