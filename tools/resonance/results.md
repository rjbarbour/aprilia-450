# Natural frequencies of the custom engine on its mounts

Written by `report.py` from the model at version 1798177608-8e28. Every figure is calculated. Nothing has been built or measured. [`README.md`](README.md) gives the method and its limits.

## Frequencies

In Hz. Each of the six frame lugs sits on a spring of the stiffness given, the same in every direction. The first six are mostly the engine moving on its mounts. The last row is the engine hanging free, whose first six are zero.

| Stiffness at each lug, kN/mm | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 70 | 103 | 137 | 138 | 209 | 217 | 425 | 581 | 592 | 915 | 952 | 1019 |
| 10 | 94 | 142 | 187 | 190 | 287 | 297 | 426 | 581 | 592 | 917 | 952 | 1022 |
| 20 | 126 | 194 | 247 | 260 | 385 | 393 | 432 | 582 | 593 | 921 | 953 | 1026 |
| 30 | 147 | 231 | 286 | 308 | 420 | 449 | 472 | 583 | 594 | 924 | 953 | 1030 |
| 50 | 177 | 281 | 336 | 377 | 424 | 530 | 549 | 587 | 600 | 930 | 953 | 1035 |
| 70 | 196 | 317 | 369 | 424 | 425 | 570 | 579 | 606 | 619 | 935 | 953 | 1038 |
| 100 | 217 | 355 | 403 | 425 | 473 | 584 | 585 | 653 | 658 | 941 | 954 | 1041 |
| 200 | 253 | 422 | 428 | 464 | 545 | 591 | 606 | 721 | 749 | 951 | 960 | 1046 |
| 300 | 271 | 428 | 456 | 496 | 561 | 594 | 634 | 746 | 797 | 953 | 969 | 1048 |
| Free | 0 | 0 | 0 | 0 | 0 | 0 | 425 | 581 | 591 | 913 | 952 | 1016 |

The same with the case joint and the covers held only near their screws. The covers' screws are not drawn, so their places are assumed.

| Stiffness at each lug, kN/mm | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 | 145 | 230 | 282 | 307 | 392 | 447 | 461 | 579 | 593 | 729 | 902 | 950 |
| 100 | 211 | 353 | 394 | 396 | 467 | 580 | 582 | 632 | 651 | 729 | 918 | 951 |
| 300 | 260 | 398 | 450 | 484 | 555 | 590 | 623 | 713 | 732 | 787 | 939 | 953 |
| Free | 0 | 0 | 0 | 0 | 0 | 0 | 395 | 576 | 589 | 728 | 890 | 950 |

## Speeds at which the shaking force meets a frequency

The largest part of the shaking force turns once in each turn of the crank, so it meets a frequency of f Hz at 60 f rpm. Gas pulses come at every half multiple of crank speed as well, and those meet all the other frequencies somewhere in the speed range.

| Stiffness at each lug, kN/mm | Lowest frequency, Hz | Speeds below 9,000 rpm, rpm | Lowest frequency with a fifth of the stiffness sideways, Hz |
|---|---|---|---|
| 5 | 70 | 4,191, 6,170, 8,195, 8,304 | 47 |
| 10 | 94 | 5,639, 8,542 | 64 |
| 20 | 126 | 7,532 | 87 |
| 30 | 147 | 8,829 | 104 |
| 50 | 177 | none | 127 |
| 70 | 196 | none | 145 |
| 100 | 217 | none | 164 |
| 200 | 253 | none | 205 |
| 300 | 271 | none | 228 |

## Force on the frame lugs

Largest repeated force on one lug, fore and aft and up together, in kN (half the largest change between any two moments of the cycle), with the speed where it comes. Full throttle, raised inlet, average cycle, damping 2% (assumed). The best counterweight is the one that gives the least shaking force at 9,000 rpm (`tools/cranktrain`).

| Stiffness, kN/mm | Counterweight | Upper, to 9,000 rpm | Upper, to 8,000 rpm | Lower rear, to 9,000 rpm | Swingarm pivot, to 9,000 rpm |
|---|---|---|---|---|---|
| 5 | as drawn | 14.2 at 6,150 | 14.2 at 6,150 | 5.5 at 6,150 | 4.3 at 8,200 |
| 10 | as drawn | 27.4 at 8,550 | 7.4 at 8,000 | 9.9 at 8,550 | 5.8 at 8,600 |
| 20 | as drawn | 7.8 at 7,750 | 7.8 at 7,750 | 8.7 at 7,800 | 8.3 at 7,800 |
| 30 | as drawn | 6.8 at 9,000 | 4.1 at 6,950 | 7.5 at 9,000 | 7.3 at 9,000 |
| 50 | as drawn | 7.4 at 8,450 | 3.4 at 6,750 | 3.0 at 8,500 | 1.7 at 9,000 |
| 70 | as drawn | 4.3 at 9,000 | 3.7 at 7,600 | 1.6 at 9,000 | 1.5 at 9,000 |
| 100 | as drawn | 4.1 at 8,550 | 2.6 at 6,050 | 1.7 at 8,550 | 1.6 at 8,750 |
| 200 | as drawn | 2.7 at 7,250 | 2.7 at 7,250 | 1.6 at 9,000 | 1.4 at 9,000 |
| 300 | as drawn | 2.8 at 9,000 | 2.8 at 7,800 | 1.4 at 8,050 | 1.6 at 7,900 |
| 5 | best | 12.8 at 6,150 | 12.8 at 6,150 | 4.8 at 6,150 | 4.7 at 8,200 |
| 10 | best | 24.4 at 8,550 | 6.6 at 8,000 | 8.6 at 8,550 | 5.6 at 8,600 |
| 20 | best | 7.9 at 7,750 | 7.9 at 7,750 | 8.7 at 7,800 | 8.4 at 7,800 |
| 30 | best | 6.9 at 9,000 | 4.0 at 6,950 | 7.4 at 9,000 | 7.4 at 9,000 |
| 50 | best | 7.3 at 8,450 | 3.3 at 6,750 | 2.9 at 8,500 | 1.7 at 9,000 |
| 70 | best | 4.2 at 9,000 | 3.6 at 7,600 | 1.5 at 9,000 | 1.6 at 9,000 |
| 100 | best | 4.0 at 8,500 | 2.6 at 6,050 | 1.7 at 8,550 | 1.7 at 8,750 |
| 200 | best | 2.7 at 7,250 | 2.7 at 7,250 | 1.6 at 9,000 | 1.5 at 9,000 |
| 300 | best | 2.7 at 9,000 | 2.7 at 7,800 | 1.4 at 8,050 | 1.6 at 7,900 |

The upper lugs at chosen speeds with the counterweight as drawn, larger of the two, fore and aft / up, in kN:

| Stiffness, kN/mm | 3,000 rpm | 5,000 rpm | 7,000 rpm | 8,000 rpm | 9,000 rpm |
|---|---|---|---|---|---|
| 5 | 0.5 / 1.0 | 1.1 / 1.3 | 1.6 / 2.3 | 3.1 / 1.6 | 0.6 / 1.2 |
| 10 | 0.5 / 0.7 | 1.0 / 1.0 | 1.5 / 2.3 | 3.2 / 6.8 | 5.2 / 9.2 |
| 20 | 0.5 / 0.9 | 0.6 / 1.1 | 1.7 / 2.1 | 4.8 / 3.8 | 2.1 / 3.2 |
| 30 | 0.5 / 0.9 | 0.5 / 1.0 | 1.2 / 3.6 | 1.6 / 2.4 | 6.6 / 5.5 |
| 50 | 0.4 / 0.7 | 0.6 / 1.2 | 1.0 / 2.1 | 1.4 / 2.9 | 1.2 / 3.7 |
| 70 | 0.4 / 0.7 | 0.5 / 1.1 | 0.6 / 1.5 | 1.1 / 2.4 | 1.8 / 3.9 |
| 100 | 0.4 / 0.7 | 0.5 / 1.0 | 0.7 / 1.6 | 0.8 / 2.1 | 1.2 / 2.9 |
| 200 | 0.4 / 0.7 | 0.6 / 1.5 | 0.7 / 2.0 | 0.6 / 1.9 | 0.8 / 2.4 |
| 300 | 0.3 / 0.6 | 0.5 / 1.1 | 0.5 / 1.6 | 0.7 / 2.2 | 1.0 / 2.7 |

How the assumed damping changes the largest force on an upper lug up to 9,000 rpm, in kN:

| Stiffness, kN/mm | 1% | 2% | 4% |
|---|---|---|---|
| 5 | 27.4 | 14.2 | 7.3 |
| 10 | 54.5 | 27.4 | 13.7 |
| 20 | 14.7 | 7.8 | 4.2 |
| 30 | 10.7 | 6.8 | 4.6 |
| 50 | 13.3 | 7.4 | 4.5 |
| 70 | 6.1 | 4.3 | 3.8 |
| 100 | 6.4 | 4.1 | 3.0 |
| 200 | 4.1 | 2.7 | 2.4 |
| 300 | 4.3 | 2.8 | 2.5 |

## Stress

Repeated stress in MPa (half the largest change of stress between any two moments of the cycle, as a von Mises stress) under the gas and inertia forces, the level that all but 50 mm³ of the part stays below. The second figure is for the same forces applied so slowly that nothing vibrates. The difference is what vibration adds. The shafts' gear and chain forces are not included.

| Lugs, kN/mm | Damping | rpm | Left case | Right case | Front barrel | Front head | Rear head | Clutch cover | Alternator cover |
|---|---|---|---|---|---|---|---|---|---|
| 100 | 2% | 3,000 | 66 / 66 | 53 / 53 | 13 / 13 | 43 / 43 | 40 / 40 | 2 / 2 | 2 / 2 |
| 100 | 2% | 5,000 | 68 / 66 | 53 / 53 | 13 / 13 | 44 / 44 | 41 / 41 | 2 / 2 | 4 / 2 |
| 100 | 2% | 7,000 | 69 / 65 | 52 / 52 | 13 / 13 | 43 / 43 | 40 / 40 | 2 / 2 | 6 / 2 |
| 100 | 2% | 7,650 | 68 / 64 | 51 / 51 | 13 / 13 | 43 / 43 | 40 / 40 | 2 / 2 | 7 / 2 |
| 100 | 2% | 8,750 | 71 / 63 | 49 / 49 | 14 / 13 | 42 / 42 | 39 / 39 | 3 / 2 | 7 / 3 |
| 100 | 2% | 9,000 | 70 / 63 | 49 / 49 | 14 / 13 | 42 / 42 | 39 / 39 | 3 / 2 | 5 / 3 |
| 100 | 1% | 7,650 | 68 / 64 | 51 / 51 | 13 / 13 | 43 / 43 | 40 / 40 | 2 / 2 | 8 / 2 |
| 100 | 1% | 8,750 | 72 / 63 | 49 / 49 | 15 / 13 | 42 / 42 | 39 / 39 | 3 / 2 | 12 / 3 |
| 300 | 2% | 3,000 | 66 / 66 | 53 / 53 | 13 / 13 | 43 / 43 | 40 / 40 | 2 / 2 | 2 / 2 |
| 300 | 2% | 5,000 | 67 / 66 | 53 / 53 | 13 / 13 | 44 / 44 | 41 / 41 | 2 / 2 | 3 / 2 |
| 300 | 2% | 7,000 | 69 / 65 | 52 / 52 | 13 / 13 | 43 / 43 | 40 / 40 | 2 / 2 | 4 / 2 |
| 300 | 2% | 7,650 | 68 / 64 | 51 / 51 | 14 / 13 | 43 / 43 | 40 / 40 | 3 / 2 | 5 / 2 |
| 300 | 2% | 8,750 | 68 / 63 | 49 / 49 | 13 / 13 | 42 / 42 | 39 / 39 | 3 / 2 | 5 / 2 |
| 300 | 2% | 9,000 | 68 / 63 | 49 / 49 | 14 / 13 | 42 / 42 | 39 / 39 | 3 / 2 | 5 / 2 |
| 300 | 1% | 7,650 | 68 / 64 | 51 / 51 | 15 / 13 | 43 / 43 | 40 / 40 | 3 / 2 | 6 / 2 |
| 300 | 1% | 8,750 | 69 / 63 | 49 / 49 | 13 / 13 | 42 / 42 | 39 / 39 | 3 / 2 | 6 / 2 |

## Alternator cover on its own

Written by `cover.py`. Held at its joint face, with the stator and water pump on it.

| End wall, mm | Plate | Joint face held | Mass of the cover, g | Lowest frequency, Hz | Next two, Hz |
|---|---|---|---|---|---|
| 4 | as drawn | all over | 464 | 576 | 620, 624 |
| 4 | as drawn | near assumed screws | 464 | 572 | 618, 623 |
| 4 | 8 mm all over, as before #167 | all over | 597 | 576 | 620, 624 |
| 4 | 8 mm all over, as before #167 | near assumed screws | 597 | 575 | 620, 623 |
| 6 | as drawn | all over | 509 | 826 | 931, 938 |
| 6 | as drawn | near assumed screws | 509 | 817 | 925, 934 |
| 8 | as drawn | all over | 554 | 1068 | 1222, 1232 |
| 8 | as drawn | near assumed screws | 554 | 1047 | 1208, 1223 |
