# Whole-engine budgets: results

Written by `budgets.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json` and in the tools it reads, whose evidence status is given there. The cylinder pressures are uncalibrated. Nothing has been built or tested.

## Mass

Model version 1798085895-1e16. 332 bodies, **37.23 kg as drawn**, against 32.4 kg claimed for the original.

| Group | kg | Share | Heaviest bodies, kg |
|---|---|---|---|
| Cases | 8.91 | 24% | case right 4.52, case left 4.38, case dowel 11 0.00 |
| Clutch and gearbox | 6.95 | 19% | mainshaft 1.12, shift drum 0.80, clutch pack 0.79 |
| Rear cylinder, head and valve gear | 5.03 | 14% | head 2.23, barrel 0.70, cam 0.33 |
| Front cylinder, head and valve gear | 5.03 | 14% | head 2.23, barrel 0.70, cam 0.33 |
| Crank, rods and pistons | 4.51 | 12% | crank 2.83, rear piston 0.21, front piston 0.21 |
| Starter and generator | 3.41 | 9% | rotor 0.92, starter 0.88, stator 0.87 |
| Covers, guard and spacer | 1.23 | 3% | right cover 0.57, left cover 0.47, mount spacer 0.11 |
| Timing drive | 0.87 | 2% | lay gear 0.24, lay shaft 0.20, lay sprocket left 0.11 |
| Oil pump, filter and unions | 0.66 | 2% | oil pump 0.19, oil pump gear 0.14, feed union 0.08 |
| Case screws | 0.43 | 1% | case screw 4 0.03, case screw 3 0.03, case screw 2 0.03 |
| Water pump | 0.20 | 1% | water pump 0.18, water pump shaft 0.02 |

Parts that are not drawn, or drawn too light or too heavy. Every figure is assumed.

| Part | Low, g | Middle, g | High, g |
|---|---|---|---|
| Cover and clutch spring screws, about 32 | 180 | 240 | 360 |
| Gaskets, O-rings and lip seals | 60 | 100 | 160 |
| Valve guides, less the metal they replace; the seats are now drawn | 20 | 40 | 70 |
| Clutch release mechanism, springs and hub nut | 200 | 300 | 450 |
| Primary gear in steel; it is drawn in aluminium with the basket | 200 | 300 | 450 |
| Selector forks, shafts and detent, less the drum's surplus: it is drawn solid | -250 | -100 | 100 |
| Crank nut on the right, keys, cam sprocket screws | 60 | 90 | 140 |
| Oil cooler with its bracket and guard, without hoses | 400 | 600 | 900 |
| Two-stage oil pump, over the plain block drawn | 150 | 250 | 400 |
| Water pump impeller and seals | 40 | 60 | 90 |
| Sensors, switches and leads | 80 | 130 | 200 |
| Crankcase oil separator; the one-way valve is now drawn | 10 | 30 | 80 |
| **Sum** | **1,150** | **2,040** | **3,400** |

| Account | kg | Against the claim |
|---|---|---|
| As drawn | 37.2 | +4.8 kg, +15% |
| And with the parts not drawn | 39.3 (38.4 to 40.6) | +6.9 kg (+6.0 to +8.2), +21% |
| The same, less parts the claim may leave out | 38.2 | +5.8 kg |

The parts a claimed weight may leave out (throttles and their spacers and screws, injectors, plugs, sprocket, guard, spacer) come to 1.10 kg. Oil, coolant and hoses are in none of these figures.

## Heat

What the engine hands to its two fluids, by the split assumed on issue #13. The range is from the split alone.

| Case | rpm | Power, kW | Fuel, kW | To coolant, kW | To oil, kW |
|---|---|---|---|---|---|
| Custom, 9,000 rpm, full throttle, raised inlet | 9,000 | 38.3 | 124 | 19.2 (15.8 to 23.2) | 7.4 (5.9 to 8.8) |
| Original, 11,500 rpm, full throttle, raised inlet | 11,500 | 40.8 | 142 | 23.5 (19.3 to 28.4) | 10.5 (8.5 to 12.5) |
| Custom, 70 mph, final drive 15/48 | 7,629 | 14.0 | 54 | 10.4 (8.6 to 12.4) | 4.7 (3.8 to 5.6) |
| Original, 70 mph, final drive 15/48 | 7,629 | 14.0 | 53 | 10.4 (8.7 to 12.4) | 4.8 (3.9 to 5.7) |
| Modified original, 12:1, 70 mph, final drive 15/48 | 7,629 | 14.0 | 54 | 10.5 (8.7 to 12.5) | 4.8 (3.9 to 5.7) |
| Custom, 70 mph, final drive 15/44 | 6,994 | 14.0 | 52 | 9.8 (8.2 to 11.7) | 4.2 (3.4 to 5.1) |
| Original, 70 mph, final drive 15/44 | 6,994 | 14.0 | 51 | 9.9 (8.3 to 11.7) | 4.3 (3.5 to 5.2) |
| Modified original, 12:1, 70 mph, final drive 15/44 | 6,994 | 14.0 | 51 | 9.9 (8.3 to 11.8) | 4.3 (3.5 to 5.1) |
| Custom, slow running, 2,000 rpm | 2,000 | 2.5 | 10 | 2.7 (2.4 to 3.1) | 0.9 (0.7 to 1.1) |
| Custom, slow running, 3,000 rpm | 3,000 | 3.5 | 14 | 3.5 (3.0 to 4.0) | 1.3 (1.0 to 1.6) |
| Custom, slow running, 4,000 rpm | 4,000 | 4.0 | 18 | 4.1 (3.5 to 4.8) | 1.7 (1.4 to 2.1) |

What that asks of the radiators, with coolant 60 K above the air, and of the water pump for a rise of 8 K:

| Case | Heat carried per degree, W/K | Coolant flow, l/min |
|---|---|---|
| Custom, 9,000 rpm, full throttle, raised inlet | 320 | 39 |
| Original, 11,500 rpm, full throttle, raised inlet | 391 | 48 |
| Custom, 70 mph, final drive 15/48 | 173 | 21 |
| Custom, 70 mph, final drive 15/44 | 164 | 20 |
| Custom, slow running, 3,000 rpm | 58 | 7 |

**Water pump.** It turns at 11,842 rpm when the crank turns at 9,000 rpm. The rim of its 28 mm impeller then moves at 17.4 m/s. With 6 straight vanes it could raise 212 kPa without losses, and between 74 and 117 kPa at a hydraulic efficiency of 35% to 55% (assumed). The circuit is assumed to need 60 kPa to pass 39 l/min. The coolant enters through the 15 mm inlet at 3.7 m/s. The impeller gives the coolant 139 W, which takes 0.11 N m, before friction. The circuit's loss has to be calculated or measured with the real radiators and hoses.

Oil account at 70 mph on the standard final drive. No oil cooler is drawn.

| Item | kW |
|---|---|
| Heat into the oil | 4.7 (3.8 to 5.6) |
| Shed by the cases, covers and tank to the air, oil 80 K hotter | 1.4 (0.7 to 2.1) |
| **Left over**, to go into the coolant or a cooler | 3.3 (1.7 to 4.9) |

Oil flow to carry the heat for a rise of 20 K: 8 l/min at 70 mph and 12 l/min at 9,000 rpm. A cooler for the middle figure must pass 41 W/K to the air.

## Oil flow

What the bearings and jets would take from the pump, with the oil hot. Litres a minute.

| Where it goes | Idle, 1,900 rpm, 150 kPa | Middle, 5,000 rpm, 300 kPa | 70 mph, 7,629 rpm, 400 kPa | Rev limit, 9,000 rpm, 400 kPa |
|---|---|---|---|---|
| Two main bearings, groove in the upper half | 0.5 | 1.0 | 1.5 | 1.6 |
| Two rod bearings | 0.2 | 0.5 | 0.8 | 1.0 |
| Two cylinder heads, each through its jet | 1.3 | 1.8 | 2.1 | 2.1 |
| Two piston jets (not drawn) | 0.0 | 2.4 | 2.8 | 2.8 |
| **Sum** | **1.9** | **5.8** | **7.2** | **7.4** |
| Flow to carry the heat for a rise of 20 K |  |  | 7.9 | 12.3 |

In each head the oil passes a 1.1 mm jet, then feeds two camshaft bearings and 3 spray holes of 0.9 mm. The pressure left behind the jet is 26, 48, 62 and 60 kPa at the four speeds.

The piston jets are taken to have a sprung ball that shuts them below 200 kPa, so they take nothing at idle.

At the rev limit the sum is 8.2 l/min with thin oil (4.5 mPa s) and 7.1 with thick (10). With the groove all round, as first drawn, the main bearings would take 1.6 l/min instead of 1.6.

**The main bearing clearance grows as the engine warms**, from 15 µm as drawn to about 29 µm on the radius, because the aluminium case grows more than the steel shells and crank. That takes their oil from 0.5 to 1.6 l/min. The shells are drawn 0.070 mm larger than their bore, which is meant to keep them held when the case is warm: without that they would be loose by 20 µm on the radius.

If the oil had only the flow that the bearings and jets take at the rev limit, it would warm by 33 K on its way through instead of 20.

Pump that covers both the heat and the bearings at every speed above:

| Item | Idle | Middle | 70 mph | Rev limit |
|---|---|---|---|---|
| Feed pump delivery, l/min | 2.6 | 6.8 | 10.4 | 12.3 |
| Taken by the bearings and jets | 1.9 | 5.8 | 7.2 | 7.4 |
| Left to go over the relief valve or through a cooler | 0.7 | 1.1 | 3.3 | 4.9 |

Feed displacement **1.7 cm³ a turn** of the pump, and scavenge displacement about 4.1 cm³. The pump is drawn as a plain block, so neither is drawn.

Speed of the oil in the drilled passages at the rev limit, and the pressure lost in the suction passages:

| Passage | Bore or slot, mm | Flow with any air, l/min | Speed, m/s | Loss hot, kPa | Loss at idle speed with the oil near 0 °C, kPa |
|---|---|---|---|---|---|
| Tank feed union (suction) | 12 | 12 | 1.8 | 2 | 8 |
| Tank feed slot to the pump (suction) | 17 x 7 | 12 | 1.7 | 2 | 16 |
| Well to the scavenge pump (suction) | 9 | 31 | 8.1 | 18 | 18 |
| Pump to filter (pressure) | 6 | 12 | 7.3 |  |  |
| Clean gallery (pressure) | 8 | 12 | 4.1 |  |  |

Outside air can push with about 100 kPa at most, and a pump stops filling well before that. A suction passage that asks for more is too small.

**Between the pump and the bearings.** Pressures in kPa. The relief valve sits before the filter: it holds 500 kPa at the pump and spills what the engine does not take. The filter element is new.

| State | Flow to the bearings, heads and piston jets, l/min | Lost, pump to filter | Lost in the filter element | Lost in the clean gallery | Left for the bearings |
|---|---|---|---|---|---|
| Hot, 9,000 rpm, no bypass | 7.99 | 22 | 7 | 6 | 465 |
| Near 0 °C, 1,900 rpm, no bypass | 0.95 | 97 | 182 | 21 | 200 |
| Near 0 °C, 5,000 rpm, no bypass | 0.95 | 97 | 182 | 21 | 200 |
| Near 0 °C, 5,000 rpm, with a bypass | 1.60 | 164 | 100 | 36 | 200 |

With hot oil at the rev limit the bearings get about 465 kPa, so the 400 kPa used above can be had. With oil near 0 °C the thick oil leaks out of the bearings slowly, so they still get at least 200 kPa through the 6 mm drilling. The piston jets open at 200 kPa and take what is left over. Their flow is worked out as if the oil were thin, so it is too high for cold oil, and so are the losses in the table.

**The filter needs a bypass because it can block.** The element drawn has about 71 cm² of paper, and a blocked element would stop the oil to every bearing. With oil near 0 °C a new element loses 182 kPa, so the bypass opens then too, and part of the oil passes unfiltered until it warms. The bearings would keep at least 200 kPa without it. A valve that opens at 100 kPa across the element needs a port of at least 5.1 mm to pass the pump's whole delivery when hot.

**The filter works hard for its size.** At the rev limit each cm² of paper passes 0.11 l/min, against 0.06 to 0.1 in usual car filters. A longer element would last longer; this one should be changed at every oil change.

**Relief valve.** At the rev limit it has to spill 4.3 l/min of hot oil. With cold oil and the engine revved it may have to spill nearly all the pump sweeps, 16 l/min, which needs a port of at least 3.8 mm. An M12 cartridge has room for that.

**The pump's four rotor sets.** Each set is sized at the speed that asks most of it for each turn, from the four speeds above. Each scavenge set is taken to sweep 2.5 times its oil, because it also draws air.

| Set | Where the oil comes from | Speed that sets the size, rpm | Oil at that speed, l/min | Sweep, cm³ a turn | Rotor width, mm |
|---|---|---|---|---|---|
| Feed | from the tank | 9,000 | 12.3 | 1.66 | 4.6 |
| Crank chamber | half of the main bearings' oil, the rod bearings, the piston jets | 5,000 | 4.1 | 2.46 | 6.8 |
| Alternator chest | a quarter of the main bearings' oil, the rear head | 1,900 | 0.9 | 1.39 | 3.9 |
| Clutch chest | a quarter of the main bearings' oil, the front head, the relief valve's spill with hot oil | 9,000 | 5.9 | 1.98 | 5.5 |

**The relief valve should spill into the pump's inlet, and not into the clutch chest.** With oil near 0 °C the valve spills 14.8 l/min at 9,000 rpm, because thick oil hardly leaks back through the pump and the bearings take little. The clutch chest's set would then have to sweep 3.74 cm³ a turn in place of 1.98, or the chest would fill. If the spill went back to the inlet, as is usual (recalled), that set would need only 1.39.

**Length of the pump.** The widths are for an inner rotor 30 mm across its tips and 21 mm across its roots, with five plates of 2.5 mm. The four sets need 32 mm if the relief valve spills into the inlet, and 38 mm if it spills into the chest as drawn. The drawn pump body is 26 mm long without its snout, which is too narrow for these rotors, so it is 6 or 12 mm too short.

The rod bearings are fed through the main journals. The oil has to be pushed in from the journal's surface to the middle of the crank against its own spin, which takes 131 kPa at 9,000 rpm. Main bearing pressure must stay above that at the rev limit, or the rod bearings get no oil.

## Fuel

At 9,000 rpm and full throttle with the raised inlet each injector has to pass 84 g/min. Open for at most 80% of the time, it must be rated at **105 g/min or more** (141 cm³/min). The pump has to deliver 14 l/h.

Fuel at 70 mph, at the same power for each engine:

| Engine | Final drive | rpm | Brake efficiency | l/100 km | mpg (UK) | Fuel against the original on 15/48 |
|---|---|---|---|---|---|---|
| Custom | 15/48 | 7,629 | 25.7% | 5.3 | 54 | +2.9% |
| Original | 15/48 | 7,629 | 26.5% | 5.1 | 55 | +0.0% |
| Modified original, 12:1 | 15/48 | 7,629 | 26.1% | 5.2 | 54 | +1.5% |
| Custom | 15/44 | 6,994 | 26.8% | 5.1 | 56 | -1.2% |
| Original | 15/44 | 6,994 | 27.6% | 4.9 | 57 | -4.0% |
| Modified original, 12:1 | 15/44 | 6,994 | 27.2% | 5.0 | 57 | -2.6% |

The mixture is held 10% rich, as in the cylinder model, so real figures at a steady cruise should be lower. The comparison is steadier than the level.

## Electrical charge

| Load | At 9,000 rpm, W | At idle, 1,900 rpm, W |
|---|---|---|
| Injectors | 26 (26 to 26) | 2 (2 to 2) |
| Ignition coils | 18 (12 to 24) | 4 (3 to 5) |
| Fuel pump | 50 (40 to 70) | 50 (40 to 70) |
| Engine computer, sensors and oxygen sensor | 15 (10 to 25) | 15 (10 to 25) |
| Headlamp | 55 (35 to 60) | 55 (35 to 60) |
| Tail lamp, instruments and indicators | 10 (5 to 15) | 10 (5 to 15) |
| Radiator fan | 60 (40 to 90) | 60 (40 to 90) |
| Battery charging | 25 (10 to 50) | left out |
| **All together** | **259 (178 to 360)** | **195 (134 to 267)** |
| Without the fan | 199 (138 to 270) | 135 (94 to 177) |
| Generator | 350 | 122 (88 to 175) |

## Chain pull on the output shaft

First gear at 47 N m, the highest average torque of the raised inlet set, would pull the chain with 8.1 kN. With the whole weight of bike and rider on the rear wheel the tyre lets go at 6.0 kN on 15/44, the final drive chosen for the modified engine and assumed for the custom one. So the load that the output bearing, the case and the mounts must take steadily is about **6.0 kN**, before shocks from landing with the throttle open.
