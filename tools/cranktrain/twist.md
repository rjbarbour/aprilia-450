# Twisting vibration of the custom crankshaft: results

Written by `twist.py`; do not edit by hand. Every figure is calculated. The pressures are the uncalibrated average cycles in `tools/cylinder`, and the damping is assumed.

## Checks

| Check | Result |  |
|---|---|---|
| Free turning | The lowest frequency is zero, because the whole train can turn freely | pass |
| Two masses | With only the left shaft flexible, the frequency equals the two-mass formula | pass |
| Rigid shaft | With a shaft 100,000 times stiffer, the rotor's torque is its share of the crank torque by inertia | pass |

## Natural frequencies

The lowest is 1,035 Hz, in which the rotor twists against the crank. The next is 1,971 Hz, in which the clutch basket and the crank move against each other. The gas pressure drives the crank at every multiple of half its speed. A resonance falls where such a multiple meets a natural frequency.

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
| 7.5 | 8,283 |
| 7 | 8,875 |
| 6.5 | 9,558 |

## Torque between the rotor and the crank

Highest over 2,000 to 9,000 rpm at full throttle, average cycle. The untuned engine and the raised inlet pressure are the two cases in `tools/cylinder`. The torque at the pinion includes the mean torque that goes to the gearbox, before friction is taken off. The rotor's torque leaves out the small mean load of the alternator.

| Engine | Damping | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| untuned | 1% | 191 at 8,250 rpm | 75 at 8,350 rpm |
| untuned | 2% | 147 at 8,250 rpm | 68 at 8,400 rpm |
| untuned | 4% | 125 at 8,150 rpm | 63 at 8,450 rpm |
| raised inlet | 1% | 246 at 8,250 rpm | 99 at 8,350 rpm |
| raised inlet | 2% | 189 at 8,250 rpm | 89 at 8,400 rpm |
| raised inlet | 4% | 161 at 8,150 rpm | 82 at 8,450 rpm |

With a rigid shaft and the raised inlet the rotor's torque would be at most 105 N m. The rest comes from the twisting vibration. The strongest single cycles have 20% more pressure. They are not in these figures.

## What the joint and the shaft can carry

1. The rotor's taper can pass about 342 to 501 N m by friction. That uses the drawn taper, 200 N m on an M18 nut (chosen, decision D-52) and an assumed range of friction. The key is not counted, because it only sets the rotor's position.
2. The shear stress at the taper's large end is 141 MPa at 189 N m, with an assumed stress factor of 2 for the keyway and the edge of the rotor's grip. The fatigue factor is 2.1 on an assumed shear fatigue strength of 300 MPa. The target is 1.5 (assumed).
3. The nut pulls the crank's thread with 56 to 69 kN. At the highest pull and the lowest friction the taper presses on the hub with 225 MPa. The stress at the hub's bore is then 635 MPa (von Mises, a plain ring of 18 mm outer radius), against a yield strength of 800 MPa (recalled): a factor of 1.26. The key slot is left out.

## The rotor's joint on the strongest cycles

The engine's torque is held to 42 N m, as in `tools/loadcases`, and the pressures are those of the strongest single cycles, 20% above the mean cycle. Speeds from 7,500 to 9,000 rpm, where the resonance is.

| Rotor | Lowest frequency, Hz | Rotor to crank with 1% damping, N m | With 2% damping, N m |
|---|---|---|---|
| As drawn | 1,035 | 304 at 8,250 rpm | 234 at 8,250 rpm |
| Rotor 150 kg mm² lighter | 1,059 | 292 at 8,450 rpm | 221 at 8,450 rpm |
| Rotor 300 kg mm² lighter | 1,085 | 272 at 8,650 rpm | 208 at 8,650 rpm |
| Rotor 500 kg mm² lighter | 1,125 | 246 at 9,000 rpm | 187 at 8,950 rpm |

The drawn rotor's joint has to pass 304 N m with 1% damping. Friction alone passes at least 342 N m, which is 1.12 times as much. With retaining compound, which adds about 108 N m, the joint passes 1.48 times as much.

## Where to add inertia

Raised inlet, 2% damping. The design basis asks for up to half as much inertia again, which is 2,632 kg mm² at the crank.

| Change | Lowest frequency, Hz | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| As drawn | 1,035 | 189 at 8,250 rpm | 89 |
| 250 g ring on the rotor at 55 mm radius | 948 | 277 at 8,750 rpm | 88 |
| Half as much again, all on the rotor | 836 | 376 at 7,700 rpm | 95 |
| Half as much again, all on the crank webs | 973 | 160 at 8,950 rpm | 76 |
| Half as much again, all on the clutch side | 763 | 135 at 8,650 rpm | 243 |

## How far the answer moves with the uncertain inputs

Raised inlet, 2% damping.

| Input changed | Lowest frequency, Hz | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| Left shaft 30% softer | 890 | 236 at 8,200 rpm | 94 |
| Left shaft 30% stiffer | 1,146 | 170 at 9,000 rpm | 83 |
| Gear contact 0.3 as stiff | 999 | 175 at 7,950 rpm | 101 |
| Clutch basket twice as heavy | 976 | 179 at 9,000 rpm | 127 |

## Limits

1. The stiffness of the crank webs comes from a formula for engine cranks (Carter's, recalled), and that of the shaft from its drawn diameters. Neither has been checked with a solid model of the crank.
2. The damping is assumed. At a resonance the torque depends directly on it.
3. The clutch is a drawn stand-in. The rotor is drawn, but not made or measured. The clutch's own cushion springs, the gearbox and the play in the gears are left out.
4. The pressure histories have one value for each crank degree, so the high harmonics that matter here depend on how fast the assumed burn is.
5. The original engine's crank has not been measured, so nothing here applies to it directly.
