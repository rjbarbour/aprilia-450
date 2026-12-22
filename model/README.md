# Model source

Snapshot of the second-pass draft of the 77° V-twin, taken on 2026-12-22 from the claude.ai 3D Builds design at version `1797969883-526f`. This is the state that issue #10 closed on. Two wordings differ from that version, changed in review of pull request #39: the Try it power read-out is labelled as calculated from an assumed mean effective pressure, and a comment in the right case says what the recessed feed union is meant to do instead of what it does.

Nothing here has been built. The model is a draft with known faults (issue #38 and the list below). Someone qualified must check the design before anything is made or run.

## What is here

| Folder | Contents | Count |
|---|---|---|
| `source/` | The design as the 3D Builds page reads it: `main.asm.txt`, nine sub-assembly files, 64 part files, the two tabs (`try_it`, `build_it`), `design.json`, `change.json`, `saved-views.json` | 79 files |
| `generators/` | Python scripts that wrote some of the source files, and `rename.json`, which `asm.py` writes and the others read | 8 files |
| `checks/` | Scripts that measured the figures quoted in the issues: chamber volume, valve-to-piston gap, wall thickness, injector gaps | 8 files |

The source is written in Partdown, the design language of 3D Builds. Lengths are in millimetres, Z is up. Each file carries a `.txt` suffix because the design stores it that way; inside the files the suffix is left off.

Not in this folder, by decision: the built meshes (`design.mesh`, `preview.mesh`), which the build tool regenerates, and the build tool itself, which belongs to 3D Builds and is supplied by the design when it is opened.

## Which files are generated

Four generators are current. Run them in this order, then build, then run `build.py`.

1. `cases.py` writes `case_left.part.txt` and `case_right.part.txt`.
2. `asm.py` writes `main.asm.txt`, the nine sub-assembly files, `drive_link.part.txt` and `rename.json`.
3. `build.py` writes `build_it.tab.txt`.
4. `retab.py` renames bodies inside a tab file after `asm.py` changes the hierarchy.

Three generators are historical. Do not run them: each would overwrite a file that has since been edited by hand.

1. `parts2.py` wrote the first version of 33 part files (gears, shafts, clutch, starter, pumps and others).
2. `cam3.py` wrote `camshaft.part.txt`. `cam.py` is its lift-curve prototype.

These part files are edited by hand and have no generator: `piston`, `head`, `throttle_body`, `injector`, `bearing_plate`, `plate_screw`, `oil_seal`, and every other part file not named above.

## What does not work from a fresh clone

1. **Paths.** Every generator and check script holds absolute paths from the session that wrote it (`/home/claude/cad-54f0/project/`, `/home/claude/gen/`). They do not run elsewhere unedited.
2. **Build tool.** The checks call the 3D Builds command (`--probe`, `--gap`, `--pose`). There is no way to run them without an open 3D Builds design.
3. **Two sources of truth.** The 3D Builds design is the working copy. This folder is a snapshot and goes out of date at the design's next save. Issue #34 decides which one owns the model.
4. **Shared dimensions.** The interface points and the engine parameters (bore, stroke, V angle, deck heights) are repeated across generators and part files instead of defined once.

Issues #33 (code quality review), #34 (architecture review) and #35 (refactor) cover these.

## Figures for this snapshot

All measured in the model unless marked.

| Quantity | Value |
|---|---|
| Bodies | 140 |
| Mass as drawn | 36.6 kg |
| Case halves | left 4.50 kg, right 4.75 kg |
| Chamber volume at firing top dead centre | front 20.46 cc, rear 20.84 cc (about ±0.3 cc) |
| Compression ratio (calculated from the above) | front 11.98:1, rear 11.78:1 |
| Power shown in Try it | calculated from an assumed brake mean effective pressure of 1.2 MPa; no engine simulation or test stands behind it |
| Piston to head | 1.0 mm |
| Valve to piston, least through overlap | inlet 2.77 mm; exhaust 3.07 mm front, 3.39 mm rear |
| Thinnest case wall | left 2.96 mm, right 2.0 mm |

## Known faults in this snapshot

1. The pressure gallery breaks out of the right case front face.
2. The return union's hose tail hangs below the sump floor.
3. The left lay shaft bearing has no retainer.
4. Rod small end and gudgeon pin are both 17 mm, with no running clearance.
5. Case joint, cover, cam-cap and clutch-spring screws are not drawn.
6. Circlips, seals, chain guides, tensioners and selector internals are not drawn.
7. Cam profiles have no ramps; the exhaust lobe is 6 mm wide.
8. The front exhaust valves stand 0.29 mm further into the chamber than the rear at firing top dead centre.
9. No balance calculation has been run on the crank as drawn.

Items 1 to 4 and the case joint screws are issue #38. The rest are issues #11 to #15.
