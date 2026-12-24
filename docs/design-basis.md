# Design basis: draft

What each engine is designed to do and the figures it is designed from, in engine-design order. Written for issue #8, first part on 2026-12-23. It covers the modified original engine and the custom engine and does not choose between them: that choice (#7) is the owner's.

Each figure carries its evidence status. "Calculated" here nearly always means calculated from assumed inputs, rank 4 in [`design-review-method.md`](design-review-method.md). Nothing has been built or tested, and a qualified engine designer must check the design before anything is made.

## 1. What this part settles

1. **Design for light load and many turns.** The reference ride needs 14 kW at 70 mph and under 2 kW on the lanes, yet the crank turns about 5.6 million times in 25 hours (calculated).
2. **The rod bearings are limited by load, the main bearings by oil film.** The rod shells need one of the stronger bearing materials. The custom engine's main bearings need more film before a shell is chosen.
3. **Both engines ask no more of the radiators and oil tank than the original does at the same road speed.** With the taller 15/44 final drive they ask slightly less. It is a comparison on one model, not proof that the original's cooling is enough.
4. **Three material choices should be looked at again:** the piston alloy, magnesium for covers that carry a joint or a bearing, and the head's strength when hot.

Sections 2 to 5 below are drafted. Crank and balance, lubrication, and valve train wait for results still being worked out on #12, #13 and #11, and will quote them from there. The remaining headings are listed on issue #8.

## 2. Requirements and duty cycle

The requirements are the owner's, in [`INTENT.md`](../INTENT.md), and their evidence is in [`requirements/matrix.md`](../requirements/matrix.md). They are not repeated here. The table adds the working figures that the design needs and the requirements do not give.

| Item | Modified original | Custom engine | Status |
|---|---|---|---|
| Limiter | 10,000 rpm | 9,000 rpm | chosen, D-15; draft value from the safety review (#23) |
| Final drive | 15/44 | not decided; 15/44 used here | chosen, D-15; assumed |
| Compression ratio | 12:1 | 11.6:1 | chosen, D-15; measured in the model |
| First oil interval | 25 h | 25 h, to compare like with like | chosen, D-15; assumed |
| Working life of cases, crank and rods | 500 h, about 21,000 km | the same | assumed here, see below |

**Working life.** The owner has set no figure. 500 hours is a design figure, to give fatigue and bearing sums something to be judged against, and is the owner's to change. Reports have original engines failing at 15 to 105 hours, and others reaching 312 and about 600 hours on major original parts (reported, [failure record](reference/failure-record.md)), so 500 hours is near the best reported. It does not apply to pistons and rings, which Aprilia renews at 9,000 km or 90 hours (documented, [reference data](reference/engine-reference-data.md), section 8).

### Reference ride

No ride by the owner has been logged, so the ride below is assumed. It averages 42 km/h. The sums and all inputs are in [`tools/duty`](../tools/duty/README.md). Figures are for the modified original; the custom engine is within 0.1 kW and 0.2 MPa of them at the same gearing.

| State | Share of time (assumed) | rpm | Crank power, kW | Peak cylinder pressure, MPa | Heat to coolant, kW | Heat to oil, kW |
|---|---|---|---|---|---|---|
| Dual carriageway, 70 mph | 22% | 6,994 | 13.7 | 4.3 | 9.6 | 4.3 |
| Overtaking, full throttle in fourth | 3% | 7,485 | 35.3 | 7.9 | 16.9 | 6.0 |
| Lane, firm and level, 25 km/h | 40% | 2,849 | 0.9 | 1.6 | 2.1 | 1.0 |
| Lane, soft climb, 17 km/h | 25% | 2,602 | 1.9 | 2.2 | 2.6 | 1.0 |
| Standing at idle | 10% | 1,900 | 0 | 1.2 | 1.1 | 0.5 |

All but the shares are calculated ([`results.md`](../tools/duty/results.md)). The full-throttle row uses the raised inlet pressure that matches the original's claimed power, so it is an upper figure.

### What follows from it

1. **Cruising is 22% of the time and 41% of the turns** (calculated). It sets the wear. Full throttle sets the stress. Full throttle at low speed sets the rod bearing load (section 3), although this ride never goes there.
2. **Final drive.** At 70 mph, 15/44 puts the modified original at 70% of its limiter and the custom engine at 78%. On the standard 15/48 the custom engine would run at 85% (calculated). So the custom engine has the stronger need for the taller drive.
3. **Reserve at 70 mph.** Fifth gear offers 21 to 34 kW against the 13.7 kW needed, enough for 1.1 to 2.8 m/s² (calculated). The low end leaves out all pipe tuning. No dyno curve is held to say where in the range the engine falls.
4. **Fatigue.** A part stressed once for each firing sees 10 million cycles in about 90 hours, and about 56 million in 500 hours (calculated). Parts must therefore be judged on long-life fatigue strength. Aluminium has no true endurance limit (recalled), so a strength quoted at 500 million cycles is the right kind to use.
5. **Fuel.** At 70 mph the model gives 4.6 l/100 km for the original on 15/48, 4.4 for the modified engine and 4.5 for the custom one on 15/44, and 4.7 for the custom one on 15/48 (calculated). The gain comes from the gearing. The differences are small against the model's uncertainty. [`tools/budgets`](../tools/budgets/results.md) gives 4.9 to 5.2 because it keeps the mixture 10% rich; this section assumes a chemically correct mixture at part load.

## 3. Bearings

### Rod and main bearings

Both engines use plain shells on a 35 mm crankpin and 38 mm main journals (documented for the original, reference data section 10; as drawn for the custom engine).

| Quantity | Rod bearing | Main bearing | Source |
|---|---|---|---|
| Highest load, custom, full throttle, raised inlet, average cycle, 3,000 rpm | 33.4 kN, 56 MPa | 20.8 kN, 23 MPa | calculated, [`cranktrain`](../tools/cranktrain/results.md) |
| The same, strongest single cycles | 40.5 kN, 68 MPa | 25.1 kN, 28 MPa | calculated, same |
| Modified original, 12:1, average cycle, 3,000 rpm | 33.7 kN, 58 MPa over 16.5 mm | not worked out; about 23 kN, 25 MPa for the original at 5,000 rpm | calculated, [`modified`](../tools/modified/results.md) and `cranktrain` |
| Least oil film, custom, 3,000 rpm | not worked out | 1.0 µm as drawn; 2.0 to 2.2 µm with a half groove | calculated, [#13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-8011854075) |
| Tilt of the housing across the bearing, custom | not worked out | 5.3 µm | calculated, D-17 |

Pressures are load over projected area. The shell's oil groove, feed hole and chamfers reduce that area and are not allowed for. The raised inlet stands for the original's claimed power; at 3,000 rpm the real inlet is unlikely to be helped that much (inferred), and without it the custom rod bearing sees 40 MPa. The film figures predate the crank change of D-16, which moves the loads by about 4% at 3,000 rpm (calculated, same comment). They also assume no tilt.

**Shell material.** One maker, King, [rates its materials](https://www.minimania.com/pdfile/Engine_Bearing_Materials.pdf) and asks for at least 10 to 15% in hand (documented; the table was partly garbled in the copy read, so confirm it with the maker). Converted from psi:

| Material, King's code | Rated load, MPa | Rod bearing, average cycle (56 and 58 MPa) |
|---|---|---|
| Aluminium-tin, AM | 40 | too weak |
| Aluminium-silicon, SI and HP | 55 | too weak |
| Tri-metal, CP | 60 | 3 to 7% in hand: too little |
| Tri-metal, stronger layers, SX | 66 | 12 to 17% in hand |
| Tri-metal, hardened overlay, XP | 70 | 20 to 25% in hand |
| Tri-metal, lead-free overlay, GP | 120 | more than double |

Basis for either engine:

1. **Rod shells:** rated at 65 MPa or more. The strongest single cycles reach 68 MPa in the custom engine and, scaled the same way, about 71 MPa in the modified one (calculated), so 80 MPa is the target if they are to be covered with 10% in hand. The strength of Aprilia's own shells is not known. The Kawasaki shells that owners fit (reported, reference data) need their rating found before they are recommended.
2. **Main shells:** every material in the table carries the load. The film decides. The same source prefers aluminium-silicon to tri-metal shells with a thin overlay where the film is often 1.5 µm or less, and the custom engine's film is 1.0 µm as drawn. The oil feed and groove should change first (#13).
3. **A lower limiter does not relieve the rod bearing, and limiting torque at low speed barely does.** Its worst load is full throttle at 3,000 rpm, but at 5,000 rpm it still carries 52 MPa (calculated, custom). The shell has to be strong enough. The reference ride never uses full throttle that low.
4. **Clearance.** The custom mains are drawn with 50 µm on diameter. The original's grading gives 9 to 32 µm (calculated from sizes reported by an owner, reference data section 10). A tighter bearing usually carries a thicker film at low speed and runs hotter at high speed (recalled). Try both in the film sums before the clearance is fixed.
5. **Dirt.** Coolant in the oil is the commonest route to bearing failure in the owners' accounts (failure record, failure 1). No figure above allows for it.

### Gearbox bearings

Both engines carry over the gearbox, so this holds for both.

| Bearing | Size | Rating, kN | Basic life over the reference ride, h |
|---|---|---|---|
| Input shaft, clutch side | 25 x 52 x 15 | 14.8 | about 780 |
| Output shaft, sprocket side | 25 x 52 x 15 | 14.8 | about 780 |
| Output shaft, right | 17 x 47 x 14 | 14.3 | about 3,990 |
| Input shaft, left | 17 x 40 x 12 | 9.95 | about 8,570 |

Sizes are documented (reference data, section 11). Ratings are documented for standard SKF bearings of those sizes; that Aprilia's match is inferred. Lives are calculated by ISO 281 with a shock factor of 1.5 (assumed). The positions along the shafts are those drawn in the custom model, not the original's. The distances between the shafts are the original's (calculated and measured on photographs, #17), because the model draws them too far apart for the carried-over gears (#116). Moving the bearings by 6 to 7.5 mm changed these lives by a fifth to a half (calculated), so measured positions matter.

All four exceed 500 hours. The two 25 x 52 x 15 bearings do so by a little over half, and most of their damage comes in the 3% of the ride at full throttle, so more hard riding would bring them below. The lives assume clean oil. In a wet clutch gearbox that shares its oil with clutch debris they will be shorter (recalled). Basis: renew all four bearings at any rebuild, and change the gearbox oil on the engine oil's schedule, as Aprilia's charts do (documented, reference data section 8). The custom model draws the right output bearing as 17 x 40 x 12, smaller than the original; #116 covers it.

## 4. Cooling

### Heat to be carried

The split between coolant, oil and exhaust is assumed (#13). On that issue its range moves the full-power coolant heat by about -16% to +26%.

| Case | Modified original | Custom engine | Original, 15/48 |
|---|---|---|---|
| 70 mph, heat to coolant | 9.6 kW | 9.5 kW | 10.1 kW |
| 70 mph, heat to oil | 4.3 kW | 4.3 kW | 4.8 kW |
| Soft climb at 17 km/h, heat to coolant | 2.6 kW | 2.5 kW | 2.7 kW |
| Limiter at full throttle, heat to coolant | 21.1 kW | 19.5 kW | 23.5 kW |
| Limiter at full throttle, heat to oil | 8.6 kW | 7.5 kW | 10.5 kW |

All are calculated in [`tools/duty`](../tools/duty/results.md). The whole-engine budgets in `tools/budgets` give 9.8 to 9.9 kW to coolant at 70 mph on 15/44, from the same model with a round 14 kW of power and a richer mixture.

**Reading.** Each engine puts less heat into coolant and oil than the original in every case. The original's radiators and tank should therefore serve either engine at least as well as they serve the original, provided the air reaches them as before (inferred). Whether they serve the original well is not known: neither their size nor any temperature has been measured.

### Basis

| Item | Figure | Status |
|---|---|---|
| Steady cooling point | 12 kW to coolant at 70 mph in 35 °C air with coolant at 100 °C: 185 W/K from the radiators | calculated from the 9.6 kW above with 25% in hand (chosen) |
| Low-speed point | 3 kW at 17 km/h with the fan, same temperatures: 46 W/K | calculated from the 2.6 kW above, rounded up |
| Water pump | 41 l/min at 10,000 rpm; 38 l/min at 9,000 rpm | calculated for a rise of 8 °C (assumed). Flow is taken as proportional to speed, so at 5,000 rpm and full throttle the custom engine's coolant would rise about 10 °C, and at 3,000 rpm about 12 °C (calculated from the heat on #13) |
| Coolant | 50% antifreeze, 1.1 litres | mixture documented, service manual; volume documented, SXV handbook 2008, and taken for the RXV (inferred) |
| Boiling margin | 7 °C above the 100 °C limit before cap pressure is counted | documented boiling point of 107 °C for a 50% mixture by volume ([source](https://engineeringtoolbox.com/ethylene-glycol-d_146.html)) |

1. **Full power is treated as a burst.** If the radiators shed only half of the overtaking heat, the coolant warms by about 32 °C a minute (calculated, with 12 kg of metal warming alongside, assumed). An overtake of ten seconds is covered. Minutes at the limiter are not, and would need 300 to 325 W/K.
2. **The lanes may run the engine too cold.** The lane state gives the coolant only 2.1 kW. Radiators that pass the steady point, taken at half their conductance at lane speed (assumed), would shed that with the coolant about 23 °C above the air (calculated). Cold running lets fuel and water collect in the oil (recalled), which works against a longer oil interval. A search of the service manual's text and the SXV handbook found no thermostat (documented as absent from the text; drawings not checked). **Proposal:** fit a thermostat to the custom engine, and look for one on the owner's.
3. **Oil heat.** At 70 mph 4.3 kW has to leave through the tank and cases. No oil cooler is drawn. [`tools/budgets`](../tools/budgets/results.md) estimates that the cases, covers and tank shed only 0.7 to 2.1 kW (calculated from assumed air cooling), which would leave half of the heat or more for the coolant or a cooler. The original faces the same sum with slightly more heat, so either it runs hot or the assumed split is too high (inferred). **Proposal:** leave room for an oil cooler on both engines, and decide on it once the original's oil temperature after a steady 70 mph run is known.
4. **Keep coolant away from the case joint.** This is the original's commonest reported failure. The custom engine has no coolant passage in its cases (checked in the model, failure record), and that is to be kept. The modified engine depends on how well the joint is resealed.

## 5. Materials and manufacturing route

The custom engine's materials are as drawn in the model and listed with their processes in [`data/bom.md`](../data/bom.md). The modified engine keeps Aprilia's parts, most of whose alloys are not known. The table holds only the points that affect a design decision.

| Part | Material now | Governing point | Basis |
|---|---|---|---|
| Heads and barrels | A356-T6 (custom) | Strength when hot. In the related T7 temper, yield falls from 211 MPa cold to 184 at 150 °C, 158 at 200 °C and 122 at 250 °C, and cylinder heads reach up to 250 °C (documented, [PMC7085052](https://pmc.ncbi.nlm.nih.gov/articles/PMC7085052/)) | Check the head with the strength at its own temperature. Room-temperature figures overstate it. No head temperature has been calculated |
| Cases | A356-T6 (custom) | Fatigue at the bearing wall. Lowest factor 1.11 with the raised inlet against a target of 1.5 (calculated, D-17) | Ask a foundry for the fatigue strength of its own castings before adding metal. Unknown alloy on the original |
| Piston | 2618 (custom); 12:1 forging not chosen (modified) | Life against strength. 4032 has about 12% silicon, wears less and needs less cold clearance, because 2618 expands about 15% more. 2618 is stronger and more tolerant of knock (documented, [JE Pistons](https://info.jepistons.com/2618-vs.-4032-material-differences)) | **Proposal:** ask for 4032 first on both engines, as the ride is lightly loaded. Keep 2618 if the pin bosses do not pass in 4032: broken bosses are a known fault |
| Crank | 32CrMoV13, nitrided (custom); original forging kept (modified) | Fatigue factor 1.53 against 1.5 (calculated on assumed strengths, D-20). Strong tri-metal shells also call for a hard journal (recalled) | A supplier's fatigue figure is needed. Do not regrind a nitrided journal without renewing the case (recalled) |
| Rods | Titanium 6Al-4V (custom); original kept (modified) | Titanium wears against steel | Coated side faces and a small-end bush are required, D-16 |
| Valves | 21-4N steel (custom); titanium, not to be ground (original, documented, Aprilia's 2003 course) | Mass against wear | Left to the valve train section, because valve mass sets the spring |
| Covers | AZ91 magnesium (custom); magnesium on the original's head, clutch and flywheel covers (documented, same course) | AZ alloys lose strength and creep above about 120 °C (documented, [review](https://www.hereon.de/imperia/md/content/gkss/zentrale_einrichtungen/bibliothek/journals/2018/mo_36063.pdf)), so bolted joints relax. Hot oil can come near that (recalled) | **Proposal:** magnesium only for covers that seal splash. Use aluminium where a cover carries a bearing, an oil feed or coolant |
| Buckets | Case-hardened steel with DLC (custom); chrome plated on the inlet side (original, reported) | Flaking chrome is a repeated fault (failure record, failure 3) | DLC on both engines |

**Manufacturing route, custom engine.** Cases, heads and barrels are sand castings, heat-treated and then machined. [Printed sand cores](reference/improvements-since-2006.md) suit one-off and short runs. The crank and rods are forged, then machined and finished; for one or two engines, machining from bar is the likely substitute (recalled), and its fatigue strength must be stated separately. No supplier has seen the design.

**Manufacturing route, modified engine.** Only the pistons, sprocket, any flywheel weight and possibly the tank are new, and all are machined or bought. The case joint, barrel heights and bearing classes need inspection, not manufacture.

## 6. What is not confirmed

| Assumption | What rests on it | What would settle it |
|---|---|---|
| The shape of the ride | Heat, bearing life, turns | A log of speed and rpm from a few of the owner's rides |
| Cylinder pressures, uncalibrated | Every load and heat figure | A dyno curve; a measured pressure trace |
| Drag, weight and tyre size | Power and rpm at 70 mph | A coast-down test; the rolling circumference |
| How the heat splits between coolant, oil and exhaust | Section 4 | Coolant flow and temperatures on the original |
| Radiator and tank capacity | Whether either engine stays cool | Size and temperatures of the original's |
| Positions along the gearbox shafts | Gearbox bearing lives | Measurements from an opened gearbox |
| Shell material and rating | Rod bearing margin | A shell maker's data for the chosen part |

The measurements on the motorcycle are parked for now (owner, 2026-12-23), so the figures that depend on them stay unconfirmed.
