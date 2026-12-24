# Twisting vibration of the custom crankshaft: results

Written by `twist.py`; do not edit by hand. Every figure is calculated. The pressures are the uncalibrated average cycles in `tools/cylinder`, and the damping is assumed.

## Checks

| Check | Result |  |
|---|---|---|
| Free turning | The lowest frequency is zero, because the whole train can turn freely | pass |
| Two masses | With only the left shaft flexible, the frequency equals the two-mass formula | pass |
| Rigid shaft | With a shaft 100,000 times stiffer, the rotor's torque is its share of the crank torque by inertia | pass |

## Natural frequencies

The lowest is 1,035 Hz, in which the rotor twists against the crank. The next is 1,968 Hz, in which the clutch basket and the crank move against each other. The gas pressure drives the crank at every multiple of half its speed. A resonance falls where such a multiple meets a natural frequency.

| Pulses in each turn | Speed at which it meets the lowest frequency, rpm |
|---|---|
| 12 | 5,177 |
| 11.5 | 5,402 |
| 11 | 5,648 |
| 10.5 | 5,917 |
| 10 | 6,213 |
| 9.5 | 6,540 |
| 9 | 6,903 |
| 8.5 | 7,309 |
| 8 | 7,766 |
| 7.5 | 8,284 |
| 7 | 8,875 |
| 6.5 | 9,558 |

## Torque between the rotor and the crank

Highest over 2,000 to 9,000 rpm at full throttle, average cycle. The untuned engine and the raised inlet pressure are the two cases in `tools/cylinder`. The torque at the pinion includes the mean torque that goes to the gearbox, before friction is taken off. The rotor's torque leaves out the small mean load of the alternator.

| Engine | Damping | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| untuned | 1% | 201 at 8,250 rpm | 81 at 8,350 rpm |
| untuned | 2% | 155 at 8,250 rpm | 71 at 8,400 rpm |
| untuned | 4% | 132 at 8,150 rpm | 66 at 8,450 rpm |
| raised inlet | 1% | 259 at 8,250 rpm | 106 at 8,350 rpm |
| raised inlet | 2% | 199 at 8,250 rpm | 93 at 8,400 rpm |
| raised inlet | 4% | 170 at 8,300 rpm | 86 at 8,450 rpm |

With a rigid shaft and the raised inlet the rotor's torque would be at most 113 N m. The rest comes from the twisting vibration. The strongest single cycles have 20% more pressure. They are not in these figures.

## What the joint and the shaft can carry

1. The rotor's taper can pass about 216 to 316 N m by friction. That uses the drawn taper, the original's 98 N m on the nut (documented) and an assumed range of friction. The key is not counted, and the model does not draw one.
2. The shear stress at the taper's large end is 148 MPa at 199 N m, with an assumed stress factor of 2 for the keyway and the edge of the rotor's grip. The fatigue factor is 2.0 on an assumed shear fatigue strength of 300 MPa. The target is 1.5 (assumed).

## Where to add inertia

Raised inlet, 2% damping. The design basis asks for up to half as much inertia again, which is 2,488 kg mm² at the crank.

| Change | Lowest frequency, Hz | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| As drawn | 1,035 | 199 at 8,250 rpm | 93 |
| 250 g ring on the rotor at 55 mm radius | 951 | 291 at 8,800 rpm | 92 |
| Half as much again, all on the rotor | 847 | 389 at 7,850 rpm | 99 |
| Half as much again, all on the crank webs | 969 | 170 at 8,950 rpm | 78 |
| Half as much again, all on the clutch side | 763 | 137 at 7,700 rpm | 258 |

## How far the answer moves with the uncertain inputs

Raised inlet, 2% damping.

| Input changed | Lowest frequency, Hz | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| Left shaft 30% softer | 895 | 251 at 8,250 rpm | 100 |
| Left shaft 30% stiffer | 1,140 | 182 at 9,000 rpm | 87 |
| Gear contact 0.3 as stiff | 995 | 189 at 7,950 rpm | 104 |
| Clutch basket twice as heavy | 969 | 188 at 8,900 rpm | 130 |

## Limits

1. The stiffness of the crank webs comes from a formula for engine cranks (Carter's, recalled), and that of the shaft from its drawn diameters. Neither has been checked with a solid model of the crank.
2. The damping is assumed. At a resonance the torque depends directly on it.
3. The rotor and the clutch are drawn stand-ins. The clutch's own cushion springs, the gearbox and the play in the gears are left out.
4. The pressure histories have one value for each crank degree, so the high harmonics that matter here depend on how fast the assumed burn is.
5. The original engine's crank has not been measured, so nothing here applies to it directly.
