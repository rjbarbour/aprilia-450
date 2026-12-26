# Whole-engine budgets: results

Written by `budgets.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json` and in the tools it reads, whose evidence status is given there. The cylinder pressures are uncalibrated. Nothing has been built or tested.

## Mass

Model version 1798244417-5ef5. 587 bodies, **40.36 kg as drawn**, against 32.4 kg claimed for the original.

| Group | kg | Share | Heaviest bodies, kg |
|---|---|---|---|
| Cases | 9.07 | 22% | case right 4.61, case left 4.45, case dowel 16 0.00 |
| Clutch and gearbox | 7.51 | 19% | clutch pack 0.79, clutch basket 0.71, output shaft 0.63 |
| Rear cylinder, head and valve gear | 5.06 | 13% | head 2.04, barrel 0.75, cam 0.32 |
| Front cylinder, head and valve gear | 5.06 | 13% | head 2.04, barrel 0.75, cam 0.32 |
| Crank, rods and pistons | 4.70 | 12% | crank 2.76, rear piston 0.23, front piston 0.23 |
| Starter and generator | 3.48 | 9% | starter 0.90, rotor 0.85, stator 0.80 |
| Oil pump, filter and unions | 2.14 | 5% | cooler 0.89, cooler bracket 0.16, oil pump gear 0.12 |
| Covers, guard and spacer | 1.66 | 4% | right cover 0.61, left cover 0.46, release shaft 0.12 |
| Timing drive | 0.88 | 2% | lay shaft 0.20, lay gear 0.20, lay sprocket left 0.11 |
| Case screws | 0.43 | 1% | case screw 16 0.03, case screw 14 0.03, case screw 4 0.03 |
| Water pump | 0.37 | 1% | water pump 0.13, coolant hose rear 0.04, water pump front 0.03 |

Parts that are not drawn, or drawn too light or too heavy. Every figure is assumed.

| Part | Low, g | Middle, g | High, g |
|---|---|---|---|
| Gaskets, O-rings and lip seals, less those now drawn | 40 | 80 | 140 |
| Clutch cable's adjuster and the release arm's return spring; the rest of the release is now drawn | 10 | 20 | 40 |
| Primary gear in steel; it is drawn in aluminium with the basket | 200 | 300 | 450 |
| Gearbox bushes, washers and circlips, not drawn, and the error in the selector's shapes, which are drawn from photographs | 0 | 100 | 250 |
| End fittings of the oil cooler's hoses, not drawn | 60 | 100 | 160 |
| Sensors, switches and leads, less the crank position sensor and the stator's wires, now drawn | 50 | 100 | 165 |
| **Sum** | **360** | **700** | **1,205** |

| Account | kg | Against the claim |
|---|---|---|
| As drawn | 40.4 | +8.0 kg, +25% |
| And with the parts not drawn | 41.1 (40.7 to 41.6) | +8.7 kg (+8.3 to +9.2), +27% |
| The same, less parts the claim may leave out | 40.0 | +7.6 kg |

The parts a claimed weight may leave out (throttles and their spacers and screws, injectors, plugs, sprocket, guard, spacer) come to 1.09 kg. Oil and coolant are in none of these figures. The two hoses of the oil cooler and the two coolant hoses from the pump to the barrels are in the drawn mass. The other hoses are not.

### Both engines on the same list of parts

The list is a complete, dry engine: cases, cylinders, gearbox, clutch, starter, generator, pumps, throttle bodies, injectors, plugs, output sprocket and its guard. It leaves out oil, coolant, hoses, the oil tank, the radiators and the custom engine's oil cooler with its bracket, guard, shield, hoses and valve. The original's range covers a claim that already includes every part and one that leaves out all the parts named above.

| Engine | kg | Basis |
|---|---|---|
| Original | 32.9 (32.4 to 33.5) | claimed 32.4 kg, plus none, half or all of the 1.09 kg it may leave out (assumed) |
| Custom, as drawn and with the parts not drawn | 39.4 (39.1 to 39.8) | measured in the model, plus the assumed parts above, less 1.6 kg for the cooler and its parts and 0.08 kg for the coolant hoses and clips |
| **Difference** | **+6.4 (+5.6 to +7.4)** | 19% of the original; 5% of the 122 kg claimed for the dry motorcycle |

One other figure for the original was found: 33 kg for an SXV 550 engine and transmission with a little fluid in it (weighed by a student race team, recalled on a forum). It agrees with the range above. For scale, a 2024 Husqvarna FE 450 single is 29 kg with its oil and sprocket (documented). The gearbox is the original's own in both engines, so an error in its drawn mass is an error in the difference.

### Mass taken off so far

These changes to the custom engine are in the model. Together they save 1,178 g (calculated from the drawn volumes).

| Change | Issue | Saving, g | Strength, calculated | Cost | Source |
|---|---|---|---|---|---|
| Both cylinder heads: the block below the cam box on the inlet side, and two bays beside the camshaft's walls | #208 | 444 | Fatigue factor 1.65 at full throttle with 29.3 kN a stud, and 2.01 at 100 °C with the engine stopped, against 1.5 (D-58) | None beyond the cores that the casting needs anyway | Custom castings, as before |
| Case halves: outer skins and ribs 4 mm instead of 5, gearbox walls 5 mm, and pockets in the thick corners | #207 | 325 | Fatigue factor 1.5 or more when firing, against 1.5. In first and second gear the left end wall of the gearbox has 1.51, and the seat of the output shaft's bearing in the right half has 1.50. The pads, rings and radii that give those figures put about 125 g back, already taken off here (D-63) | None: the same castings with more detail in their cores | Custom castings, as before |
| Oil hose unions in aluminium instead of steel | #210 | 215 | Neck stretched to 92 to 117 MPa by tightening, against a yield strength of 276 MPa (recalled for 6061-T6). A knock on a hose tail is not calculated | Low | Five turned from bar, because stock aluminium unions have too short a neck. The 45 degree one is bought, with no maker chosen |
| Timing gears with teeth 7 mm wide instead of 10, and the oil pump's gear 8 mm instead of 12 | #275 | 105 | Timing teeth, with 32.3 N m on the lay shaft: 142 MPa in bending (100 at the old width) against 430, and 852 MPa in contact (712) against 1,500. Pump gear: about 35 MPa in bending with 5.5 N m, both pump stages at 1 MPa with cold oil (assumed) | None | Custom, as before |
| Camshaft sprockets with a 28 mm hub instead of 40 | #275 | 89 | About 5 MPa of shear where the toothed plate meets the hub, from the chain's 724 N | None | Custom, as before |

### Where mass could come off

Every change of step 1 is now drawn or dropped. Step 2 is held in reserve, because it saves less for its cost or cannot be settled by calculation. Step 3 is not proposed. Within a step, the largest saving comes first. No change here has been drawn or checked.

| No. | Step | Change | Saving, g | Check it needs | Cost | Risk |
|---|---|---|---|---|---|---|
| 1 | 2 | Head studs in Ti-6Al-4V | 241 | Clamp load, thread stress and stretch on the sums of issue #170, with the lower stiffness of titanium | High for eight made-to-order studs | Medium: thread seizure, and a changed clamp load |
| 2 | 2 | Case joint screws in Ti-6Al-4V | 188 | Clamp load at the case joint, item 3 of issue #14 | Medium: standard sizes from a motorsport supplier | Low to medium: thread seizure |
| 3 | 2 | Clutch cover walls 3 mm instead of 4 | 153 (73 to 183) | Foundry minimum for magnesium, oil sealing at the joint, and drumming | Low | Medium: noise and sealing cannot be settled by calculation |
| 4 | 2 | Screws of the side covers, valve covers and water pump in Ti-6Al-4V | 157 | Tightening torque in magnesium threads, and corrosion between the two metals | Medium: standard sizes from a motorsport supplier | Low to medium |
| 5 | 3 | Starter motor of the Honda CRF450X size in place of the 0.6 kW stand-in, with a higher gear ratio | 176 (0 to 222) | The motor's own power and pinion, then model/checks/cranking.py with one decompressor stuck; room for a ratio of about 32 to 1 instead of 24 | Low: a starter is bought either way, but the idler and the starter clutch's gear change | High until the motor's power is known: a smaller motor on the present gears is calculated not to turn a cold engine |
| 6 | 3 | Case halves in magnesium | 1,500 (1,000 to 2,000) | Everything on issue #14 again, with creep at the screws and studs and the fit of bearings in a hot case | High: different foundry, coating, and thicker walls | High: the aluminium bearing wall already misses its fatigue target, and magnesium is weaker and less stiff |

Basis of each saving, by its number:

1. Calculated, fraction from the densities, 4.43 g/cm3 for Ti-6Al-4V (recalled) and 7.85 for steel (model).
2. Calculated, fraction from the densities, 4.43 g/cm3 for Ti-6Al-4V (recalled) and 7.85 for steel (model).
3. Assumed, from the wall thickness measured in the model.
4. Calculated, fraction from the densities, 4.43 g/cm3 for Ti-6Al-4V (recalled) and 7.85 for steel (model).
5. Documented: 1.6 lb in https://www.happy-trail.com/arrowhead-05-17-crf-450-x-starter-410-54202.html, for an aftermarket motor. Another seller gives 0.964 kg, which would save nothing. The outer figures are assumed.
6. Assumed: the same shape would save 32%, and thicker walls would take back about half.

| Account, complete and dry with the oil cooler | kg |
|---|---|
| Working target, not confirmed by the owner (decision D-43) | 39.0 |
| Today | 41.1 |
| After step 2 | 40.3 (40.3 to 40.4) |
| Today, with half as much crank inertia again | 42.1 (41.9 to 42.4) |

The ranges carry the uncertainty of the savings only; the parts not drawn add their own. The extra crank inertia is 2,632 kg mm², which section 4 of the design basis allows for and does not adopt. At a radius of 50 mm on the crank webs it would weigh 1.1 kg (calculated on an assumed radius). For that reason the list has no lighter alternator rotor. Decision D-52 keeps the rotor's inertia.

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

**Water pump.** It turns at 11,842 rpm when the crank turns at 9,000 rpm. The rim of its 28 mm impeller then moves at 17.4 m/s. With 6 straight vanes it could raise 212 kPa without losses, and between 74 and 117 kPa at a hydraulic efficiency of 35% to 55% (assumed). The circuit is calculated to need 68 (48 to 97) kPa to pass 39 l/min. The coolant enters through the 15 mm inlet at 3.7 m/s. The impeller gives the coolant 139 W, which takes 0.11 N m, before friction.

The pressure is lost in these places at 39 l/min. The hoses from the pump to the barrels are drawn. The other hoses, the radiators and the thermostat are not chosen, so their figures are assumed. The range takes the calculated losses 20% lower to 30% higher (assumed).

| Place | kPa |
|---|---|
| pump's neck | 4 |
| fork, spigots and hose from the pump | 11 |
| barrel, gasket and head | 14 |
| head's outlet and hose to the radiator | 8 |
| hose from the radiator and the pump's inlet | 11 |
| radiators | 10 |
| thermostat | 10 |
| **Whole circuit** | 68 |

The front cylinder gets 51% of the flow and the rear cylinder 49%.

Oil account at 70 mph on the standard final drive, before the oil cooler. The cooler drawn gives its heat to the air, so it adds nothing to the coolant.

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
| Two rod bearings | 0.2 | 0.6 | 0.9 | 1.0 |
| Two cylinder heads, each through its jet | 1.3 | 1.8 | 2.1 | 2.1 |
| Four piston jets, two for each piston | 0.0 | 3.4 | 4.2 | 4.2 |
| **Sum** | **1.9** | **6.8** | **8.6** | **8.9** |
| Flow to carry the heat for a rise of 20 K |  |  | 7.9 | 12.3 |

In each head the oil passes a 1.1 mm jet, then feeds two camshaft bearings and 3 spray holes of 0.9 mm. The pressure left behind the jet is 26, 48, 62 and 60 kPa at the four speeds.

The piston jets are taken to have a sprung ball that shuts them below 200 kPa, so they take nothing at idle.

At the rev limit the sum is 9.6 l/min with thin oil (4.5 mPa s) and 8.5 with thick (10). With the groove all round, as first drawn, the main bearings would take 1.6 l/min instead of 1.6.

**The main bearing clearance grows as the engine warms**, from 15 µm as drawn to about 29 µm on the radius, because the aluminium case grows more than the steel shells and crank. That takes their oil from 0.5 to 1.6 l/min. The shells are drawn 0.070 mm larger than their bore, which is meant to keep them held when the case is warm: without that they would be loose by 20 µm on the radius.

If the oil had only the flow that the bearings and jets take at the rev limit, it would warm by 28 K on its way through instead of 20.

Pump that covers both the heat and the bearings at every speed above:

| Item | Idle | Middle | 70 mph | Rev limit |
|---|---|---|---|---|
| Feed pump delivery, l/min | 2.6 | 6.8 | 10.4 | 12.3 |
| Taken by the bearings and jets | 1.9 | 6.8 | 8.6 | 8.9 |
| Left to go over the relief valve or through a cooler | 0.7 | 0.0 | 1.8 | 3.4 |

Feed displacement **1.7 cm³ a turn** of the pump, and scavenge displacement about 4.1 cm³. The four rotor sets below share this out. Their widths fit the drawn pump body.

Speed of the oil in the drilled passages at the rev limit, and the pressure lost in the suction passages:

| Passage | Bore or slot, mm | Flow with any air, l/min | Speed, m/s | Loss hot, kPa | Loss at idle speed with the oil near 0 °C, kPa |
|---|---|---|---|---|---|
| Tank feed union (suction) | 12 | 12 | 1.8 | 2 | 8 |
| Tank feed slot to the pump (suction) | 17 x 7 | 12 | 1.7 | 2 | 16 |
| Well to the scavenge pump (suction) | 9 | 31 | 8.1 | 17 | 18 |
| Pump to filter (pressure) | 6 | 12 | 7.3 |  |  |
| Clean gallery (pressure) | 8 | 12 | 4.1 |  |  |
| Strainer in the well (suction) | 107 mm² of holes | 31 | 4.8 | 9 |  |

Outside air can push with about 100 kPa at most, and a pump stops filling well before that. A suction passage that asks for more is too small.

**Between the pump and the bearings.** Pressures in kPa. The relief valve sits before the filter: it holds 600 kPa at the pump and spills what the engine does not take. The filter element is new.

| State | Flow to the bearings, heads and piston jets, l/min | Lost, pump to filter | Lost in the filter element | Lost on the way round the cooler, without its core | Lost in the clean gallery | Left for the bearings |
|---|---|---|---|---|---|---|
| Hot, 9,000 rpm, no bypass | 9.90 | 33 | 9 | 66 | 8 | 484 |
| Near 0 °C, 1,900 rpm, no bypass | 0.94 | 97 | 181 | 0 | 21 | 302 |
| Near 0 °C, 5,000 rpm, no bypass | 1.12 | 114 | 214 | 0 | 25 | 247 |
| Near 0 °C, 5,000 rpm, with a bypass | 1.35 | 138 | 100 | 0 | 30 | 332 |

With hot oil at the rev limit the bearings get about 484 kPa, so the 400 kPa used above can be had. With oil near 0 °C the thick oil leaks out of the bearings slowly, so they still get at least 247 kPa through the 6 mm drilling. The piston jets open at 200 kPa and take what is left over. Their flow is worked out as if the oil were thin, so it is too high for cold oil, and so are the losses in the table.

**The filter needs a bypass because it can block.** The element drawn has about 71 cm² of paper, and a blocked element would stop the oil to every bearing. With oil near 0 °C a new element loses 214 kPa, so the bypass opens then too, and part of the oil passes unfiltered until it warms. The bearings would keep at least 247 kPa without it. A valve that opens at 100 kPa across the element needs a port of at least 5.1 mm to pass the pump's whole delivery when hot.

**The filter works hard for its size.** At the rev limit each cm² of paper passes 0.14 l/min, against 0.06 to 0.1 in usual car filters. A longer element would last longer; this one should be changed at every oil change.


**Pressure at the piston jets.** The jets' holes are 1.25 mm. The drillings that lead to the jets take part of the gallery's pressure. The sprung balls take another part even when they are open, because the oil has to hold the springs back. Hot oil. The losses at entries, turns, balls and seats are assumed. Pressures in kPa.

| Speed, rpm | Valve | Jets it feeds | Before the valve | Lost at the ball | Lost at the seat's hole | Lost after the valve | Left at the jets | Oil from each jet, l/min |
|---|---|---|---|---|---|---|---|---|
| 5,000 | Inlet | 2 | 265 | 103 | 35 | 15 | 111 | 0.79 |
| 5,000 | Front exhaust | 1 | 297 | 103 | 13 | 11 | 169 | 0.97 |
| 5,000 | Pipe | 1 | 265 | 101 | 5 | 24 | 135 | 0.87 |
| 9,000 | Inlet | 2 | 410 | 103 | 68 | 26 | 213 | 1.09 |
| 9,000 | Front exhaust | 1 | 475 | 103 | 26 | 20 | 325 | 1.35 |
| 9,000 | Pipe | 1 | 410 | 101 | 9 | 40 | 259 | 1.20 |


The oil for the rear valves and the rear cylinder head passes behind the left main bearing's shell. The pressure there is 281 of the gallery's 302 kPa at 5,000 rpm and 439 of the gallery's 484 kPa at 9,000 rpm.


Each spring opens its valve at 200 kPa and lets the ball lift by 0.6 mm. It has to keep that lift before its coils touch, and stay under a shear stress of about 945 MPa (recalled for spring wire).

| Valve | Wire x outside, mm | Working coils | Free length, mm | Length with the ball shut, mm | Length pressed solid, mm | Force shut, N | Stiffness, N/mm | Shear stress, ball lifted, MPa |
|---|---|---|---|---|---|---|---|---|
| Inlet | 0.22 x 3.4 | 3.1 | 5.8 | 2.8 | 1.1 | 0.69 | 0.23 | 694 |
| Front exhaust | 0.22 x 3.4 | 3.1 | 5.8 | 2.8 | 1.1 | 0.69 | 0.23 | 694 |
| Pipe | 0.3 x 3.8 | 5.3 | 11.6 | 8.6 | 2.2 | 1.06 | 0.35 | 472 |


**Relief valve.** At the rev limit it has to spill 2.4 l/min of hot oil. With cold oil and the engine revved it may have to spill nearly all the pump sweeps, 16 l/min, which needs a port of at least 3.7 mm. The drawn cartridge, M16 with a nose 11 mm across, has room for that. The oil goes back to the pump's inlet through a passage of 8 mm bore, which loses 0 kPa with hot oil. With oil near 0 °C and all the oil spilled at the rev limit it would lose 165 kPa, and the pressure at the pump would rise by as much.

**The pump's four rotor sets.** Each set is sized at the speed that asks most of it for each turn, from the four speeds above. Each scavenge set is taken to sweep 2.5 times its oil, because it also draws air.

| Set | Where the oil comes from | Speed that sets the size, rpm | Oil at that speed, l/min | Sweep needed, cm³ a turn | Rotor width needed, mm | Width drawn, mm | Sweep drawn, cm³ a turn |
|---|---|---|---|---|---|---|---|
| Feed | from the tank | 9,000 | 12.3 | 1.66 | 4.5 | 4.8 | 1.77 |
| Crank chamber | half of the main bearings' oil, the rod bearings, the piston jets | 5,000 | 4.5 | 2.72 | 7.4 | 7.8 | 2.88 |
| Alternator chest | a quarter of the main bearings' oil, the rear head | 1,900 | 0.9 | 1.39 | 3.8 | 3.9 | 1.44 |
| Clutch chest | a quarter of the main bearings' oil, the front head | 1,900 | 0.9 | 1.39 | 3.8 | 3.9 | 1.44 |

**Filling the scavenge sets with oil near 0 °C.** At 1,900 rpm and 1,500 mPa s. The oil that arrives needs little pressure. A set that had to fill with nothing but oil, for example just after a start with oil standing in the chest, needs more. The last column is the oil that 50 kPa would push into the set (assumed limit).

| Set | Oil that arrives, l/min | Pressure needed for it, kPa | Oil to fill the set, l/min | Pressure needed for that, kPa | Oil at the limit, l/min |
|---|---|---|---|---|---|
| Crank chamber | 0.38 | 3 | 6.0 | 45 | 6.6 |
| Alternator chest | 0.28 | 20 | 3.0 | 212 | 0.7 |
| Clutch chest | 0.28 | 3 | 3.0 | 28 | 5.4 |

**The relief valve spills into the pump's inlet, and not into the clutch chest.** With oil near 0 °C the valve spills 14.7 l/min at 9,000 rpm, because thick oil hardly leaks back through the pump and the bearings take little. If that oil fell into the clutch chest, as first drawn, the chest's set would have to sweep 3.72 cm³ a turn in place of 1.39, or the chest would fill.

**Length of the pump.** The widths are for an inner rotor 30 mm across its tips and 20.4 mm across its roots. The four sets are 19.4 mm wide in all, and three plates of 2.2 mm and the body's inner end of 2.5 mm bring that to 28.5 mm. The drawn body is 29.66 mm long, and its snout, 7.1 mm thick, is the fifth plate. The outer rotors turn 2.40 mm off the shaft's axis. The body stands off it by as much, so a 38 mm outer rotor leaves 4 mm of wall. The drawn rotors sweep 0.369 cm³ a turn for each mm of width (calculated from their shapes).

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
| Generator | 300 | 105 (75 to 150) |

## Chain pull on the output shaft

First gear at 47 N m, the highest average torque of the raised inlet set, would pull the chain with 8.1 kN. With the whole weight of bike and rider on the rear wheel the tyre lets go at 6.0 kN on 15/44, the final drive chosen for the modified engine and assumed for the custom one. So the load that the output bearing, the case and the mounts must take steadily is about **6.0 kN**, before shocks from landing with the throttle open.
