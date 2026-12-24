# Twisting vibration of the custom crankshaft: results

Written by `twist.py`; do not edit by hand. Every figure is calculated. The pressures are the uncalibrated average cycles in `tools/cylinder`, and the damping is assumed.

## Checks

| Check | Result |  |
|---|---|---|
| Free turning | The lowest frequency is zero, because the whole train can turn freely | pass |
| Two masses | With only the left shaft flexible, the frequency equals the two-mass formula | pass |
| Rigid shaft | With a shaft 100,000 times stiffer, the rotor's torque is its share of the crank torque by inertia | pass |

## Natural frequencies

The lowest is 1,036 Hz, in which the rotor twists against the crank. The next is 1,972 Hz, in which the clutch basket and the crank move against each other. The gas pressure drives the crank at every multiple of half its speed. A resonance falls where such a multiple meets a natural frequency.

| Pulses in each turn | Speed at which it meets the lowest frequency, rpm |
|---|---|
| 12 | 5,178 |
| 11.5 | 5,403 |
| 11 | 5,649 |
| 10.5 | 5,918 |
| 10 | 6,214 |
| 9.5 | 6,541 |
| 9 | 6,904 |
| 8.5 | 7,310 |
| 8 | 7,767 |
| 7.5 | 8,285 |
| 7 | 8,877 |
| 6.5 | 9,560 |

## Torque between the rotor and the crank

Highest over 2,000 to 9,000 rpm at full throttle, average cycle. The untuned engine and the raised inlet pressure are the two cases in `tools/cylinder`. The torque at the pinion includes the mean torque that goes to the gearbox, before friction is taken off. The rotor's torque leaves out the small mean load of the alternator.

| Engine | Damping | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| untuned | 1% | 194 at 8,250 rpm | 78 at 8,350 rpm |
| untuned | 2% | 150 at 8,250 rpm | 70 at 8,400 rpm |
| untuned | 4% | 129 at 8,150 rpm | 64 at 8,450 rpm |
| raised inlet | 1% | 250 at 8,300 rpm | 103 at 8,350 rpm |
| raised inlet | 2% | 193 at 8,250 rpm | 92 at 8,400 rpm |
| raised inlet | 4% | 165 at 8,150 rpm | 84 at 8,450 rpm |

With a rigid shaft and the raised inlet the rotor's torque would be at most 110 N m. The rest comes from the twisting vibration. The strongest single cycles have 20% more pressure. They are not in these figures.

## What the joint and the shaft can carry

1. The rotor's taper can pass about 216 to 316 N m by friction. That uses the drawn taper, the original's 98 N m on the nut (documented) and an assumed range of friction. The key is not counted, and the model does not draw one.
2. The shear stress at the taper's large end is 143 MPa at 193 N m, with an assumed stress factor of 2 for the keyway and the edge of the rotor's grip. The fatigue factor is 2.1 on an assumed shear fatigue strength of 300 MPa. The target is 1.5 (assumed).

## Where to add inertia

Raised inlet, 2% damping. The design basis asks for up to half as much inertia again, which is 2,488 kg mm² at the crank.

| Change | Lowest frequency, Hz | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| As drawn | 1,036 | 193 at 8,250 rpm | 92 |
| 250 g ring on the rotor at 55 mm radius | 951 | 282 at 8,800 rpm | 90 |
| Half as much again, all on the rotor | 848 | 377 at 7,850 rpm | 97 |
| Half as much again, all on the crank webs | 969 | 165 at 8,950 rpm | 77 |
| Half as much again, all on the clutch side | 764 | 133 at 7,750 rpm | 251 |

## How far the answer moves with the uncertain inputs

Raised inlet, 2% damping.

| Input changed | Lowest frequency, Hz | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| Left shaft 30% softer | 895 | 243 at 8,250 rpm | 98 |
| Left shaft 30% stiffer | 1,140 | 177 at 9,000 rpm | 85 |
| Gear contact 0.3 as stiff | 995 | 183 at 7,950 rpm | 102 |
| Clutch basket twice as heavy | 969 | 183 at 8,900 rpm | 127 |

## Limits

1. The stiffness of the crank webs comes from a formula for engine cranks (Carter's, recalled), and that of the shaft from its drawn diameters. Neither has been checked with a solid model of the crank.
2. The damping is assumed. At a resonance the torque depends directly on it.
3. The rotor and the clutch are drawn stand-ins. The clutch's own cushion springs, the gearbox and the play in the gears are left out.
4. The pressure histories have one value for each crank degree, so the high harmonics that matter here depend on how fast the assumed burn is.
5. The original engine's crank has not been measured, so nothing here applies to it directly.
