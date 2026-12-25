# Aprilia 45.2 / 55.2 engine: reference data

Reference page. Data extracted on 2026-12-22. Each section names its source. "Read" means the text or page was read; figures are as printed, not independently measured. This page supersedes the two notes in `handoff/` where they differ (notably on the number of frame mounts).

## 1. Source status

| Source | State |
|---|---|
| Engine service manual, 148 pp, July 2006 | Text read: pp. 21–31, 41–53, 65–66, 69–90, 92–98, 99–134, 138–148. Pages viewed as images: 31, 50, 51, 73–80, 91, 99, 135, 137, 143, 144 (91 and 143 are procedure photographs; 135 and 144 are chapter titles). The text of 54–64 (refitting the engine, the reverse of removal) was searched for dimensions and gave none. Not viewed: the photographs on the other procedure pages. Pages 1–20 are contents, general rules and running-in and were not extracted. |
| Parts catalogues 2006–07 and 2008 | Text of both extracted from the PDFs and searched for every printed size in the engine tables. Drawings not measured. |
| Aprilia technical notes 003, 007, 008, 012, 027 of 2006 and US bulletin 2006-Q04 | Read. |
| XV Asylum wiki (known issues, torque table, tuning, links) | Read. Community source, last edited 2013. |
| Engine scan, SXV 550 (Hexagon Metrology / Cardiff Racing, 2008) | Points extracted; point cloud loaded. |
| Frame scan, SXV 450 (GrabCAD STL) | Loaded and matched to the engine scan; section 6. |
| SXV 450-550 owner's handbook, 128 pp, edition 03, 2008 | Text read in full for technical data and the maintenance charts. The RXV's own handbook has not been read. |
| Technical course 2003, 82 pp | Obtained 2026-12-23. Pages 17, 18, 23, 46 and 51–82 viewed as images. Text searched for the engine mounts and the frame (pp. 9, 46). Other engine pages were read for issues [#13](https://github.com/rjbarbour/aprilia-450/issues/13) and [#17](https://github.com/rjbarbour/aprilia-450/issues/17), where their figures are recorded. |

## 2. Main data (service manual §2.1.1)

| Item | 45.2 | 55.2 |
|---|---|---|
| Model codes | 45SX, 45RX | 55SX, 55RX |
| Bore × stroke | 76 × 49.5 mm | 80 × 55.0 mm |
| Displacement | 449 cm³ | 553 cm³ |
| Compression ratio | 13 : 1 ± 0.5 | 12.5 : 1 ± 0.5 |
| Throttle body | 38 mm | 40 mm |

Wear limits, including the piston pin bore, are in section 9. Common to both: SOHC, four valves per cylinder; idle 1800–2000 rpm (the technical course, p. 23, agrees); spark plug NGK CR8EB (also course p. 64); generator 12 V 350 W; starter 12 V 480 W; engine oil 1400 cm³ after overhaul, 1300 cm³ at change, SAE 10W-60; gearbox fluid 75W-90, separate from engine oil; water pump centrifugal, drive ratio 44/22.

Valve timing: SXV intake opens 18° BTDC, closes 48° ABDC; exhaust opens 49° BBDC, closes 15° ATDC. RXV intake opens 18° BTDC, closes 30° ABDC; exhaust opens 31° BBDC, closes 19° ATDC. Valve clearance: intake 0.07–0.12 mm, exhaust 0.17–0.22 mm.

**Published power and torque.** The figures disagree, and none is known to be a measurement of a standard RXV 450.

| Engine | Power | Torque | Status and source |
|---|---|---|---|
| RXV 450 | 52 PS (51.3 hp) at 10,000 rpm | 42 Nm at 8,500 rpm | Documented, claimed: MOTORRAD [first ride](https://www.motorradonline.de/enduro/fahrbericht-aprilia-rxv-4-5-auf-neuen-wegen/), data table, November 2005 |
| RXV 450 | 52.3 PS (51.6 hp) at 10,800 rpm | Not given | Documented; the page does not say whether claimed or measured: MOTORRAD [comparison test](https://www.motorradonline.de/enduro/vergleichstest-sportenduros-the-higher-the-top/), May 2006 |
| RXV 450 | 55 hp, no speed | Not given | Documented, claimed: [motorcycle.com launch report](https://www.motorcycle.com/manufacturer/aprilia/aprilia-sxv-and-rxv-new-model-introduction-14880.html). Dirt Rider gives ["around 55 bhp"](https://www.dirtrider.com/features/141_0607_2007_aprilia_rxv_450_550) |
| RXV 450 | 60 hp, no speed | Not given | Documented, claimed: [Cycle World](https://issues.cycleworld.com/article/2006/6/1/aprilia-rxv-45), 2006 |
| RXV 450 | 60 CV (59.2 hp) at 13,000 rpm | 54.3 Nm at 11,000 rpm | Documented: [moto.it data sheet](https://asset.moto.it/pricelist/moto/b826d297abf2f0d04b819a17c04659ec/it_rxv-4-5.pdf). Not to be used: that torque at that speed is 84 hp (calculated), and 13,000 rpm is above the RXV 450's limiter |
| SXV 450 | 54.3 hp at 11,000 rpm, rear wheel, Dynojet | Not given | Recalled: on Wikipedia, which gives no citation for it (issue #8 and the evidence review, #29) |

The two MOTORRAD tables are the only ones that agree with each other and give a speed, so they are the better starting point (inferred). A dyno curve of an RXV 450 would settle it.

## 3. Transmission (service manual §2.1.1)

Primary drive 22/56 (2.545). Final drive 15/48.

| Gear | RXV 450 and RXV 550 | SXV 450 and SXV 550 |
|---|---|---|
| 1st | 12/31 | 13/30 (the manual prints 12/30) |
| 2nd | 13/25 | 15/27 |
| 3rd | 15/23 | 16/23 |
| 4th | 19/24 | 20/23 |
| 5th | 21/22 | 21/21 |

The SXV first gear is corrected here: the parts catalogue lists its input shaft with 13 teeth (documented), and 30/13 gives the ratio of 2.307 that the manual prints beside 12/30 (calculated). The manual also prints 15/48 for every final drive, but its SXV 450 ratio of 3.067 is 15/46, the catalogue's SXV rear sprocket.

Clutch: wet multiplate, 8 friction plates 2.75 mm, 7 steel plates (2 × 1.5 mm, 5 × 2 mm), 6 springs, free length 46 mm (printed for the 550; the 450 entry is blank).

## 4. Construction (service manual §3, parts catalogue, technical notes)

1. Crankcase: two halves split on the vertical centre plane, 15 bolts (14 from the left: 7 × M7, 7 × M6; 1 from the right). The joint is sealed with a red paste, with no product named (p. 3-92).
2. Cylinders: separate barrels seated in the crankcase and sealed by O-rings. The barrels must be lifted 20–30 mm before the cases can be split. The gudgeon pin is fitted and removed through a plugged hole in the crankcase (plug M30 × 2).
3. Crankshaft: one piece, plain main bearings in half-shells. Journals, crankpins and their housings are graded by class marks, which select the shells; the sizes are in section 10.
4. Connecting rods: split big end, cap screws M8 × 1, tightened to 15 Nm plus 48–50° with Molykote G-n Plus (pp. 2-7 and 2-8; printed "Molicote G-N Plus").
5. Piston: one compression ring and one oil control ring.
6. Valve train: inlet valves on buckets (26 mm), exhaust valves through a rocker on a shaft (12 mm). Camshaft on a ball bearing at the timing side. A decompression mechanism is carried on the camshaft.
7. Cam drive: gear from the crankshaft to a timing lay shaft, then one chain to each head. Timing gears Z 22, 20, 40.
8. Firing: rear cylinder top dead centre is 283° of crank rotation after the front, so the intervals are 283° and 437°.
9. Lubrication: dry sump. A feed pump and a scavenge pump on one shaft, driven by gears behind the clutch; the oil tank is in the frame ahead of the engine; pressure-reducing valve M14 × 1.5; a jet feeds each head. The seal between the pump and the gearbox cavity is the one named in bulletin 2006-Q04.
10. Flywheel: on a taper with key, nut M14 × 1, 98 Nm (100 Nm in technical note 007-2006). Stator held by M5 screws, 8 Nm, with Loctite 270.
11. Head fixing: four main bolts (M10 × 1.25, 30 Nm then 50 Nm) and one M6 screw on the timing side, which is removed first. Centring pins locate the head.
12. Valve adjustment: shims under the inlet buckets and shims on the exhaust valve stems under the rocker. One spring per valve, with a lower cap, stem oil seal, upper cap and collets; the spring's closer-wound end faces down.
13. Cam chain tensioner: in the head on the timing side, a spring-loaded rod held by a one-way cam, closed by a threaded plug. The front camshaft gear nut is left-handed and the rear right-handed.
14. Clutch: needle roller bearing and spacer under the clutch housing; hub nut with lock washer; a pushrod with thrust bearing lifts the pusher plate; six springs; the cover has five screws.
15. Primary gear: on the crankshaft's clutch side, nut with left-hand thread (M18 × 1.25, 160 Nm), over a shim with one friction-treated face and an O-ring on the shaft.
16. Gear selector: on the clutch side. A selector shaft with pawls turns a ratchet on a desmodromic drum; three forks on two fork shafts (one fork for 4th–5th on the 72.5 mm shaft at the front; two identical forks for 1st–3rd and 2nd on the 93 mm shaft at the rear); neutral switch. The drum, forks and both gearbox shafts are fitted in the clutch-side case before the generator-side case goes on.
17. Gearbox shafts (diagram, p. 137): primary shaft carries 2nd, 4th, 3rd and 5th gears from the generator side, on bushes and circlips; secondary shaft carries 1st on a needle roller cage at the clutch side, then 5th. The secondary shaft's bearing at the output is retained by a plate and screws inside the case, with the oil seal fitted from outside.
18. Bearings in the cases are fitted with the case heated. Main bearing half-shells are pressed in with their joints and oil holes aligned by a tool.

## 5. Differences between the 45.2 and the 55.2 (parts catalogue)

Separate part numbers by size: crankcase pairs (four numbers: Enduro 450, Motard 450, Motard 550, Enduro 550), crankshaft, connecting rods, pistons, barrels, cam chains, chain guide plates (177 mm against 186 mm), throttle bodies, head gaskets. Common to both sizes: cylinder head assembly, valves. Camshafts and gearbox shafts differ between RXV and SXV, not by size. The frame is listed by version, not by size.

## 6. Interface, measured from the engine scan (SXV 550)

Axes in mm: origin at the midpoint of the rear 17 mm bore pair; "aft" negative is forward; "up" is the scan's vertical, not the installed attitude, which is given below the table. Feature names are an interpretation of hole size, direction and position, partly confirmed by the service manual's removal procedure.

| Feature | Across | Aft | Up | Hole | Span |
|---|---|---|---|---|---|
| A: swingarm shaft bores | ±54.6 | 0 | 0 | 17.2 | 109.2 |
| B: lower rear pin | ±31.5 | −26.1 | −114.2 | 10.6 | 63.0 |
| D: upper mount in the V (manual's "front pin", by the photographs) | ±78.6 | −243.8 | +138.3 | 10.6 | 157.2 |
| C: front lower boss (not in the removal procedure; purpose unconfirmed) | +30.5 / −29.4 | −340.9 | −19.3 | 10.6 / 4.6 | 59.9 |
| Output shaft end | +115.4 | −61.3 | −4.7 | 10.0 | |
| Shifter shaft | +75.7 | −21.2 | −68.9 | 12.5 | |
| Inlet, front cylinder | −9.7 | −322.9 | +177.9 | 36.0 | |
| Inlet, rear cylinder | +10.6 | −192.2 | +204.3 | 36.0 | |
| Exhaust, front cylinder | −25.4 | −387.0 | +31.8 | 30.2 | |
| Exhaust, rear cylinder | +26.0 | −76.5 | +94.7 | 30.3 | |

**An RXV 450 probably differs in two places** (decision D-31). Its inlet and exhaust ports stand about 7.4 mm closer to the crank along each cylinder, because its case is lower than the 550's (inferred). Its sprocket seat stands about 8 mm further in, because its spacer is 14 mm long and the SXV's is 22 mm (calculated from the parts catalogue). The table keeps the scanned positions.

Scanned envelope: 295 wide × 447 long × 387 tall. Engine-to-frame nut M10, 54 Nm; swingarm shaft nut M14, 100 Nm. Mount bolts in the parts catalogue: M10 × 1.25, lengths 202 mm and 102 mm.

The rest of this section is a draft. It rests on an SXV 550 engine scan and an SXV 450 frame scan, and nothing in it has been checked on an RXV 450. The tape checks on [issue #2](https://github.com/rjbarbour/aprilia-450/issues/2) are still to be done.

### Fixing points on the port faces

Measured on the engine scan's point cloud with [`tools/scan/port_faces.py`](../../tools/scan/port_faces.py), on an SXV 550 engine. Distances are across the port face, from the centre of the port.

| Feature | Position or size, mm | Status |
|---|---|---|
| Inlet: two screw lugs | (27.9, 16.25) and (−27.9, −16.25), so about 64.5 apart | measured |
| Inlet: lug radius | 8.5 | measured |
| Inlet: lug faces | level with the port face, within about 1 | measured |
| Exhaust: socket round the port | about 38 across, 6.4 deep, about 46 outside | measured |
| Exhaust: two screw lugs | (17.7, −17.3) and (−17.7, 17.3), so about 49.5 apart | measured |
| Exhaust: lug radius | 8.5 | measured |
| Exhaust: lug faces | 11.0 above the port face | measured |
| Thread in the exhaust lugs | M6 | assumed from the size of the holes |

### End of the output shaft

Distances are from the centre plane, on the generator side. They were measured on the engine scan's point cloud with [`tools/scan/output_shaft.py`](../../tools/scan/output_shaft.py). That an RXV 450 has the same shaft end is inferred.

| Feature | Position or size, mm | Status |
|---|---|---|
| Case face round the oil seal | 81.1 | measured |
| Collar, diameter | about 32 | measured; it matches the 32 x 40 x 5 seal in the parts catalogue (documented, issue #17) |
| Collar, outer face | 98.9 | measured |
| Splines, outside diameter | about 25 | measured |
| End of the shaft | 115.4 | measured |

The sprocket is meant to seat against the collar (inferred), so its inner face should be 98.9 mm from the centre plane.

### Crank centre

In the axes of the table above, the crank centre is at aft −211.5, up −35.5. The scan has no feature that marks it. The figure was fitted to the scan's point cloud for the first model (calculated). This repository holds no record of that fit, so the figure was checked two other ways:

- **The ports.** Both cylinders use the same head, so the line midway between the two cylinders must pass through the crank centre. Taken from the four port centres in the table, that line leans 11.4° forward of the scan's vertical and passes 0.3 mm from the crank centre (calculated). This checks the position across the line, not along it.
- **The service manual's side view** (p. 3-61, scaled on the three mounts). The crank reads 2.5 mm from the figure (measured on the drawing). Each of the mounts, left out in turn, reads 0.7 to 3.6 mm out, so this check is no finer than about 4 mm.

Treat the crank centre as good to about 1 mm across that line and 4 mm along it (estimated from the two checks). A bare case, or the scan's cylinder and cover faces, would settle it.

### Installed attitude

With the bike level, the engine sits **6.9° nose-up** from the scan's axes (calculated, unconfirmed). The turn is about the swingarm pivot. It puts the crank centre 214 mm ahead of the pivot and 10 mm below it.

| Step | Angle | Status |
|---|---|---|
| Steering head from the vertical, bike level | 27° | documented for the 2009 RXV 450, [press specification](https://www.totalmotorcycle.com/photos/2009models/2009-Aprilia-RXV450) |
| Steering head from the vertical, in the frame scan's axes | 5.8° | measured on the scan (cylinder fitted to the head tube) |
| So the frame scan turns nose-up by | 21.2° | calculated |
| The engine scan turns nose-down onto the frame scan by | 14.3° | calculated from the pivot and upper mount |
| Engine nose-up from its own axes | 6.9° | calculated |

Fitting all three mounts instead of two gives 6.5°, because the lower rear mount is about 4 mm off (below). An error in the published steering angle passes straight through, degree for degree. The service manual's side view agrees within 0.4° if its page is level with the ground (assumed).

### Match to the frame scan

| Check | Engine | Frame | Difference | Status |
|---|---|---|---|---|
| Swingarm pivot to upper mount | 280.3 | 279.3 | 1.0 | measured on both scans |
| Lower rear mount, position, with the other two lined up | | | about 4 | measured on both scans |
| Lower rear mount, engine width against the gap between the frame's lugs | 63.0 | 64 | 1 in total | measured on both scans |
| Upper mount, engine width against the gap between the frame's bosses | 157.2 | 165.5 | 8.3 in total | measured on both scans |
| Engine centre plane from the frame's | | | 3 to 5, to the right | measured on the scans, provisional |

All in mm. The frame's lugs at the lower rear mount are read from their outside shape, because the scan does not show the hole clearly.

- **Shims.** Aprilia's 2003 technical course (p. 46) says the lower engine pin carries several shims that differ from left to right and from bike to bike, and gives no thicknesses (documented). The sideways position is therefore set on each bike. What fills the 8.3 mm at the upper mount is not known.
- **Front lower boss (C).** The nearest point of the frame scan is more than 170 mm away (calculated). Nothing on the scanned frame bolts to it directly, which supports decision D-04. Its purpose is still unknown.
- **Accuracy.** The match is good to about 4 mm at the worst mount. Clearances smaller than that are not settled.

### Still open

- Every position on an RXV 450, starting with the four tape checks on issue #2. Until then decision D-03 is neither confirmed nor reversed.
- Shim thicknesses, left and right, and the spacers at the upper mount.
- Positions of the coolant and oil unions.
- The chain line. The scan limits it (below), but the sprocket was not on the scanned engine.
- The loads each mount carries.

No change to a mount, the output shaft or a port face is proposed here.

## 7. Known faults

Documented by Aprilia:
1. Magneto flywheel nut under-tightened on early engines (note 007-2006). Verified from engine numbers RXV 450 2042, SXV 450 1824, RXV 550 1388, SXV 550 1934 (note 012-2006).
2. Oil pump housing seal defective or badly fitted; engine oil enters the gearbox and the airbox (bulletin 2006-Q04).
3. Starter: new gear ratios and a 6-second cranking limit with a 10-second lock-out (note 027-2006).
4. Oil filter cover distorts and leaks if over-tightened; 25 Nm (note 012-2006).

Reported by the XV Asylum wiki: stator bolts loosening; decompression valves sticking and overloading the starter; misfire and hard starting cured by ECU software.

Unsubstantiated, per the same wiki: harsh vibration; gearbox oil running dry; valve clearances closing with worn buckets; weakened pistons; oil pressure too high or too low.

Owners' and rebuilders' accounts, the rating of each fault and the design decision behind it are in the [failure record](failure-record.md), which also reviews the five unsubstantiated faults.

## 8. Aprilia's maintenance charts (SXV owner's handbook, 2008)

Source: SXV 450-550 owner's handbook, edition 03, 2008, chapter 6, https://apriliasuperstore.com/pdf/179062 (documented, read 2026-12-23). The combined SXV and RXV handbook has pages headed with the same kilometre and hour steps (https://www.manualslib.com/manual/804920/Aprilia-Sxv-Rxv-450-550.html, pages 85 and 86), but which row falls under which step could not be read there. That the charts apply to the RXV is therefore inferred.

| Work | Restricted version, road use | Unrestricted version, hobby sport | Unrestricted version, competition |
|---|---|---|---|
| Engine oil and filter | 500 km, then every 3,000 km | Listed under both the 3 h and the 15 h heading; see below | As hobby sport |
| Gearbox oil | as engine oil | as engine oil | as engine oil |
| Air filter element, spark plugs | 6,000 km | 60 h | 30 h |
| Valve clearance check | 9,000 km | 90 h | 75 h |
| Pistons and rings replaced; liners, rods, main bearings, cams, springs and valves checked | 9,000 km | 90 h | 75 h |

The handbook's heading for the first step of both sport charts reads "End of run-in period and every 3 hours of operation", and lists engine oil and filter under it as well as under 15 hours. Taken literally, that is an oil change every 3 hours. It very likely is not meant so (inferred): the list under that heading has the same jobs as the road chart's "End of run-in period 500 km" list (documented, handbook), and Aprilia's 2003 technical course gives nothing shorter than 15 hours: 15 for competition, 30 for sport and 3,000 km for road use (documented, p. 18, which does not name the jobs). So 15 hours is taken as the repeat change.

The handbook asks for half these intervals in wet or dusty areas, off road or in sport use. Half of 15 hours is 7.5 hours (calculated), which fits the 7 to 15 hours the owner recalls. It gives 1.25 litres of engine oil at a change (1.3 litres in its data table).

## 9. Wear limits (service manual §2.1.6, p. 30)

Documented. These are limits, not the sizes of new parts. Where two figures are given, the first is the 450.

| Item | Limit, mm |
|---|---|
| Cylinder head distortion | 0.05 |
| Camshaft run-out | 0.05 |
| Rocker bore / rocker shaft / clearance between them | 12.04 / 11.96 / 0.08 |
| Valve stem diameter, inlet and exhaust (printed as "valve wear limit") | 4.96 |
| Valve stem to guide clearance, inlet and exhaust | 0.08 |
| Valve stem run-out | 0.01 |
| "Thickness on seal side", inlet / exhaust valve (meaning not explained in the manual) | 2.2 / 2.5 |
| Seat contact width, inlet / exhaust | 1.3 / 1.5 |
| Bucket / bucket bore in the head | 25.96 / 26.04 |
| Valve spring free length, inlet / exhaust | 37.8 / 35.7 |
| Valve spring lean | 2.5° to 1.8 (as printed; the unit of the second figure is not given) |
| Barrel bore | 76.02 / 80.02 |
| Piston diameter | 75.94 / 79.94 |
| Pin bore in the piston | 16.02 / 17.02 |
| Compression ring end gap | 0.45 |
| Small-end bore | 16.04 / 17.04 |
| Clutch plate distortion | 0.2 |
| Clutch plate pack height | 34 |
| Clutch spring free length | 45.1 |

The valve drawing on p. 77 marks the face at 45° and gives its width as 0.80 to 1.20 mm. The manual refers to a limit for cam lobe height (p. 75), but the chart has none. New clutch plates add up to 35 mm (calculated from the thicknesses in section 3), so the pack limit allows 1 mm of wear.

Reported by owners (ApriliaForum, threads [t-363970](https://www.apriliaforum.com/forums/archive/index.php/t-363970.html) and [t-315923](https://www.apriliaforum.com/forums/archive/index.php/t-315923.html)): piston to barrel clearance 0.04 mm new; new ring end gaps of 0.25 to 0.30 mm, which some rebuilders open to about 0.40 mm.

## 10. Plain bearing classes (service manual §2.1.7, p. 31)

Each part carries a class letter. The crankcase letter is marked on both halves; the letters on the crank and rods are inside the engine.

| Joint | Class A, mm | Class B, mm |
|---|---|---|
| Rod big-end bore | 38.000–38.012 | 38.013–38.025 |
| Crankpin | 34.984–34.991 | 34.992–35.000 |
| Main bearing bore in the case | 41.000–41.007 | 41.008–41.016 |
| Main journal | 37.984–37.991 | 37.992–38.000 |

The manual prints the top of main journal class A as 34.991, taken here as a misprint for 37.991. The shell colour follows from the two letters:

| Housing (rod or case) | Shaft | Shell | Big-end clearance, mm | Main clearance, mm |
|---|---|---|---|---|
| A | A | Blue | 0.021–0.040 | 0.017–0.031 |
| B | A | Yellow | 0.014–0.033 | 0.009–0.024 |
| A | B | Green | 0.016–0.036 | 0.012–0.027 |
| B | B | Blue | 0.025–0.045 | 0.016–0.032 |

The letters and colours are documented. The clearances are calculated here from the class sizes and from shell thicknesses reported by one ApriliaForum member (thread [t-378430](https://www.apriliaforum.com/forums/archive/index.php/t-378430.html)): big end green 1.492, blue 1.494, yellow 1.504 mm; main green 1.494, blue 1.496, yellow 1.504 mm. They leave out how far the housing stretches when the shell is pressed in. Aprilia's own clearance figures were not found.

## 11. Bought-part sizes (parts catalogues 2006–07 and 2008)

Documented, in mm, as bore × outside diameter × width unless marked. "Standard size" names the bearing of the same dimensions (inferred; dimensions checked against the [igus ball bearing table](https://www.igus.co.uk/ball-bearings/wiki/ball-bearing-dimension-table), except RNA4900, which is in `data/parts.csv`). Aprilia's internal clearance, cage and maker are not given, so matching size does not prove a match in service.

| Place | Part | Size | Standard size |
|---|---|---|---|
| Camshafts, each | AP9150364, AP9150372 | 25 × 37 × 7; 25 × 42 × 9 | 6805, 6905 |
| Timing lay shaft | AP9150387; AP9150366 or 85106R needle | 12 × 28 × 8; 14 × 22 × 13 | 6001, RNA4900 |
| Gearbox input shaft | AP9150362, AP9150360 | 17 × 40 × 12; 25 × 52 × 15 (width cut off in print, 15 assumed) | 6203, 6205 |
| Gearbox output shaft | AP9150361, AP9150363 | 17 × 47 × 14; 25 × 52 × 15 | 6303; a cylindrical roller bearing of the 205 series, **not 6205**, see below |
| Selector drum | AP9150365, AP9150364 | 25 × 42 × 9; 25 × 37 × 7 | 6905, 6805 |
| Clutch-side cover, later engines | 851015 | 10 × 19 × 5 | 6800 |
| Big end | AP9150323, 454, 455 | 35 × 38 × 16.5 | none found |

**The output shaft's bearing beside the sprocket is a cylindrical roller bearing.** The catalogues (2006–07, 2008 and 2009–11) call AP9150363, later 85103R, a "Ball bearing", and so does the service manual's key on p. 4-4. The manual's photographs show otherwise (documented, workshop manual pp. 3-77, 3-78 and 3-80):

- The outer ring stays in the case with 13 rollers in a plastic cage. It has a lip on both sides.
- The inner ring is absent, so it comes away with the shaft. That makes it an NU or NJ type (inferred). The photographs do not show which.
- An internal circlip and a small plate with one screw hold the outer ring.

A seller of replacement parts also lists AP9150363 as a cylindrical roller bearing of 25 × 52 × 15 (documented, [Parts and Parts](https://www.partsandparts.de/en/gearbox-bearing-for-aprilia-rxv-rxv-sxv-sxv_11485_12404/)).

The other gearbox and selector drum bearings that the same photographs show (pp. 3-76 to 3-81) are ball bearings, as the catalogue says: both on the input shaft, the output shaft's far one, both on the selector drum, and the lay shaft's on the clutch side. The manual's text calls the camshaft's timing-side bearing a ball bearing. The other camshaft bearing is not shown clearly. Sizes cannot be read from the photographs.

**Its position is not measured.** Its middle is taken to stand 68.6 mm from the centre plane (calculated), and the 3D models draw it there since issue #264. They drew it at 52.5 mm before that. The spacer of D-31 gives 69.4 mm if it touches both the bearing and the sprocket's seat (calculated). The case face at 81.1 mm (section 6), less the 5 mm seal and half the bearing, gives 68.6 mm (calculated). On p. 3-80 the rollers stand directly behind the seal's seat, with a gap of a few millimetres (scaled from the photograph), where 52.5 mm would need about 16 mm (calculated). The photographs of the inside (pp. 3-77 and 3-78) show the bearing only a few millimetres below the ring round it. A measurement on a bare case half would settle it.

**The gearbox floor on the generator side is about 57 mm from the case joint round this bearing** (scaled, 53 to 60 mm, #282). Three of the manual's photographs (pp. 3-77 and 3-78) were solved together against the case's joint screws. Solving the photographs in pairs gives 56 to 58 mm. The scanned outside of the case is 62.7 mm from the joint round the edge of this floor (measured on the SXV), so the wall there is about 6 mm thick (calculated). The 4.1 mm between the floor and the bearing (calculated) agrees with the plain ring that the photographs show there. The 3D models drew the floor at 45 mm before that.

**The input shaft's bearing on the generator side stands about 56 mm from the centre plane at its middle** (scaled, 53 to 60 mm, the same photographs). The models drew it at 47.9 mm before #282. The outside of the case behind it is 67 to 70 mm out (measured), which leaves a wall of about 5 to 8 mm behind the bearing (calculated).

Needle cages: clutch housing 28 × 33 × 13 (two); clutch release 12 × 16 × 10 and 8 × 12 × 10; clutch thrust 12 × 26 × 2; output shaft 1st gear 20 × 24 × 10; pump idler gear 11 × 16 × 10; starter gear 26 × 30 × 17 (two).

| Seal or O-ring | Part | Size |
|---|---|---|
| Crankcase | AP9150435 | 32 × 45 × 6 |
| Output shaft | AP9150382 | 32 × 40 × 5 |
| Timing lay shaft | AP9150390 | 20 × 28 × 6 |
| Gear lever shaft | AP9150393 | 15 × 21 × 3 |
| Generator cover | 851315 | 12 × 22 × 5.5 |
| Clutch release shaft | AP9150384 | 12 × 19 × 5 |
| Oil pump | AP9150385, AP9150443 | 10 × 19 × 7/5.5; 10 × 16 × 4 |
| Water pump, later engines | AP9150443, 851013 | 10 × 16 × 4; 10 × 18 × 5/8 |
| Water pump, early engines | AP9150474 | 10 × 22 × 7 |
| Barrel spigot O-ring | AP9150343 | 82.22 × 2.62 (inside diameter × section) |
| Clutch cover, water pump cover O-rings | AP9150150, AP9150352 | 171.13 × 2.62; 88.57 × 2.62 |
| Oil filter cover, pump housing O-rings | AP9150355, AP9150461 | 53.65 × 2.68; 44.17 × 1.78 |

The water pump seals and the clutch-side cover changed during production. The later parts start at engine number 1460 on the RXV 450, 1502 on the SXV 450, 1101 on the RXV 550 and 1130 on the SXV 550 (documented). One rebuilder measured different sizes from the listed ones on two seals (reported, thread [t-315923](https://www.apriliaforum.com/forums/archive/index.php/t-315923.html)), so measure the old seal before ordering.

Other printed sizes: flywheel key 3 × 4.8; primary pinion key 4 × 6.5; crank thrust washers (the catalogue says "fifth wheel"; their use is inferred) 44 × 53 × 2 and 36 × 50 × 1.4; head bolts 58.5 long; valve stem seal for a 5 mm stem; valve shims 1.40 to 2.30 mm in steps of 0.05; decompressor pieces 5.70 to 5.90; gear bushes 25 × 28 × 9.9; fork shafts 72.5 and 93 long. Gear teeth: pump gear 12, pump idler 22; starter train 21 and 53 on early engines, 9/55, 22 and 52 in the 2008 catalogue.

## 12. Substitutes reported by owners

Reported on ApriliaForum, read 2026-12-23. None has been checked on a part here.

**Plain bearings.** Several of Aprilia's shells are no longer sold. Members match them by thickness to Kawasaki shells:

| Aprilia | Kawasaki main (ZZR1400 / ZX-14) | Kawasaki big end (Z750, Z1000) |
|---|---|---|
| Yellow, thickest | 92139-0135, blue | 92139-1108, blue |
| Blue | 92139-0136, black | 92139-1109, black |
| Green, thinnest | 92139-0137, brown | 92139-1110, brown |

A Kawasaki dealer's [2011 ZX-14 parts page](https://hammertimesports.com/Shopping/Parts-Finder/kawasaki/motorcycles/2011/ninja-zx-14/crankshaftpistons/eadf325c-435c-4f7e-a8fd-5fb02d83170d) lists 0135 at USD 21.95 and shows 0136 and 0137 replaced by 92139-1210 and 92139-1211 (documented; stock not shown). The Kawasaki shells are wider, with a big-end shell measured at 18 mm (Aprilia's width is in section 11), so they have to be narrowed and the locating tab reworked. Results are mixed: members say several engines run on them, and one reports metal in the oil after more than 5,000 km. They suspect that the machining damaged the bearing surface, and prefer turning the shells on a lathe in a resin holder. No one posted a measured clearance. Suzuki GSX-R1000 big-end shells have the same two diameters as Aprilia's but were measured at about 15 mm wide, with the tab on the other side. Sources: threads [t-370511](https://www.apriliaforum.com/forums/archive/index.php/t-370511.html), [t-378430](https://www.apriliaforum.com/forums/archive/index.php/t-378430.html) and [t-373457](https://www.apriliaforum.com/forums/archive/index.php/t-373457.html).

**Clutch plates.** The friction plates are reported to be the same as the Honda CRF450R's (thread [t-210125](https://www.apriliaforum.com/forums/archive/index.php/t-210125.html)). Hinson's plate and spring kit FSC154-8-001 supports this: one seller lists it for the 2006–11 SXV and RXV 450-550, and for the CRF450R from 2002 and TRX450R (documented, [racingpowersports.com](https://www.racingpowersports.com/atv/hinson-clutch-plate-spring-kit-honda-crf450r-trx450r-aprilia-sxv-rxv-450.html)). Hinson sells it for use with its own clutch. Aprilia's basket has the primary gear riveted to it, so the Honda basket does not replace it. Plate diameters were not found.

**Automatic clutch (Rekluse).** Read 2026-12-23; nothing has been tried on a part here. Prices and stock are as the shops listed them that day (documented).

| Kit | What it is | State |
|---|---|---|
| RMS-800, z-Start Pro | Automatic clutch made for the Aprilia. Rekluse's [installation guide](https://www.cyclegear.com/assets/0003/4635/191-800_z-Start_Pro_cable.pdf) covers the Aprilia 450/550 and requires Rekluse's own basket on it (documented) | Discontinued (reported, thread [t-304922](https://www.apriliaforum.com/forums/archive/index.php/t-304922.html)); used ones turn up |
| RMS-813, z-Start Pro | The kit for the Honda CRF450R 2002-08. One owner runs it in an RXV 450. Another says an MXV 450 needs three heavier balls, a thicker cover gasket and longer cover bolts (reported, same thread) | Older model; new stock not found |
| Core EXP 3.0 for the CRF450R 2002-08 | Automatic; replaces the hub and pressure plate. No report of one in an Aprilia was found | Out of stock at [RevZilla](https://www.revzilla.com/motorcycle/rekluse-core-exp-30-clutch-kit-honda-crf450r-2002-2008), USD 1,179 |
| Radius X for the CRF450R 2002-08 | Automatic; keeps the original hub and basket and changes the plates. No report of one in an Aprilia was found | Out of stock at [RevZilla](https://www.revzilla.com/motorcycle/rekluse-radius-x-clutch-kit-honda-crf450r-2002-2008), USD 979 |
| RMS-7001, Core Manual | Made for the Aprilia 2006-12, but a manual clutch, not an automatic one | Out of stock at [RevZilla](https://www.revzilla.com/motorcycle/rekluse-core-manual-clutch-kit-aprilia-45-55-mxv-rxv-sxv-2006-2012), USD 629 |
| Billet basket | Made for the Aprilia 2006-12 | Out of stock at [RevZilla](https://www.revzilla.com/motorcycle/rekluse-clutch-basket-aprilia-rxv-sxv-mxv-45-55-2006-2012), USD 249 |

- **Basket and cover.** The original basket is riveted to the primary gear, so a new basket means drilling the rivets out (reported, thread [t-210125](https://www.apriliaforum.com/forums/archive/index.php/t-210125.html)). Rekluse's guides use a thicker cover gasket on most models because the pack stands taller (documented). The space inside the Aprilia cover has not been measured. The guide's gap between the plates is 0.028 to 0.045 in, or 0.71 to 1.14 mm (documented).
- **Fluid.** The clutch shares the gearbox's 75W-90 (documented, section 2), about 500 cm³ and never over 600 (documented, technical note 012-2006). Rekluse asks for oil rated JASO MA or MA2 (documented). The product pages of two motorcycle gear oils, [Motul Twin Gear 75W-90](https://shopusa.motul.com/products/twin-gear-75w-90) and [Liqui Moly Motorbike Gear Oil 75W-90](https://liqui-moly.com/en/ie/motorbike-gear-oil-75w-90-p000248.html), show no JASO rating; the second is listed as API GL-5 (documented). A fluid that suits both the gears and the clutch has to be agreed with Rekluse.
- **Idle.** An RXV owner puts engagement at about 1,700 to 2,000 rpm (reported, thread [t-284636](https://www.apriliaforum.com/forums/archive/index.php/t-284636.html)), which is the engine's own idle speed, so the motorcycle could creep at idle. The Honda idles at 1,700 rpm through a 2.739 primary drive (documented, [specification page](https://msd.com.ua/?p=111209), which does not name the model; taken as the CRF450R from its figures). At its idle the Aprilia's clutch turns 14 to 27% faster than the Honda's (calculated: 707 to 786 rpm against 621). Expect to change the springs or balls.
- **Starting.** With these clutches the engine cannot simply be push-started; the plate gap has to be closed first (reported, thread [t-210825](https://www.apriliaforum.com/forums/archive/index.php/t-210825.html); Rekluse's guides for later kits agree). A sound starter matters more, and section 7 lists starter faults.

**Rod bolts.** The original (thread in section 4) has a 12-point head 6.25 mm high and 7.90 mm across the shank under the head. Members have cut down Volkswagen rod bolts (FEBI 02084, class 12.9), which are about 16 mm too long and have a taller head (thread [t-370077](https://www.apriliaforum.com/forums/archive/index.php/t-370077.html)). No strength check was posted. A rod bolt failure wrecks the engine, so this needs a bolt maker's or engineer's judgement.

**Flywheel key.** The original's size is in section 11; a 3 × 5 mm Woodruff key is reported to fit (thread [t-340037](https://www.apriliaforum.com/forums/archive/index.php/t-340037.html)).

**Valves.** Titanium, with the inlet and exhaust stems the same diameter (reported, thread [t-337332](https://www.apriliaforum.com/forums/archive/index.php/t-337332.html)). Members discuss cutting down Honda CRF250 valves with new seats. No published head diameter, valve length or lift was found; estimates are in [`donor-parts.md`](donor-parts.md), section 1.

## 13. Three-dimensional models found

| Model | What it is | State |
|---|---|---|
| Engine scan, SXV 550 | The outside only, with measured mounts and ports; the one in section 6. A poster on [FSAE.com thread 5158](https://fsae.com/forums/archive/index.php/t-5158.html) calls it a CT scan, but nothing found supports that, and the pictures show no interior | Held once; the file has to be fetched again |
| Aprilia's own engine CAD | An FSAE.com forum poster wrote in 2011 that the "original" engine CAD exists as a very large Pro/Engineer IGES file, and offered a solid model by private message (reported, [thread 5158](https://fsae.com/forums/archive/index.php/t-5158.html)) | Not found for download. The old student library at wwufsae.com that hosted an Aprilia folder returns an empty page |
| [3D CAD Browser 61801](https://www.3dcadbrowser.com/3d-model/aprilia-sxv-550-engine), SXV 550 engine | Listed as a CAD solid, with STEP and IGES. The preview picture shows a simplified outside shape | Needs an account; file not opened. Judged from the picture, no source of part sizes |
| [3D CAD Browser 77627](https://www.3dcadbrowser.com/3d-model/aprilia-rxv-550-v-twin-engine), RXV 550 engine | Listed as a CAD solid; the page disagrees with itself on formats. The preview picture shows a simplified outside shape with coloured covers | Needs an account; file not opened. Judged from the picture, no source of part sizes |
| 3D Warehouse, SXV 450 engine, 2008 | SketchUp model named in [FSAE.com thread 11233](https://fsae.com/forums/archive/index.php/t-11233.html) | Not opened; accuracy unknown |
| [Exhaust blanking plate for Aprilia XV engines](https://stlfinder.com/model/exhaust-blanking-plate-for-aprilia-xv-engines-D9ZSLNTE/2115818), on Thingiverse | Gives the exhaust flange: boss about 38 mm across and 9 mm long, two 7 mm holes 50 mm apart. Reported in the model's description, as copied on the linked index page, which does not name the author; not measured here | Thingiverse page not opened |

No model or dimensioned drawing of an internal part was found: no piston, rod, crank, valve, cam, head or gearbox. A second search, with models of bought parts and of other engines, is in [`donor-parts.md`](donor-parts.md), section 6.

## 14. Searched for and not found

This is the result of the first search. A second one found the 550's rod length, estimates for the 450's rod and valves, and pistons from other engines with the same bore and pin: see [`donor-parts.md`](donor-parts.md).

Web searches on 2026-12-23 gave no source for: a ready-made 450 piston ([Wossner's 2014 motorcycle catalogue](https://www.lasleeve.com/downloads/Wossner-Motorcycle-catalog-2014.pdf) lists no SXV or RXV; [T12 Tech's Wossner set](https://t12tech.com/products/aprilia%20sxv) is for the 550); piston crown height and mass; rod length and mass; crank mass and taper; valve head diameters, lengths and lift; valve spring rate and fitted length; head gasket thickness; clutch plate diameters; cam chain pitch and links for the 450; oil pump flow; any toleranced drawing; or any Aprilia patent or technical paper on this engine. Magazine figures on the whole engine were found: 71.4 lb (32.4 kg) and "over 13,000 rpm" for the SXV 4.5 (documented, [motorcycle.com launch report](https://www.motorcycle.com/manufacturer/aprilia/aprilia-sxv-and-rxv-new-model-introduction-14880.html)). Several forum and shop pages failed to load, so coverage is not complete. The 2009 RXV workshop manual, 206 pages, is on [Scribd](https://www.scribd.com/document/62596599/MSS-RXV-450-550-MY09-English-45325-75-100810153921), but only its cover text can be read without signing in.

## 15. Technical course 2003: service and electrical data

Source: Aprilia SXV/RXV 450-550 dealer training course, 82 pp ([`MANIFEST.md`](../../MANIFEST.md)). Every figure in this section is documented, at the page given. Temperatures are those at which the course quotes a resistance.

### Service

| Item | Figure | Page |
|---|---|---|
| Running in, 0 to 3 hours | Reduced-power configuration, at most 8,000 rpm | 17 |
| Running in, 2 to 15 hours (the course's ranges overlap) | Free configuration allowed, at most 75% throttle, rev limiter not to be reached | 17 |
| Rev limiter cuts in | SXV 450 12,500 rpm; SXV 550 12,000; RXV 450 11,500; RXV 550 11,000 | 17 |
| Service interval | Competition 15 hours; sport 30 hours; road 3,000 km | 18 |
| Idle, warm engine (speed in section 2) | About 5 ± 1° of throttle opening | 23 |
| Lower engine pin | Shims differ between left and right and between motorcycles | 46 |

The course gives one interval for each type of use and does not say on page 18 which work falls due. The handbook's charts (section 8) list separate steps for oil, filters, valve clearances and pistons.

### Control unit and sensors

One type of control unit serves all the models (p. 59). It works from a map of throttle opening against engine speed, taking both from the crankshaft and throttle position sensors. It corrects for intake air temperature, coolant temperature and atmospheric pressure, the last measured inside the unit. It also reads a tip-over sensor, a vehicle speed sensor and a gear sensor (p. 52). It drives two ignition coils, the injectors, the fuel injection relay, the lights relay (above 800 rpm) and the fan relay (p. 52). The pin table also lists a lambda probe signal and feed on pins 3 and 11 (p. 60), which the sensor list on page 52 omits.

| Part | Position and figure | Page |
|---|---|---|
| Crankshaft position sensor | Inside the generator cover, beside the stator; 500 Ω ± 20% at 20 °C | 53 |
| Throttle position sensor | On the throttle bodies; 4.0 to 6.0 kΩ maximum resistance at 20 °C; 5 V feed | 54 |
| Intake air temperature sensor | In the airbox; 6 ± 0.6 kΩ at 0 °C, 0.29 to 0.39 kΩ at 80 °C | 55 |
| Coolant temperature sensor | On the engine; 2.45 ± 0.14 kΩ at 20 °C, 0.32 kΩ at 80 °C | 56 |
| Tip-over sensor | In the air filter box; 0.4 to 1.4 V upright, 3.7 to 4.4 V tipped (65 ± 10° from vertical). The engine does not start with it disconnected | 57 |
| Gear sensor | On the gearbox; neutral 470 Ω, 1st 270, 2nd 680, 3rd 1,000, 4th 1,500, 5th 2,700 (each ± 1%) | 58 |
| Fuel pump and regulator | Regulator inside the pump, about 3.6 bar; pump about 1.5 Ω | 61 |
| Fuel injector | 12 Ω at 20 °C | 62 |
| Ignition coil | Primary 3.5 Ω ± 15%, secondary 20.1 kΩ ± 15%, at 20 °C | 63 |
| Spark plug cap (plug type in section 2) | About 5 kΩ (± 25% at 20 °C, p. 63) | 63, 64 |
| Starter relay | Coil 4.4 Ω ± 10% at 20 °C | 65 |
| Vehicle speed sensor | Hall effect, at the front wheel; 1.5 mm from the screw heads, +0.7/−0.9 mm | 66 |

The pages viewed give no figure for the generator, regulator or battery.

### Diagnosis

The dealer tool is Axone, software version 5.0.5 or later for diagnosis and 5.0.6 or later for new maps (p. 67), through the Walbro cable, code 8127819 (pp. 68–69). The connector is at the front on the left of the motorcycle (p. 70).

1. Map codes are five digits: model (1 SXV, 2 RXV), size (4 for 450, 5 for 550) and a three-digit serial. 14001 is SXV 450 map 001 (pp. 71–72).
2. The tool shows running time in hours and minutes, counted while the engine turns (p. 73).
3. Stored and present faults are not told apart; the dashboard lamp is lit only for a present one (p. 75). Faults in the speed sensor, tip-over sensor, fuel pump and fan are not detected (p. 77).
4. Adjustable settings are throttle end-stop learning, idle CO, injection time (± 5%, standard 1.00), wheel circumference and the number of speed-sensor pulses (pp. 79–81).
5. A replacement control unit needs throttle learning, the wheel settings and the map. Frame number, engine number and activation date cannot be entered again (p. 82).
