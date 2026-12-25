# Crankcase breather

Written by `breather.py`. Every figure is calculated from [`inputs.json`](inputs.json), much of it assumed, and nothing has been built or tested. Pressures are shares of the outside pressure.

## Result

| Question | Result | Limit | Met |
|---|---|---|---|
| Petal's stress against the strip's strength | factor 1.9 | 1.5 or more | yes |
| Petal's first natural frequency against the crank's highest speed | 3.5 times | 2 times or more | yes |
| Petal's fastest landing on its seat | 2.0 m/s | 4 m/s or less | yes |
| Mean pressure in the crank chamber, worn rings | 0.99 of the outside pressure | 1 or less | yes |
| Mean pressure in the side chests, worn rings | within 0.4 kPa of the outside pressure | within 1 kPa | yes |

## Pressure and flow

| Rings | Blow-by, l/min | Speed, rpm | Chamber, lowest to highest | Mean | Pumping loss, W | From the tank's vent, l/min | Through the separator, mean and highest, l/min | Out to the air box, l/min |
|---|---|---|---|---|---|---|---|---|
| Hardly any | 4 | 1,900 | 0.78 to 1.08 | 0.92 | 5 | 5 | 5, 34 | 4 |
| Hardly any | 4 | 5,000 | 0.78 to 1.07 | 0.92 | 5 | 15 | 9, 38 | 4 |
| Hardly any | 4 | 9,000 | 0.76 to 1.05 | 0.90 | 4 | 29 | 13, 34 | 4 |
| New rings | 12.7 | 1,900 | 0.80 to 1.10 | 0.94 | 7 | 5 | 14, 49 | 13 |
| New rings | 12.7 | 5,000 | 0.80 to 1.09 | 0.94 | 6 | 15 | 17, 50 | 13 |
| New rings | 12.7 | 9,000 | 0.78 to 1.08 | 0.92 | 5 | 30 | 22, 53 | 13 |
| Worn rings | 38 | 1,900 | 0.84 to 1.16 | 0.99 | 12 | 6 | 39, 89 | 38 |
| Worn rings | 38 | 5,000 | 0.84 to 1.15 | 0.99 | 11 | 15 | 43, 91 | 38 |
| Worn rings | 38 | 9,000 | 0.83 to 1.14 | 0.98 | 10 | 30 | 47, 96 | 38 |
| A broken ring | 150 | 1,900 | 0.99 to 1.35 | 1.16 | 28 | 6 | 151, 236 | 150 |
| A broken ring | 150 | 5,000 | 0.98 to 1.35 | 1.16 | 28 | 17 | 155, 232 | 150 |
| A broken ring | 150 | 9,000 | 0.98 to 1.35 | 1.16 | 28 | 33 | 159, 223 | 150 |

The blow-by for new and worn rings comes from rules of thumb for diesel engines. With up to 38 l/min, at most 0.2 l/min of the gas in the outlet hose runs backward on average. Halving the time step at 9,000 rpm with worn rings changes the mean pressure from 0.978 to 0.978.

## Valve petal

The petal is Alleima 7C27Mo2 compressor valve strip, 0.178 mm thick, with 16.75 mm of free length and a round end 14.5 mm across over the 12 mm port. The curved stop, 70 mm in radius, limits its tip to 2.0 mm.

| Quantity | Value |
|---|---|
| Natural frequencies, first and second | 519 and 3593 Hz |
| Pressure that lifts the tip by 1 mm | 13.2 kPa |
| Stress at the highest lift in any case, 2.02 mm, bent freely by the gas | 605 MPa |
| Stress lying along the stop | 267 MPa |
| Strength of the strip in bending from zero to a maximum (documented) | 1168 MPa |

| Rings | Speed, rpm | Highest lift of the tip, mm | Fastest landing on the seat, m/s | Speed at the stop, m/s | Share of the time open |
|---|---|---|---|---|---|
| Hardly any | 1,900 | 0.6 | 0.3 | does not reach it | 31% |
| Hardly any | 5,000 | 0.7 | 1.0 | does not reach it | 31% |
| Hardly any | 9,000 | 0.6 | 1.9 | does not reach it | 28% |
| New rings | 1,900 | 0.8 | 0.3 | does not reach it | 36% |
| New rings | 5,000 | 0.8 | 0.9 | does not reach it | 36% |
| New rings | 9,000 | 0.9 | 2.0 | does not reach it | 34% |
| Worn rings | 1,900 | 1.1 | 0.2 | does not reach it | 45% |
| Worn rings | 5,000 | 1.2 | 1.0 | does not reach it | 46% |
| Worn rings | 9,000 | 1.5 | 0.2 | does not reach it | 42% |
| A broken ring | 1,900 | 1.9 | 0.1 | does not reach it | 72% |
| A broken ring | 5,000 | 2.0 | 0.4 | does not reach it | 71% |
| A broken ring | 9,000 | 2.0 | 1.2 | 1.0 | 73% |

The strip was tested in dry air at room temperature, and here it works in oil mist at about 90 °C. The limit for the landing speed is the one that A. Futakawa and K. Namura recommend for the suction valve they tested in 1982 ([Impact Fatigue Behaviour of Flapper Valve Steel](https://core.ac.uk/download/4956087.pdf)). Their valve was of plain carbon steel, struck a stop in air, and its thickness could not be read. For 7C27Mo2 strip, mainly 0.305 mm thick, a paper of 2008 gives an impact strength of 6.6 to 7.4 m/s ([Persson, Mueller and Chai](https://core.ac.uk/download/4957638.pdf)). The first petal drawn, 0.3 mm thick with a flat stop 5 mm away, had a first natural frequency of 876 Hz. It needed 63 kPa for each millimetre of lift, and its stress at that stop would have been about 2,500 MPa.

**Other choices, at 9,000 rpm**

| Change | Chamber with worn rings, lowest to highest | Mean | Highest lift with worn rings, mm | Landing with new and with worn rings, m/s |
|---|---|---|---|---|
| As drawn | 0.83 to 1.14 | 0.98 | 1.5 | 2.0, 0.2 |
| Petal 0.10 mm | 0.82 to 1.13 | 0.97 | 2.2 | 2.2, 2.5 |
| Petal 0.15 mm | 0.83 to 1.14 | 0.97 | 2.1 | 3.6, 2.7 |
| Petal 0.20 mm | 0.84 to 1.16 | 0.99 | 1.1 | 1.0, 1.3 |
| Petal 0.30 mm | 0.90 to 1.23 | 1.05 | 0.4 | 0.3, 0.2 |
| Stop at 1.5 mm | 0.83 to 1.14 | 0.98 | 1.5 | 2.0, 0.2 |
| No drain hole beside the valve | 0.83 to 1.13 | 0.97 | 1.4 | 1.5, 1.2 |
| Half of the separator's holes blocked | 0.84 to 1.15 | 0.98 | 1.5 | 2.0, 0.3 |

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
| Alternator chest | 25 | 41 | 137 | 41 | 58 |
| Clutch chest | 50 | 72 | 159 | 108 | 43 |
| First room | 4 | 7 | 3 | 21 | 1 |
| Second room | 3 | 6 | 2 | 0 | 11 |

These amounts are measured on a 1 mm grid of the model, which closes gaps under about 3 mm, so they are more likely too high than too low. The chests' figures include the cam boxes and chain tunnels above them. Upright, the largest pool is 32 cm³ in the front cam box, where the camshaft picks it up. The next is 14 cm³ on the alternator chest's floor, below the mouth of the drain. The cored pockets in the case drain by themselves when the engine stands upright, so they need no holes of their own.

The amounts are accepted, because the oil stays in the engine and returns when it is upright again. The most that all four spaces hold, 301 cm³ with the nose down 20°, has to be allowed for in the oil tank's lowest level. The tilts are steady ones; braking and acceleration tilt the oil's surface in the same way.
