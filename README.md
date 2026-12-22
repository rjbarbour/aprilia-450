# aprilia-450

Design work on a replacement or reworked engine for the Aprilia RXV 450, whose original engine is the 77 degree V-twin that Aprilia calls the 45.2 (55.2 in 550 form).

The aim is to keep the engine's low mass, compactness and quick response and to improve rebuild life and dependable running. Whether the original's faults are intrinsic to the concept or come from implementation is the question the evidence phase has to answer.

Nothing here has been built or run. A qualified engine designer must check the design before anything is made.

## Contents

- `docs/reference/engine-reference-data.md`: data on the original engine from the service manual, parts catalogue, Aprilia technical notes and the engine scan, with the read state of each source.
- `docs/reference/engine-scan-measured-points.png`: the scanned engine from each side with the measured centres marked.
- `docs/decisions.md`: decisions, what each replaced and what would reverse it.
- `docs/programme.md`: the steps and their state.
- `handoff/`: dated working notes.
- `tools/scan/`: scripts that extract the interface points from the engine scan.
- `model/`: the CAD model source. Empty at this commit; the second-pass model and its generators are added when the current change to its assembly structure is saved.

## Not in this repository

Third-party material is referenced, not committed: the Aprilia service manual and parts catalogue, the Hexagon Metrology / Cardiff Racing engine scan (GrabCAD, "Aprilia SXV550 Engine scan") and the SXV 450 frame scan (GrabCAD). The scripts in `tools/scan/` expect them under `sources/`, which is ignored; the paths inside the scripts still point at the workspace where they were first run.
