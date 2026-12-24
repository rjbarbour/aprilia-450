# Natural frequencies of the custom engine on its mounts

Written by `report.py` from the model at version 1798084603-bdfc and 1798085895-1e16. Every figure is calculated. Nothing has been built or measured. [`README.md`](README.md) gives the method and its limits.

## Frequencies

In Hz. Each of the six frame lugs sits on a spring of the stiffness given, the same in every direction. The first six are mostly the engine moving on its mounts. The last row is the engine hanging free, whose first six are zero.

| Stiffness at each lug, kN/mm | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 71 | 106 | 141 | 143 | 216 | 225 | 443 | 636 | 641 | 942 | 1017 | 1069 |
| 10 | 97 | 147 | 193 | 196 | 297 | 309 | 443 | 636 | 642 | 945 | 1017 | 1071 |
| 20 | 130 | 201 | 255 | 268 | 400 | 411 | 449 | 636 | 642 | 949 | 1018 | 1073 |
| 30 | 152 | 238 | 294 | 319 | 438 | 468 | 492 | 637 | 643 | 954 | 1019 | 1075 |
| 50 | 183 | 290 | 346 | 391 | 441 | 556 | 576 | 638 | 647 | 961 | 1021 | 1076 |
| 70 | 203 | 326 | 381 | 442 | 442 | 607 | 625 | 642 | 656 | 967 | 1022 | 1077 |
| 100 | 224 | 364 | 416 | 443 | 497 | 632 | 639 | 679 | 690 | 974 | 1023 | 1078 |
| 200 | 260 | 433 | 445 | 483 | 587 | 640 | 652 | 752 | 778 | 990 | 1026 | 1080 |
| 300 | 277 | 444 | 469 | 519 | 612 | 642 | 676 | 779 | 826 | 1000 | 1028 | 1081 |
| Free | 0 | 0 | 0 | 0 | 0 | 0 | 442 | 635 | 641 | 940 | 1016 | 1067 |

The same with the case joint and the covers held only near their screws. The covers' screws are not drawn, so their places are assumed.

| Stiffness at each lug, kN/mm | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 | 150 | 238 | 290 | 318 | 398 | 466 | 478 | 631 | 635 | 920 | 937 | 973 |
| 100 | 217 | 363 | 400 | 409 | 491 | 625 | 631 | 653 | 679 | 932 | 941 | 977 |
| 300 | 265 | 403 | 464 | 505 | 603 | 633 | 664 | 742 | 812 | 940 | 953 | 980 |
| Free | 0 | 0 | 0 | 0 | 0 | 0 | 399 | 629 | 633 | 907 | 934 | 969 |

## Speeds at which the shaking force meets a frequency

The largest part of the shaking force turns once in each turn of the crank, so it meets a frequency of f Hz at 60 f rpm. Gas pulses come at every half multiple of crank speed as well, and those meet all the other frequencies somewhere in the speed range.

| Stiffness at each lug, kN/mm | Lowest frequency, Hz | Speeds below 9,000 rpm, rpm | Lowest frequency with a fifth of the stiffness sideways, Hz |
|---|---|---|---|
| 5 | 71 | 4,282, 6,387, 8,466, 8,560 | 48 |
| 10 | 97 | 5,817, 8,846 | 66 |
| 20 | 130 | 7,800 | 90 |
| 30 | 152 | none | 107 |
| 50 | 183 | none | 131 |
| 70 | 203 | none | 149 |
| 100 | 224 | none | 169 |
| 200 | 260 | none | 210 |
| 300 | 277 | none | 234 |

## Force on the frame lugs

Largest repeated force on one lug, fore and aft and up together, in kN, with the speed where it comes. Full throttle, raised inlet, average cycle, damping 2% (assumed). The best counterweight is the one that gives the least shaking force at 9,000 rpm (`tools/cranktrain`).

| Stiffness, kN/mm | Counterweight | Upper, to 9,000 rpm | Upper, to 8,000 rpm | Lower rear, to 9,000 rpm | Swingarm pivot, to 9,000 rpm |
|---|---|---|---|---|---|
| 5 | as drawn | 33.8 at 6,400 | 33.8 at 6,400 | 18.6 at 8,500 | 17.1 at 8,500 |
| 10 | as drawn | 65.4 at 8,850 | 11.5 at 8,000 | 25.3 at 8,850 | 8.5 at 8,900 |
| 20 | as drawn | 10.5 at 8,050 | 10.1 at 8,000 | 10.1 at 8,050 | 9.2 at 8,050 |
| 30 | as drawn | 8.6 at 9,000 | 5.7 at 7,150 | 5.7 at 9,000 | 4.5 at 9,000 |
| 50 | as drawn | 9.6 at 8,700 | 4.4 at 6,950 | 3.8 at 8,750 | 2.2 at 8,600 |
| 70 | as drawn | 5.1 at 7,850 | 5.1 at 7,850 | 2.2 at 9,000 | 2.2 at 9,000 |
| 100 | as drawn | 5.8 at 8,750 | 3.2 at 8,000 | 2.4 at 8,750 | 2.2 at 8,750 |
| 200 | as drawn | 4.0 at 9,000 | 3.6 at 7,400 | 2.1 at 9,000 | 2.0 at 9,000 |
| 300 | as drawn | 4.0 at 9,000 | 4.0 at 8,000 | 2.0 at 8,300 | 2.1 at 9,000 |
| 5 | best | 13.4 at 6,400 | 13.4 at 6,400 | 5.8 at 6,400 | 5.0 at 8,500 |
| 10 | best | 24.9 at 8,850 | 6.1 at 5,900 | 9.8 at 8,900 | 5.6 at 8,900 |
| 20 | best | 9.2 at 8,050 | 9.0 at 8,000 | 9.1 at 8,050 | 8.7 at 8,050 |
| 30 | best | 6.6 at 9,000 | 4.6 at 7,150 | 4.8 at 9,000 | 4.5 at 9,000 |
| 50 | best | 8.0 at 8,700 | 3.3 at 6,950 | 3.2 at 8,750 | 1.6 at 8,600 |
| 70 | best | 3.6 at 7,850 | 3.6 at 7,850 | 1.6 at 7,850 | 1.6 at 9,000 |
| 100 | best | 4.0 at 8,750 | 2.4 at 6,250 | 1.7 at 8,750 | 1.7 at 8,800 |
| 200 | best | 2.5 at 7,400 | 2.5 at 7,400 | 1.4 at 7,800 | 1.4 at 8,700 |
| 300 | best | 2.6 at 8,000 | 2.6 at 8,000 | 1.5 at 8,300 | 1.6 at 8,050 |

The upper lugs at chosen speeds with the counterweight as drawn, larger of the two, fore and aft / up, in kN:

| Stiffness, kN/mm | 3,000 rpm | 5,000 rpm | 7,000 rpm | 8,000 rpm | 9,000 rpm |
|---|---|---|---|---|---|
| 5 | 0.3 / 0.8 | 1.2 / 2.3 | 4.2 / 7.1 | 5.4 / 3.4 | 4.8 / 3.4 |
| 10 | 0.5 / 0.8 | 0.9 / 1.5 | 2.1 / 4.3 | 4.5 / 10.5 | 22.1 / 45.5 |
| 20 | 0.7 / 1.3 | 0.8 / 2.0 | 1.7 / 3.1 | 7.4 / 6.9 | 2.9 / 5.9 |
| 30 | 0.4 / 0.9 | 0.5 / 1.4 | 1.6 / 3.8 | 1.8 / 3.8 | 4.6 / 7.2 |
| 50 | 0.3 / 0.8 | 0.9 / 2.2 | 1.7 / 4.0 | 1.5 / 3.5 | 2.1 / 6.6 |
| 70 | 0.4 / 0.9 | 0.7 / 1.7 | 0.8 / 2.4 | 1.6 / 4.2 | 1.8 / 4.7 |
| 100 | 0.3 / 0.8 | 0.5 / 1.4 | 0.7 / 2.1 | 1.0 / 3.1 | 1.6 / 4.8 |
| 200 | 0.3 / 0.7 | 0.5 / 1.5 | 0.7 / 2.5 | 0.7 / 2.8 | 1.0 / 3.9 |
| 300 | 0.3 / 0.7 | 0.3 / 1.3 | 0.7 / 2.6 | 1.0 / 3.9 | 1.0 / 3.9 |

How the assumed damping changes the largest force on an upper lug up to 9,000 rpm, in kN:

| Stiffness, kN/mm | 1% | 2% | 4% |
|---|---|---|---|
| 5 | 66.8 | 33.8 | 16.9 |
| 10 | 131.0 | 65.4 | 32.5 |
| 20 | 18.2 | 10.5 | 6.5 |
| 30 | 9.6 | 8.6 | 7.2 |
| 50 | 16.4 | 9.6 | 6.4 |
| 70 | 7.2 | 5.1 | 4.8 |
| 100 | 8.2 | 5.8 | 4.7 |
| 200 | 4.9 | 4.0 | 3.8 |
| 300 | 5.4 | 4.0 | 3.8 |

## Stress

Repeated stress in MPa (half the largest change of stress between any two moments of the cycle, as a von Mises stress) under the gas and inertia forces, the level that all but 50 mm³ of the part stays below. The second figure is for the same forces applied so slowly that nothing vibrates. The difference is what vibration adds. The shafts' gear and chain forces are not included.

| Lugs, kN/mm | Damping | rpm | Left case | Right case | Front barrel | Front head | Rear head | Clutch cover | Alternator cover |
|---|---|---|---|---|---|---|---|---|---|
| 100 | 2% | 3,000 | 55 / 55 | 31 / 31 | 14 / 14 | 24 / 24 | 23 / 23 | 2 / 2 | 2 / 2 |
| 100 | 2% | 5,000 | 54 / 54 | 31 / 31 | 14 / 14 | 24 / 24 | 24 / 24 | 2 / 2 | 2 / 2 |
| 100 | 2% | 7,000 | 54 / 52 | 30 / 30 | 14 / 14 | 24 / 24 | 24 / 23 | 2 / 2 | 3 / 2 |
| 100 | 2% | 7,650 | 53 / 50 | 30 / 30 | 14 / 14 | 24 / 24 | 23 / 23 | 2 / 2 | 4 / 3 |
| 100 | 2% | 8,750 | 54 / 49 | 49 / 29 | 26 / 13 | 24 / 23 | 23 / 23 | 5 / 2 | 4 / 3 |
| 100 | 2% | 9,000 | 54 / 49 | 41 / 29 | 22 / 13 | 24 / 23 | 23 / 23 | 4 / 2 | 4 / 3 |
| 100 | 1% | 7,650 | 53 / 50 | 30 / 30 | 14 / 14 | 24 / 24 | 24 / 23 | 3 / 2 | 6 / 3 |
| 100 | 1% | 8,750 | 62 / 49 | 69 / 29 | 39 / 13 | 24 / 23 | 24 / 23 | 7 / 2 | 6 / 3 |
| 300 | 2% | 3,000 | 55 / 55 | 31 / 31 | 14 / 14 | 24 / 24 | 23 / 23 | 2 / 2 | 2 / 2 |
| 300 | 2% | 5,000 | 54 / 54 | 31 / 31 | 14 / 14 | 24 / 24 | 24 / 24 | 2 / 2 | 2 / 2 |
| 300 | 2% | 7,000 | 53 / 52 | 30 / 30 | 14 / 14 | 24 / 24 | 24 / 23 | 2 / 2 | 3 / 2 |
| 300 | 2% | 7,650 | 53 / 50 | 30 / 30 | 14 / 14 | 24 / 24 | 24 / 23 | 3 / 2 | 3 / 2 |
| 300 | 2% | 8,750 | 53 / 49 | 30 / 29 | 14 / 13 | 24 / 23 | 23 / 23 | 3 / 2 | 4 / 3 |
| 300 | 2% | 9,000 | 53 / 49 | 29 / 29 | 14 / 13 | 24 / 23 | 23 / 23 | 3 / 2 | 4 / 3 |
| 300 | 1% | 7,650 | 53 / 50 | 30 / 30 | 14 / 14 | 24 / 24 | 24 / 23 | 3 / 2 | 4 / 2 |
| 300 | 1% | 8,750 | 54 / 49 | 30 / 29 | 14 / 13 | 24 / 23 | 23 / 23 | 3 / 2 | 4 / 3 |

## Alternator cover on its own

Written by `cover.py`. Held at its joint face, with the stator and water pump on it.

| End wall, mm | Plate | Joint face held | Mass of the cover, g | Lowest frequency, Hz | Next two, Hz |
|---|---|---|---|---|---|
| 4 | as drawn | all over | 455 | 551 | 645, 648 |
| 4 | as drawn | near assumed screws | 455 | 549 | 644, 647 |
| 4 | 8 mm all over, as before #167 | all over | 592 | 551 | 646, 648 |
| 4 | 8 mm all over, as before #167 | near assumed screws | 592 | 550 | 645, 648 |
| 6 | as drawn | all over | 501 | 825 | 1010, 1013 |
| 6 | as drawn | near assumed screws | 501 | 817 | 1004, 1009 |
| 8 | as drawn | all over | 548 | 1085 | 1367, 1370 |
| 8 | as drawn | near assumed screws | 548 | 1067 | 1349, 1360 |
