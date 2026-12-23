# Model source

Snapshot of the second-pass draft of the 77° V-twin, taken on 2026-12-23 from the claude.ai 3D Builds design at version `1798033873-c4ae`. This is the state after the crankcase halves were cored a second time (issue #52).

Nothing here has been built. The model is a draft with known faults, listed at the end of this file. Someone qualified must check the design before anything is made or run.

## What is here

| Folder | Contents | Count |
|---|---|---|
| `source/` | The design as the 3D Builds page reads it: `main.asm.txt`, nine sub-assembly files, 73 part files, the two tabs (`try_it`, `build_it`), five stress-test set-ups (`*.test.txt`), `design.json`, `change.json`, `saved-views.json` | 93 files |
| `generators/` | Python scripts that wrote some of the source files, with three data files they pass between them: `rename.json` (written by `asm.py`), and `screws.json` and `oil.json` (written by `cases.py`); and `rodloads.py`, which works out the rod loads from the model's masses and writes the stress-test files | 11 files |
| `checks/` | Scripts that measured the figures quoted in the issues: chamber volume, valve-to-piston gap, wall thickness, injector gaps, metal round each drilling and screw hole, rays cast along the oilways to find a break-out, the open oil path from pump to rod bearings, and rod-to-case gaps through a crank turn | 22 scripts, with their recorded outputs for each version |

The source is written in Partdown, the design language of 3D Builds. Lengths are in millimetres, Z is up. Each file carries a `.txt` suffix because the design stores it that way; inside the files the suffix is left off.

Not in this folder, by decision: the built meshes (`design.mesh`, `preview.mesh`), which the build tool regenerates, and the build tool itself, which belongs to 3D Builds and is supplied by the design when it is opened.

## Which files are generated

Four generators are current. Run them in this order, then build, then run `build.py`.

1. `cases.py` writes `case_left.part.txt`, `case_right.part.txt`, `screws.json` and `oil.json`. It holds the joint screw table and the oil gallery positions.
2. `asm.py` reads `screws.json` and `oil.json` and writes `main.asm.txt`, the nine sub-assembly files, `drive_link.part.txt` and `rename.json`.
3. `build.py` reads the data files and writes `build_it.tab.txt`.
4. `retab.py` renames bodies inside a tab file after `asm.py` changes the hierarchy.
5. `rodloads.py` writes the five `*.test.txt` set-ups and `loads.json`. Run it after a build, when a mass in the crank train changes. The build tool rewrites each set-up when it runs the test: it names the loaded faces and adds the part's material and size. The files here are in that rewritten form; their loads, allowances and target equal the generator's output (checked by regenerating at this version). The cap's 0.59 allowance is the generator's default.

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

Measured in the model unless marked. The printed output behind each figure taken at this version is in [`checks/results-1798033873-c4ae/`](checks/results-1798033873-c4ae/) or, for rows this version did not touch, in the results folder of the version that last measured it ([`checks/results-1797979430-1568/`](checks/results-1797979430-1568/), [`checks/results-1797976742-71da/`](checks/results-1797976742-71da/)); the file is named in the last column. "Not re-measured" means the figure was taken at version `1797969883-526f` and the parts it depends on were not meant to change since.

| Quantity | Value | Output file |
|---|---|---|
| Bodies and mass as drawn | 169 bodies, 36.59 kg | `build_all.txt` |
| Case halves | left 4.31 kg (was 4.59), right 4.48 kg (was 4.87) | `build_case_left_after.txt`, `build_case_right_after.txt` and the two `_before` files |
| Share of case metal in walls over 6 mm | left 27% (was 34%), right 33% (was 43%), on a 2.5 mm grid | `thick_case_left_after.txt`, `thick_case_right_after.txt` and the two `_before` files |
| Metal under each head stud hole | 6.4 mm or more on all 24 lines probed | `stud_walls_rerun.txt` |
| Rev ceiling parameter | 9,000 rpm (`source/crank.part.txt`, `rev_limit`); a draft value, see decision D-10 | none: a parameter |
| Oil path, pump to both rod bearings | no blocked point in 676 sampled; least distance from metal along a passage 0.31 mm, on each journal-to-rod drilling | `oilpath.txt` |
| Metal round each crank drilling | 2.5 mm at the corner between web and pin (thinnest wall of the crank) | `crankoil.txt`, `min_wall.txt` |
| Breather union to the rear exhaust port face centre | 86.9 mm; to the rear head's nearest metal 84.5 mm | `breather_to_exhaust.txt` |
| Rod, cap or bolt head to case, least over a crank turn at 30° steps | 1.66 mm (front bolt head, at 150°), against a 1.5 mm criterion (assumed) | `rodsweep.txt` |
| Piston skirt to case, least over a crank turn at 30° steps | 1.12 mm, near the bottom of the stroke; unchanged from the previous version and below the 1.5 mm used for the rod | `rodsweep.txt` |
| Rod walls | 2.5 mm between each bolt hole and the big-end bore (was 1.50); 3.8 mm from each bolt-head pocket to the bore in the cap (was 1.16), both reported by the model work. Thinnest anywhere: rod 2.00 mm, cap 1.95 mm, each outside a bolt hole; the cap fails the 2 mm check | `min_wall.txt` |
| Thinnest case wall | left 2.0 mm (between the bolt-head groove and the gearbox), right 2.0 mm, both unchanged by the coring and both failing the 3 mm check. New walls from the coring read 4.9 mm; twelve places on the left read 3.7 to 4.0 mm, at the existing bosses round the M7 clearance holes (slices at 1 mm, not exhaustive) | `build_case_left_after.txt`, `thin_walls_new_case_left.txt`, `thin_walls_new_case_right.txt` |
| Oil filter cap, lowest point | z = -97.9 mm against a sump floor at z = -100 mm | `extents.txt` |
| Fuel cap to the other throttle body | 13.8 mm | `fuel_cap_gaps.txt` |
| Overlaps | none at the drawn pose (exact check); none in the quick motion check | `collisions_static.txt`, `move.txt` |
| Power shown in Try it | 31.4 kW at 7,000 rpm, calculated from an assumed brake mean effective pressure of 1.2 MPa; no engine simulation or test stands behind it | `try_it.txt` |
| Relief valve setting | 500 kPa (assumed) | none: a parameter |
| Chamber volume, compression ratio, piston to head, valve to piston | as at version `1797969883-526f`: 20.46 cc front, 20.84 cc rear; 11.98:1 and 11.78:1 (calculated); 1.0 mm; inlet 2.77 mm, exhaust 3.07 mm front and 3.39 mm rear | not re-measured |

The limits in the wall checks (2 mm for the rod, 3 mm for the cases) were chosen for the check and are not taken from a standard.

## Rod stress tests (issue #50)

Criteria, assumed figures, loads and results are in [`checks/results-1797979430-1568/criteria.md`](checks/results-1797979430-1568/criteria.md), written before and after solving; the solver's output is in `tests_final.txt` and `trial_whole_rod.txt` beside it. Every result is an estimate for one part under a steady load.

| Test | Load (calculated) | Factor | Needed | Result |
|---|---|---|---|---|
| Rod pull, 9,000 rpm | 12.4 kN | 1.77 | 1.5 | estimated pass |
| Rod pull, 10,500 rpm | 16.9 kN | 1.30 | 1.5 | fail |
| Rod firing load | 36.3 kN | 1.63 | 1.5 | estimated pass |
| Cap pull, 9,000 rpm | 16.3 kN | 1.84 | 1.5 | estimated pass |
| Cap pull, 10,500 rpm | 22.2 kN | 1.35 | 1.5 | fail |

The factor falls to 1.5 at about 9,800 rpm (calculated: loads go with speed squared). Assumed: 4340 steel at 1,000 MPa yield; 8 MPa peak cylinder pressure; allowable peak stress 0.33 of yield for the repeated pull and 0.5 for the firing load. Masses are as drawn (measured in the model): piston group 283.8 g, rod half 338.7 g. The bolts, threads and preload are not tested.

## Changed in this version (issue #52)

The owner saw large solid volumes in a section on x = 82.8 mm. The solid metal was behind the chest floor and gearbox face, which the section showed as plates.

1. Chest floors, both halves: thinned from 10 mm to 5 mm, with islands kept round bearings, screws and oilways.
2. Bore blocks, both halves: pockets from the chests beside and behind each bore.
3. Pivot wall and lower rear mount lug, both halves: one pocket below the pivot and one in the lug, leaving 8 mm round the mount bore.
4. Left half: the block beyond the end of the scavenge well. Right half: the pump block and two floor blocks, leaving 5 mm to the pressure drilling, relief valve thread, pump pocket and tank feed.

Thick metal that stays, with the reason, is listed in `lumps_case_left_after.txt` and `lumps_case_right_after.txt`: the deck flanges, stud bosses and lay shaft boss (head clamp load); the pivot wall (no pivot load has been checked); the right-half floor (four drillings and the pump pocket run through it); the front lower corner on the left (galleries and filter foot); the mount lugs and the output bearing boss.

Checks re-run at this version: oil path open with no blocked point in 676; drilling-wall output identical before and after; no joint screw hole loses metal at 2.0 or 3.0 mm; no probed point behind the bolt-head groove lost metal; no overlaps at rest or in the quick motion check.

## Changed in the previous version (issue #50)

1. Rod: bolts moved out 1 mm to 25.5 mm from the centre; small end has 7 mm of metal round its bore (was 5.5); two 2.5 mm oil holes 40° either side of the top replace one at the top, where the pull test peaked; the shank flares to 32 mm at the big end.
2. Cap: crown 12 mm thick (was 6.5); bolt seats 14 mm below the joint.
3. Cases: a groove 1.5 mm deep and 14 mm wide in each crank chamber, at 62.5 mm radius, in line with the bolt heads. Without it the cap's seats could not be lowered and the cap failed beside the pockets.
4. Bolt: M8 x 1 x 32, 14 mm of thread engaged.
5. Mass: rod half 338.7 g (was 299.9 g), cap 127.5 g (was 75.2 g).

The changes for the safety review (issue #23) are listed in the commit that brought in version `1797976742-71da`.

## Known faults in this snapshot

1. Cases: neither half has been stress-tested with its pockets, including the pivot wall and the mount lug. Pockets that open into the chests will hold oil, and no drains are drawn. Casting draft and core support are not considered (issue #14).
2. Rod: fails the pull criterion at 10,500 rpm, so the rev ceiling stays at 9,000 rpm. The bolt head is drawn 5 mm high; a standard twelve-point head is about 8 mm (recalled) and would need the case groove about 3 mm deeper. Bolts, threads and preload are not tested; socket access to the bolt heads is not checked. Balance is not re-estimated for the heavier rod (issue #12).
3. Oil filter: the element is small (30 x 12 x 24 mm), its area against the pump's flow is not calculated, and no bypass valve is drawn.
4. Both oil galleries cross the case joint, sealed only by the joint sealant.
5. Crank: each journal's oil hole is on the side that takes the firing load. Its effect on the bearing film and on fatigue is not checked.
6. Breather: no oil separator. The union stands 4.75 mm behind the case's rear face; its room under the frame is unchecked.
7. Screw torques are not set; clamp load and joint sealing are not calculated; spot faces are not drawn.
8. Two joint screws stand 23.5 mm and 25.6 mm from the swingarm pivot centre (calculated from the screw table), and the sprocket guard's rear wall about 13 mm (reported by the safety review; not re-measured). The swingarm is not drawn, so that room is unchecked.
9. Cover, cam-cap and clutch-spring screws are not drawn; nor are seals, chain guides, tensioners, the clutch release mechanism and selector internals.
10. Cam profiles have no ramps; the exhaust lobe is 6 mm wide.
11. The front exhaust valves stand 0.29 mm further into the chamber than the rear at firing top dead centre.
12. The crank as drawn has 31% of the counterweight that would make the shaking force smallest (calculated, `tools/cranktrain/results.md`). The comment in `source/crank.part.txt` says about three quarters; the calculation does not support it.

Item 1 belongs to issue #14, item 2 to #12, items 3 to 6 to #13, item 7 to #14, item 8 to #2, item 9 to #14 and #15, items 10 and 11 to #11, item 12 to #12.
