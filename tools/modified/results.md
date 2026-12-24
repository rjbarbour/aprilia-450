# Modified original engine: results

Written by `modified.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json`, `tools/cylinder/inputs.json`, `tools/cranktrain/inputs.json` and `tools/cam/inputs.json`, whose evidence status is given there. Nothing has been built or tested. The pressures are uncalibrated.

## Rev limit

| Limiter, rpm | Mean piston speed, m/s | Inertia load against 11,500 rpm | Pull on the crankpin at overlap dead centre, kN | Power there, hp |
|---|---|---|---|---|
| 9,000 | 14.8 | 61% | 20.0 | 35 to 53 |
| 9,500 | 15.7 | 68% | 22.3 | 36 to 54 |
| 10,000 | 16.5 | 76% | 24.7 | 37 to 55 |
| 10,500 | 17.3 | 83% | 27.2 | 38 to 55 |
| 11,000 | 18.1 | 91% | 29.9 | 39 to 55 |
| 11,500 | 19.0 | 100% | 32.7 | 39 to 55 |

Power at 10,000 rpm if the engine only held the torque of its claimed peak (55 hp at 11,000 rpm): 50 hp. The low end of the range has no pipe tuning in it; the high end matches the claim. No dyno curve of an RXV 450 is held.

Firing loads, full throttle, raised inlet, average cycle:

| rpm | Peak pressure at 13:1, MPa | Rod bearing, kN | Peak pressure at 12:1, MPa | Rod bearing, kN |
|---|---|---|---|---|
| 3,000 | 8.5 | 36.0 | 8.0 | 33.7 |
| 5,000 | 8.6 | 32.9 | 8.1 | 30.5 |
| 7,600 | 8.5 | 24.6 | 7.9 | 22.1 |
| 10,000 | 8.0 | 24.6 | 7.5 | 24.6 |
| 11,500 | 7.6 | 32.6 | 7.0 | 32.6 |

A lower limiter cuts the inertia load only. The largest rod bearing load comes from firing at low speed and full throttle, and the limiter does not change it.

## Piston and compression

| Item | Value |
|---|---|
| Clearance volume at 13:1 | 18.71 cm³ a cylinder |
| Extra volume for 12:1 | 1.70 cm³ a cylinder |
| Same change as a drop in crown height over the whole bore | 0.38 mm |
| Peak pressure at 10,000 rpm, raised inlet | 8.01 to 7.47 MPa (-7%) |
| Power at 10,000 rpm, raised inlet | 54.9 to 53.8 hp |
| If a thicker gasket gave the drop instead: delay of the camshafts | about 1.0° at the cam, 1.9° at the crank |
| Reciprocating load at 10,000 rpm with a piston 15% heavier, against the original at 11,500 | 83% |
| Piston mass that would bring the load at 10,000 rpm back to the original's at 11,500 | 1.50 times the original |

The shares use the custom model's piston (284 g with pin and rings) and its earlier steel rod in place of the original's, which have not been weighed.

## Valve springs

Spring force needed over the cam nose, which follows speed squared whatever the valve weighs:

| Speed, rpm | Share of the force needed at 13,000 | Share of the force needed at 11,500 | Case |
|---|---|---|---|
| 10,000 | 59% | 76% | new limiter, no margin |
| 11,000 | 72% | 91% | new limiter with 10% overspeed |
| 11,500 | 78% | 100% | standard limiter |
| 12,650 | 95% | 121% | standard limiter with 10% overspeed |
| 13,000 | 100% | 128% | race-map limiter |

The parts catalogue lists one inlet and one exhaust spring for every version, the race version included. If those springs control the valves at the 13,000 rpm of Aprilia's race map (inferred, and Aprilia warns against that map), 72% of their force would do so at 11,000 rpm. Contact stress on the cam nose at idle would fall to 85%, as it follows the square root of force.

Floor for the force with the valve shut: 55 N on an inlet valve and 39 N on an exhaust valve, to resist 80 kPa. The original's fitted force is not known.

## Final drive

| Sprockets | Ratio | rpm at 70 mph in fifth | Share of 10,000 | mph in first at 1,900 rpm | mph in fifth at 10,000 rpm | Crank turns a km in fifth |
|---|---|---|---|---|---|---|
| 15/48 | 3.200 | 7,629 | 76% | 7.1 | 92 | 4,063 |
| 15/46 | 3.067 | 7,312 | 73% | 7.4 | 96 | 3,894 |
| 15/45 | 3.000 | 7,153 | 72% | 7.5 | 98 | 3,810 |
| 15/44 | 2.933 | 6,994 | 70% | 7.7 | 100 | 3,725 |
| 15/42 | 2.800 | 6,676 | 67% | 8.1 | 105 | 3,556 |
| 16/45 | 2.812 | 6,706 | 67% | 8.0 | 104 | 3,571 |

To keep the standard slow speed in first gear with 15/44, the engine would have to idle at 1,742 rpm in place of 1,900.

## Flywheel

Criterion: the energy taken from and given back to the crank within one idle cycle, 39 J at 1,900 rpm with no load, should be no larger a share of the stored energy than it is now. The inertia has to rise as the idle speed falls, by one over speed squared. The custom model's crank, rotor and gears (0.00475 kg m²) stand in for the original's.

| Ring at 55 mm radius | Added inertia, kg m² | Change | Idle with the same steadiness, rpm | Peak torque through the rotor's taper, N m |
|---|---|---|---|---|
| 0 g | 0.00000 | +0% | 1,900 | 200 |
| 250 g | 0.00076 | +16% | 1,765 | 238 |
| 500 g | 0.00151 | +32% | 1,655 | 267 |
| 750 g | 0.00227 | +48% | 1,563 | 290 |
| 1000 g | 0.00302 | +64% | 1,485 | 308 |

The idle that offsets the taller gearing (1,742 rpm) needs 0.00090 kg m² more, a ring of 299 g at that radius. An idle of 1,400 rpm needs 1,323 g.

The taper can pass about 215 to 315 N m at the documented 98 N m on the nut, if the taper is as the model of the original engine draws it, which is assumed. The peak crank torque used is 478 N m, a strong cycle at full throttle, shared by inertia with no load taken off by the clutch, which overstates it.

## Oil

| Engine | Oil change, km | Oil, litres | km a litre |
|---|---|---|---|
| RXV and SXV, restricted road version | 3,000 | 1.25 | 2,400 |
| Suzuki DR-Z400S | 6,000 | 1.8 | 3,333 |
| KTM 690 Enduro R | 10,000 | 1.7 | 5,882 |
| Honda CRF300L | 12,800 | 1.5 | 8,533 |

| Item | Value |
|---|---|
| New oil volume at a change | 2.1 litres |
| Added oil mass | 0.7 kg, before the larger tank |
| Road interval at Aprilia's own km a litre | 5,040 km |
| The same, halved for dust, wet or off-road use as Aprilia asks | 2,520 km |
| Sport chart, scaled the same way, if 15 hours is the repeat change (assumed) | 25 hours |
| The same, if its "every 3 hours" heading is meant literally | 5 hours |
| Oil volume that 6,500 km would need at Aprilia's km a litre | 2.7 litres |
| Scavenge pump size against feed pump | 2.4 to 1 |

Aprilia replaces pistons at 9,000 km on the road chart. The same number of crank turns in fifth with 15/44 is 9,818 km.
