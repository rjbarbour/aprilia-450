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
| Original RXV 450, 13:1 | 2,000 | 116 (114 to 122) | -21 | -18 | 21°, 3% | 19°, 2% |
| Original RXV 450, 13:1 | 3,000 | 106 (104 to 112) | -11 | -8 | 16°, 1% | 14°, 1% |
| Original RXV 450, 13:1 | 4,000 | 102 (100 to 106) | -7 | -4 | 13°, 1% | 11°, 1% |
| Original RXV 450, 13:1 | 5,000 | 98 (95 to 103) | -3 | -0 | 10°, none | 8°, none |
| Original RXV 450, 13:1 | 6,000 | 96 (94 to 102) | -2 | +2 | 9°, none | 8°, none |
| Original RXV 450, 13:1 | 7,000 | 94 (92 to 102) | +1 | +4 | 8°, none | 8°, none |
| Original RXV 450, 13:1 | 8,000 | 95 (92 to 96) | -0 | +3 | 8°, none | 8°, none |
| Original RXV 450, 13:1 | 9,000 | 90 (86 to 95) | +4 | +8 | 8°, none | 8°, none |
| Original RXV 450, 13:1 | 10,000 | 86 (81 to 91) | +9 | +12 | 8°, none | 8°, none |
| Modified original, 12:1 | 2,000 | 110 (108 to 115) | -15 | -12 | 18°, 1% | 16°, 1% |
| Modified original, 12:1 | 3,000 | 101 (99 to 106) | -6 | -3 | 12°, 1% | 10°, none |
| Modified original, 12:1 | 4,000 | 96 (95 to 100) | -1 | +2 | 9°, none | 8°, none |
| Modified original, 12:1 | 5,000 | 93 (90 to 98) | +2 | +5 | 8°, none | 8°, none |
| Modified original, 12:1 | 6,000 | 92 (89 to 97) | +3 | +6 | 8°, none | 8°, none |
| Modified original, 12:1 | 7,000 | 89 (87 to 97) | +6 | +9 | 8°, none | 8°, none |
| Modified original, 12:1 | 8,000 | 90 (87 to 92) | +5 | +8 | 8°, none | 8°, none |
| Modified original, 12:1 | 9,000 | 86 (82 to 90) | +9 | +12 | 8°, none | 8°, none |
| Modified original, 12:1 | 10,000 | 82 (77 to 86) | +14 | +16 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 2,000 | 105 (104 to 110) | -10 | -7 | 15°, none | 14°, none |
| Custom engine as drawn, 11.3:1 | 3,000 | 97 (95 to 101) | -2 | +1 | 10°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 4,000 | 92 (91 to 96) | +3 | +6 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 5,000 | 89 (86 to 94) | +6 | +9 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 6,000 | 88 (85 to 93) | +7 | +10 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 7,000 | 85 (83 to 92) | +10 | +13 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 8,000 | 85 (82 to 87) | +10 | +13 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 9,000 | 80 (76 to 85) | +15 | +18 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 2,000 | 97 (96 to 102) | -2 | +1 | 14°, none | 14°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 3,000 | 90 (88 to 94) | +5 | +8 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 4,000 | 86 (84 to 89) | +10 | +12 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 5,000 | 82 (79 to 87) | +13 | +16 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 6,000 | 82 (78 to 87) | +13 | +16 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 7,000 | 80 (78 to 88) | +15 | +18 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 8,000 | 81 (78 to 83) | +14 | +17 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 9,000 | 78 (74 to 81) | +18 | +20 | 8°, none | 8°, none |

## Air at 45 °C, full throttle

The octane column is the middle of 6 sets of inputs with half the fuel burned at 8° after top dead centre, and the range in brackets covers all of them. The other columns give the burn centre that makes the most torque without knock on each fuel, and the torque lost against the best of the burn centres tried.

| Engine | rpm | Octane needed at 8° | Margin on 95 | Margin on 98 | 95 RON: burn centre, torque lost | 98 RON: burn centre, torque lost |
|---|---|---|---|---|---|---|
| Original RXV 450, 13:1 | 2,000 | 118 (116 to 124) | -23 | -20 | 23°, 4% | 21°, 2% |
| Original RXV 450, 13:1 | 3,000 | 108 (107 to 113) | -14 | -10 | 17°, 2% | 15°, 1% |
| Original RXV 450, 13:1 | 4,000 | 103 (102 to 108) | -8 | -5 | 14°, 1% | 12°, 1% |
| Original RXV 450, 13:1 | 5,000 | 100 (97 to 105) | -4 | -2 | 11°, 1% | 9°, none |
| Original RXV 450, 13:1 | 6,000 | 98 (95 to 104) | -3 | -0 | 10°, none | 8°, none |
| Original RXV 450, 13:1 | 7,000 | 96 (92 to 104) | -1 | +2 | 9°, none | 8°, none |
| Original RXV 450, 13:1 | 8,000 | 96 (94 to 99) | -1 | +2 | 9°, none | 8°, none |
| Original RXV 450, 13:1 | 9,000 | 93 (90 to 96) | +2 | +5 | 8°, none | 8°, none |
| Original RXV 450, 13:1 | 10,000 | 88 (83 to 94) | +7 | +10 | 8°, none | 8°, none |
| Modified original, 12:1 | 2,000 | 112 (110 to 118) | -17 | -14 | 20°, 2% | 18°, 1% |
| Modified original, 12:1 | 3,000 | 103 (101 to 108) | -8 | -5 | 14°, 1% | 12°, 1% |
| Modified original, 12:1 | 4,000 | 98 (97 to 102) | -3 | -0 | 10°, 1% | 8°, none |
| Modified original, 12:1 | 5,000 | 94 (92 to 99) | +1 | +4 | 8°, none | 8°, none |
| Modified original, 12:1 | 6,000 | 93 (90 to 99) | +2 | +5 | 8°, none | 8°, none |
| Modified original, 12:1 | 7,000 | 91 (88 to 99) | +4 | +7 | 8°, none | 8°, none |
| Modified original, 12:1 | 8,000 | 91 (88 to 94) | +4 | +7 | 8°, none | 8°, none |
| Modified original, 12:1 | 9,000 | 88 (85 to 91) | +7 | +10 | 8°, none | 8°, none |
| Modified original, 12:1 | 10,000 | 83 (78 to 89) | +12 | +15 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 2,000 | 108 (106 to 113) | -12 | -10 | 17°, 1% | 15°, none |
| Custom engine as drawn, 11.3:1 | 3,000 | 99 (97 to 103) | -4 | -1 | 11°, none | 9°, none |
| Custom engine as drawn, 11.3:1 | 4,000 | 94 (93 to 99) | +1 | +4 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 5,000 | 90 (88 to 95) | +5 | +8 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 6,000 | 89 (86 to 94) | +6 | +9 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 7,000 | 87 (85 to 94) | +8 | +11 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 8,000 | 86 (84 to 90) | +9 | +12 | 8°, none | 8°, none |
| Custom engine as drawn, 11.3:1 | 9,000 | 82 (79 to 86) | +13 | +16 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 2,000 | 99 (98 to 104) | -4 | -1 | 11°, none | 9°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 3,000 | 92 (90 to 96) | +3 | +6 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 4,000 | 87 (86 to 91) | +8 | +11 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 5,000 | 84 (81 to 88) | +11 | +14 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 6,000 | 82 (80 to 88) | +12 | +16 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 7,000 | 82 (78 to 89) | +12 | +16 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 8,000 | 83 (80 to 86) | +12 | +15 | 8°, none | 8°, none |
| Custom engine, valve pockets opened out, 10.2:1 | 9,000 | 80 (77 to 83) | +15 | +18 | 8°, none | 8°, none |

## Steady 70 mph

6,676 rpm and 15.9 kW, part throttle, burn centre 8°.

| Engine | Air | Octane needed | Margin on 95 | Margin on 98 |
|---|---|---|---|---|
| Original RXV 450, 13:1 | 25 °C | 70 (65 to 78) | +25 | +28 |
| Original RXV 450, 13:1 | 45 °C | 74 (69 to 82) | +21 | +24 |
| Modified original, 12:1 | 25 °C | 67 (62 to 74) | +28 | +31 |
| Modified original, 12:1 | 45 °C | 71 (66 to 78) | +24 | +27 |
| Custom engine as drawn, 11.3:1 | 25 °C | 64 (60 to 70) | +31 | +34 |
| Custom engine as drawn, 11.3:1 | 45 °C | 67 (64 to 74) | +28 | +31 |
| Custom engine, valve pockets opened out, 10.2:1 | 25 °C | 60 (56 to 68) | +35 | +38 |
| Custom engine, valve pockets opened out, 10.2:1 | 45 °C | 64 (59 to 71) | +31 | +34 |
