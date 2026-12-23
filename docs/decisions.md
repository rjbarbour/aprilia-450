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

## D-15 Draft specification of the modified original engine (2026-12-23)
Drafting choices within the current pass, for issues #73 to #77; none has been confirmed by the owner. They replace the working proposal on issue #8 (limiter 10,000 rpm, final drive 16/45 to 16/42, idle near 1,400 rpm). Figures below marked calculated are in [`tools/modified/results.md`](../tools/modified/results.md).

- **Limiter 10,000 rpm** (chosen), against 11,500 (documented). Inertia load falls to 76% (calculated). Reversal: a dyno curve showing less than 45 hp.
- **Compression 12:1** (chosen), with a new piston up to 15% heavier than the original (chosen limit) and a second compression ring only if the crown height allows it. Reversal: sound original pistons, which would stay in for a first build.
- **Original valve springs kept for a first build**, if they measure within limits. Softer springs, at 72% of the original force (calculated, on an inferred original margin), wait for a measured original. Reversal: springs out of limits.
- **Final drive 15/44** (chosen), about 7,000 rpm at 70 mph (calculated, tyre assumed), in place of 15/48 (documented). A 16-tooth front sprocket is set aside: it is standard on the SXV 550, where one owner reports no clearance to the swingarm (reported, https://www.apriliaforum.com/forums/archive/index.php/t-118816.html). Reversal: slow running in first gear unacceptable, or 70 mph still too busy; 15/45 or 15/42 is then the next step.
- **Flywheel weight no more than 250 g at 55 mm radius** (chosen), and only after the crank taper is measured. With the taper as assumed, the peak torque through it is already near what it can pass (calculated). Idle of 1,400 rpm is dropped: it would need about 1.3 kg (calculated). Reversal: a measured taper with margin.
- **Engine oil 2.1 litres** at a change (chosen), against 1.25 (documented). Interval to start from: 25 hours, about 1,000 km at an assumed 40 km/h (calculated: the unrestricted version's 15 hours scaled by oil volume). Oil analysis would have to support each longer step: 2,500 km, then about 5,000 km for road use (calculated: the restricted version's 3,000 km scaled the same way, and half of it off road). The 6,500 km that a literal reading of D-10 gives is not supported. Reversal: analysis results.

D-10 withdrew a 3,000 km road interval because it had no source. The SXV handbook of 2008 now gives it, for the restricted road version, with half that off road (documented, reference data section 8). The owner's 7 to 15 hours is close to the 15 hours of the unrestricted version's chart. D-14 is reserved by pull request #71.
