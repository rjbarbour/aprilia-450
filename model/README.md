# Model source

Snapshot of the second-pass draft of the 77° V-twin, taken on 2026-12-22 from the claude.ai 3D Builds design at version `1797976742-71da`. This is the state after the changes that followed the safety review (issue #23).

Nothing here has been built. The model is a draft with known faults, listed at the end of this file. Someone qualified must check the design before anything is made or run.

## What is here

| Folder | Contents | Count |
|---|---|---|
| `source/` | The design as the 3D Builds page reads it: `main.asm.txt`, nine sub-assembly files, 73 part files, the two tabs (`try_it`, `build_it`), `design.json`, `change.json`, `saved-views.json` | 88 files |
| `generators/` | Python scripts that wrote some of the source files, with three data files they pass between them: `rename.json` (written by `asm.py`), and `screws.json` and `oil.json` (written by `cases.py`) | 10 files |
| `checks/` | Scripts that measured the figures quoted in the issues: chamber volume, valve-to-piston gap, wall thickness, injector gaps, metal round each drilling and screw hole, rays cast along the oilways to find a break-out, the open oil path from pump to rod bearings, and rod-to-case gaps through a crank turn | 16 scripts, with their recorded outputs for each version |

The source is written in Partdown, the design language of 3D Builds. Lengths are in millimetres, Z is up. Each file carries a `.txt` suffix because the design stores it that way; inside the files the suffix is left off.

Not in this folder, by decision: the built meshes (`design.mesh`, `preview.mesh`), which the build tool regenerates, and the build tool itself, which belongs to 3D Builds and is supplied by the design when it is opened.

## Which files are generated

Four generators are current. Run them in this order, then build, then run `build.py`.

1. `cases.py` writes `case_left.part.txt`, `case_right.part.txt`, `screws.json` and `oil.json`. It holds the joint screw table and the oil gallery positions.
2. `asm.py` reads `screws.json` and `oil.json` and writes `main.asm.txt`, the nine sub-assembly files, `drive_link.part.txt` and `rename.json`.
3. `build.py` reads the data files and writes `build_it.tab.txt`.
4. `retab.py` renames bodies inside a tab file after `asm.py` changes the hierarchy.

Three generators are historical. Do not run them: each would overwrite a file that has since been edited by hand.

1. `parts2.py` wrote the first version of 33 part files (gears, shafts, clutch, starter, pumps and others).
2. `cam3.py` wrote `camshaft.part.txt`. `cam.py` is its lift-curve prototype.

These part files are edited by hand and have no generator: `piston`, `head`, `throttle_body`, `injector`, `bearing_plate`, `plate_screw`, `oil_seal`, `rod`, `oil_spigot`, `sprocket_guard`, `rotor`, `case_screw_m6`, `case_screw_m7`, `circlip`, `crank`, `rod_bolt`, `oil_filter`, `main_shell`, `pin_circlip`, `filter_element`, `oil_plug_flush`, `relief_valve`, `fuel_cap`, `fuel_cap_screw`, and every other part file not named above.

## What does not work from a fresh clone

1. **Paths.** Every generator and check script holds absolute paths from the session that wrote it (`/home/claude/cad-54f0/project/`, `/home/claude/gen/`). They do not run elsewhere unedited.
2. **Build tool.** The checks call the 3D Builds command (`--probe`, `--gap`, `--pose`). There is no way to run them without an open 3D Builds design.
3. **Two sources of truth.** The 3D Builds design is the working copy. This folder is a snapshot and goes out of date at the design's next save. Issue #34 decides which one owns the model.
4. **Shared dimensions.** The interface points and the engine parameters (bore, stroke, V angle, deck heights) are repeated across generators and part files instead of defined once.

Issues #33 (code quality review), #34 (architecture review) and #35 (refactor) cover these.

## Figures for this snapshot

Measured in the model unless marked. The printed output behind each figure taken at this version is in [`checks/results-1797976742-71da/`](checks/results-1797976742-71da/); the file is named in the last column. "Not re-measured" means the figure was taken at version `1797969883-526f` and the parts it depends on were not meant to change since.

| Quantity | Value | Output file |
|---|---|---|
| Bodies and mass as drawn | 169 bodies, 37.09 kg | `build.txt` |
| Case halves | left 4.60 kg, right 4.88 kg | `extents.txt` |
| Rev ceiling parameter | 9,000 rpm (`source/crank.part.txt`, `rev_limit`); a draft value, see decision D-10 | none: a parameter |
| Oil path, pump to both rod bearings | no blocked point in 676 sampled; least distance from metal along a passage 0.31 mm, on each journal-to-rod drilling | `oilpath.txt` |
| Metal round each crank drilling | 2.5 mm at the corner between web and pin (thinnest wall of the crank) | `crankoil.txt`, `min_wall.txt` |
| Breather union to the rear exhaust port face centre | 86.9 mm; to the rear head's nearest metal 84.5 mm | `breather_to_exhaust.txt` |
| Rod to case, least over a crank turn at 30° steps | rod 2.17 mm, bolt head 1.85 mm | `rodsweep.txt` |
| Rod walls | 1.50 mm between each bolt hole and the big-end bore; 1.16 mm in the cap at the bolt seat. Both fail the 2 mm check | `min_wall.txt` |
| Thinnest case wall | left 2.4 mm, right 2.0 mm. Both fail the 3 mm check | `min_wall.txt` |
| Oil filter cap, lowest point | z = -97.9 mm against a sump floor at z = -100 mm | `extents.txt` |
| Fuel cap to the other throttle body | 13.8 mm | `fuel_cap_gaps.txt` |
| Overlaps | none at the drawn pose (exact check); none in the quick motion check | `collisions_static.txt`, `move.txt` |
| Power shown in Try it | 31.4 kW at 7,000 rpm, calculated from an assumed brake mean effective pressure of 1.2 MPa; no engine simulation or test stands behind it | `try_it.txt` |
| Relief valve setting | 500 kPa (assumed) | none: a parameter |
| Chamber volume, compression ratio, piston to head, valve to piston | as at version `1797969883-526f`: 20.46 cc front, 20.84 cc rear; 11.98:1 and 11.78:1 (calculated); 1.0 mm; inlet 2.77 mm, exhaust 3.07 mm front and 3.39 mm rear | not re-measured |

The limits in the wall checks (2 mm for the rod, 3 mm for the cases) were chosen for the check and are not taken from a standard.

## Changed in this version (issue #23)

1. Crank: an oil drilling from each main journal through the web into the crankpin, met by a cross hole under each rod. Main shells are a grooved pair with a feed hole.
2. Rods: the rod half is tapped M8 x 1 with 14 mm of thread; the bolt's ground shank is meant to locate the cap.
3. Breather: moved from the left half's top to the right half's rear face, tail pointing up and back (decision D-11). A passage across the joint face vents the crank chamber into the gearbox.
4. Fuel: a cap over each injector, screwed to a post on its throttle body. Build it has a leak-test step.
5. Oil circuit: the filter sits in a cast tower on the left half between the pump and both main bearings; the main feeds are drilled from the tower and from a plugged boss; a relief valve screws into the pressure drilling; the rod small end has an oil hole.
6. Rev ceiling parameter set to 9,000 rpm; Try it and Build it read it from the crank.
7. Pistons: circlip grooves and four wire circlips.
8. Build it names the clutch release mechanism and hub nut as carried-over parts.

## Known faults in this snapshot

1. Rod: the two thin walls above. The rod has not been stress-tested in its new shape. Issue #12.
2. Oil filter: the element is small (30 x 12 x 24 mm), its area against the pump's flow is not calculated, and no bypass valve is drawn.
3. Both oil galleries cross the case joint, sealed only by the joint sealant.
4. Crank: each journal's oil hole is on the side that takes the firing load. Its effect on the bearing film and on fatigue is not checked.
5. Breather: no oil separator. The union stands 4.75 mm behind the case's rear face; its room under the frame is unchecked.
6. Screw torques are not set; clamp load and joint sealing are not calculated; spot faces are not drawn.
7. Two joint screws stand 23.5 mm and 25.6 mm from the swingarm pivot centre (calculated from the screw table), and the sprocket guard's rear wall about 13 mm (reported by the safety review; not re-measured). The swingarm is not drawn, so that room is unchecked.
8. Cover, cam-cap and clutch-spring screws are not drawn; nor are seals, chain guides, tensioners, the clutch release mechanism and selector internals.
9. Cam profiles have no ramps; the exhaust lobe is 6 mm wide.
10. The front exhaust valves stand 0.29 mm further into the chamber than the rear at firing top dead centre.
11. No balance calculation has been run on the crank as drawn.

Items 2 to 5 belong to issue #13, item 6 to #14, item 7 to #2, item 8 to #14 and #15, items 9 and 10 to #11, item 11 to #12.
