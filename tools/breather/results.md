# Crankcase breather

Written by `breather.py`. Every figure is calculated from [`inputs.json`](inputs.json), much of it assumed, and nothing has been built or tested. Pressures are shares of the outside pressure.

## Result

| Question | Result | Limit | Met |
|---|---|---|---|
| Petal's stress against the strip's strength | factor 2.3 | 1.5 or more | yes |
| Petal's first natural frequency against the crank's highest speed | 2.9 times | 2 times or more | yes |
| Petal's fastest landing on its seat | 2.3 m/s | 4 m/s or less | yes |
| Mean pressure in the crank chamber, worn rings | 0.98 of the outside pressure | 1 or less | yes |
| Mean pressure in the side chests, worn rings | within 0.4 kPa of the outside pressure | within 1 kPa | yes |

## Pressure and flow

| Rings | Blow-by, l/min | Speed, rpm | Chamber, lowest to highest | Mean | Pumping loss, W | From the tank's vent, l/min | Through the separator, mean and highest, l/min | Out to the air box, l/min |
|---|---|---|---|---|---|---|---|---|
| Hardly any | 4 | 1,900 | 0.78 to 1.07 | 0.91 | 5 | 5 | 5, 35 | 4 |
| Hardly any | 4 | 5,000 | 0.77 to 1.06 | 0.91 | 5 | 15 | 9, 37 | 4 |
| Hardly any | 4 | 9,000 | 0.76 to 1.05 | 0.90 | 4 | 29 | 13, 34 | 4 |
| New rings | 12.7 | 1,900 | 0.79 to 1.09 | 0.93 | 7 | 5 | 14, 49 | 13 |
| New rings | 12.7 | 5,000 | 0.79 to 1.09 | 0.93 | 7 | 15 | 17, 51 | 13 |
| New rings | 12.7 | 9,000 | 0.78 to 1.07 | 0.92 | 5 | 30 | 22, 50 | 13 |
| Worn rings | 38 | 1,900 | 0.84 to 1.15 | 0.98 | 12 | 6 | 39, 85 | 38 |
| Worn rings | 38 | 5,000 | 0.83 to 1.15 | 0.98 | 11 | 15 | 43, 87 | 38 |
| Worn rings | 38 | 9,000 | 0.83 to 1.14 | 0.97 | 10 | 30 | 47, 87 | 38 |
| A broken ring | 150 | 1,900 | 1.01 to 1.38 | 1.18 | 24 | 6 | 151, 211 | 150 |
| A broken ring | 150 | 5,000 | 1.01 to 1.38 | 1.18 | 24 | 17 | 155, 209 | 150 |
| A broken ring | 150 | 9,000 | 1.00 to 1.38 | 1.18 | 24 | 34 | 159, 207 | 150 |

The blow-by for new and worn rings comes from rules of thumb for diesel engines. With up to 38 l/min, at most 0.3 l/min of the gas in the outlet hose runs backward on average. Halving the time step at 9,000 rpm with worn rings changes the mean pressure from 0.973 to 0.973.

## Valve petal

The petal is Alleima 7C27Mo2 compressor valve strip, 0.15 mm thick, with 16.75 mm of free length and a round end 14.5 mm across over the 12 mm port. The curved stop, 70 mm in radius, limits its tip to 2.0 mm.

| Quantity | Value |
|---|---|
| Natural frequencies, first and second | 438 and 3028 Hz |
| Pressure that lifts the tip by 1 mm | 7.9 kPa |
| Stress at the highest lift in any case, 2.00 mm, bent freely by the gas | 505 MPa |
| Stress lying along the stop | 225 MPa |
| Strength of the strip in bending from zero to a maximum (documented) | 1168 MPa |

| Rings | Speed, rpm | Highest lift of the tip, mm | Fastest landing on the seat, m/s | Speed at the stop, m/s | Share of the time open |
|---|---|---|---|---|---|
| Hardly any | 1,900 | 0.7 | 0.5 | does not reach it | 30% |
| Hardly any | 5,000 | 0.7 | 1.3 | does not reach it | 30% |
| Hardly any | 9,000 | 0.6 | 2.2 | does not reach it | 30% |
| New rings | 1,900 | 0.9 | 0.6 | does not reach it | 34% |
| New rings | 5,000 | 0.9 | 1.4 | does not reach it | 35% |
| New rings | 9,000 | 0.9 | 2.3 | does not reach it | 36% |
| Worn rings | 1,900 | 1.2 | 0.7 | does not reach it | 45% |
| Worn rings | 5,000 | 1.2 | 1.5 | does not reach it | 46% |
| Worn rings | 9,000 | 1.3 | 2.3 | does not reach it | 47% |
| A broken ring | 1,900 | 1.9 | 0.3 | does not reach it | 80% |
| A broken ring | 5,000 | 1.9 | 1.1 | does not reach it | 81% |
| A broken ring | 9,000 | 2.0 | 1.8 | does not reach it | 83% |

The strip was tested in dry air at room temperature, and here it works in oil mist at about 90 °C. The limit for the landing speed is the one that A. Futakawa and K. Namura recommend for the suction valve they tested in 1982 ([Impact Fatigue Behaviour of Flapper Valve Steel](https://core.ac.uk/download/4956087.pdf)). Their valve was of plain carbon steel, struck a stop in air, and its thickness could not be read. For 7C27Mo2 strip, mainly 0.305 mm thick, a paper of 2008 gives an impact strength of 6.6 to 7.4 m/s ([Persson, Mueller and Chai](https://core.ac.uk/download/4957638.pdf)). The first petal drawn, 0.3 mm thick with a flat stop 5 mm away, had a first natural frequency of 876 Hz. It needed 63 kPa for each millimetre of lift, and its stress at that stop would have been about 2,500 MPa.

**Other choices, at 9,000 rpm**

| Change | Chamber with worn rings, lowest to highest | Mean | Highest lift with worn rings, mm | Landing with new and with worn rings, m/s |
|---|---|---|---|---|
| As drawn | 0.83 to 1.14 | 0.97 | 1.3 | 2.3, 2.3 |
| Petal 0.10 mm | 0.82 to 1.13 | 0.96 | 2.1 | 5.5, 6.2 |
| Petal 0.18 mm | 0.84 to 1.15 | 0.99 | 0.9 | 1.4, 1.8 |
| Petal 0.20 mm | 0.85 to 1.17 | 1.00 | 0.7 | 1.1, 1.4 |
| Petal 0.30 mm | 0.90 to 1.23 | 1.05 | 0.4 | 0.3, 0.3 |
| Stop at 1.5 mm | 0.83 to 1.14 | 0.97 | 1.3 | 2.3, 2.3 |
| No drain hole beside the valve | 0.82 to 1.13 | 0.96 | 1.2 | 2.0, 2.3 |
| Half of the separator's holes blocked | 0.83 to 1.15 | 0.98 | 1.3 | 2.2, 2.3 |

## Separator

The plate has 8 holes of 3 mm, with a flat strip 5 mm behind them. The table gives the drop size of which half is caught, by the usual formula for a round jet on a flat plate (Stokes number 0.24, recalled). Larger drops are caught better and smaller ones pass. Finer mist than this goes to the air box and is burned.

| Rings | Speed, rpm | Mean jet speed, m/s | Drop size half caught, µm |
|---|---|---|---|
| New rings | 1,900 | 4.1 | 6.5 |
| New rings | 5,000 | 5.1 | 5.8 |
| New rings | 9,000 | 6.3 | 5.2 |
| Worn rings | 1,900 | 11.6 | 3.9 |
| Worn rings | 5,000 | 12.6 | 3.7 |
| Worn rings | 9,000 | 13.8 | 3.5 |

Behind the strip the gas rises at up to 0.5 m/s on average, which could carry drops up to about 150 µm if they leave the strip again. The caught oil is meant to run off the strip as larger drops. This was not calculated.

## Side chests

Before the two vents were drawn, no gas could enter the side chests. At 9,000 rpm the scavenge pump would have halved the pressure in the alternator chest in about 6 s and in the clutch chest in about 10 s. With a 7 mm vent each, both stay within 0.4 kPa of the outside pressure on average, with up to 38 l/min of blow-by.

## Oil that lies in pockets, cm³

| Space | Upright | Nose up 20° | Nose down 20° | Leant left 15° | Leant right 15° |
|---|---|---|---|---|---|
| Alternator chest | 25 | 42 | 139 | 41 | 58 |
| Clutch chest | 56 | 72 | 264 | 158 | 43 |
| First room | 4 | 7 | 3 | 21 | 1 |
| Second room | 3 | 6 | 2 | 0 | 11 |

These amounts are measured on a 1 mm grid of the model, which closes gaps under about 3 mm, so they are more likely too high than too low. The chests' figures include the cam boxes and chain tunnels above them. Upright, the largest pool is 38 cm³ in the front cam box, where the camshaft picks it up. The next is 14 cm³ on the alternator chest's floor, below the mouth of the drain. The cored pockets in the case drain by themselves when the engine stands upright, so they need no holes of their own.

The amounts are accepted, because the oil stays in the engine and returns when it is upright again. The most that all four spaces hold, 408 cm³ with the nose down 20°, has to be allowed for in the oil tank's lowest level. The tilts are steady ones; braking and acceleration tilt the oil's surface in the same way.
