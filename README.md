# aprilia-450

Design work on a replacement or reworked engine for the Aprilia RXV 450. The original engine is the 77° V-twin that Aprilia calls the 45.2 (55.2 in 550 form). The project serves its owner, Rob Barbour, who wants the original's low mass, compactness and quick response with a longer rebuild life and dependable running. The current boundary is evidence, decisions and a draft CAD model: nothing has been built or run, and a qualified engine designer must check the design before anything is made.

## Start here

- Read [`INTENT.md`](INTENT.md) for what the project is trying to achieve and what it must not do.
- Read [`docs/reference/engine-reference-data.md`](docs/reference/engine-reference-data.md) for what is known about the original engine and how well each source has been read.
- See the [issues](https://github.com/rjbarbour/aprilia-450/issues) and [milestones](https://github.com/rjbarbour/aprilia-450/milestones) for current work. They are the only place that holds tasks, status and horizons.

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
| Working notes from 2026-12-22 | [`handoff/`](handoff/) | Dated notes | Historical; superseded by the reference data where they differ |
| Scan extraction scripts | [`tools/scan/`](tools/scan/) | Method record | Supporting; paths not yet portable |

## Boundaries

- Third-party material is referenced, not committed: Aprilia's manuals and parts catalogue, the Hexagon Metrology / Cardiff Racing engine scan and the SXV 450 frame scan.
- The CAD model is edited in a claude.ai 3D Builds design. `model/` holds a snapshot of its source; see [`model/README.md`](model/README.md).
- The gearbox is carried over from the original engine. Only its interface is designed here.
