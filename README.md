# aprilia-450

![Draft model of the 77° V-twin with the cases, barrels, heads and covers hidden: crank, rods, pistons, valve gear, cam chains, clutch and gearbox](docs/images/moving-parts-three-quarter.png)

> Design work on a replacement or reworked engine for the Aprilia RXV 450's 77° V-twin.

The original engine is the 77° V-twin that Aprilia calls the 45.2 (55.2 in 550 form). The project serves its owner, Rob Barbour, who wants the original's low mass, compactness and quick response with a longer rebuild life and dependable running.

**Status, 22 December 2026:** evidence, decisions and a second-pass draft CAD model. Nothing has been built or run. The model has known faults, listed in [`model/README.md`](model/README.md). A qualified engine designer must check the design before anything is made.

## Table of contents

- [Background](#background)
- [Pictures](#pictures)
- [Usage](#usage)
- [Project resources](#project-resources)
- [Boundaries](#boundaries)
- [Maintainer](#maintainer)
- [Thanks](#thanks)
- [Contributing](#contributing)
- [Licence](#licence)

## Background

The owner's RXV 450 has repeatedly been out of use, including after a full engine rebuild. The project asks one question: were the engine's shortcomings intrinsic to combining low mass, compactness, high specific output and V-twin character, or did they follow from particular implementation choices? The answer decides between reworking the original engine and replacing it.

Whichever it is, the result has to bolt into the standard frame on the original three mounts and meet the original intake, exhaust, cooling, oil and final-drive positions. The gearbox is carried over. [`INTENT.md`](INTENT.md) holds the full statement.

The work runs in passes, and each pass is a draft. The first pass was a rough concept. The second pass, shown here, follows the 45.2's layout: vertically split cases, separate barrels, a one-piece crank on plain bearings, split rods, and a single overhead cam per head working the inlet valves through buckets and the exhaust valves through a rocker.

## Pictures

The four pictures in the table, and the one at the top, are renders of the second-pass draft model at design version `1797969883-526f`. None of them shows a real part or the Aprilia engine.

| | |
|---|---|
| ![Section through both cylinders on the engine's centre plane](docs/images/section-through-both-cylinders.png) | ![The moving parts seen from the right](docs/images/moving-parts-right.png) |
| **Section on the centre plane.** Front cylinder on the left. Ports, valves, cam boxes, the cored right case and the gearbox chamber. | **Moving parts from the right.** A gear on the crank turns the lay shaft, and a chain runs from the lay shaft to each cam. As drawn: 25 and 38 gear teeth, cams at half crank speed (documented in `model/source/` and `model/generators/asm.py`; the original's tooth counts differ). |
| ![The whole engine from outside](docs/images/engine-outside.png) | ![The right crankcase half, inside and outside](docs/images/right-case-half.png) |
| **The whole engine.** 140 bodies, 36.6 kg as drawn (measured in the model). Outer shapes are blocks, not cast forms. | **Right case half.** Walls cored to 5 mm in issue #10; mass 4.75 kg (measured in the model). |

The model's interface is set from points measured on the SXV 550 engine scan published by Hexagon Metrology and Cardiff Racing: the three frame mounts, the front lower boss, the output shaft, the shifter shaft and the port faces. [Section 6 of the reference data](docs/reference/engine-reference-data.md) lists them. The scan itself is not in this repository.

## Usage

This is a design repository. There is nothing to install.

- Read [`INTENT.md`](INTENT.md) for what the project is trying to achieve and what it must not do.
- Read [`docs/reference/engine-reference-data.md`](docs/reference/engine-reference-data.md) for what is known about the original engine and how well each source has been read.
- Read [`model/README.md`](model/README.md) before opening the model source: it says which files are generated and what does not yet run from a fresh clone.
- See the [issues](https://github.com/rjbarbour/aprilia-450/issues) and [milestones](https://github.com/rjbarbour/aprilia-450/milestones) for current work. They are the only place that holds tasks, status and horizons.

The live model is a claude.ai 3D Builds design, private to the owner. It supplies the moving joints, the running scene with sound, the assembly steps and the stress tests.

## Project resources

| Need | Resource | Role | Authority |
|---|---|---|---|
| Enduring purpose and constraints | [`INTENT.md`](INTENT.md) | Decision framework | Canonical |
| Agent routing and knowledge discovery | [`CONTEXT.md`](CONTEXT.md) | Project entry point | Canonical |
| Runtime-loaded agent rules | [`AGENTS.md`](AGENTS.md) | Instructions and triggers | Canonical |
| Current work and evidence | [GitHub Issues](https://github.com/rjbarbour/aprilia-450/issues) | Work tracker | Canonical for live delivery state |
| Source material and where it lives | [`MANIFEST.md`](MANIFEST.md) | Tier 3 manifest | Canonical |
| Facts about the original engine | [`docs/reference/engine-reference-data.md`](docs/reference/engine-reference-data.md) | Reference | Canonical, derived from the sources in the manifest |
| Decisions and what would reverse them | [`docs/decisions.md`](docs/decisions.md) | Decision log | Canonical |
| What each engine is designed to do, and the figures it is designed from | [`docs/design-basis.md`](docs/design-basis.md) | Reference, draft | Canonical for loads, duty and working limits; the owner chooses between the engines |
| How the design is reviewed and what counts as justification | [`docs/design-review-method.md`](docs/design-review-method.md) | Method | Canonical for the third-pass design review; tasks in issue #56 |
| What still has to be proved by measurement, simulation, bench and dyno tests, and by an engine designer | [`docs/validation-plan.md`](docs/validation-plan.md) | Validation plan | Canonical for what counts as proof; work on it is in issues |
| Oil filter, oil samples and when to change the oil interval, for the modified engine | [`docs/oil-plan.md`](docs/oil-plan.md) | Method, draft | Supporting; decisions D-15 and D-56 |
| How to measure valve-to-piston clearance, and how much is enough, for the modified engine | [`docs/valve-clearance-method.md`](docs/valve-clearance-method.md) | Method, draft | Supporting; decision D-56 |
| CAD model source, generators and checks | [`model/`](model/) | Snapshot of the 3D Builds design | Supporting; the design is the working copy until issue #34 decides |
| Parts for both engine options, their sources and prices | [`data/parts.csv`](data/README.md) | Parts file; [`data/bom.md`](data/bom.md) is written from it and the model | Canonical for part sources; the model holds quantity, material and process of drawn parts |
| Engine simulation tools and test runs | [`resources/simulation/`](resources/simulation/) | Research reference | Supporting |
| Which simulation level answers which question here | [`docs/simulation-fidelity.md`](docs/simulation-fidelity.md) | Explanation | Canonical for the choice; decision D-09 |
| Pictures used in this file | [`docs/images/`](docs/images/) | Renders of the draft model | Supporting; out of date at the model's next change |
| Working notes from 2026-12-22 | [`handoff/`](handoff/) | Dated notes | Historical; superseded by the reference data where they differ |
| What evidence there is for each requirement, and what has none | [`requirements/matrix.md`](requirements/matrix.md) | Table written from the records beside it | Supporting; [`INTENT.md`](INTENT.md) holds the requirements, issues and results files hold the findings |
| Check of the model against the agreed frame mounts, shafts and ports | [`tools/interface/`](tools/interface/) | Script | Supporting; the reference data holds the agreed figures |
| Sums for the modified original engine: rev limit, piston, springs, gearing, flywheel, oil | [`tools/modified/`](tools/modified/) | Script | Supporting; decision D-15 holds the choices |
| Load cases: full-throttle curve, bearing loads on it, low-speed running | [`tools/loadcases/`](tools/loadcases/) | Script | Supporting; the design basis quotes it |
| Reference ride: engine speed, heat and gearbox bearing life | [`tools/duty/`](tools/duty/) | Script | Supporting; the design basis quotes it |
| Sport and adventure tunings compared, with 70 mph held for hours | [`tools/tunings/`](tools/tunings/) | Script | Supporting; the design basis quotes it |
| Torque, power and valve flow of the three engines, with pressure waves in the pipes | [`tools/airflow/`](tools/airflow/) | Scripts | Supporting; supplies the dyno curves |
| Whole-engine budgets for the custom engine: mass, heat, fuel, electrical charge, chain pull | [`tools/budgets/`](tools/budgets/) | Script | Supporting; the review that uses them is on issue #60 |
| Least oil film in the rod bearings of both engines | [`tools/rodfilm/`](tools/rodfilm/) | Script | Supporting; quoted in section 6 of the design basis |
| Library and command line for designing a cam lobe, for any engine | [camshaft-profile-designer](https://github.com/rjbarbour/camshaft-profile-designer), its own repository | Library | Supporting; pinned in `tools/cam/requirements.txt`; this engine's cam inputs are in `tools/cam/` |
| Draft valve springs and contact stress on the cam lobes | [`tools/valvetrain/`](tools/valvetrain/) | Calculation | Supporting; draft |
| Natural frequencies of the custom engine's cases and covers on the frame mounts, and the force on each lug | [`tools/resonance/`](tools/resonance/) | Script | Supporting; the design basis quotes it; needs the 3D Builds command, so the checks do not run it |
| Scan extraction scripts | [`tools/scan/`](tools/scan/) | Method record | Supporting; paths not yet portable |

## Boundaries

- Third-party material is referenced, not committed: Aprilia's manuals and parts catalogue, the Hexagon Metrology / Cardiff Racing engine scan and the SXV 450 frame scan.
- The CAD model is edited in a claude.ai 3D Builds design. `model/` holds a snapshot of its source; see [`model/README.md`](model/README.md).
- The gearbox is carried over from the original engine. Only its interface is designed here.
- No document here states that the design is safe, checked or ready to build.

## Maintainer

Rob Barbour ([rjbarbour](https://github.com/rjbarbour)). The drafting is done by AI assistants under his direction; [`AGENTS.md`](AGENTS.md) holds their rules.

## Thanks

Hexagon Metrology and Cardiff Racing published the SXV 550 engine scan that the interface is measured from. [`MANIFEST.md`](MANIFEST.md) lists every source.

## Contributing

Fork it, change it, and open a pull request. [`CONTRIBUTING.md`](CONTRIBUTING.md) says what a pull request must show and what will be declined. Work is tracked in the [issues](https://github.com/rjbarbour/aprilia-450/issues): one issue, one branch, one pull request. To report an error in the reference data or the model, open an issue and cite the source that disagrees.

## Licence

No licence has been chosen; issue #46 holds the options. The repository is public, but until the owner adds a licence file nothing here grants permission to reuse it.
