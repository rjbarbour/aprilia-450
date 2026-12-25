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
- **Breather valve.** A 12 mm passage leads from the crank chamber to the hollow between the cylinders, where a bought-in reed valve lets gas out and is meant to stop it returning. A new union on the front slope of the roof takes a hose to the oil tank. The calculated chamber pressure is then about 0.76 to 1.01 bar, and the pistons lose 2 to 4 W pumping gas instead of 60 to 110 W (same source). The gearbox keeps the breather of D-11 and is now separate from the crank chamber.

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
- **Drains.** Each cam box drains to its chain tunnel. The two side chests are joined by a drilling and emptied by a second pair of scavenge rotors, so that the crankcase breather valve of D-20 is not bypassed. This settles the first open point of D-20.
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

- **Bearing beside the sprocket.** A cylindrical roller bearing, SKF NUP 205 ECP, takes the place of the ball bearing of the same size (25 x 52 x 15). Its static rating is 27 kN (documented, [RS 2101450](https://uk.rs-online.com/web/p/roller-bearings/2101450)) against 11.3 kN in the hardest first-gear pull (calculated, `tools/duty`). The ball bearing's is 7.8 kN. The type with ribs on both sides (NUP) was chosen because this bearing also holds the shaft endways.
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
- **Rod bolts.** 32.3 kN of preload, which is 75% of the yield strength of a 12.9 class bolt (recalled), set by the bolt's stretch of 0.075 mm. (D-60 keeps the preload and changes the bolt and its stretch.)

**Interface.** No frame mount, output shaft or port face changes.

Reversal: a supplier's price or fatigue figure that rules out the plugs or the nitrided steel; a plug that cannot be held against moving endways; or an alternator whose rotor or nut cannot meet the figures above. The 3D Builds version to go back to is `1798088480-efc2`; the change was saved in `1798089238-b311`.

## D-36 Water pump with its own bearings and seals, and a filter bypass, in the custom engine (2026-12-24)

Drafting choices made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #13. Nothing has been built.

- **Water pump.** The body carries its own shaft in two 61900 ball bearings (10 x 22 x 6), with a 28 mm impeller, one seal for the coolant, one for the oil and an open drain between them. The original has a documented fault at this seal (bulletin 2006-Q04). A leak from either seal is meant to show below the pump before one fluid reaches the other. Five M5 screws hold the pump to the alternator cover.
- **Filter bypass.** A valve in the outer end of the filter element opens at 100 kPa (proposed), so that a blocked element should not stop the oil to the bearings. Its 6 mm port is larger than the 5.1 mm that the flow needs (calculated, [`tools/budgets`](../tools/budgets/results.md)).
- **Not drawn yet.** The relief valve should spill into the pump's inlet and not into the clutch chest, and the oil pump's body has to grow. The reasons and figures are in `tools/budgets/results.md`.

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

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #249. It replaces the round pocket and the factors of D-48. Nothing has been built or tested. The figures are calculated and are in [`head_strength.txt`](../model/checks/results-1798156838-e9d7/head_strength.txt).

- **Fault.** The upper edge of the coolant space over the exhaust ports was drawn sharp. The review on issue #249 meshed it finely and found factors of 0.90 to 1.23 against a target of 1.5, still falling as the mesh got finer. The mesh behind D-48 was too coarse there. The same kind of fault was then found on the other side of that wall: the two walls that carry the camshaft stand on the cam box floor with square ends, and a 1.0 mm mesh gave 0.82 to 0.97 there. With those two corrected, a fine mesh of the exhaust outlet gave 1.40 to 1.50 at three sharp corners: on both sides where the outlet meets the outer wall, and beside the lower screw lug of the exhaust pipe.
- **Coolant space.** Its whole upper edge now has a 4 mm radius. The posts round the spark plug and the exhaust valve guides have 1.5 mm where they meet the roof, and the guides' posts have 1.5 mm at the foot. The back wall stands 1 to 2 mm further out, so that the coolant drilling opens in the flat roof, and has a 2 mm radius at its foot. This replaces the pocket. The least metal between the coolant and the exhaust ports stays 4.1 mm.
- **Camshaft walls.** The ends of both walls are round, and a 6 mm radius joins them to the floor.
- **Exhaust outlet.** The tube round the port is 48 mm across instead of 42.2, and has a 4 mm radius where it meets the outer wall. The corners beside the two screw lugs have radii of 2 to 4 mm. The socket, the screw faces and the screw holes stay where they were.
- **Result.** The lowest fatigue factor is 1.56 at 9,000 rpm and full throttle, and 1.61 with all metal at 100 °C, with the bending strengths of D-48. Two meshes agree: 1.57 and 1.61 with the edges of the coolant space at 1.0 mm, the gasket face at 1.3 mm and the outlet at 1.2 mm, and 1.56 and 1.61 with them at 0.65, 1.0 and 0.9 mm. The lowest place is now the edge of the combustion chamber. The edges above the coolant space were meshed at 1.6 mm in a third run and gave no lower factor.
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

**Not settled.** The stator, the grade and glue of the magnets, and their electrical output are not chosen or calculated. The target is 300 W (assumed), against 350 W for the original's generator (documented). It covers the middle estimate of the load at speed, 259 W, but not the highest, 360 W ([`tools/budgets`](../tools/budgets/results.md)). A sample joint still has to be twisted to 450 N m at working temperature, as D-45 proposed. The sensor has to be tried with this toothed rotor and these magnets, at cranking speed as well. The alternator cover's natural frequency was not calculated again with its two bosses.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a sample joint that slips below 450 N m; a stator and magnets that cannot give 300 W in this space; or a sensor signal that the ignition unit cannot read. The version to go back to is `1798156838-e9d7`.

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

## D-60 A rod bolt that can be bought, pins for the rod cap and a deeper groove in the custom engine's cases (2026-12-25)

Drafting choices made by Claude, not by the owner, for issue #259. They complete the rod items of D-35. Nothing has been bought or built. The sources are in [rod bolts](reference/rod-bolts.md).

- **Bolt.** The rods use CP-Carrillo's M8 x 1 bolt BLT-CARR8M-1, 33.0 mm long under the head (documented). Its head is 6.73 mm high (documented), and the head drawn before was 5 mm. No bolt on sale was found with a head that low. The head is drawn 12 mm across, scaled from a photograph (assumed).
- **Pins.** Two pins in each joint, 2.5 mm across, are meant to locate the cap. Their diameter is chosen in drafting to fit the metal beside each bolt hole (assumed), and no load on them has been worked out. The bought bolt has a necked shank, so it cannot locate the cap.
- **Groove in the cases.** The groove that the bolt heads run in is now 64.1 mm in radius (was 62.5), except beside the gearbox, where the wall behind it is thinnest. The nearest bolt head comes 1.85 mm from a case over a crank turn (calculated, [record](../model/checks/results-1798156838-e9d7/rodsweep.txt)); 1.5 mm is wanted (assumed). A head 13 mm across would leave 1.49 mm ([record](../model/checks/results-1798156838-e9d7/boltreach.txt)).
- **Preload.** It stays at 32.3 kN. This bolt is then about 0.093 mm longer (calculated, with an assumed neck). The maker's own stretch of 0.127 to 0.152 mm is for steel rods and must not be used: it would load the titanium under the head to about its yield strength (calculated).
- **Strength.** The bolt's lowest fatigue factor is 2.0 at 9,000 rpm and 1.6 at 9,900 rpm (calculated by hand, strengths mostly recalled, [record](../model/checks/results-1798156838-e9d7/rod_bolts.txt)). The old bolt gave 1.7 and 1.4. With the rod and cap taken as one piece, the lowest factor is 2.03 in the strongest cycles, against 2.04 before ([record](../model/checks/results-1798156838-e9d7/rod_fatigue.txt)).
- **Bolt pocket.** The pocket for each bolt head is 16 mm across (was 15), with a 1.5 mm radius where it meets the seat. A solve of the rod and cap as two parts, with the bolts' preload, gives a lowest factor there of 1.56 on one mesh and 1.57 on a finer one, at 9,000 rpm on the upper torque estimate (calculated, [record](../model/checks/results-1798161279-c80a/rod_joint.txt)). A bolt head 13 mm across would bring it down to 1.51 (calculated with the stiffer shank of the earlier bolt). A 1 mm radius under that head gave 1.21 to 1.29, below the target of 1.5.
- **Coating.** D-35 allows sprayed molybdenum or chromium nitride on the rods' side faces. Both are in use on titanium motorcycle rods (documented).

| Alternative | Why it was not chosen |
|---|---|
| An ARP M8 bolt with a 12-point head | Its head is 7.4 mm high on a 15 mm collar (documented), so it needs a deeper groove and a wider pocket in the cap |
| A bolt made with a 5 mm head | It avoids the deeper groove, but it is a special part in the most heavily loaded joint |
| A sleeve round each bolt in place of the pins | It needs a larger hole in the 2.5 mm wall between the bolt and the bearing's bore |

**Limits.** The bolt's neck, thread length and head diameter are not published. Measure one bolt before the rods are made. The thread in the titanium has not been worked out: its stress needs the thread's real shape and the load on each turn (#303). The pins' fits are not chosen, and the load that slides the cap along the joint has not been worked out.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a measured bolt whose head is wider than 13 mm or higher than 6.73 mm, or a rod maker who supplies rods with other bolts.

## D-65 A steel tensioner blade with a nylon face, and a foot on the chain guide, in the custom engine (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #279. Nothing has been built or tested. Figures are calculated unless marked. The sums are in [`tensioner_blade.txt`](../model/checks/results-1798161279-c80a/tensioner_blade.txt) and the description is in [`model/README.md`](../model/README.md#tensioner-blade-chain-guide-and-stator-screws-issue-279).

- **Blade.** A 6 mm plate of case-hardened 8620 steel with a nylon face replaces a blade of plain nylon. At 9,000 rpm the chain bends the plate to 121 MPa, 3.5 times below its fatigue strength (recalled). The nylon blade would have reached 46 MPa, and hot, moist nylon yields at about 20 MPa ([DuPont design guide](https://formerra.com/sites/default/files/2021-07/minlon-and-zytel-design-info.pdf), documented).
- **Tensioner.** Its tip needs a radius of 10 mm, so that it does not press too hard on the steel. No tensioner is chosen yet.
- **Known fault, still to be corrected.** At 1% wear the chain bends by about 25 degrees over the blade's end. At 9,000 rpm that raises the force at the tensioner to about 395 N, and the contact stress there to about 2,170 MPa, above the limit of 2,055 MPa (calculated by hand). The blade's end needs a wider curve, which stays open on issue #279.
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

Drafting choice made by Claude, not by the owner, for issues #258 and #299. One oil hole to each rod bearing replaces the pair 61° either side of the outward end of the throw. The webs change because the crank was weaker than recorded beside the crankpin. Nothing has been built.

- **Layout.** Each rod bearing gets oil from one 4 mm hole, 40° ahead of the throw in the direction the crank turns. The 3 mm drilling from the main journal and the 4 mm hole across that journal (D-20) stay as they were.
- **Oil supply.** The film's own pressure pushes oil out of the bearing's sides, and the holes have to replace it. The new hole passes 24% to 73% of that loss, and the old pair passed 18% to 37% ([`tools/rodfilm`](../tools/rodfilm/results.md), calculated for five cases). In one case, the strongest cycles at 2,000 rpm, the old pair passed more: 32% against 24%.
- **Oil film.** The thinnest film in the strongest cycles at 2,000 rpm passes beside the old trailing hole. The film's pressure there reaches 91 MPa, so the hole would let the load press oil out of the film. At the new hole it reaches 43 MPa (calculated).
- **Webs.** Each web is 56 mm wide at the main journal (was 50) and still 46 mm at the crankpin. The groove round each main journal has a radius of 1.5 mm (was 2.5), because the larger one took metal from behind the corner beside the crankpin.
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

## D-73 Rounded pin bosses, opened pin bores and narrower rings for the custom engine's piston (2026-12-25)

Drafting choice made by Claude under section 6 of `INTENT.md`, not by the owner, for issue #250. Nothing has been built or tested. The figures are calculated and are in [`piston_pin.txt`](../model/checks/results-1798161279-c80a/piston_pin.txt), unless marked.

**Result.** Every place meets the target factor of 1.5 on the average cycle when two oil jets cool the crown of each piston, one on each side of the pin. The jets are being drawn for issue #296 and are not in the model yet. Without them the roots of the ring grooves reach only 1.26, so the piston depends on oil reaching both sides of the crown. Issue #250 stays open until the jets are settled.

| Place, average cycle, target 1.5 | No jets | Jets on both sides of the pin, first and finer mesh |
|---|---|---|
| Roots of the ring grooves | 1.26, **missed** | 1.51, 1.53 |
| Pin bores | 1.46, **missed** | 1.56, 1.56 |
| Everything else: crown, bosses, skirt | 1.71 | 1.86, 2.04 on two of the seven load states |
| Gudgeon pin, on a recalled strength | 1.82 | 1.71, 1.84 on the same two |
| Temperature at the crown's centre | 309 °C | 280 °C |

- **Alloy.** The piston stays in forged 2618. Its hot fatigue strength now has sources: at 10 million cycles 116 MPa at 200 °C, 95 at 250 and 63 at 300 (documented, read from figure 12 of [Han and others, 2026](https://doi.org/10.1002/adem.202503187)), and at 100 million cycles 82 MPa at 200 °C and 49 at 315 (documented, [Giacopini and others, 2015](https://iris.unimo.it/retrieve/e31e1250-9de7-987f-e053-3705fe0a095a/Manuscript_Rev2.pdf)). No equal data was found for 4032, so it is not chosen.
- **Fault.** The earlier piston had a rounded root on the right boss and a sharp one on the left. The inner edges of its pin bores, its circlip grooves and its ring grooves were sharp too, so no stress there could settle.
- **Bosses and bores.** Both bosses have the same radii: 4.5 mm where they meet the crown on the inside, 3 mm on the outside and 5 mm at the panels. The circlip grooves are round. Each pin bore opens towards its ends, by 0.015 mm on the radius at the inner end and 0.011 mm at the end of the pin, because the loaded pin bends. The bore should be made to within 0.004 mm of that shape (assumed).
- **Rings and grooves.** The two compression rings are 2.6 mm wide on the radius instead of 2.9. The gas presses the top ring down on the land below it, and the land bends about the root of the groove. A narrower ring makes that lever shorter. The two upper grooves are 3.3 mm deep instead of 3.5, and their roots are fully round, with a radius of 0.5 mm. The land under the top ring is 3.4 mm thick instead of 3.0, so the second ring sits 0.4 mm lower. The oil ring's groove has a radius of 0.4 mm. Each radius starts 0.23 mm behind its ring. A ring maker lists 1.0 mm rings of 2.6 mm for a 75 mm bore (documented, [RIK ring size list, volume 22](https://www.daitomoparts.com/CostaRica/img/catalogos/Rik/Lista%20de%20Medidas%20Anillos%20RIK%20(Ring%20Size%20List)%20Vol.22.pdf)). None was found listed for 76 mm.
- **Skirt.** The corner where the skirt's side cut meets the ring belt has a radius of 3 mm. It was drawn sharp and reached 1.42 when the piston is pulled down at 9,000 rpm.
- **Small-end bush.** Its bore opens towards each end by 0.016 mm on the radius. The pin's highest pressure on the bush falls from about 440 to about 170 MPa.
- **Mass.** The piston weighs 228.5 g, 4.3 g more than before, and its two compression rings weigh about 1 g less together.
- **Method.** The pin, the bosses and the small end are solved in contact, at the temperatures of full throttle.
- **Heat.** The heat that each face takes up or gives off is taken from two published piston models, without adjustment, and the burning gas heats the crown alone. Without a jet the crown's centre comes out at 309 °C and the metal above the pin at 235 °C. Both lie inside the ranges documented for car engines with port injection, 270 to 310 °C and 200 to 250 °C ([DieselNet](https://dieselnet.com/tech/combustion_piston-cool.php)). An earlier version of this sum also heated the side of the crown and the top groove with the burning gas. It gave 1.45 at the crown and 1.15 in the grooves of the wider rings.

**What the groove figure depends on.**

1. Each piston has two jets with 1.05 mm holes. Each cools the crown's underside at 2,650 W/(m² K) where its oil lands, between the bosses (calculated for issue #296). Splashed oil cools the rest at 1,000 (documented for a petrol engine). Before the land was made thicker, the grooves reached 1.56 at 3,100, 1.46 at 2,650 and 1.40 at 2,300, so the result follows the cooling closely. The cooling of 2,650 is for the oil pressure at 9,000 rpm. At 5,000 rpm it is 2,220. The gas also heats the piston less there, but that case has not been solved.
2. One jet on one side is not enough. Even at 3,100 the grooves reached only 1.28 on the land of 3.0 mm, because the other side stays hot.
3. Part of the stress in the grooves is steady and comes from uneven heat. Hot aluminium creeps, so this part fades. On published creep tests of the alloy at 230 °C ([data](https://doi.org/10.5281/zenodo.15864549)), the factor of 1.51 becomes about 1.7 after 15 hours at full throttle, which is about what 500 hours of riding contain ([`fade.py`](../tools/strength/piston/fade.py)). The table does not count this gain.

**Strongest single cycles at 7,000 rpm.** With jets on both sides the factors are 1.35 in the grooves, 1.58 at the crown, 1.10 in the bores and 1.45 in the pin.

**Life.** The strength at 10 million cycles is used, because the engine needs about 3.4 million cycles at full throttle in 500 hours (calculated from the share in section 2 of the design basis). On the strength at 100 million cycles the factors with jets on both sides are 1.29 in the grooves, 1.32 at the crown and 1.11 in the bores.

| Alternative | Why it was not chosen |
|---|---|
| Rings of 2.3 mm on the radius | A quick solve gave 0.05 more in the grooves. Fewer such rings are listed |
| A powder alloy such as DISPAL S232 | It is stronger at 200 °C and expands less ([data sheet](https://www.granges.com/globalassets/09.-kampanjer/04.-granges-powder-metallurgy/03.-portfolio/granges_dispal-s232.pdf)), but no fatigue strength was found for it at 200 to 300 °C, and it stretches only 1% before it breaks when cold |
| A larger radius under the crown, 6 mm | It added 1.3 g and did not raise the factor in the grooves |
| Bores opened by 0.025 mm at the inner end | The pin then pressed on a shorter length, and the factor in the bores fell to 1.15 |

**Not covered.** The side force on the skirt, the stress of warming up and cooling down, and the oil film in the bores. How well a narrower ring seals and scrapes has not been worked out. No piston or ring maker has been asked.

**Interface.** No frame mount, output shaft or port face moves.

Reversal: a piston maker's own shape and strengths; a measured crown temperature above 315 °C; no room or oil for jets on both sides; or no maker for a 76 mm ring of 2.6 mm.
