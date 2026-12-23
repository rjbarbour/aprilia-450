# aprilia-450 context

This is the project authority map. [`INTENT.md`](INTENT.md) defines enduring purpose and [`AGENTS.md`](AGENTS.md) supplies runtime-loaded project rules. Consult this map when the request needs project context. Loading a project declaration does not itself initiate AXON bootstrap.

## Project goal

Design a replacement or reworked engine for the Aprilia RXV 450 that keeps the original's character and fit and improves its rebuild life and dependability.

## System architecture

The project has four parts.

1. **This repository** holds the evidence (`docs/reference/`), the decisions (`docs/decisions.md`) and tools (`tools/`). Its GitHub Issues are the work tracker. `model/` holds a snapshot of the CAD model source, its generators and its check scripts; [`model/README.md`](model/README.md) states what runs and what does not.
2. **The CAD model** is edited in a claude.ai 3D Builds design named "77° V-twin engine". It is written in that product's design language, part of it emitted by Python generators. The design is the working copy; `model/` is a snapshot of it until issue #34 decides which one owns the model. The design's page supplies joints, a motion scene, assembly steps and stress tests.
3. **Source material** (manuals, parts catalogue, scans) is held outside the repository and listed in [`MANIFEST.md`](MANIFEST.md).
4. **Procedures and writing standards** live in the owner's Notion workspace and his `skills` repository; routes are below.

Terms: "45.2" is the original 450 engine and "55.2" the 550. "Engine scan" is the Hexagon Metrology / Cardiff Racing scan of an SXV 550. "Frame scan" is the GrabCAD scan of an SXV 450 frame. "Interface" means the three frame mounts, the output shaft, the shifter shaft, the inlet and exhaust faces and the coolant and oil unions together.

## Intent anchor

See [`INTENT.md`](INTENT.md).

## Platform directive references

| Runtime file | Purpose | Relationship to `AGENTS.md` |
|---|---|---|
| [`AGENTS.md`](AGENTS.md) | Canonical project instructions | Source |
| [`CLAUDE.md`](CLAUDE.md) | Makes the instructions discoverable to Claude Code | Import only |

## Authority map

| Concern | Canonical source |
|---|---|
| Human orientation | [`README.md`](README.md) |
| Enduring intent | [`INTENT.md`](INTENT.md) |
| Runtime rules | [`AGENTS.md`](AGENTS.md) |
| Live delivery state | GitHub Issues and milestones on `rjbarbour/aprilia-450` |
| Consequential decisions | [`docs/decisions.md`](docs/decisions.md) |
| Evidence for each requirement | [`requirements/`](requirements/README.md) |
| Facts about the original engine | [`docs/reference/engine-reference-data.md`](docs/reference/engine-reference-data.md) |
| How the original engine fails | [`docs/reference/failure-record.md`](docs/reference/failure-record.md) |
| What has improved since 2006 | [`docs/reference/improvements-since-2006.md`](docs/reference/improvements-since-2006.md) |
| Comparison of the engine options | [`docs/option-comparison.md`](docs/option-comparison.md) |
| Source material | [`MANIFEST.md`](MANIFEST.md) |
| Part sources, part numbers and prices | [`data/parts.csv`](data/README.md) |

## Tier 2 procedural routes

| Resource | Role | Fetch when | Do not fetch | Access |
|---|---|---|---|---|
| AI Interaction Primer | Conversation with the owner | Starting a session with the owner | For every short reply once loaded | Notion page `3c9a4c502b178126954df4416bf4667c` |
| Writing Style Guide SOP | Finished documents | Writing or revising a durable document | Routine chat | Notion page `3aea4c502b178183bd05dfaf0d4c2b8d` |
| Research Note Writing SOP | Research syntheses | Writing the baseline analysis or any research note | Reference tables, logs | Notion page `3e0a4c502b1781bba429de0e1aa1e147` |
| `writing-style-primer`, `writing-style-critique`, `write-research-note` | Skills implementing the above | Drafting or reviewing prose | When the Notion page is already loaded and current wording matters | `rjbarbour/skills` |
| Standard: AXON Project Control-Plane Artefact Model | Artefact roles and profiles | Adding, moving or retiring an entry-point file | Ordinary task work | Notion page `3c3a4c502b17815081d0d6276b08c635` |
| SOP: Tracked Work and Git Change Integration | Branch, commit, pull request and closeout rules | Any change beyond direct tracker administration | Read-only questions | Notion page `3b5a4c502b17815ea525d3c91dc65cf0` |
| GH-01: GitHub Credential Identifier Selection and PAT Use | Which GitHub credential to use, and how | Before the first authenticated GitHub or remote Git operation on the owner's computer | In a Claude cloud session | Notion page `3baa4c502b1781c4a645c975b0393dd5` |
| 3D Builds design instructions | How the CAD model is built, checked and saved | Any change to the model | Document-only work | Supplied by the claude.ai design when opened |

## Tier 3 factual manifest

See [`MANIFEST.md`](MANIFEST.md).

Conversation history and memory may locate current authority; they do not replace these sources or the selected work item.
