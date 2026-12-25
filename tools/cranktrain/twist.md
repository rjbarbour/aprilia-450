# Twisting vibration of the custom crankshaft: results

Written by `twist.py`; do not edit by hand. Every figure is calculated. The pressures are the uncalibrated average cycles in `tools/cylinder`, and the damping is assumed.

## Checks

| Check | Result |  |
|---|---|---|
| Free turning | The lowest frequency is zero, because the whole train can turn freely | pass |
| Two masses | With only the left shaft flexible, the frequency equals the two-mass formula | pass |
| Rigid shaft | With a shaft 100,000 times stiffer, the rotor's torque is its share of the crank torque by inertia | pass |

## Natural frequencies

The lowest is 1,024 Hz, in which the rotor twists against the crank. The next is 1,940 Hz, in which the clutch basket and the crank move against each other. The gas pressure drives the crank at every multiple of half its speed. A resonance falls where such a multiple meets a natural frequency.

| Pulses in each turn | Speed at which it meets the lowest frequency, rpm |
|---|---|
| 12 | 5,122 |
| 11.5 | 5,345 |
| 11 | 5,588 |
| 10.5 | 5,854 |
| 10 | 6,146 |
| 9.5 | 6,470 |
| 9 | 6,829 |
| 8.5 | 7,231 |
| 8 | 7,683 |
| 7.5 | 8,195 |
| 7 | 8,781 |
| 6.5 | 9,456 |

## Torque between the rotor and the crank

Highest over 2,000 to 9,000 rpm at full throttle, average cycle. The untuned engine and the raised inlet pressure are the two cases in `tools/cylinder`. The torque at the pinion includes the mean torque that goes to the gearbox, before friction is taken off. The rotor's torque leaves out the small mean load of the alternator.

| Engine | Damping | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| untuned | 1% | 187 at 8,200 rpm | 77 at 8,250 rpm |
| untuned | 2% | 143 at 8,150 rpm | 68 at 8,300 rpm |
| untuned | 4% | 122 at 8,050 rpm | 63 at 8,350 rpm |
| raised inlet | 1% | 242 at 8,200 rpm | 101 at 8,250 rpm |
| raised inlet | 2% | 185 at 8,150 rpm | 89 at 8,300 rpm |
| raised inlet | 4% | 158 at 8,200 rpm | 83 at 8,350 rpm |

With a rigid shaft and the raised inlet the rotor's torque would be at most 105 N m. The rest comes from the twisting vibration. The strongest single cycles have 20% more pressure. They are not in these figures.

## What the joint and the shaft can carry

1. The rotor's taper can pass about 216 to 316 N m by friction. That uses the drawn taper, the original's 98 N m on the nut (documented) and an assumed range of friction. The key is not counted, because it only sets the rotor's position.
2. The shear stress at the taper's large end is 137 MPa at 185 N m, with an assumed stress factor of 2 for the keyway and the edge of the rotor's grip. The fatigue factor is 2.2 on an assumed shear fatigue strength of 300 MPa. The target is 1.5 (assumed).

## The rotor's joint on the strongest cycles

The engine's torque is held to 42 N m, as in `tools/loadcases`, and the pressures are those of the strongest single cycles, 20% above the mean cycle. Speeds from 7,500 to 9,000 rpm, where the resonance is.

| Rotor | Lowest frequency, Hz | Rotor to crank with 1% damping, N m | With 2% damping, N m |
|---|---|---|---|
| As drawn | 1,024 | 300 at 8,200 rpm | 227 at 8,200 rpm |
| Rotor 150 kg mm² lighter | 1,047 | 282 at 8,400 rpm | 216 at 8,400 rpm |
| Rotor 300 kg mm² lighter | 1,073 | 266 at 8,600 rpm | 203 at 8,600 rpm |
| Rotor 500 kg mm² lighter | 1,113 | 241 at 8,900 rpm | 184 at 8,900 rpm |

With 98 N m on the nut the taper passes 216 to 316 N m by friction, and with 120 N m it would pass 264 to 387 N m. The joint should not slip when the lowest of these is above the torque in the table.

## Where to add inertia

Raised inlet, 2% damping. The design basis asks for up to half as much inertia again, which is 2,637 kg mm² at the crank.

| Change | Lowest frequency, Hz | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| As drawn | 1,024 | 185 at 8,150 rpm | 89 |
| 250 g ring on the rotor at 55 mm radius | 938 | 272 at 8,650 rpm | 88 |
| Half as much again, all on the rotor | 827 | 374 at 7,650 rpm | 95 |
| Half as much again, all on the crank webs | 961 | 157 at 8,850 rpm | 76 |
| Half as much again, all on the clutch side | 754 | 130 at 8,650 rpm | 248 |

## How far the answer moves with the uncertain inputs

Raised inlet, 2% damping.

| Input changed | Lowest frequency, Hz | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| Left shaft 30% softer | 885 | 232 at 8,150 rpm | 95 |
| Left shaft 30% stiffer | 1,128 | 171 at 9,000 rpm | 83 |
| Gear contact 0.3 as stiff | 989 | 186 at 9,000 rpm | 102 |
| Clutch basket twice as heavy | 964 | 174 at 8,850 rpm | 125 |

## Limits

1. The stiffness of the crank webs comes from a formula for engine cranks (Carter's, recalled), and that of the shaft from its drawn diameters. Neither has been checked with a solid model of the crank.
2. The damping is assumed. At a resonance the torque depends directly on it.
3. The rotor and the clutch are drawn stand-ins. The clutch's own cushion springs, the gearbox and the play in the gears are left out.
4. The pressure histories have one value for each crank degree, so the high harmonics that matter here depend on how fast the assumed burn is.
5. The original engine's crank has not been measured, so nothing here applies to it directly.
