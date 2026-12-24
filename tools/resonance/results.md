# Natural frequencies of the custom engine on its mounts

Written by `report.py` from the model at version 1798085895-1e16. Every figure is calculated. Nothing has been built or measured. [`README.md`](README.md) gives the method and its limits.

## Frequencies

In Hz. Each of the six frame lugs sits on a spring of the stiffness given, the same in every direction. The first six are mostly the engine moving on its mounts. The last row is the engine hanging free, whose first six are zero.

| Stiffness at each lug, kN/mm | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 71 | 106 | 140 | 141 | 214 | 224 | 437 | 577 | 582 | 914 | 946 | 1017 |
| 10 | 97 | 147 | 191 | 195 | 295 | 307 | 437 | 577 | 582 | 916 | 947 | 1018 |
| 20 | 130 | 200 | 252 | 267 | 397 | 407 | 443 | 577 | 583 | 920 | 948 | 1018 |
| 30 | 152 | 237 | 292 | 317 | 432 | 464 | 487 | 578 | 584 | 923 | 949 | 1018 |
| 50 | 182 | 288 | 343 | 388 | 435 | 546 | 566 | 581 | 592 | 929 | 951 | 1019 |
| 70 | 202 | 324 | 377 | 436 | 438 | 574 | 578 | 615 | 628 | 933 | 952 | 1019 |
| 100 | 223 | 362 | 412 | 437 | 491 | 579 | 582 | 667 | 675 | 938 | 955 | 1020 |
| 200 | 258 | 430 | 439 | 478 | 559 | 582 | 615 | 741 | 759 | 946 | 963 | 1021 |
| 300 | 276 | 438 | 464 | 512 | 567 | 585 | 654 | 767 | 804 | 950 | 970 | 1022 |
| Free | 0 | 0 | 0 | 0 | 0 | 0 | 436 | 577 | 581 | 911 | 946 | 1017 |

The same with the case joint and the covers held only near their screws. The covers' screws are not drawn, so their places are assumed.

| Stiffness at each lug, kN/mm | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 | 150 | 236 | 288 | 316 | 394 | 462 | 473 | 572 | 578 | 866 | 905 | 927 |
| 100 | 217 | 360 | 396 | 405 | 486 | 571 | 578 | 641 | 663 | 875 | 909 | 936 |
| 300 | 264 | 399 | 459 | 500 | 562 | 576 | 640 | 730 | 789 | 882 | 920 | 942 |
| Free | 0 | 0 | 0 | 0 | 0 | 0 | 396 | 571 | 575 | 856 | 902 | 920 |

## Speeds at which the shaking force meets a frequency

The largest part of the shaking force turns once in each turn of the crank, so it meets a frequency of f Hz at 60 f rpm. Gas pulses come at every half multiple of crank speed as well, and those meet all the other frequencies somewhere in the speed range.

| Stiffness at each lug, kN/mm | Lowest frequency, Hz | Speeds below 9,000 rpm, rpm | Lowest frequency with a fifth of the stiffness sideways, Hz |
|---|---|---|---|
| 5 | 71 | 4,270, 6,359, 8,423, 8,488 | 48 |
| 10 | 97 | 5,799, 8,806 | 66 |
| 20 | 130 | 7,773 | 89 |
| 30 | 152 | none | 106 |
| 50 | 182 | none | 131 |
| 70 | 202 | none | 148 |
| 100 | 223 | none | 168 |
| 200 | 258 | none | 209 |
| 300 | 276 | none | 233 |

## Force on the frame lugs

Largest repeated force on one lug, fore and aft and up together, in kN (half the largest change between any two moments of the cycle), with the speed where it comes. Full throttle, raised inlet, average cycle, damping 2% (assumed). The best counterweight is the one that gives the least shaking force at 9,000 rpm (`tools/cranktrain`).

| Stiffness, kN/mm | Counterweight | Upper, to 9,000 rpm | Upper, to 8,000 rpm | Lower rear, to 9,000 rpm | Swingarm pivot, to 9,000 rpm |
|---|---|---|---|---|---|
| 5 | as drawn | 33.5 at 6,350 | 33.5 at 6,350 | 18.5 at 8,450 | 16.9 at 8,450 |
| 10 | as drawn | 64.7 at 8,800 | 11.9 at 8,000 | 24.9 at 8,800 | 8.1 at 8,850 |
| 20 | as drawn | 8.1 at 8,000 | 8.1 at 8,000 | 9.9 at 8,000 | 8.7 at 8,000 |
| 30 | as drawn | 7.7 at 9,000 | 5.9 at 7,150 | 6.0 at 9,000 | 4.6 at 9,000 |
| 50 | as drawn | 9.8 at 8,650 | 4.3 at 6,950 | 3.7 at 8,700 | 2.1 at 8,550 |
| 70 | as drawn | 5.1 at 9,000 | 5.0 at 7,800 | 2.0 at 9,000 | 2.1 at 9,000 |
| 100 | as drawn | 5.7 at 8,700 | 3.1 at 8,000 | 2.2 at 8,700 | 2.1 at 8,700 |
| 200 | as drawn | 3.8 at 9,000 | 3.4 at 7,350 | 2.0 at 9,000 | 2.0 at 9,000 |
| 300 | as drawn | 4.0 at 9,000 | 3.8 at 7,950 | 1.9 at 9,000 | 1.9 at 9,000 |
| 5 | best | 13.2 at 6,350 | 13.2 at 6,350 | 4.9 at 6,350 | 4.8 at 8,450 |
| 10 | best | 24.6 at 8,800 | 5.5 at 5,850 | 8.6 at 8,800 | 5.4 at 8,850 |
| 20 | best | 7.7 at 8,000 | 7.7 at 8,000 | 9.0 at 8,000 | 8.5 at 8,000 |
| 30 | best | 5.7 at 9,000 | 4.8 at 7,100 | 5.0 at 9,000 | 4.6 at 9,000 |
| 50 | best | 8.2 at 8,650 | 3.3 at 6,900 | 3.1 at 8,700 | 1.6 at 8,550 |
| 70 | best | 3.6 at 9,000 | 3.6 at 7,750 | 1.4 at 7,750 | 1.5 at 9,000 |
| 100 | best | 4.0 at 8,700 | 2.2 at 6,200 | 1.6 at 8,700 | 1.7 at 8,750 |
| 200 | best | 2.3 at 9,000 | 2.3 at 7,350 | 1.4 at 9,000 | 1.4 at 9,000 |
| 300 | best | 2.4 at 7,950 | 2.4 at 7,950 | 1.2 at 8,050 | 1.5 at 8,000 |

The upper lugs at chosen speeds with the counterweight as drawn, larger of the two, fore and aft / up, in kN:

| Stiffness, kN/mm | 3,000 rpm | 5,000 rpm | 7,000 rpm | 8,000 rpm | 9,000 rpm |
|---|---|---|---|---|---|
| 5 | 0.3 / 0.7 | 1.2 / 2.3 | 4.0 / 6.8 | 5.7 / 3.3 | 4.5 / 3.2 |
| 10 | 0.4 / 0.7 | 0.9 / 1.5 | 2.1 / 4.3 | 4.7 / 11.0 | 19.9 / 40.3 |
| 20 | 0.6 / 1.3 | 0.8 / 1.8 | 1.7 / 3.1 | 7.6 / 7.2 | 2.9 / 6.0 |
| 30 | 0.4 / 0.8 | 0.5 / 1.3 | 1.9 / 4.3 | 1.8 / 3.9 | 4.8 / 7.3 |
| 50 | 0.3 / 0.7 | 0.8 / 1.9 | 1.6 / 3.8 | 1.6 / 3.6 | 2.0 / 6.3 |
| 70 | 0.4 / 0.9 | 0.6 / 1.7 | 0.8 / 2.3 | 1.5 / 4.0 | 1.9 / 4.8 |
| 100 | 0.3 / 0.7 | 0.5 / 1.3 | 0.6 / 2.2 | 1.0 / 3.0 | 1.6 / 4.6 |
| 200 | 0.3 / 0.7 | 0.5 / 1.6 | 0.7 / 2.6 | 0.7 / 2.9 | 1.0 / 3.7 |
| 300 | 0.2 / 0.7 | 0.4 / 1.4 | 0.7 / 2.7 | 0.9 / 3.7 | 0.9 / 3.9 |

How the assumed damping changes the largest force on an upper lug up to 9,000 rpm, in kN:

| Stiffness, kN/mm | 1% | 2% | 4% |
|---|---|---|---|
| 5 | 66.7 | 33.5 | 16.7 |
| 10 | 129.5 | 64.7 | 32.2 |
| 20 | 14.7 | 8.1 | 6.2 |
| 30 | 9.7 | 7.7 | 6.5 |
| 50 | 16.8 | 9.8 | 6.5 |
| 70 | 7.1 | 5.1 | 4.8 |
| 100 | 8.0 | 5.7 | 4.6 |
| 200 | 4.6 | 3.8 | 3.7 |
| 300 | 4.9 | 4.0 | 3.8 |

## Stress

Repeated stress in MPa (half the largest change of stress between any two moments of the cycle, as a von Mises stress) under the gas and inertia forces, the level that all but 50 mm³ of the part stays below. The second figure is for the same forces applied so slowly that nothing vibrates. The difference is what vibration adds. The shafts' gear and chain forces are not included.

| Lugs, kN/mm | Damping | rpm | Left case | Right case | Front barrel | Front head | Rear head | Clutch cover | Alternator cover |
|---|---|---|---|---|---|---|---|---|---|
| 100 | 2% | 3,000 | 55 / 54 | 32 / 32 | 12 / 12 | 43 / 43 | 43 / 43 | 2 / 2 | 2 / 2 |
| 100 | 2% | 5,000 | 54 / 54 | 31 / 31 | 12 / 12 | 44 / 44 | 44 / 44 | 2 / 2 | 2 / 2 |
| 100 | 2% | 7,000 | 52 / 51 | 31 / 31 | 12 / 12 | 44 / 44 | 43 / 43 | 2 / 2 | 4 / 2 |
| 100 | 2% | 7,650 | 52 / 50 | 30 / 30 | 12 / 12 | 43 / 43 | 43 / 43 | 3 / 2 | 5 / 3 |
| 100 | 2% | 8,750 | 53 / 48 | 48 / 30 | 26 / 12 | 42 / 42 | 42 / 42 | 4 / 3 | 6 / 3 |
| 100 | 2% | 9,000 | 53 / 48 | 40 / 29 | 21 / 12 | 42 / 42 | 42 / 42 | 4 / 3 | 4 / 3 |
| 100 | 1% | 7,650 | 52 / 50 | 30 / 30 | 12 / 12 | 43 / 43 | 43 / 43 | 3 / 2 | 7 / 3 |
| 100 | 1% | 8,750 | 57 / 48 | 62 / 30 | 34 / 12 | 42 / 42 | 42 / 42 | 6 / 3 | 9 / 3 |
| 300 | 2% | 3,000 | 54 / 54 | 32 / 32 | 12 / 12 | 43 / 43 | 43 / 43 | 2 / 2 | 2 / 2 |
| 300 | 2% | 5,000 | 54 / 54 | 31 / 31 | 12 / 12 | 44 / 44 | 44 / 44 | 2 / 2 | 3 / 2 |
| 300 | 2% | 7,000 | 52 / 51 | 31 / 31 | 12 / 12 | 44 / 44 | 43 / 43 | 2 / 2 | 5 / 2 |
| 300 | 2% | 7,650 | 52 / 50 | 30 / 30 | 12 / 12 | 43 / 43 | 43 / 43 | 3 / 2 | 5 / 2 |
| 300 | 2% | 8,750 | 52 / 48 | 30 / 30 | 12 / 12 | 42 / 42 | 42 / 42 | 3 / 2 | 6 / 3 |
| 300 | 2% | 9,000 | 52 / 48 | 30 / 29 | 13 / 12 | 42 / 42 | 42 / 42 | 3 / 2 | 5 / 3 |
| 300 | 1% | 7,650 | 52 / 50 | 30 / 30 | 12 / 12 | 43 / 43 | 43 / 43 | 3 / 2 | 8 / 2 |
| 300 | 1% | 8,750 | 52 / 48 | 30 / 30 | 13 / 12 | 42 / 42 | 42 / 42 | 3 / 2 | 11 / 3 |

## Alternator cover on its own

Written by `cover.py`. Held at its joint face, with the stator and water pump on it.

| End wall, mm | Plate | Joint face held | Mass of the cover, g | Lowest frequency, Hz | Next two, Hz |
|---|---|---|---|---|---|
| 4 | as drawn | all over | 465 | 546 | 588, 590 |
| 4 | as drawn | near assumed screws | 465 | 544 | 587, 589 |
| 4 | 8 mm all over, as before #167 | all over | 603 | 546 | 588, 590 |
| 4 | 8 mm all over, as before #167 | near assumed screws | 603 | 545 | 588, 589 |
| 6 | as drawn | all over | 512 | 794 | 891, 892 |
| 6 | as drawn | near assumed screws | 512 | 787 | 887, 889 |
| 8 | as drawn | all over | 559 | 1032 | 1174, 1176 |
| 8 | as drawn | near assumed screws | 559 | 1017 | 1163, 1169 |
