# Donor parts, part models and estimated sizes

Second search for the original engine's sizes, for models of parts, and for parts from other engines that could stand in on either engine (issue [#123](https://github.com/rjbarbour/aprilia-450/issues/123)). Read 2026-12-23. The first search is in [`engine-reference-data.md`](engine-reference-data.md), sections 9 to 14.

Everything here is a lead. No part has been chosen, bought or tried. Matching sizes do not prove that a part fits or lasts. Prices and stock are as the page showed them that day.

## 1. Sizes of original parts

### Connecting rod

| Engine | Size | Status |
|---|---|---|
| 550 (SXV, RXV 2006–14) | Centre distance 94 mm; big-end bore 38.006; pin 17; width 14.94 at the small end and 19.94 at the big end; 8 mm bolts; 297 g, "matches stock weight" | Documented for Carrillo's replacement rod PSR7078, [catalogue p. 125](https://cp-carrillo-catalog.cld.bz/CP-CARRILLO-CATALOG/125/). It fits the 550, so the original should share the centre distance and bores (inferred) |
| 450 | Centre distance about 89 to 90 mm, likely range 87 to 92 | Calculated from a [dealer's photograph of rod 855530](https://www.af1racing.com/OEM-Aprilia-Connecting-Rod-855530), scaled from its two bores, taken as 38 and 16 mm |
| 450 | Centre distance about 89 mm, range 85 to 92 | Calculated from the crank section on p. 13 of Aprilia's 2003 technical course, at the scale set in issue [#17](https://github.com/rjbarbour/aprilia-450/issues/17). The drawing has no dimensions, and that scale assumes a 450 is drawn |

The two estimates for the 450 agree, but neither is good enough to order a rod. Carrillo's page lists no 450 rod. [JSD Machineworks](https://jsdmachineworks.com/aprilia-sxv550-rxv550-carrillo-rods-set-of-2/) sells the 550 pair at USD 703.46, made to order in 6 to 8 weeks (documented).

### Piston crown height

This is the distance from the pin centre to the crown. It is still not known. For the 450 the same drawing gives about 15 mm to the crown's edge. Taking the crank throw and the rod from the case deck height gives about 20 mm (calculated from the figures in issue #17). The two disagree by more than their use allows, so a piston cannot be ordered from them. One original piston, measured, would settle it.

### Valves

Calculated from the same drawing, which shows one pair of valves. They are drawn under buckets, and only the inlet valves have buckets (reference data section 4), so they are probably the inlet pair (inferred).

| Item | Estimate |
|---|---|
| Head diameter | 28 to 33 mm |
| Overall length | 76 to 88 mm |
| Distance between the pair | about 35 mm |

The scale was tested on the bucket, which comes out at 25 mm against the size in reference data section 9. No lift could be read. These are good enough to rule donor valves out, not to order them.

### Main bearings in one rebuild

A photograph in ApriliaForum thread [t-282252](https://www.apriliaforum.com/forums/archive/index.php/t-282252.html) shows an engine of this family with [a ball main bearing held by a plate](https://i.imgur.com/TXyHHe1.jpg). The service manual describes plain main bearings. The owner calls the motorcycle an "SMXV", so the cases may come from the MXV 450 motocross model (inferred). The bearing's size is not given.

## 2. Donor pistons, 76 mm bore

The original 450 has the same bore and a 16 mm pin (reference data sections 2 and 9). Pins and crown heights are from [Wössner's 2014 catalogue](https://www.lasleeve.com/downloads/Wossner-Motorcycle-catalog-2014.pdf) (documented).

| Engine | Kit | Pin, mm | Crown height, mm | Remarks |
|---|---|---|---|---|
| KTM 250 SX-F 2006–12, EXC 250 Racing 2006–13 | 8645DA | 16 | 19.5 | 12.9:1 in the KTM |
| Husqvarna TC/TE/TXC 250 2006–09 | 8650DA | 16 | 20.0 | 13:1 in the Husqvarna. [ProX's page](https://www.pro-x.com/product/prox-piston-kit-4-stroke-mm-304/) for its own kit gives 12.00 mm, which conflicts |
| Husqvarna TC/TE 250 2003–05 | 8576DA | 16 | 23.5 | 12.9:1 in the Husqvarna. [USD 214](https://wossnerpistons.com/products/8576); stock not shown |
| Kawasaki ZX-10R 2004–13 | | 17 | 22.7 | Custom engine only |
| Honda CBR1000RR 2008–11 | | 17 | 23.5 | Custom engine only |

- **Modified original.** The first two are the closest found: right bore, right pin, and a crown height near the higher of the two estimates in section 1. Valve pockets, skirt length, mass and the resulting compression ratio are not checked. The valve angles differ between makers, so the pockets may need recutting or may not suit.
- **Custom engine.** The model's crown height and pin are free to change, so any of the five could be designed round.

## 3. Donor rods, custom engine

The original's big-end bore is common to several Suzuki rods, which would let the custom crank use shells in large supply.

| Rod | Centre distance | Big-end bore | Pin | Big-end width | Source |
|---|---|---|---|---|---|
| Suzuki GSX-R1000 2001–04, Carrillo PSR5490A | 109 | 38.006 | 16 | 19.94 | Documented, [catalogue p. 130](https://cp-carrillo-catalog.cld.bz/CP-CARRILLO-CATALOG/130/) |
| The same engine, standard length, PSR7346 | 111 | 38.006 | 16 | 19.94 | As above |

The model's rod and crown height add up to 132 mm (calculated from the model's assumed sizes, `rod` and `piston` in `model/source`, 2026-12-23). The 109 mm Suzuki rod with the 2003–05 Husqvarna piston gives 132.5 mm (calculated), both on a 16 mm pin where the model has 17. That pairing would replace a custom rod and piston with catalogue parts and move the deck by only 0.5 mm. Rod strength at this engine's loads, piston clearance and balance are not checked.

## 4. Donor valves

| Engine | Valve | Head, mm | Stem, mm | Length, mm | Source |
|---|---|---|---|---|---|
| Honda CRF250R 2004–07, CRF250X 2004–17 | Exhaust, steel | 26.0 | 5.0 | 82.1 | Documented, [ProX 28.1334-1](https://www.pro-x.com/?p=266131), USD 36.99, in stock |
| The same | Inlet, titanium | 31.0 | 5.0 | 83.35 | Documented, [ProX](https://www.pro-x.com/product/engine/valvetrain/valves-valve-kits/intake-valves/prox-titanium-intake-valve/) |

The Honda valves share the original's 5 mm stem, and their lengths fall inside the drawing's range. This fits the reports of owners cutting them down with new seats (reference data section 12). The original valves are titanium; a steel one is heavier and lowers the speed at which the springs lose control.

For the custom engine, both Honda valves are 1 to 1.5 mm larger across the head than the model draws (calculated against the model's own assumed sizes, `head_d` in `model/source/valve.part.txt` and its settings in `data/parts.csv`; they are not measurements of the original). The cylinder head would be drawn round them.

## 5. Other parts that are hard to buy

| Part | Candidate | State |
|---|---|---|
| Clutch, both engines | Honda CRF450R 2002–08 plates, and the Rekluse kits made for it | Reference data section 12. Plate diameters still not found |
| Clutch, custom engine | Honda CRF300L: disks 22210-K87-305, primary gear 23121-K87-305 | Documented numbers, [Honda's 2021 parts list](https://2rom-prd-data.hondamotopub.com/pc/HPI/CRF300L/2021/CRF300L_RALLY_13K1TM01_0.pdf). Made for a much weaker engine; its torque capacity is not known |
| Starter, custom engine, first choice | Yamaha WR450F 2003 to 2006, 5TJ-81890-00-00 | 480 W, 12 V (documented, [service manual](https://www.manualslib.mx/manual/79904/Yamaha-Wr450fr.html?page=107)); 9 teeth, 11.3 mm across them, clockwise, 147 mm long, nose 29.8 mm, two 7 mm holes, 0.778 or 0.807 kg (documented for a copy, [first page](https://www.oro2u.com/starter-motor-wr450f-wrf-5tj-81890-00-00-5tj-81890-20-00-smu0349), [second page](https://www.oro2u.com/starter-motor-wr450f-wrf-5tj-81890-00-00-5tj-81890-20-smu0349)). Its body's width and hole places were not found. It does not fit the model yet (D-75) |
| Starter, custom engine, other | Honda CRF450R 2019 on, 31200-MKE-A71 | Documented, [RevZilla](https://www.revzilla.com/oem/honda/honda-31200-mke-a71-starter-motor-assy), USD 456.50, listed as shipping in 1 to 2 weeks. No sizes given |
| Oil pump and water pump impeller, custom engine | Honda CRF300L: 15100-KYJ-900 and 19215-KGH-900 | Documented numbers, same parts list. Flow not given |
| Cam chain, both engines | DID silent chain, 6.35 mm pitch, 6.0 to 11.0 mm wide in six types | Documented, [DID 2017 catalogue](https://piesemoto.madras.ro/files/downloads/did-catalogue-did-2017-en-lr-2.pdf). It lists no Aprilia. Measure the old chain's pitch and width first |

## 6. Models of parts

No model of an internal part of the Aprilia engine was found, free or paid. "Checked" means that the file was opened here. None of these files is in the repository.

| Model | Format | Licence | Sign-in | Use |
|---|---|---|---|---|
| [Bosch EV14 injector](https://bosch-motorsport.com/content/downloads/Raceparts/en-GB/49225227208430731.html), three lengths | STEP | None stated | No | Checked. Can correct the custom model's `injector`, which was not drawn from a data sheet. Overall lengths 50.4, 65.45 and 77.45 mm (measured on the files) |
| [bd_warehouse](https://github.com/gumyr/bd_warehouse) | Code that writes STEP | Apache-2.0 | No | Checked. Screws, circlips, O-rings, gears and 520 sprockets; a 15- and a 44-tooth sprocket were made. Of the bearing sizes used here, it holds only the 6800 |
| [Motorcycle crankcase](https://www.artec3d.com/3d-models/motorcycle-crankcase), scan by Artec | STL, PLY, OBJ | CC BY | No | Checked. A small single-cylinder case, inside and out, make not named. An example of ribs and bosses only |
| [Fuel injector for 450 SXV/RXV](https://grabcad.com/library/fuel-injector-for-aprilia-450-sxv-rxv-1) | Not read | GrabCAD | Yes | The original injector |
| [Rear shock, SXV/RXV 450/550](https://grabcad.com/library/amortisseur-aprilia-sxv-rxv-450-550) | Not read | GrabCAD | Yes | Space behind the engine |
| [Honda CRF250X engine](https://grabcad.com/library/crf250x-honda-engine) | Not read | GrabCAD | Yes | Comparison of layout |
| [Triumph 675 engine, from a scan](https://www.cgtrader.com/3d-print-models/hobby-diy/automotive/triumph-675-engine-from-scan) | STL, SolidWorks | Royalty-free, USD 80 | Yes | Comparison only |
| [Honda CRF450 engine](https://www.3dcadbrowser.com/3d-model/honda-crf450-engine) | STEP | Site's own | Yes | Probably the outside only (inferred) |

GrabCAD's [terms](https://help.grabcad.com/article/246-how-can-models-be-used-and-shared) allow private use, and non-commercial sharing with credit and a link. Commercial use needs the designer's permission. Its files therefore stay out of this repository.
