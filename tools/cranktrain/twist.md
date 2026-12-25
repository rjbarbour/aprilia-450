# Twisting vibration of the custom crankshaft: results

Written by `twist.py`; do not edit by hand. Every figure is calculated. The pressures are the uncalibrated average cycles in `tools/cylinder`, and the damping is assumed.

## Checks

| Check | Result |  |
|---|---|---|
| Free turning | The lowest frequency is zero, because the whole train can turn freely | pass |
| Two masses | With only the left shaft flexible, the frequency equals the two-mass formula | pass |
| Rigid shaft | With a shaft 100,000 times stiffer, the rotor's torque is its share of the crank torque by inertia | pass |

## Natural frequencies

The lowest is 1,021 Hz, in which the rotor twists against the crank. The next is 1,939 Hz, in which the clutch basket and the crank move against each other. The gas pressure drives the crank at every multiple of half its speed. A resonance falls where such a multiple meets a natural frequency.

| Pulses in each turn | Speed at which it meets the lowest frequency, rpm |
|---|---|
| 12 | 5,107 |
| 11.5 | 5,329 |
| 11 | 5,571 |
| 10.5 | 5,836 |
| 10 | 6,128 |
| 9.5 | 6,451 |
| 9 | 6,809 |
| 8.5 | 7,209 |
| 8 | 7,660 |
| 7.5 | 8,171 |
| 7 | 8,754 |
| 6.5 | 9,428 |

## Torque between the rotor and the crank

Highest over 2,000 to 9,000 rpm at full throttle, average cycle. The untuned engine and the raised inlet pressure are the two cases in `tools/cylinder`. The torque at the pinion includes the mean torque that goes to the gearbox, before friction is taken off. The rotor's torque leaves out the small mean load of the alternator.

| Engine | Damping | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| untuned | 1% | 190 at 8,150 rpm | 76 at 8,200 rpm |
| untuned | 2% | 144 at 8,150 rpm | 68 at 8,250 rpm |
| untuned | 4% | 123 at 8,050 rpm | 63 at 8,350 rpm |
| raised inlet | 1% | 245 at 8,150 rpm | 100 at 8,200 rpm |
| raised inlet | 2% | 185 at 8,150 rpm | 89 at 8,250 rpm |
| raised inlet | 4% | 159 at 8,200 rpm | 82 at 8,300 rpm |

With a rigid shaft and the raised inlet the rotor's torque would be at most 105 N m. The rest comes from the twisting vibration. The strongest single cycles have 20% more pressure. They are not in these figures.

## What the joint and the shaft can carry

1. The rotor's taper can pass about 342 to 501 N m by friction. That uses the drawn taper, 200 N m on an M18 nut (chosen, decision D-52) and an assumed range of friction. The key is not counted, because it only sets the rotor's position.
2. The shear stress at the taper's large end is 138 MPa at 185 N m, with an assumed stress factor of 2 for the keyway and the edge of the rotor's grip. The fatigue factor is 2.2 on an assumed shear fatigue strength of 300 MPa. The target is 1.5 (assumed).
3. The nut pulls the crank's thread with 56 to 69 kN. At the highest pull and the lowest friction the taper presses on the hub with 225 MPa. The stress at the hub's bore is then 635 MPa (von Mises, a plain ring of 18 mm outer radius), against a yield strength of 800 MPa (recalled): a factor of 1.26. The key slot is left out.

## The rotor's joint on the strongest cycles

The engine's torque is held to 42 N m, as in `tools/loadcases`, and the pressures are those of the strongest single cycles, 20% above the mean cycle. Speeds from 7,500 to 9,000 rpm, where the resonance is.

| Rotor | Lowest frequency, Hz | Rotor to crank with 1% damping, N m | With 2% damping, N m |
|---|---|---|---|
| As drawn | 1,021 | 302 at 8,150 rpm | 228 at 8,150 rpm |
| Rotor 150 kg mm² lighter | 1,044 | 288 at 8,350 rpm | 217 at 8,350 rpm |
| Rotor 300 kg mm² lighter | 1,069 | 270 at 8,550 rpm | 205 at 8,550 rpm |
| Rotor 500 kg mm² lighter | 1,109 | 241 at 8,850 rpm | 185 at 8,850 rpm |

The drawn rotor's joint has to pass 302 N m with 1% damping. Friction alone passes at least 342 N m, which is 1.13 times as much. With retaining compound, which adds about 108 N m, the joint passes 1.49 times as much.

## Where to add inertia

Raised inlet, 2% damping. The design basis asks for up to half as much inertia again, which is 2,637 kg mm² at the crank.

| Change | Lowest frequency, Hz | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| As drawn | 1,021 | 185 at 8,150 rpm | 89 |
| 250 g ring on the rotor at 55 mm radius | 936 | 273 at 8,650 rpm | 88 |
| Half as much again, all on the rotor | 826 | 373 at 7,650 rpm | 95 |
| Half as much again, all on the crank webs | 958 | 158 at 8,850 rpm | 76 |
| Half as much again, all on the clutch side | 752 | 131 at 8,650 rpm | 247 |

## How far the answer moves with the uncertain inputs

Raised inlet, 2% damping.

| Input changed | Lowest frequency, Hz | Rotor to crank, N m | Pinion to clutch basket, N m at the crank |
|---|---|---|---|
| Left shaft 30% softer | 882 | 234 at 8,150 rpm | 95 |
| Left shaft 30% stiffer | 1,125 | 173 at 9,000 rpm | 85 |
| Gear contact 0.3 as stiff | 986 | 191 at 9,000 rpm | 103 |
| Clutch basket twice as heavy | 961 | 176 at 8,850 rpm | 125 |

## Limits

1. The stiffness of the crank webs comes from a formula for engine cranks (Carter's, recalled), and that of the shaft from its drawn diameters. Neither has been checked with a solid model of the crank.
2. The damping is assumed. At a resonance the torque depends directly on it.
3. The clutch is a drawn stand-in. The rotor is drawn, but not made or measured. The clutch's own cushion springs, the gearbox and the play in the gears are left out.
4. The pressure histories have one value for each crank degree, so the high harmonics that matter here depend on how fast the assumed burn is.
5. The original engine's crank has not been measured, so nothing here applies to it directly.
