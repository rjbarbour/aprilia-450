# Bill of materials

Written by `python3 tools/bom/bom.py` from `data/parts.csv` and `model/source/`. Do not edit it by hand; [`README.md`](README.md) says how to change it.

This is a draft for a design study. Sources are proposals, not choices. Prices and availability are documented: they are what the linked page said on the date in the parts file, and they will change. Whether they include VAT was not recorded.

## Summary

|  | Modified original | Custom engine |
| --- | --- | --- |
| Lines | 57 | 271 |
| Bodies counted in the model | no model | 588 |
| Standard XV part | 40 | 35 |
| Aprilia parts bin | 0 | 0 |
| Global parts bin | 0 | 24 |
| Off the shelf | 12 | 128 |
| Custom | 5 | 84 |

The rows from "Standard XV part" down count lines, not pieces.

## Custom engine: drawn parts

Quantity is calculated: the script counts the bodies in the model. Material, process and every size in a description are assumed: they are draft values in the model, not checked against a supplier or a maker's drawing.

### Crank train

| Part | Qty | Description to order by | Material | Process in the model | Source | Maker's number | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Crank balance plug | 4 | Tungsten heavy alloy bar, class 1 of ASTM B777, 18.2 x 13.9, ground to fit | Tungsten alloy, 90% W | bought | Custom |  | Tungsten alloy bar, 18.2 x 13.9, ground to fit. No supplier chosen |
| Crankshaft | 1 |  | 32CrMoV13 steel | forge then heat_treat then machine then grind then nitriding | Custom |  |  |
| Connecting rod | 2 |  | Titanium 6Al-4V | forge then heat_treat then machine then thread then coat | Custom |  | Lead, not chosen: Suzuki GSX-R1000 rod. See docs/reference/donor-parts.md, section 3 |
| Connecting rod cap | 2 |  | Titanium 6Al-4V | forge then heat_treat then machine then thread then coat | Custom |  | Made as one with the rod |
| Small-end bush | 2 | Bush 17 x 19 x 18.6, copper-nickel-tin alloy, pressed in and finished to size in the rod | Copper alloy bush | bought | Off the shelf |  | Copper alloy, 17 x 19 x 18.6. No maker chosen |
| Rod bolt | 4 | CP-Carrillo BLT-CARR8M-1 (head marked SM81), M8 x 1, 33.0 mm under the head, 12-point head 6.73 mm high | Multiphase alloy MP35N | bought | Off the shelf | BLT-CARR8M-1 | CP-Carrillo, head marked SM81, M8 x 1, 33.0 mm under the head, head 6.73 mm high (documented). Prices and stock in the reference. [Referenced page](docs/reference/rod-bolts.md), read 2026-12-25 |
| Dowel pin, rod cap | 4 | Dowel pin 2.5 x 8, m6 | Hardened steel | bought | Off the shelf |  | Two in each rod |
| Big-end half-shells, pair | 2 | Plain half-shells, pair, 35 x 38 x 17 | Steel-backed bearing | bought | Off the shelf |  | Size the crank to suit a bought shell |
| Piston | 2 |  | 2618-T61 | forge then machine then coat | Global parts bin |  | Lead: Honda CRF300L, from the comparison document; its pin size and crown height were not found. Second lead: JE 284718 for the Kawasaki ZX-10R. Documented on the referenced page: 76.00 mm bore, crown height 0.894 in. Calculated: 22.7 mm, about 5 mm less than the model draws, so the rod would be longer. Its pin diameter was not read. Valve pockets not checked for either. Else custom. More leads: docs/reference/donor-parts.md, section 2. [Referenced page](https://powersports.jepistons.com/pistons-284718), read 2026-12-23 |
| Gudgeon pin | 2 | Gudgeon pin 17 x 44, DLC coated | Case-hardened steel | bought | Global parts bin |  | Follows the piston |
| Gudgeon pin circlip | 4 | Wire circlip for a 17 mm gudgeon pin, 1.2 mm round wire | Spring steel | bought | Off the shelf |  |  |
| Stop pin, main shell | 2 | Dowel pin 2.5 x 5, m6 | Hardened steel | bought | Off the shelf |  |  |
| Crank thrust washer, inner | 1 | Thrust washer 44 x 53 x 2 | Hardened steel | bought | Standard XV part |  | The original's size, 44 x 53 x 2 (documented). Its use as a thrust washer is inferred |
| Crank thrust washer, outer | 1 | Thrust washer 36 x 50 x 1.4 | Hardened steel | bought | Standard XV part |  | The original's size, 36 x 50 x 1.4 (documented). Its use as a thrust washer is inferred |
| Shim between the primary pinion and the timing gear | 1 | Thrust washer 33.4 x 44 x 1 | Hardened steel | bought | Off the shelf |  |  |
| Key, primary pinion and timing gear | 1 | Parallel key 4 x 4 x 21 | Steel | bought | Off the shelf |  |  |
| Primary nut and washer | 1 | Nut M18 x 1.25, left-hand thread, 27 across the flats, with washer 18.5 x 36 x 2 | Steel | bought | Off the shelf |  | The original's thread and torque (documented). The nut's outside sizes are assumed |
| Key, alternator rotor | 1 | Woodruff key 3 x 5, from a 13 mm disc | Steel | bought | Off the shelf |  | The original is 3 x 4.8 (documented); drawn 3 x 5, the standard size |
| Piston ring | 4 | Piston ring 76 x 0.97 | Nitrided steel | bought | Off the shelf |  |  |
| Piston ring | 2 | Piston ring 76 x 1.97 | Nitrided steel | bought | Off the shelf |  |  |

### Cases

| Part | Qty | Description to order by | Material | Process in the model | Source | Maker's number | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Crankcase, left half | 1 |  | A356-T6 | cast then heat_treat then machine | Custom |  |  |
| Crankcase, right half | 1 |  | A356-T6 | cast then heat_treat then machine | Custom |  |  |
| Case joint screw M6 | 1 | Socket head cap screw M6 x 70 with captive washer, class 10.9 | Steel | bought | Off the shelf |  |  |
| Case joint screw M6 | 7 | Socket head cap screw M6 x 75 with captive washer, class 10.9 | Steel | bought | Off the shelf |  |  |
| Case joint screw M6 | 1 | Socket head cap screw M6 x 80 with captive washer, class 10.9 | Steel | bought | Off the shelf |  |  |
| Case joint screw M6 | 1 | Socket head cap screw M6 x 85 with captive washer, class 10.9 | Steel | bought | Off the shelf |  |  |
| Case joint screw M7 | 1 | Flanged hexagon screw M7 x 1 x 75, class 10.9 | Steel | bought | Off the shelf |  |  |
| Case joint screw M7 | 4 | Flanged hexagon screw M7 x 1 x 80, class 10.9 | Steel | bought | Off the shelf |  |  |
| Case joint screw M7 | 2 | Flanged hexagon screw M7 x 1 x 85, class 10.9 | Steel | bought | Off the shelf |  |  |
| Ring dowel, case joint | 2 | Hollow dowel 10 x 7 x 12 | Steel | bought | Off the shelf |  |  |
| Ring dowel, case joint at screws 14 and 16 | 2 | Hollow dowel 11 x 8 x 12 | Steel | bought | Off the shelf |  |  |
| Ring dowel, cylinder head | 4 | Hollow dowel 14 x 10.6 x 12 | Steel | bought | Off the shelf |  |  |
| Dowel pin 4 x 10, barrel to case and cam cap | 10 | Dowel pin 4 x 10, m6 | Hardened steel | bought | Off the shelf |  | One for each barrel, and two in each cam cap |
| O-ring, barrel spigot | 2 | O-ring 82.22 x 2.62 mm, FKM 75 | FKM rubber | bought | Off the shelf |  | AS568 size 152, 82.22 x 2.62 (recalled) |
| Main bearing half-shells, pair | 2 | Plain main half-shells, pair, 38 x 41 x 24, with an oil groove in the upper half only and a feed hole | Steel-backed bearing | bought | Off the shelf |  | Size the crank to suit a bought shell |
| Upper mount spacer | 1 |  | 7075-T6 | saw then turn | Custom |  |  |
| Alternator cover | 1 |  | AZ91 magnesium | cast then machine then coat | Custom |  |  |
| Clutch cover | 1 |  | AZ91 magnesium | cast then machine then coat | Custom |  |  |
| Sprocket guard | 1 |  | PA66 GF30 | injection moulding | Custom |  |  |
| Guard screw | 2 | Flanged hex screw M6 x 12, class 8.8, zinc plated | Steel | bought | Off the shelf |  |  |
| Alternator cover screw M6 x 25 | 10 | Socket head cap screw M6 x 25, ISO 4762, class 8.8, zinc plated | Steel | bought | Off the shelf |  |  |
| Clutch cover screw M6 x 30 | 12 | Socket head cap screw M6 x 30, ISO 4762, class 8.8, zinc plated | Steel | bought | Off the shelf |  |  |
| Ring dowel, side covers | 4 | Hollow dowel 9 x 7 x 10 | Steel | bought | Off the shelf |  |  |

### Cylinders and heads

| Part | Qty | Description to order by | Material | Process in the model | Source | Maker's number | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cylinder barrel | 2 |  | A356-T6 | cast then heat_treat then machine then coat | Custom |  |  |
| Cylinder head | 2 |  | AlSi7Cu0.5Mg0.3-T7 | cast then heat_treat then machine | Custom |  |  |
| Head stud | 4 | Stud M12 x 1.25 to M10 x 1.25, 132.5 long, waisted | 4340 steel | bought | Custom |  | Made to order: M12 x 1.25 in the case, a 7.5 mm shank and M10 x 1.25 at the nut (calculated, decision D-53) |
| Head stud | 4 | Stud M12 x 1.25 to M10 x 1.25, 136.5 long, waisted | 4340 steel | bought | Custom |  | Made to order: M12 x 1.25 in the case, a 7.5 mm shank and M10 x 1.25 at the nut (calculated, decision D-53) |
| Head stud nut | 8 | Flange nut M10 x 1.25, class 10, flange 20 | Steel | bought | Off the shelf |  |  |
| Head stud washer | 8 | Hardened and ground washer, 10.5 x 22 x 3 | 4340 steel | bought | Off the shelf |  |  |
| Head gasket | 2 | Multi-layer steel head gasket, 76 bore, 0.75 thick | Stainless steel, multi-layer | bought | Custom |  |  |
| Valve cover | 2 |  | AZ91 magnesium | cast then machine then coat | Custom |  |  |
| Spark plug tube, 22 x 1 | 2 |  | Stainless steel | turn | Custom |  | Cut from seamless stainless steel tube |
| O-ring, spark plug tube, 21.95 x 1.78 | 2 | O-ring 21.95 x 1.78 mm (AS568-020), FKM 75 | FKM rubber | bought | Off the shelf |  | AS568 size 020 (recalled). Fluorocarbon rubber (assumed) |
| Valve cover screw M6 x 20 | 8 | Socket head cap screw M6 x 20, ISO 4762, class 8.8, zinc plated | Steel | bought | Off the shelf |  |  |
| Valve cover screw M6 x 50 | 2 | Socket head cap screw M6 x 50, ISO 4762, class 8.8, zinc plated | Steel | bought | Off the shelf |  | Reaches through the column inside the cover |

### Valve gear

| Part | Qty | Description to order by | Material | Process in the model | Source | Maker's number | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Inlet valve | 4 | Poppet valve, head 29.5, stem 5, length 77.7 | 21-4N stainless | bought | Global parts bin |  | Lead, not chosen: Honda CRF250R. See docs/reference/donor-parts.md, section 4 |
| Exhaust valve | 4 | Poppet valve, head 25, stem 5, length 75.7 | 21-4N stainless | bought | Global parts bin |  | Lead, not chosen: Honda CRF250R. See docs/reference/donor-parts.md, section 4 |
| Inlet valve seat | 4 | Valve seat ring, 31 x 25 x 5.5, 45 degree seat | Sintered valve seat steel | bought | Off the shelf |  |  |
| Exhaust valve seat | 4 | Valve seat ring, 27 x 21 x 5.5, 45 degree seat | Sintered valve seat steel | bought | Off the shelf |  |  |
| Valve spring | 4 | Valve spring, 3.2 mm VDSiCrV wire, 17 mean diameter, 4 working coils, 28 installed height | Chrome-silicon-vanadium spring steel | bought | Global parts bin |  | Else custom |
| Valve spring | 4 | Valve spring, 3.3 mm VDSiCrV wire, 18.5 mean diameter, 3.5 working coils, 28 installed height | Chrome-silicon-vanadium spring steel | bought | Global parts bin |  | Else custom |
| Spring retainer | 8 | Valve spring retainer, tapered bore for the collets of a 5 mm stem, recess for a 9 mm shim | Titanium 6Al-4V | bought | Global parts bin |  |  |
| Collets, inlet valve | 4 | Split collets, pair, single bead, for a 5 mm valve stem | Hardened steel | bought | Off the shelf |  |  |
| Collets, exhaust valve | 4 | Split collets, pair, single bead, for a 5 mm valve stem | Hardened steel | bought | Off the shelf |  | The same collets as the inlet; the part file places them by height |
| Shim, inlet valve | 4 | Valve shim 9 mm, 2.7 thick as drawn, from a set in steps of 0.05 | Hardened steel | bought | Off the shelf |  |  |
| Shim, exhaust valve | 4 | Valve shim 9 mm, 2.1 thick as drawn, from a set in steps of 0.05 | Hardened steel | bought | Off the shelf |  |  |
| Guide, inlet valve | 4 | Valve guide, 10 outside, for a 5 mm stem, 28 long | Aluminium bronze | bought | Off the shelf |  |  |
| Guide, exhaust valve | 4 | Valve guide, 10 outside, for a 5 mm stem, 30 long | Aluminium bronze | bought | Off the shelf |  |  |
| Stem seal, inlet valve | 4 | Valve stem seal, 5 mm stem, for a 10 mm guide | Fluoroelastomer on steel | bought | Off the shelf |  |  |
| Stem seal, exhaust valve | 4 | Valve stem seal, 5 mm stem, for a 10 mm guide | Fluoroelastomer on steel | bought | Off the shelf |  | The same seal as the inlet; the part file places it by height |
| Thrust washer, exhaust rocker | 4 | Thrust washer 12.1 x 18 x 1.4 | Hardened steel | bought | Off the shelf |  |  |
| Bucket tappet | 4 | Bucket tappet 26 x 24, DLC coated, with shim | Case-hardened steel | bought | Global parts bin |  |  |
| Camshaft | 2 |  | 8620 steel | machine then heat_treat then grind | Custom |  |  |
| Exhaust rocker | 2 |  | 8620 steel | cast then machine then heat_treat | Custom |  |  |
| Exhaust rocker roller | 2 | Roller for a cam follower: ring 14 x 10 x 8 mm on 12 needles of 2 x 6.8 mm | 52100 bearing steel | bought | Custom |  | Ring made to order, on 12 bought needles of 2 x 6.8 mm. No maker chosen. Needs a dynamic rating of 2,800 N or more, and 2,970 N is calculated for it in tools/valvetrain |
| Pin for the exhaust rocker roller | 2 |  | 52100 bearing steel | turn then heat_treat then grind | Custom |  |  |
| Rocker pin | 4 |  | Case-hardened steel | turn then heat_treat then grind | Custom |  |  |
| Cam cap and rocker post | 4 |  | 6061-T6 | machine | Custom |  |  |
| Cam cap screw | 8 | Socket head cap screw M6 x 35, 8.8 | Steel | bought | Off the shelf |  |  |
| Decompressor shaft | 2 |  | Case-hardened steel | machine then heat_treat then grind | Custom |  |  |
| Decompressor lift pin | 2 |  | Case-hardened steel | turn then heat_treat then grind | Custom |  |  |
| Decompressor weight | 2 |  | Steel | machine | Custom |  | Release speed calculated in model/checks/decompressor.py, not tested |
| Decompressor pivot and stop pin | 4 |  | Case-hardened steel | turn then heat_treat | Custom |  |  |
| Decompressor spring | 2 | Torsion spring, 0.5 mm wire, 6 mm mean diameter, 5 turns | Spring steel | bought | Off the shelf |  | Or wound to order. The preload is a draft value |

### Timing drive

| Part | Qty | Description to order by | Material | Process in the model | Source | Maker's number | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Timing gear on the crank | 1 |  | 8620 steel | machine then heat_treat then grind | Custom |  | Could be dropped if the original gear train is confirmed as starting at the primary pinion |
| Lay gear | 1 |  | 8620 steel | machine then heat_treat then grind | Custom |  |  |
| Timing lay shaft | 1 |  | 8620 steel | machine then heat_treat then grind | Custom |  |  |
| Lay shaft left sprocket and pump drive gear | 1 |  | 8620 steel | machine then heat_treat | Custom |  |  |
| Cam sprocket | 2 |  | 8620 steel | machine then heat_treat | Custom |  |  |
| Cam chain | 2 | Cam chain, 6.35 mm pitch, 84 links | Steel | bought | Off the shelf |  | Lead, not chosen: DID silent chain. See docs/reference/donor-parts.md, section 5 |
| Cam chain guide, front | 1 |  | PA66 nylon, molybdenum filled | mold | Custom |  | On the front chain's tight run. A trimmed guide from another engine might serve; none has been checked |
| Cam chain guide, rear | 1 |  | PA66 nylon, molybdenum filled | mold | Custom |  | As the front, with a shorter foot at its free end |
| Cam chain tensioner blade, steel plate | 2 |  | 8620 steel | laser then machine then heat_treat then grind | Custom |  | One on each chain's slack run. A blade from another engine might serve; none has been checked |
| Cam chain tensioner blade, nylon face | 2 |  | PA66 nylon, molybdenum filled | mold | Custom |  | One on each blade |
| Dowel pin, tensioner blade | 2 | Dowel pin 3 x 10, m6 | Hardened steel | bought | Off the shelf |  | Pressed into the blade's plate |
| Shoulder screw for the chain guide and blade | 6 | Shoulder screw, 8 mm shoulder 16 long, M6 x 11, with sealing washer | Steel | bought | Off the shelf |  |  |
| Cam chain tensioner | 2 | Cam chain tensioner, spring and one-way catch, two M6 screws 30 apart, 14 mm spigot | 6061-T6 | bought | Global parts bin |  | Needs 16.5 mm of reach at the front and 18.5 mm at the rear with a new chain, and 13.9 mm more for a chain worn by 1% (calculated; the 1% is assumed). No donor chosen |
| Tensioner plunger, front | 1 | Plunger of the cam chain tensioner, 9 mm | Case-hardened steel | bought | Global parts bin |  | Part of the tensioner. Drawn on its own so that it can stand at two lengths. Its tip needs a radius of 12 mm (D-65) |
| Tensioner plunger, rear | 1 | Plunger of the cam chain tensioner, 9 mm | Case-hardened steel | bought | Global parts bin |  | As the front |
| Tensioner screw | 4 | Socket head cap screw M6 x 14 | Steel | bought | Off the shelf |  |  |
| Lay shaft bearing, left | 1 | Deep-groove ball bearing 12 x 21 x 5 | Bearing steel | bought | Off the shelf |  |  |
| Lay shaft bearing, right | 1 | Deep-groove ball bearing 15 x 32 x 9 | Bearing steel | bought | Off the shelf |  |  |
| Lay shaft circlip | 1 | Internal circlip DIN 472, 21 x 1 | Spring steel | bought | Off the shelf |  |  |
| Key, lay shaft gear | 1 | Parallel key 4 x 4 x 8 | Steel | bought | Off the shelf |  |  |
| Thrust washer, lay shaft | 1 | Bronze thrust washer 12.2 x 26 x 1.9 | Phosphor bronze | bought | Off the shelf |  |  |
| Spacer, lay shaft bearing to left sprocket | 1 | Thrust washer 12.1 x 16 x 4.5 | Hardened steel | bought | Custom |  |  |
| Screw M6 with a low head, lay shaft left sprocket and valve covers | 3 | Low-head socket screw M6 x 1 x 16 | Alloy steel 10.9 | bought | Off the shelf |  |  |
| Screw, cam sprocket | 2 | Low-head socket screw M10 x 1 x 20 | Alloy steel 10.9 | bought | Off the shelf |  |  |
| Timing pin, cam sprocket | 2 | Dowel pin 3 x 5, m6 | Hardened steel | bought | Off the shelf |  |  |

### Lubrication and cooling

| Part | Qty | Description to order by | Material | Process in the model | Source | Maker's number | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Screw M5 x 16 with a low head, oil pump cover | 3 | Low-head socket screw M5 x 0.8 x 16 | Alloy steel 10.9 | bought | Off the shelf |  |  |
| Oil pump body | 1 |  | Aluminium 6082-T6 | machine | Custom |  | Holds four rotor sets on one shaft: feed, crank scavenge and one for each side chest (D-72) |
| Oil pump cover and clutch chest pickup | 1 |  | Aluminium 6082-T6 | machine | Custom |  |  |
| Oil pump inner rotor, four lobes | 4 |  | Sintered steel | machine then heat_treat then grind | Custom |  | One of 7.8 mm, one of 4.8 mm and two of 3.9 mm. No published rotor set fits (issue #296) |
| Oil pump outer rotor, five lobes | 4 |  | Sintered steel | machine then heat_treat then grind | Custom |  | The same widths as the inner rotors |
| Oil pump plate 1 | 1 |  | Steel, hardened and ground | machine then heat_treat then grind | Custom |  |  |
| Oil pump plate 2 | 1 |  | Steel, hardened and ground | machine then heat_treat then grind | Custom |  |  |
| Oil pump plate 3 | 1 |  | Steel, hardened and ground | machine then heat_treat then grind | Custom |  |  |
| Oil strainer, oil well | 1 |  | Stainless steel | machine | Custom |  |  |
| Oil strainer, alternator chest | 1 |  | Stainless steel | machine | Custom |  |  |
| Oil strainer, pump pickup | 1 |  | Stainless steel | laser | Custom |  |  |
| Piston oil jet | 4 |  | Steel | machine | Custom |  | Two for each piston. The four differ in length and angle |
| Piston jet valve | 2 |  | Steel | machine then heat_treat | Custom |  | With a 3.2 mm ball and a spring, both sized in tools/budgets and not drawn |
| Oil pipe to the rear exhaust side jet | 1 |  | Steel | bend then weld | Custom |  |  |
| Hollow screw with valve for the oil pipe | 1 |  | Steel | machine then heat_treat | Custom |  | With a 4 mm ball and a spring, both sized in tools/budgets and not drawn |
| Seat ring for the oil pipe's valve | 1 |  | Steel | machine then heat_treat | Custom |  |  |
| Oil pump drive gear and shaft | 1 |  | 8620 steel | machine then heat_treat | Custom |  |  |
| Oil filter element | 1 | Paper cartridge oil filter element, 30 outside x 12 inside x 24 long, flow from outside to inside | Filter paper and steel | bought | Global parts bin |  |  |
| Oil filter cap | 1 |  | 6061-T6 | turn then mill | Custom |  |  |
| Oil filter bypass valve | 1 | Spring-loaded bypass valve for a 12 mm filter bore, opening at 100 kPa, 6 mm port | Steel | bought | Off the shelf |  | Opens at 100 kPa (proposed). No valve chosen |
| Oil pressure relief valve | 1 | Screw-in oil pressure relief valve cartridge, M16 x 1.5, opening at 600 kPa, side outlet, sealed nose and sealing washer | Steel | bought | Off the shelf |  |  |
| Oil hose union | 6 |  | 6061-T6 | saw then turn | Custom |  | 6061-T6 aluminium. Turned, because the stock aluminium unions found have their hexagon at the seat and these need it 16 to 36 mm out |
| Oil cooler, 16 rows | 1 | Oil cooler, plate and fin, 16 rows, 122 mm between ports, 210 x 122 x 50 overall, M22 x 1.5 ports, such as Setrab ProLine STD series 1 | 3003 aluminium | bought | Off the shelf | Setrab ProLine Series 1, 16 rows, M22 x 1.5 ports | Lead, not ordered. Overall size documented by the seller; the mounting holes and port heights are drawn to suit (assumed). Price not recorded |
| Elbow on the oil cooler | 2 | Low 90 degree hose fitting, M22 x 1.5 with O-ring, tail for an 11 mm hose, turnable | Aluminium | bought | Off the shelf |  | No maker chosen |
| 45 degree union, pump to cooler | 1 | 45 degree aluminium hose fitting, M12 x 1.5 with O-ring and lock nut, 7 mm bore, tail for an 11 mm hose | 6061-T6 | bought | Off the shelf |  | Aluminium. No maker chosen: no stock 45 degree fitting with an M12 x 1.5 lock nut and a hose tail was found. The nearest is two pieces, an M12 x 1.5 to AN-6 adaptor and a 45 degree hose end |
| Oil hose, pump to cooler | 1 | Oil hose, 11 mm bore, PTFE with steel braid, for 1 MPa and 150 C, made to length | PTFE hose with steel braid | bought | Off the shelf |  | Made to length by a hose shop. End fittings not drawn |
| Oil hose, cooler to filter | 1 | Oil hose, 11 mm bore, PTFE with steel braid, for 1 MPa and 150 C, made to length | PTFE hose with steel braid | bought | Off the shelf |  | Made to length by a hose shop. End fittings not drawn |
| Oil thermostat valve | 1 | Screw-in thermostat valve, M18 x 1.5, wax element, closing from about 80 C, its spring letting the valve lift at about 150 kPa | Steel | bought | Global parts bin |  | No source found. The in-line thermostat blocks found are too large for the space. A wax element from another engine in a new body is the likely route (not checked) |
| Oil cooler bracket | 1 |  | 5083 aluminium | cut then weld then drill | Custom |  |  |
| Oil cooler stone guard | 1 |  | 5052 aluminium | laser then bend | Custom |  |  |
| Oil cooler heat shield | 1 |  | 304 stainless | laser then bend | Custom |  |  |
| Rubber mount, oil cooler | 4 | Rubber mount 15 x 12, M6 stud both ends | Natural rubber and steel | bought | Off the shelf |  | The hardness of the rubber is not chosen |
| Flange nut M6, oil cooler | 8 | Flange nut M6, self-locking | Steel | bought | Off the shelf |  |  |
| Screw M6, oil cooler bracket | 4 | Flange screw M6 x 14, class 8.8, with thread-locker | Steel | bought | Off the shelf |  |  |
| Crankcase breather reed valve | 1 | Reed valve, one petal, 12 mm port, on a 2 mm plate; petal of 0.15 mm 7C27Mo2 valve strip | Aluminium | machine | Custom |  | Made to the drawing. The petal is 0.15 mm compressor valve strip, 7C27Mo2 (Alleima), and is calculated in tools/breather/. No maker chosen, and no ready-made valve of this size was found |
| Breather separator plate | 1 | Separator plate, 1 mm 1.4301 sheet, with a target strip welded behind its holes | Stainless steel | laser then bend then weld | Custom |  | Laser cut and welded from 1 mm stainless sheet |
| Breather separator seal | 1 | Seal, FKM 75 Shore A, 1.5 mm sheet, bonded to the separator plate | FKM rubber | waterjet | Custom |  | Cut from 1.5 mm FKM sheet and bonded to the plate |
| Screw M4 x 8, breather valve and separator | 4 | Low head screw M4 x 8, with thread-locker | Steel | bought | Off the shelf |  |  |
| Oil jet to the cylinder head | 2 | Screw-in jet M5 x 0.8, 1.1 mm hole, 7 long, with a screwdriver slot | Brass | bought | Off the shelf |  | M5 x 0.8 with a 1.1 mm hole. A carburettor main jet with this thread may serve (recalled); none is chosen |
| O-ring, head oil riser | 2 | O-ring 4 x 1.5 mm, FKM 75 | FKM rubber | bought | Off the shelf |  |  |
| Oilway plug | 9 | Tapered screw plug M6 x 1 with hexagon socket, DIN 906, fitted flush with thread sealant | Steel | bought | Off the shelf |  |  |
| Water pump housing | 1 |  | A356-T6 | cast then heat_treat then machine | Custom |  |  |
| Water pump shaft | 1 |  | Stainless steel | machine | Custom |  |  |
| Water pump gear | 1 |  | Case-hardening steel | machine | Custom |  |  |
| Water pump impeller | 1 |  | Stainless steel | cast then machine | Custom |  | The impeller of a production pump may fit; none chosen |
| Water pump front cover | 1 |  | A356-T6 | cast then heat_treat then machine | Custom |  |  |
| Water pump bearing, 61900, 10 x 22 x 6 | 2 | Deep-groove ball bearing 10 x 22 x 6 | Bearing steel | bought | Off the shelf |  |  |
| Water pump bearing spacers | 1 |  | Aluminium 6061-T6 | turn | Custom |  |  |
| Water pump circlip, 22 mm bore | 1 | Internal circlip DIN 472, 22 x 1 | Spring steel | bought | Off the shelf |  |  |
| Water pump circlip, 10 mm shaft | 1 | External circlip DIN 471, 10 x 1 | Spring steel | bought | Off the shelf |  |  |
| Water pump oil seal, 10 x 17 x 3 | 1 | Oil seal 10 x 17 x 3 | Nitrile rubber on steel | bought | Off the shelf |  |  |
| Water pump coolant seal | 1 | Unit pump seal for a 10 mm shaft, 26 mm bore, 7.5 mm long, carbon face on ceramic | Carbon, ceramic and steel | bought | Off the shelf |  | A stand-in. The size must come from a chosen seal |
| Water pump screw, M5 x 45 | 5 | Socket head cap screw M5 x 45, class 8.8, zinc plated, fitted with thread sealant | Steel | bought | Off the shelf |  |  |
| Coolant hose, pump to front barrel | 1 | Moulded coolant hose, 16 mm bore, 2.5 mm wall, SAE J20 R4 or like it | EPDM hose with polyester braid | bought | Off the shelf |  | Moulded, 16 mm bore, 2.5 mm wall. Made to the drawn route. No supplier has been looked for |
| Coolant hose, pump to rear barrel | 1 | Moulded coolant hose, 16 mm bore, 2.5 mm wall, SAE J20 R4 or like it | EPDM hose with polyester braid | bought | Off the shelf |  | As the front hose |
| Clip for the coolant hoses | 4 | Constant-tension spring band clip for a 21 mm hose, 9 mm wide | Stainless steel 304 | bought | Off the shelf |  | Spring band for a 21 mm hose, 9 mm wide (assumed) |
| O-ring, oil gallery through the case joint, 16 x 1.5 | 1 | O-ring 16 x 1.5 mm, FKM 75 | FKM rubber | bought | Off the shelf |  | Size chosen in drafting (assumed). Decision D-61 |
| O-ring, drain through the case joint, 10 x 1.5 | 1 | O-ring 10 x 1.5 mm, FKM 75 | FKM rubber | bought | Off the shelf |  | Size chosen in drafting (assumed). Decision D-61 |
| O-ring, oil filter cap, 34 x 1.5 | 1 | O-ring 34 x 1.5 mm, FKM 75 | FKM rubber | bought | Off the shelf |  | Size chosen in drafting (assumed) |
| Finger spring washer, oil filter | 1 | Finger spring washer, 13 x 28 x 0.4, 1.4 mm high | Spring steel | bought | Off the shelf |  | Keeps the element on its seat. Load not worked out |
| O-ring, water pump spigot, 26.7 x 1.78 | 1 | O-ring 26.7 x 1.78 mm, FKM 75 | FKM rubber | bought | Off the shelf |  | Size chosen in drafting (assumed) |
| O-ring, water pump front, 41 x 1.5 | 1 | O-ring 41 x 1.5 mm, FKM 75 | FKM rubber | bought | Off the shelf |  | Size chosen in drafting (assumed) |

### Clutch, gearbox and final drive

| Part | Qty | Description to order by | Material | Process in the model | Source | Maker's number | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Primary pinion | 1 | Primary pinion, 22 teeth, from the same engine as the clutch | 8620 steel | bought | Global parts bin |  | With the clutch, else custom |
| Clutch basket with primary gear | 1 | Complete wet clutch from one production engine, donor not chosen: basket with 56-tooth primary gear, hub, plates, pressure plate and springs | A380 aluminium | bought | Global parts bin |  | Complete clutch from one engine. Leads, not chosen: docs/reference/donor-parts.md, section 5 |
| Clutch basket bearing and thrust washer | 1 |  | Bearing steel | bought | Global parts bin |  | As the basket. Drawn as one plain sleeve that stands for a needle bearing |
| Clutch hub | 1 |  | 7075-T6 | bought | Global parts bin |  | As the basket |
| Clutch plates | 1 |  | Steel and friction plates | bought | Global parts bin |  | As the basket |
| Clutch pressure plate | 1 |  | 7075-T6 | bought | Global parts bin |  | As the basket |
| Gearbox input shaft | 1 | Original RXV 450 five-speed gear set, complete: mainshaft and output shaft with all their gears, from a used engine | 8620 steel | bought | Standard XV part |  | Carried over for a prototype. A product would need its own gearbox |
| Gearbox output shaft | 1 |  | 8620 steel | bought | Standard XV part |  | Carried over for a prototype. A product would need its own gearbox |
| Output shaft collar | 1 |  | 8620 steel | bought | Standard XV part |  | Carried over with the shaft. That it is separate from the shaft is assumed |
| Gearbox loose gear | 5 |  | Case-hardened steel | bought | Standard XV part |  | First, second and third on the output shaft and fourth and fifth on the input shaft. Carried over for a prototype. A product would need its own gearbox |
| Selector drum | 1 | Original selector drum (shift cam), Aprilia AP9150004 | Cast aluminium | bought | Standard XV part | AP9150004 | Number documented (parts catalogue). A product would need its own gearbox |
| Gearbox sliding gear | 3 |  | Case-hardened steel | bought | Standard XV part |  | Comes with the gear set. Fourth and fifth on the output shaft and third on the input shaft |
| Gearbox input shaft second gear | 1 |  | Case-hardened steel | bought | Standard XV part |  | Comes with the gear set. How it is held on the shaft is not known |
| Selector shaft with its arm | 1 | Original gearshift shaft with its arm, Aprilia AP9150048 | Case-hardened steel | bought | Standard XV part | AP9150048 | Number documented (parts catalogue). Carried over with the selector |
| Selector return spring | 1 | Original gearshift return spring, Aprilia AP9150238 | Spring steel | bought | Standard XV part | AP9150238 | Number documented (parts catalogue). Carried over with the selector |
| Selector return spring pin, M10 x 1.25 | 1 | Original lock pin M10 x 1.25, Aprilia AP9150063, 25 N m | Case-hardened steel | bought | Standard XV part | AP9150063 | Number documented (parts catalogue). Carried over with the selector |
| Circlip, 15 mm selector shaft | 1 | External circlip DIN 471, 15 x 1 | Spring steel | bought | Off the shelf | AP8125853 | Number documented (parts catalogue). A standard external circlip |
| Selector drum ratchet | 1 | Original selector ratchet, Aprilia AP9150067 | Case-hardened steel | bought | Standard XV part | AP9150067 | Number documented (parts catalogue). Carried over with the selector |
| Selector ratchet screw, M8 | 1 | Original threaded pin M8 x 1.25, Aprilia AP9150043, 22 N m | Case-hardened steel | bought | Standard XV part | AP9150043 | Number documented (parts catalogue). Carried over with the selector |
| Roller 4 x 7, selector drum to ratchet | 1 | Dowel pin 4 x 7, m6 | Hardened steel | bought | Standard XV part | AP9150375 | Number documented (parts catalogue). Carried over with the selector |
| Selector pawl carrier | 1 | Original shift cam plate, Aprilia AP9150068 | Case-hardened steel | bought | Standard XV part | AP9150068 | Number documented (parts catalogue). Carried over with the selector |
| Selector pawl | 2 | Original pawl, Aprilia AP9150069 | Case-hardened steel | bought | Standard XV part | AP9150069 | Number documented (parts catalogue). Carried over with the selector |
| Selector pawl pillar | 2 | Original spring pillar, Aprilia AP9150070 | Case-hardened steel | bought | Standard XV part | AP9150070 | Number documented (parts catalogue). Carried over with the selector |
| Selector pawl spring | 2 | Original pawl spring, Aprilia AP9150064 | Spring steel | bought | Standard XV part | AP9150064 | Number documented (parts catalogue). Carried over with the selector |
| Selector pawl lock plate | 1 | Original lock plate, Aprilia AP9150073 | Steel | bought | Standard XV part | AP9150073 | Number documented (parts catalogue). Carried over with the selector. The edge that lifts the pawls is not worked out |
| Screw M6 x 12, pawl lock plate | 2 | Low-head socket screw M6 x 1 x 12 | Alloy steel 10.9 | bought | Off the shelf |  |  |
| Selector detent lever with its roller | 1 | Original index lever with roller, Aprilia AP9150044 | Case-hardened steel | bought | Standard XV part | AP9150044 | Number documented (parts catalogue). Carried over with the selector |
| Selector detent spring | 1 | Original index lever spring, Aprilia AP9150220 | Spring steel | bought | Standard XV part | AP9150220 | Number documented (parts catalogue). Carried over with the selector |
| Washer, detent lever | 1 | Washer 6.3 x 18 x 1 | Steel | bought | Standard XV part | AP9150051 | Number documented (parts catalogue). Carried over with the selector |
| Screw M6 x 14, detent lever | 1 | Low-head socket screw M6 x 1 x 14 | Alloy steel 10.9 | bought | Off the shelf |  |  |
| Selector plate | 1 |  | 6082-T6 | machine | Custom |  | New part: machined 6082-T6. It carries the original selector on the clutch side of the gearbox. Its strength is not worked out |
| Screw M6 x 20, selector plate | 4 | Low-head socket screw M6 x 1 x 20 | Alloy steel 10.9 | bought | Off the shelf |  |  |
| Ring dowel 8 x 8, selector plate | 2 | Hollow dowel 8 x 6.2 x 8 | Steel | bought | Off the shelf |  |  |
| Selector drum bearing, clutch side, 25 x 42 x 9 | 1 | Deep-groove ball bearing 25 x 42 x 9 | Bearing steel | bought | Off the shelf | AP9150365 | Number documented (parts catalogue). Standard size 61905 (recalled) |
| Selector drum bearing, generator side, 25 x 37 x 7 | 1 | Deep-groove ball bearing 25 x 37 x 7 | Bearing steel | bought | Off the shelf | AP9150364 | Number documented (parts catalogue). Standard size 61805 (recalled) |
| Selector fork, output shaft | 2 | Original selector fork, Aprilia AP9150091 | Case-hardened steel | bought | Standard XV part | AP9150091 | Number documented (parts catalogue). One moves fifth gear and the other fourth |
| Selector fork, input shaft | 1 | Original selector fork, Aprilia AP9150093 | Case-hardened steel | bought | Standard XV part | AP9150093 | Number documented (parts catalogue). Moves third gear, which selects fourth and fifth |
| Flanged bush 6 x 8 x 5, selector forks and pawl carrier | 4 | Original flanged bush 6 x 8 x 5, Aprilia AP9150060 | Case-hardened steel | bought | Standard XV part | AP9150060 | Number documented (parts catalogue). Carried over with the selector |
| Selector fork shaft, front, 72.5 mm | 1 | Original fork shaft, 72.5 mm long: Aprilia AP9150062 (72.5 mm, front) or AP9150061 (93 mm, rear) | Case-hardened steel | bought | Standard XV part | AP9150062 | Number documented (parts catalogue). Carried over with the selector |
| Selector fork shaft, rear, 93 mm | 1 | Original fork shaft, 93 mm long: Aprilia AP9150062 (72.5 mm, front) or AP9150061 (93 mm, rear) | Case-hardened steel | bought | Standard XV part | AP9150061 | Number documented (parts catalogue). Carried over with the selector |
| Gear position sensor | 1 | Original gearbox sensor, Aprilia AP9150184 | Glass-filled nylon | bought | Standard XV part | AP9150184 | Number documented (parts catalogue). Its fit in a case of this shape is drawn, not checked on a part |
| Gear sensor pillar | 1 | Original sensor pillar, Aprilia AP9150003 | Brass | bought | Standard XV part | AP9150003 | Number documented (parts catalogue). Carried over with the selector |
| Gear sensor spring | 1 | Original sensor spring, Aprilia AP9150072 | Spring steel | bought | Standard XV part | AP9150072 | Number documented (parts catalogue). Carried over with the selector |
| O-ring, gear position sensor | 1 | O-ring 23.52 x 1.78 mm, FKM 75 | FKM rubber | bought | Standard XV part | AP9150479 | Number documented (parts catalogue). The size drawn is assumed |
| O-ring, output shaft collar, 25.12 x 1.78 | 1 | O-ring 25.12 x 1.78 mm, FKM 75 | FKM rubber | bought | Off the shelf |  | Size assumed. Renew it when the collar comes off |
| Input shaft roller bearing, clutch side, NJ 205 ECP | 1 | Cylindrical roller bearing NJ 205 ECP, 25 x 52 x 15 | Bearing steel | bought | Off the shelf |  | The size of the original's ball bearing. Static rating 27 kN (documented, https://uk.rs-online.com/web/p/roller-bearings/1959642) against a load of 6.5 kN (calculated, tools/duty). Decision D-61. No price checked |
| Ball bearing 6303, 17 x 47 x 14, input shaft left and output shaft right | 2 | Deep-groove ball bearing 17 x 47 x 14 | Bearing steel | bought | Off the shelf |  | On the output shaft this is the original's size (documented). On the input shaft the original has 17 x 40 x 12; the larger one has a static rating of 6.55 kN (documented, https://uk.rs-online.com/web/p/ball-bearings/2868202) against a load of 5.2 kN (calculated, model/checks/gear_loads.py). Decision D-71. No price checked |
| Output shaft bearing, sprocket side, NUP 205 ECP | 1 | Cylindrical roller bearing NUP 205 ECP, 25 x 52 x 15 | Bearing steel | bought | Off the shelf |  | A roller bearing of the same size as the original's, which is a roller bearing too (reference data section 11): static rating 27 kN (documented, https://uk.rs-online.com/web/p/roller-bearings/2101450) against a load of 8.7 kN (calculated). No price checked |
| Input shaft spacer | 1 |  | 8620 steel | turn then heat_treat then grind | Custom |  | Stands between the clutch-side bearing and the clutch basket. The original has a spacer there (documented), whose sizes are not known |
| O-ring, input shaft spacer, 25.12 x 1.78 | 1 | O-ring 25.12 x 1.78 mm, FKM 75 | FKM rubber | bought | Off the shelf |  |  |
| Input shaft oil seal, 30 x 40 x 7 | 1 | Oil seal 30 x 40 x 7 | Nitrile rubber on steel | bought | Off the shelf |  | Runs on the input shaft spacer. A catalogue size (documented, https://uk.rs-online.com/web/p/seals/2673352). It parts two oils, so a type with a lip for each side should be asked for |
| Output shaft oil seal, 32 x 40 x 5 | 1 | Oil seal 32 x 40 x 5 | Nitrile rubber on steel | bought | Off the shelf |  | The size of the original (documented). It runs on the collar |
| Selector shaft oil seal, 15 x 21 x 3 | 1 | Oil seal 15 x 21 x 3 | Nitrile rubber on steel | bought | Off the shelf | AP9150393 | The size of the original's AP9150393 (documented) |
| Output bearing retaining plate | 1 |  | Steel | laser | Custom |  |  |
| Screw M5 x 12, retaining plate, water pump, drum bearings and gear sensor | 7 | Button head screw M5 x 12, class 10.9, with thread-locker | Steel | bought | Off the shelf |  |  |
| Front sprocket | 1 | Front sprocket, 520 chain, 15 teeth, 25 mm spline | Steel | bought | Off the shelf |  |  |
| Clutch spring | 6 | Clutch spring, 2.8 mm chrome-silicon wire, 14.5 mean diameter, 6.5 working coils, 38.3 free length | Chrome-silicon-vanadium spring steel | bought | Global parts bin |  | With the clutch chosen. Draft size from model/checks/clutch.py |
| Clutch lifter plate | 1 |  | 7075-T6 | bought | Global parts bin |  | As the basket |
| Clutch hub nut with lock washer | 1 | Nut M20 x 1.5, thin, 30 across flats, with a lock washer | Steel | bought | Standard XV part |  | Carried over with the input shaft. The thread is assumed |
| Clutch lifter plate screw | 6 | Countersunk socket screw M6 x 14, ISO 10642, with thread-locker | Alloy steel 10.9 | bought | Off the shelf |  |  |
| Clutch release bearing | 1 | Thrust needle bearing AXK 1226, 12 x 26 x 2, with two washers AS 1226 | Bearing steel | bought | Off the shelf |  | The size of the original's (documented, reference data section 11) |
| Clutch release piece | 1 |  | 52100 steel, hardened | turn then mill then grind | Custom |  |  |
| Clutch release shaft and arm | 1 |  | 4140 steel, hardened | turn then mill then weld then grind | Custom |  |  |
| Release shaft needle bearing, 12 mm | 1 | Deep-groove ball bearing 12 x 16 x 10 | Bearing steel | bought | Off the shelf |  | The size of the original's (documented). Drawn as a plain ring |
| Release shaft needle bearing, 8 mm | 1 | Deep-groove ball bearing 8 x 12 x 10 | Bearing steel | bought | Off the shelf |  | The size of the original's (documented). Drawn as a plain ring |
| Release shaft bush | 1 | Deep-groove ball bearing 12 x 14 x 10 | Bearing steel | bought | Off the shelf |  | Plain bush 12 x 14 x 10. Drawn with the ball bearing part |
| Release shaft oil seal, 12 x 19 x 5 | 1 | Oil seal 12 x 19 x 5 | Nitrile rubber on steel | bought | Off the shelf |  | The size of the original's AP9150384 (documented) |

### Fuel, ignition and electrical

| Part | Qty | Description to order by | Material | Process in the model | Source | Maker's number | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Throttle body | 2 | Throttle body, 38 mm, with two-screw flange, butterfly, cable lever and position sensor | A380 aluminium | bought | Global parts bin |  |  |
| Inlet spacer | 2 |  | Phenolic-cotton laminate | machine | Custom |  | 4 mm of cotton-phenolic laminate (assumed), to slow heat passing from the head to the throttle body |
| Inlet O-ring, 42 x 2 | 4 | O-ring 42 x 2 mm, FKM 75, fuel resistant | FKM rubber | bought | Off the shelf |  | Fluorocarbon rubber for petrol (assumed). One each side of each spacer |
| Throttle body screw, M6 x 25 | 4 | Socket head cap screw M6 x 25, class 8.8, zinc plated | Steel | bought | Off the shelf |  | Two for each throttle body |
| Fuel injector | 2 | Fuel injector, compact top-feed pattern, 14 mm O-rings, with connector | Steel and plastic | bought | Off the shelf |  | Lead, not chosen: Bosch EV14; the maker publishes a model. See docs/reference/donor-parts.md, section 6 |
| Injector fuel cap | 2 | Fuel rail cap for one top-feed injector, 14 mm bore, 8 mm hose tail, one M5 fixing | 6061-T6 | turn then mill then coat | Custom |  |  |
| Fuel cap screw | 2 | Socket head cap screw M5 x 14, class 8.8, with a spring washer | Steel | bought | Off the shelf |  |  |
| Spark plug | 2 | NGK MAR8B-JDS, thread M10 x 1, reach 19 mm, hexagon 14 mm | Steel | bought | Off the shelf | NGK MAR8B-JDS | M10 x 1, 19 mm reach, 14 mm hexagon, https://www.napaonline.com/en/p/NGK8765. The 16 mm hexagon of the original's CR8EB leaves no room for a socket (D-46). Heat range 8, as the original's; the colder MAR9B-JDS is the next step (D-70) |
| Spark plug cap, 5 kOhm | 2 |  | Glass-filled polyester, silicone rubber ends | mold | Custom |  | Made to the drawing, because no published cap size was found for the 20 mm tube (#285) |
| Ignition lead, 7 mm | 2 | Ignition lead, 7 mm, silicone insulation, with a copper core | Silicone-insulated ignition lead | bought | Off the shelf |  | Silicone insulation, copper core. About 290 mm to the front coil and 650 to 700 mm to the rear one, by the shortest route (D-76). The Aprilia coil is drawn with its own lead, whose length is not published |
| Alternator rotor | 1 |  | 34CrNiMo6 steel, hardened and tempered | machine then heat_treat then grind | Custom |  | Hub, web and shell in one piece, with eleven teeth for the crank position sensor. Inertia 2,007 kg mm2 with its magnets (calculated, decision D-52) |
| Alternator rotor magnets, set of 12 | 1 | Twelve arc magnets, 46.5 mm inner radius, 3 thick, 24 long, N38EH, north and south in turn | Neodymium magnet | bought | Global parts bin |  | N38EH, north and south in turn, glued with an epoxy rated for 180 °C (decision D-74) |
| Alternator stator core | 1 | Stator core, 18 teeth, 91 outside, 40 bore, 14 long, sheet 0.35 mm, made to order | Electrical steel sheet, 0.35 mm | bought | Custom |  | Made to order: no published stator was found that fits (decision D-74) |
| Alternator stator winding | 1 | Eighteen coils of 11 turns, 1.12 mm copper wire of class 220, six coils in series for each phase, star, impregnated, made to order | Copper wire and insulation | bought | Custom |  | Eighteen coils of 11 turns, wound on the core by the same maker. Needs a series regulator (decision D-74) |
| Stator wires, part of the stator | 1 | Three 3 mm wires, part of the stator | Copper wire and insulation | bought | Global parts bin |  | Come with the stator |
| Grommet, stator wires | 1 | Moulded grommet, 13 x 8 with a 17 x 2 flange, for three 3 mm wires | FKM rubber | bought | Off the shelf |  | The size is assumed. No supplier has been looked for |
| Crank position sensor | 1 | Bosch Motorsport IS-C inductive speed sensor, M10 x 1, F 02U V02 436-01 | Steel and copper | bought | Off the shelf | F 02U V02 436-01 | Bosch Motorsport IS-C, M10 x 1. Gap 0.8 mm. Its data are for a wheel of 60 teeth less two, so it has to be tried on this rotor. [Referenced page](https://www.bosch-motorsport.com/media/downloads/inductive_speed_sensor_is-c.pdf), read 2026-12-25 |
| Locknut and sealing washer, crank position sensor, M10 x 1 | 1 | Thin nut M10 x 1, 17 across the flats, 5 high, with bonded sealing washer 10 x 16 x 1.5 | Steel | bought | Off the shelf |  |  |
| Stator screw, M5 x 16 | 3 | Socket head cap screw M5 x 16, class 8.8 | Steel | bought | Off the shelf |  | Three on a 54 mm circle (decision D-74) |
| Starter motor | 1 | Starter motor, 12 V, 480 W as on the Yamaha WR450F, 9-tooth module 1 pinion | Starter motor | bought | Global parts bin |  | First choice: Yamaha WR450F 2003 to 2006, 5TJ-81890-00-00. It does not fit the model yet (D-75). See docs/reference/donor-parts.md, section 5 |
| Starter gear with one-way clutch | 1 | Starter driven gear, 54 teeth, module 1.5, with a 38.09 mm hub for a sprag clutch and a 30 mm bore for needles | 8620 steel | bought | Custom |  | Made to order: no donor with these teeth and centres was found (D-75) |
| Starter double idler | 1 | Starter double idler, 57 teeth module 1 with 10 teeth module 1.5 | Steel | bought | Custom |  | Made to order: no donor with these teeth and centres was found (D-75) |
| Starter idler | 1 | Starter idler, 45 teeth module 1 | Steel | bought | Custom |  | Made to order: no donor with these teeth and centres was found (D-75) |
| One-way clutch sprag cage | 1 | Sprag cage for a 38.09 mm inner and a 54.75 mm outer track, 13 wide, such as GMN FE 8038 Z 13 | Bearing steel | bought | Off the shelf |  | GMN FE 8038 Z 13, 333 N m (documented, D-75). Formsprag lists DC3809A for the same tracks, 16 mm wide, at 275 N m (documented) |
| One-way clutch ring | 1 |  | 8620 steel | turn then heat_treat then grind | Custom |  | From the donor if a complete starter drive is used |
| One-way clutch screw | 6 | Countersunk socket screw M6 x 10, class 10.9 | Steel | bought | Off the shelf |  |  |
| Needle cage for the starter gear | 1 | Needle roller cage 26 x 30 x 13 | Bearing steel | bought | Off the shelf |  |  |
| Thrust washer for the starter gear | 2 | Thrust washer 28.2 x 35.6 x 0.9 | Hardened steel | bought | Off the shelf |  |  |
| Rotor nut and washer | 1 | Nut M18 x 1.5, class 10, 27 across the flats, 8 high, with hardened washer 18.5 x 32 x 3 | Steel | bought | Off the shelf |  | M18 x 1.5, tightened to 200 N m (calculated, decision D-52) |
| Starter double idler pin | 1 |  | Case-hardened steel | turn then heat_treat then grind | Custom |  |  |
| Starter idler pin | 1 |  | Case-hardened steel | turn then heat_treat then grind | Custom |  |  |
| Starter idler circlip | 2 | External circlip for a 9 mm shaft, 1 mm | Spring steel | bought | Off the shelf |  |  |
| Starter and cover screw M6 x 16 | 3 | Socket head cap screw M6 x 16, ISO 4762, class 8.8, zinc plated | Steel | bought | Off the shelf |  | Two for the starter and one for the alternator cover |
| O-ring, starter nose, 22 x 2 | 1 | O-ring 22 x 2 mm, FKM 75 | FKM rubber | bought | Off the shelf |  |  |

## Custom engine: parts not drawn

| Part | Group | Qty | Quantity is | Source | Maker's number | Note |
| --- | --- | --- | --- | --- | --- | --- |
| Ignition coil | Fuel, ignition and electrical | 2 | documented | Standard XV part | AP9100429 | The original's own coil, in its own place on the frame. Not drawn. A 3 ohm Dynatek coil is the alternative if the lead is too short (D-76) |
| Engine mount bolts with nuts | Cases | 2 | documented | Standard XV part |  | Reuse the bike's. Sizes in the reference data, section 6 |
| Clutch cable | Clutch, gearbox and final drive | 1 | assumed | Off the shelf |  | Not drawn. To suit a 44 mm arm |
| Exhaust pipe flange, seal ring and screws | Fuel, ignition and electrical | 2 | assumed | Custom |  | One set for each head; not drawn, because the exhaust pipe that they belong to is not drawn. The heads have the original's socket and two threads (measured on the scan; M6 assumed) |
| Inlet rubber | Fuel, ignition and electrical | 2 | assumed | Off the shelf |  |  |
| Fuel hose, pump and pressure regulator | Fuel, ignition and electrical | 1 | assumed | Off the shelf |  | One set |
| Engine control unit | Fuel, ignition and electrical | 1 | assumed | Off the shelf |  | Must hold a rev limit |

## Modified original

Only parts that are expected to be changed, renewed or measured are listed.

### Cases

| Part | Qty | Quantity is | Action | Source | Maker's number | Supply | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Crankcase, pair | 1 | documented | keep | Standard XV part | CM155401 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/crankcase-i): no longer available | The Enduro 450 number in the 2009-2011 RXV catalogue. CM155402 is Motard 450. Two dealers price the Enduro 550 pair, AP9150239 (read 2026-12-23): EUR 1399.29 with 3-6 days at oemmotorparts.com, and USD 1653.80 at motorcyclespareparts.eu. Stock is not confirmed, and whether 450 parts fit those cases is not known |
| Engine gasket kit | 1 | assumed | renew | Off the shelf | Athena P400010850027 | [brixiamoto.com](https://www.brixiamoto.com/en/athena-complete-engine-gasket-kit-p400010850027-294735.html): shipped within 5 days, EUR 240.00 | Listed for the RXV 450. Contents not itemised, so it may repeat the head and cover gaskets listed below. No oil seals. P400010850028 is the 550 kit |
| Engine oil seal kit | 1 | assumed | renew | Off the shelf | Athena P400010400027 | [brixiamoto.com](https://www.brixiamoto.com/en/athena-engine-oil-seal-kit-p400010400027-278304.html): shipped within 5 days, EUR 130.30 | Listed for the RXV 450. Contents not itemised, so whether it includes the pump seals is not known |
| Main bearing half-shells | 4 | documented | keep | Standard XV part |  | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/crankcase-i): no longer available | Selected by class mark: AP9150457 yellow, AP9150456 blue, AP9150324 green. A second dealer, oemmotorparts.com, prices the blue one at EUR 54.45, with no stock shown; motorcyclespareparts.eu lists all three as no longer available (read 2026-12-23). Custom if worn. Kawasaki shells are reported as substitutes, all needing machining: numbers in reference data section 12 |

### Crank train

| Part | Qty | Quantity is | Action | Source | Maker's number | Supply | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Crankshaft | 1 | assumed | keep | Standard XV part | 8910375 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/drive-shaft): no longer available | The owner's crank was sprayed with new metal and reground to size in a rebuild (recalled by the owner, decision D-18). The 2009-2011 RXV catalogue gives 8551015 for the 450; 8910375 is the number the dealer lists, taken as its replacement (inferred). 8553745 is the 550 |
| Connecting rod | 2 | documented | keep | Standard XV part | 855530 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/drive-shaft): backorder, EUR 480.70 | Renew if out of limits. Length estimated for the 450 and documented for the 550: docs/reference/donor-parts.md, section 1 |
| Rod bolt | 4 | documented | renew | Off the shelf |  |  | Genuine AP9150127 is no longer available at aprilia-parts.nl (read 2026-12-23). Match a bought bolt to the rod. Thread: reference data section 4. Owners report cutting down Volkswagen bolts, with no strength check (reference data section 12). Tightening: decision D-18 |
| Big-end half-shells | 4 | documented | renew | Standard XV part |  | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/drive-shaft): available | Selected by class mark: AP9150323 green EUR 36.86, AP9150455 yellow EUR 26.31, AP9150454 blue no longer available. Kawasaki shells are reported as substitutes, all needing machining: numbers in reference data section 12 |
| Piston, lower compression | 2 | documented | replace | Custom |  |  | Genuine 896572 is no longer available at two dealers. No ready-made 450 set was found: T12 Tech (t12tech.com) lists forged Wossner pistons for the 550 only. CP quoted USD 320 each in 2020 for made-to-order pistons on the 450's 16 mm pin (reported in the referenced forum thread, not known to have been made). The original crown height is needed to order. A third ring if it fits. Leads, not chosen: KTM 250 and Husqvarna 250 pistons share the bore and pin. See docs/reference/donor-parts.md, section 2. Early flat-top originals are not to be reused: decision D-18. [Referenced page](https://www.apriliaforum.com/forums/archive/index.php/t-357921.html), read 2026-12-23 |
| Piston ring set | 2 | documented | replace | Off the shelf |  |  | Chosen with the piston. Genuine sets for the original piston: AP9150123, 851298 |
| Gudgeon pin | 2 | documented | replace | Custom |  |  | Supplied with the piston |
| Flywheel weight | ? |  | add | Custom |  |  | The crank taper and nut must carry it; not calculated |
| Stator screw M5 | 6 | assumed | renew | Off the shelf |  |  | Draft choice, decision D-18. Refit with Loctite 270. Head type and length not read; measure the old ones |

### Cylinders and heads

| Part | Qty | Quantity is | Action | Source | Maker's number | Supply | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cylinder barrel | 2 | documented | keep | Standard XV part | AP9150007 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/cylinder-with-piston): no longer available | Replate |
| Barrel spigot O-ring | 2 | documented | renew | Off the shelf | AS568-152 |  | The 2009-2011 SXV catalogue gives AP9150343 as 82.22 x 2.62 mm, which is the standard size AS568-152. The original rubber compound was not found; FKM is stocked |
| Cylinder head | 2 | documented | keep | Standard XV part | AP9150317 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/cylinder-head): no longer available |  |
| Head bolt M10 x 58.5 | 8 | documented | renew | Standard XV part | AP9150112 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/cylinder-head): available, EUR 27.47 |  |
| Head gasket | 2 | documented | renew | Off the shelf | Centauro 411B03010 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts/411b03010-centauro-cylinder-head-gasket-1430160): backorder, EUR 50.43 | Listed as replacing 855034, which the catalogue gives as the 450 gasket and which is no longer available. Its thickness was not read. 855035 is the 550 gasket |
| Head cover gasket | 2 | documented | renew | Standard XV part | AP9150010 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/cylinder-head): available, EUR 7.74 |  |

### Valve gear

| Part | Qty | Quantity is | Action | Source | Maker's number | Supply | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Inlet valve | 4 | documented | renew | Standard XV part | AP9150022 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/valves): backorder, EUR 112.69 | Lead if none can be bought, not chosen: Honda CRF250R, needing work. See docs/reference/donor-parts.md, section 4 |
| Exhaust valve | 4 | documented | renew | Standard XV part | AP9150023 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/valves): backorder, EUR 108.45 | Lead if none can be bought, not chosen: Honda CRF250R, needing work. See docs/reference/donor-parts.md, section 4 |
| Valve stem seal | 8 | documented | renew | Standard XV part | AP9150104 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/valves): available, EUR 5.09 |  |
| Valve spring, wound for a lower rev limit | 8 | documented | replace | Custom |  |  | Genuine: AP9150024 inlet on backorder, AP9150025 exhaust no longer available, at aprilia-parts.nl (read 2026-12-23). Wear limits on free length: reference data section 9 |
| Lower spring seat | 8 | documented | keep | Standard XV part | AP9150028 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/valves): no longer available |  |
| Upper spring retainer | 8 | documented | keep | Standard XV part | 891170 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/valves): available, EUR 24.27 |  |
| Valve collet, half | 16 | documented | keep | Standard XV part | AP9150106 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/valves): no longer available |  |
| Inlet bucket, DLC-coated | 4 | documented | renew | Standard XV part | 855632 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/valves): available, EUR 69.41 | Draft choice, decision D-18: only if the rebuild did not fit coated ones. 855632 replaces AP9150107; whether it is the DLC-coated part was not confirmed, so ask before ordering. If not, have new ones coated |
| Front camshaft | 1 | documented | keep | Standard XV part | 8510025 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/front-cylinder-timing-system): no longer available | The page marks this number 450 Enduro and 550 Motard. 8510005 is offered instead at EUR 587.26; its cam timing was not read |
| Rear camshaft | 1 | documented | keep | Standard XV part | 8510035 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/rear-cylinder-timing-system): no longer available | The page marks this number 450 Enduro. 8510015 (550 Motard) is offered at EUR 524.79 |
| Exhaust rocker | 2 | documented | keep | Standard XV part | AP9150096 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/front-cylinder-timing-system): no longer available | One per head |

### Timing drive

| Part | Qty | Quantity is | Action | Source | Maker's number | Supply | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cam chain | 2 | documented | renew | Standard XV part | AP9150133 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/front-cylinder-timing-system): no longer available | The catalogue gives AP9150133 as the 450 chain and AP9150327, still on sale, as the 550 chain. KMC 2034LN-82 is sold for the 550; one page (3pracing.com, read 2026-12-23) also names the 450 in its title only, so it is unconfirmed. Count the links and measure the pitch of the old chain |
| Cam chain tensioner | 2 | documented | renew | Standard XV part | AP9150140 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/front-cylinder-timing-system): backorder, EUR 47.38 |  |
| Chain guide plate | 2 | documented | renew | Standard XV part | AP9150011 | [eBay UK seller](https://www.ebay.co.uk/itm/284087217926): one left, GBP 9.99 | The catalogue gives this as the 450 plate. Two are needed. Postage was GBP 22.82. AP9150300 is the 550 plate. The MXV 450 uses 851346, still on sale (documented, motorcyclespareparts.eu, read 2026-12-23); unconfirmed, no length found |
| Chain guide | 2 | documented | renew | Standard XV part | AP9150012 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/front-cylinder-timing-system): no longer available | The catalogue calls it a chain tensioner sliding block. The 450, 550 and MXV 450 all use this number, so no other model supplies it. Custom if none is found |
| Cam timing gear, 22 teeth | 2 | documented | keep | Standard XV part | AP9150506 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/front-cylinder-timing-system): backorder, EUR 71.64 |  |
| Timing gear, 20 teeth | 1 | documented | keep | Standard XV part | AP9150273 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/transmission-shaft): backorder, EUR 360.42 |  |
| Timing gear, 40 teeth | 1 | documented | keep | Standard XV part | AP9150285 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/transmission-shaft): no longer available | The MXV 450 has a different gear set (21-tooth shaft and gears), and its large gear AP9150290 is also no longer available (documented, motorcyclespareparts.eu, read 2026-12-23). Custom if worn |
| Timing lay shaft | 1 | documented | keep | Standard XV part | 851009 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/transmission-shaft): no longer available | The MXV 450 shaft 851008 has 21 teeth, not 20 (documented, motorcyclespareparts.eu, read 2026-12-23), so it does not replace this one alone. Custom if worn |
| Timing lay shaft needle bearing | 1 | documented | renew | Off the shelf | RNA4900 |  | The catalogue gives 85106R as 14 x 22 x 13 mm; it is no longer available. RNA4900 is a standard bearing of that size. Speed, load and oil feed not checked |

### Lubrication and cooling

| Part | Qty | Quantity is | Action | Source | Maker's number | Supply | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Larger oil tank | 1 | assumed | replace | Custom |  |  |  |
| Oil filter | 1 | assumed | renew | Standard XV part | AP9150166 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/lubrication): available, EUR 18.13 | The same page offers K&N KN563 at EUR 9.44 |
| Oil pump rotor pair, 19 mm | 1 | assumed | renew | Standard XV part | AP9150157 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/oil-pump): available, EUR 78.89 |  |
| Oil pump rotor pair, 8 mm | 1 | assumed | renew | Standard XV part | AP9150291 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/oil-pump): available, EUR 58.19 |  |
| Oil pump shaft seal, 19 x 10 x 7/5.5 | 1 | assumed | renew | Standard XV part | AP9150385 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/oil-pump): available, EUR 28.21 | Whether this is the seal named in bulletin 2006-Q04 was not checked |
| Oil pump housings | 2 | assumed | keep | Standard XV part |  | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/oil-pump): no longer available | AP9150158 and AP9150217 |
| Water pump shaft seals | 2 | assumed | renew | Standard XV part |  | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/water-pump): available | AP9150443 at EUR 12.67 and 851013 at EUR 12.91 |
| Water pump impeller | 1 | documented | keep | Standard XV part | AP9150132 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/water-pump): no longer available |  |

### Clutch, gearbox and final drive

| Part | Qty | Quantity is | Action | Source | Maker's number | Supply | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Primary pinion, 22 teeth | 1 | documented | keep | Standard XV part | AP9150210 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/drive-shaft): backorder, EUR 787.35 | Taken as the primary pinion from its place in the drawing (inferred); the page titles it a front sprocket. Tooth count from the reference data, section 3 |
| Clutch friction plates, set of 8 | 1 | documented | renew | Standard XV part | AP8176214 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/clutch-i): available, EUR 194.60 | Reported to be the same plate as the Honda CRF450R (reference data section 12). Diameters not found |
| Clutch steel plates, set of 7 | 1 | documented | renew | Standard XV part | AP8176215 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/clutch-i): available, EUR 86.79 |  |
| Clutch spring | 6 | documented | renew | Standard XV part | AP9150194 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/clutch-i): available, EUR 11.18 |  |
| Gearbox, complete | 1 | assumed | keep | Standard XV part |  |  | Kept whole, apart from the clutch-end bearing in the next row. Aprilia's bearing beside the sprocket, AP9150363, is a roller bearing: do not renew it with a 6205 ball bearing (reference data section 11). The RXV shafts AP9150256 (12 teeth) and AP9150311 are no longer available at aprilia-parts.nl (read 2026-12-23). Its input shaft gears are listed there, on backorder or available, at EUR 32.67 to 181.98 each |
| Input shaft bearing, clutch end, 25 x 52 x 15 | 1 | documented | replace | Off the shelf | SKF NUP 205 ECP |  | Decision D-30. Replaces ball bearing AP9150360 of the same size. Buy only after confirming on the parts what holds the shaft endways. No price checked. [Referenced page](https://uk.rs-online.com/web/p/roller-bearings/2101450), read  |
| Front sprocket, 15 teeth | 1 | assumed | renew | Off the shelf |  |  | Standard size, kept by decision D-15. A 16-tooth sprocket was set aside: an SXV 550 owner reports no clearance to the swingarm. Genuine AP9100600 is the 16-tooth part and is no longer available at aprilia-parts.nl (read 2026-12-23) |
| Rear sprocket, 44 teeth | 1 | assumed | replace | Off the shelf |  |  | Size chosen in decision D-15. AP9100932 is a 44-tooth ring listed for the Van den Bosch supermoto version (parts catalogue 2006-07); its fit on the RXV hub is not checked |

### Fuel, ignition and electrical

| Part | Qty | Quantity is | Action | Source | Maker's number | Supply | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Throttle bodies and ECU | 1 | assumed | keep | Standard XV part | 853519 | [aprilia-parts.nl](https://aprilia-parts.nl/en/parts-catalog/aprilia-rxv-sxv-450-550-2008/throttle-body): no longer available | The European 450 number. New map. The US number 855213 is offered at EUR 496.10 |
| Spark plug | 2 | assumed | renew | Off the shelf | NGK CR8EB |  | Number from the service manual, reference data section 2. One per head assumed |

## Gaps

| Option | Gap | Parts |
| --- | --- | --- |
| Modified original | Bought part with no maker's number | Main bearing half-shells; Rod bolt; Big-end half-shells; Piston ring set; Stator screw M5; Oil pump housings; Water pump shaft seals; Gearbox, complete; Front sprocket, 15 teeth; Rear sprocket, 44 teeth |
| Modified original | Quantity not known | Flywheel weight |
| Custom engine | Bought part with no maker's number | Case joint screw M6; Case joint screw M7; Ring dowel, case joint; Ring dowel, case joint at screws 14 and 16; Ring dowel, cylinder head; Dowel pin 4 x 10, barrel to case and cam cap; O-ring, barrel spigot; Main bearing half-shells, pair; Guard screw; Small-end bush; Dowel pin, rod cap; Big-end half-shells, pair; Piston; Gudgeon pin; Gudgeon pin circlip; Stop pin, main shell; Crank thrust washer, inner; Crank thrust washer, outer; Shim between the primary pinion and the timing gear; Key, primary pinion and timing gear; Primary nut and washer; Key, alternator rotor; Piston ring; Head stud nut; Head stud washer; O-ring, spark plug tube, 21.95 x 1.78; Inlet valve; Exhaust valve; Inlet valve seat; Exhaust valve seat; Valve spring; Spring retainer; Collets, inlet valve; Collets, exhaust valve; Shim, inlet valve; Shim, exhaust valve; Guide, inlet valve; Guide, exhaust valve; Stem seal, inlet valve; Stem seal, exhaust valve; Thrust washer, exhaust rocker; Bucket tappet; Cam cap screw; Decompressor spring; Cam chain; Dowel pin, tensioner blade; Shoulder screw for the chain guide and blade; Cam chain tensioner; Tensioner plunger, front; Tensioner plunger, rear; Tensioner screw; Lay shaft bearing, left; Lay shaft bearing, right; Lay shaft circlip; Key, lay shaft gear; Thrust washer, lay shaft; Screw M6 with a low head, lay shaft left sprocket and valve covers; Screw, cam sprocket; Screw M5 x 16 with a low head, oil pump cover; Timing pin, cam sprocket; Oil filter element; Oil filter bypass valve; Oil pressure relief valve; Elbow on the oil cooler; 45 degree union, pump to cooler; Oil hose, pump to cooler; Oil hose, cooler to filter; Oil thermostat valve; Rubber mount, oil cooler; Flange nut M6, oil cooler; Screw M6, oil cooler bracket; Screw M4 x 8, breather valve and separator; Oil jet to the cylinder head; O-ring, head oil riser; Oilway plug; Water pump bearing, 61900, 10 x 22 x 6; Water pump circlip, 22 mm bore; Water pump circlip, 10 mm shaft; Water pump oil seal, 10 x 17 x 3; Water pump coolant seal; Water pump screw, M5 x 45; Coolant hose, pump to front barrel; Coolant hose, pump to rear barrel; Clip for the coolant hoses; O-ring, oil gallery through the case joint, 16 x 1.5; O-ring, drain through the case joint, 10 x 1.5; O-ring, oil filter cap, 34 x 1.5; Finger spring washer, oil filter; O-ring, water pump spigot, 26.7 x 1.78; O-ring, water pump front, 41 x 1.5; Primary pinion; Clutch basket with primary gear; Clutch basket bearing and thrust washer; Clutch hub; Clutch plates; Clutch pressure plate; Gearbox input shaft; Gearbox output shaft; Output shaft collar; Gearbox loose gear; Gearbox sliding gear; Gearbox input shaft second gear; Screw M6 x 12, pawl lock plate; Screw M6 x 14, detent lever; Screw M6 x 20, selector plate; Ring dowel 8 x 8, selector plate; O-ring, output shaft collar, 25.12 x 1.78; Input shaft roller bearing, clutch side, NJ 205 ECP; Ball bearing 6303, 17 x 47 x 14, input shaft left and output shaft right; Output shaft bearing, sprocket side, NUP 205 ECP; O-ring, input shaft spacer, 25.12 x 1.78; Input shaft oil seal, 30 x 40 x 7; Output shaft oil seal, 32 x 40 x 5; Screw M5 x 12, retaining plate, water pump, drum bearings and gear sensor; Front sprocket; Throttle body; Inlet O-ring, 42 x 2; Throttle body screw, M6 x 25; Fuel injector; Fuel cap screw; Ignition lead, 7 mm; Alternator rotor magnets, set of 12; Stator wires, part of the stator; Grommet, stator wires; Locknut and sealing washer, crank position sensor, M10 x 1; Stator screw, M5 x 16; Starter motor; One-way clutch sprag cage; One-way clutch screw; Needle cage for the starter gear; Thrust washer for the starter gear; Rotor nut and washer; Starter idler circlip; Starter and cover screw M6 x 16; Valve cover screw M6 x 20; Valve cover screw M6 x 50; Alternator cover screw M6 x 25; Clutch cover screw M6 x 30; Ring dowel, side covers; O-ring, starter nose, 22 x 2; Engine mount bolts with nuts; Clutch spring; Clutch lifter plate; Clutch hub nut with lock washer; Clutch lifter plate screw; Clutch release bearing; Release shaft needle bearing, 12 mm; Release shaft needle bearing, 8 mm; Release shaft bush; Release shaft oil seal, 12 x 19 x 5; Clutch cable; Inlet rubber; Fuel hose, pump and pressure regulator; Engine control unit |
| Custom engine | Quantity not known | none |
| Modified original | Needs renewing or adding, but listed as no longer available | Cam chain; Chain guide |
| Custom engine | Model says made, source says bought | Piston |
| Custom engine | Model says bought, source says custom | Crank balance plug; Head stud; Head gasket; Exhaust rocker roller; Spacer, lay shaft bearing to left sprocket; Alternator stator core; Alternator stator winding; Starter gear with one-way clutch; Starter double idler; Starter idler |
