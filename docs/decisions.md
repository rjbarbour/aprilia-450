# Decisions

Newest last. Each entry: the decision, what it replaced, the reason, and what would reverse it.

## D-01 Service target is rebuild life and dependable running (2026-12-22)
Replaced "1,000 miles between services". Aprilia's road-use service interval is already 3,000 km, so the interval was never the problem. Reversal: none expected.

## D-02 Baseline engine is the RXV 450 (45.2), 76 x 49.5 mm (2026-12-22)
Replaced the SXV 550 baseline used for the first model. The owner's motorcycle is an RXV 450. Bore and stroke stay parameters. An 80 x 55 mm build also needs taller barrels and longer cam chains; that rebuild is untested.

## D-03 Interface comes from the Hexagon Metrology / Cardiff Racing engine scan (2026-12-22)
Replaced placeholder mount positions. The scan is of an SXV 550. One frame per version takes both engine sizes, so the mounts are taken as common across sizes. Common across RXV and SXV is not established. Reversal: a tape measurement on the RXV 450 that disagrees, starting with swingarm pivot to upper mount, 280 mm.

## D-04 The engine is carried on three points: swingarm shaft, lower rear pin, upper mount in the V (2026-12-22)
Replaced a four-mount reading of the scan. The service manual's removal procedure withdraws only these three. The front lower boss (point C) is not used as a mount until its purpose is known.

## D-05 Second-pass model keeps the 45.2 layout and changes the life-limiting details (2026-12-22)
Vertically split cases, separate barrels, one-piece crank on plain bearings, split rods, SOHC with inlet buckets and an exhaust rocker. Changes: three-ring pistons, about 12:1 compression, lower rev ceiling. This is a draft choice for the second pass, not the outcome of the option comparison (reworked original, new internals in original cases, clean-sheet replacement), which has not been done.

## D-06 Gearbox is carried over from the RXV (2026-12-22)
The model holds shafts and gear pairs at the service manual's tooth counts and no internal detail. Only the interface is designed.

## D-07 Stay on the 3D Builds design language for now (2026-12-22)
Considered build123d. The page's kernel code references Open CASCADE, so a switch changes language and tooling, not the geometry engine, and would cost the page's joints, Try it, Build it and stress tests unless STEP import preserves them. Reversal: cast exteriors that the design language cannot express, or a wish to own the source in a separate toolchain. Before any switch, test one case half through build123d and STEP import.

## D-08 GitHub Issues is the sole work tracker (2026-12-22)
Replaced the Backlog.md CLI, which was initialised in commit 1f9390d under the default in the AXON Project Control-Plane Artefact Model and retired the same day on the owner's instruction. Its one task became issue #1. Status is held in `status:` labels because a Claude cloud session can write issues, labels and milestones but cannot write a GitHub Project. Reversal: the owner adopts another tracker, or project fields become writable and the owner prefers them to labels.

## D-09 Simulation: torque-map replay for the dyno display, crank-angle cylinder model for load checks (2026-12-22)
Replaced the single assumed mean effective pressure behind Try it's power figure as the only performance model. A torque map cannot give cylinder pressure against crank angle, and the load checks need it; the same mean torque allows a 2.3-fold range in peak big-end force (calculated, synthetic case in `resources/simulation/experiments.md`). Pipe-wave and three-dimensional models wait for intake and exhaust dimensions and for the option decision. Detail in [`simulation-fidelity.md`](simulation-fidelity.md). Reversal: a measured cylinder pressure trace from a running 45.2, which would replace the assumed burn rates and could show that a simpler or a fuller model is needed.

## D-10 Service target is the service interval, halfway to a Honda CRF300L; the use case is road to green lane (2026-12-22)
Replaced D-01. The owner's answers are on [issue #28](https://github.com/rjbarbour/aprilia-450/issues/28#issuecomment-7967507369). His complaint is the oil change every 7 to 15 hours (recalled by the owner; Aprilia's schedule not yet read), not rebuild life alone. D-01 said Aprilia's road service interval is 3,000 km; that figure has no source in this repository and is withdrawn (recalled). The use case is 70 mph on a dual carriageway for tens of minutes with acceleration in reserve, then low-speed running and idling on green lanes. The owner accepts 5 to 10 hp less peak power and a small increase in mass (requirements he set, same source). Consequence to resolve in the design basis (#8): on the standard RXV gearing (documented, reference data §3) 70 mph is about 7,500 to 7,800 rpm in top gear (calculated; rear tyre rolling circumference 2.05 to 2.14 m assumed), and the gearbox is carried over (D-06). D-05 says the rev ceiling is lowered but gives no figure. The model source holds 10,000 rpm (`model/source/crank.part.txt`), at which 70 mph is 75% to 78% of the ceiling (calculated). The first-pass rod check used 9,000 rpm, and the safety review (#23) is setting the model to that figure; at 9,000 rpm, 70 mph is 83% to 87% of the ceiling (calculated). The design basis fixes the ceiling. Reversal: Aprilia's own schedule, once read, showing a different baseline; or the owner setting figures.

## D-11 Crankcase breather moved to the right half's rear face (2026-12-22)
Replaced a breather union on the left half's top, which the safety review (#23) measured at 8.5 mm from the rear exhaust stub with its hose tail in a 13.7 mm gap beneath it. The union is now on the right half's sloping rear face at (-46, 204, 71.4) mm in the model's axes, tail pointing up and back, 86.9 mm from the centre of the rear exhaust port face (measured in the model; `model/checks/results-1797976742-71da/breather_to_exhaust.txt`). It is meant to keep an oil-mist hose away from the exhaust; nothing has been built or tested. The original engine's breather position has not been read from a source, so this union is not at an original interface position. Reversal: the frame scan match (#2) showing no room under the frame there, or the original's vent routing, once read, giving a better place.

## D-12 Work on a modified original engine and a custom engine side by side (2026-12-23)
Replaced the steering constraint to consider reworking the existing engine before committing to a clean-sheet design. The owner chose this in the project conversation over working on the modified original first, which was recommended, and over the custom engine only. The owner accepts slower progress on each.

- Modified original: keeps the original cases, crank, heads and gearbox, and changes the fewest parts that serve the outcomes in `INTENT.md`. Changed internals such as pistons and valve springs belong here, so it takes in option 2 of issue #7 (new internals in the original cases). That grouping is inferred.
- Custom engine: the existing second-pass model carries on. D-05 still describes it as a draft.

This sets the order of work. It does not choose the final design, and the scored comparison in #7 stays open. The scope in `INTENT.md` section 7, a design study and a CAD model, is unchanged. Reversal: the owner choosing one option, or evidence that the modified original cannot be pursued, such as an unusable original crank or cases with no replacement.

## D-13 Lower rear mount lug and pivot wall cored; positions unchanged (2026-12-23)
Replaced solid metal in the lower rear mount lug and below the swingarm pivot in both case halves with one pocket each, to cut case mass (#52). The mount bore and the pivot bore keep their positions and diameters; the lug keeps 8 mm of metal round the mount bore (as drawn, `model/generators/cases.py`), and the pivot tube has a 5 mm wall. Recorded after the model was changed, not before as the rule asks, because the change was not recognised as one to a frame mount until review. No mount or pivot load has been calculated and neither half has been stress-tested with these pockets, so the lug and pivot wall are unverified. Reversal: a mount load from the torque reaction and chain pull (issue #60) or a stress test (issue #14) showing the lug or the pivot wall short of its criterion; the pockets are then filled or reshaped. D-12 is reserved by pull request #61.

## D-14 A second wall holds the inner end of each main bearing boss (2026-12-23)
Replaced a single 5 mm outer wall as the main bearing support in both case halves of the custom engine. A 6 mm wall, 37 to 43 mm from the centre plane, now also ties the inner end of each bearing boss to the crank chamber wall. It has three drain openings and a rounded notch where the cylinder bore would have cut it, with a rim 6 mm wide and 6 mm deep behind the wall round the notch. In the right half the upper rib is turned 17 degrees so that the bore does not cut it. Mass added: 188 g for the pair (measured in the model). Reason, all calculated, on the same mesh settings before and after: under the 8 MPa firing load (assumed) the largest bearing tilt over the 24 mm width was 45 µm and is now 5 µm; the first-percentile fatigue factor of the wall, full throttle with the raised inlet at 3,000 rpm, was 1.18 left and 1.36 right and is now 1.84 on both sides, against a target of 1.5 (assumed). **The target is not met everywhere:** the four ends of the notches read 0.99 and 1.22 (left) and 1.09 and 1.25 (right), against lowest spots of 0.78 and 0.79 before. Without the rim, which adds 19 g, the lowest were 0.75 and 0.87. A plain 8.5 mm wall was tried and rejected: 114 g (measured in the model) and still 27 µm of tilt (calculated, coarser mesh; `thicker_wall_trial.txt` in `model/checks/results-1798042259-4cfb/`). This is a draft-level choice made by Claude under section 6 of `INTENT.md`, not by the owner. No mount, output shaft or port face moves. Nothing has been built. Reversal: the notch ends cannot be brought to the target; the wall cannot be cast or its core cleared; or the oil held behind it or the drag on the crank proves unacceptable. The 3D Builds version to go back to is `1798042194-40a8`; the wall was added in version `1798042259-4cfb` and the rim in `1798043944-db66`. Results: `model/checks/results-1798043944-db66/` for the shape as it stands, and `model/checks/results-1798042259-4cfb/` for the case before, the wall without the rim and the rejected trial. D-12 is reserved by pull request #61.

## D-15 Draft specification of the modified original engine (2026-12-23)
Drafting choices made by Claude within the current pass, for issues #73 to #77. The owner accepted them on 2026-12-23 as the starting point; other specifications may be tried later. The entries below stay drafts until the measurements they name are taken. They replace the working proposal on issue #8 (limiter 10,000 rpm, final drive 16/45 to 16/42, idle near 1,400 rpm). Figures below marked calculated are in [`tools/modified/results.md`](../tools/modified/results.md).

- **Limiter 10,000 rpm** (chosen), against 11,500 (documented). Inertia load falls to 76% (calculated). Reversal: a dyno curve showing less than 45 hp.
- **Compression 12:1** (chosen), with a new piston up to 15% heavier than the original (chosen limit) and a second compression ring only if the crown height allows it. Reversal: sound original pistons, which would stay in for a first build. D-18 proposes a limit on this.
- **Original valve springs kept for a first build**, if they measure within limits. Softer springs, at 72% of the original force (calculated, on an inferred original margin), wait for a measured original. Reversal: springs out of limits.
- **Final drive 15/44** (chosen), about 7,000 rpm at 70 mph (calculated, tyre assumed), in place of 15/48 (documented). A 16-tooth front sprocket is set aside: it is standard on the SXV 550, where one owner reports no clearance to the swingarm (reported, https://www.apriliaforum.com/forums/archive/index.php/t-118816.html). Reversal: slow running in first gear unacceptable, or 70 mph still too busy; 15/45 or 15/42 is then the next step.
- **Flywheel weight no more than 250 g at 55 mm radius** (chosen), and only after the crank taper is measured. With the taper as assumed, the peak torque through it is already near what it can pass (calculated). Idle of 1,400 rpm is dropped: it would need about 1.3 kg (calculated). Reversal: a measured taper with margin. D-30 proposes no weight for the first build.
- **Engine oil 2.1 litres** at a change (chosen), against 1.25 (documented). Interval to start from: 25 hours, about 1,000 km at an assumed 40 km/h (calculated: 15 hours from the unrestricted version's chart, scaled by oil volume, and not halved for off-road use). That 15 hours is the repeat change is inferred, on evidence read after the owner accepted this draft: the chart's other heading, "every 3 hours", repeats the run-in list, and Aprilia's course gives nothing shorter than 15 hours (reference data section 8). The 5-hour interval that a literal reading would give is dropped. Halved for off-road use, as the handbook asks, the same sum gives about 12 hours (calculated), so take an oil sample by then, before running to 25. Oil analysis would have to support each longer step: 2,500 km, then about 5,000 km for road use (calculated: the restricted version's 3,000 km scaled the same way, and half of it off road). The 6,500 km that a literal reading of D-10 gives is not supported. Reversal: analysis results, or evidence that the 3-hour heading is meant literally after all.

D-10 withdrew a 3,000 km road interval because it had no source. The SXV handbook of 2008 now gives it, for the restricted road version, with half that off road (documented, reference data section 8). The owner's 7 to 15 hours is close to the 15 hours of the unrestricted version's chart.

The owner also asked that a Rekluse automatic clutch stay possible. None is adopted. Nothing above has to change for one: it runs in the gearbox fluid, not the engine oil (inferred from the separate circuits, reference data sections 2 and 4). If one is fitted, try it first without the flywheel weight, because both are there to prevent stalling and the weight loads the crank taper. The kits, their fit and what to check are in reference data section 12.

## D-16 Heavier crank webs and titanium rods to balance the custom crank (2026-12-23)
Decided by the owner on 2026-12-23, from four options with their costs on issue #12: heavier counterweights with titanium rods, in place of the crank and 4340 steel rods drawn before. The calculation in `tools/cranktrain` gave that crank 31% of its best counterweight. Drawn as follows, and these details are Claude's drafting choices: counterweight radius 59.5 mm (was 57); webs that narrow from 50 mm at the main journal to 46 mm at the crankpin; grooves of 2.5 mm radius between webs and journals, which had sharp corners; the crank in nitrided 32CrMoV13 steel in place of 4340; rods in titanium 6Al-4V with the shank 4 mm wider at the small end. Results: 72% of the best counterweight, and the shaking force at 9,000 rpm falls from 21.3 to 8.4 kN (calculated); engine mass falls by 0.38 kg (measured in the model). The lowest fatigue factor of the crank is estimated at 1.55 against 1.5, and the rods pass at 9,000 rpm and fail at 10,500 rpm, as the steel ones did; the strengths are assumed ([criteria and results](../model/checks/results-1798065286-629b/criteria.md)). No mount, output shaft or port face moves. Nothing has been built. Reversal: a supplier's fatigue figure for the crank steel or the titanium that puts either below its criterion; no practical coating for the rods' side faces; or the cost of titanium rods. The 3D Builds version to go back to is `1798065082-a18e`; the change was saved in `1798065286-629b`.

## D-17 The bearing wall notches are reshaped; the fatigue target is met only at untuned pressure (2026-12-23)
Changes the wall of D-14 where the cylinder bores pass it, in both case halves of the custom engine. The notch is narrower with 9 mm corners and runs right out to the bore, the rim behind it is 3 mm wide (was 6), the corner of the gap in front of the wall is rounded, and one drain opening in the left half is 7 mm (was 9). These dimensions are chosen in drafting (assumed, with no outside source) and are set in [`model/generators/cases.py`](../model/generators/cases.py). Under the loads of the new crank and rods (D-16), at 3,000 rpm and full throttle, the lowest fatigue factor is 1.11 left and 1.21 right with the raised inlet (was 0.96 and 1.10) and 1.52 and 1.65 untuned (was 1.31 and 1.51), against 1.5 (target and casting strength assumed; factors calculated). The largest bearing tilt is 5.3 µm (was 4.7, calculated). The pair of halves is 48 g lighter (measured in the model). **The target is not met with the raised inlet**, which stands for the original's claimed power. Tried and rejected: extra ribs, a floor fillet, pads at the notch ends, and no rim. What would close the rest is lower peak pressure, a stronger casting or a thicker wall, each of which has a cost to weigh. This is a draft-level choice made by Claude under section 6 of `INTENT.md`, not by the owner. No mount, output shaft or port face moves. Nothing has been built. Reversal: the reasons in D-14, or a mesh study that moves these figures below the ones they replace. The 3D Builds version to go back to is `1798065286-629b`; the change was saved in `1798066010-f93a`. Results: `model/checks/results-1798066010-f93a/`.

## D-18 Reliability work added to the modified original's draft (2026-12-23)
Drafting choices made by Claude, not by the owner, for issue #121. They add to D-15, which the owner accepted as a starting point before these were written. Failure numbers are those of the [failure record](reference/failure-record.md), section 3. D-15 on its own is not meant to address failures 1 to 4. Nothing in this entry has been bought or tried.

**Revised on 2026-12-24 (#150), after the owner described his engine.** All of this is recalled by the owner; no rebuild record has been read.

- A specialist in these engines has rebuilt it.
- It had failed after an oil leak or a lack of maintenance, which damaged the crank and a big end. The crank was sprayed with new metal and reground to size. The owner regards this as repaired.
- The owner regards the case joint seal as a problem that rebuilders solved long ago.

The case joint entry is therefore withdrawn, and so is the coolant check on the oil samples. The entries that remain describe parts the rebuild may already have renewed. Ask the rebuilder what was done before buying a part or opening the engine for any of them.

- **Case joint (failure 1).** Withdrawn. If the cases are ever opened again, use the rebuilder's own method and sealant.
- **Barrel height (failure 2).** If the rebuilder has no record of it, then the next time the heads are off, measure the height of each barrel above the case at four points. Accept no more than 0.05 mm of difference round one barrel (assumed; borrowed from the manual's limit for head distortion, reference data section 9, which is not a limit for barrel height). No target height is adopted: Aprilia's was not found, and the 0.03 to 0.15 mm that owners quote (recalled, failure record section 3) has no measured basis. The gasket maker has to give the range for the gasket used. Reversal: a figure from Aprilia or the gasket maker.
- **Inlet buckets (failure 3).** Ask the rebuilder which buckets are fitted. Unless they are DLC-coated (diamond-like carbon), fit four that are, and clean the oil jet in each head. One rebuilder says that Aprilia changed to DLC in 2011 (recalled, [thread](https://www.gtamotorcycle.com/xf/threads/aprilia-sxv550-winter-project.178588/)); no Aprilia source was found, so do not judge fitted buckets by the year of the engine. The number now on sale, 855632, replaces AP9150107 (documented, [dealer page](https://www.motorcyclespareparts.eu/en/piaggio-parts/855632)), so it may be the coated part (inferred); ask the dealer before ordering. If it is not, have a coating firm coat new ones. Marked cam lobes would damage new buckets (inferred), and new RXV camshafts are listed as no longer available (documented, `data/parts.csv`), so inspect the lobes first. Reversal: the buckets already fitted prove to be DLC-coated and unmarked, or a coating firm advises against it on this camshaft.
- **Pump seals (failures 4 and 10).** If the rebuild did not renew the oil pump and water pump shaft seals, renew them and measure both shafts where the seals run. Fit the later water pump seals. Two seals with a drain between them are not proposed, because the original housing has no known room for them. Reversal: a worn shaft, which needs repair before a new seal is worth fitting.
- **Rod screws (failure 6).** Fit new screws whenever a rod is opened. Tighten them by measured stretch, to the bolt maker's figure and with its lubricant. The manual's method, for its own screws, is 15 Nm plus 48 to 50° with Molykote G-n Plus on the threads (documented, pp. 2-7 and 2-8; printed "Molicote G-N Plus"). Reversal: no stretch figure to be had, or no access to both ends of the screw; then use the bolt maker's torque and angle.
- **Generator screws and flywheel nut (failure 7).** With the left cover off, refit the stator screws with fresh Loctite 270 at 8 Nm (documented, p. 2-7) and check the flywheel nut. Reversal: none expected.
- **Pistons (failure 5).** This narrows D-15's reversal. The pistons now fitted stay in for a first build only if they are sound and not the early flat-top type. The rebuilder should know the type. A new piston's drawing needs a strength check round the pin. Reversal: evidence that the early type lasts at 10,000 rpm.
- **Starting (failure 8).** Free the decompression valves, fit the later starter gears if the early ones are there, and keep to 6 seconds of cranking (documented, technical note 027-2006). Reversal: none expected.

Failures 9, 11 and 12 get inspection only, and only when the engine is next opened, because their causes are not established. Look for cracks in the primary pinion and 40-tooth timing gear, wear in the shells and wear in 3rd and 5th gears. Not adopted from the survey: a multi-layer steel head gasket, until the barrels are measured; a lithium battery, which cranks worse in the cold; and another engine computer, unless the original fails or cannot be mapped.

No mount, output shaft or port face moves.

## D-19 The repository is the record of the model, and `shared.json` owns the dimensions parts share (2026-12-23)
Drafting choices made by Claude within the current pass, from the architecture review on issue #34; the owner can change them. They replace two sources of truth, the 3D Builds design and `model/source/`, and sizes written out separately in each part that uses them.

- **`main` is the record of the model.** The 3D Builds design is the working copy of whoever holds the turn to save it. A turn starts by comparing the two and ends with a pull request. Reason: on 2026-12-23 a save from one session overwrote another's work.
- **[`model/shared.json`](../model/shared.json) defines each dimension that several files repeat.** `model/generators/shared.py` writes the copies, and `tools/checks.sh` fails when one disagrees. The mounts, ports, output shaft, deck height and cylinder angles stay with section 6 of the reference data and `tools/interface/`. Reason: a Partdown file cannot read a value from another, and of 68 trial builds that each changed one part's copy of a shared size, 31 gave no warning (measured, issue #33).
- **The model language stays Partdown** (D-07) until the trial in issue #22 is reviewed.

No part, position or size changed. Reversal: a change of model language in which parts can share a value, which would make the list and its script unnecessary; or the owner preferring to work in the 3D Builds page first.

## D-20 Main bearings fed from above through half-grooved shells, and a one-way crankcase breather valve (2026-12-24)
Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #13. They replace two details of the custom engine: main shells grooved all round and fed at the side that carries the firing load, and an open 14 x 8 mm slot through which the crank chamber breathed into the gearbox.

- **Oil feed.** The oil groove runs round the upper half of each main shell only, so the lower half carries the firing load on an unbroken film. The calculated film at 3,000 rpm and full throttle is about twice as thick, 2.0 to 2.2 µm against 1.0 ([issue #13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-8011854075)). A channel behind each shell, 5 mm wide and 3 mm deep, carries oil from the existing case drilling to the front end of the groove. A 4 mm drilling straight across each main journal keeps one of its ends in the groove at every crank angle.
- **Crank drilling.** The drilling from each main journal to its crankpin is 3 mm (was 5). It passes close under the groove round the crankpin, which is the weakest place in the crank. On a finer mesh than D-16 used, the lowest fatigue factor at 3,000 rpm with the raised inlet is 1.66 with no drilling, **1.42 with the 5 mm drilling** and 1.53 with the 3 mm one, against 1.5 (calculated; strengths and target assumed). **The 1.55 reported in D-16 was therefore too high, and that crank did not meet the target.** Feeding oil through the end of the crank, as the original does ([route comparison on issue #13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-8012578868)), needs the same drilling into the crankpin, so it would not make the crank stronger, and it adds a sealed joint.
- **Breather valve.** A 12 mm passage leads from the crank chamber to the hollow between the cylinders, where a bought-in reed valve lets gas out and is meant to stop it returning. A new union on the front slope of the roof takes a hose to the oil tank. The calculated chamber pressure is then about 0.76 to 1.01 bar, and the pistons lose 2 to 4 W pumping gas instead of 60 to 110 W (same source). The gearbox keeps the breather of D-11 and is now separate from the crank chamber. D-59 changes the passage, the petal and the hoses, and adds an oil separator.

The sizes of the channel, passage, valve, drain and union are chosen in drafting (assumed, with no outside source) and set in [`model/generators/cases.py`](../model/generators/cases.py) and `model/source/`. The bearing wall was solved again with the channels: the lowest fatigue factors are 1.55 left and 1.86 right untuned, and 1.13 and 1.36 with the raised inlet (were 1.52, 1.65, 1.11 and 1.21), against 1.5. The left half's changes are within what a new mesh can move. The channels themselves read 1.85 or more. **The target is still not met with the raised inlet.** With the torque held to the 42 N m of the design basis, the lowest over 2,000 to 9,000 rpm are 1.23 left and 1.46 right, so it is not met there either. The engine is 0.09 kg heavier (measured in the model). No mount, output shaft or port face moves. The new union is one more hose on the bike: the hose is meant to go to the oil tank and its route is not drawn. On the original, the engine breather pipe can let oil into the air box (documented, Aprilia's 2003 technical course, page 22). Nothing has been built.

Not settled: oil that collects in the side chests has no drawn way back to the crank chamber, because a plain drain hole there would let gas past the valve. A small one-way valve on each drain, or one low down between the chamber and the scavenge well, are the candidates. The petal's natural frequency and life are not worked out, and the hose's room under the frame is unchecked. The film figures use the drawn clearance of 25 µm on the radius; an aluminium case that warms by 100 K (assumed) would open it to about 46 µm (calculated). The least film at 3,000 rpm is then 1.1 to 1.2 µm, about half the figure above, and 0.7 µm with thinner oil at 4.5 mPa·s (calculated, [`oil_film_warm.txt`](../model/checks/results-1798071962-5505/oil_film_warm.txt)). The shells have to be fitted tighter when cold, and that clearance is not chosen yet.

Reversal: a bearing supplier's advice against half-grooved shells; a crank supplier's fatigue figure that puts the crank below its target; too little oil reaching the rod bearings through 3 mm (the drop through it is about 8 kPa at 2 litres a minute, calculated); or an oil return that cannot be made to work with the valve. The 3D Builds version to go back to is `1798068330-ef7c`; the change was saved in `1798071962-5505`. Results: `model/checks/results-1798071962-5505/`.

## D-21 Gentler inlet lobe, lobe centres further apart and draft valve springs in the custom engine (2026-12-23)
Two draft choices made by Claude, not by the owner, for issues #98 and #11. They replace the inlet lobe drawn before, lobe centres at 48 cam degrees with deeper piston pockets, and a placeholder spring. Every figure below is calculated unless marked. Nothing has been built or tested.

- **Lobe centres apart**: inlet 50.5 and exhaust 51.5 cam degrees from top dead centre. The piston's valve pockets go back to their first depth, 4.8 and 4.2 mm below the closed valves. The least valve-to-piston gaps are 2.17 mm inlet and 2.54 mm exhaust, against targets of 2.0 and 2.5 mm (assumed). Compression rises from 11.60 to 11.78:1. Full-throttle torque changes by between -0.6% and +5.3%, and light-throttle torque rises by 2 to 4%. Burned gas left in the cylinder at 1,800 rpm, nearly shut, falls from 21% to 18%, which should help steady slow running. With the raised inlet, which stands for pipe tuning, torque falls by 1 to 3%. Untuned peak pressure rises by up to 0.2 MPa. The bearing wall has not been solved again at that pressure. Scaled by it, the wall's lowest untuned fatigue factor at 3,000 rpm would fall from the 1.55 of D-20 to about 1.50, against a target of 1.5. The crank's lowest factor is not affected, because the raised inlet sets it and that pressure does not rise. Reversal: a pipe design that shows more is lost than gained at the speeds this engine is used at, a case that needs the lower pressure, or a slow-running test that shows no benefit. To reverse, set both centres to 48 and the pockets to 5.28, 4.6 and 34.5 mm, as in model version `1798067135-89fd`.
- **Gentler inlet lobe**: same lift, base circle, open period and ramps. The deceleration builds over half of each side, so it is lower where the lift is lower and the spring weaker. No spring tried met every target with the lobe it replaces; one does with this lobe, at about 25% less force at full lift. The least radius of curvature is 5.23 mm (was 3.19). The area under the lift curve is about 1% smaller. Reversal: a cam grinder's advice, or valve gear measured to be much lighter or heavier than the 82 g used here. To reverse, set `hold_share` to 0.04, `fall_share` to 0.16 and leave out `nose_build_share` in `tools/cam/inputs.json`.
- **Draft springs**: inlet 3.3 mm wire, 18.5 mm mean diameter and 3.5 working coils; exhaust 3.0, 17.0 and 3.75. Seat and full-lift forces are 70 and 464 N, and 120 and 404 N. The targets are 1.3 times the force needed at 9,000 rpm, a fatigue factor of 1.2, and a natural frequency 13 times the camshaft's (all assumed or recalled). Reversal: a spring maker's advice, or a different rev limit.

The exhaust lobe stays overloaded: 1,096 MPa on its 6 mm width against 600 to 750 MPa from a teaching source (documented). A 14 mm roller drawn on a copy of the model fits and gives the same lift, but its contact stress is also about 1,100 MPa. It is not adopted, because no published limit for a rolling steel cam contact has been found ([#11](https://github.com/rjbarbour/aprilia-450/issues/11#issuecomment-8014333448)). D-41 later adopted a roller. No mount, output shaft or port face moves. Sums: [`tools/cylinder/lobe-centres.md`](../tools/cylinder/lobe-centres.md) and [`tools/valvetrain/results.md`](../tools/valvetrain/results.md); the comparison with the replaced lobe is in `model/checks/results-1798072148-e299/valve_springs_before.md`. Saved in model version `1798072148-e299`.

## D-22 Chain guides, decompressor, starter clutch, separate oils and frame clearance in the custom engine (2026-12-24)
Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issues #15 and #138. Nothing has been built. The figures and their sources are in [`model/README.md`](../model/README.md) and [`model/checks/results-1798075416-7866/`](../model/checks/results-1798075416-7866/).

- **Chain guides and tensioners.** Each cam chain has a fixed guide on its tight run and a pivoted blade with a screw-in tensioner on its slack run, on the original's pattern.
- **Decompressor.** A pin in each exhaust lobe is meant to hold the exhaust valves open by about 0.7 mm while the starter turns the engine. A weight on the camshaft is meant to withdraw it at about 1,540 crank rpm (calculated).
- **Starter clutch.** A sprag clutch bolted to the alternator rotor drives the crank. The left end of the crank is changed to carry it.
- **Two oils.** The clutch runs in engine oil and the gearbox has its own oil, with a lip seal on the input shaft and one on the selector shaft. The original's clutch shares the gearbox oil (documented, reference data section 2). The clutch release belongs in the clutch cover, so that no pushrod passes through the input shaft.
- **Oil cooler.** The owner requires oil cooling (2026-12-24). This version keeps space for a cooler ahead of the case. Drawing it is issue #156.
- **Clearance to the frame and tank.** The case's rear edge below the swingarm pivot is cut back, joint screw 9 moves to (207, -28), the recess round the lower rear mount is reshaped, and both valve covers are sloped.

**Interface.** No frame mount, output shaft or port face moves. The recess and the metal round the lower rear mount change shape: about 4 mm is left behind the bolt hole. The lowest fatigue factor there is 3.2, against a target of 1.5, under the chain and shaking loads ([issue #14](https://github.com/rjbarbour/aprilia-450/issues/14#issuecomment-8016376765); calculated on assumed material strengths). Landing loads and swingarm loads are not included.

Reversal: a check with landing and swingarm loads that finds the lower rear mount too weak; a real frame that differs from the scan by more than the 1.1 mm gap; a wet clutch that slips in the engine oil that is chosen; or a decompressor that comes back out above idle speed.

## D-23 Wider feet and a rib on the upper frame mount lugs of the custom engine (2026-12-24)
Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #14. Nothing has been built. The figures are in [`model/checks/results-1798080941-3543/`](../model/checks/results-1798080941-3543/) and are calculated on assumed material strengths.

- **Fault.** Each lug met the case along only part of its foot, and the stress was high at the sharp corners there.
- **Change.** Each lug's foot now passes into the case roof and is wider, to the front on the left half and to the rear on the right half. A rib joins the lug's inner side to the ridge between the barrels. The two corners at each foot have a 4 mm radius. This adds 88 g to the two case halves together.
- **Result.** At a fatigue factor of 1.5, each lug carries a reversing load of 1.0 kN fore and aft. Vertically, the left lug carries 2.8 kN and the right lug 1.5 kN. The rough estimate of the need is 0.65 to 1.3 kN for each lug fore and aft, from an assumed frame stiffness of 5 to 10 kN/mm. The lugs therefore meet the lower part of that range and not the upper part.

**Interface.** The mount does not move. The bolt holes, their diameters and the outer faces of the lugs are unchanged. The added metal is on the inner side, where the frame has no part.

Reversal: a measured or calculated frame stiffness that puts the load on a lug above 1.0 kN; a barrel or chain tunnel that needs the space of a rib; or a casting supplier who cannot make the ribs.

## D-24 Oil feeds to both cylinder heads, chest drains and a larger tank feed in the custom engine (2026-12-24)
Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #160. They answer the failure "camshafts and rockers run dry" from the review on issue #60. Nothing has been built. The figures and their basis are in [`model/README.md`](../model/README.md).

- **Internal feed.** Filtered oil reaches each head through drillings in the case, barrel and head. The original uses a pipe inside the flywheel cover (documented, Aprilia's 2003 technical course, page 35). An internal feed needs no pipe or joint that can be knocked. It adds a sealed joint at each end of each barrel.
- **Jet in the head.** A removable jet of 1.1 mm bore limits each feed, so that the main bearings keep their pressure at idle (calculated).
- **Drains.** Each cam box drains to its chain tunnel. The two side chests are joined by a drilling and emptied by a second pair of scavenge rotors, so that the crankcase breather valve of D-20 is not bypassed. This settles the first open point of D-20. The chests had no opening for gas until D-59 gave each of them a vent.
- **Tank feed.** A union of 12 mm bore and a 17 x 7 mm cored slot replace the 7 mm drilling.

**Interface.** No frame mount, output shaft or port face moves. The tank feed hose becomes 12 mm in bore.

Reversal: a bearing wall that fails its target with the new drillings; a gasket maker who cannot seal the oil hole; a flow test that shows too little oil at the camshafts or too little pressure left at the main bearings; or a scavenge pump that cannot empty the chests. The 3D Builds version to go back to is `1798080941-3543`; the change was saved in `1798081553-3c7a`.

## D-25 Aluminium spacer at the upper frame mount of the custom engine (2026-12-24)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #167. Nothing has been built. The figures are in [`model/checks/results-1798083675-4022/`](../model/checks/results-1798083675-4022/).

- **Fault.** The spacer between the two upper mount lugs was a steel tube of 18 mm outside diameter. Under an assumed bolt clamp load of 26.6 kN its ends would press on the cast lugs at 160 MPa (calculated).
- **Change.** The spacer is 7075-T6 aluminium and 22 mm outside. Its length and its 10.6 mm bore stay the same.
- **Result.** The same clamp load gives 91 MPa in the tube and on the lugs (calculated). The spacer weighs 112 g instead of 178 g, and it clears the nearest part, the rear barrel, by 18.0 mm (both measured on the model).

**Interface.** The mount does not move. The bolt, its holes and the outer faces of the lugs are unchanged. The clamp load still passes from lug to lug through the spacer, over a larger area.

Reversal: a clamp load above about 44 kN, which would bring the pressure on the lugs back near 150 MPa (calculated); corrosion between the aluminium and the steel bolt that a coating or grease does not prevent; or a barrel or throttle that needs the space.

## D-26 The goal is three complete engine models: unmodified, modified and custom (2026-12-24)
Set by the owner on 2026-12-24: "Let's set a goal to do those three models: unmodified, modified, and custom." It extends D-12, which covered the last two. The rest of this entry is Claude's arrangement of the work, not the owner's.

- **Unmodified:** Aprilia's RXV 450 engine as built, with the evidence status of each main dimension (issue #175).
- **Modified:** the unmodified model with only the parts of D-15 and D-18 changed, so that a correction to an original part reaches both (issue #177).
- **Custom:** the existing custom engine model, corrected until a repeat review finds no fault that blocks the design (issue #186).
- **Milestones.** Each model has its own milestone, and each ends with a review by someone who did not draw the model.

This does not choose an engine: that stays with the owner on issue #30. It does not extend the project to drawings or a prototype, which `INTENT.md`, section 7, leaves to the owner (issue #187). Reversal: the owner drops a model or chooses one engine to finish first.

## D-27 Corrected cylinder head: coolant path, valve seats, nut, plug and spring seats, cap screws and inlet flange in the custom engine (2026-12-24)
Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #162. They answer findings from the part review on issue #32. Nothing has been built. The figures and their basis are in [`model/README.md`](../model/README.md).

- **Coolant path.** Coolant now enters each head through five holes in the gasket on the cam chain side, crosses over the exhaust ports and leaves on the other side at the highest point. Before, most of it would have missed the exhaust ports. Two small drillings lead coolant between the exhaust valves.
- **Outlet.** The coolant outlet of each head moves 21 mm towards the valley between the cylinders.
- **Valve seats.** Pressed-in seat rings are drawn for all valves. A ring 3 mm wide at the throat is the widest that leaves 2 mm of the head between two rings.
- **Exhaust ports blended by hand (added for issue #309, 2026-12-25).** Each drawn exhaust branch ends in a thin lip of aluminium on top of its seat ring at the inside of the bend, and has ledges of up to 0.5 mm elsewhere ([measured in the model](../model/checks/results-1798177608-8e28/portedges.txt)). A hot edge can light the mixture early and can start a crack (assumed). The build steps have the lip rounded to 1 mm and the ledges blended after the seats are pressed in. The drawn head does not change, because most of the lip and the ledge at the ring lie where two separate parts meet, so only a cut through both leaves them level. The strength results for the head also stay valid for the drawn shape. The blending removes at most 0.5 mm from a wall that is 4.1 mm or more there, so at least 3.6 mm should be left (calculated).
- **Compression ratio.** The seat pockets and a relief above the top piston ring lower it from 11.78:1 to 11.32:1 (calculated). The ratio is kept for now. A higher piston crown could restore it.
- **Inlet flange.** Each inlet port face gains a flange with two M6 holes, 64 mm apart on a diagonal, as the original has (measured on the engine scan). It is meant to hold the throttle body, which nothing held before.

**Interface.** The inlet port face keeps its position, angle and 36 mm bore. Its outline changes from a 46 mm ring to a 52 mm ring with two lugs. No frame mount, output shaft or exhaust port face changes.

Reversal: a heat test or a better heat estimate that shows the metal between the exhaust valves too hot for A356; a gasket maker who cannot hold the holes; or a foundry that cannot cast the coolant space.

## D-28 Joints that hold the throttle bodies, exhaust pipes, stator and clutch basket in the custom engine (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #173. Nothing has been built. The scan figures come from [`tools/scan/port_faces.py`](../tools/scan/port_faces.py) and are listed in [section 6 of the reference data](reference/engine-reference-data.md#6-interface-measured-from-the-engine-scan-sxv-550).

- **Throttle body joint.** Each throttle body is held to its head by two M6 screws through a flat spacer, with an O-ring on each side. The spacer is 4 mm of cotton-phenolic laminate (assumed), which is meant to slow the heat passing from the head to the throttle body. The rubber ring drawn before had nothing to hold it, and neither did the throttle body. A rubber boot with two clips was not chosen, because it needs a spigot on each side and a longer inlet tract.
- **Exhaust outlet.** Each exhaust face gains the original's socket (about 38 mm across and 6.4 mm deep) and two threaded lugs 49.5 mm apart, all measured on the scan. The M6 thread is assumed from the size of the holes. The outlet was a bare hole before, so a pipe could not be fixed to it.
- **Alternator stator.** Three M5 screws hold the stator to three pads inside the alternator cover, and a ring on the cover centres it. The number and circle of the screws are assumed and follow the alternator chosen.
- **Clutch basket.** A bearing and a thrust washer carry the basket on the input shaft. The bearing is drawn as a plain sleeve that stands for a needle bearing.

**Interface.** The position, angle and bore of all four port faces stay the same. The outline of the exhaust faces changes from a plain ring to a socket with two lugs, whose faces stand 11 mm above the port face. The inlet outline is the one in D-27. No frame mount or output shaft changes.

Reversal: a throttle body chosen with a different flange, an original exhaust pipe that does not fit the socket when it is tried, or a heat calculation that shows the spacer is not needed.

## D-29 Press-fitted main shells, dowels, end location and shims in the custom engine (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issues #181 and #115. Nothing has been built. Sizes, fits and gear backlash are in [`model/README.md`](../model/README.md#shells-dowels-keys-and-end-location-issues-181-and-115).

- **Main shells.** They are pressed in with 0.070 mm of interference, and a pin is a second stop against turning. A tab on the shell alone was not chosen, because it holds nothing once the case is warm.
- **Crank end location.** Two washers in the original's sizes stand on each side of the right main bearing. The left bearing was not used, because its inner face is close to the most highly stressed corner of the bearing wall.
- **One key for the primary pinion and the timing gear.** The original has a 4 x 6.5 mm Woodruff key at its pinion (documented). That key is about 16 mm long (calculated) and does not fit within this pinion's 12 mm width.
- **Dowels.** Hollow dowels round existing screws and studs need no extra room in the castings.
- **Valve adjustment.** A shim sits on the end of each valve stem, under the tappet or the rocker, as in the original (documented).

**Interface.** No frame mount, output shaft or port face changes.

Reversal: a wall solve with the press fit that puts the bearing walls below their target; a shell maker who asks for another fit; or a camshaft sprocket screw that cannot hold its clamp load.

## D-30 Three changes to the modified engine's draft: no flywheel weight, a roller gearbox bearing and an oil cooler (2026-12-24)
Drafting choices made by Claude, not by the owner, for items 3 to 5 of issue #178. They change D-15, which the owner accepted as a starting point. The owner accepted all three on 2026-12-25. Nothing has been bought, built or measured. Figures marked calculated are in [`tools/modified/loads.md`](../tools/modified/loads.md) and rest on mostly assumed inputs.

**Revised on 2026-12-24** after the independent check on #179. The first version took the gear order, bearing positions, taper and flywheel from the custom engine. The figures below use the sizes in [`model/original`](../model/original/README.md). The bearing at the clutch end of the input shaft is new.

**Corrected on 2026-12-25 (#263).** This entry first asked for a roller bearing beside the sprocket as well, in place of a ball bearing. Aprilia already fitted a roller bearing there: the service manual's photographs show it, and only the parts catalogue calls it a ball bearing (documented, reference data section 11). That half of the change falls away. The half at the clutch end stands. The owner accepted the entry on 2026-12-25, before this correction.

**Figures recalculated on 2026-12-25 (#282).** The input shaft's bearing at the generator end now stands 56 mm from the centre plane in the model, not 47.9 mm (scaled from photographs, not measured). The figures below follow it. None of the three choices changes.

- **No flywheel weight for the first build**, in place of a weight of up to 250 g. The weight raises the torque between the flywheel and the crank by 16% to 18% (calculated). With it, friction in the taper holds 0.76 of the peak torque in the middle case. Without it the factor is 0.89, and in the original engine it is 0.66, all against a target of 1.5 (calculated; target assumed). The modified engine without the weight carries 6% to 34% less torque there than the original. With the weight it carries between 23% less and 11% more, so the weight uses up most of what the lower rev limit gains (calculated). Reversal: a measured taper and flywheel that show a factor of 1.5 with the weight.
- **One cylindrical roller bearing, SKF NUP 205 ECP, at the clutch end of the input shaft**, in place of the ball bearing of the same size, 25 x 52 x 15 mm (documented, reference data section 11), whenever the gearbox is next open.
  - *Strength.* In the hardest first-gear pull on 15/44 it carries 6.3 kN, or 9.4 kN with the shock factor. The static rating over that load is 0.83 for the ball bearing, against a target of 1, and 2.87 for the roller bearing, against 1.5 (calculated; ratings and targets documented). The original on 15/48 also misses the target, at 0.90 (calculated). The change of sprockets makes an existing shortfall about 9% worse and does not cause it.
  - *Life.* It lifts the four bearings as a set from about 780 to 1,380 hours at 48 N m, against a working figure of 500 (calculated, [`gearbox.md`](../tools/modified/gearbox.md), on an assumed ride). The change is not needed to reach 500 hours on that ride. It is needed if full throttle is used for 6% of the time instead of 3%.
  - *What holds the shaft endways.* The NUP type can hold a shaft both ways. The clutch hub nut appears to clamp this bearing's inner ring, so the bearing appears to hold the input shaft both ways (inferred). It has to be confirmed on the parts before the bearing is bought.
  - Reversal: measured positions that lower the loads, or a shaft or housing that the roller bearing does not fit.
- **The bearing beside the sprocket stays the kind Aprilia fitted**, a cylindrical roller bearing. It is of the NU or NJ type, because its inner ring comes away with the shaft (inferred from the photographs). In the hardest pull it carries 7.9 kN, and its static rating is 2.27 times the load with the shock factor, against 1.5 (calculated, with SKF's rating for a bearing of this size). Do not fit an ordinary 6205 ball bearing, which is the same size: it would bring the set down to about 350 hours at 48 N m (calculated). Do not fit the NUP type there either, because the ball bearing at the shaft's other end appears to hold it endways already (inferred). This takes the bearing at 68.6 mm from the centre plane (calculated, not measured; reference data, section 11). The first version of the correction took it at 52.5 mm, where the load would be 9.2 kN and the ratio 1.96 (calculated).
- **No torque limit, change of sprockets or planned renewal is added for the sake of the bearings.** None is needed for 500 hours on the assumed ride, and the last two change the result very little (calculated, [`gearbox.md`](../tools/modified/gearbox.md)).
- **An oil cooler of about 45 W/K at 70 mph, with a thermostat**, for the sport tuning as well as the adventure tuning. Without one the oil settles at about 162 °C at a steady 70 mph, with a range of 118 to 331 °C (calculated). The limit used is 130 °C, which is documented for a Rotax aircraft engine and assumed here, because no Aprilia figure was found. With the cooler it settles at about 102 °C, with a range of 90 to 125 °C (calculated). The 2.1 litres of D-15 stay for the sake of the oil change interval. The extra oil does little to cool the engine: the change from 1.25 litres lowers the settled temperature by about 5 °C (calculated). Reversal: an oil temperature of 120 °C or less (assumed target) after 20 minutes at 70 mph on an original engine without a cooler, corrected to air at 35 °C.

No mount, output shaft or port face moves.

## D-31 The RXV 450 models place the ports lower and the sprocket further in than the scanned SXV 550 (2026-12-24)
Drafting choices made by Claude, not by the owner, for issues #175 and #177. They change only the unmodified and modified RXV 450 models in [`model/original/`](../model/original/README.md). The custom engine's model and the table in reference data section 6 keep the scanned positions. Nothing has been measured on an RXV 450, and nothing has been built.

- **The heads and ports stand 7.4 mm closer to the crank along each cylinder than in the scan.** The scan is of an SXV 550. Its case deck is taken to be 142.4 mm above the crank (inferred from a lug on both scanned heads), against 135 mm on the 450 (scaled from photographs of an RXV 450 case). Three other sources agree that the 550 is taller: the parts catalogue lists different barrels and cam chains and a chain guide plate of 177 mm for the 450 against 186 mm for the 550 (documented), and the technical course's section drawing puts the camshaft 110.5 mm above a 135 mm deck, against 108.6 mm drawn here and 116 mm before (calculated). Reversal: a measurement from the case deck to the head cover joint on an RXV 450. The model has 78.6 mm.
- **The sprocket seat stands 90.9 mm from the centre plane, not 98.9 mm.** The parts catalogue gives a spacer of 25 x 32 x 14 mm for the RXV and 25 x 32 x 22 mm for the SXV (documented), so the seat moves 8 mm inwards (calculated, if the bearing and seal stand in the same place on both). The end of the shaft is moved by the same 8 mm, to 107.4 mm (assumed). Reversal: a measurement of either on an RXV 450.

The custom engine has to fit an RXV frame, so its output shaft and ports need the same check before they are fixed. This entry does not change them.

## D-32 Narrower coolant jacket and thicker bore wall in the custom engine's barrels (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #182. Nothing has been built. The figures are calculated by [`barreljacket.py`](../model/checks/barreljacket.py) and set out in [`model/README.md`](../model/README.md#barrel-jacket-issue-182).

- **A 3.5 mm jacket in place of 5.5 mm.** The coolant moves faster in the narrower gap, so the bore wall runs closer to the coolant's temperature.
- **A 6.5 mm bore wall in place of 4.5 mm.** The 2 mm taken from the jacket goes to the wall, so the barrel's outside stays the same. The top of the wall still stands free, as in many open-deck barrels (recalled), and is calculated to move and strain less.
- **No ties between the bore wall and the outer wall.** Eight ties would lower the movement, but not the stress in the bore wall. The bore wall runs hotter than the outer wall, and with ties that alone would put about 94 MPa into the ties and 123 MPa into the outer wall at a difference of 50 K (assumed).

**Interface.** No frame mount, output shaft or port face changes.

Reversal: a foundry that cannot cast a 3.5 mm gap; or a measured or solved stress that shows the free top edge moving enough to hurt the gasket.

## D-33 Output shaft bearings, collar and sprocket place in the custom engine (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #116. Nothing has been built.

- **Bearing beside the sprocket.** A cylindrical roller bearing, SKF NUP 205 ECP, takes the place of the ball bearing of the same size (25 x 52 x 15). Its static rating is 27 kN (documented, [RS 2101450](https://uk.rs-online.com/web/p/roller-bearings/2101450)) against 11.3 kN in the hardest first-gear pull (calculated, `tools/duty`; 8.7 kN since decision D-61 changed the order of the gears). The ball bearing's is 7.8 kN. The type with ribs on both sides (NUP) was chosen because this bearing also holds the shaft endways.
- **Right output bearing.** It returns to the original's size, 17 x 47 x 14 (documented). The shaft's shoulder stands 0.5 mm from it (assumed), so that the shaft can grow with heat.
- **Collar, seal and sprocket.** The sprocket seats against a collar 32 mm across whose outer face stands 98.9 mm from the centre plane (measured on the engine scan). The oil seal is the original's 32 x 40 x 5 (documented) and runs on the collar. That the collar is a separate sleeve is assumed.

**Interface.** The output shaft does not move. The sprocket's middle moves from a placeholder at 97 mm to 102.4 mm, where the original shaft would carry it (calculated from the scan).

Reversal: a measurement of the original shaft that shows a different collar or shoulder, or a roller bearing that the original shaft's journal does not fit.

## D-34 Screws and seals of the side covers, valve covers, starter and water pump in the custom engine (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #173. Nothing has been built. Sizes are assumed unless marked.

- **Side covers.** Eleven M6 screws hold the alternator cover and twelve hold the clutch cover. The gaps between neighbouring screws are 40 to 85 mm (calculated). Two hollow dowels centre each cover. The spacing has not been checked against the clamp load that the joint needs.
- **Valve covers.** Six M6 screws hold each cover. Four pass through lugs outside the cover, and one passes through a column at the front. The one at the rear has a low head, because the roof there is only 6 mm above the joint.
- **Sealing.** The covers are sealed by a film of liquid sealant, which is not drawn. A gasket or a rubber cord was not chosen, because a gasket changes the height of the side covers and a cord needs a wider joint face. The cost is that the joint faces must be cleaned and sealed again each time a cover comes off, and the valve covers come off for each valve check.
- **Starter.** Two M6 screws and a flange face hold it to the left case half. Its nose centres it in the case, and an O-ring seals the nose. The starter is a stand-in until a motor is chosen, and the screws will follow that motor.
- **Water pump.** Three M5 screws hold it to the alternator cover. The shaft now reaches 13 mm into the pump body, in a plain bore. The impeller, bearing and seal are issue #13.

**Interface.** No frame mount, output shaft or port face changes. The room between the frame and the new lugs on the valve covers has not been measured.

Reversal: a clamp load calculation that asks for more screws; a frame measurement that leaves no room for a lug; a starter or water pump with other fixings; or a choice of a reusable valve cover gasket, for shorter valve checks.

## D-35 Balance plugs, rod bushes, inertia and rotor joint of the custom crank (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #12. They complete D-16. Nothing has been built, and every strength is assumed or recalled.

- **Balance.** Two tungsten alloy plugs in each web, 18.2 mm across and as long as the web is thick, add 246 g. The counterweight reaches 99% of its best value (it was 72%), and the shaking force at 9,000 rpm falls from 8.5 to 3.9 kN ([`tools/cranktrain`](../tools/cranktrain/results.md)). A larger counterweight was not chosen, because the crank chamber has no room for it. The lowest fatigue factor of the crank is 1.57 on the average full-throttle cycle and 1.30 on the strongest cycles, against a target of 1.5 on the average cycle (assumed; [record](../model/checks/results-1798089238-b311/crank_fatigue.txt)).
- **Inertia.** The crank with its rotor and gears should have no less than the 0.0050 kg m² it had before the plugs. The plugs add 298 kg mm² (0.0003 kg m²). A rotor lighter by the same amount keeps the total. More inertia is left until riding, or a chosen clutch, shows that it is needed, because section 4 of the [design basis](design-basis.md) asks for up to half as much again and every added gram works against the mass target.
- **Rotor joint.** (Replaced by D-52.) Choose an alternator rotor with about 300 kg mm² less inertia than the drawn stand-in, and tighten its nut to 120 N m if the maker allows. On the strongest cycles, with the torque held to 42 N m and 1% damping, the joint then has to pass 266 N m, and the taper passes 264 to 387 N m by friction. With the drawn rotor and the original's 98 N m the figures are 300 against 216 to 316 N m ([`twist.md`](../tools/cranktrain/twist.md)). The lowest friction still falls short by 1%, so the joint also needs retaining compound or a friction figure measured on the real parts.
- **Rods.** A copper alloy bush 1 mm thick is pressed into each small end, because titanium wears badly against a steel pin. The big ends guide the rods sideways, with 0.5 mm of movement. The small ends stand 1.0 mm clear of the piston on each side. The rods' side faces are to be coated with sprayed molybdenum or chromium nitride.
- **Rod bolts.** 32.3 kN of preload, which is 75% of the yield strength of a 12.9 class bolt (recalled), set by the bolt's stretch of 0.075 mm. (D-60 changes the bolt, its preload and its stretch.)

**Interface.** No frame mount, output shaft or port face changes.

Reversal: a supplier's price or fatigue figure that rules out the plugs or the nitrided steel; a plug that cannot be held against moving endways; or an alternator whose rotor or nut cannot meet the figures above. The 3D Builds version to go back to is `1798088480-efc2`; the change was saved in `1798089238-b311`.

## D-36 Water pump with its own bearings and seals, and a filter bypass, in the custom engine (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #13. Nothing has been built.

- **Water pump.** The body carries its own shaft in two 61900 ball bearings (10 x 22 x 6), with a 28 mm impeller, one seal for the coolant, one for the oil and an open drain between them. The original has a documented fault at this seal (bulletin 2006-Q04). A leak from either seal is meant to show below the pump before one fluid reaches the other. Five M5 screws hold the pump to the alternator cover.
- **Filter bypass.** A valve in the outer end of the filter element opens at 100 kPa (proposed), so that a blocked element should not stop the oil to the bearings. Its 6 mm port is larger than the 5.1 mm that the flow needs (calculated, [`tools/budgets`](../tools/budgets/results.md)).
- **Not drawn at the time.** The relief valve should spill into the pump's inlet and not into the clutch chest, and the oil pump's body has to grow. Both are drawn since D-64. The reasons and figures are in `tools/budgets/results.md`.

**Interface.** No frame mount, output shaft or port face changes.

Reversal: a bought pump cartridge or pump that fits the same drive, a real radiator and hose circuit that needs more pressure than this impeller gives, or a filter element with its own bypass.

## D-37 An oil-to-air cooler below the front exhaust pipe in the custom engine (2026-12-24)

The owner requires oil cooling on this engine (2026-12-24). The type, size and place are drafting choices made by Claude under section 6 of `INTENT.md`, for issue #156. Nothing has been built. Figures and what is not settled are in [`model/README.md`](../model/README.md#oil-cooler-issue-156).

- **Air, not coolant.** A coolant exchanger would add about 3.3 kW to the radiators at a steady 70 mph and take them past their 12 kW design point (calculated on [issue #13](https://github.com/rjbarbour/aprilia-450/issues/13#issuecomment-8016115575)). It would also need 110 to 165 W/K, against about 41 W/K for an air cooler. The cost is that the core stands in the open, behind the front wheel.
- **Sixteen rows, lying across the engine ahead of the case.** It lies within the width of the radiators. The same core upright on the right stood further out than the radiators, where a fall would reach it first. A 19-row core was not chosen, because it needs more room and 16 rows are calculated to be enough if air reaches the core at 5 m/s. That speed is assumed.
- **Hung on the engine, on rubber.** The frame has no tube near this place. The rubber mounts are meant to keep the engine's shaking from cracking the core.
- **A thermostat valve in the case, not a block in the hoses.** The blocks that were found are too large for the space. One valve in the case also saves four hose joints. The cost is that no bought valve of this size has been found.
- **Return ahead of the filter.** The filter element is meant to catch anything the cooler sheds.

**Interface.** No frame mount, output shaft or port face changes. The tank's oil hoses would have to run about 10 mm further out than they are sketched in the bike mock-up.

Reversal: a measured air speed behind the front wheel well under 5 m/s; an oil temperature on a running engine that shows the cooler is too small or not needed; no thermostat valve that fits, which would send the design back to a block in the hoses; or a frame scan that offers a safer place.

## D-40 A cable-worked release in the clutch cover, and draft clutch springs, in the custom engine (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #183. Nothing has been built. The clutch itself is still to be bought, and the one drawn stands in for it. Figures are in [`model/README.md`](../model/README.md#clutch-release-and-springs-issue-183).

- **The pressure plate stands on the inner side of the plates.** Its six posts pass out through the hub, and the springs pull it against the plates. Pushing the posts inward releases the clutch, so the push can come from the cover. This completes the choice in D-22 of no pushrod through the input shaft.
- **A turning shaft, worked by a cable.** A shaft across the cover turns and pushes the release piece in. As first drawn, a flat on the shaft pushed the piece's rounded edge. The flat leaned by up to 38.5 degrees, which pushed the piece sideways with 1.8 kN (calculated). Since issue #227 the shaft has a round nose and the piece has a flat end, square to the clutch's axis, so that only friction is meant to push sideways: up to about 230 N at an assumed coefficient of 0.10 (calculated). The original also has a release shaft, and the bearings and the seal here are its sizes (documented, reference data section 11). A hydraulic cylinder on the clutch's axis would take up plate wear by itself, but needs a new master cylinder on the handlebar and more parts.
- **Springs for a low-friction oil.** The six springs are sized so that new plates hold 180 N m, the figure in section 10 of the design basis, even in an engine oil of low friction. Worn plates are calculated to hold 174 N m in that oil. The cost was a heavy lever, about 86 N with the first release and 57 N with the one drawn for issue #227 (calculated, with an assumed lever ratio and cable).

**Interface.** No frame mount, output shaft or port face changes. The cover stands out 159.5 mm from the engine's centre plane at the release shaft, where it was 150.

Reversal: a bought clutch that is released another way or brings its own release; an engine oil fixed at a high-friction grade, which would allow springs about a quarter weaker; a lever that proves too heavy; or a Rekluse automatic clutch, whose maker would have to confirm that it accepts this release.

## D-41 A roller on the exhaust rocker of the custom engine (2026-12-24)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #11. It replaces the solid pad that slid on the exhaust lobe. Nothing has been built or tested. Figures are calculated in [`tools/valvetrain/results.md`](../tools/valvetrain/results.md) unless marked.

- **Fault.** The exhaust lobe is 6 mm wide, because its nose passes between the two inlet buckets. It works both exhaust valves. The pad pressed on it at 1,096 MPa, before cylinder pressure was counted. A teaching source gives 600 to 750 MPa as the limit for a sliding follower (documented).
- **Change.** (D-49 replaces the roller's width and the rocker arm's shape.) A roller of 14 mm diameter and 7 mm width turns on a 6 mm pin in a fork at the end of the rocker. The lobe is redrawn for the roller and gives the valves the same lift. Its base circle is 12.4 mm in radius (was 14.0), so that the roller clears the sloped valve cover. The exhaust springs change to 3.2 mm wire, 17.0 mm mean diameter and 4 working coils, because the rocker is heavier: 189 g with its roller and pin, against 145 g.
- **Rocker arm.** The arm that reaches the lobe was 5 mm deep, and its fatigue factor was about 0.5 against a target of 1.5 ([finding 7 on issue #32](https://github.com/rjbarbour/aprilia-450/issues/32#issuecomment-8018110036)). Version `1798089238-b311` made it 10 mm deep, still with the sliding pad. It is now about 12 mm deep and joins both side arms across its whole width. The factor is 1.57, for a force of 1,400 N at the roller on every cam turn. One sharp inside corner beside the pivot is left, where the real stress may be higher than the test shows (calculated in the build tool's stress test; the yield strength of 650 MPa and the fatigue allowance of 0.33 are assumed).
- **Limit.** RBC Bearings gives 2,055 MPa as the greatest contact stress for unlimited life of a cam follower's track at a hardness of HRC 58 ([technical data](https://www.rbcbearings.com/literature/pdfs/rbc-cf.pdf), documented). Ford reported 1,627 MPa at the nose of a production roller camshaft ([Virginia Tech thesis](https://vtechworks.lib.vt.edu/server/api/core/bitstreams/c14619ba-91b5-4cc9-9d6f-6a438cadadad/content), documented).
- **Result.** The greatest stress is about 1,360 MPa, with the highest calculated cylinder pressure at exhaust opening. The limit is 1.5 times that.
- **Hardness.** The lobes and the roller must be at least HRC 58. Chilled cast iron is dropped as an alternative material for the camshaft, because no limit was found for it under a roller.

| Alternative | Why it was not chosen |
|---|---|
| A 10 mm wide lobe with a sliding pad | It would still reach about 850 MPa from the springs alone. It does not fit between the inlet buckets |
| A roller of 12 mm diameter | It keeps the old lobe, but the smaller bearing would last about half as long (estimated from recalled catalogue ratings) |
| A 14 mm roller on the old 14 mm base circle | It overlapped the valve cover by about 0.2 mm at full lift (measured on a copy of the model) |

**Not settled.** No supplier's roller is chosen. It needs a dynamic rating of at least 2,800 N, because RBC keeps the load within half the rating. With 2,510 N, the rating of a slightly larger catalogue roller, the bearing is calculated to last about 590 hours over the reference ride and about 90 hours at 9,000 rpm and full throttle. The roller slips when the valve clearance unloads it, and that wear is not calculated. Oil reaches the roller only as spray from the holes over the lobes. The staked ends that are meant to hold the pin are not drawn.

**Clearances.** Through two crank turns, with the decompressor pin in and out, the rocker keeps at least 0.8 mm from the inlet lobes, 1.3 mm from the spring retainers and 1.5 mm from the head, the cam caps and their screws. The roller keeps 1.5 mm from the valve cover. No parts overlap. These are measured on a copy of the model, every 20 degrees of crank with the pin in and every 40 with it out, and the rocker's own bending is not included.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: no roller of this size with a high enough rating; a cam grinder who cannot reach HRC 58 on the lobe; or a head test that shows wear or slip marks on the lobe.

## D-42 Wider feet on the upper mount lugs and a reshaped coolant space in the head of the custom engine (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issues #14 and #170. Nothing has been built or tested. The figures are calculated on assumed material strengths and are in [`model/checks/results-1798103462-e7ac/`](../model/checks/results-1798103462-e7ac/).

- **Lugs, fault.** An upper lug should see 2.4 to 2.5 kN up and down on a stiff frame. At a fatigue factor of 1.5, the right lug carried 1.6 kN on the same meshes.
- **Lugs, change.** The left lug gains a wedge under its rear corner and a 6 mm radius there. The wedge stops 4.5 mm short of the rear cam chain. The right lug's foot reaches 10 mm further back, its rib is about half as long again, and a wedge fills its front corner. The two halves gain 25 g together.
- **Lugs, result.** Up and down, the left lug carries 2.7 to 3.1 kN and the right lug 1.8 to 2.4 kN. The left lug meets the need on a stiff frame, and the right lug is not shown to. The nearest barrel is 2.8 mm from the left lug and 1.4 mm from the right.
- **Head, fault.** The coolant space over the exhaust ports had a square upper edge, and the edge of the chamber roof was sharp. The lowest fatigue factors there were 0.98 and 1.08.
- **Head, change.** The narrow place on the centre line moves out by 3.5 mm and has 8 mm corners. The top 2.5 mm of the space slopes in. The edge of the chamber roof has a 5 mm radius, which changes the chamber by less than 0.02 cm³ (measured on the model).
- **Head, result.** The factors there are 1.24 and 1.31, and the lowest in the head is 1.23. All are still below the target of 1.5. About 15% less coolant should pass through the drilling between the exhaust valves (estimate; the flow was not simulated again).

**Interface.** The mounts do not move. The bolt holes, their diameters and the outer faces of the lugs are unchanged. No port face changes.

Reversal: a frame measurement that needs a stronger right lug, which would need a different mount and the owner's decision; a barrel that needs the 1.4 mm gap; or a flow test that shows too little coolant between the exhaust valves.

## D-43 Working mass target of 39 kg for the custom engine (2026-12-24)

Chosen by Claude as a working figure, for issue #185. **The owner has not confirmed it.** `INTENT.md` lets the custom engine be heavier than the original, "but not by much", and gives no figure. It also asks for a recorded decision when mass grows beyond the original, and this entry records that growth.

- **Target.** The custom engine should weigh no more than 39 kg, complete and dry with its oil cooler. The figure leaves out oil, coolant, the oil tank and the radiators.
- **Where it stands.** The forecast is 41.1 kg, of which 1.7 kg is the oil cooler and its parts. On the same list of parts, without the cooler, the custom engine is 39.4 kg (38.9 to 40.1) and the original about 32.9 kg (32.4 to 33.5). All are calculated in [`tools/budgets/results.md`](../tools/budgets/results.md) with assumed allowances. The 32.4 kg is Aprilia's claim (documented), and what it includes is not known.
- **Why not 37 kg.** Claude first proposed 37 kg on issue #185, when the forecast was 38.6 kg. Parts that had only been estimated were then drawn, and the crank's balance plugs were added, so the forecast rose by 2.5 kg. Every saving in the list except magnesium case halves now reaches about 38.6 kg.
- **How to meet it.** The six proposed changes would bring the forecast to about 39.4 kg (38.9 to 39.8), and some of the reserve would have to make up the rest. The proposed changes are thick metal in the case halves (#207), solid metal in the heads (#208), the starter (#209), the oil hose unions (#210), the camshaft bore (#211) and the lighter alternator rotor that D-35 asks for. None has been drawn. Titanium studs and screws and a thinner clutch cover are the reserve.
- **Strength comes first.** The target does not justify thinner metal in the main bearing walls. Their lowest fatigue factor is 1.35 at 42 N m with the case 100 K warmer, against a target of 1.5 (calculated, [record](../model/checks/results-1798103462-e7ac/wall_crank_upper_torque.txt)). No strength target is lowered to save mass. The stress work on issue #14 has to check every thinner case section before it is adopted.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: the owner sets another figure; a weighed original engine that differs much from 32.9 kg; loads that need the metal; or half as much crank inertia again, which would add about 1.1 kg (calculated).

## D-44 Main bearing walls 8 mm thick in the custom engine (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #14. Nothing has been built or tested. They change the walls of D-14 and D-17. The figures are calculated on an assumed fatigue strength of 52.5 MPa, with the main shells pressed in, and are in [`walls.txt`](../model/checks/results-1798116223-cf5a/walls.txt).

- **Fault.** The lowest fatigue factor was 1.22 in the left wall and 1.29 in the right, at 7,000 rpm on the upper torque estimate with the case 100 K warmer than at assembly. The target is 1.5 (assumed).
- **Thickness.** The second wall is 8 mm thick instead of 6 mm. The added metal is on the side away from the crank, so the gap to the crank webs is unchanged. The rim round the notch is 5 mm wide instead of 3 mm and 4 mm deep instead of 6 mm.
- **Solid metal.** Behind the most highly stressed places, the metal is left solid from the second wall to the outer wall. In the left half this takes the place of the short tube beside the oil drilling for the rear cylinder head.
- **Corners.** The upper rib in the gap in front of the wall now runs out to the edge of the gap. The notch is 60 mm wide and 62 mm deep instead of 63 by 60 mm. One drain opening in the left wall moves by 5 mm.
- **Result on the same mesh as before.** The lowest factors are 1.58 left and 1.56 right on the upper estimate, and 1.75 and 1.69 on the 42 N m curve.
- **Result on a finer mesh.** Three square corners are below the target: (45, 7, 40) in the left wall, with 1.24 cold and 1.48 warm, and (-35, -8, 60) and (-37, 13, 59) in the right wall, with 1.31 and 1.46 warm. All are on the upper estimate. Every other place is at 1.54 or more.
- **Shortfall accepted for now.** The model draws those three corners with no casting radius, and the calculated factor there falls as the mesh gets finer. A casting should have a radius of at least 2.5 mm there (assumed). Two fillets tried at the left corner did not raise its factor, so its shape has to be settled with the foundry's radii and solved again.
- **Mass.** The two halves gain 87 g (measured in the model).

The tilt of the main bearings was not calculated again.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a foundry's fatigue strength well above 52.5 MPa, which would let the walls go back to 6 mm; a wall that the foundry cannot feed or core; or a measured cylinder pressure that differs much from the two curves. The 3D Builds version to go back to is `1798103462-e7ac`.

## D-45 Proposed: keep the alternator rotor's inertia and strengthen its joint in the custom engine (2026-12-24)

**Status: replaced by D-52, which keeps the inertia and the compound but not the bought rotor or the 120 N m.** It was proposed by Claude for issue #243. It would replace the "Rotor joint" item of D-35, which was also Claude's drafting choice and not the owner's. Nothing has been drawn, built or tested.

- **Rotor.** Look for a rotor of 1,700 to 2,000 kg mm² with a stator of the 300 W class. Both targets are assumed. The range runs from about the figure in D-35 to the drawn rotor's figure, and the stator figure allows some reserve over the engine's electrical loads of about 259 W at 9,000 rpm (calculated from assumed loads, [`tools/budgets`](../tools/budgets/results.md)). The drawn stand-in has 1,991 kg mm² (measured in the model). D-35 asked for about 1,690, and no bought rotor with that figure was found.
- **Joint.** Tighten the nut to 120 N m, if the maker allows it, and bond the taper with a retaining compound. The joint has to pass up to 300 N m on the strongest cycles with 1% damping (calculated, [`twist.md`](../tools/cranktrain/twist.md)). Friction carries at least 264 N m, on an assumed range of friction, and the compound about 108 N m more (calculated from the [Loctite 648 data sheet](https://static.rapidonline.com/pdf/565367_v1.pdf), with one third of its hot strength counted, which is assumed). The two together are about 1.2 times the torque.
- **Test before running.** Twist a sample joint to 450 N m at working temperature. That is 1.5 times the calculated torque.

| Alternative | Why it is not proposed |
|---|---|
| A motocross rotor of about 780 kg mm² (reported for a [Yamaha YZ450F option](https://pulpmx.com/2025/11/17/optional-yamaha-yz450f-flywheel-weights-tested/), unit inferred) | The joint would then pass only 114 N m, but the speed swing at idle would rise from 17 to 22% (calculated). A motocross alternator gives far less than the 259 W of loads: 50 W on the KTM SX-F, or 80 W uprated ([documented](https://www.bajadesigns.com/products/80w-high-output-stator-2015-2026-ktm-250-350-450-sx-f-xc-f-husqvarna-250-350-450-fc-gasgas-250-ex/)) |
| The same rotor, with the lost inertia put back on the crank | The alternator output is the same. D-35 found no room in the crank chamber, and the clutch leaves a radius of only about 27 mm beside the primary pinion (calculated from the model) |

The full comparison is on [issue #243](https://github.com/rjbarbour/aprilia-450/issues/243).

**Cost.** The 0.11 kg that D-43 expects from a lighter rotor would be lost if the chosen rotor is as heavy as the drawn one.

**Interface.** No frame mount, output shaft or port face changes.

Reversal: a sample joint that slips below 450 N m; a maker who does not allow 120 N m; or a rotor with enough electrical output and less inertia, once there is somewhere to put the difference.

## D-46 Closed cam boxes, a sealed spark plug tube and thicker port walls in the custom engine (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issues #238, #239, #240, #242 and #244. The repeat review of the custom engine (issue #186) found the faults. Nothing has been built or tested. Sizes and records are in [`model/README.md`](../model/README.md#cam-boxes-spark-plug-tube-and-port-walls-issues-238-239-and-240).

- **Cam boxes.** Three openings let oil out of each cam box. The cut for the camshaft stops inside the chain tunnel, a screw plug closes the hole in the exhaust-side wall, and the valve cover's rear boss is solid up to the roof. The hole in the wall stays because one of the coolant drillings between the exhaust valves can only be made through it.
- **Spark plug tube.** A separate steel tube is pressed into the head and sealed in the valve cover with an O-ring. A steel tube needs only 1 mm of wall, and the rocker leaves no room for the thicker wall of a casting.
- **Spark plug.** The plug changes from the NGK CR8EB to the NGK MAR8B-JDS, because its 14 mm hexagon lets a thinner socket fit inside the tube. The new plug has the same thread, reach and heat range number (documented, except the heat range number, which is recalled). Whether that heat range suits this engine has not been checked.
- **Exhaust rocker.** It is cut away for the tube and its pins are shorter. **It does not meet the fatigue target of 1.5.** The recorded test gives 1.59, but it holds the pin bore still. With the loose pin that is drawn, the factor is calculated at 0.67 to 0.69, and it was 0.74 before the cut. The 1.57 in D-41 has the same fault. D-49 corrects it.
- **Port walls.** The least metal between a port and the coolant rises from 1.16 to 4.09 mm, and between the inlet port and the cam box from 1.31 to 3.37 mm (measured on the model). The smallest flow area does not fall: 940 mm² inlet and 689 mm² exhaust.
- **Head, result.** The lowest fatigue factor is 1.24 at full throttle and 1.36 at 100 °C (calculated). Both are slightly higher than before and still below the target of 1.5. The metal between the exhaust valves is 5 K hotter at full throttle, at 263 °C. A simpler conduction sum makes it 6 to 22 K hotter, depending on the running condition, because the coolant space is smaller. Issue #249 holds this work.
- **Small corrections.** Each piston has drain holes behind its oil ring. Dowels fix the cam caps. The clutch release's bush has 2.5 mm of metal round it. The water pump's drain lies midway between the two seals, one cover screw is shorter, and the balance plugs have a calculated press fit.

**Interface.** No frame mount, output shaft or port face moves. The clutch cover stands out 2 mm further, and the bike mock-up still shows 9.8 mm to the frame.

Reversal: a plug maker's drawing whose upper part does not fit the tube; a heat range test that asks for a plug with a larger hexagon; or a foundry that cannot cast the higher port floor. The 3D Builds version to go back to is `1798116223-cf5a`.

## D-47 Casting radii, a third ring dowel and a thicker wall in the custom engine's case halves (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #14. Nothing has been built or tested. They finish the corners that D-44 left open. The figures are calculated on an assumed fatigue strength of 52.5 MPa and are in [`case_strength.txt`](../model/checks/results-1798137135-009c/case_strength.txt).

- **Left bearing wall.** A pocket 8 mm wide behind the wall is now solid metal, and the corners beside it have radii of 2.5 and 2 mm. A radius of 2.5 mm alone gave only 1.39 at the corner that D-44 found at 1.24.
- **Right bearing wall.** The corner under the rib has a radius of 2 mm, and the corner of the gap beside the cylinder bore has a radius of 2.5 mm.
- **Bearing walls, result.** On the finer mesh, the lowest factor at any speed from 2,000 rpm is 1.54 on the left and 1.58 on the right with the upper torque estimate. It was 1.24 and 1.31. On the 42 N m curve it is 1.70 and 1.72. The target is 1.5 (assumed).
- **Lower rear mounts.** The rib beside each mount no longer ends in a square corner. It slopes into the lug, and the cut beside it ends on a radius of 8 mm.
- **Landing, result.** On a mesh of 0.6 mm, the corner beside the left mount reaches the 1.5 target at a repeated rear wheel force of 5.7 kN and yields at 15.5 kN. It was 3.7 and 9.8 kN. The corner beside the right mount reaches them at 7.1 and 18.0 kN. The lowest place at any mount is now the left upper lug on a soft frame of 50 kN/mm, at 5.2 kN repeated ([record](../model/checks/results-1798138598-88ef/mounts_landing.txt), from a whole-case solve of the new shape).
- **Case joint.** A ring dowel, 11 mm outside and 12 mm long, stands round joint screw 16, between the two cylinders. The friction there is only 0.66 of the sliding force that the screw's share of the joint has to carry (calculated, with an assumed clamp and friction of 0.12). The dowel is meant to carry the sliding force of 1.9 kN instead, which presses on each half with about 29 MPa (calculated on the 6 mm of dowel in each half). The screw is 5 mm longer, and its boss in each half is 1 mm larger in radius.
- **Wall between the crank chamber and the gearbox.** The strip beside the joint face now runs 17.5 mm into each half instead of 8 and 6 mm. The wall behind the groove for the rod's bolts was 2.0 mm thick, and it is now about 3.5 mm.
- **Mass.** The two halves gain 19 g (measured in the model).

**Thin places left as drawn.** The 2 mm rings round the side covers' dowels are machined into bosses of 13 mm. The smallest figures in the wall record are edges where two cuts meet, and not walls. The barrel mouths stay at about 2.5 mm.

**Interface.** No frame mount, output shaft or port face moves. The lower rear mount keeps its hole, its width and its faces.

Reversal: a foundry that asks for other radii; or a foundry's fatigue strength below 52.5 MPa. The 3D Builds version to go back to is `1798129348-24b3`.

## D-48 A stronger alloy and a pocket in the coolant space for the custom engine's cylinder heads (2026-12-24)

A drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #249. Nothing has been built or tested, and no foundry has been asked. The figures are calculated and are in [`head_strength.txt`](../model/checks/results-1798137135-009c/head_strength.txt).

- **Alloy.** The heads are to be cast in AlSi7Cu0.5Mg0.3 with the T7 heat treatment instead of A356-T6. It is A356 with about 0.5% of copper, and car makers use it for sand-cast cylinder heads (documented, [Koutiri and others](https://hal.science/hal-00809340)).
- **Strength.** Specimens cut from sand-cast heads of this alloy had a strength of 318 to 330 MPa, a yield strength of 250 to 260 MPa and a fatigue limit of 83 MPa in bending, with a standard deviation of 18 MPa (documented, same paper). The hot strengths keep the ratios measured on A356 with 0.5% copper (documented, [Natesan](https://research.chalmers.se/publication/507834)).
- **Correction.** The factors of 1.56, 1.63, 1.33 and 1.39 below were not the lowest. The review on issue #249 found sharp edges that this mesh had missed, with factors below 1.0. D-51 replaces the shape and the factors. The alloy, the choice of test strengths and the warm-ups stand.
- **Shape.** One coolant drilling came through the roof of the coolant space exactly at its edge. On a fine mesh the factor there is 1.29, even with the new alloy. A round pocket, 13 mm across, now moves the edge away from the drilling. The head weighs 2.26 kg, as before.
- **Fatigue, result.** On a mesh of 0.8 mm at the weakest places, the lowest factor is 1.56 at full throttle and 1.63 with all metal at 100 °C, against a target of 1.5 (assumed). For A356-T6 a coarser mesh gave 1.24 and 1.36.
- **Fatigue, lower estimate.** The same paper's plain tension tests gave lower strengths. With those the factors are 1.33 and 1.39, which miss the target.
- **Why the bending tests fit better.** At the weakest places only a thin layer of metal carries the highest stress: at the edge of the coolant space the stress falls from 106 to about 46 MPa within 3 mm. A bending specimen also carries its highest stress only near its surface, and a tension specimen carries it all through. Fatigue cracks in this alloy start at pores, so the amount of highly stressed metal matters, and the head has less of it than the bending specimens did. Four of the five bending tests also had a steady pull, of 77 to 284 MPa, as the head has. Two things weaken the comparison: the specimens had no sharp inner edge, and the head's edge is a cast surface. Sample castings should settle it.
- **Clamp.** The share of the studs' clamp that rests on the gasket's bead is assumed to be 60%. If the bead took all of it, the lowest factor would be 1.20.
- **Warm-ups.** The metal between the exhaust valves reaches 263 °C at 9,000 rpm and full throttle. The heat stress there is 1.9 times its yield strength, so it yields each time the head warms fully. Half the strain range is about 0.23%. A test on A356 cast without large pores was hotter and more strained, and lasted 2,200 cycles from 50 to 275 °C (documented, [Azadi and Shirazabad](https://doi.org/10.1016/j.matdes.2012.08.066)). The target is 1,000 full warm-ups, which is one an hour for 1,000 hours (assumed). The margin is 2.2.
- **Pores.** A356 from a head with 9.5% pores by area, some 0.5 mm across, lasted only 350 to 600 cycles between 120 and 280 °C (documented, [Angeloni](https://theses.hal.science/tel-00661622)). The drawing must therefore limit the pores between the exhaust valves. The proposed limits are 0.25 mm for the largest pore, which is about the largest that Koutiri measured, and 1% by area (assumed).

| Alternative | Why it was not chosen |
|---|---|
| Keep A356-T6 | The factor of 1.24 rests on an assumed fatigue strength, and no measured figure from a sand-cast head was found that raises it to 1.5 |
| Press the castings hot to close the pores (hot isostatic pressing) | It should help the warm-ups, but it adds a supplier and a cost. It stays as the next step if a foundry cannot meet the pore limit |
| Change only the shape of the head | The wall between the exhaust ports has no room for a larger coolant passage (D-27), so shape alone does not reach the target. The one local change that helps is made |

**Not covered.** The pocket's effect on the coolant flow was not simulated. The edges of the coolant space were still drawn without a casting radius (D-51 adds the ones that matter to the strength). No test of repeated warm-ups was found for this alloy itself. The heat input and the coolant film are not calibrated against an engine.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a foundry that cannot cast this alloy or meet the pore limit; sample bars whose fatigue limit is below about 73 MPa in bending (the value at which the lowest factor falls to 1.5, calculated); or a measured head temperature well above 263 °C.

## D-49 A stronger exhaust rocker and a wider roller in the custom engine (2026-12-24)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issues #248 and #233. It replaces the rocker arm and the roller's width in D-41, and the rocker in D-46. Nothing has been built or tested. Figures are calculated unless marked.

- **Fault in the rocker.** The rocker turns loosely on its pin. The ring of metal round the pin was 3.5 mm thick, so the bore bent into an oval. The earlier stress test held the bore still and did not show this. With a loose pin the fatigue factor was about 0.7, against a target of 1.5. The repeat review found the fault, and a second calculation written for this change also gives about 0.7 round the pin.
- **Change to the rocker.** The metal round the pin is now 4.8 mm thick at the top and at least 5.6 mm below the pin, where the pin presses. The arms run into it without a sharp corner. The valve arms narrow from 11 to 8 mm toward the valves. The rocker weighs 205 g (was 176 g), but its inertia about the pin falls from 117 to 111 kg mm², because the added metal is close to the pin. The valve springs of D-41 stay.
- **Result for the rocker.** The lowest fatigue factor is about 1.7 for 1,400 N at the roller, and 1.55 if the pin is taken as rigid, on the assumed strength and allowance of D-41 ([`rocker_stress.txt`](../model/checks/results-1798138273-d8d2/rocker_stress.txt)).
- **Fault in the roller.** On the lobe, no housing holds the roller's ring round. The ring bends, so the needles under the lobe carry more of the load. A ring 7 mm wide then has a usable rating of about 2,600 N, against a need of 2,800 N.
- **Change to the roller.** The ring is 8 mm wide, with 12 needles of 2 x 6.8 mm, and the rocker's slot is 8.6 mm wide. The usable rating is about 2,970 N and the life over the reference ride about 1,090 hours ([`tools/valvetrain`](../tools/valvetrain/results.md); method on [issue #233](https://github.com/rjbarbour/aprilia-450/issues/233#issuecomment-8036418730)). The ring is made to order, because no catalogue roller fits. It needs a radial clearance of 0.005 to 0.01 mm. With 0.02 mm the rating falls to about 2,740 N.

| Alternative | Why it was not chosen |
|---|---|
| A 10 mm rocker pin in the old outline | It would add 1 mm to the ring of metal and weaken the pin. There is room for a thicker ring round the 12 mm pin |
| A pin fixed in the rocker that turns in the cam caps | The pin would then turn in the aluminium caps and press hardest on their inner edge, and the press fit would add a steady stress to the ring |

**Not settled.** No maker has been asked for the ring. The strength of the cast steel is assumed. The staked ends of the roller's pin are not drawn.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a maker who cannot hold the ring's clearance; a casting with less strength than assumed; or a head test that shows wear on the lobe or cracks in the rocker.

## D-50 A lighter press fit for the custom crank's balance plugs (2026-12-24)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #255. It replaces the press fit of 0.030 to 0.045 mm in D-46. Nothing has been built or tested. Figures are calculated unless marked.

- **Choice.** Each tungsten alloy plug is 0.020 to 0.035 mm larger than its hole when both are cold. The hole is measured and the plug is ground to suit it.
- **Reason.** Only 3.6 mm of web is left between the two plugs of a web, and both plugs stretch it. The earlier crank calculation left the press fit out. With it, the lowest fatigue factor there is 1.63 at 0.045 mm and 2.04 at 0.035 mm, against a target of 1.5. The highest von Mises stress falls from 1,012 to 802 MPa. The fatigue strength at the holes is taken as half of the nitrided crank's, because a press fit rubs (assumed) ([record](../model/checks/results-1798138598-88ef/crank_plug_fit.txt)).
- **Grip.** The steel grows more than the plug, so a crank 110 K hotter loses 0.013 mm of the fit (the temperature is assumed). The loosest plug should then still need a push of 1.9 kN to move endways. Shaking at 100 g (assumed) would push it with 60 N.

| Alternative | Why it was not chosen |
|---|---|
| Keep 0.030 to 0.045 mm | It reaches the fatigue target, but leaves less room for a steel weaker than assumed, and the plugs do not need that much grip |
| Move the plugs apart | The web would need more metal at its edges, and the counterweight is already at 99% of its best value |

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a trial plug that moves with less force than calculated; or a crank that runs so hot that the loosest fit is lost, which happens at about 165 K above the temperature at which the parts are measured.

## D-51 Radii on the sharp edges of the custom engine's cylinder heads (2026-12-24)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #249. It replaces the round pocket and the factors of D-48. D-58 replaces the factors given here, because they left out the higher pull of hot studs. Nothing has been built or tested. The figures are calculated and are in [`head_strength.txt`](../model/checks/results-1798156838-e9d7/head_strength.txt).

- **Fault.** The upper edge of the coolant space over the exhaust ports was drawn sharp. The review on issue #249 meshed it finely and found factors of 0.90 to 1.23 against a target of 1.5, still falling as the mesh got finer. The mesh behind D-48 was too coarse there. The same kind of fault was then found on the other side of that wall: the two walls that carry the camshaft stand on the cam box floor with square ends, and a 1.0 mm mesh gave 0.82 to 0.97 there. With those two corrected, a fine mesh of the exhaust outlet gave 1.40 to 1.50 at three sharp corners: on both sides where the outlet meets the outer wall, and beside the lower screw lug of the exhaust pipe.
- **Coolant space.** Its whole upper edge now has a 4 mm radius. The posts round the spark plug and the exhaust valve guides have 1.5 mm where they meet the roof, and the guides' posts have 1.5 mm at the foot. The back wall stands 2 to 4 mm further out, so that the coolant drilling opens in the flat roof, and has a 2 mm radius at its foot. This replaces the pocket. The least metal between the coolant and the exhaust ports stays 4.1 mm.
- **Camshaft walls.** The ends of both walls are round, and a 6 mm radius joins them to the floor.
- **Exhaust outlet.** The tube round the port is 48 mm across instead of 42.2, and has a 4 mm radius where it meets the outer wall. The corners beside the two screw lugs have radii of 2 to 4 mm. The socket, the screw faces and the screw holes stay where they were.
- **Result.** The lowest fatigue factor is 1.56 at 9,000 rpm and full throttle, and 1.61 with all metal at 100 °C, with the bending strengths of D-48. Two meshes agree: 1.57 and 1.61 with the edges of the coolant space at 1.0 mm, the gasket face at 1.3 mm and the outlet at 1.2 mm, and 1.56 and 1.61 with them at 0.65, 1.0 and 0.9 mm. The lowest place is now the edge of the combustion chamber. The edges above the coolant space were meshed at 1.6 mm in a third run and gave no lower factor. A fourth run, with the lower half at 1.2 mm, gave 1.54 or more, but it was made before the exhaust outlet's lugs were changed.
- **Lower estimates.** With the tension strengths of D-48 the factors are 1.31 and 1.37. With the bending limit one standard deviation lower they are 1.44 and 1.49. If the gasket's bead takes all of the clamp, instead of the assumed 60%, they are 1.22 and 1.17. These all miss the target.
- **Weight.** The head weighs 2.265 kg (measured in the model), 3 g more than before.

| Alternative | Why it was not chosen |
|---|---|
| A 1 mm radius on the upper edge | The review tried it: 1.09 to 1.18 |
| A 3 mm radius on the upper edge | 1.42 near the outer end of the edge |
| A thicker roof | It adds weight, and the sharp edges would remain |

**Not covered.** The changed space's coolant flow was not simulated. The coolant film was carried over from an older space, and 17 cm² of its 217 cm² has no wall near it in the new one. The remaining edges of the cores, the draft and the core prints are not drawn (issue #14 holds the same work for the case). Points beside nearly flat elements, which the mesher makes where two surfaces meet at a very small angle, are left out of the search. There are 640 to 700 of them on each mesh.

**Interface.** No frame mount, output shaft or port face moves. The exhaust pipe's socket and screw faces are unchanged. The new radii beside the screw lugs start on the ring round the socket, 4.6 mm below the screw faces, so a flat flange should clear them.

Reversal: a foundry that cannot hold these radii in its cores; or a test of coolant flow that shows a hot place where the space changed.

## D-52 A made alternator rotor on a larger crank thread, and a crank position sensor, in the custom engine (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issues #243 and #241. It replaces the "Rotor joint" item of D-35 and the proposal D-45. Nothing has been built or tested. Figures are calculated unless marked. The sums are in [`twist.md`](../tools/cranktrain/twist.md) and the sizes and gaps in [`build.txt`](../model/checks/results-1798158310-d662/build.txt).

- **Rotor made to order.** No maker was found that publishes a rotor's taper, inertia and nut torque. The owner decided on 2026-12-25 that no maker is to be asked. The rotor is therefore drawn as one made part: a hub, web and shell of 34CrNiMo6 steel, with twelve bought magnets glued into the shell. Its hub is ground to this crank's own taper, so the joint does not wait for the choice of an alternator. Its inertia is 2,007 kg mm², against 1,991 for the stand-in before it. The low-speed swing of the engine therefore stays the same.
- **Crank end.** The thread for the rotor's nut is M18 x 1.5 instead of M14 x 1. The nut is tightened to 200 N m instead of 98. The taper does not change.
- **Joint.** On the strongest cycles, with the torque held to 42 N m and 1% damping (assumed), the joint has to pass 302 N m. Friction passes 342 to 501 N m, on an assumed range of friction. That is at least 1.13 times the need. Retaining compound adds about 108 N m, which brings the least figure to 1.49 times.
- **Hub.** The pressure of the taper stresses the hub's bore to at most 635 MPa, against a yield strength of 800 MPa (recalled): a factor of 1.26. The key slot is left out of that sum.
- **Sensor.** A Bosch Motorsport IS-C inductive sensor, M10 x 1, screws into a boss on the alternator cover, 30 degrees above the rearward axis. It reads eleven teeth on the rotor, 30 degrees apart with one left out. The gap to a tooth is 0.8 mm, the middle of Bosch's range (documented). The missing tooth passes the sensor 90 degrees after the front cylinder's top dead centre.
- **Why not the Hall sensor.** The Mini-HA-P was the first choice on issue #241. Bosch allows 0.3 mT of outside field on it (documented). The magnets are about 9 mm from the sensor's tip, behind 4.5 mm of steel that they nearly saturate (estimated), so more field than that is likely.
- **Wires.** The sensor's wire is outside the engine. The stator's three wires run in a groove in the cover's end wall and leave through a rubber grommet.
- **Weight.** The engine weighs 40.58 kg, 0.08 kg more than before (measured in the model). The saving of about 0.11 kg that D-43 expected from a lighter rotor is given up.

| Alternative | Why it was not chosen |
|---|---|
| Keep M14 x 1 and tighten to 120 N m | Friction would pass 264 N m at least, less than the 302 N m needed |
| Tighten the M18 nut to 220 N m | Friction would pass 376 N m at least, but the hub's factor on yield would fall to about 1.15 |
| A lighter rotor | 500 kg mm² less still leaves 240 N m to pass, and the engine would run less evenly at low speed (D-45) |
| A bought sensor wheel beside the rotor | It adds a part, and the starter gear and the rotor fill the space beside the crank |

**Not settled.** (D-74 chooses the stator, the magnets and their glue, and calculates the output.) The stator, the grade and glue of the magnets, and their electrical output are not chosen or calculated. The target is 300 W (assumed), against 350 W for the original's generator (documented). It covers the middle estimate of the load at speed, 259 W, but not the highest, 360 W ([`tools/budgets`](../tools/budgets/results.md)). A sample joint still has to be twisted to 450 N m at working temperature, as D-45 proposed. The sensor has to be tried with this toothed rotor and these magnets, at cranking speed as well. The alternator cover's natural frequency was not calculated again with its two bosses.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a sample joint that slips below 450 N m; a stator and magnets that cannot give 300 W in this space; or a sensor signal that the ignition unit cannot read. The version to go back to is `1798156838-e9d7`.

## D-53 Clamp, thread and shank of the custom engine's cylinder studs (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #252 and the stud part of issue #14. Nothing has been built or tested, and no gasket maker, stud maker or foundry has been asked. Figures are calculated by [`tools/strength/stud`](../tools/strength/stud) unless marked, and the record is [`stud_clamp.txt`](../model/checks/results-1798171408-44dd/stud_clamp.txt).

- **Finding.** The old stud was tightened to 26.5 kN. It then pulled with about 35.8 kN at full throttle, because the aluminium grows more than the steel stud. The earlier sums left out most of that rise. The M10 thread in the case, with 22 mm engaged, had a factor of about 0.9 to 1.0 on yield at that force, and it could strip before the stud broke.
- **Thread.** The stud's lower end is now M12 x 1.25 and reaches 30.5 mm below the deck, with 27.75 mm counted as engaged. The nut end stays M10 x 1.25. The pockets below the studs are shallower or filled, so that 7.4 mm or more of metal stays below each drilled hole, and 8.2 mm or more from the stud's axis to the nearest open space beside it (measured on the model).
- **Shank.** The shank is 7.5 mm in diameter instead of 8.4. A slimmer stud stretches with less force, so the hot engine pulls less hard on the head and the thread.
- **Clamp.** Each stud is tightened to 21 kN, which needs about 37 N m with a friction of 0.12 (assumed), or about 75 degrees of nut turn. The force rises to 27.5 kN with all metal at 100 °C, 28.5 kN at the 70 mph cruise and 29.3 kN at 9,000 rpm and full throttle. The strongest gas force, 44 kN, adds up to 1.0 kN a stud.
- **Target.** The factor of the thread on yield is to be 1.5 or more at the full-throttle force, and 1.2 or more when the stud is 15% too tight, 40 K cooler than the metal beside it and loaded by the strongest cycle. The stud should break before the thread strips, as [Nord-Lock](https://www.nord-lock.com/learnings/bolting-tips/2011/thread-engagement-in-tapped-hole-avoid-stripped-thread/) describes. Claude set these targets after a first rough sum, not before.
- **Result.** The thread's factor is 1.66 at the full-throttle force and 1.32 in the worst case, on the least yield of 165 MPa at room temperature (documented, D-47). With 10% of that yield lost at 110 °C (recalled) they are 1.50 and 1.19, so the worst case is then 0.01 below its target. The shank reaches 66% and 83% of its yield (1,000 MPa, assumed). It should break at about 49 kN, and the thread should strip at about 72 kN.
- **Gasket.** The bore's edge is to carry half of the cold clamp. A spokesman of the gasket maker MAHLE names 50% as the aim ([Performance Racing Industry](https://performanceracing.com/magazine/featured/09-01-2023/sealing-science), documented). With the strongest cycle pushing, the edge is to keep at least 30 N/mm. That need is assumed. It is of the same size as the loads of 30 to 125 N/mm that [US patent 9869271](https://patents.google.com/patent/US9869271) gives for the layers of such a gasket (documented). The edge keeps 48 N/mm on an engine at 20 °C and 88 N/mm at full throttle. With the clamp 15% low it keeps 37 and 80 N/mm. These are from the coarser of two meshes. The finer one gives 52, 97, 35 and 88 N/mm, and the same stud forces within 0.1 kN.
- **Gasket thickness.** The four studs press the bore's edge unevenly. A gasket of one thickness would open midway between the studs, on the two sides that face along the crank. The gasket therefore needs about 0.04 mm more thickness there. Gasket designers already vary the height of the ring round the bore for this reason ([SIMULIA conference paper](https://www.3ds.com/assets/invest/2024-01/designing-cylinder-head-gaskets-powertrains-ramkumar-17.pdf), documented).
- **Cold engine.** At -10 °C, with the clamp 15% low, only 13 to 20 N/mm is left at the strongest cycle. The engine control unit should therefore hold back full throttle until the coolant is warm. No temperature is set yet.
- **Assembly.** The M12 end does not pass through the 10.5 mm holes in the barrel and the head. The studs go into the cases before the barrels, and the nuts are now separate parts.
- **Barrel pin.** The pin that sets each barrel's angle stood 1.1 mm from the wider mouth of a stud's hole. It is now 4 mm in diameter instead of 5 and stands further round the bore, with 2.8 mm or more of case metal round it (measured on the model).

| Alternative | Why it was not chosen |
|---|---|
| Keep M10 and cut the thread 4 mm deeper | The factor stays below the target |
| Thread inserts of steel wire | A 20 mm insert carries about as much as the old thread, and it is an extra part to fit |
| Keep 26.5 kN | The head's fatigue factor falls to 1.28 with the hot stud force and 60% of the clamp at the bore's edge |
| 18 kN | Too little load stays at the bore's edge of a cold engine |
| A stud alloy that grows more with heat, such as A286 | It would cut the rise by about half. Keep this in reserve, because it costs more and is harder to source |

**Not covered.** The gasket's stiffness is assumed. With a stiffer gasket the load left at 20 °C and 15% low clamp is 27 N/mm, just below the need. A common rule asks for about three times the gas force in clamp ([Engine Builder](https://www.enginebuildermag.com/2005/07/perfect-engine-sealing-starts-with-proper-head-bolt-use/), documented). This clamp is 1.9 times the strongest cycle when cold and 2.7 times at full throttle. The joint was solved on a plain block of case metal, not on the real case. The sealing of the oil and coolant openings, knock and creep of the hot aluminium are left out.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a gasket maker who asks for more clamp or cannot vary the thickness; a measured stud force or friction outside these ranges; or a casting whose yield is below 165 MPa.

## D-54 Steel and strength target for the custom engine's primary gears (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #251. Nothing has been built or tested. The figures are calculated and are in [`primary_gears.txt`](../model/checks/results-1798156838-e9d7/primary_gears.txt), unless marked.

- **Steel.** Both primary gears must be case-hardened alloy steel of grade MQ in ISO 6336-5, with a surface hardness of 660 to 800 HV and a core of at least 25 HRC. 18CrNiMo7-6 and 20MnCr5 are usual choices (recalled), and the model names 8620. The gears are to be bought with the clutch, so this is what to ask the seller for, and to measure on a second-hand pair.
- **Allowed bending stress.** ISO 6336-5:2016, table 1, gives a nominal bending stress number of 425 to 500 MPa for this grade (documented; the [standard's free sample](https://cdn.standards.iteh.ai/samples/55353/ba79aa11e5ed453fbde881d3514241bc/ISO-6336-5-2016.pdf) shows the table). The lowest, 425 MPa, is used. The highest stress at the root may be twice that, 850 MPa, because the standard's test gears had a stress concentration of 2 (recalled).
- **Target.** The lowest factor in bending is to be 1.5 on the upper torque estimate, on the average cycle at full throttle. The factor against pitting of the tooth faces is to be 1.0 over 500 hours. The strengths are ones that 99 gears in 100 are expected to reach (recalled).
- **Bending result.** The lowest factor is 1.60. The torque between crank and clutch peaks at 107 N m near 8,300 rpm, where the crank twists most, with 1% damping (assumed). The highest root stress is then 533 MPa. Two element sizes agree within 1%.
- **Pitting result.** The factor is 1.01. It is only just met, so pitting and not bending limits these gears. Grade ME steel gives 1.11.
- **Face width.** It stays at 12 mm, so no clearance changes.

This replaces the hand sum of 426 MPa against a recalled 430 MPa. That sum put the whole load at the tooth's tip, used no root radius and compared the result with a strength for no named steel.

| Case | Highest torque, N m | Factor in bending | Factor against pitting |
|---|---|---|---|
| Average cycle, 1% damping | 107 | 1.60 | 1.01 |
| Average cycle, 2% damping | 97 | 1.74 | 1.02 |
| Strongest single cycles throughout, 1% damping | 128 | 1.36 | 0.94 |
| Clutch basket with twice the drawn inertia, 2% damping | 131 | 1.34 | 0.91 |

| Alternative | Why it was not chosen |
|---|---|
| Wider gears | Bending does not need them, and the width comes with the clutch that is bought. If the owner has the gears made, a wider face is the first change to consider against pitting |
| Grade ME steel | It needs closer control and more inspection. It is worth paying for if the gears are made for this engine |

**Limits.** The load is raised by 1.25 for tooth errors and for 20 µm of misalignment across the face, both assumed. The drawn teeth have sharp roots, because the drawing tool leaves the root curve out. The calculation uses the root that a standard hob cuts, so a gear with a smaller root radius would be weaker. No clutch is chosen. One whose basket and gear have twice the drawn inertia would miss the target.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a chosen clutch with a heavier basket, a narrower gear or a softer steel; or a measured crank damping or torque that differs from these.

## D-55 Tightening of the case joint, a fourth ring dowel and the casting rules of the custom engine's case halves (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #14. Nothing has been built or tested, and no foundry or screw maker has been asked. The figures on the joint are calculated and are in [`case_joint.txt`](../model/checks/results-1798156838-e9d7/case_joint.txt).

- **Tightening.** The ten M6 screws are tightened to 9 N m and the seven M7 screws to 15 N m. The screws are to have a coating that keeps the friction in the thread and under the head between 0.10 and 0.14 (assumed; to be asked of the maker). VDI 2230 advises a wider class, 0.08 to 0.16 ([Bossard](https://media.bossard.com/-/media/bossard-group/website/documents/technical-resources/en/f-045-en.pdf), documented).
- **Clamp.** Each M6 screw then clamps with 7.7 to 10.2 kN and each M7 with 10.4 to 13.9 kN, less 0.5 to 0.6 kN as the faces settle. When the case is 100 K warmer the most is 13.2 and 18.1 kN. The least factor on yield is then 1.39 for the screws, and 1.11 for the thread in the case, at the M7 screws.
- **Sliding.** The least friction is 1.5 times the sliding force or more at every screw in running, except at screws 1, 14 and 16. Screws 1 and 16 already have a ring dowel. Screw 14, behind the crank chamber, had only friction, at 0.94 times the sliding force. It now has a ring dowel 11 mm outside, like the one at screw 16. The dowel is meant to carry the 1.2 kN there, which presses on the case with 18 MPa.
- **Landing.** With 6.5 kN at the rear wheel (assumed), friction at screw 10, beside the swingarm pivot, is 0.50 times the sliding force of 1.6 kN. No dowel is added there. The pivot shaft passes through both halves about 25 mm away and should hold them, and the calculation gives the case the whole load of that shaft. No screw's clamp is pulled open.
- **Casting process.** The halves are sand castings with printed cores, as the design basis has it. Every core pulls along the crank axis, from the joint face or from the side chest.
- **Draft.** No draft is drawn, because printed sand needs none ([ZHY Casting](https://www.zhycasting.com/sand-3d-printing-in-engine-block-casting/), documented). If patterns are made later, the draft is 1.5 degrees, within the 1 to 2 degrees given for gas-cured sand ([Fundimoldes](https://www.fundimoldes.com/en/casting/), documented). It would narrow the pockets with depth and add at most about 0.8 kg to the two halves (calculated from the straight walls in the model).
- **Least wall.** New walls are 4 mm or more, and 5 mm where they hold oil, gas, a bearing or a screw. Fundimoldes gives 3 to 4 mm for gas-cured sand and 4 to 5 mm for green sand. Inside corners are 3 mm or more, and faces to be machined need about 2 mm of extra metal ([Metal Castings](https://metal-castings.com/sand-casting-design-guidelines-draft-angles-wall-thickness-tolerances/), documented).
- **Corners drawn.** A recheck found square inside corners in the case halves where the calculated stress rose without limit as the mesh got finer ([issue #14](https://github.com/rjbarbour/aprilia-450/issues/14)). They are now drawn as follows:
  - The right upper mount lug has a radius of 3 mm beside the front barrel, and a foot with a 4 mm radius where its underside met the case's side.
  - The left upper mount lug and the rib beside it have one rear face. The 6 mm radius at its foot follows the slope of the case's roof.
  - The narrow notch between the rear boss of the breather separator and the wall below the left lug is filled.
  - The recess for the frame's lug at each lower rear mount has a radius of 3 mm along its roof. The roof stands 3.4 mm or more above the frame's lug (calculated from the frame mock-up, whose scan is lined up to within 1 to 4 mm), so this radius has to be checked on a real frame. A groove of 5 mm radius, 2 mm deep in the lug's side, was added along the roof on 2026-12-26. It takes nothing from the space above the frame's lug. The factor at a 6.5 kN landing goes from about 1.1 to 1.32 on the left and from 1.25 to 1.40 on the right ([record](../model/checks/results-14/rear_mounts.txt), calculated).
  - At the top of the left main bearing's wall, the radius at the foot of the rear head's oil tube met the radius at the end of a filled pocket, and left a ridge about 0.6 mm wide. Its lowest factor was 1.0 with the engine firing. Since 2026-12-26 the corner of the alternator chest beside the tube is filled, with a hollow face of 12 mm radius. The lowest factor there is now 1.53, and the left half is 7.5 g heavier ([record](../model/checks/results-14/left_wall_ridge.txt), calculated).
  - The gearbox pockets of issue #207 stop short of those mounts.
  - Next to the left bearing wall, the hollow behind it reaches 66 mm radius on the gearbox side, as the opening below it does. The ledge between them no longer meets the wall. The wider part is 4.5 mm deep and leaves 5 mm of metal to the alternator chest's pocket. In version `1798169773-fb0b` it was 11 mm deep, and that made a hole of about 68 mm² between the crank chamber and the chest (measured on the model). That version should not be used.
  - The alternator chest's pocket beside the same hollow keeps to 63 mm radius, so that 4.0 mm of metal stands between them from x 58.5 to 60 mm. It was 2.0 mm, also before D-55 (measured on the model).
  - The floors of two pockets in the case halves' outer chests met their walls in square corners below the fatigue target. They are the pocket behind the rear cylinder in the left half and the pocket behind the front cylinder in the right half. The floors now have radii of 4 and 5 mm. A small second pocket in each floor is filled, because its mouth cut into the radius. Each half becomes 8 g heavier. On elements of 0.6 mm the lowest factor goes from 1.01 to 1.56 in the left half, now at the mouth of the oil pipe's socket, and from 1.16 to 1.82 in the right. The next solve of the whole case should confirm the 1.56, because the movements used came from a slightly different shape ([record](../model/checks/results-14/chest_pockets.txt), calculated).
- **Upper mount lugs.** The rear wheel force that each lug carries at a fatigue factor of 1.5 is now 5.4 kN on the left and 7.1 kN on the right. Elements of 0.6 and 0.3 mm agree within 0.1 kN. The movements at the lugs come from the whole-case solve of an older shape (calculated). The left lug stays below the 6.5 kN taken for a hard landing (assumed).
- **Still below the target.** The gearbox's end wall in the left half has a fatigue factor of 0.8 to 1.0 in first and second gear at 47.5 N m, against 1.5 (calculated). Version `1798171408-44dd` still has that wall, and the whole-case solve on its shape had not finished when it was saved. Both are for the next change to the case halves (issue #14).

| Alternative | Why it was not chosen |
|---|---|
| More torque instead of a dowel at screw 14 | The thread in the case has a factor of only 1.11 on yield now |
| Ordinary uncoated screws at the same torque | With friction of 0.08 to 0.16 the hot M7 clamp would reach the yield of the case's thread (factor 0.96) |
| Longer screws | They would make the thread stronger, at the cost of weight. Keep this for a case whose thread proves weaker than assumed |

**Not covered.** The sealing of the joint between the screws, the chain's pull and running loads during a landing. Some existing walls are thinner than 4 mm ([`wall_thickness.txt`](../model/checks/results-1798116223-cf5a/wall_thickness.txt)); each one has to be thickened, or shown to be machined, before a foundry is asked.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a measured clamp or friction outside these ranges; a foundry that asks for thicker walls or for draft.

## D-56 Filter, oil analysis plan and valve clearance check for the modified engine (2026-12-25)

Drafting choices made by Claude, not by the owner, for issues #76 and #73. They add to D-15 and do not change its oil volume or intervals. Nothing has been bought, built or measured.

- **Filter.** Keep Aprilia's paper element, and renew it at every oil change and at the first 12-hour sample. Its paper is large enough for the hot oil flow (calculated on an assumed fold spacing and pump flow). The parts catalogue lists no bypass valve, so whether oil can get past a blocked element has to be settled before the interval goes beyond 25 hours. Reversal: an element that proves to have less than about 120 cm² of paper, at which the middle estimate of the pump's flow, about 12 l/min at the rev limit, would pass 0.1 l/min through each cm² (calculated; the flow stands in from the custom engine, and 0.1 is the recalled upper end for usual car filters), or a spring that shows the element cannot lift.
- **Oil analysis.** Three good samples in a row lengthen the interval by one step, and one result over its limit halves it. The limits are general ones, not Aprilia's (documented). The rules are in the [oil plan](oil-plan.md). Reversal: limits from Aprilia or readings from other engines of this type.
- **Valve-to-piston clearance.** At least 1.5 mm at each inlet valve and 2.0 mm at each exhaust valve, cold and along the stem. A piston that leaves less than 1.3 or 1.8 mm is refused (chosen from two camshaft makers' figures). The [method](valve-clearance-method.md) subtracts the measured lift from the measured free travel. The custom engine keeps its own targets of 2.0 and 2.5 mm. Reversal: a figure from Aprilia or the piston maker, or an original engine that leaves less with no sign of contact.

No mount, output shaft or port face moves.

## D-57 The modified engine's first build keeps sound original pistons, and what a 12:1 piston must meet (2026-12-25)
Drafting choices made by Claude, not by the owner, for items 1 and 2 of issue #178. They change D-15, whose 12:1 pistons the owner accepted as a starting point. The owner has not reviewed them. Nothing has been bought, built or measured, and no maker has been asked. Hand sums are in [`crank_parts.md`](../tools/modified/crank_parts.md) and the stress results in [`crank_parts_fem.md`](../tools/modified/crank_parts_fem.md). The parts' shapes are those of [`model/original`](../model/original/README.md), most of them assumed.

- **Keep the original 13:1 pistons for the first build**, if they measure within limits and are not the early flat-top type. D-15 and D-18 already allow this as a reversal; it becomes the first choice. The calculation cannot show that a 12:1 piston is strong enough. As drawn, its lowest fatigue factor is 0.78 in the pin bore and 0.28 at the corner where the pin boss meets the crown, against a target of 1.5 (calculated; target assumed). The original in the same assumed shape gives 0.72 and 0.27, so these low figures come mainly from the assumed shape, temperature and alloy and do not predict a failure (inferred). The lower rev limit cuts the original piston's pull on the pin from 10.2 to 7.7 kN (calculated for the drawn mass). Reversal: a 12:1 piston whose maker supplies a strength check for the loads below, or knock on the original pistons.
- **A 12:1 piston has to come with its maker's own strength check** for these loads (calculated, uncalibrated): 8.4 MPa peak pressure on the average cycle and 10.1 MPa on the strongest cycles; 34 and 42 kN of push on the pin; 7.5 kN of pull at 10,000 rpm.
  - *Bosses:* they have to widen where they meet the crown. A trial shape that does so raises the factor there from 0.28 to 0.55 (calculated). It still misses the target, at the top of the crown.
  - *Metal between the two ring grooves:* 2.8 mm or more, against 1.9 mm drawn (assumed). The factor there is 0.85 on the average cycle as drawn, and 2.8 mm gives 1.5 on the strongest cycles (calculated, on an assumed notch factor and temperature).
  - *Mass:* aim for the original's. The 15% of D-15 stays as the limit, but it lowers the factor of the rod's shank from 1.55 to 1.39 (calculated).
- **The original rods stay**, crack-tested, with new screws. At 10,000 rpm on 12:1 the rod carries less than the original does at 11,500 rpm on 13:1. Its lowest factors rise from 1.20 to 1.55 in the shank and from 0.82 to 1.02 in the big end above the joint (calculated on an assumed outline and steel). The big end therefore misses the target in both engines. The cap is not judged, because the model draws it with less than 2 mm of metal beside the screw heads (assumed shape). Reversal: a crack, or a measured rod that gives a lower factor than the original's use supports.
- **The rod shells need no change to D-15.** The strongest cycles load them to 67 MPa, against 71 MPa in the original (calculated). The rating to ask for is 74 to 77 MPa, which agrees with section 6 of the [design basis](design-basis.md). A piston 15% heavier does not change it.
- **The piston pin needs no change to the drawn size.** Its factor is 1.52 on the average cycle and 1.26 on the strongest cycles, with the load placed by the piston sum. The simpler hand sum, which assumes where the load sits, gives 1.12 to 1.39 on the average cycle. The original's pin comes out lower in both, at 1.47 and at 1.03 to 1.28 (calculated; steel recalled).

On a finer mesh the factors of the drawn piston and of the rod change by 0.04 or less. The trial piston's pin bore falls from 0.80 to 0.71 (calculated).

No mount, output shaft or port face moves.

## D-58 A changed cylinder head for the custom engine, for studs that pull harder when hot (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issues #249, #208 and #13. It replaces the factors of D-51. Nothing has been built or tested. The figures are calculated and are in [`head_strength.txt`](../model/checks/results-1798171408-44dd/head_strength.txt).

- **Fault.** D-51 used the cold clamp of the studs, 26.5 kN each, for every case. The head, barrel and case grow more than the steel studs, so the studs pull harder when hot. With those forces the head of D-51 had a lowest factor of 1.28 at full throttle, against a target of 1.5 (assumed).
- **Stud forces.** Decision D-53 reduced the stud's shank to 7.5 mm and its clamp to 21 kN. Each stud then pulls 29.3 kN at 9,000 rpm and full throttle, 28.5 kN at a steady 70 mph and 27.5 kN with all metal at 100 °C, and up to 1.0 kN more at the strongest gas force. At full throttle 58% of the clamp lies at the bore's edge, and 61% of what the gas leaves. The load there is about 36% above its mean towards the inlet and exhaust sides, and 36% below it between them, with a gasket that is up to 0.04 mm thicker there. The head of D-51 has 1.44 with these forces.
- **Coolant slots.** The end of the slot in the gasket face on the -x side stood beside the weakest place. The slot now stops 10 mm short of it. The slot on the +x side stops about 4 mm earlier than before, and the gasket's two openings move by up to 3 mm with it. Their area is 1% smaller. The ends of the slots are round.
- **Coolant space.** The upper edge has a 5 mm radius instead of 4, and the posts have 2 mm instead of 1.5. A cone stands round the foot of each exhaust guide's post, because the radius there stopped where the leaning sleeve meets the upright post, and gave 1.41.
- **Exhaust outlet.** The corner beside the lower screw lug has a 3.5 mm radius instead of 2.
- **Mass.** Metal that carries little is taken away below the cam box on the inlet side, and from two bays beside the camshaft walls (#208). The bay on the -x side is 4 mm less deep, so that 5 mm of metal stays over the coolant's way out. The head weighs 2.04 kg instead of 2.27 kg.
- **Air in the coolant.** The +x side chamber reaches 10.5 mm further towards the inlet side, and a 3 mm drilling leads the air from it to the coolant's way out (#13).
- **Oil pocket.** The small pocket in the cam box floor left 0.3 mm of metal beside a stud hole. It is smaller and leaves about 4 mm.
- **Result.** The lowest factor is 1.65 and 1.67 at 29.3 kN a stud and full throttle on the finer and the coarser mesh. The next figures are from the finer one. With studs tightened 15% more it is 1.62, at a steady 70 mph 1.78, and with all metal at 100 °C 2.01. With an even load round the bore's edge it is 1.63. A separate check with its own mesh gave 1.56 before the exhaust outlet's radius was made larger. The metal between the exhaust valves still reaches 260 °C, and its life in full warm-ups is the same as in D-51.
- **Uncertainty.** With the strengths from plain tension tests the lowest factor is 1.41, below the target. If the whole clamp lay at the bore's edge it would be 1.39. With 40% to 80% there it is 1.62.

| Alternative | Why it was not chosen |
|---|---|
| A lower clamp | The gasket needs about 20 kN a stud to seal a cold engine (calculated, #252; the need of 30 N/mm is assumed) |
| A stud alloy that grows more with heat | It is not needed at 29.3 kN. Keep it for a gasket that needs more clamp than assumed |

**Not covered.** The coolant's flow through the changed space has not been simulated; its film is carried over from the space before D-42. The 3 mm drilling is 120 mm long, passes 2.4 mm from an inlet guide's bore and needs a guide bush. The drilling between the exhaust valves leaves a thin edge where it enters the coolant space, which needs deburring. About 150 cm² of the walls is thinner than 3.5 mm, most of it as before, and a foundry has to say whether it can cast them. The tensioner's screw holes stop 1 mm from the chain tunnel, so their screws need thread sealant. The present shape was solved with the throttle flange's holes 1 mm deeper than they are now.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a measured stud force above 32.4 kN; a gasket maker's figure for the clamp or its share at the bore's edge outside the range above; a foundry that cannot cast the thin walls.

## D-59 Oil separator, thinner valve petal and vented side chests in the custom engine (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #260. It amends D-20 and settles the points that D-20 left open about the petal and the side chests. Nothing has been built or tested. Figures are calculated in [`tools/breather`](../tools/breather/results.md) unless marked, and most of them rest on assumed inputs, which [`inputs.json`](../tools/breather/inputs.json) lists.

- **Two rooms.** A 1 mm stainless steel plate across the hollow between the cylinders divides it into a first room, in the right case half, and a second room, in the left. The reed valve opens into the first room. The outlet leaves the second. The breather's oil therefore has two chances to fall out before the gas leaves the engine.
- **Separator.** The plate is the separator. It has eight 3 mm holes, and a flat strip stands 5 mm behind them. The gas turns aside at the strip, and the larger oil drops are meant to strike it and run down. Half of the drops of about 5 to 7 µm should be caught with new rings, and of about 4 µm with worn rings. Finer mist goes to the air box and is burned. Two M4 screws hold the plate on a 1.5 mm rubber seal.
- **Oil return.** The oil that falls out in the first room runs back to the crank chamber through the 2 mm hole beside the valve. The oil in each room can also run through that room's vent into the side chest beside it, from which the scavenge pump draws.
- **Hoses.** The oil tank's vent hose now comes into the first room, through the union that D-20 drew. The gas that the scavenge pump sends to the tank therefore passes the separator on its way out. A second union, in the left case half, takes the hose from the second room to the air box. The gearbox's breather hose is meant to join that hose. No hose is drawn.
- **Vents to the side chests.** A 7 mm hole joins the first room to the clutch chest, and another joins the second room to the alternator chest. Before this no gas could enter the side chests, while the scavenge pump drew from them. At 9,000 rpm the pump would have halved the pressure in them within about 6 and 10 seconds. With the vents both chests should stay within 0.4 kPa of the outside pressure.
- **Passage.** The passage from the crank chamber to the valve is 7 mm in diameter instead of 12 mm, with two bends, because the longer cylinder studs of D-53 need the metal beside it. It passes 7.4 mm or more from a stud's axis.
- **Petal.** The petal is 0.15 mm of Alleima 7C27Mo2 valve strip instead of 0.3 mm. It bends against a stop curved to a radius of 70 mm, which limits its tip to 2.0 mm. The petal and its stop are a made part, because no bought valve of this size was found.
- **Petal's limits.** The highest stress is 505 MPa, against the 1,168 MPa that the maker gives for bending from zero to a maximum (documented). That is a factor of 2.3, against a target of 1.5. The first natural frequency is 438 Hz, which is 2.9 times the crank's highest speed, against a target of 2 (assumed). The petal lands on its seat at up to 2.3 m/s. A test of another valve steel led its authors to allow about 4 m/s ([Futakawa and Namura](https://core.ac.uk/download/4956087.pdf), documented).
- **Pressure.** The mean pressure in the crank chamber is 0.92 to 0.93 of the outside pressure with new rings and 0.97 to 0.98 with worn rings, from 1,900 to 9,000 rpm. It swings between 0.78 and 1.09 of the outside pressure with new rings. The pistons lose 5 to 12 W pumping gas. With a broken ring the mean rises to 1.18 and the seals are pushed outward.
- **Oil in pockets.** The side chests, with the cam boxes above them, hold 81 cm³ in pockets with the engine upright. The largest pocket, 38 cm³, is in the front cam box, where the camshaft dips into it. The most that the chests and the two rooms hold together is about 410 cm³, with the nose down 20 degrees. Most of that lies in the front cylinder's cam box, which then hangs below its drain. That amount is accepted and no more drains are drawn, because the oil returns when the engine is upright again. The oil tank's lowest level has to allow for it (issue #13).

| Alternative | Why it was not chosen |
|---|---|
| Keep the 0.3 mm petal and its flat stop 5 mm away | At that stop its stress would be about 2,500 MPa, and it would open only about 0.4 mm. With worn rings the mean pressure would be above the outside pressure |
| A petal of 0.10 mm | It lands at up to 6.2 m/s, above the limit |
| A petal of 0.18 or 0.20 mm | It lands more gently, but with worn rings the mean pressure at idle just exceeds the outside pressure |
| A bought separator in the outlet hose | It adds a part, a bracket and an oil return hose to the motorcycle, where the room is not measured |
| A one-way valve on a drain from each side chest | The scavenge pump already draws from the chests, so they need gas in, not another way out for oil |

**Not settled.** The blow-by is a rule of thumb for diesel engines and has to be measured. Whether the oil in the front cam box covers the seals of the exhaust valves when the nose is down was not examined. The petal's life in oil mist at 90 °C is not known, because the strip's figures are for dry air at room temperature. The oil that the gas tears off the strip again was not calculated. The hoses' route on the motorcycle has to wait for measurements. The outlet hose should rise to the air box without a low point. If each hose is 17 mm across and runs straight for 15 mm past its union (assumed), the outlet hose stands 3.3 mm from the front barrel's coolant hose, and that hose's clip stands 2.3 mm from the outlet union (reported by the work on issue #13, on a copy of the model).

**Interface.** No frame mount, output shaft or port face moves. The motorcycle's air box needs one connection, for the outlet hose.

Reversal: a measured blow-by well above 38 l/min; oil found in the air box; a petal that cracks in a test; or a hose that cannot be led to either union.

## D-60 A rod bolt that can be bought, pins for the rod cap and a deeper groove in the custom engine's cases (2026-12-25)

Drafting choices made by Claude, not by the owner, for issue #259. They complete the rod items of D-35. Nothing has been bought or built. The sources are in [rod bolts](reference/rod-bolts.md). The sizes of the parts are chosen in drafting (assumed) unless marked, and are defined in [`rod.part.txt`](../model/source/rod.part.txt), [`rod_bolt.part.txt`](../model/source/rod_bolt.part.txt) and, for the groove, [`cases.py`](../model/generators/cases.py).

- **Bolt.** The rods use CP-Carrillo's M8 x 1 bolt BLT-CARR8M-1, 33.0 mm long under the head (documented). Its head is 6.73 mm high (documented), and the head drawn before was 5 mm. No bolt on sale was found with a head that low. The head is drawn 12 mm across, scaled from a photograph (assumed).
- **Pins.** Two pins in each joint, 2.5 mm across, are meant to locate the cap. Their diameter is chosen in drafting to fit the metal beside each bolt hole (assumed), and no load on them has been worked out. The bought bolt has a necked shank, so it cannot locate the cap.
- **Groove in the cases.** The groove that the bolt heads run in is now 64.1 mm in radius (was 62.5), except beside the gearbox, where the wall behind it is thinnest. The nearest bolt head comes 1.85 mm from a case over a crank turn (calculated, [record](../model/checks/results-1798156838-e9d7/rodsweep.txt)); 1.5 mm is wanted (assumed). A head 13 mm across would leave 1.49 mm ([record](../model/checks/results-1798156838-e9d7/boltreach.txt)).
- **Preload.** 28 kN in each bolt, set by stretching it 0.081 mm (calculated, with an assumed neck). It was 32.3 kN until issue #317. A bolt set by its stretch can end up to 10% either side (documented, [NASA-STD-5020B](https://standards.nasa.gov/system/files/tmp/2025%20-01-05%20NASA-STD-5020B%20Final%20-Revalidated.pdf), table 3, which asks for the larger of 10% and what tests show), so the parts are checked from 25.2 to 30.8 kN. The factor against the joint opening is 2.5, 2.9 and 3.3 at the lowest, chosen and highest force at 9,000 rpm, and 2.0, 2.4 and 2.7 at 9,900 rpm (calculated by hand, [record](../model/checks/results-317/rod_bolts.txt)). The maker's own stretch of 0.127 to 0.152 mm is for steel rods and must not be used: it would load the titanium under the head to about its yield strength (calculated).
- **Strength.** The bolt's lowest fatigue factor is 2.0 at 9,000 rpm and 1.6 at 9,900 rpm (calculated by hand, strengths mostly recalled, [record](../model/checks/results-317/rod_bolts.txt)). The old bolt gave 1.7 and 1.4. The bolt's factors do not depend on the preload in this sum, because the preload does not change the swing in the bolt's stress. With the rod and cap taken as one piece, the lowest factor is 2.02 and 1.99 on two meshes in the strongest cycles and 2.19 in the average cycle ([record](../model/checks/results-317/rod_fatigue.txt)).
- **Bolt pocket.** The pocket for each bolt head is 18 mm across, with a 2.5 mm radius where it meets the seat (issue #317). Toward the bearing the seat is flat to 6.5 mm from the bolt's axis, which leaves 0.5 mm beyond the drawn head. A solve of the rod and cap as two parts gives these lowest factors in that corner, on two meshes, against a target of 1.5 (calculated, strengths and target assumed, [record](../model/checks/results-317/rod_joint.txt)):

  | Force left in each bolt | 9,000 rpm, upper torque estimate | 9,900 rpm, no gas pressure |
  |---|---|---|
  | 25.2 kN, lowest | 1.79 and 1.81 | 1.60 and 1.61 |
  | 28 kN, chosen | 1.74 and 1.75 | 1.57 and 1.58 |
  | 30.8 kN, highest | 1.68 on both | 1.53 on both |

  A bolt head 13 mm across gave 1.68 at the highest force and 9,000 rpm (one mesh, with the lighter piston and before the rod's shoulders were rounded; last part of the record). The pocket before was 16 mm across with a 1.5 mm radius. With the 32.3 kN then chosen it had 1.34. The figures of 1.56 and 1.57 first given here belonged to about 20 kN in each bolt (#318). The wider pocket leaves 3.7 mm of metal to the big-end bore, where the earlier one left 4.0 mm (calculated). It only takes metal away, so no gap round the cap becomes smaller.
- **Outer edge of the seat.** On the side away from the bearing the ear is 6 mm wide with an edge radius of 0.5 mm, so the seat is flat only to 5.5 mm from the bolt's axis. The 12 mm head stands 0.5 mm over that edge on a short arc. This is accepted, because the solves above include the ear as drawn and a wider ear would come closer to the case. A 13 mm head would stand 1.0 mm over the edge and touch the pocket's radius on the other side, so 12 mm is the largest head that this seat takes ([check on #317](https://github.com/rjbarbour/aprilia-450/issues/317#issuecomment-8082399344)).
- **Sharp corners in the rod.** Three inside corners were drawn without a radius, and the factor at each fell as the mesh was made finer (calculated, strongest cycles). Beside the bolt, where the shank meets the flat shoulder, it fell from 1.89 to 1.27. A 4 mm radius there gives more than 2.1. The floor of the hollow in the shank had 1.90 on one mesh, and a 1.5 mm radius gives more than 2.3. The square step down to the narrower small end fell from 2.01 to 1.70, and a slope 4 mm long replaces it. The two radii add at most about 0.33 mm of metal in the inside corners. Over a crank turn in steps of 30° the rods, caps and bolts clear the cases by at least 1.73 mm (calculated, [record](../model/checks/results-317/rodsweep.txt)). An independent check in 144 positions gives 1.74 mm.
- **Mass and balance.** Each cap is 1.8 g lighter (69.8 g) and each rod half 0.5 g heavier (192.9 g) than before issue #317 (measured in the model). With the piston of D-73, the counterweight is 98% of its best value and the shaking force at 9,000 rpm is 4.3 kN (calculated, [`tools/cranktrain`](../tools/cranktrain/results.md)).
- **Thread in the rod.** The first engaged turn carries 28% of the bolt's force. Without yielding, the stress at its root would reach about 1,200 MPa on tightening (calculated), against a yield strength of 830 MPa (assumed), so the metal there yields once. A fatigue factor on stress therefore says nothing useful, and the check is whether a crack would grow. For a crack up to 0.4 mm deep at any turn's root, the change in stress intensity over a cycle at 9,000 rpm is at most 0.70 MPa√m, and for one 0.8 mm deep 1.01 MPa√m (calculated, [record](../model/checks/results-317/rod_thread.txt)). The lowest growth threshold measured for Ti-6Al-4V is 1.9 MPa√m, at a load ratio of 0.95 (documented, [Berkeley](https://www2.lbl.gov/ritchie/Programs/URI/A1152/A1152.html)). The margin is 2.7 and 1.9, against a target of 1.5 (assumed). The thread would strip at about 79 kN, 2.8 times the chosen force and 2.6 times its highest value (calculated by hand, [record](../model/checks/results-317/rod_bolts.txt)).
- **Coating.** D-35 allows sprayed molybdenum or chromium nitride on the rods' side faces. Both are in use on titanium motorcycle rods (documented).

| Alternative | Why it was not chosen |
|---|---|
| An ARP M8 bolt with a 12-point head | Its head is 7.4 mm high on a 15 mm collar (documented), so it needs a deeper groove and a wider pocket in the cap |
| A bolt made with a 5 mm head | It avoids the deeper groove, but it is a special part in the most heavily loaded joint |
| 24 kN in each bolt with the 16 mm pocket (#317) | No part changes, but the pocket only just meets its target, with 1.50 and 1.53 (calculated), and has nothing left for the spread of the bolt's force |
| A sleeve round each bolt in place of the pins | It needs a larger hole in the 2.5 mm wall between the bolt and the bearing's bore |

**Limits.** The bolt's neck, thread length and head diameter are not published. Measure one bolt before the rods are made. The figures for the thread in the titanium are calculated for rings, not a helix, and the bending of the rod's ear is only an assumed 30% on the pull. The pins' fits are not chosen, and the load that slides the cap along the joint has not been worked out.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a measured bolt whose head is wider than 12 mm or higher than 6.73 mm, or a rod maker who supplies rods with other bolts.

## D-61 The original gear selector on a new plate, and seals at the case joint, in the custom engine (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #261. Nothing has been built or tested. Sizes are chosen in drafting (assumed) unless marked. The parts, the checks and the limits are described in [`model/README.md`](../model/README.md#gear-selector-and-seals-issue-261).

- **Selector.** The original RXV 450 selector is carried over whole: drum, ratchet, pawls, detent, shaft, forks and gear sensor. Its part numbers and the sizes of its bearings, screws and fork shafts are documented in Aprilia's parts catalogue. Its shapes are drawn to fit, from the catalogue's drawing and photographs, because no part was measured.
- **Plate.** One new part carries the drum's bearing, the pawls' lock plate and the detent. It is machined from 6082-T6 and fits inside the right case half with four M6 screws and two ring dowels. In the original, the case half itself does this work.
- **Order of the gears.** From the clutch side, both shafts now carry first, fifth, third, fourth and second gear, as the original's do (documented). The first drafts had them in number order, which the original's forks do not fit.
- **Input shaft bearing.** With first gear at the clutch end, the hardest pull in first gear puts 6.5 kN on the clutch-side bearing of the input shaft, or 9.8 kN with the shock factor of 1.5 (calculated, [`tools/duty`](../tools/duty/results.md)). The ball bearing drawn there has a static rating of 7.8 kN (documented, SKF 6205). A roller bearing of the same size, SKF NJ 205 ECP, with 27 kN (documented, [RS 1959642](https://uk.rs-online.com/web/p/roller-bearings/1959642)), replaces it. Decision D-30 makes the same change in the modified engine, with the NUP type. The four gearbox bearings then last about 1,500 hours as a set, against 751 with the earlier gear order and the ball bearing (calculated).
- **Which way the shaft is held.** The NJ type has a rib on one side of its inner ring. It stops the shaft moving out toward the clutch and lets it move the other way. The clutch release's push of 2.27 kN therefore still goes to the left ball bearing alone, as decision D-62 describes. The gears load that bearing only with the torque that the clutch passes, and the release pushes only with what the clutch no longer holds, so the two do not add up ([`gear_loads.txt`](../model/checks/results-261/gear_loads.txt), calculated).
- **Forks.** The forks have to be swung round their gears into the drum after the gear shafts are in. One wall of the gearbox moves about 8 mm forward in both case halves to give the front fork that room.
- **Oil gallery at the case joint.** One O-ring lies in a groove round the two gallery openings together. The metal between the openings is 3.5 mm wide and has no seal of its own. Oil can therefore pass from the unfiltered gallery to the filtered one if the joint gapes there, but it cannot reach the outside or the gearbox past the ring as drawn. The leak is w h³ Δp / (12 µ L). With w = 6 mm, L = 3.5 mm, Δp = 100 kPa and µ = 0.01 Pa s (assumed), it is 0.09 ml a minute at a gap of 0.01 mm and 11 ml a minute at 0.05 mm (calculated). The pump delivers about 7 litres a minute, so the larger figure is about 0.2% of the flow.
- **Drain at the case joint.** It has its own O-ring, 10 x 1.5 mm.
- **Other seals drawn.** O-rings at the output shaft's collar, the gear sensor, the oil filter's cap, the oil pump's housing and the water pump's spigot and front.

| Alternative | Why it was not chosen |
|---|---|
| Sealant alone at the galleries | The joint carries pump pressure, and sealant squeezed into a gallery can break off into the oil |
| One O-ring round each gallery opening | The openings are too close together: two grooves would leave no metal between them |
| Bearings and seats for the selector in the case half, as the original has | The drum's ratchet could then be reached only from the clutch side, through an opening that joins the gearbox's oil to the clutch's |
| A new selector design | The original's parts have run with this gear set, and a new design would have to be developed on a test bench |

**Interface.** No frame mount, output shaft or port face moves. The selector shaft leaves the case where the original's does, within the 5 mm to which its place was scaled.

**Not settled.** At 47.5 N m in second gear the left ball bearing of the input shaft carries 5.2 kN against a static rating of 4.75 kN (calculated, `gear_loads.txt`). The first drafts' order put 6.4 kN on it in first gear. The original has a bearing of the same size there and second gear at the same end (documented), so it should see a similar load. A roller bearing there could not take the clutch release's push. Decision D-71 replaces it with a larger ball bearing. The strength of the left case half was solved again with this gear order and with the selector's cuts in it, in first and second gear at 47.5 N m. Outside the left end wall of the gearbox the lowest fatigue factor is 2.3, against a target of 1.5, and none of the selector's cuts is among the weakest places (calculated, on a coarse mesh). The pad of decision D-63 is meant to bring the end wall itself above the target.

The places of the drum and of the fork shafts were scaled from photographs to about 5 mm and then moved by up to 5 mm to fit. An original gear set and selector have to be measured before the case is made.

Reversal: an original gear set or selector whose measurements do not fit the room drawn. The version to go back to is `1798158310-d662`.

## D-62 A spacer and two shoulders that hold the custom engine's input shaft and clutch hub endways (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #278. Nothing has been built or tested. Sizes are chosen in drafting (assumed) unless marked, because no original input shaft was measured. The push, the bearing's load and its life are in [`clutch.txt`](../model/checks/results-278/clutch.txt).

- **Fault.** Nothing was drawn between the clutch basket's bearing sleeve and the clutch-side bearing of the input shaft, 23 mm away. The hub nut had nothing to clamp against, and no drawn face took the inward push of the clutch release. The left bearing stood 2 mm from the shaft's shoulder. The original has a spacer under its clutch housing (documented, reference data section 4, item 14).
- **Spacer.** A hardened steel spacer, 25 x 30 mm and 22.85 mm long, stands between the sleeve and the bearing's inner ring. A 40 mm flange at its outer end stops the basket moving inward. An O-ring of 25.12 x 1.78 mm in its bore is meant to stop engine oil creeping along the shaft into the gearbox.
- **Shoulders.** A 31 mm collar on the shaft stands against the inner side of the same ring, so the hub nut clamps the hub, the sleeve, the spacer and the ring together. The shoulder at the left bearing now stands 0.1 mm from that bearing. The shaft can therefore move 0.1 mm endways as drawn, besides the play inside the bearings. A shim sets this on assembly.
- **Basket.** Its sleeve is 0.15 mm longer than the basket, which is the basket's end clearance.
- **Oil seal.** It runs on the spacer, so it changes from 25 x 40 x 7 to 30 x 40 x 7 mm. Its seat in the right case half stays, and the hole between the seal and the bearing widens from 30 to 34 mm. With the seal and the spacer drawn, the flood check finds no way from the gearbox into the clutch chest ([record](../model/checks/results-278/gearbox_flood.txt)). It can miss openings under about 2 mm across.
- **Path of the push.** The release pushes the hub inward with 2.27 kN (calculated). The push passes through the sleeve, the spacer and the shaft to the left bearing, and from there into the left case half. That bearing, a 6203, may carry a steady axial load of up to 2.38 kN, which is half of its static rating (documented, [SKF](https://docs.rs-online.com/3dfa/0900766b8155d5af.pdf)). The push is 96% of that limit. If the clutch is pulled in for 3% of 500 hours (assumed), it uses about 4% of the bearing's life (calculated).

| Alternative | Why it was not chosen |
|---|---|
| Let the larger clutch-side bearing take the push | Its outer ring goes in from the gearbox, so nothing holds it against an inward push. It would need a plate and screws inside the gearbox |
| Keep the 25 mm seal and end the spacer outside it | The nut's clamp could then not reach the bearing |

**Not settled.** The shoulders, the shaft's thread and the sleeve have to be checked against an original shaft and the clutch that is chosen. The seal parts two oils, so its maker should be asked for a type with a lip for each side. The hub nut's torque is not set.

**Changed by D-61.** The clutch-side bearing is now a roller bearing, NJ 205 ECP, because first gear moved to that end. The rib of its inner ring is on the gearbox side, so the path of the push above stays as it is. The collar is 2.4 mm long, because first gear stands behind it.

**Changed by D-71.** The left bearing is now a 6303, whose limit for a steady axial load is 3.28 kN. The push of 2.27 kN is 69% of that. The figures for the 6203 above are kept as the reason for the change.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: an original input shaft whose shoulders stand elsewhere; or a clutch that brings its own spacer or releases outward.

## D-63 Lighter case halves in the custom engine (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #207. Nothing has been built or tested. The figures are calculated unless marked, and are in [`case_weight.txt`](../model/checks/results-1798171408-44dd/case_weight.txt). The factors are for fatigue. They use a strength of 52.5 MPa for cast A356-T6 (assumed), against a target of 1.5 (assumed).

- **Weight.** The two halves are about 450 g lighter for these changes: 411 g from the pockets and about 40 g from thinner skins and ribs. Other work in the same save put about 170 g back, so the halves went from 9.16 to 8.89 kg. The metal that the later bullets put round the gearbox bearings weighs about 125 g, so the saving that is left is about 325 g. The castings keep their number, alloy and process, so the only extra cost should be more detail in their printed cores (assumed; no foundry has been asked).
- **Gearbox walls.** The top and rear walls of the gearbox were 10 to 20 mm thick (measured in the model), because the round bearing housings had set the shape of the whole box. They are now 5 mm.
- **Outer skins and ribs.** The skins and ribs beside the crank chamber are 4 mm thick instead of 5 mm.
- **Pockets.** Thick corners below the cylinder decks, at the joint face and below the front of the case have pockets. The rules for their walls and corners are those of D-55. Each pocket also stays 8 mm from a joint screw's axis, and 9 mm from the axis of screw 14.
- **Metal put back.** The calculation showed that some of the first pockets went too far:
  - The ring round the input shaft's bearing in the right half keeps its full thickness out to a radius of 31 mm. A pocket had cut its corner, and the factor in first gear was 0.96. It is now 2.0 with a bearing that can only push, on two mesh sizes.
  - Both halves keep the metal within 12 mm of the point y 198, z -50 mm, above the lower rear mounts. The pockets there had halved the landing force that these mounts carry.
- **Strength.** In first and second gear at 47.5 N m the case has a factor of 2.3 or more, except in the left end wall of the gearbox and at the output shaft's bearing in the right half, described next. Firing gives 1.5 or more, on an earlier shape of the same pockets, and 1.65 or more beside every new pocket. The solve of the saved shape for firing and for a landing had not finished when this was written, and its results go on issue #14.
- **Left end wall of the gearbox.** It is 5 mm thick between the output shaft's bearing and the front and top walls. The chain pulls that bearing to the rear and bends the wall, and without more metal its factor was 0.8 to 1.0. A warm seat also grows away from the bearing's steel ring, which can then push on one half of the seat and not pull on the other half. With that load a first pad reached only 1.0 to 1.4 at several places. The wall now has these changes, which weigh about 45 g together:
  - Pads on the inside make it about 10 mm thick in front of, above and behind the output shaft's bearing, with a radius of 2.5 mm at their feet.
  - The boss round that bearing reaches a radius of 44.5 mm instead of 39 mm at the rear, over the 9 mm next to the wall, where it meets the gearbox's rear wall.
  - The wall round the input shaft's left bearing is 9.5 mm thick instead of 5 mm on its upper front side, and the corner of its seat has a radius of 0.8 mm.
  - The three screws of the output bearing's retaining plate stand 35 mm from the shaft's axis instead of 33 mm, because the lower and the rear screw hole weakened the metal beside the seat.
  - The corner beside the sprocket guard's upper boss has a 2 mm radius. With the first radius of 1 mm the factor there was 1.35 when the engine fires while first gear holds its full load. It is now 1.74 (calculated, whole case, elements down to 0.6 mm). The ear of the guard is cut back underneath to clear the radius by 1.4 mm.
  With the wider bearing seat of D-71, the solve of the whole case gives a lowest factor of 1.51 in second gear and 1.64 in first gear at 47.5 N m, on elements down to 0.6 mm. The weakest place is the lower screw hole of the retaining plate. A model of the gearbox part alone, held where it is cut from the rest of the half, gives 1.76 there. The [record](../model/checks/results-207/end_wall.txt) gives the loads and the other places.
- **Ring round the output shaft's bearing in the right half.** The ring under this bearing was 5 mm thick. In first gear at 47.5 N m the bearing pushes down with 6.0 kN, and the corner of its seat had a factor of 0.87 with a radius drawn there. Filling the pocket behind the bearing changed nothing, so the thin ring was the cause and not that pocket. Version `1798175547-90c2` still has the thin ring. These changes follow it, and add about 80 g:
  - The ring reaches a radius of 31 mm instead of 28.5 mm all round, and 40 mm below the bearing.
  - Behind the selector's plate the ring runs on into the plate's screw bosses, because a narrow gap beside one boss gave 0.64.
  - The selector's plate is cut back to 41 mm from the output shaft's axis between its screws, to clear the ring. That takes 6 g off the plate. The plate's strength has not been calculated.
  - The ring round the input shaft's bearing reaches 33 mm on its upper side.
  - The corners of the two seats have radii of 1 mm (output) and 0.8 mm (input). The bearings are drawn with a 1 mm corner (recalled from the SKF catalogue for the 6303 and NJ 205), which is meant to clear them.
  - The pocket behind the output bearing is filled again.
  The lowest factor is now 1.50 on elements of 2 mm and 1.52 on 1.5 mm, in first gear, in the corner of the output bearing's seat. Second gear gives 3.5 or more. These come from a model of the gearbox part alone. An independent model gives 1.49 on 2 mm and 1.60 on 0.5 mm. The margin is small, and rests on the 1 mm radius in the corner and on the assumed fatigue strength. The [record](../model/checks/results-207/right_bearing_seat.txt) gives the places.

| Alternative | Why it was not chosen |
|---|---|
| Magnesium castings | They would save 1.0 to 2.0 kg (assumed), but need a different foundry, a coating, thicker walls, and new work on creep at the screws and studs. This stays a later step in [`tools/budgets`](../tools/budgets/results.md) |
| Walls of 3 mm | The foundry figures in D-55 give 3 to 4 mm as the least for gas-cured sand, which leaves nothing for a core that shifts |
| Thinner main bearing walls | They are the most highly stressed part of the case |

**Not covered.** The chain's pull and the running loads during a landing, the noise and vibration of the thinner gearbox walls, the residual stress of the casting, and the flow of metal into the thinner walls.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a foundry that cannot cast 4 mm walls here, a measured load above the ones used, or a crack or oil leak at one of these walls. The version to go back to is `1798163275-38eb`.

## D-64 A longer oil pump, and a relief valve that spills into the pump's inlet, in the custom engine (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #13. Nothing has been built or tested. Figures are calculated in [`tools/budgets`](../tools/budgets/results.md) unless marked. Sizes are chosen in drafting (assumed).

- **Pump.** (The rotors' widths, their offset and the body's length were changed by D-72.) The body is 29.2 mm long instead of 26, so that it can hold four rotor sets on one shaft: the feed set and one scavenge set each for the crank chamber, the alternator chest and the clutch chest. The rotors are 4.6, 6.8, 3.9 and 3.9 mm wide. They sweep 1.66, 2.46, 1.39 and 1.39 cm³ for each turn of the pump. The three scavenge sets together sweep 3.2 times as much as the feed set, because they also draw air.
- **Offset body.** The body stands 2.25 mm to one side of the shaft's axis, because the outer rotors do. A 38 mm outer rotor then has 4 mm of metal round it.
- **Relief valve.** It opens at 500 kPa (assumed; 600 kPa since issue #316, D-72). Oil enters at its nose and leaves through its side into a closed space, and an 8 mm passage in the right case half takes it back to the pump's inlet. It used to fall into the clutch chest. With oil near 0 °C at 9,000 rpm the valve has to spill 14.8 l/min, which would have filled that chest.
- **Metal round the valve.** At least 4.5 mm stands round the valve's bore and the passage (measured). The case has not been solved for stress with them in this shape.
- **Filter.** The element stays at 30 mm across, 12 mm inside and 24 mm long, with about 71 cm² of paper. At the rev limit each cm² passes 0.11 l/min, against 0.06 to 0.1 in usual car filters (recalled). It is accepted because a longer element needs a longer tower, which would hang below the sump floor, a new element loses only 7 kPa with hot oil at the rev limit, it has a bypass, and it is to be renewed at every oil change.
- **Oil in the tank.** The lowest level in the tank should allow for about 410 cm³ of oil that does not come back while the bike points 20 degrees downhill. It lies in the two side chests and the breather's rooms, and most of it in the front cylinder's cam box (calculated, [`tools/breather`](../tools/breather/results.md), D-59).

| Alternative | Why it was not chosen |
|---|---|
| Keep the valve's spill into the clutch chest | That chest's rotors would have to sweep 3.74 cm³ a turn instead of 1.39, and the pump would be about 38 mm long |
| A relief valve inside the pump | It would save the passage in the case, but the pump would no longer accept a bought cartridge |
| Two scavenge sets, with the side chests joined | The chest that empties first would let air in, and the other would then drain badly |

**Interface.** No frame mount, output shaft or port face moves.

**Not settled.** The rotors, the ports, the plates and the strainers were drawn later, in D-72. With oil near 0 °C and all the oil spilled at the rev limit, the passage back to the inlet would lose 165 kPa, and the pressure at the pump would rise by as much. The engine should therefore not be revved hard until the oil is warm. With hot oil the way round the cooler takes about 73 kPa at the rev limit, of which the core takes about 7 (calculated, [`coolerflow.txt`](../model/checks/results-327/coolerflow.txt)). With the relief valve at 600 kPa (D-72) the bearings would then get about 480 kPa (calculated). The bearing sums use 400 kPa.

Reversal: bought rotors of another width or offset, a relief cartridge with another outlet, or an oil analysis that shows the filter letting dirt past.

## D-65 A steel tensioner blade with a nylon face, and a foot on the chain guide, in the custom engine (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #279. Nothing has been built or tested. Figures are calculated unless marked. The sums are in [`tensioner_blade.txt`](../model/checks/results-1798171408-44dd/tensioner_blade.txt) and the description is in [`model/README.md`](../model/README.md#tensioner-blade-chain-guide-and-stator-screws-issue-279).

- **Blade.** A 6 mm plate of case-hardened 8620 steel with a nylon face replaces a blade of plain nylon. At 9,000 rpm the chain bends the plate to 145 MPa when it is new and 184 MPa when it is worn by 1%, 2.3 times below the steel's fatigue strength (recalled). The nylon blade would have reached about 51 MPa with a new chain, and hot, moist nylon yields at about 20 MPa ([DuPont design guide](https://formerra.com/sites/default/files/2021-07/minlon-and-zytel-design-info.pdf), documented).
- **Tensioner.** Its tip needs a radius of 12 mm, so that it does not press too hard on the steel. The contact stress is at most 1,885 MPa against a limit of 2,055. No tensioner is chosen yet.
- **The blade's end.** It curves away at a radius of 20 mm for the chain, about that of the small sprocket. The first version, `1798161279-c80a`, ended in an edge of 3 mm radius and called for a tensioner tip of 10 mm. A chain worn by 1% would have bent sharply over that edge, and the contact stress at the tensioner would have been about 2,170 MPa.
- **Guide.** It stays in nylon. A foot at its free end stops 0.5 mm from the tunnel's wall, and is meant to limit how far the chain can bend it.
- **Stator screws.** Their holes in the alternator cover are 8 mm deep instead of 9.5, and the screw heads are sunk 1.5 mm less.
- **Weight.** The engine is 0.06 kg heavier.

| Alternative | Why it was not chosen |
|---|---|
| Nylon with 50% glass, moulded, with a plain nylon face | Production engines use it, but a pair of blades would need a mould tool |
| An aluminium plate of the same shape | Its fatigue strength of 95 MPa ([MakeItFrom](https://makeitfrom.com/material-properties/6082-T6-Aluminum), documented for 6082-T6) is below the stress, and the tensioner's steel tip would dent it |
| A deeper blade of plain nylon | At 11 mm the stress would be about 14 MPa (from issue #279), too near the hot yield strength for a repeated load |
| A steel plate in the guide too | The guide's screw holes leave too little depth for one without moving them in the barrel |

**Interface.** No frame mount, output shaft or port face moves. No case half, barrel or head changes shape.

Reversal: a tensioner that cannot have such a tip, or a run in which the nylon face wears or comes loose. The version to go back to is `1798158310-d662`.

## D-66 One oil hole in each half of the custom crankpin, 40° ahead of the throw, and stronger crank webs (2026-12-25)

Drafting choice made by Claude, not by the owner, for issues #258 and #299. One oil hole to each rod bearing replaces the pair 61° either side of the outward end of the throw. The webs change because the crank was weaker than recorded beside the crankpin. Nothing has been built. The sizes and angles of the holes, webs, grooves and edges are chosen in drafting (assumed) and defined in [`crank.part.txt`](../model/source/crank.part.txt). The calculations below test those choices.

- **Layout.** Each rod bearing gets oil from one 4 mm hole, 40° ahead of the throw in the direction the crank turns. The 3 mm drilling from the main journal and the 4 mm hole across that journal (D-20) stay as they were.
- **Oil supply.** The film's own pressure pushes oil out of the bearing's sides, and the holes have to replace it. The new hole passes 24% to 73% of that loss, and the old pair passed 18% to 37% ([`tools/rodfilm`](../tools/rodfilm/results.md), calculated for five cases). In one case, the strongest cycles at 2,000 rpm, the old pair passed more: 32% against 24%.
- **Oil film.** The thinnest film in the strongest cycles at 2,000 rpm passes beside the old trailing hole. The film's pressure there reaches 91 MPa, so the hole would let the load press oil out of the film. At the new hole it reaches 43 MPa (calculated).
- **Webs.** Each web is 56 mm wide at the main journal (was 50) and still 46 mm at the crankpin (assumed, chosen by trying the widths in the table below). The groove round each main journal has a radius of 1.5 mm (was 2.5; both assumed), because the larger one took metal from behind the corner beside the crankpin.
- **Crank strength.** The lowest fatigue factor is at that corner. It is 1.56 and 1.57 on two meshes, on the upper torque estimate at 7,000 rpm, and 1.70 at 42 N m and 2,000 rpm. The target is 1.5 (calculated; strengths and target assumed, [record](../model/checks/results-1798161279-c80a/crank_fatigue.txt)). The grooves round the main journals give 1.67 and 1.70. In the strongest cycles the lowest factor is 1.29. Someone who did not draw the crank solved it again on another mesh and also found 1.56 ([issue #299](https://github.com/rjbarbour/aprilia-450/issues/299)). The crank before this change gave 1.37, 1.49 and 1.13. The factors of 1.61 and 1.75 recorded earlier were wrong, because the mesh lost the oil drillings and the grooves round the main journals (#299).
- **Edges.** The mouths in the crankpin, and those of the main journals on the crankpin's side, have a 1 mm radius. The rim beside the crankpin's groove, which was 0.5 mm wide, is chamfered. So is the outer edge of each counterweight, which came within 0.41 mm of the right case half (measured).
- **Strength at the holes.** The lowest fatigue factors, on the upper torque estimate from 5,000 to 9,000 rpm, are in the table ([record](../model/checks/results-1798161279-c80a/crank_oil_holes.txt)). All are above the target of 1.5 (assumed).
- **Balance and mass.** The crank is 28 g heavier (measured in the model). Its unbalance with the plugs is 19,898 g mm (was 20,096), which is 98% of the best value for the heavier piston of #250 and the bolts of D-60. The shaking force at 9,000 rpm is 4.2 kN, and the best possible is 3.8 kN (calculated).

| Place | Lowest factor, coarser mesh | Lowest factor, finer mesh |
|---|---|---|
| Mouth in the crankpin (0.33 and 0.2 mm) | 3.21 | 3.17 |
| Where the drillings meet inside the crankpin (0.4 and 0.28 mm) | 5.84 | 5.31 |
| Mouth of the main journal's hole, crankpin's side (0.4 and 0.25 mm) | 4.81 | 4.78 |
| The same, the other side, drawn sharp (0.4 and 0.25 mm) | 6.69 | 6.53 |
| Metal between the drilling and the crankpin's groove (0.4 and 0.28 mm) | 1.55 | 1.57 |

| Alternative | Why it was not chosen |
|---|---|
| One hole at 61° | It passes only 15% to 22% of the loss |
| Two holes, 40° either side | They pass the most oil, 50% or more. But the trailing one lies where the film is thinnest, under up to 165 MPa |
| One hole at 30° | It passes more oil, 27% to 106%, but under up to 64 MPa at 2,000 rpm |
| Webs 50 mm wide at both ends, or 56 and 52 mm | The first gives 1.51 and the second 1.55 at the weakest corner (calculated for the crank with the old oil holes, #299). Both put more metal on the crankpin's side, which costs 1,500 to 2,400 g mm of balance |

**Limits.** The hole does not replace the whole loss, so the real film is thinner than `tools/rodfilm` says. By how much is not worked out. The oil that the moving surface drags out of the hole is left out, which makes the supply here a low figure. The holes' surfaces are taken as smooth and nitrided, and the edges inside the crank are drawn sharp and need smoothing.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a shell maker's or crank maker's own rule for the hole's place, or signs of wear beside the hole after a run.

## D-67 Aluminium oil unions, narrower timing and pump gears and smaller sprocket hubs in the custom engine (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issues #210, #275, #209 and #211. It serves the working mass target of decision D-43. Nothing has been built or tested. Figures are calculated unless marked.

- **Oil unions.** The six hose unions are 6061-T6 aluminium instead of steel, which saves 215 g. The tightening torques are 12 N m for the M12 lock nut, 20 N m for M14 and 30 N m for M18. With a torque factor of 0.2 (recalled) these stretch the necks to between 92 and 117 MPa, against a yield strength of 276 MPa (recalled).
- **Source of the unions.** Five are to be turned from bar. The stock aluminium unions found, such as [Vibrant 11418](https://www.summitracing.com/parts/vpe-11418) in M18 x 1.5 (documented), have their hexagon at the seat, and these need it 16 to 36 mm out. No maker is chosen for the 45 degree union.
- **Timing gears.** The teeth are 7 mm wide instead of 10. With 32.3 N m on the lay shaft they reach 142 MPa in bending against 430, and 852 MPa in contact against 1,500 (both limits recalled for case-hardened steel). The hubs keep their width, because the crank nut clamps one and the other is pressed onto its shaft.
- **Oil pump gear.** The teeth are 8 mm wide instead of 12. With 5.5 N m on the pump, for both stages at 1 MPa with cold oil (assumed), they reach about 35 MPa in bending.
- **Camshaft sprockets.** The hub is 28 mm across instead of 40. The chain's 724 N puts about 5 MPa of shear in the toothed plate where it meets the hub.
- **Mass.** The gears save 105 g and the sprockets 89 g.

| Alternative | Why it was not chosen |
|---|---|
| A 13 mm bore in the camshafts instead of 9 (#211) | The decompressor's shaft runs in the 9 mm bore, and the drive end of the bore has an M10 thread. Only 42 mm between them is free, and no ordinary tool can reach it |
| The Honda CRF450X's starter motor (#209) | No published power was found, and two sellers give 0.73 and 0.964 kg. On the gears drawn then, a motor of 480 W is calculated not to turn a cold engine (`model/checks/cranking.py`, with a scaled motor curve and assumed drag). D-75 changes the gears |

**Not covered.** A knock on a hose tail, and wear of the narrower teeth over the engine's life. The starter's gears were changed later, because the drawn ones were too slow for a cold engine (#209, D-75).

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a union that cracks or loosens; a higher measured torque on the camshaft drive; or a maker's part that fits as it is.

## D-69 Coolant hoses from the water pump to the barrels, and a turned barrel spigot, in the custom engine (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #13. Nothing has been built or tested. The description and the gaps are in [`model/README.md`](../model/README.md#coolant-hoses-from-the-water-pump-to-the-barrels-issue-13), and the pressures are in [`tools/budgets`](../tools/budgets/results.md).

- **One outlet that divides.** The pump body has one neck of 15 mm bore, which divides into two spigots of 11 mm bore. Two separate outlets do not fit beside the front cylinder head. The front barrel gets 51% of the flow and the rear barrel 49% (calculated), so no restrictor is needed.
- **Moulded hoses.** Each hose has a bore of 16 mm and a wall of 2.5 mm, and is moulded to its bends (chosen). Straight hose bent by hand would kink at a radius of 24 mm (recalled rule: a bend radius of at least about four times the bore for straight hose).
- **Barrel spigot.** It points towards the front and up instead of straight out, because the crankcase breather's union now stands in the old direction. Both barrels stay the same part. The least wall round its bore is 2.45 mm (measured).
- **Pump screws.** Their holes go right through the alternator cover's wall, so the threads are sealed with thread sealant. The lay shaft sprocket turns 2 mm behind the wall, which leaves no room for blind holes.
- **Weight.** The engine is 0.11 kg heavier.

| Alternative | Why it was not chosen |
|---|---|
| Two separate outlets on the pump | The second hose would touch the front cylinder head |
| One hose to a coolant passage in the crankcase | It would cross the case joint, where a leak would put coolant into the oil |
| Spigots of 13 mm bore | They would need a larger hose, and there is 2.8 mm between the front hose and the head |

**Interface.** No frame mount, output shaft or port face moves.

**Not settled.** The pump should give 74 to 117 kPa at the rev limit and the circuit needs about 68 kPa, between 48 and 97 (calculated, with the radiators and the thermostat assumed). At the worst ends of both ranges the pump would give less than the planned 39 l/min. The smallest gaps, 1.3 mm between the hoses at the fork and 2.3 mm from a clip to the breather's union, have not been checked for vibration.

Reversal: a measured pump and circuit that do not reach the flow, hoses that rub, or a radiator layout that asks for another outlet. The version to go back to is `1798161279-c80a`.

## D-70 Spark plug heat range, and a plug cap inside its tube, for the custom engine (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #285. It completes the spark plug of D-46. Nothing has been built or tested. The search, with its sources, is on [issue #285](https://github.com/rjbarbour/aprilia-450/issues/285).

- **Heat range.** The plug stays the NGK MAR8B-JDS, heat range 8. NGK lists the same number for every RXV and SXV 450 (documented). The custom engine has the same bore and should make less power, 47 hp against 53 (calculated), so its plug should run no hotter than the original's. The MAR9B-JDS is the colder plug to try if the first plugs show overheating. This compares engines and does not calculate the plug's temperature.
- **Cap.** The cap has a resistor of 5 kΩ, as the original's has (documented, [reference data, section 15](reference/engine-reference-data.md)). It sits wholly inside the tube, whose bore is 20 mm (chosen in drafting for D-46, defined in [`shared.json`](../model/shared.json)). The cap's body is 18.6 mm across (assumed), which leaves 0.7 mm all round (calculated). A rubber lip seals in the bore. No published cap was found with a size that is shown to fit the tube, so it is drawn to be made.
- **Lead and coils.** A lead 7 mm across (assumed, a common size) turns over the tube's mouth towards the exhaust side, with a 20 mm bend radius (assumed). Each cylinder has a separate coil on the frame, as the original has (documented). D-76 chooses the coils and measures the routes of the leads. The coils are not drawn.
- **Gaps.** The lead clears the valve cover by 0.8 mm and the tube by 0.7 mm (measured in the model). In the bike mock-up it clears the oil tank by about 5 mm on the front cylinder and the shock's spring by about 13 mm on the rear one (calculated). The tank's outline there was scaled from the side view in Aprilia's service manual, page 3-61, and is good to about 1.5 mm (estimated, not checked on a motorcycle). The shock's shape is a guess (assumed).

| Alternative | Why it was not chosen |
|---|---|
| A coil that stands on the plug | The oil tank passes about 10 mm above the front cylinder's cover (calculated from the bike mock-up). The Bosch Motorsport S19 coil enters the tube but stands 33 mm above the cover (documented size) |
| A stick coil on the rear cylinder only | The two cylinders would need different ignition parts |
| A colder plug from the start | It would foul more easily at the low loads of lane riding (recalled) |

**Not settled.** The inside of the cap, the clip on the plug's terminal, and the lead's least bend radius. The height of this plug's terminal was not found, so the older CR8EB's is drawn. Water can stand in the mouth of the front tube above the lip. The front plug still has to be reached with the oil tank off. D-76 names the tools for the rear plug.

**Interface.** No frame mount, output shaft or port face moves. The two coils need a place on the frame.

Reversal: a published cap that fits the tube; a lead that cannot take the bend; or plugs that show the wrong heat range.

## D-71 A larger left bearing on the custom engine's input shaft (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #294. Nothing has been built or tested. Figures are calculated unless marked. The sums are in [`gear_loads.txt`](../model/checks/results-294/gear_loads.txt) and [`clutch.txt`](../model/checks/results-294/clutch.txt).

The left end of the gearbox input shaft now runs in a 6303 ball bearing, 17 x 47 x 14 mm, in place of a 6203, 17 x 40 x 12 mm.

| | 6203, the original's size | 6303, chosen |
|---|---|---|
| Static rating (documented, SKF: [6203](https://uk.rs-online.com/web/p/ball-bearings/1440838), [6303](https://uk.rs-online.com/web/p/ball-bearings/2868202)) | 4.75 kN | 6.55 kN |
| Rating over the greatest load, 5.2 kN in second gear at 47.5 N m, without a shock factor | 0.92 | 1.26 |
| Push of the clutch release, 2.27 kN, as a share of the limit for a steady axial load ([SKF](https://docs.rs-online.com/3dfa/0900766b8155d5af.pdf), documented) | 96% | 69% |
| Dynamic rating (documented, same sources) | 9.95 kN | 14.3 kN |
| Basic life over the reference ride of `tools/duty`, with its shock factor of 1.5 (assumed) | 2,028 h | 6,215 h |
| Life of the four gearbox bearings as a set | 1,500 h | 2,844 h |

- **Reason.** Torque in second gear loads the 6203 above its static rating, and the clutch release leaves it almost no margin for a clutch that pushes harder. The original has a bearing of the same size there, and second gear beside it (documented), so it should see a similar load. The change therefore adds margin. It does not correct a failure that has been seen.
- **With the shock factor of 1.5** the load in second gear is 7.8 kN, which is 1.2 times the static rating of the 6303. A short load of that size can leave small dents in the bearing's tracks and make it noisier.
- **Left case half.** The seat is 47 mm across and 14 mm deep. At least 4.9 mm of metal is left round it and 5.1 mm behind it (sampled in the model, [`bearingwall.txt`](../model/checks/results-294/bearingwall.txt)). The engine review measured 4.2 mm at the thinnest near the seat, in front of and below the shaft's axis, on a finer mesh.
- **Retaining plate of the output bearing.** It has three equal notches, because the wall round the wider seat passes through its edge. The ring is 5 mm wide at a notch and still covers the outer ring of the output bearing.
- **Sprocket guard screws.** Both change from M6 x 20 to M6 x 12, and their holes from 15.5 to 8 mm deep, so that the lower hole ends 4 mm before the level of the seat. The screws hold over 6 mm of thread.
- **Input shaft.** It does not change, because it comes from the original engine. As drawn, its end fills 12 of the bearing's 14 mm.
- **Oil.** With the whole engine drawn, the only way found out of the gearbox is its breather ([record](../model/checks/results-294/gearbox_flood.txt)). The check can miss openings under about 2 mm across.
- **Weight.** The engine is 0.06 kg heavier (measured in the model).

| Alternative | Why it was not chosen |
|---|---|
| Keep the 6203 | The margins in the table above |
| A roller bearing of the 6203's size, NUP 203 ECP, 14.3 kN static (documented, [SKF](https://uk.rs-online.com/web/p/roller-bearings/2101448)) | Its ribs should not carry the release's push while no radial load is on the bearing (recalled), and no other bearing holds the shaft against that push |

**Not settled.** The shoulder on the shaft that takes the push is drawn 20 mm across, which leaves a step of 1.5 mm round the 17 mm end. SKF asks for a wider shoulder for a 6303, about 22.6 mm (recalled). The original shaft has to be measured, and a hardened washer may be needed. The strength of the left case half was solved with the wider seat for the gearbox's left end wall only (D-63).

**Interface.** No frame mount, output shaft or port face moves.

Reversal: an original shaft whose end or shoulder does not suit the wider bearing.

## D-72 The inside of the oil pump, three strainers, and two oil jets for each piston, in the custom engine (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #296. Nothing has been built or tested. Sizes are chosen in drafting (assumed), and the figures are calculated from the drawn shapes or in [`tools/budgets`](../tools/budgets/results.md), unless marked. The description is in [`model/README.md`](../model/README.md#inside-of-the-oil-pump-strainers-and-piston-oil-jets-issue-296).

- **Two jets for each piston.** One stands on the inlet side of the cylinder's mouth and one on the exhaust side. With one jet on either side alone, the lowest fatigue factor in the piston's ring grooves stays near 1.25 to 1.28, against the target of 1.5. With both sides cooled at 3,100 W/(m² K) it rises to about 1.57 (calculated on a quick mesh, issue #250). The rod stops a single jet from reaching both sides.
- **Holes of 1.25 mm.** (Changed on 2026-12-25 for issue #312; the holes were 1.05 mm.) The first size gave the jets the whole pressure of the gallery. The way round the oil cooler and the drillings that lead to the jets take part of it away. So do the sprung balls in the jets' valves, even when they are open.
- **Less loss on the way to the jets.** (Changed on 2026-12-26 for issue #316.) The relief valve opens at 600 kPa in place of 500 (assumed). The two valves with a 2.1 mm way have a ball of 3.2 mm in place of 2.7, because the oil then loses less pressure as it holds the ball off. The pipe's seat ring has a 2.6 mm hole in place of 3. The way through each jet's shank is 2.5 mm in place of 2. No hole in the case changes. The table gives the result with the way round the cooler counted (calculated in `tools/budgets`, with assumed losses at the ends, balls and seats). The cooling is the mean over a disc of 20 mm radius (calculated with the published formulas of Liu and Lienhard for a free jet on a flat plate, and oil of 9 mm²/s).

| All calculated | Inlet jets, which share a valve | Front exhaust jet | Rear exhaust jet |
|---|---|---|---|
| At 9,000 rpm, 480 kPa in the gallery: pressure left, kPa | about 210 | about 320 | about 255 |
| Oil from each jet, l/min | 1.08 | 1.34 | 1.19 |
| Cooling, W/(m² K) | about 2,380 | about 2,820 | about 2,580 |
| The same before issue #316, W/(m² K) | about 2,020 | about 2,410 | about 2,200 |
| At 5,000 rpm, 300 kPa in the gallery: cooling, W/(m² K) | about 1,830 | about 2,170 | about 1,980 |

- **What the piston needs.** The piston of D-73 is solved for issue #250 with 2,130 W/(m² K) on the inlet side and 2,330 on the exhaust side. The jets should give that as long as the cooler's core takes less than about 80 kPa (calculated). The core that is drawn should take about 7 kPa, which the table counts (calculated from its [maker's graphs](https://www.s-v-c.co.uk/m/help_and_instructions/Setrab-ProLine-STD-performance-graphs.pdf), issue #327). With 2,160 and 2,360, the piston drawn before 2026-12-26 reached 1.55 in its ring grooves at 7,000 rpm and 1.35 at 9,000 rpm, against the target of 1.5 (calculated for issue #250 on one mesh). With a thicker wall behind the grooves and 2,130 and 2,330, the grooves reach 1.61 at 9,000 rpm (calculated for issue #250, where two meshes agree within 2%).
- **Why the holes are not larger.** Larger holes would need more oil, and the pump's crank chamber set has little width to spare. It needs 7.4 of its 7.8 mm (calculated).
- **Why the inlet valve is not longer.** A 4 mm ball would lose still less pressure, but its hole would leave only 0.7 mm of metal in the left case half (measured in the model).
- **Oil left for the bearings.** At a hot idle the jets' valves are shut, so the bearings get what they got without the jets. At 9,000 rpm the gallery holds about 479 kPa. Behind the left main bearing's shell about 434 kPa is left, because the oil for three of the jets and for the rear cylinder head passes there (calculated, `tools/budgets`).
- **Balls and springs of the valves.** The ball in the pipe's valve is 4 mm across. The springs are of 0.22 and 0.3 mm wire and fit the room that is drawn (calculated in `tools/budgets`; neither balls nor springs are drawn). In the pipe's hollow screw the seat is a ring of its own, because the ball and spring have to go in through the nose. In the other two valves the spring's last coil springs out into a groove, which holds it (sizes assumed).
- **Where the oil comes from.** The two inlet jets take it from the rear cylinder head's drilling, and the front exhaust jet from the front head's drilling. A steel pipe in the alternator chest brings it to the rear exhaust jet, because a drilling would cut into the bearing wall. Three sprung valves shut the jets below 200 kPa (assumed), so that the bearings keep their oil at idle.
- **Pump rotors are made parts.** The inner rotors have four lobes and the outer ones five. They sweep 0.369 cm³ a turn for each mm of width. They are 4.8 mm wide for the feed, 7.8 mm for the crank chamber and 3.9 mm for each side chest. No published rotor set fits: the widths of the sets found differ, or the sets are 12 to 22 mm too wide for the case (documented, [comparison on issue #296](https://github.com/rjbarbour/aprilia-450/issues/296)).
- **Plates.** Three steel plates, 2.2 mm thick, part the sets. Each stands on three feet, so that the oil's pressure cannot push it against the rotors. Each set has 0.04 mm of room endways (assumed).
- **Strainers.** One stands over each of the three places that the scavenge rotors draw from. Their holes are 1.5 to 2.5 mm across.

| Alternative | Why it was not chosen |
|---|---|
| One jet for each piston, with a hole of 1.2 or 1.5 mm | It wets one side of the crown only, and the ring grooves stay near 1.28 |
| A second hole in the same jet, aimed at the exhaust side | The rod is in the way for most of the turn |
| Four holes of 0.85 mm, which need no more oil than two of 1.2 mm | They cool with about 2,000 W/(m² K), and the ring grooves would reach about 1.4 |
| Bought rotors | None of the published sets has the widths, and a bought set needs a longer pump than the case can hold |

**Interface.** No frame mount, output shaft or port face moves.

**Not settled.** The pressure that the drillings and valves take away rests on assumed loss factors, and no valve has been measured. The jets are held by a bond and by staking, and a jet that came loose would fall into the crank chamber. The oil's cooling of the crown is calculated for a flat plate, and a piston that moves may be cooled less or more. The factor in the ring grooves follows this cooling closely. At 9,000 rpm it was 1.53 with 2,650 W/(m² K) on both sides, against 1.35 with 2,160 and 2,360 (calculated, issue #250). A smaller hole, or a jet on one side only, should therefore be expected to lower it further. The ways between the pump's body and its pocket are closed only by a gap of 0.05 mm and sealing compound.

Reversal: a piston that is measured to run cool enough without the exhaust jets, a jet that loosens in a test, or bought rotors that fit.

## D-73 Rounded pin bosses, opened pin bores, a thicker ring belt and narrower rings for the custom engine's piston (2026-12-25, changed 2026-12-26)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #250. Nothing has been built or tested. The stresses, factors, temperatures and pressures are calculated and are in [`piston_pin.txt`](../model/checks/results-1798161279-c80a/piston_pin.txt), unless marked. The sizes of the parts are chosen in drafting (assumed) and defined in [`piston.part.txt`](../model/source/piston.part.txt), [`piston_ring.part.txt`](../model/source/piston_ring.part.txt) and [`small_end_bush.part.txt`](../model/source/small_end_bush.part.txt).

**Result.** Every place meets the target factor of 1.5 on the average cycle at 5,000, 7,000 and 9,000 rpm when two oil jets cool the crown of each piston, one on each side of the pin (D-72). Without the jets the roots of the ring grooves reach only 1.33 at 9,000 rpm, so the piston depends on oil reaching both sides of the crown.

**What changed on 26 December.** The piston of 25 December does not meet the target. Its figure of 1.51 rested on a cooling of 2,650 W/(m² K), which left out the pressure that the oil loses in the jets' valves and drillings (#312). With the corrected cooling its ring grooves reach 1.35 at 9,000 rpm. The wall behind the grooves is therefore 1 mm thicker, and the two compression rings are 0.3 mm narrower.

| Place, average cycle, target 1.5 | 9,000 rpm, first and finer mesh | 7,000 rpm, first and finer mesh | 5,000 rpm | 9,000 rpm, no jets |
|---|---|---|---|---|
| Roots of the ring grooves | 1.61, 1.63 | 1.82, 1.84 | 2.15 | 1.33, **missed** |
| Pin bores | 1.58, 1.57 | 1.58, 1.57 | 1.67 | 1.50 |
| Everything else: crown, bosses, skirt | 1.85, 1.83 | 1.97, 1.91 | 2.18 | 1.66 |
| Gudgeon pin, on a recalled strength | 1.73, 1.73 | 1.72, 1.72 | 1.79 | 1.73 |
| Temperature at the crown's centre | 296 °C | 275 °C | 255 °C | 319 °C |

Just after a gear change the piston can still have its 9,000 rpm temperature when it takes the push of 7,000 rpm. The pin bores are then at 1.49 and the ring grooves at 1.60. This lasts only until the piston cools, so it is not counted as running that must meet the target.

- **Alloy.** The piston stays in forged 2618. Its hot fatigue strength now has sources: at 10 million cycles 116 MPa at 200 °C, 95 at 250 and 63 at 300 (documented, read from figure 12 of [Han and others, 2026](https://doi.org/10.1002/adem.202503187)), and at 100 million cycles 82 MPa at 200 °C and 49 at 315 (documented, [Giacopini and others, 2015](https://iris.unimo.it/retrieve/e31e1250-9de7-987f-e053-3705fe0a095a/Manuscript_Rev2.pdf)). No equal data was found for 4032, so it is not chosen.
- **Fault.** The earlier piston had a rounded root on the right boss and a sharp one on the left. The inner edges of its pin bores, its circlip grooves and its ring grooves were sharp too, so no stress there could settle.
- **Bosses and bores.** Both bosses have the same radii: 4.5 mm where they meet the crown on the inside, 3 mm on the outside and 5 mm at the panels. The circlip grooves are round. Each pin bore opens towards its ends, by 0.015 mm on the radius at the inner end and 0.011 mm at the end of the pin, because the loaded pin bends. The bore should be made to within 0.004 mm of that shape (assumed).
- **Rings and grooves.** The two compression rings are 2.3 mm wide on the radius instead of 2.9. The gas presses the top ring down on the land below it, and the land bends about the root of the groove. A narrower ring makes that lever shorter. The two upper grooves are 3.0 mm deep instead of 3.5, and their roots are fully round, with a radius of 0.5 mm. The land under the top ring is 3.4 mm thick instead of 3.0, so the second ring sits 0.4 mm lower. The wall of the ring belt is 7.5 mm thick instead of 6.5, which lowers the steady stress from uneven heat at the root of the top groove from 50 to 37 MPa (quick mesh). The oil ring's groove has a radius of 0.4 mm. Each radius starts 0.23 mm behind its ring. A ring maker lists 1.0 mm rings of 2.3 mm for a 75 mm bore (documented, [RIK ring size list, volume 22](https://www.daitomoparts.com/CostaRica/img/catalogos/Rik/Lista%20de%20Medidas%20Anillos%20RIK%20(Ring%20Size%20List)%20Vol.22.pdf)). None was found listed for 76 mm, so the rings may have to be made to order.
- **Skirt.** The corner where the skirt's side cut meets the ring belt has a radius of 3 mm. It was drawn sharp and reached 1.42 when the piston is pulled down at 9,000 rpm.
- **Small-end bush.** Its bore opens towards each end by 0.016 mm on the radius. The pin's highest pressure on the bush falls from about 440 to about 170 MPa.
- **Mass.** The piston weighs 233 g, 4.5 g more than on 25 December and 8.8 g more than before this decision. Its two compression rings weigh about 1 g less together than on 25 December (measured in the model). The crank's plugs are unchanged. They now give 97% of the best counterweight instead of 98%, and the largest unbalanced force at 9,000 rpm rises from 4.2 to 4.3 kN. The lighter rod caps of D-60 (#317) then bring it back to 98%, still at 4.3 kN. The pull on the rod at top dead centre rises by 0.6%, to 16.1 kN ([`tools/cranktrain`](../tools/cranktrain/results.md)).
- **Method.** The pin, the bosses and the small end are solved in contact, at the temperatures of full throttle. Each speed takes its own gas heat, at the upper estimate of the torque.
- **Heat.** The heat that each face takes up or gives off is taken from two published piston models, without adjustment, and the burning gas heats the crown alone. Without a jet, at 9,000 rpm and 42 N m, the piston of 25 December came out at 309 °C at the crown's centre and 235 °C above the pin. Both lie inside the ranges documented for car engines with port injection, 270 to 310 °C and 200 to 250 °C ([DieselNet](https://dieselnet.com/tech/combustion_piston-cool.php)). An earlier version of this sum also heated the side of the crown and the top groove with the burning gas. It gave 1.45 at the crown and 1.15 in the grooves of the wider rings.

**What the groove figure depends on.**

1. Each piston has two jets (D-72). The rear piston gets the least oil. Its jets are taken to cool the crown's underside between the bosses at 2,130 W/(m² K) on the inlet side and 2,330 on the exhaust side at 7,000 and 9,000 rpm, and at 1,650 and 1,790 at 5,000 rpm (calculated for issue #312, with assumed loss factors). Splashed oil cools the rest at 1,000 (documented for a petrol engine). At 2,370 and 2,560 the grooves reach 1.67 at 9,000 rpm. The oil cooler's core must not take more than about 80 kPa, or the jets give less than this (calculated for issue #316).
2. One jet on one side is not enough. On an earlier shape the grooves reached only 1.28 even at 3,100, because the other side stays hot.
3. Part of the stress in the grooves is steady and comes from uneven heat. Hot aluminium creeps, so this part fades. On published creep tests of the alloy at 230 °C ([data](https://doi.org/10.5281/zenodo.15864549)), the factor of 1.61 becomes about 1.8 after 15 hours at full throttle, which is about what 500 hours of riding contain ([`fade.py`](../tools/strength/piston/fade.py)). The table does not count this gain.

**Strongest single cycles at 7,000 rpm.** The factors are 1.62 in the grooves, 1.61 at the crown, bosses and skirt, 1.05 in the bores and 1.46 in the pin.

**Life.** The strength at 10 million cycles is used, because the engine needs about 3.4 million cycles at full throttle in 500 hours (calculated from the share in section 2 of the design basis). On the strength at 100 million cycles the factors at 9,000 rpm are 1.39 in the grooves, 1.31 at the crown, bosses and skirt and 1.12 in the bores.

| Alternative | Why it was not chosen |
|---|---|
| Rings of 2.6 mm with the wall of 7.5 mm | The grooves reach 1.50 at 9,000 rpm on a quick mesh, which leaves no margin for less oil |
| Rings of 2.3 mm with the wall of 6.5 mm | 1.45 on a quick mesh |
| A wall of 8 mm with rings of 2.6 mm | 1.50 on a quick mesh, for 2 g more |
| A thicker land under the top ring, 3.8 mm | No gain at 9,000 rpm on a quick mesh |
| A longer valve for the inlet jets | The present piston would reach only 1.40, and the valve would leave 0.7 mm of metal in the left case half (measured in the model, issue #316) |
| A powder alloy such as DISPAL S232 | It is stronger at 200 °C and expands less ([data sheet](https://www.granges.com/globalassets/09.-kampanjer/04.-granges-powder-metallurgy/03.-portfolio/granges_dispal-s232.pdf)), but no fatigue strength was found for it at 200 to 300 °C, and it stretches only 1% before it breaks when cold |
| A larger radius under the crown, 6 mm | It added 1.3 g and did not raise the factor in the grooves |
| Bores opened by 0.025 mm at the inner end | The pin then pressed on a shorter length, and the factor in the bores fell to 1.15 |

**Not covered.** The side force on the skirt, the stress of warming up and cooling down, and the oil film in the bores. How well a narrower ring seals has not been worked out. A ring of 2.3 mm is about half as stiff as one of 2.9 mm, so it needs a wider free gap to press as hard on the cylinder (calculated from the cube of the width). No piston or ring maker has been asked.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a piston maker's own shape and strengths; a measured crown temperature above 315 °C; no room or oil for jets on both sides; or no maker for a 76 mm ring of 2.3 mm.

## D-74 A short stator with 18 coils, and N38EH magnets, for the custom engine's alternator (2026-12-26)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #286. It settles what D-52 left open about the alternator. It rests on published data only, because the owner decided on 2026-12-25 that no maker is to be asked. Nothing has been built or tested. Figures are calculated in [`tools/alternator`](../tools/alternator/results.md) unless marked.

- **Stator made to order.** No published stator was found with sizes that fit this rotor and an output. The stator is therefore specified: a core of 0.35 mm electrical sheet, 91 mm outside, 40 mm in the bore and 14 mm long, with 18 teeth. Each tooth carries 11 turns of 1.12 mm copper wire of class 220. Every third coil belongs to the same phase, the six coils of a phase are in series, and the three phases are joined in star. These sizes are chosen.
- **Output.** At idle, 1,900 rpm, it can give 360 W (247 to 516) against a load of 195 W (134 to 267). At 9,000 rpm it can give more than the highest load, 360 W. The loads are assumed ([`tools/budgets`](../tools/budgets/results.md)). The output at idle sets the size, so the 300 W target of D-52 is replaced by the loads themselves.
- **Series regulator.** The regulator has to open the circuit when the battery needs no charge. The usual kind shorts the winding instead, and would keep 75 A in each phase and give 1,535 W of heat in the copper. With a series regulator and the middle load, the copper gives 86 W and the core 74 W at 9,000 rpm. The regulator itself is not chosen here.
- **Magnets.** Twelve arc magnets of Arnold N38EH or its equal, north and south in turn. The grade is for use up to 200 °C (documented, [data sheet](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N38EH-151021.pdf)). With the winding shorted by a fault, the field against them is 481 kA/m at 180 °C, and they bear 592 kA/m.
- **Holding the magnets.** At 9,000 rpm the magnets press outwards on the rotor's steel shell with 0.97 MPa, and the shell is meant to hold them in. The glue is meant to hold them against the pull of the core and the shaking of the crank, 0.28 MPa together. A magnet epoxy such as Permabond ES5516 carries 8 MPa in shear at 180 °C (documented, [data sheet](https://tewipack.de/fileadmin/website/unternehmen/news/2025/2025-04-24-permabond-ES5516-magnetklebstoff/permabond-ES5516-flyer-2025-EN.pdf)). Its strength after long use in hot oil was not found.
- **Magnets turned by 10 degrees.** The gaps between the magnets now lie under the rotor's teeth. The magnets' field through the shell then changes the crank position sensor's signal by 4% from tooth to tooth. As drawn before, it weakened every second tooth's signal by 19%.
- **Sensor at cranking speed.** With the starter of D-75, the peak voltage is estimated at 0.11 to 0.22 V at 195 rpm, the slowest speed calculated for a warm engine. A cold engine is calculated to stop for a moment at the first compressions, and the sensor gives no voltage while the crank stands still. If the motor gives all of its 480 W, a cold engine keeps turning at 70 rpm or more, and the peak would be 0.04 to 0.08 V. The estimate assumes the sensor's magnet and its number of turns, which Bosch does not publish.
- **Alternator cover.** The three pads for the stator are 4 mm longer and the ring that centres it reaches 4.5 mm further in. The screws are M5 x 16 instead of M5 x 25, with 7.5 mm of thread in the pad.
- **Weight.** The engine is 0.29 kg lighter, at 40.07 kg (measured in the model). The rotor's inertia rises by about 5 kg mm², from 2,007, because the magnets' published density is slightly higher than the one drawn before.

| Alternative | Why it was not chosen |
|---|---|
| Keep the 24 mm stator | It weighs 0.29 kg more, and the loads do not need it |
| 14 turns, or a longer core | The charge begins at a lower speed, but the copper gives more heat for the same load at speed |
| A shorter core of 10 to 12 mm | In the first estimate the output at idle fell close to the load, or below it with few turns |
| Samarium-cobalt magnets | They bear more heat, up to 350 °C (documented, [Arnold Recoma](https://www.arnoldmagnetics.com/wp-content/uploads/2017/10/Recoma-Combined-160301.pdf)), but are about 9% denser (documented). N38EH bears the field here with a margin at 180 °C, so the change is not needed |

**Not settled.** The winding would run 32 to 97 K above the oil at 9,000 rpm with the middle load, on an assumed heat transfer to oil spray. The cover's natural frequency has not been calculated again. It should rise, because the stator weighs less. The current in the wire is high, about 18 A/mm² at 9,000 rpm with the middle load, so the oil that reaches the coils has to be checked on a running engine. The output is solved in one plane, without the field at the ends of the core. The sensor has to be tried with this rotor and the chosen ignition unit.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a measured charge at idle below the load; a winding that runs above its class of 220 °C; or a published stator that fits this rotor and gives the loads. The version to go back to is `1798177608-8e28`.

## D-75 Gears of 34 to 1 and a listed clutch size for the custom engine's starter (2026-12-26)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #209. Nothing has been built or tested. Torques, speeds and stresses are calculated, in [`cranking.txt`](../model/checks/results-209/cranking.txt) and [`starter_gears.txt`](../model/checks/results-209/starter_gears.txt), unless marked. Tooth counts and sizes are chosen in drafting and defined in the starter's part files.

**Result.** With the new gears, a 480 W motor is calculated to turn a cold engine. The crank stops for a moment at the first compressions and goes on when gas has leaked past the piston rings. Two turns then take up to 2.0 s. With the old gears of 24.1 to 1 the same motor is calculated never to turn it. This corrects a fault. It does not make the engine lighter.

| Motor and gears | Torque at the crank with the motor held still | Warm, 5 N m of drag | Cold, 14 N m of drag |
|---|---|---|---|
| 480 W, 34.2 to 1, new | 25 N m | 195 rpm | stops for a moment, two turns in 2.0 s |
| The same, if the motor gives all of its 480 W | 33 N m | 251 rpm | 70 rpm, two turns in 0.6 s |
| 480 W, 24.1 to 1, old gears | 17 N m | 158 rpm | never turns over |
| 600 W, 24.1 to 1, old gears | 22 N m | 258 rpm | stops for a moment, two turns in 3.8 s |

- **Power.** 480 W is what the original engine's starter gives (documented, reference data section 2), and what the Yamaha WR450F's gives (documented, [its service manual](https://www.manualslib.mx/manual/79904/Yamaha-Wr450fr.html?page=107)). No maker's curve was found for either. The curve here is scaled from a published 0.25 kW motorcycle starter, whose lowest promised figures give 74% of the power on its label ([data](http://vps2.allproducts.com/traffic/gallon/10-gy-801.html)). The row with all of the 480 W shows how much depends on this.
- **Gears.** The motor's pinion has 9 teeth instead of 12. The single idler has 45 instead of 42. The double idler has 57 and 10 instead of 60 and 11, and the clutch gear has 54 instead of 53. No shaft moves. The small gears are made larger and their partners smaller by the same amount, 0.3 of a module in the first stage and 0.4 in the second, so that the small teeth are not cut away at the root. The tips of the 45-tooth gear are 0.2 mm short, because full tips would reach past the end of the pinion's flanks.
- **Comparison with other engines.** Honda's parts lists give tooth counts that multiply to 27 to 1 for both the CRF450X of 2006 ([list](https://www.partzilla.com/catalog/honda/motorcycle/2006/crf450x-a-crf450x/starting-clutch)) and the CRF450R of 2020 ([list](https://www.partzilla.com/catalog/honda/motorcycle/2020/crf450r/starting-clutch)), if their motors have 9 teeth (inferred). The original Aprilia's later gears, 9/55, 22 and 52, would give 35 to 1 with a 9-tooth motor (inferred).
- **Clutch.** The sprag cage is 13 mm wide instead of 10. GMN lists this size, FE 8038 Z 13, for the same two tracks at 333 N m ([catalogue](https://www.ahrinternational.com/PDF_catalogues/GMN/Freilaeufe_Klemmkoerper400-8000_eng.pdf), documented), and lists none narrower in the series without a speed limit. To make room, the web of the clutch gear is 2 mm thick instead of 3, and the clutch ring is 1 mm longer.
- **Strength.** At 480 W the motor puts at most 45 N m on the clutch. The highest stress at a tooth's root is then 495 MPa, in the 10-tooth gear, against 860 for long life in case-hardened steel (recalled).
- **Thin rim, open.** Only 1.7 mm of metal lies between the roots of the 10-tooth gear and its 9 mm bore. ISO 6336 can raise the stress of so thin a rim by up to about 2.4 times, which would make 495 MPa about 1,180 (calculated in the review for #186). The pin in the bore and the large gear beside it should hold the rim, so the true figure is probably lower. A starter gear also turns for only a few seconds at a time. This gear should be made in one piece with its shaft, or a torque limiter added, before the drive is built.
- **Early firing.** If a cylinder fires early at 40 bar (assumed) and turns the crank backwards, about 122 N m passes through the clutch. That is 2.7 times less than its rating. The same gear then has about 1,350 MPa at its root, before the effect of its thin rim. Suzuki fits its RMX450Z with a torque limiter that slips at 9 to 24 N m (documented, its service manual). No limiter is drawn here.

**The motor itself is still a stand-in.** The WR450F motor is the first choice, because its power, 9 teeth, direction of turning and mass of 0.78 to 0.81 kg are published ([first seller](https://www.oro2u.com/starter-motor-wr450f-wrf-5tj-81890-00-00-5tj-81890-20-00-smu0349), [second](https://www.oro2u.com/starter-motor-wr450f-wrf-5tj-81890-00-00-5tj-81890-20-smu0349)). It turns clockwise (documented). Seen from the pinion, that is the way this engine needs (inferred from the gears). It does not fit yet:

1. It is 147 mm long over all (documented). The stand-in is 108 mm. The end of the real motor would meet the oil cooler's second boss on the right case half.
2. Its nose is 29.8 mm across and 16.3 mm long (documented). The hole in the left case half is 26.1 mm, and the gears stand 12.5 mm from the case's face.
3. The width of its body and the places of its two holes were not found in published data. They have to be measured on a motor.

| Alternative | Why it was not chosen |
|---|---|
| 30.5 to 1, keeping the clutch gear | The cold engine then takes up to 3.8 s for two turns, close to the original's limit of 6 s of cranking (documented, technical note 027-2006) |
| 42 to 1 | It turns a cold engine without a long stop, but needs another pair of gears or larger ones that touch the crank. The warm engine turns slightly slower |
| A 600 W motor on the old gears | It is likely to be heavier (assumed), and on a cold engine it is calculated to do worse than 480 W on the new gears |
| The KTM 450's motor | It turns the other way (documented, [seller](https://www.dbelectrical.com/products/new-starter-for-ktm-450-500-motorcycle-exc-smr-sxf-sx-f-xcf-xc-f-xcw-xc-w.html)) |

**Not covered.** The drag of a cold engine is assumed, and it decides the result: at 18 N m the motor with 74% of its power never turns the engine. The battery's own drop in voltage beyond the published curve, and whether the engine fires at 40 to 80 rpm over top dead centre, have not been worked out. With one decompressor stuck, a warm engine is calculated to stop for a moment and go on.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a measured cold drag above 14 N m; a measured motor curve below the one used here; or a donor engine whose complete starter drive fits.

## D-76 The original's own ignition coils, and the tools for the rear spark plug, for the custom engine (2026-12-26)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #304. It completes D-70. Nothing has been bought, built or tested. The lengths and gaps below are calculated with [`plugroom.py`](../model/checks/plugroom.py) from the engine's model and the [bike mock-up](https://claude.ai/artifact/Xs11AvuifEYYvqntD454jF), version 1798243316-312f. The full output is in [`plugroom.txt`](../model/checks/results-304/plugroom.txt).

**Coils.** The engine uses two of the original motorcycle's coils, Aprilia AP9100429, in the original's place.

- The 2006-2007 parts catalogue lists two of them for every RXV and SXV 450 (documented, drawing 28.32, page 71, in [`MANIFEST.md`](../MANIFEST.md)). A dealer listed the coil at 127.38 euros with 3 to 6 days to supply ([OEM Motorparts](https://www.oemmotorparts.com/en/model/aprilia/sxv-450-550-2009-2011/2009/drawing/electrical-system-i), read 2026-12-26).
- They suit the original's control unit, which is made to drive them. Their primary winding has 3.5 Ω ± 15% and their secondary 20.1 kΩ ± 15% at 20 °C (documented, [reference data, section 15](reference/engine-reference-data.md)). The custom engine's control unit is not chosen. Another unit has to be able to drive a coil of that resistance.
- Each coil is held by two M6 x 16 screws, one coil on each side of the bracket that carries the control unit and the voltage regulator (documented, the same catalogue drawing). The coils therefore need no new place on the frame.
- The coil's place in the mock-up is about 306 mm in front of the crank and 363 mm above it. It is scaled from the side view on page 63 of Aprilia's technical course and is good to about 40 mm (estimated). The distance of 60 mm from the bike's centre plane is assumed.

**Leads.**

| Lead | Length from inside the cap to the coil | Least gap to anything but an exhaust pipe | Gap to an exhaust pipe |
|---|---|---|---|
| Front | about 290 mm to either side | 12 mm, to the oil tank | 98 mm |
| Rear | about 650 mm to the right side and 700 mm to the left | 10 mm, to the valve cover or an upper rail of the frame | 73 mm |

The rear lead passes beside the rear cylinder and runs forward along an upper rail of the frame. The routes bend no more tightly than about 28 mm once past the turn over the tube. They are the shortest that were found, so a real lead needs some more length.

**If the lead of the Aprilia coil is too short.** The catalogue draws the lead as part of the coil, and no source gives its length. The alternative is the Dynatek miniature coil with one outlet and 3 Ω, about 107 x 58 x 41 mm with slots for screws 73 to 88 mm apart (documented, [Moto Superstore](https://motosuperstore.co.uk/products/single-tower-dyna-miniature-coil-12v-3-ohm)). Its lead is separate, so it can have any length. Its 3.0 Ω is just inside the original's range of 2.98 to 4.03 Ω (calculated). It would need a bracket.

**Tools for the rear plug.** The frame's upper cross piece stands 58 mm above the tube's mouth, so a longer tool goes in only when it is tilted.

1. Socket: Koken 3300C-14, 14 mm hexagon, 3/8 inch drive, 19 mm across and 70 mm long, with a spring clip that holds the plug (documented, [Koken USA](https://kokenusa.com/products/spark-plug-socket-with-clip-3-8sq-dr-14mm)). It has 0.5 mm of room all round in the 20 mm tube (calculated). It comes out past the cross piece when it is tilted, also with the plug in it.
2. Extension bar: Koken 3760-50, 18 mm across and 50 mm long (documented, [Koken USA](https://kokenusa.com/products/extension-bar-3-8sq-dr-50mm)). The socket goes in first and the bar after it. To take the plug out, lift the bar until the socket's top stands about 14 mm above the tube, hold the socket and take the bar off, then tilt the socket out.
3. Ratchet: the handle is free only while its centre line is 18 to 30 mm above the tube's mouth, and only towards the inlet side, where it can swing about 35 degrees. The end of the bar is 8.5 mm above the mouth, if the bar's square stands 10.5 mm deep in the socket (assumed). The handle's centre line must therefore be about 10 to 21 mm above the bar's end. No published drawing was found that gives this height for a ratchet.
4. The fuel tank and the air box have to come off first. Room for a hand has not been checked.

| Alternative | Why it was not chosen |
|---|---|
| The Motion Pro socket of 19.25 mm named in D-46 | It also comes out, but it leaves 0.37 mm all round instead of 0.5, and its length is not published |
| A plug socket with a built-in joint, Koken 3340C-14, 88 mm long ([Koken USA](https://kokenusa.com/products/universal-spark-plug-socket-3-8sq-dr-14mm)) | Held straight, no way out was found past 71 mm of lift. With its joint bent it was not tried |
| A shorter cap, or a tube at another angle | The named tools fit, so the parts can stay as they are |
| Ignitech's coil IC-TCI-S, 3.3 Ω ([Ignitech](https://ignitech.cz/en/vyrobky/accessories/ic/ic.htm)) | Its lead is fixed and 450 mm long (documented), which is too short for the rear cylinder |

**What this rests on.** The mock-up's cross piece is traced from a scan of an SXV 450 frame. The shock's shape is a guess, and the wiring, hoses of the brakes and the control cables are not in the mock-up. Check the room on the RXV 450 before the tools are bought.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: an original lead that is shorter than the route; a control unit that cannot drive these coils; or a cross piece that stands closer to the tube on the RXV 450.
