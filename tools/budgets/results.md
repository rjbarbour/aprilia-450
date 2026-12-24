# Whole-engine budgets: results

Written by `budgets.py`; do not edit by hand. Every figure is calculated from the inputs in `inputs.json` and in the tools it reads, whose evidence status is given there. The cylinder pressures are uncalibrated. Nothing has been built or tested.

## Mass

Model version 1798084603-bdfc. 257 bodies, **36.56 kg as drawn**, against 32.4 kg claimed for the original.

| Group | kg | Share | Heaviest bodies, kg |
|---|---|---|---|
| Cases | 8.89 | 24% | case right 4.51, case left 4.38 |
| Clutch and gearbox | 6.78 | 19% | mainshaft 1.12, shift drum 0.80, clutch pack 0.71 |
| Rear cylinder, head and valve gear | 4.86 | 13% | head 2.22, barrel 0.70, cam 0.34 |
| Front cylinder, head and valve gear | 4.85 | 13% | head 2.22, barrel 0.70, cam 0.34 |
| Crank, rods and pistons | 4.44 | 12% | crank 2.82, rear piston 0.21, front piston 0.21 |
| Starter and generator | 3.41 | 9% | rotor 0.92, stator 0.89, starter 0.88 |
| Covers, guard and spacer | 1.22 | 3% | right cover 0.57, left cover 0.45, mount spacer 0.11 |
| Timing drive | 0.85 | 2% | lay gear 0.24, lay shaft 0.20, lay sprocket left 0.11 |
| Oil pump, filter and unions | 0.66 | 2% | oil pump 0.19, oil pump gear 0.14, feed union 0.08 |
| Case screws | 0.40 | 1% | case screw 4 0.03, case screw 3 0.03, case screw 2 0.03 |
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
| Sensors, switches, stator screws and leads | 80 | 130 | 200 |
| Crankcase oil separator; the one-way valve is now drawn | 10 | 30 | 80 |
| **Sum** | **1,150** | **2,040** | **3,400** |

| Account | kg | Against the claim |
|---|---|---|
| As drawn | 36.6 | +4.2 kg, +13% |
| And with the parts not drawn | 38.6 (37.7 to 40.0) | +6.2 kg (+5.3 to +7.6), +19% |
| The same, less parts the claim may leave out | 37.6 | +5.2 kg |

The parts a claimed weight may leave out (throttles, injectors, plugs, sleeves, sprocket, guard, spacer) come to 1.00 kg. Oil, coolant and hoses are in none of these figures.

### Both engines on the same list of parts

The list is a complete, dry engine: cases, cylinders, gearbox, clutch, starter, generator, pumps, throttle bodies, injectors, plugs, output sprocket and its guard. It leaves out oil, coolant, hoses, the oil tank, the radiators and the custom engine's oil cooler. The original's range covers a claim that already includes every part and one that leaves out all the parts named above.

| Engine | kg | Basis |
|---|---|---|
| Original | 32.9 (32.4 to 33.4) | claimed 32.4 kg, plus none, half or all of the 1.00 kg it may leave out (assumed) |
| Custom, as drawn and with the parts not drawn | 38.0 (37.3 to 39.1) | measured in the model, plus the assumed parts above without the cooler |
| **Difference** | **+5.1 (+3.9 to +6.7)** | 16% of the original; 4% of the 122 kg claimed for the dry motorcycle |

One other figure for the original was found: 33 kg for an SXV 550 engine and transmission with a little fluid in it (weighed by a student race team, recalled on a forum). It agrees with the range above. For scale, a 2024 Husqvarna FE 450 single is 29 kg with its oil and sprocket (documented). The gearbox is the original's own in both engines, so an error in its drawn mass is an error in the difference.

### Where mass could come off

Step 1 is proposed. Step 2 is held in reserve, because it saves less for its cost or cannot be settled by calculation. Step 3 is not proposed. Within a step, the largest saving comes first. No change here has been drawn or checked.

| No. | Step | Change | Saving, g | Check it needs | Cost | Risk |
|---|---|---|---|---|---|---|
| 1 | 1 | Case halves: pocket or core the thick metal that every load case leaves lightly stressed | 900 (600 to 1,200) | The full set of case loads on issue #14, on the new shape, with landing and swingarm loads; then a foundry's view of the cores | Low if drawn before the first pattern is made | Medium: the left bearing wall is already below its fatigue target and must not be touched |
| 2 | 1 | Both cylinder heads: core the solid metal down to walls of about 5 mm | 650 (450 to 850) | Head stress under firing pressure and stud load, and valve seat temperature, on the new shape | Low if drawn before the first pattern is made | Medium: no stress solve of the head is on record |
| 3 | 1 | Starter motor of the Honda CRF450X size in place of the 0.6 kW stand-in | 155 (81 to 201) | Cranking torque against compression with one decompressor stuck; the motor's own power figure | None: a starter is bought either way | Low |
| 4 | 1 | Oil hose unions in aluminium instead of steel | 155 | Tightening torque of the neck and a knock on the hose tail | Low: stock motorsport parts | Low |
| 5 | 1 | Camshafts bored 13 mm instead of 9 | 114 (81 to 114) | Camshaft bending and twist at 9,000 rpm, the decompressor's pins, and the speed at which oil fills the larger bore after a cold start | Low | Low to medium: the 20 mm shaft keeps 86% of its bending stiffness |
| 6 | 2 | Head studs in Ti-6Al-4V | 269 | Clamp load, thread stress and stretch on the sums of issue #170, with the lower stiffness of titanium | High for eight made-to-order studs | Medium: thread seizure, and a changed clamp load |
| 7 | 2 | Case joint screws in Ti-6Al-4V | 176 | Clamp load at the case joint, item 3 of issue #14 | Medium: standard sizes from a motorsport supplier | Low to medium: thread seizure |
| 8 | 2 | Clutch cover walls 3 mm instead of 4 | 142 (68 to 171) | Foundry minimum for magnesium, oil sealing at the joint, and drumming | Low | Medium: noise and sealing cannot be settled by calculation |
| 9 | 3 | Case halves in magnesium | 1,500 (1,000 to 2,000) | Everything on issue #14 again, with creep at the screws and studs and the fit of bearings in a hot case | High: different foundry, coating, and thicker walls | High: the aluminium bearing wall already misses its fatigue target, and magnesium is weaker and less stiff |

Basis of each saving, by its number:

1. Assumed, from model/checks/results-1798083675-4022/light_metal.txt: cutting the thick, lightly stressed metal down to 6 mm would remove 1.2 kg if all the loads acted at once. The high figure is all of that and the low figure is half, because bearing seats, oilways and the swingarm pivot have to stay.
2. Assumed, from the same file: 0.85 kg of the two heads lies more than 5 mm below any surface, which is the high figure. The low figure is about half.
3. Documented: 1.6 lb in https://www.happy-trail.com/arrowhead-05-17-crf-450-x-starter-410-54202.html, for an aftermarket motor. Its power and pinion are not stated. The outer figures are assumed.
4. Calculated from the densities, 2.70 and 7.85 g/cm3, for the same shape.
5. Calculated for a bore 105 mm long; the low figure is for 12 mm.
6. Calculated, fraction from the densities, 4.43 g/cm3 for Ti-6Al-4V (recalled) and 7.85 for steel (model).
7. Calculated, fraction from the densities, 4.43 g/cm3 for Ti-6Al-4V (recalled) and 7.85 for steel (model).
8. Assumed, from the wall thickness measured in the model.
9. Assumed: the same shape would save 32%, and thicker walls would take back about half.

| Account, complete and dry with the oil cooler | kg |
|---|---|
| Working target, not confirmed by the owner (decision D-28) | 37.0 |
| Today | 38.6 |
| After step 1 | 36.6 (36.1 to 37.2) |
| After steps 1 and 2 | 36.0 (35.5 to 36.7) |
| After step 1, with half as much crank inertia again | 37.6 (36.9 to 38.5) |

The ranges carry the uncertainty of the savings only; the parts not drawn add their own. The extra crank inertia is 2,488 kg mm², which section 4 of the design basis allows for and does not adopt. At a radius of 50 mm on the crank webs it would weigh 1.0 kg (calculated on an assumed radius). A lighter alternator rotor is therefore not in the list: the inertia it lost would have to go back on the webs.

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
| Two main bearings, groove in the upper half | 0.9 | 2.0 | 2.8 | 3.0 |
| Two rod bearings | 0.2 | 0.5 | 0.8 | 1.0 |
| Two cylinder heads, each through its jet | 1.3 | 1.8 | 2.1 | 2.1 |
| Two piston jets (not drawn) | 0.0 | 2.4 | 2.8 | 2.8 |
| **Sum** | **2.4** | **6.8** | **8.5** | **8.8** |
| Flow to carry the heat for a rise of 20 K |  |  | 7.9 | 12.3 |

In each head the oil passes a 1.1 mm jet, then feeds two camshaft bearings and 3 spray holes of 0.9 mm. The pressure left behind the jet is 26, 48, 62 and 60 kPa at the four speeds.

The piston jets are taken to have a sprung ball that shuts them below 200 kPa, so they take nothing at idle.

At the rev limit the sum is 10.2 l/min with thin oil (4.5 mPa s) and 8.1 with thick (10). With the groove all round, as first drawn, the main bearings would take 3.1 l/min instead of 3.0.

**The main bearing clearance grows as the engine warms**, from 25 µm as drawn to about 39 µm on the radius, because the aluminium case grows more than the steel shells and crank. That takes their oil from 1.2 to 3.0 l/min. These sums take the shells to be pressed in tightly enough to stay held. As drawn they are not: they have no interference, and would be loose in the case by 20 µm on the radius when warm.

With the fit proposed on issue #59, 15 µm cold, the clearance would be about 29 µm warm. The main bearings would take 1.6 l/min at the rev limit, and the sums in the table would be 1.9, 5.8, 7.2 and 7.4 l/min.

If the oil had only the flow that the bearings and jets take at the rev limit, it would warm by 28 K on its way through instead of 20.

Pump that covers both the heat and the bearings at every speed above:

| Item | Idle | Middle | 70 mph | Rev limit |
|---|---|---|---|---|
| Feed pump delivery, l/min | 2.6 | 6.8 | 10.4 | 12.3 |
| Taken by the bearings and jets | 2.4 | 6.8 | 8.5 | 8.8 |
| Left to go over the relief valve or through a cooler | 0.2 | 0.1 | 1.9 | 3.5 |

Feed displacement **1.7 cm³ a turn** of the pump, and scavenge displacement about 4.1 cm³. The pump is drawn as a plain block, so neither is drawn. With the bearing fit proposed on issue #59 the feed figure would be 1.7 cm³.

Speed of the oil in the drilled passages at the rev limit, and the pressure lost in the suction passages:

| Passage | Bore or slot, mm | Flow with any air, l/min | Speed, m/s | Loss hot, kPa | Loss at idle speed with the oil near 0 °C, kPa |
|---|---|---|---|---|---|
| Tank feed union (suction) | 12 | 12 | 1.8 | 2 | 8 |
| Tank feed slot to the pump (suction) | 17 x 7 | 12 | 1.7 | 2 | 16 |
| Well to the scavenge pump (suction) | 9 | 31 | 8.1 | 18 | 18 |
| Pump to filter (pressure) | 6 | 12 | 7.3 |  |  |
| Clean gallery (pressure) | 8 | 12 | 4.1 |  |  |

Outside air can push with about 100 kPa at most, and a pump stops filling well before that. A suction passage that asks for more is too small.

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
