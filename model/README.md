# Model source

Snapshot of the second-pass draft of the 77° V-twin, taken on 2026-12-22 from the claude.ai 3D Builds design at version `1797972000-96db`. This is the state that issue #38 closed on.

Nothing here has been built. The model is a draft with known faults, listed at the end of this file. Someone qualified must check the design before anything is made or run.

## What is here

| Folder | Contents | Count |
|---|---|---|
| `source/` | The design as the 3D Builds page reads it: `main.asm.txt`, nine sub-assembly files, 68 part files, the two tabs (`try_it`, `build_it`), `design.json`, `change.json`, `saved-views.json` | 83 files |
| `generators/` | Python scripts that wrote some of the source files, with two data files they pass between them: `rename.json` (written by `asm.py`) and `screws.json` (written by `cases.py`) | 9 files |
| `checks/` | Scripts that measured the figures quoted in the issues: chamber volume, valve-to-piston gap, wall thickness, injector gaps, metal round each drilling and screw hole, and rays cast along the oilways to find a break-out | 13 scripts and one results file |

The source is written in Partdown, the design language of 3D Builds. Lengths are in millimetres, Z is up. Each file carries a `.txt` suffix because the design stores it that way; inside the files the suffix is left off.

Not in this folder, by decision: the built meshes (`design.mesh`, `preview.mesh`), which the build tool regenerates, and the build tool itself, which belongs to 3D Builds and is supplied by the design when it is opened.

## Which files are generated

Four generators are current. Run them in this order, then build, then run `build.py`.

1. `cases.py` writes `case_left.part.txt`, `case_right.part.txt` and `screws.json`. It holds the joint screw table and the gallery position.
2. `asm.py` reads `screws.json` and writes `main.asm.txt`, the nine sub-assembly files, `drive_link.part.txt` and `rename.json`.
3. `build.py` reads both data files and writes `build_it.tab.txt`.
4. `retab.py` renames bodies inside a tab file after `asm.py` changes the hierarchy.

Three generators are historical. Do not run them: each would overwrite a file that has since been edited by hand.

1. `parts2.py` wrote the first version of 33 part files (gears, shafts, clutch, starter, pumps and others).
2. `cam3.py` wrote `camshaft.part.txt`. `cam.py` is its lift-curve prototype.

These part files are edited by hand and have no generator: `piston`, `head`, `throttle_body`, `injector`, `bearing_plate`, `plate_screw`, `oil_seal`, `rod`, `oil_spigot`, `sprocket_guard`, `rotor`, `case_screw_m6`, `case_screw_m7`, `circlip`, `oil_plug`, and every other part file not named above.

## What does not work from a fresh clone

1. **Paths.** Every generator and check script holds absolute paths from the session that wrote it (`/home/claude/cad-54f0/project/`, `/home/claude/gen/`). They do not run elsewhere unedited.
2. **Build tool.** The checks call the 3D Builds command (`--probe`, `--gap`, `--pose`). There is no way to run them without an open 3D Builds design.
3. **Two sources of truth.** The 3D Builds design is the working copy. This folder is a snapshot and goes out of date at the design's next save. Issue #34 decides which one owns the model.
4. **Shared dimensions.** The interface points and the engine parameters (bore, stroke, V angle, deck heights) are repeated across generators and part files instead of defined once.

Issues #33 (code quality review), #34 (architecture review) and #35 (refactor) cover these.

## Figures for this snapshot

Measured in the model unless marked. The command and output behind each figure taken at this version are in [`checks/results-1797972000-96db.md`](checks/results-1797972000-96db.md). "Not re-measured" means the figure was taken at version `1797969883-526f` and the parts it depends on were not meant to change since.

| Quantity | Value |
|---|---|
| Bodies | 158 |
| Mass as drawn | 37.2 kg |
| Case halves | left 4.58 kg, right 4.88 kg |
| Case joint screws | sixteen: seven M7 and nine M6, from the left into tapped holes in the right half; positions assumed, not the original's (the original has fifteen, documented) |
| Metal round each screw hole | no gap found 2.0 mm or 3.0 mm outside any hole wall, both halves |
| Tank unions, lowest point | 3.5 mm above the sump floor |
| Rod small-end bore over the pin | 0.02 mm on diameter (assumed; to confirm with the pin and rod makers) |
| Thinnest case wall | left 2.4 mm (lip outside the circlip groove), right 2.0 mm |
| Chamber volume at firing top dead centre | front 20.46 cc, rear 20.84 cc, about ±0.3 cc (not re-measured) |
| Compression ratio (calculated from the above) | front 11.98:1, rear 11.78:1 |
| Power shown in Try it | 31.4 kW at 7,000 rpm, calculated from an assumed brake mean effective pressure of 1.2 MPa; no engine simulation or test stands behind it |
| Piston to head | 1.0 mm (not re-measured) |
| Valve to piston, least through overlap | inlet 2.77 mm; exhaust 3.07 mm front, 3.39 mm rear (not re-measured) |

## Changed in this version (issue #38)

1. The pump's pressure drilling had no drilled entry. It now runs out through a boss on the right half's front face, closed by an M10 x 1 plug with a sealing washer. The gallery moved 6 mm up the front face in both halves. No break-out was found: rays cast along the gallery reached open air only at the joint face and the pump pocket.
2. The return union is a straight union like the feed.
3. The left lay shaft bearing sits against a shoulder, held by an internal circlip.
4. The rod small end has a running clearance on the pin, as a parameter.
5. Sixteen case joint screws and their bosses are drawn.

## Known faults in this snapshot

1. The two main bearing feed drillings have no entry to drill them from. The left one would come out under the oil filter.
2. The oil filter is not in the oil circuit: its ports are not drawn and the left gallery is blind.
3. No oil hole is drawn in the rod small end.
4. Screw torques are not set; clamp load and joint sealing are not calculated; spot faces are not drawn.
5. Two joint screws stand 23.5 mm and 25.6 mm from the swingarm pivot centre (calculated from the screw table; see the results file). The swingarm is not drawn, so that room is unchecked.
6. The oilway plug boss stands about 7 mm proud of the front face (assumed from the drawing; not probed). Its room to the frame and exhaust is unchecked.
7. Cover, cam-cap and clutch-spring screws are not drawn.
8. Seals, chain guides, tensioners and selector internals are not drawn.
9. Cam profiles have no ramps; the exhaust lobe is 6 mm wide.
10. The front exhaust valves stand 0.29 mm further into the chamber than the rear at firing top dead centre.
11. No balance calculation has been run on the crank as drawn.

Items 1 to 3 belong to issue #13 and item 4 to #14. Items 5 and 6 are checked against the frame scan under #2. The rest are issues #11 to #15.
