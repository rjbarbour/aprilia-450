# Model source

Snapshot of the second-pass draft of the 77° V-twin, taken on 2026-12-26 from the claude.ai 3D Builds design at version `1798252062-0074`. Every design file here is from that version. Version `1798075416-7866` added the chain guides, decompressor, starter clutch and gearbox seals and cleared the frame (issues #15 and #138, decision D-22). Two small corrections followed. Version `1798076302-4671` moves the drain hole of the crankcase breather valve by about 0.06 mm, to the place set in `cases.py` (issue #13). Version `1798076913-7245` makes the rocker follow the decompressor's pin when the starting state is chosen; no solid changes. The build was repeated for both, with the same bodies and mass. The other checks on `1798075416-7866` were not repeated. Version `1798080941-3543` strengthens the two upper frame mount lugs (issue #14, decision D-23). The build, the thinnest wall and the gaps from the new metal to the barrels were measured again on it. Version `1798081553-3c7a` adds the oil feeds to the cylinder heads, the chest drains and the larger tank feed (issue #160, decision D-24). It also makes the live design set the height of the decompressor lift pin as `main` does. The build, the oil passages, the gearbox flood check and six crank angles were checked again on it. Version `1798083675-4022` takes 0.4 kg of surplus metal out of the lay shaft, the lay gear, the oil pump gear, the left cover and the mount spacer (issue #167). Version `1798084603-bdfc` corrects the cylinder heads (issue #162, decision D-27). The build, eight crank angles, the oil passages, the coolant path and the chamber volume were checked again on it. Version `1798085127-268e` fastens the throttle bodies, the stator and the clutch basket, and gives the exhaust outlets their sockets and lugs (issue #173, decision D-28). Version `1798085376-187e` differs from it only in the torque curves of the Try it tab (issue #162). Version `1798085895-1e16` adds a cast tube beside the rear head's oil drilling (issue #14). Version `1798086468-c6b7` holds the main shells, the crank, the camshafts and the lay shaft in place, and draws the dowels, keys and small valve parts (issues #181 and #115, decision D-29). The build, ten crank angles, the clearances and the interface were checked again on it. Version `1798087568-0cc2` adds the oil cooler and narrows the barrels' jackets (issues #156 and #182, decisions D-37 and D-32). Version `1798088478-64d1` changes the side cover screws and the output shaft's bearings (issues #173 and #116, decision D-33). Version `1798089238-b311` adds the crank's balance plugs, the rods' bushes and the rest of the water pump (issues #12, #13 and #170). Version `1798090887-3062` adds the clutch's springs and release and parts the cooler's two hoses (issue #183, decision D-40). The build and the clutch's released and worn positions were checked again on it. Version `1798093259-9dc0` gives the exhaust rockers a roller and new exhaust lobes and springs (issue #11, decision D-41). The build, 55 crank angles of the cylinders and crank, the contact list and the decompressor were checked again on it. Version `1798100622-72be` pushes the clutch release straight along its axis (issue #227). Version `1798103462-e7ac` widens the feet of the upper mount lugs, reshapes the coolant space over the exhaust ports, rounds the edge of the chamber roof and corrects the water pump spacer (issues #14 and #170, decision D-42). Version `1798100390-4726` held the first of these changes, but its left lug touched the rear cam chain. The build and ten crank angles were checked again on `1798103462-e7ac`, and the contacts were recorded again. Version `1798116223-cf5a` thickens the second bearing wall in both case halves (issue #14, decision D-44). The build and ten crank angles were checked again on it, the contacts were recorded again, and both walls were solved again. Version `1798126819-3b4d` corrects the faults that the repeat review found (issues #238, #239, #240, #242 and #244, decision D-46). The build, ten crank angles, the contacts, the port walls, the coolant space, the plug and the clutch were checked again on it. The cam boxes, the rockers, the port areas and the head's strength were checked on working copies whose heads differ from it only in the dowel holes of the cam caps. Version `1798129348-24b3` moves the water pump's drain hole midway between the two seals and changes the build step for it. The build ([record](checks/results-1798129348-24b3/build.txt)) and the contacts were repeated for it. Version `1798137135-009c` gives the case halves their casting radii, a third ring dowel and a thicker wall beside the gearbox, and gives the cylinder heads a stronger alloy and a pocket in the coolant space (issues #14 and #249, decisions D-47 and D-48). The build, ten crank angles ([record](checks/results-1798137135-009c/build.txt)) and the contacts were checked again on it, and both bearing walls and the head were solved again. Version `1798138178-9d49` corrects the casting and heat treatment steps of the heads for the new alloy. No solid changes in it, and the build was repeated. Version `1798138273-d8d2` gives both cylinders a stronger exhaust rocker and an 8 mm wide roller (issues #248 and #233, decision D-49). The build ([record](checks/results-1798138273-d8d2/build.txt)) and the contacts were repeated for it. The ten crank angles were not; the gaps round the rocker were measured at 56 crank angles instead, before the changes of decisions D-47 and D-48 to the case halves and heads. Version `1798138598-88ef` corrects two build steps, which now name the third case dowel. No solid changes in it. Version `1798158310-d662` strengthens the alternator rotor's joint and adds the crank position sensor (issues #243 and #241, decision D-52). The build was repeated and the gaps round the new parts were measured on it. Version `1798161279-c80a` gives the cam chain's tensioner blades a steel body, the chain guides a foot and the stator's screws shallower holes (issue #279, decision D-65). The build ([record](checks/results-1798161279-c80a/build.txt)) and the contacts were repeated for it, and the gaps round the blades and guides were measured with a new chain and with a worn one. Version `1798171408-44dd` combines the changes to the case halves of issues #14, #207, #252, #259, #260, #13 and #278 (decisions D-53, D-55, D-59 and D-61 to D-64), the tensioner blade's new end (issue #279, D-65) and the lighter cylinder heads (issues #249 and #208, D-58). The build ([record](checks/results-1798171408-44dd/build.txt)), the contacts, the exact overlap check, the oil passages and the metal below the studs were checked on this shape. The exact check lists eleven threads, press fits and close fits, the same ones as before the change. The 543 clearances at twelve crank angles were measured just before the last corners of the case halves and the depth of two screw holes in each head were changed. Three places of the case halves were still open in it. Version `1798169773-fb0b`, saved about half an hour before it, had a hole between the crank chamber and the alternator chest in the left case half, and should not be used. Version `1798172564-26d1` draws the gear selector, and the seals that were missing, as separate parts, puts the gears in the original's order and gives the input shaft a roller bearing at the clutch end (issue #261, decision D-61). The build ([record](checks/results-261/build.txt)), the contacts and the gearbox flood check were repeated for it. The ten crank angles were not. Version `1798173832-a911` brings in the stronger crank with its moved oil hole (issues #258 and #299, decision D-66), the rods with bolts that are on sale and pins for the caps (issue #259, D-60), and the piston with rounded pin bosses and narrower rings, with a small-end bush whose bore opens towards each end (issue #250, D-73). The build ([record](checks/results-1798173832-a911/build.txt)) and the contacts were repeated for it. The gaps from the rods to the case halves were measured before the last changes to the case halves, and the clearances at other crank angles were not measured again. Versions `1798173152-fc80` and `1798173458-2118`, saved up to 12 minutes before it, have the same shapes, but some steps of their Build it tab gave older sizes for the rod caps, the crank's oil holes and the piston. Version `1798175235-6193` has the same files as `1798173832-a911`. Version `1798175547-90c2` is the second save of the case halves. It gives the gearbox input shaft a larger left bearing (issue #294, decision D-71). It draws the oil pump, the piston oil jets, their valves and the strainers as parts that can be made (issue #296). It thickens the left end wall of the gearbox (issue #207, D-63), rounds the floors of two pockets, fills two small ones and removes the thin edge at the rear top of both halves (issue #14). The build ([record](checks/results-1798175547-90c2/build.txt)), the contacts, the gearbox flood check, the oil that each chest holds, and the metal round the new bearing were checked on this shape. The gaps round the crank train were measured through a full turn, and the oil passages and coolant path were checked, before the pocket floors and the end wall changed. Version `1798177608-8e28` thickens the ring round the output shaft's bearing in the right case half, cuts the selector's plate back to clear it, gives the seats of the right half's two gearbox bearings rounded corners, and draws those bearings with a corner of 1 mm (issue #207, D-63). The build ([record](checks/results-1798177608-8e28/build.txt)) and the contacts were repeated for it. The gearbox flood check was repeated and gives the same result ([record](checks/results-207/gearbox_flood.txt)). An independent check found no contact in the gearbox through 720 degrees, no gap that changed by more than 0.03 mm, and free movement of the selector in every gear. Version `1798244417-5ef5` widens the holes of the four piston oil jets from 1.05 to 1.25 mm, gives the valve in the jet pipe's hollow screw a separate seat ring, and gives the other two jet valves a groove that holds the spring (issue #312, D-72). The build ([record](checks/results-1798244417-5ef5/build.txt)), the contacts, the oil passages, the pump's ways and the jets through a full turn were checked again for it. Version `1798252062-0074` joins eight changes. The piston's oil jets lose less pressure, and the oil pump's relief valve opens at 600 kPa (issue #316). The stator is shorter, with a new winding and magnets, and the alternator cover holds it on longer pads (issue #286, D-74). The starter's gears turn the crank with a ratio of 34 to 1, and its clutch has a listed size (issue #209, D-75). The piston's ring belt is thicker and its compression rings are 2.3 mm wide (issue #250, D-73). The pockets for the bolt heads in the rod caps are wider, with larger radii (issue #317, D-60). In the case halves a groove runs along the roof of the recess at each lower rear mount, and in the left half the corner beside the left main bearing's wall is filled (issue #14). The left half also has a larger radius beside the sprocket guard's upper boss (issue #207). The build steps now include blending the exhaust ports by hand (issue #309) and name the ignition coils and the tools for the rear spark plug (issue #304, D-76). The build ([record](checks/results-1798252062-0074/build.txt)) and the contacts were repeated for it.

Nothing here has been built. The model is a draft with known faults, listed at the end of this file. Someone qualified must check the design before anything is made or run.

## What is here

| Folder | Contents | Count |
|---|---|---|
| `source/` | The design as the 3D Builds page reads it: `main.asm.txt`, nine sub-assembly files, 211 part files, the two tabs (`try_it`, `build_it`), five stress-test set-ups (`*.test.txt`), `design.json`, `change.json`, `saved-views.json`, and `manifest.txt`, which says which version of the 3D Builds geometry kernel builds the design | 231 files |
| `generators/` | Python scripts that write some of the source files, a test of them, and the ten data files they pass between them: `screws.json`, `oil.json`, `fits.json` and `cover_screws.json` (written by `cases.py`), `chainpath.json` (by `chainpath.py`), `cooler.json` (by `cooler.py`), `coolant.json` (by `coolant.py`), `ports.json` (by `ports.py`), `pump.json` (by `pump.py`) and `camlobes.json` (by `camlobes.py`) | 24 files |
| `checks/` | Scripts that measured the figures quoted in the issues: chamber volume, valve-to-piston gap, wall thickness, metal round each drilling and screw hole, rays cast along the oilways to find a break-out, the open oil path from pump to rod bearings, and rod-to-case gaps through a crank turn, and a comparison of two versions (`compare.py`), which also measures the injector gaps, a list of the parts that touch (`contacts.py`), a search for ways out of the cam boxes (`camboxleak.py`), the metal between the ports and the coolant (`portwalls.py`), the sharp edges in the exhaust ports (`portedges.py`), the starter gears (`starter_gears.py`), and the room for the spark plug tools under the frame (`plugroom.py`) | 62 scripts and three tests, with their recorded outputs for each version |
| `contacts/` | For each engine model, the contacts and small gaps that `checks/contacts.py` measured, and the exceptions with their reasons | 2 files |
| `original/` | The source of two other models, the unmodified and the modified RXV 450 engine, which share their parts. [Its own README](original/README.md) describes them; nothing else in this file applies to them except the build tool | 13 files, without the case halves |
| `shared.json` | Each dimension that several files repeat, once, with every place that repeats it | 244 dimensions |
| `paths.py` | Where the scripts find the design, their working files and the build tool | |

The source is written in Partdown, the design language of 3D Builds. Lengths are in millimetres, Z is up. Each file carries a `.txt` suffix because the design stores it that way; inside the files the suffix is left off.

Not in this folder, by decision: the built meshes (`design.mesh`, `preview.mesh`), which the build tool regenerates, and the build tool itself, which belongs to 3D Builds and is supplied by the design when it is opened.

## Set up the build tool

The scripts that measure the model run the 3D Builds command, which belongs to 3D Builds and is not in this repository. It needs Node 22 or later.

1. Open a 3D Builds design of your own in Claude, or ask for a new one made from `source/`, and ask Claude to copy that design's `artifact-type/` folder to disk and to make the command its instructions describe, a short script that checks `cli.mjs` and runs it.
2. Set `ENGINE_CAD` to that script's path.
3. To measure files other than `source/`, set `ENGINE_PROJECT` to their folder. Working files go in `model/scratch/`, which Git ignores, or in the folder named in `ENGINE_SCRATCH`.

One absolute path is outside this arrangement. `tools/strength/head/flow/run.sh` looks for OpenFOAM in `/usr/share/openfoam`, where the Debian package puts it. Set `WM_PROJECT_DIR` if yours is elsewhere.

Every script finds these through `paths.py` and runs from any folder. A script stops with the command's own message when a measurement fails, so it cannot report the last run's figures. The Python packages they need are in `.github/requirements-ci.txt`. Two runs of the same check at once need a scratch folder each, because a check's working files have fixed names.

## Before and after a change

`checks/compare.py` shows whether two versions measure the same. It records every body's extents, volume and mass, the overlaps the build reports, and 543 gaps: the crank, rods, caps, bolts and pistons to what is round them at 30° steps through one crank turn, each valve to its piston at five angles through overlap, and the injectors and throttle bodies as drawn.

```
python3 model/checks/compare.py record before.json                  # before the change
python3 model/checks/compare.py record after.json                   # after it
python3 model/checks/compare.py compare before.json after.json
```

A record took about two and a half minutes on four processor cores (measured). Two records of the same files were identical, and a trial copy with the piston crown raised by 0.05 mm was reported as different, with the pistons, their rings and the valve gaps named (both measured on 2026-12-23; the trial's output is [`checks/results-1798066010-f93a/compare_trial.txt`](checks/results-1798066010-f93a/compare_trial.txt)). The record for version `1798066010-f93a` is [`checks/results-1798066010-f93a/measurements.json`](checks/results-1798066010-f93a/measurements.json). The record for the files here is [`checks/results-1798072148-e299/measurements.json`](checks/results-1798072148-e299/measurements.json) (measured on 2026-12-24). A gap is sampled, so a clash between two of the angles is not seen.

## Which parts touch

`checks/contacts.py` lists every pair of parts that touch, and reports any part that touches nothing. The build tool reports overlaps but not gaps, so a part that floats does not show in a build.

```
python3 model/checks/contacts.py record custom     # after any change to source/: about ten minutes, or five if few parts changed; needs the 3D Builds command
python3 model/checks/contacts.py check             # judge the committed records: needs only Python
```

Run `record` after every change to a part or assembly file, and commit [`contacts/custom.json`](contacts/custom.json) with the change. `tools/checks.sh` runs `check` on every pull request. It does not measure, because the 3D Builds command is not in this repository. It fails if the model has changed since the record was made; a change to a comment line does not count.

Two parts count as touching when the gap between them, as drawn, is 0.06 mm or less. That limit is chosen for the check (assumed), to fall between two gaps measured in the model: the running fits leave up to 0.05 mm, and the next gap up is 0.09 mm ([`contacts/custom.json`](contacts/custom.json), which lists every gap up to 1 mm). The build tool states that its meshes for this check are within about 0.01 mm of the true surface (documented, in the tolerance it writes with each mesh), and the script stops if one is coarser than 0.02 mm (assumed limit). `check` fails for each of these:

1. A part that touches nothing, or a group of parts that touches only itself.
2. A part or group that only rubber joins to the engine. A rubber seal does not hold a joint together.
3. A pair in the `must_touch` list that does not touch.
4. An entry in the exceptions file that no longer applies, so that the entry goes when the fault is corrected.
5. A cam chain within 1 mm of a part that its `keep_clear` entry does not list. This rule was added after a new wedge on the case touched the rear chain and the check did not report it (issue #14).

[`contacts/custom.expected.json`](contacts/custom.expected.json) holds the exceptions, each with its reason. `loose` lists parts for the first two rules, and `must_touch` lists the required contacts. A `fault` in a `must_touch` entry marks a contact that is known to be missing. An exception marked "Fault" is still a fault, and names the issue that owns it.

**Limits.** The check looks at the drawn position only. It does not show that a part is fastened: the starter motor touches its gear and nothing else, and was found by its `must_touch` entry. It does not show that the right faces meet: before issue #162, studs 1 and 3 of each cylinder touched the head although their nuts stood clear of it (measured on version `1798083675-4022`).

To check another engine model, give the record a name and the model's folder: `contacts.py record unmodified FOLDER`. It then has its own two files in `contacts/`.

## Change a shared dimension

A Partdown file cannot read a value from another, so a size that two parts share is written in both. [`shared.json`](shared.json) holds each such size once, marked with where it comes from, and lists every place that repeats it.

```
python3 model/generators/shared.py            # after changing a value in shared.json: write it everywhere
python3 model/generators/cases.py             # then ports.py, camlobes.py and asm.py, then a build
python3 model/generators/shared.py --check    # change nothing; report a copy that disagrees (part of tools/checks.sh)
```

- Change a listed size there and not in a part file: the check reports the difference, and the next run would write the old value back.
- A line that is renamed or reworded is reported as missing, so that its entry is brought up to date.
- When a new part repeats an existing size, add the place to `copies`. Nothing finds an unlisted copy by itself.
- The deck height, cylinder angles, mounts, output shaft and ports are not in it: [`tools/interface/`](../tools/interface/README.md) compares every copy of those with the reference data.
- Agreement is not fit. A size may still need others to change with it, so build and compare as above. An 80 mm bore, for one, also needs its own deck height, rod or piston (issue #33).

## Which files are generated

`shared.py` writes the shared dimensions into the files below and is described above. Nine generators write whole files or marked blocks. Run `pump.py`, `cases.py`, `cooler.py`, `coolant.py`, `chainpath.py`, `ports.py`, `camlobes.py` and `asm.py` in that order, then build.

1. `cases.py` writes `case_left.part.txt`, `case_right.part.txt`, `breather_separator.part.txt`, `breather_seal.part.txt`, `jet_pipe.part.txt`, `screws.json`, `oil.json`, `fits.json` and `cover_screws.json`, and the marked blocks of screw bosses and holes in `left_cover.part.txt` and `right_cover.part.txt`. It holds the tables of joint screws and cover screws, and the oil gallery positions. It reads `pump.json`, and imports `pistonjets.py`, which works out the piston jets' places.
2. `chainpath.py` works out the path of the cam chains, how far the tensioner blade turns as a chain wears, and where the guide, the blade and the tensioner bolt on. It writes `cam_chain.part.txt`, `chain_guide.part.txt`, `chain_blade.part.txt` and `chain_blade_face.part.txt` whole, one marked block in `barrel.part.txt` and one in `head.part.txt`, and `chainpath.json`.
3. `asm.py` reads `screws.json`, `oil.json`, `pump.json`, `coolant.json` and `chainpath.json` and writes `main.asm.txt`, the nine sub-assembly files and `drive_link.part.txt`.
4. `ports.py` writes the port lines inside `head.part.txt` (the two branches, the fork and the face bore of each port) and `ports.json`. The rest of `head.part.txt` is edited by hand; do not hand-edit the block it marks as generated.
5. `camlobes.py` writes the two lobe shapes and three comment lines inside `camshaft.part.txt`, and `camlobes.json`. It takes the inlet lift curve from [`tools/cam/candidate-lift.csv`](../tools/cam/candidate-lift.csv) and the curve's proportions from `tools/cam/inputs.json`; `camgeom.py` holds the rocker geometry it uses for the exhaust lobe, and the two figures that `asm.py` and the lift check share with it: each camshaft's timing and the exhaust valve's travel per turn of the rocker. The rest of `camshaft.part.txt` is edited by hand. It needs the cam library that `tools/cam/requirements.txt` names. Run on these files it changes none of them (checked on 2026-12-24).
6. `cooler.py` reads `oil.json` and writes `cooler.json`, `cooler_hose_in.part.txt`, `cooler_hose_out.part.txt` and `cooler_bracket.part.txt`.
7. `coolant.py` writes `coolant.json`, `coolant_hose_front.part.txt` and `coolant_hose_rear.part.txt`, and one marked block each in `water_pump.part.txt` and `barrel.part.txt`. Run it before `asm.py`, which places the hose clips from `coolant.json`.
8. `pump.py` writes the seven `oil_pump*.part.txt` files except `oil_pump_gear.part.txt`, and `pump.json`. Run it after `shared.py` and before `cases.py`.
9. `rodloads.py` writes the five `*.test.txt` set-ups, and in the scratch folder `loads.json` and a trial copy of the model with the rod in one piece. It needs the build tool. Run it when a mass in the crank train changes. The build tool rewrites each set-up when it runs the test: it names the loaded faces and adds the part's material and size. The files here are in that rewritten form; their loads, allowances and target equal what its formulas give for the masses at version `1798065286-629b` (worked out by hand). The cap's 0.59 allowance is the generator's default.

To write to a copy instead of `source/`, set `ENGINE_PROJECT` to its folder; the data files are still written beside the scripts. `generators/test_generators.py` runs `cases.py`, `cooler.py`, `coolant.py`, `chainpath.py`, `ports.py` and `asm.py` on a copy and fails if any committed file would change. It leaves out `camlobes.py`, which also needs `tools/cam/` and the cam library.

`tryit.py` stands apart from the build order above. It writes the throttle control, the dyno pull and the torque map in `try_it.tab.txt` from [`tools/airflow/curves.csv`](../tools/airflow/curves.csv), with part throttle scaled from [`tools/cylinder/cases.csv`](../tools/cylinder/cases.csv). The figures are calculated and unmeasured. `--curves FILE.csv` reads other curves with the same columns. Run it after either file changes, and do not edit those lines of the tab by hand.

Comments in the source that name a script as `gen/…` mean the one of that name in `generators/` or `checks/`. The scripts that wrote the first versions (`parts2.py`, `cam.py`, `cam3.py`, `build.py`) and the ones that served a finished renaming (`retab.py`, `cmpbodies.py`) were removed in issue #35, because running one would have overwritten later work; they are in the Git history.

These part files are edited by hand and have no generator: `piston`, `inlet_spacer`, `inlet_o_ring`, `inlet_screw`, `stator`, `stator_winding`, `stator_screw`, `clutch_bush`, `roller_bearing`, `output_collar`, `output_shaft`, `output_sprocket`, `clutch_hub`, `clutch_pack`, `pressure_plate`, `throttle_body`, `injector`, `bearing_plate`, `plate_screw`, `oil_seal`, `rod`, `oil_spigot`, `sprocket_guard`, `rotor`, `case_screw_m6`, `case_screw_m7`, `circlip`, `shell_pin`, `ring_dowel`, `dowel_pin`, `woodruff_key`, `parallel_key`, `primary_nut`, `low_head_screw`, `spigot_ring`, `bronze_washer`, `valve_collets`, `valve_shim`, `valve_guide`, `stem_seal`, `crank`, `rod_bolt`, `oil_filter`, `main_shell`, `pin_circlip`, `filter_element`, `reed_valve`, `reed_screw`, `oil_plug_flush`, `relief_valve`, `fuel_cap`, `fuel_cap_screw`, and every other part file not named above.

## Which copy is the record

This folder on `main` is the record (decision D-19). The 3D Builds design is the working copy of whoever holds the turn to save it. A turn starts by comparing the design's files with this folder, and ends with a pull request that brings the changes back. One session saves at a time.

## What does not work from a fresh clone

1. **Measurements.** They need the 3D Builds command, which is set up as above from an open 3D Builds design.
2. **Scan scripts.** The scripts in `tools/scan/` read the engine scan and the frame scan, which are third-party files and are not in this repository. `output_shaft.py` also needs the output of `an.py` and `cloud.py`, run in that order. [`tools/scan/README.md`](../tools/scan/README.md) gives the inputs and the commands, and [`MANIFEST.md`](../MANIFEST.md) says where to get the scans.
3. **Room for the spark plug tools.** `checks/plugroom.py` also reads the part files of the [bike mock-up](https://claude.ai/artifact/Xs11AvuifEYYvqntD454jF), which is a separate 3D Builds design. Give it the folder that holds them.

Everything else, `tools/checks.sh` included, runs without them.

## Figures for this snapshot

Measured in the model unless marked. The printed output behind each figure taken at this version is in [`checks/results-1798033873-c4ae/`](checks/results-1798033873-c4ae/) or, for rows this version did not touch, in the results folder of the version that last measured it ([`checks/results-1797979430-1568/`](checks/results-1797979430-1568/), [`checks/results-1797976742-71da/`](checks/results-1797976742-71da/)); the file is named in the last column. "Not re-measured" means the figure was taken at version `1797969883-526f` and the parts it depends on were not meant to change since.

| Quantity | Value | Output file |
|---|---|---|
| Bodies and mass as drawn | 588 bodies, 40.09 kg (was 40.36 kg) | `results-1798252062-0074/build.txt`; before: `results-209/build.txt`, `results-1798244417-5ef5/build.txt`, `results-1798177608-8e28/build.txt`, `results-1798175547-90c2/build.txt`, `results-1798173832-a911/build.txt`, `results-261/build.txt`, `results-1798171408-44dd/build.txt`, `results-1798163275-38eb/build.txt`, `results-1798162274-6564/build.txt`, `results-1798161279-c80a/build.txt`, `results-1798158310-d662/build.txt`, `results-1798156838-e9d7/build.txt`, `results-1798138273-d8d2/build.txt`, `results-1798137135-009c/build.txt`, `results-1798126819-3b4d/build.txt`, `results-1798116223-cf5a/build.txt`, `results-1798103462-e7ac/build.txt`, `results-1798100622-72be/build.txt`, `results-1798093518-bb37/build.txt`, `results-1798093259-9dc0/build.txt`, `results-1798090887-3062/build.txt`, `results-1798087568-0cc2/build.txt`, `results-1798086468-c6b7/build.txt`, `results-1798085895-1e16/build.txt`, `results-1798085127-268e/build.txt`, `results-1798084603-bdfc/build.txt`, `results-1798083675-4022/build.txt`, `results-1798081553-3c7a/build.txt`, `results-1798080941-3543/build.txt`, `results-1798075416-7866/build.txt`, `results-1798072148-e299/build.txt`, `results-1798071962-5505/build.txt`, `results-1798066010-f93a/build.txt`, `results-1798065286-629b/build.txt`, `results-1798043944-db66/build_after_merge.txt` |
| Crank mass and unbalance, without the balance plugs | 2,755 g with the plugs' holes and the webs of D-66, measured; its unbalance is 8,779 g mm. The plugs add 246 g and bring the unbalance to 19,898 g mm (calculated, `tools/cranktrain`). Before D-66: 2,718 g and 20,096 g mm. Before the holes: 2,829 g; about 14,204 g mm away from the crankpin (was 2,820 g; 14,182 g mm). The unbalance is calculated from the last measured figure and the new key slot | `results-1798086468-c6b7/build.txt`; before: `results-1798071962-5505/crank_mass.txt`, `results-1798065286-629b/crank_mass.txt` |
| Shaking force at 9,000 rpm | 4.3 kN; 3.9 kN with the best counterweight for these rods; calculated | `tools/cranktrain/results.md` |
| Crank webs, least gap | to the case 1.50 mm; to a piston 6.75 mm | `results-1798065286-629b/clearances.txt`; again in `results-1798071962-5505/measurements.json` |
| Case halves | left 4.40 kg (was 4.50), right 4.53 kg (was 4.67) | `results-1798171408-44dd/build.txt`; before: `results-1798116223-cf5a/build.txt`, `results-1798103462-e7ac/build.txt`; `results-1798093518-bb37/build.txt`; `results-1798080941-3543/build.txt`; `results-1798075416-7866/build.txt`; before: `results-1798071962-5505/build.txt`, `results-1798066010-f93a/build.txt` |
| Main bearing tilt over 24 mm under the 8 MPa firing load, largest | 5.1 µm (was 5.3, and 45.1 before the second wall), calculated | `results-1798071962-5505/bearing_tilt.txt`; before: `results-1798066010-f93a/bearing_tilt.txt`, `results-1798043944-db66/bearing_tilt.txt`, `results-1798042259-4cfb/bearing_tilt.txt` |
| Bearing wall fatigue factor, full throttle, lowest | On a finer mesh of each wall, with the shells pressed in: 1.54 left and 1.58 right on the upper torque estimate (was 1.24, 1.31, at square corners that now have radii), and 1.70 and 1.72 on the 42 N m curve (was 1.32, 1.44). Target 1.5 (assumed); calculated | `results-1798137135-009c/case_strength.txt`; before: `results-1798116223-cf5a/walls.txt`, `results-1798103462-e7ac/wall_crank_upper_torque.txt`, `results-1798089238-b311/wall_press_fit.txt`, `results-1798085895-1e16/wall_by_speed.txt`, `results-1798071962-5505/wall_fatigue.txt`, `results-1798066010-f93a/wall_fatigue.txt` |
| Upper frame mount lugs, load each carries at a fatigue factor of 1.5 | left 1.3 to 1.4 kN fore and aft, 2.7 to 3.1 kN vertically; right 1.4 to 1.7 and 1.8 to 2.4 kN; the ranges come from three mesh sizes; calculated, for a load that reverses, with an assumed fatigue strength of 52.5 MPa | `results-1798103462-e7ac/lug_load.txt`; before: `results-1798080941-3543/lug_load.txt` |
| New lug metal to the barrels, least gap | left 2.8 mm (was 4.7), right 1.4 mm (was 2.4), between points of the surface meshes | `results-1798103462-e7ac/barrel_gaps.txt`; before: `results-1798080941-3543/barrel_gaps.txt` |
| Cylinder head, lowest fatigue factor where the cycle reaches tension | 1.65 at 9,000 rpm and full throttle (1.67 on a coarser mesh), 1.62 with the studs tightened 15% more, 2.01 with all metal at 100 °C; target 1.5 (assumed). With the lower strengths from plain tension tests: 1.41. Calculated with the pull of hot studs, 29.3 kN each at full throttle, and with the edges of the coolant space, the gasket face and the exhaust outlet meshed at 0.7 to 1.0 mm (decision D-58). The head before has 1.44 with the same forces; its record of 1.56 used the pull of cold studs | `results-1798171408-44dd/head_strength.txt`; before: `results-1798156838-e9d7/head_strength.txt` |
| Cylinder head, highest temperature between the exhaust valves | 260 °C at 9,000 rpm and full throttle, 199 °C at a steady 70 mph; calculated | `results-1798171408-44dd/head_strength.txt`; before: `results-1798156838-e9d7/head_strength.txt` |
| Share of case metal in walls over 6 mm | left 27% (was 34%), right 33% (was 43%), on a 2.5 mm grid | `thick_case_left_after.txt`, `thick_case_right_after.txt` and the two `_before` files |
| Metal under each head stud hole | 7.4 mm or more on all 24 lines probed (was 6.4) | `results-1798171408-44dd/studwall.txt`; before: `stud_walls_rerun.txt` |
| Cylinder studs | Tightened to 21 kN each (was 26.5); 29.3 kN at full throttle with a hot engine; factor of the case's thread on yield 1.66 there; calculated | `results-1798171408-44dd/stud_clamp.txt` |
| Rev ceiling parameter | 9,000 rpm (`source/crank.part.txt`, `rev_limit`); a draft value, see decision D-10 | none: a parameter |
| Oil path, pump to both rod bearings, and the crankcase breather | no blocked point in 1,157 sampled; least distance from metal along a passage 0.40 mm, in the groove of each main shell, which is 0.83 mm deep | `results-1798171408-44dd/oilpath.txt`; before: `results-1798075416-7866/oilpath.txt` |
| Metal round each crank drilling | more than 1.5 mm, except where drillings meet or break out as intended. Not re-measured at the corner between web and pin, where 2.5 mm was left round the earlier 5 mm drilling | `results-1798071962-5505/crankoil.txt`; before: `crankoil.txt`, `min_wall.txt` |
| Breather union to the rear exhaust port face centre | 86.9 mm; to the rear head's nearest metal 84.5 mm | `breather_to_exhaust.txt` |
| Rod, cap or bolt head to case, least over a crank turn at 10° steps | rod 1.62 mm, cap 1.83 mm, bolt head 1.85 mm, against a 1.5 mm criterion (assumed) | [`rodsweep.txt`](checks/results-1798156838-e9d7/rodsweep.txt) |
| Piston skirt to case, least over a crank turn at 30° steps | 1.12 mm, near the bottom of the stroke; unchanged from the previous version and below the 1.5 mm used for the rod | `rodsweep.txt` |
| Rod walls | 2.5 mm between each bolt hole and the big-end bore (was 1.50); 3.8 mm from each bolt-head pocket to the bore in the cap (was 1.16), both reported by the model work; 3.3 mm since D-60 (calculated). Thinnest anywhere: rod 2.00 mm, cap 1.95 mm, each outside a bolt hole; the cap fails the 2 mm check. Since D-60 the bolt holes are 8.3 mm, which takes 0.15 mm more from the walls beside them in the cap and the first 4 mm of the rod (calculated) | `min_wall.txt` |
| Metal behind the deeper bolt-head groove (D-60) | nothing lost in the ring 0.5 to 3.0 mm behind the groove's floor | [`groovewall.txt`](checks/results-1798156838-e9d7/groovewall.txt) |
| Thinnest case wall | left 2.0 mm (between the bolt-head groove and the gearbox), right 2.0 mm, both unchanged by the coring and both failing the 3 mm check. New walls from the coring read 4.9 mm; twelve places on the left read 3.7 to 4.0 mm, at the existing bosses round the M7 clearance holes (slices at 1 mm, not exhaustive) | `build_case_left_after.txt`, `thin_walls_new_case_left.txt`, `thin_walls_new_case_right.txt` |
| Oil filter cap, lowest point | z = -97.9 mm against a sump floor at z = -100 mm | `extents.txt` |
| Fuel cap to the other throttle body | 13.8 mm | `fuel_cap_gaps.txt` |
| Overlaps | none at the drawn pose (exact check); none in the quick motion check | `collisions_static.txt`, `move.txt` |
| Torque and power shown in Try it | Custom engine, full throttle, atmospheric inlet: 31.8 N m and 16.6 kW at 5,000 rpm, 26.7 kW at 9,000 rpm. Calculated from assumed inputs by `tools/cylinder`; the scene replays them and is labelled illustrated | `tools/cylinder/cases.csv` |
| Relief valve setting | 600 kPa (assumed) | none: a parameter |
| Valve to piston, least through overlap | inlet 2.17 mm (was 2.04), exhaust 2.54 mm (was 2.52), the same on both cylinders to 0.01 mm; targets 2.0 and 2.5 mm (assumed); rigid valve gear, clearance not modelled | `results-1798072148-e299/gaps_after.txt` |
| Piston valve pockets | inlet floor 4.8 mm below the closed valve face (was 5.28), exhaust 4.2 mm (was 4.6); inlet pockets 36.5 mm across (was 34.5), which leaves 3.5 mm round the 29.5 mm valve head | `source/piston.part.txt` |
| Metal over the top ring groove, under the pockets | inlet 3.26 mm (was 3.07), exhaust 4.75 mm (was 4.38), against 3.0 mm (assumed) | `results-1798072148-e299/topland_front.txt`, `topland_rear.txt` |
| Piston mass | 211.5 g (was 210.5) | `results-1798072148-e299/build.txt` |
| Inlet lobe | lift 7.50 mm; open 114.0 cam degrees at 1 mm lift; centre 50.5 cam degrees after top dead centre (was 48); contact line travels 10.82 mm on a 12.98 mm bucket radius; least radius of curvature 5.23 mm (was 3.19) | `results-1798072148-e299/cam_check.txt`, `tools/cam/results.md` |
| Exhaust lobe | valve lift 6.7 mm (assumed, as the old lobe gave); open 115.0 cam degrees at 1 mm (calculated from the documented RXV timing); centre 51.5 cam degrees before top dead centre (was 48); ramp 0.30 mm; no hollow flank; base circle 12.4 mm in radius (was 14.0); 6 mm wide under a roller 7 mm wide | `results-1798093259-9dc0/cam_check.txt` |
| Lift in the built model against the curves | within 0.02 mm at 72 crank angles over two turns | `results-1798072148-e299/lift_sweep.txt` |
| Inlet port, smallest flow area | 940 mm² (was 938), against 1,015 mm² in the face bore | `results-1798126819-3b4d/port_area.txt`; before: `port_area_after.txt`, `port_area_before.txt` |
| Exhaust port, smallest flow area | 689 mm² (was 667), against 716 mm² in the face bore | same |
| Metal between a port and the coolant, least | 4.09 mm beside the exhaust port (was 1.16, measured by the repeat review) | `results-1798126819-3b4d/portwalls.txt` |
| Metal between the inlet port and the cam box, under the inlet springs, least | 3.37 mm (was 1.31, under the bucket bore) | `results-1798126819-3b4d/portwalls.txt`; before: `bucket_floor_after.txt` |
| Edges in the exhaust ports, before the hand blending in the build steps | a thin lip at the inside of each bend, 45 to 50 degrees at its edge; up to 0.5 mm of aluminium standing in from the seat ring's bore on the other side; ledges of 0.1 to 0.3 mm at the fork; at least 4.1 mm of metal behind each | `results-1798177608-8e28/portedges.txt` |
| Septum nose between the branches of each port fork | 1.5 mm radius (assumed); the noses stand 5.1 mm (inlet) and 4.6 mm (exhaust) nearer the valves than the sharp edges did | `septum_after.txt`, `septum_before.txt` |
| Chamber volume, compression ratio | 21.76 cc on both cylinders (was 20.84), on a 0.5 mm grid, good to about 0.3 cc; 11.32:1 (calculated; was 11.78:1), so between 11.18:1 and 11.46:1 | `results-1798084603-bdfc/chamber.txt`; before: `results-1798072148-e299/chamber_after.txt` |
| Spark plug tip to the piston at top dead centre | 3.50 mm on both cylinders, with the electrode 3.5 mm beyond the thread (assumed) | `results-1798084603-bdfc/headfit.txt` |
| Coolant space in each head | 75 cm³ (was 77), 178 cm² of wetted surface (was 184); least metal round it about 2.5 mm, except at the plugged mouths of the drillings | `results-1798126819-3b4d/headwater.txt`; before: `results-1798103462-e7ac/headwater.txt`, `results-1798084603-bdfc/headwater.txt` |
| Valve springs | draft springs drawn at full-lift length: inlet 3.3 mm wire, 18.5 mm mean diameter; exhaust 3.2 and 17.0 (was 3.0 and 17.0) | `tools/valvetrain/results.md` |

The limits in the wall checks (2 mm for the rod, 3 mm for the cases) were chosen for the check and are not taken from a standard.

## Rod and crank stress checks (issues #50 and #12)

Criteria, assumed figures, loads and results are in [`checks/results-1798065286-629b/criteria.md`](checks/results-1798065286-629b/criteria.md); the solver's output is beside it. Every result is an estimate on assumed strengths. The steel rods' results are in [`checks/results-1797979430-1568/criteria.md`](checks/results-1797979430-1568/criteria.md).

| Test | Load (calculated) | Factor | Needed | Result |
|---|---|---|---|---|
| Rod pull, 9,000 rpm | 12.8 kN | 1.86 | 1.5 | estimated pass |
| Rod pull, 10,500 rpm | 17.4 kN | 1.36 | 1.5 | fail |
| Rod firing load | 36.3 kN | 1.59 | 1.5 | estimated pass |
| Cap pull, 9,000 rpm | 12.8 kN | 1.95 | 1.5 | estimated pass |
| Cap pull, 10,500 rpm | 17.4 kN | 1.43 | 1.5 | fail |
| Crank fatigue, 3,000 rpm, full throttle, raised inlet | rod 33.4 kN | 1.53 | 1.5 | estimated pass |
| Crank fatigue, the same, strongest single cycles | rod 40.5 kN | 1.27 | not judged | reported |

The rod and cap rows are for the rods before decision D-60, and the five test set-ups in `source/` still belong to those rods, so the 3D Builds page marks their results as out of date. The rods drawn now have a lowest factor of 1.74 and 1.75 on two meshes, in the bolt pocket of the cap at 9,000 rpm with 28 kN in each bolt (calculated, [`rod_joint.txt`](checks/results-317/rod_joint.txt)).

The crank result rests on a nitriding steel, 32CrMoV13, at 1,300 MPa tensile strength and on an assumed gain of half from nitriding. In 4340 at 1,100 MPa without nitriding it does not reach the target.

The crank rows are from version `1798071962-5505` and a finer mesh at the crankpin grooves ([`crank_drilling.txt`](checks/results-1798071962-5505/crank_drilling.txt)). The version before was reported at 1.55. On the finer mesh it reads 1.42, which is below the target: its 5 mm oil drilling passes close under the groove round the crankpin. The 3 mm drilling now drawn gives 1.53, and a crank with no drilling gives 1.66. All these meshes lost part of the grooves round the main journals, so their factors are about 0.2 too high (#299). The crank now drawn, with the webs of D-66, is solved again on a corrected mesh ([`crank_fatigue.txt`](checks/results-1798161279-c80a/crank_fatigue.txt)).

## Bearing wall stress check (issue #14)

A linear stress check of both halves bonded at the joint, with second-order tetrahedra: 712,000 nodes before the change ([set-up and solver output](checks/results-1798042259-4cfb/solver_logs.txt)), 958,000 for the wall with its first notches ([solver output](checks/results-1798043944-db66/solver_log.txt)), and 988,000 for the reshaped notches ([solver output](checks/results-1798066010-f93a/solver_log.txt)). The shape as saved differs from the last one solved by one detail: the rib over the left main bearing's feed drilling runs 3 mm further out, away from the notches, which brings the metal over that drilling from 1.6 mm back to more than 2 mm. Unit loads on the main bearings and the gas load were combined over the 720° cycle with the load histories from pull request #66, and each surface point was judged on its worst plane with the Goodman rule. Material, sand-cast A356.0-T6: tensile strength 234 MPa ([documented](https://engineersedge.com/materials/mechanical_properties_of_aluminum_sand_castings_15194.htm), for separately cast test bars). The same table allows metal cut from a casting to average 75% of that, 176 MPa; using it would lower the factors by about 6% where the mean stress equals the alternating stress (calculated). Fatigue strength 52.5 MPa is assumed: 0.7, for casting surface and running temperature, of the [75 MPa documented for 356.0-T6](https://makeitfrom.com/material-properties/356.0-T6-Cast-Aluminum). The region checked is the wall round each bearing boss, 30 to 62 mm from the crank axis (33 to 52 mm in the earlier results, whose percentiles do not compare with these). Percentiles count surface points, not area, and the finer features carry more points, so compare the lowest values as well. Mesh convergence at the notch ends has not been shown. Residual stress, bearing press fit, joint slip, mounts, gears and chain loads are left out. The stress scripts are not in this repository.

The thinnest wall was measured again and is still 2.0 mm in both halves (`checks/results-1798071962-5505/min_wall.txt`). The oil path check and the gaps round the crank, rods and pistons were run again on these case halves (`checks/results-1798071962-5505/oilpath.txt` and `measurements.json`). The drilling wall check was not.

The case halves with the new oil channels were solved on the same settings: 880,800 nodes ([solver output](checks/results-1798071962-5505/solver_log.txt)).

## Checks on version `1798075416-7866` (issues #15 and #138)

The build reports no overlapping bodies at the drawn pose. Eight more crank angles from 60 to 630 degrees were tried on a copy with the same shapes, and no bodies overlapped. The output is in [`checks/results-1798075416-7866/`](checks/results-1798075416-7866/): the build, the decompressor sums, the gearbox flood check, the oil path, the wall thickness, the gaps in the bike mock-up, and the five rod and cap stress checks, whose results have not changed. The bearing wall was not solved again. The case metal removed for the frame is behind the gearbox, away from that wall.

## Changed in version `1798072148-e299` (issues #98 and #11)

1. Camshaft: a gentler inlet lobe, and lobe centres moved from 48 to 50.5 (inlet) and 51.5 (exhaust) cam degrees from top dead centre. `camlobes.py` writes both lobes.
2. Piston: the four valve pockets go back to their first depth, 4.8 mm (inlet) and 4.2 mm (exhaust) below the closed valves, and the inlet pockets to 36.5 mm across.
3. Valve springs and retainers: the draft springs of decision D-21, with separate sizes for the inlet and exhaust valves.
4. `build_it.tab.txt`: one sentence in assembly steps 9 and 10, which gives the wire sizes so that the two springs are not mixed up.
5. New check: `valvegap.py` measures the valve-to-piston gaps through overlap. `liftsweep.py` was run at 72 crank angles (24 before).

The build reports no overlapping bodies at the drawn pose. The 72 poses were checked for overlaps on a copy of the version before the oil feed change, not again on this version. The piston is 1 g heavier than in the version before and has the mass it had when the rod stress set-ups were written.

## Changed in version `1798071962-5505` (issue #13)

1. Main shells: the oil groove runs round the upper half only. A channel milled behind each shell, 5 mm wide and 3 mm deep, takes oil from the case drilling to a hole at the front end of the groove.
2. Crank: a 4 mm drilling straight across each main journal, so that one of its two ends is always in the groove; the drilling on to each crankpin is 3 mm (was 5).
3. Crankcase breather: a passage from the crank chamber to the hollow between the cylinders, a one-way reed valve on a 12 mm port, a 2 mm oil drain, and a hose union on the front slope of the roof. The open slot between the crank chamber and the gearbox is closed. The gearbox keeps its own breather. Issue #260 changed this breather: see [Breathers](#breathers-issue-260).
4. `build_it.tab.txt`: the steps for the shells, the valve, the union and the oilway drilling, changed by hand.
5. `oilpath.py` follows the new route. `crankoil.py` reads the drillings' sizes from the crank instead of holding them.

## Cam chain drive, decompressor and starter clutch (issue #15)

Drawn on the original's pattern. Figures are calculated unless marked. Nothing here has been built or tested.

1. **Chain.** 84 links of 6.35 mm pitch, 3.75 mm longer than a tight loop over the two sprockets. A fixed guide bows the tight run in and a pivoted blade takes up the rest on the slack run, which lies on the exhaust side at the front and on the valley side at the rear. A chain 1% longer (assumed as the wear limit) turns the blade 8.9 degrees and asks 13.9 mm more of the front tensioner and 13.4 mm of the rear. With the blade there, the least gap from it to the barrel, head and case is 0.88 mm (measured on a copy with the blades swung, [`worn_chain_blade.txt`](checks/results-1798171408-44dd/worn_chain_blade.txt)). The blade and guide were changed for issue #279, as the next section says.
2. **Barrel and head.** The chain tunnel in the barrel is 63 mm long (was 57), to match the head's. One barrel casting and one head casting serve both cylinders; each is drilled on the side its chain needs. The head gasket now goes round the tunnel, which was open by the gasket's thickness.
3. **Decompressor.** A pin in each exhaust lobe stands 0.90 mm proud while starting and holds the exhaust valves open by about 0.7 mm, from about 136 to 74 crank degrees before top dead centre on the compression stroke. The highest cranking pressure falls from about 24 to 10 bar absolute (no leakage; valve discharge coefficient assumed). A weight on the camshaft's end draws the pin in at about 1,540 crank rpm and lets it back at about 1,140. Gravity spreads those speeds: the pin should be drawn in by 2,010 at the latest, and should not come back out above about 1,340. Idle is 1,800 to 2,000 (documented for the original), so an engine that idles low has only some 450 rpm in hand. The figures are in [`decompressor.txt`](checks/results-276/decompressor.txt).
4. **Starter clutch.** A ring bolted to the rotor, a sprag cage 13 mm wide, and the 54-tooth gear on a needle cage on the crank. The two tracks, 38.09 and 54.75 mm, are a listed size rated at 333 N m (documented, D-75). The idlers now run on pins with circlips. `checks/cranking.py` works out whether the motor turns the engine, and `checks/starter_gears.py` the stress in the gears.
5. **Crank, left end only.** 26 mm under the starter gear, then the same taper line, starting further in, and an M14 thread (M18 x 1.5 since decision D-52). The rotor's hub carries the taper to its end. The key and its slots are not drawn (issue #115).

## Tensioner blade, chain guide and stator screws (issue #279)

Draft choices by Claude, recorded as decision D-65. Nothing here has been built or tested. Figures are calculated by hand in [`tensioner_blade.txt`](checks/results-1798171408-44dd/tensioner_blade.txt) unless marked, and the material figures and their status are at the head of [`tensioner_blade.py`](checks/tensioner_blade.py).

1. **Pull on the blade.** When the valve springs push the camshaft forward, they pull on the run of chain that lies on the blade. That pull is 220 to 245 N up to 5,000 rpm, 450 N at 7,500 rpm and 615 N at 9,000 rpm. The highest pull presses on the blade with 234 N when the chain is new, and with 445 N when it is worn by 1%, because the chain then turns further on the blade.
2. **Blade before.** It was 6 mm of nylon. The bending stress was about 51 MPa with a new chain, and hot, moist nylon of that kind yields at about 20 MPa (documented, read from a graph).
3. **Blade now.** A plate of case-hardened 8620 steel, 6 mm wide and up to 7 mm deep, carries the bending. A nylon face 3 mm deep takes the chain. The stress is at most 145 MPa with a new chain and 184 MPa with a worn one, 2.3 times below the fatigue strength of 430 MPa (recalled). The plate bends by about 0.1 mm. The pivot's screw holds one end of the face, and a 3 mm pin near the tensioner holds the other in a slot, because the nylon grows about 0.5 mm more than the steel when hot.
4. **The blade's end.** When the chain wears, it lies over the end of the blade. The first blades ended in a nylon edge of 3 mm radius, on which a chain worn by 1% would have turned sharply by 25 degrees. The end now curves away at a radius of 20 mm for the chain, about that of the small sprocket. A worn chain turns 27 degrees on that curve. A new chain does not reach it. The nylon carries about 8 MPa under the chain's side plates there.
5. **Tensioner's tip.** Its radius is 12 mm instead of 4.5. The tensioner carries 126 N with a new chain and 369 N with a worn one. The contact stress on the steel plate is then at most 1,885 MPa, against a limit of 2,055 MPa at a hardness of HRC 58 (documented). With a radius of 4.5 mm it would be 3,579 MPa. The tensioner that is chosen has to have such a tip.
6. **Guide.** It stands free for 67 mm above its second screw. With the highest pull in `light_parts.py`, 724 N, its end would move about 6 mm and the stress beside the screw would be about 22 MPa. A foot at its free end now stops 0.5 mm from the tunnel's wall in the head. It is meant to limit the movement to that gap, and the stress falls to about 6 MPa. The foot is 3.86 mm long at the front and 2.67 mm at the rear, because the tunnel leans the other way.
7. **Room.** The blade keeps the gaps it had, with a new chain and with one worn by 1%, each drawn in its own position: 0.88 mm at the least, beside the rear barrel. The steel plate is 1.65 mm from it at the least ([`new_chain_blade.txt`](checks/results-1798171408-44dd/new_chain_blade.txt), [`worn_chain_blade.txt`](checks/results-1798171408-44dd/worn_chain_blade.txt)).
8. **Stator screws.** Their three holes in the alternator cover were 9.5 mm deep and left 1.5 mm of metal to the outside, before the drill's point. They are 8 mm deep now, which leaves 3 mm, or about 1.7 mm beyond a 118 degree point. The M5 x 25 screws would have touched the bottom, so their heads are sunk 5.5 mm into the stator instead of 7. Each screw then has 6.5 mm of thread and stops 1.5 mm from the bottom. At an assumed clamp load of 4 kN the shear in the cover's thread is about 56 MPa, against about 95 MPa at yield for A356-T6 (recalled). Together the screws then resist about 49 N m by friction (assumed coefficient 0.15), and 300 W at 2,000 rpm needs about 1.4 N m. The holes need a bottoming tap. Decision D-74 has since made the pads 4 mm longer and the screws M5 x 16, with 7.5 mm of thread, so the holes end 7 mm from the outside.

**Not settled.** Vibration of the chain, shocks when it changes direction, and wear of the nylon are not calculated. The valve gear is taken as rigid. The blade's contact with the tensioner is worked out for a tip that is round and clean.

## Gear selector and seals (issue #261)

Draft choices by Claude, recorded as decision [D-61](../docs/decisions.md). Nothing here has been built or tested. Every selector part names its Aprilia part number in its own file (documented). Shapes are drawn to fit, from the parts catalogue's drawing and photographs.

1. **Gears.** `param gear` in `gearbox.asm.txt` sets the gear, from 0 (neutral) to 5. The model is drawn in first gear. The drum, the three forks, the sliding gears and the speed of every gear follow it. The gears are separate parts: `output_gear` for the five that turn freely, `sliding_gear` for the three that the forks move, and `main_gear_2`. First gear is one piece with the input shaft. Each sliding gear moves 3.5 mm, and its dogs then stand 3 mm inside the windows of the gear beside it.
2. **Drum and detent.** The drum turns in two ball bearings, 25 x 42 x 9 and 25 x 37 x 7 mm, with a screw's head holding each one. It turns 60 degrees for each gear. A sprung lever with a roller rests in the ratchet's hollows and is meant to hold the drum in each gear.
3. **Shift.** The selector shaft's arm turns the pawl carrier. One of its two pawls turns the ratchet, and the other is lifted by the edge of the lock plate. A spring returns the shaft.
4. **Selector plate.** This is the only new part of the selector. It stands in the right case half, on the gearbox side, so the gearbox's oil stays apart from the clutch's.
5. **Gear sensor.** It fits in the left case half at the end of the drum, with an O-ring.
6. **Case joint.** One O-ring lies round the two gallery openings together, and another round the drain. The oil that can pass between the two galleries is worked out in decision D-61.
7. **Other seals drawn.** O-rings at the output shaft's collar, the filter's cap, the oil pump's housing, and the water pump's spigot and front.

**Seals not drawn, with the reason.**

- The case joint, side covers and valve covers use liquid sealant.
- The end seals of the filter element and the ring pressed into the head gasket are part of those bought parts.
- The exhaust seal rings belong to the exhaust pipe, which is not drawn.

**Checks.** The gearbox was built in neutral and in each of the five gears, and no part overlaps another. It was also built with the drum between gears and with the arm at the ends of its travel. The only overlaps there were parts that springs let move: the detent's roller, the pawls and the return spring. The forks were turned round their gears by 5 to 15 degrees, the way they go in, and cleared the drum and the case. `checks/gearbox_flood.py` finds no way out of the gearbox except its breather. Results are in [`checks/results-261/`](checks/results-261/).

**Not settled.** The places of the drum and fork shafts were scaled from photographs to about 5 mm and moved by up to 5 mm to fit. A later reading of three photographs together, for the models of the original engine (issue #293), puts the fork shafts within 3 mm of the places used here (scaled). The original's row of gears looks 80 to 85 mm long (scaled), against 76 mm here. The shape of the lock plate's lifting edge, the springs' forces, the plate's strength and the stress in the right case half's step round the selector are not worked out.

## Two oils, room for an oil cooler, and clearance to the frame (issue #138)

Draft choices by Claude. Nothing here has been built or tested. Unless marked otherwise, sizes are chosen in drafting (assumed) and set in the part files, and gaps to the rest of the bike are measured in the mock-up ([`bike_gaps.txt`](checks/results-1798075416-7866/bike_gaps.txt)).

1. **Two oils.** The clutch shares the right-hand chest with the front cam chain, the timing gears and the oil that returns from the front head, so it runs in engine oil. The gearbox keeps its own. The original differs: its clutch shares the gearbox oil (documented, `docs/reference/engine-reference-data.md` section 2).
2. **Seals.** A 30 x 40 x 7 mm lip seal sits in the floor of the clutch chest and runs on the input shaft's spacer (size assumed; it was 25 x 40 x 7 mm on the bare shaft until decision D-62), and a 15 x 21 x 3 mm seal sits round the selector shaft in the left case (documented for the original). The clutch release belongs in the clutch cover, so no pushrod runs through the input shaft and none needs a seal. The release is not drawn. The clutch plates have to suit the engine oil that is chosen, and the oil has to suit a wet clutch.
3. **Flood check.** `checks/gearbox_flood.py` spreads out from between the gearbox shafts through a 2 mm grid. The only way out it finds is the gearbox breather, now that issue #13 has closed the slot in the joint face. On the model without the seals and with the slot open it reached the crank chamber, the clutch chest and the outside of the case. It can miss openings under about 2 mm across.
4. **Room for an oil cooler.** This version kept a space for an oil-to-coolant heat exchanger. An air cooler was chosen later and is drawn in another place: see [Oil cooler](#oil-cooler-issue-156).
5. **Its connections.** See the same section.
6. **Case rear edge.** The outline below the swingarm pivot is cut back, joint screw 9 moves from (201, -50) to (207, -28), and the recess for the frame's lugs slopes. In the mock-up the case overlapped the frame's lower beam by up to 9.1 mm; it now clears it by 1.1 mm (measured against the frame scan, which is lined up to within 1 to 4 mm). No mount moves. The thinnest wall is still 2.0 mm in both halves. About 4 mm of metal is left behind the lower rear mount's hole, and 2 mm at its two outer corners. The lowest fatigue factor at that mount is 3.2, against a target of 1.5, under the chain and shaking loads ([issue #14](https://github.com/rjbarbour/aprilia-450/issues/14#issuecomment-8016376765), calculated on assumed material strengths). Landing loads and swingarm loads are not included.
7. **Valve cover.** The roof and front slope, with 2.5 mm walls (chosen in drafting, set in [`valve_cover.part.txt`](source/valve_cover.part.txt); was 3 mm). In the mock-up it clears the oil tank by 3.4 mm, where it touched before, and the rear shock by 20 mm (measured in the mock-up, [`bike_gaps.txt`](checks/results-1798075416-7866/bike_gaps.txt); the oil tank's shape is assumed).

## Oil to the cylinder heads and back, and a larger tank feed (issue #160)

Draft choices by Claude. Nothing here has been built or tested. Sizes are chosen in drafting (assumed) and set in `generators/cases.py` and the part files, unless marked otherwise. Flows and pressures are calculated in [`tools/budgets`](../tools/budgets/results.md). Lengths and metal thicknesses are measured on the model by `checks/headoil.py`; its record is [`headoil.txt`](checks/results-1798081553-3c7a/headoil.txt).

1. **Feed through the cases.** The front head is fed from the end of the clean gallery in the right half. The rear head is fed from the channel behind the left main bearing's shell. Each feed is a 4 mm drilling to the cylinder deck, in a rib on the outside of the chamber wall.
2. **Feed through the barrel and head.** The oil rises through each barrel outside the coolant jacket. An O-ring in the barrel's lower face seals it at the case, and the head gasket at the top. The gasket needs a pressed ring round the hole, which is not drawn.
3. **Jet.** A screwed jet of 1.1 mm bore at the foot of the head's drilling limits the flow. It can be reached with the head off. There is no strainer ahead of it: the oil has passed the filter. At 1.2 mm the two heads and the bearings would take all the oil that the pump delivers at 2,000 rpm (calculated).
4. **Flow.** The two heads together take 1.3, 1.8, 2.1 and 2.1 l/min at 2,000 rpm, 5,000 rpm, 70 mph and the rev limit. The pressure left behind the jet is 26, 48, 62 and 60 kPa (calculated).
5. **In the head.** A 3.5 mm gallery across the head feeds both camshaft bearings and three 0.9 mm holes that spray up at the lobes. The turning camshaft is meant to carry oil on to the rocker's roller and the buckets. The rocker pivot has no drilling of its own.
6. **Back to the case.** An 8 mm drain leads from the low corner of each cam box to the cam chain tunnel. About 31 cm³ of oil stays in the front cam box and 4 cm³ in the rear one with the bike upright (calculated).
7. **Side chests.** A 7 mm drilling joins the floors of the two side chests, and the scavenge pump draws from it through its own pickup. It has no opening into the crank chamber, so gas should not pass the breather valve through it. The pump has a scavenge set for each chest, beside those of the feed and the crank chamber. [They are described below](#inside-of-the-oil-pump-strainers-and-piston-oil-jets-issue-296).
8. **Tank feed.** The union now has a 12 mm bore and an M18 thread, and a cored slot 17 mm wide and 7 mm high leads to the pump. The suction lost in the two is about 4 kPa with hot oil, where the 7 mm drilling lost 24, and about 24 kPa with oil near 0 °C at idle, where it lost 100 (calculated).
9. **Metal left.** The least metal round a pressure drilling is 2.1 mm, in the front barrel. The left half's chest drain also has 2.1 mm.
10. **Bearing walls.** The walls were solved again with these drillings. The rear feed's tube only just touched the rim behind the left bearing wall and left a sharp crevice, with a fatigue factor of about 0.5 at (49, -3, 43). A second short tube now joins the two (version `1798085895-1e16`, issue #14). With torque held to 42 N m the lowest factors are 1.21 left and 1.45 right, against 1.23 and 1.46 before the drillings (calculated on assumed casting strength, [`wall_by_speed.txt`](checks/results-1798085895-1e16/wall_by_speed.txt)). The second tube was taken out again in version `1798116223-cf5a`, where solid metal beside the tube takes its place (decision D-44).

The same save corrects three faults from the assembly review ([issue #59](https://github.com/rjbarbour/aprilia-450/issues/59#issuecomment-8016983004)):

- **F1.** The right half's clutch chest wall is cut back so that the lay shaft gear clears it, by 0.97 mm as measured. The wall is about 3.4 mm thick there (calculated).
- **F2.** The Build it tab fits the first starter idler's circlip after the starter gear.
- **F3.** The Build it tab fits the front piston's circlips from the correct sides.

**Not checked.** The flow with a worn pump or worn bearings. The return of oil at a steep lean, uphill or downhill.

## Output shaft bearings, collar and sprocket (issue #116)

Draft choices by Claude, recorded as decision D-33. Nothing here has been built or tested.

1. **Right bearing.** The right case half takes a 17 x 47 x 14 bearing, the original's size (documented), in place of 17 x 40 x 12. At least 2.5 mm of metal is left round its bore (sampled, `checks/drillwall.py`).
2. **Left bearing.** A roller bearing, NUP 205 ECP, fits where the ball bearing did. It is drawn as one ring.
3. **Collar.** A sleeve 32 mm across runs from the left bearing to the sprocket. The opening in the left case is 34 mm across, so that the case half passes over the shaft and the collar goes on afterwards.
4. **Oil seal.** It is 32 x 40 x 5 and level with the case's outer face, 81 mm from the centre plane.
5. **Sprocket.** It seats against the collar, with its middle at 102.4 mm.

**Not drawn or not measured.** The sprocket's circlip and the original shaft's shoulder. The shoulder drawn inboard of the left bearing, 31 mm across, is assumed. The fit of a roller bearing on the original shaft's journal has not been checked.

## Joints that were not made (issue #173)

Draft choices by Claude, recorded as decision D-28. Nothing here has been built or tested. Live version `1798085127-268e`. Every pair of bodies in version `1798083675-4022` was measured to find parts that should touch, seal or hold each other and do not. Sizes are chosen in drafting (assumed) and set in the part files, unless marked otherwise.

1. **Throttle body to head.** Two M6 x 25 screws hold each throttle body to the two lugs on the head's inlet face. Between them is a flat spacer 4 mm thick, whose bore tapers from 38 to 36 mm, with an O-ring on each side. The throttle lever stands upright so that a hex key reaches both screws. Before, a loose rubber ring stood in the gap and nothing held the throttle body.
2. **Exhaust outlets.** Each exhaust face has a socket for the pipe and two lugs with M6 holes, at the places measured on the engine scan ([`tools/scan/port_faces.py`](../tools/scan/port_faces.py)). The holes end at least 14 mm outside the coolant groove in the gasket face (calculated). The lower lug hangs about 6 mm below the gasket face, outside the barrel, so that face cannot be milled in one flat pass across the lug. The pipe, its flange and its seal ring are not drawn.
3. **Alternator stator.** It is centred on a ring inside the alternator cover and held to three pads by M5 x 25 screws (M5 x 16 since decision D-74). Before, it touched nothing.
4. **Clutch.** The basket turns on a bearing and a thrust washer on the input shaft. The hub reaches the plates with splines, the plates reach the basket's slots, and the pressure plate bears on the plates. Before, the basket touched only the primary pinion.

The build has no overlapping bodies at the drawn pose and at eight crank angles ([`poses.txt`](checks/results-1798085127-268e/poses.txt)). [`compare_1798084603-bdfc.txt`](checks/results-1798085127-268e/compare_1798084603-bdfc.txt) lists every body and gap that changed. The coolant and head fit checks were repeated: the head temperatures move by 1 °C or less ([`headwater.txt`](checks/results-1798085127-268e/headwater.txt)).

**Not calculated.** The clamp load on the inlet spacer, the squeeze of each O-ring, the torque on the stator screws, and the load on the clutch basket's bearing.

Water pump bearings, seal and impeller are not drawn (issue #13).

## Screws and seals of the covers, starter and water pump (issue #173)

Draft choices by Claude, recorded as decision D-34. Nothing here has been built or tested. Live version `1798088478-64d1`. Sizes are chosen in drafting (assumed).

1. **Side covers.** Eleven M6 x 25 screws hold the alternator cover, and twelve M6 x 30 screws hold the clutch cover. Each goes into a boss in the case's wall. `cases.py` holds the two lists of screws, `LEFT_COVER` and `RIGHT_COVER`, and writes the case bosses, the case threads and the cover holes from them. Two ring dowels, 9 x 7 x 10, centre each cover.
2. **Valve covers.** Four M6 x 20 screws, one M6 x 50 and one low-head M6 x 16 hold each cover. The head has a lug, boss or column foot under each.
3. **Starter.** Its flange stands on the left case half at 60 mm from the centre plane, and two M6 x 16 screws hold it. The nose fits a 26.1 mm bore with an O-ring, 22 x 2. Before, only the pinion touched anything.
4. **Water pump.** Three M5 x 12 screws hold it to the alternator cover, in blind holes. The shaft is 28 mm long and reaches 13 mm into the pump. Before, it stopped 1.0 mm short.

The build has no overlapping bodies at the drawn pose and at eight crank angles ([`poses.txt`](checks/results-1798088478-64d1/poses.txt)). [`compare_1798087568-0cc2.txt`](checks/results-1798088478-64d1/compare_1798087568-0cc2.txt) lists every body and gap that changed. The case drillings were sampled again ([`drillwall_left.txt`](checks/results-1798088478-64d1/drillwall_left.txt), [`drillwall_right.txt`](checks/results-1798088478-64d1/drillwall_right.txt)): no new screw hole breaks into an oil drilling.

**Not calculated or not measured.** The clamp load and spacing of the cover screws, the sealing of the joints, the starter's reaction on its two screws, and the room between the frame and the valve cover lugs. The sealant is not drawn.

## Corrected cylinder head (issue #162)

Draft choices by Claude, recorded as decision D-27. Nothing here has been built or tested. Sizes are chosen in drafting (assumed) and set in [`head.part.txt`](source/head.part.txt) and the part files named below, unless marked otherwise. Numbers in brackets are the findings of the [part review](https://github.com/rjbarbour/aprilia-450/issues/32#issuecomment-8018110036). Fits and lengths are measured on the model by `checks/headfit.py` ([`headfit.txt`](checks/results-1798084603-bdfc/headfit.txt)), and coolant and heat by `checks/headwater.py` ([`headwater.txt`](checks/results-1798084603-bdfc/headwater.txt)).

1. **Stud nuts (finding 1).** Each nut stands on a hardened washer, 22 mm across, on a seat cut square to its stud. Three washers are fully supported. The one beside the cam box sump, at (44, 40.5), has metal under 88% of its middle and 83% of its outer edge.
2. **Gasket (finding 2).** Five 7.5 mm holes on the cam chain side meter the coolant into the head. Three 3 mm holes on the other side let steam and air out of the barrel. Over the exhaust side the gasket is open to the barrel's jacket.
3. **Spark plug (finding 3).** The plug's seat stands 19 mm above the chamber roof, which is the reach of the plug's thread. The plug, its tube and its seal have changed since: see [below](#cam-boxes-spark-plug-tube-and-port-walls-issues-238-239-and-240).
4. **Spring seats (finding 4).** Each exhaust spring stands on a post cut square to its valve. Every spring's end ring has metal under at least 99% of it.
5. **Cam caps (finding 5).** Each cap has an M6 screw on both sides of the camshaft. A screw clamps with about 9 kN (recalled, for grade 8.8). The rocker's pull puts about 2 kN on the more heavily loaded screw if one cap carries all of it (calculated).
6. **Coolant (finding 6).** Coolant enters on the cam chain side, passes over the exhaust ports, down beside the spark plug and through two drillings that meet between the exhaust valves. It leaves at the highest point of the other side. The way across the head on the centre line is 279 mm² (296 before decision D-46, 259 before D-42). The openings in the gasket are the narrowest part. They are 155 mm² on the chain side, and were 222 mm² before the barrel's jacket was narrowed (issue #182). In the old head no coolant could reach the outlet, because the gasket was closed.
7. **Valve seats (finding 9).** Pressed-in rings are drawn, 31 mm across for the inlet valves and 27 mm for the exhaust. At least 2.0 mm of the head is left between any two pockets (calculated from the centres). The press fit is not chosen.
8. **Piston.** The land above the top ring is 0.25 mm smaller in radius, for clearance when hot.
9. **Inlet flange (issue #173).** Each inlet port face has two lugs with M6 holes, 64 mm apart on a diagonal, to hold the throttle body. Behind each hole 2.0 mm of metal is left (measured with a probe). The spacer, screws and throttle body flange came with issue #173, above.

**Head temperature.** Steady conduction, with coolant at 95 °C and heat inputs that are assumed. The film figure is the assumed heat transfer from metal to coolant, 5 or 15 kW/m²K. The temperatures are between the exhaust valves, in °C, and are calculated.

| Running condition | Old head | New head |
|---|---|---|
| 70 mph, 2.9 kW into the head | 384 to 421 | 323 to 368 |
| 70 mph, with less heat as the metal warms | 342 to 364 | 296 to 327 |
| 70 mph, half the heat, falling in the same way | 238 to 253 | 209 to 230 |
| 9,000 rpm, full throttle | 523 to 556 | 448 to 496 |

**Still too hot as calculated.** A356 in the T7 temper, a relative of the T6 drawn here, loses strength when hot: its yield falls from 211 MPa cold to 158 at 200 °C and 122 at 250 °C (documented, [PMC7085052](https://pmc.ncbi.nlm.nih.gov/articles/PMC7085052/)). A limit of 200 °C is used here (assumed). The heads are now to be cast in another alloy, and decision D-48 replaces that limit with a count of warm-ups. The metal between the exhaust valves is above that in every case. The hottest place is the wall between the two exhaust ports, where no coolant passage fits. Three things could change this: a better estimate of the heat, a coating in the exhaust ports, or smaller exhaust valves set further apart. The calculation is not calibrated against any test.

**Not checked.** The coolant's flow rate and pressure loss through the real passages. The strength of the head at its own temperature. Whether a foundry can cast the coolant space and clear the sand from it.

## Cam boxes, spark plug tube and port walls (issues #238, #239 and #240)

Draft choices by Claude, recorded as decision D-46. Nothing here has been built or tested. Saved in live version `1798126819-3b4d`. Sizes are chosen in drafting (assumed) unless marked otherwise. The [repeat review](https://github.com/rjbarbour/aprilia-450/issues/186) found the faults.

1. **Cam boxes.** Each cam box had three openings to the outside. The cut that lets the camshaft in now stops inside the chain tunnel instead of running through its outer wall. An M6 screw plug closes the hole in the exhaust-side wall, through which one coolant drilling is made. The rear boss of the valve cover is a solid block that rises to the roof. A search on a 1 mm grid, from inside each cam box, finds no way out except the chain tunnel ([`camboxleak.txt`](checks/results-1798126819-3b4d/camboxleak.txt)). A gap narrower than the grid would not be found.
2. **Spark plug tube.** A stainless steel tube, 22 mm across and 1 mm thick, is pressed into the head with retaining compound. An O-ring, 21.95 x 1.78 mm, seals its top in a groove in the valve cover. The tube is meant to keep the cam box's oil out of the plug's well. The press fit and the compound are not chosen.
3. **Spark plug.** The plug is now an NGK MAR8B-JDS: M10 x 1 thread, 19 mm reach and a 14 mm hexagon (documented, [NAPA](https://www.napaonline.com/en/p/NGK8765)). A socket for it is 19.25 mm across (documented, [Motion Pro](https://www.firestormmotorcycles.com.au/motion-pro-plug-socket-14mm)), which leaves 0.37 mm all round inside the tube (calculated). Its heat range is kept at 8, as the original's, with a cap and a lead that stay below the oil tank (decision D-70). Decision D-76 names the coils, a 19 mm socket and a short extension bar, and shows a way in for them under the frame's cross piece ([`plugroom.txt`](checks/results-304/plugroom.txt)). The sizes above its hexagon were not found.
4. **Exhaust rocker.** The rocker is cut away for the tube, and each rocker pin is 21.45 mm long. The rocker of that version kept 0.97 mm from the tube and 1.01 mm from the valve cover at 56 crank angles over two turns ([`roller_gaps.txt`](checks/results-1798126819-3b4d/roller_gaps.txt)). **It was not strong enough, and decision D-49 replaces it.** The stress test gave a fatigue factor of 1.59, but it holds the whole pin bore still ([`rocker_stress.txt`](checks/results-1798126819-3b4d/rocker_stress.txt)). The rocker turns on a loose pin, and with a loose pin the repeat review calculated 0.67 to 0.69, against 0.74 before this cut and a target of 1.5 ([issue #248](https://github.com/rjbarbour/aprilia-450/issues/248)). The strength and the fatigue allowance are assumed in all of them.
5. **Port walls.** The exhaust ports start higher, the coolant groove in the gasket face is gone, and the coolant space over the exhaust ports has a higher floor. The least metal between a port and the coolant is 4.09 mm. The inlet bucket bores are shallower, with a narrower pocket below for each spring, which leaves 3.37 mm over the inlet port. Under each exhaust flange lug 3.64 mm is left ([`portwalls.txt`](checks/results-1798126819-3b4d/portwalls.txt), measured on the model to about 0.05 mm). A sand casting's typical least wall is 4 mm, and 2 mm can be reached (documented, [aluminium-guide.com](https://aluminium-guide.com/aluminum-sand-casting/)). The port faces do not move.
6. **Head strength.** The heads are now to be cast in AlSi7Cu0.5Mg0.3-T7 instead of A356-T6 (decision D-48). The coolant space has radii on its upper edge and round the posts inside it, and so have the feet of the two camshaft walls (decision D-51). Decision D-58 then changed the shape again, because the studs pull harder when hot than D-51 had allowed for. The lowest fatigue factor is now 1.65 at full throttle and 2.01 with all metal at 100 °C, against a target of 1.5 (assumed). With the lower strengths from plain tension tests it is 1.41 at full throttle ([`head_strength.txt`](checks/results-1798171408-44dd/head_strength.txt)). The metal between the exhaust valves reaches 260 °C, and the heat stress there is 1.9 times the yield strength. Tests on sound metal suggest that it should last at least 2,200 full warm-ups, against a target of 1,000 (assumed), and tests on porous metal only 350 to 600 ([`head_strength.txt`](checks/results-1798137135-009c/head_strength.txt), calculated from documented tests). The simpler conduction sum in `headwater.py` makes the same place 6 to 22 °C hotter than with the last head, because the coolant space is smaller ([`headwater.txt`](checks/results-1798126819-3b4d/headwater.txt)).

## Small corrections from the repeat review (issue #242)

Draft choices by Claude, recorded as decision D-46. Nothing here has been built or tested. The sizes of the parts are chosen in drafting (assumed) and set in the part files named below. The gaps and the metal left are measured on the model. The figures for the shapes before the change come from the repeat review ([issue #242](https://github.com/rjbarbour/aprilia-450/issues/242)).

1. **Oil ring.** Eight 1.6 mm holes lead from the oil ring's groove to the inside of each piston ([`piston.part.txt`](source/piston.part.txt)). There were none before.
2. **Cam caps.** Two 4 mm dowels fix each cap to the head ([`cam_cap.part.txt`](source/cam_cap.part.txt), positions in `shared.json`), so that the camshaft's bearings can be bored with the caps on and the caps go back in the same place.
3. **Clutch release.** The bush in the clutch cover had 0.34 to 0.50 mm of metal round it. It now has 2.5 mm, because the release shaft stands 2 mm further out and its boss is larger ([`right_cover.part.txt`](source/right_cover.part.txt)). The cover's outermost point is 2 mm further out. The clutch's sums are unchanged ([`clutch.txt`](checks/results-1798126819-3b4d/clutch.txt)). In the bike mock-up the cover stands 9.8 mm, and the release shaft 24 mm, from the frame's castings (measured there, to a scan that matches the engine's mounts to within 1 to 4 mm).
4. **Water pump.** The drain between the two seals is 1.6 mm across and lies midway between their seats. It leaves 0.7 mm of metal on each side (calculated from the sizes in [`water_pump.part.txt`](source/water_pump.part.txt)). It was 2.6 mm across and left 0.2 mm behind the coolant seal's seat. Whether so small a hole drains freely has not been checked.
5. **Alternator cover.** Screw 3 is an M6 x 16 instead of an M6 x 25, because the longer screw reached into the way for the front cam chain. Only 6 mm of metal lies behind it, so it has 6 mm of thread. The other cover screws have 13 mm or more. The length is set in [`asm.py`](generators/asm.py).
6. **Balance plugs.** An interference of 0.030 to 0.045 mm keeps each plug in its hole. About 0.013 mm of it is lost when the crank is hot. Pushing a hot plug out should then take 4.7 to 8.9 kN, against about 60 N of endways force from an assumed 100 g of vibration ([`balance_plug.txt`](checks/results-1798126819-3b4d/balance_plug.txt), calculated with an assumed friction coefficient).

## Shells, dowels, keys and end location (issues #181 and #115)

Draft choices by Claude, recorded as decision D-29. Nothing here has been built or tested. Sizes are chosen in drafting (assumed) and set in `generators/cases.py`, `generators/asm.py` and the part files, unless marked otherwise. Clearances are measured on the model by `checks/fits.py`, and its record is [`fits.txt`](checks/results-1798086468-c6b7/fits.txt).

1. **Main shells.** Each pair is drawn 0.070 mm larger than its 41 mm bore. A 2.5 mm pin at the outer end of each bore stands in a notch in the upper shell, and is meant to stop the shell from turning if the press fit is lost. The bore is finished after pressing to leave 0.03 mm of clearance on the diameter when cold.
2. **Dowels.** Ring dowels line up the case halves, round joint screws 1, 11, 14 and 16. The ones round screws 14 and 16 are also meant to carry the sliding force behind the crank chamber and between the cylinders (decisions D-47 and D-55). Two more line up each head with its barrel. A band on each barrel's spigot centres the barrel in the case, and a 5 mm pin sets its angle.
3. **Joint face.** The narrowest strip between the crank chamber and the gearbox is now 5.1 mm wide (was 3.5), and a seventeenth joint screw stands beside it.
4. **Crank.** Two steel washers, one on each side of the right main bearing, hold the crank endways. Their sizes are the original's (documented). That the original uses them for this is inferred. The crank can move 0.2 mm in all. It must not move more than 0.25 mm to the left, or the starter gear could reach a circlip.
5. **Primary pinion and timing gear.** One 4 mm key sets the position of both. A left-hand M18 x 1.25 nut clamps them against a shoulder on the crank, at 160 N·m (thread and torque documented for the original). The clamp gives about 174 N·m of grip against 93 N·m of drive torque (calculated, with a friction coefficient of 0.12 assumed).
6. **Alternator rotor.** A 3 x 5 mm Woodruff key sets its position. The original's key is 3 x 4.8 (documented). The taper is meant to carry the torque. An M18 x 1.5 nut at 200 N·m presses the rotor onto it, with retaining compound (decision D-52). Friction alone should pass at least 342 N·m, against 302 N·m on the strongest cycles ([`twist.md`](../tools/cranktrain/twist.md), calculated).
    - The rotor is made to order: a steel hub and shell with twelve magnets. Its inertia is 2,007 kg mm² (calculated from the drawn sizes).
7. **Lay shaft.** A key drives the gear, and splines drive the left sprocket, which an M6 screw holds on. A spacer at the left bearing and a bronze washer beside the gear leave 0.1 mm of end movement.
8. **Camshafts.** A collar and the end flange bear on the two sides of the far bearing, with 0.1 mm at each. An M10 x 1 screw and a 3 mm pin hold each sprocket. The original uses a taper and an M16 x 1 screw (documented), for which there is no room.
9. **Gearbox shafts.** A relief 1 mm deep behind each blind bearing gives the shaft's end room.
10. **Valves.** Bronze guides, stem seals, split collets and 9 mm clearance shims are drawn for all eight valves. The stems are shorter by the thickness of the shim. The exhaust rocker clears the retainer's rim by at least 1.30 mm at the ten crank angles tried.
11. **Rocker.** A washer on each side takes up the 1.5 mm by which the rocker could slide along its pins.

### Fits and tolerances

Every tolerance here is proposed by Claude (assumed). A bearing, key or gear maker, or a machinist, has to confirm it.

| Joint | Fit or tolerance |
|---|---|
| Main shell in the case | 0.070 mm interference on the diameter, give or take 0.010; bore 41 mm H6 |
| Main journal in the shell, cold | 0.03 mm on the diameter, give or take 0.008 |
| Shell stop pin, barrel pin, camshaft timing pin | m6 pin; H7 hole where it is pressed in, G7 in the other part |
| Ring dowels | h6 dowel in H7 counterbores; centres within 0.02 mm, both halves of a joint bored in one setting |
| Barrel spigot band in the case | 0.05 mm of clearance on the diameter, give or take 0.02 |
| Camshaft, crank and lay shaft end movement | 0.2, 0.2 and 0.1 mm, set by choosing the washers |
| Valve guide in the head | 0.03 to 0.05 mm interference on the diameter |
| Valve stem in the guide | 0.02 to 0.05 mm of clearance; the original's wear limit is 0.08 (documented) |
| Rocker pins | press fit in the rocker's supports, H7/p6; 0.02 to 0.04 mm of clearance in the rocker. The original's wear limit is 0.08 (documented) |

### Gear backlash

Backlash is the free movement between the teeth, measured along the pitch circle at 20 °C. The teeth are drawn without a stated backlash. The gears are to be cut to these figures, with the shaft centres held to 0.03 mm either way. The hot figure allows for a case 80 K warmer, which grows more than the steel gears. A cold start at -20 °C takes away about half of that. All are calculated or assumed.

| Pair | Teeth, module | Centres, mm | Backlash, mm | Added when hot, mm |
|---|---|---|---|---|
| Primary pinion and clutch gear | 22/56, 2.5 | 97.5 | 0.10 to 0.16 | 0.065 |
| Crank timing gear and lay gear | 25/38, 2.5 | 78.75 | 0.10 to 0.16 | 0.053 |
| Clutch gear and oil pump gear | 56/20, 2.5 | 95 | 0.10 to 0.16 | 0.064 |
| Lay shaft sprocket and water pump | 44/22, 1 | 33 | 0.06 to 0.12 | 0.022 |
| Starter train | 9/45 and 45/57, 1; 10/54, 1.5 | 27, 51, 48 | 0.06 to 0.12 | 0.018 to 0.034 |

An error of 0.03 mm in the centres changes the backlash by 0.022 mm. The least backlash at -20 °C is then about 0.045 mm for the module 2.5 pairs and 0.02 mm for the starter train (calculated). The gearbox gears are bought, so their maker sets theirs.

**Not checked.** The heads and barrels with the new counterbores. The camshaft's screw and the lay shaft's screw against vibration. Dowels in the two side covers, which come with the cover screws (issue #173). 

## Roller on the exhaust rocker (issue #11)

Draft choices by Claude, recorded as decision D-41. Nothing here has been built or tested. First saved in live version `1798093259-9dc0`. Sizes are chosen in drafting (assumed) unless marked.

1. **Roller.** A ring of 14 mm outside diameter and 8 mm width turns on 12 needles of 2 x 6.8 mm round a 6 mm pin, in a fork at the end of each exhaust rocker. The ring is made to order and the needles are bought. The first version was 7 mm wide (D-49 gives the reason for the change). The greatest contact stress on the lobe is about 1,350 MPa, against a limit of 2,055 MPa for rolling contact at a hardness of HRC 58 (calculated, [`tools/valvetrain`](../tools/valvetrain/results.md); the limit is documented there).
2. **Lobe.** The exhaust lobe is redrawn for the roller. Its base circle is 12.4 mm in radius, because the roller would otherwise touch the sloped valve cover at full lift. The valves follow the same lift curve as before.
3. **Rocker.** The metal round the pin is 4.8 mm thick at the top and at least 5.6 mm below the pin, and the arms run into it without a sharp corner. The fatigue factor is about 1.7 against a target of 1.5, for 1,400 N at the roller and a pin that is free to turn (calculated, [`rocker_stress.txt`](checks/results-1798138273-d8d2/rocker_stress.txt); strength and fatigue allowance assumed). Until decision D-49 it was about 0.7, which the earlier test hid because it held the pin bore still ([issue #248](https://github.com/rjbarbour/aprilia-450/issues/248)). The rocker weighs 205 g, or 217 g with the roller and its pin.
4. **Springs.** The exhaust springs are stiffer, because the rocker is heavier: 3.2 mm wire, 17.0 mm mean diameter, 4 working coils.
5. **Clearances** at 56 crank angles over two turns ([`roller_gaps.txt`](checks/results-1798138273-d8d2/roller_gaps.txt)): the rocker keeps 0.96 mm from the spark plug's tube, 1.01 mm from the camshaft, 1.03 mm from the valve cover, 1.06 mm from the head and 1.50 mm from the cam caps. The roller keeps 1.52 mm from the valve cover. The rocker clears the spring retainers by at least 1.32 mm at the two crank angles tried. The valves keep 2.17 mm (inlet) and 2.54 mm (exhaust) from the pistons, against targets of 2.0 and 2.5 mm (assumed). The valve lift was within 0.02 mm of its curve at 72 crank angles on an earlier copy with the same lobes and rocker ([`lift_sweep.txt`](checks/results-1798093259-9dc0/lift_sweep.txt)).
6. **Decompressor.** Its lift, timing and release speed change little: it opens the exhaust valves by 0.90 mm before clearance and lets go at about 1,540 crank rpm (calculated, [`decompressor.txt`](checks/results-1798093259-9dc0/decompressor.txt)).

## Clutch release and springs (issue #183)

Draft choices by Claude, recorded as decision D-40. Nothing here has been built or tested. First saved in live version `1798090887-3062`; the release was changed for issue #227 in version `1798100622-72be`. The clutch drawn stands in for a bought one, whose sizes are not known, so every size below is assumed unless marked otherwise. [`checks/clutch.py`](checks/clutch.py) makes the sums ([record](checks/results-1798100622-72be/clutch.txt)).

1. **Clutch.** The pressure plate now stands on the inner side of the plates. Its six posts pass through the floor of the hub, with a spring round each, and a lifter plate holds the springs' outer ends. The hub's outer flange backs the plates. A nut with a lock washer holds the hub on the input shaft. The end of the shaft was not measured on an original.
   A spacer stands between the basket's bearing sleeve and the inner ring of the input shaft's clutch-side bearing, and a collar on the shaft stands against the other side of that ring. That bearing is a roller bearing, NJ 205 ECP, since decision D-61. The rib of its inner ring is on the gearbox side, so it takes no part of the clutch release's push. The hub nut therefore clamps every part between them (decision D-62, issue #278). The basket has 0.15 mm of end clearance and the shaft 0.1 mm of end movement, both as drawn.
2. **Release.** A shaft crosses the clutch inside the cover and leaves it at the top, leaning back 30 degrees. It turns in two needle bearings and a bush. A round nose on the shaft, 3.5 mm off the shaft's axis, pushes the flat end of a hardened piece inward, and that piece pushes the lifter plate through a thrust bearing. The shaft stands 3.4 mm to one side of the clutch's axis, so that the nose meets the piece within 0.3 mm of that axis (calculated). The bearings and the seal have the original's sizes (documented, `docs/reference/engine-reference-data.md` section 11).
3. **Cable.** A 30 mm arm on the shaft faces a stop for the cable's adjuster, cast on the cover. The cable, the lever and the arm's return spring are not drawn.
4. **Travel.** The plates are released at 1.5 mm. The release still works on plates worn by 1 mm, which is the wear the original's limits allow (calculated), and the cable's adjuster takes that up.

| Torque the clutch holds, N m (calculated) | New plates | Worn by 1 mm |
|---|---|---|
| Low-friction oil, static friction 0.106 | 191 | 174 |
| High-friction oil, static friction 0.152 | 274 | 249 |

The engine needs 122 N m at the clutch, and the design basis asks for 180. The two friction figures are for the JASO reference oils after 1,000 engagements (documented, [patent US 12,448,583](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12448583), tables 2 and 3). Real plates and oil will differ. Once the clutch slips on worn plates in the low-friction oil, it is calculated to hold 154 N m.

| Release (calculated) | New plates | Worn by 1 mm |
|---|---|---|
| Cable travel | 13 mm | 13 mm |
| Most pull in the cable | 253 N | 243 N |
| Most pull at the lever, for a 5.5 to 1 lever and a cable that passes on 80% (both assumed) | 57 N | 55 N |

**Checks.** Nothing overlaps with the clutch engaged, released, or engaged on worn plates, apart from the plates themselves, which are drawn at full thickness. The lifter plate stays at least 0.5 mm from the cover, which it reaches with the clutch engaged on worn plates, and the released pressure plate stands 0.5 mm from the basket (both measured in the model by [`checks/clutch_gaps.py`](checks/clutch_gaps.py), in five positions: [record](checks/results-1798100622-72be/clutch_gaps.txt)). In the bike mock-up the shaft and its arm stand 24 mm from the frame's castings (measured there, to a scan that matches the engine's mounts to within 1 to 4 mm: [record](checks/results-1798100622-72be/clutch_bike_gaps.txt)).

**Not settled**

1. The lever is calculated at 57 N, for an assumed lever ratio and cable. Nobody has tried it. If the engine oil is fixed at a high-friction grade, springs a quarter weaker would still hold 180 N m, even on worn plates (calculated).
2. In cold oil the released clutch is calculated to drag with up to 41 N m at idle, as an upper bound with every gap full of oil. In hot oil the figure is 2.3 N m.
3. With new plates released, the nose presses on the release piece with 2.3 kN, at about 1,400 MPa along a line (calculated). Both are hardened, but no limit for this contact was sourced.
4. The release pushes the input shaft against its left bearing, a 6303, with 2.27 kN. That is 69% of the 3.28 kN that the bearing may carry as a steady axial load ([calculated](checks/results-294/clutch.txt); limit documented there; decision D-71).
5. Friction between the nose and the piece still pushes the piece sideways, with up to about 230 N at an assumed friction coefficient of 0.10 (calculated). The thrust needle bearing that locates the piece is not made for side load (recalled).
6. A Rekluse automatic clutch is still possible in principle. Whether one accepts this release has to be asked of the maker.
7. The brake pedal and the rider's boot are not in the mock-up, and the cover now stands out 11.5 mm further at the release shaft than before the release was drawn.

## Oil cooler (issue #156)

Draft choices by Claude, recorded as decision D-37. Nothing here has been built or tested. First saved in live version `1798087568-0cc2`. Sizes are chosen in drafting (assumed) and set in `generators/cases.py`, `generators/cooler.py` and the part files, unless marked otherwise.

1. **Core.** Sixteen rows, 210 x 122 x 50 mm overall, with M22 x 1.5 ports 122 mm apart (documented, [seller's page](https://dcprestige.co.uk/products/setrab-proline-16-row-oil-cooler-210mm-length-series-1-with-m22-ports-1)). It is calculated to pass about 49 W/K with air at 5 m/s, from the [maker's performance graphs](https://www.s-v-c.co.uk/m/help_and_instructions/Setrab-ProLine-STD-performance-graphs.pdf) (documented). The need is about 41 W/K at a steady 70 mph (calculated on issue #13), and the design basis proposes 45. The air speed behind the front wheel is not known.
2. **Place.** It lies across the engine below the front exhaust pipe, leaning back 21 degrees. `generators/cooler.py` holds its position.
3. **Bracket.** A welded aluminium frame stands on four new bosses on the front face of the right case half. One boss stands 16 mm further right than the one above it, so that the starter motor can slide back out of the left half. The cooler and its bracket have to come off before the starter does.
4. **Guard and shield.** A slotted plate in front is meant to stop stones. A folded steel sheet above is meant to keep the exhaust pipe's heat off the core and the hoses.
5. **Oil's way out.** The pump's pressure drilling used to end in a plug on the case's front face. It now ends in a 45 degree union, after the relief valve. The right main bearing's feed has its plug beside this union. That plug is now M6, because the clearance for an M8 plug cut into the union's sealing face.
6. **Way back.** Oil returns through a boss on the side of the filter tower, outside the filter element.
7. **Thermostat valve.** It screws into the floor of the alternator chest and closes the end of the dirty gallery. While the oil is cold the gallery is open, and most of the oil passes straight to the filter. From about 80 °C (assumed) the valve closes and the oil has to go through the cooler. Its spring is meant to let oil past at about 150 kPa (assumed) if the cooler is blocked.
8. **Coolant.** The cooler gives its heat to the air, so it adds nothing to the coolant. The radiators' account in [`tools/budgets`](../tools/budgets/results.md) does not change.

| Gap, measured in the bike mock-up | mm |
|---|---|
| Guard to front tyre, wheel at its nearest | 25 |
| Heat shield to front exhaust pipe (route guessed) | 15 |
| Hose from the pump to front exhaust pipe | 25 |
| Hose from the pump to the tank's oil hoses (route sketched) | 8 |
| Union on the case to the tank's oil hoses (route sketched) | 2.6 |
| Bracket to the tank's oil hoses (route sketched) | 1.3 |
| Bracket to the frame scan, the nearest cooler part | 173 |

All the gaps are in [`bike_gaps.txt`](checks/results-1798087568-0cc2/bike_gaps.txt). The wheel was moved along the forks with the steering straight. An earlier search, with a plain box in place of the cooler, also turned the steering to its lock (calculated).

**Checks.** The build has 358 bodies and no overlaps. `oilpath.py` finds every passage open, and `gearbox_flood.py` finds that the gearbox still opens only to its breather. The checks found three faults in the first drawing, which are corrected: the valve's bore broke out through the front of the case, the return port stopped short of the filter tower, and the plug's clearance cut the union's sealing face. [`headwater.py`](checks/results-1798087568-0cc2/headwater.txt) found a fourth, from the valve guides of issue #115. The exhaust guides' bores left about 0.6 mm of metal to the coolant. A sleeve in [`head.part.txt`](source/head.part.txt) now keeps 2.5 mm. That correction was saved in live version `1798088478-64d1`.

The contact check found a fifth: the two hoses touched where they cross in front of the case. The 45 degree union is now 6 mm longer, and they cross 5 mm apart. Live version `1798090887-3062` has this correction. The review of pull request 218 found a sixth: the guard's feet stood 1.5 mm off the cooler's ears, and the rubber mounts' front studs ended 3 mm short of the outside of their self-locking nuts. The feet now sit on the ears and the studs are 3 mm longer. Live version `1798093518-bb37` has this correction, with the exhaust rollers of issue #11, which are not in this folder yet.

**Not settled**

1. The way round the cooler is calculated to lose 70 kPa at a steady 70 mph and 73 kPa at 9,000 rpm ([`coolerflow.txt`](checks/results-327/coolerflow.txt)). The core takes about 7 kPa of that, read off its [maker's graphs](https://www.s-v-c.co.uk/m/help_and_instructions/Setrab-ProLine-STD-performance-graphs.pdf) for a thicker oil (documented). The total is more than the first allowance of 50 kPa (assumed). Without the core, the figures grew from 36 and 44 kPa to 63 and 66 when the piston oil jets took more oil (issue #316). The relief valve stands before the cooler, so only the oil that the engine takes goes that way: about 9.7 and 9.9 l/min (calculated). Most of the loss is in the 6 mm drilling, the two 7 mm unions and the 8 mm tails of the elbows. Wider ones would leave more pressure for the bearings.
2. No thermostat valve of this size has been found.
3. The stress in the bracket and its natural frequency on the rubber have not been worked out.
4. The tank's oil hoses need a new route in the mock-up, about 10 mm further out.
5. The core's weight, 889 g, comes from its drawn shape, not from the maker.

## Barrel jacket (issue #182)

The barrel's jacket was 5.5 mm wide and its bore wall 4.5 mm thick. The jacket is now 3.5 mm wide and the wall 6.5 mm. The outside of the barrel has not changed. Decision D-32 gives the reasons. [`barreljacket.py`](checks/barreljacket.py) makes the sums, and all its results below are calculated.

| Quantity | Before | Now |
|---|---|---|
| Movement of the wall's free top edge, gas 8 / 15 mm down the bore | 45 / 56 µm | 30 / 39 µm |
| Most stress in the bore wall, the same two cases | 77 / 96 MPa | 49 / 66 MPa |
| Fatigue factor, target 1.5 (assumed) | 1.11 / 0.89 | 1.74 / 1.29 |

The gas pressure is 9.2 MPa (assumed). It has fallen a good deal by the time the piston uncovers 15 mm of the bore, so the second case is harsher than the engine is expected to be (not calculated).

| Coolant in one barrel | 70 mph | Rev limiter, full throttle |
|---|---|---|
| Bore wall above the coolant's temperature | 45 K (73 before) | 72 K (118 before) |
| Pressure lost in the jacket | 0.43 kPa | 0.66 kPa |

These rest on 40% of the cylinder's heat going to the barrel (assumed). Two other places cost more pressure than the jacket at 70 mph: the gasket's two metering slots, 2.0 kPa, and the barrel's 11 mm inlet, 5.1 kPa.

**Gasket.** Its five round holes, 7.5 mm across, would have hung over the bore wall. Two curved slots as wide as the jacket replace them. `headwater.py` finds that the coolant still reaches the head's outlet and stays out of the bore, the cam chain tunnel, the cam box and the outside.

**Not settled.** A foundry has to confirm that it can cast a 3.5 mm gap. The stress sum takes a plain ring in solid bricks. It leaves out the head's clamp and grip, the stud columns and the chain tunnel.

## Coolant hoses from the water pump to the barrels (issue #13)

Draft choices by Claude, recorded as decision D-69. Nothing here has been built or tested. Sizes are chosen in drafting (assumed) and set in [`coolant.py`](generators/coolant.py), unless marked otherwise.

1. **Pump outlet.** The outlet leaves the pump as one neck, 21 mm across with a bore of 15 mm, and divides into two spigots 16 mm across with bores of 11 mm. The fork is part of the pump body's casting. The space beside the front cylinder head has no room for two separate necks.
2. **Hoses.** Each hose has a bore of 16 mm and a wall of 2.5 mm, and its bends follow a radius of about 24 mm. The front hose is about 115 mm long and the rear hose about 199 mm, along the middle (measured). Four clips hold them.
3. **Barrel spigots.** The spigot on each barrel now points towards the front and up. It was drawn pointing to where the crankcase breather now stands. The least wall round its bore is 2.45 mm (measured).
4. **Room.** Nothing overlaps (measured). The least gaps are 1.3 mm between the two hoses where they leave the fork, 2.8 mm from the front hose to the front cylinder head and 2.3 mm from a clip to the crankcase breather's union. At the fork both hoses are fixed to the same casting. The other two gaps are small for parts that move. The lugs of the clip have to point away from the union.
5. **Pump screws.** The five screws that hold the pump go right through the 8 mm wall of the alternator cover, so their threads need sealant. Blind holes do not fit, because the lay shaft sprocket turns 2 mm behind that wall (measured).
6. **Pressure.** At the rev limit the pump has to push about 39 l/min round the circuit. That takes about 68 kPa, and between 48 and 97 kPa with the uncertainty of each step (calculated, with the radiators and the thermostat assumed at 10 kPa each). The pump should give 74 to 117 kPa (calculated). The two ranges overlap, so the flow at the rev limit is not certain. The steps are in [`tools/budgets/results.md`](../tools/budgets/results.md).
7. **Filling.** The highest points of the two hoses can hold air when the engine is filled. The flow should carry it to the radiators, but that has not been calculated. Fill the engine with the bike upright.

**Not drawn.** The hoses to and from the radiators, the thermostat and its housing are not drawn, because the places of the radiators are only guessed in the bike mock-up.

## Inside of the oil pump, strainers, and piston oil jets (issue #296)

Draft choices by Claude, recorded as decision D-72. Nothing here has been built or tested. Sizes are chosen in drafting (assumed), and the gaps are measured in the model, unless marked otherwise.

1. **Rotors.** Four sets stand on one shaft: from the inner end outwards the crank chamber's, the feed's, the alternator chest's and the clutch chest's. They are 7.8, 4.8, 3.9 and 3.9 mm wide. Each inner rotor has four lobes and each outer one five. The outer rotors turn 2.4 mm off the shaft's axis. The curve of the inner rotor is calculated in [`pump.py`](generators/pump.py) so that the two touch at every lobe, less 0.04 mm.
2. **Ports.** [`pumpways.py`](checks/pumpways.py) turns the rotors to six positions and searches the space round them. Each set opens only to its own inlet and its own outlet. Each mm of width sweeps 0.369 cm³ a turn (calculated from the drawn shapes, [`pumpways.txt`](checks/results-296/pumpways.txt)).
3. **Plates.** Three steel plates of 2.2 mm part the sets. Each has three feet that stand in grooves in the pump's body, so the plates cannot turn and the oil's pressure cannot push them on to the rotors. One foot is longer and stands in a notch in the cover, which sets how the body is turned.
4. **Cover.** Three M5 screws hold the cover and the pump in the case. Their heads stand 1.3 mm from the pump's gear and from the clutch basket. The third screw's ear stands 1.1 mm from the chest's wall.
5. **Strainers.** One stands in the oil well under the crank, one at the foot of the alternator chest and one in the pump's pickup. The first loses about 10 kPa with hot oil at the rev limit (calculated, [`tools/budgets`](../tools/budgets/results.md)). They are pushed in before the case halves are joined, and cannot be reached afterwards, except the one in the pickup.
6. **Jets.** [`jets.py`](checks/jets.py) turns the crank train through a full turn and records this in [`jets.txt`](checks/results-296/jets.txt). Each piston has two oil jets with holes of 1.25 mm, one on the inlet side and one on the exhaust side. The oil meets the crown between the pin's bosses, 12 to 24 mm from the pin's axis, at every crank angle. If the stream spreads by 2 degrees, its edge touches the rod's small end for part of the turn. Through a full turn the least gap is 1.3 mm to a piston, 4.6 mm to the crank and 4.7 mm to a rod or its cap.
7. **Oil to the jets.** [`pistonjets.py`](generators/pistonjets.py) works out the drillings. The rear exhaust jet gets its oil through a steel pipe of 4 mm in the alternator chest. The pipe's lowest natural frequency is about 2,000 Hz (calculated by hand for a fixed length of 90 mm). The crank turns at 150 Hz at 9,000 rpm. `oilpath.py` finds every passage open ([`oilpath.txt`](checks/results-316/oilpath.txt)).
8. **Cold oil.** At 1,900 rpm with oil near 0 °C, the oil that arrives at each scavenge set needs 3 to 19 kPa to enter it. If oil stands in the alternator chest, its drilling lets only about 0.7 l/min through at 50 kPa (calculated, `tools/budgets`), so that chest empties slowly until the oil is warm.
9. **Barrel.** The bore of the coolant inlet ran 1.7 mm into the cylinder's wall, and the spigot's root left a lip across the jacket. Both are corrected in `coolant.py`.

**Not drawn or not calculated.** The three valves' balls and springs, the washers and the stakes that hold the jets and the seat ring are not drawn. The balls and springs are sized by calculation in [`tools/budgets`](../tools/budgets/results.md). The case halves have not been solved for stress with the new drillings.

## Lighter small parts (issue #167)

Draft choices by Claude. Nothing here has been built or tested. Together these changes take 0.40 kg off the engine as drawn. The sizes are set in the part files. The stresses are calculated by hand formulae in [`checks/light_parts.py`](checks/light_parts.py) from assumed loads, and its record is [`light_parts.txt`](checks/results-1798083675-4022/light_parts.txt). The masses are measured on the model.

| Part | Change | Mass, g |
|---|---|---|
| Lay gear | The web between the hub and the rim is 4 mm thick instead of 10 | 347 to 245 |
| Oil pump drive gear and shaft | The web is 4 mm thick instead of 12 | 191 to 140 |
| Timing lay shaft | A 6 mm bore runs right through it | 246 to 202 |
| Alternator cover | The 8 mm plate is pocketed from the inside to 4 mm, except at the joint, round the dome, behind the water pump and round the starter idler's pin | 592 to 455 |
| Upper mount spacer | 7075-T6 aluminium, 22 mm outside, in place of an 18 mm steel tube | 178 to 112 |

The mount spacer's wider ends spread the bolt's clamp load, so the pressure on the cast lugs falls from 160 to 91 MPa for an assumed clamp load of 26.6 kN (decision D-25). The spacer clears the nearest part, the rear barrel, by 18.0 mm (measured, [`spacer_gaps.txt`](checks/results-1798083675-4022/spacer_gaps.txt)).

**Not checked.** Vibration of the thinner gear webs and cover plate, noise, distortion of the gears in heat treatment, and corrosion between the aluminium spacer and the steel bolt.

## Crank balance plugs, bushed rods, piston, rocker and water pump (issues #12, #13 and #170)

Draft choices by Claude, saved in version `1798089238-b311`. Nothing here has been built or tested. The reasons are in decisions D-35 and D-36. The records are in [`checks/results-1798089238-b311/`](checks/results-1798089238-b311/), and the strengths in them are assumed or recalled.

1. **Crank.** Each web has two holes for tungsten alloy plugs. The lowest fatigue factor is 1.57 on the average full-throttle cycle at 3,000 rpm and 1.30 on the strongest cycles ([`crank_fatigue.txt`](checks/results-1798089238-b311/crank_fatigue.txt)). The same record shows that a mesh of 1.3 mm at the grooves reads about 11% too low.
2. **Rods.** The small end is 1 mm larger all round and holds a copper alloy bush. The lowest fatigue factor of the rod and cap is 2.04, on the strongest cycles at 9,000 rpm ([`rod_fatigue.txt`](checks/results-1798089238-b311/rod_fatigue.txt)). The bolts' preload and factors are in [`rod_bolts.txt`](checks/results-1798089238-b311/rod_bolts.txt).
3. **Piston.** The pin bosses are stiffer, and the piston is 224.3 g (was 211.5). On assumed loads and recalled strengths, its lowest calculated fatigue factor away from the pin bore is 1.20, below the target of 1.5. The solve is cold and leaves out the thermal stress ([`piston_stress.txt`](checks/results-1798089238-b311/piston_stress.txt)). Decision D-73 has since changed the shape. The present figures are in [`piston_pin.txt`](checks/results-1798161279-c80a/piston_pin.txt), from [`tools/strength/piston`](../tools/strength/piston).
4. **Exhaust rocker.** Its arm is deeper, because the earlier one had a calculated fatigue factor of 0.64. It is 1.71 in version 1798089238-b311. Issue #11 has since replaced this rocker in the live model with one that carries a roller, so this result does not apply to the new part. The script that made it, `rocker_stress.py`, is in commit `c82f566` ([`rocker_stress.txt`](checks/results-1798089238-b311/rocker_stress.txt)).
5. **Barrel, timing gears and cam chains.** Hand sums are in [`hand_stress.txt`](checks/results-276/hand_stress.txt). With the present valve springs (D-41), the timing gears' teeth reach 143 MPa in bending and 851 MPa in contact, against recalled limits of 430 and 1,500 MPa. Each cam chain is loaded 4.8 times below its breaking load (calculated, #276). The earlier file, [`hand_stress.txt`](checks/results-1798089238-b311/hand_stress.txt), used the torque of the earlier springs and wider timing gears. The studs are calculated in `tools/strength/stud`. The primary gears are in [`primary_gears.txt`](checks/results-1798156838-e9d7/primary_gears.txt) (decision D-54).
6. **Water pump.** The body holds the shaft in two ball bearings, a coolant seal, an oil seal and a drain between them. The gear is pressed on last, because the circlip that holds the bearings cannot be reached once the gear is on.
7. **Filter bypass.** A stand-in for a bought valve is drawn in the outer end of the filter element.

`checks/small_solve.py` holds the solver that `piston_stress.py` uses.

## Changed in an earlier version (issue #67)

1. Piston: the four valve pockets are deeper, and the inlet pockets are 2 mm narrower so that 3 mm of metal stays over the top ring groove. Deepening alone left 2.83 mm (`trial1_topland.txt`).
2. Head: the wall between the two branches of each port fork ends in a rounded nose, and the ridges it leaves along the roof and floor are rounded to match. `ports.py` writes this.
3. `build_it.tab.txt`: two notes changed by hand, for the pockets and the septum.
4. The five rod and cap stress set-ups were not re-run. Their loads are those of the piston before it lost about 1 g.

New checks: `topland.py`, `pocketvol.py`, `septum.py`, `lobecentre.py`. They and `chamber.py` read the engine's figures from `source/` through `dims.py`. `chamber.py` now stops when its probe fails, instead of reading the previous run's distances.

## Changed in the version before (issues #58 and #11)

Ports:

1. Each branch leaves its valve along the valve axis, makes one bend and joins the round face bore through a blended fork. The face bores have not moved, so the interface is unchanged.
2. A rubber inlet sleeve fills the 4 mm gap between each throttle body and its head, tapering from the 38 mm throttle bore to the 36 mm head bore. Only the part in the gap is drawn (replaced by a screwed spacer, issue #173).
3. One ledge of 0.15 mm remains at the start of each fork, facing downstream.

Cam lobes:

4. The inlet lobes follow the lift curve from `tools/cam/`, with clearance ramps and an acceleration that is continuous through its fourth derivative.
5. The exhaust lobes are redrawn for the rocker's 6 mm pad radius with a lift curve of the same construction and gentler proportions (assumed), which leave no hollow flank.
6. `asm.py` sets each rocker's starting angle from the exhaust curve.

Also in this snapshot, from other work in the 3D Builds design and not from these two issues: the clutch and gear set parts are marked as bought or carried over, with new designations (the parts list work, issue #16).

## Changed earlier (issue #52)

The owner saw large solid volumes in a section on x = 82.8 mm. The solid metal was behind the chest floor and gearbox face, which the section showed as plates.

1. Chest floors, both halves: thinned from 10 mm to 5 mm, with islands kept round bearings, screws and oilways.
2. Bore blocks, both halves: pockets from the chests beside and behind each bore.
3. Pivot wall and lower rear mount lug, both halves: one pocket below the pivot and one in the lug, leaving 8 mm round the mount bore.
4. Left half: the block beyond the end of the scavenge well. Right half: the pump block and two floor blocks, leaving 5 mm to the pressure drilling, relief valve thread, pump pocket and tank feed.

Thick metal that stays, with the reason, is listed in `lumps_case_left_after.txt` and `lumps_case_right_after.txt`: the deck flanges, stud bosses and lay shaft boss (head clamp load); the pivot wall (no pivot load has been checked); the right-half floor (four drillings and the pump pocket run through it); the front lower corner on the left (galleries and filter foot); the mount lugs and the output bearing boss.

Checks re-run at this version: oil path open with no blocked point in 676; drilling-wall output identical before and after; no joint screw hole loses metal at 2.0 or 3.0 mm; no probed point behind the bolt-head groove lost metal; no overlaps at rest or in the quick motion check.

## Changed earlier (issue #50)

1. Rod: bolts moved out 1 mm to 25.5 mm from the centre; small end has 7 mm of metal round its bore (was 5.5); two 2.5 mm oil holes 40° either side of the top replace one at the top, where the pull test peaked; the shank flares to 32 mm at the big end.
2. Cap: crown 12 mm thick (was 6.5); bolt seats 14 mm below the joint.
3. Cases: a groove 1.5 mm deep and 14 mm wide in each crank chamber, at 62.5 mm radius, in line with the bolt heads. Without it the cap's seats could not be lowered and the cap failed beside the pockets.
4. Bolt: M8 x 1 x 32, 14 mm of thread engaged.
5. Mass: rod half 338.7 g (was 299.9 g), cap 127.5 g (was 75.2 g).

The changes for the safety review (issue #23) are listed in the commit that brought in version `1797976742-71da`.

## Breathers (issue #260)

Draft choices by Claude, recorded in decision D-59. Nothing here has been built or tested. The figures are calculated in [`tools/breather`](../tools/breather/results.md).

1. **Way of the gas.** The gas leaves the crank chamber through a 7 mm passage in the right case half and a reed valve on a 12 mm port. It enters the right-hand part of the hollow between the cylinders, the first room. It then passes the separator plate into the left-hand part, the second room, and leaves by the union at x = 34 for the air box.
2. **Oil tank's vent.** The union at x = -22 takes the hose from the oil tank's vent into the first room, so that the tank's gas passes the separator too.
3. **Separator.** `breather_separator` is a plate at x = 14 with eight 3 mm holes and a strip 5 mm behind them. It is screwed to two bosses in the left half, on the seal `breather_seal`. `cases.py` holds the sizes of all three.
4. **Valve.** The petal is 0.15 mm thick and its stop is curved. Both are set in [`reed_valve.part.txt`](source/reed_valve.part.txt). After a change to either, run `tools/breather/breather.py`.
5. **Side chests.** A 7 mm hole joins each chest to the room beside it, so that the scavenge pump should not lower the pressure in the chests.
6. **Checks.** `checks/oilpath.py` follows the passage, both unions and both vents through the metal. `checks/oilpockets.py` measures the oil that cannot run to a drain, for the engine upright and at four tilts. It stops with a fault if a side chest or a breather room is open to the crank chamber or the gearbox. It takes about a minute, and `tools/breather/` prints its figures. On the case halves combined for issue #252, the least new wall is 3.5 mm, at the separator's screw holes.

## Known faults in this snapshot

1. Cases: the bearing walls reach the 1.5 fatigue target only with the radii of decision D-47 and an assumed fatigue strength, and no foundry has been asked for either. The walls round the main bearings, the lower rear mount, the swingarm pivot wall and the upper mount lugs have been stress-tested, and the mounts also with landing loads (item 22). The other pockets have not. The load that reaches the upper lugs is calculated for an assumed range of frame stiffness, and the right lug is not shown to carry it (decision D-42). Casting draft and core support are not considered (issue #14).
2. Rod: fails the pull criterion at 10,500 rpm, so the rev ceiling stays at 9,000 rpm. Titanium wears against steel: a hard coating on the side faces and a small-end bush or coated pin are needed and not drawn. The big-end bore closes in by up to 37 µm across the joint at 9,000 rpm; the bearing's oil film is then thicker than in a rigid rod (calculated, [`tools/rodfilm`](../tools/rodfilm/results.md)). The crank's wide grooves take away some of the face the rod runs against. The bolt is a bought one, drawn from sellers' figures and a photograph (D-60, [rod bolts](../docs/reference/rod-bolts.md)); its head's diameter, neck and thread length must be measured before the rods are made. The bolts, threads and preload are worked out by hand only, and the fits of the cap's locating pins are not chosen.
3. Oil filter: the element is small (30 x 12 x 24 mm) and works hard for its size (calculated, `tools/budgets/results.md`). Its bypass valve is a stand-in for a bought one.
4. One O-ring goes round both oil galleries where they cross the case joint. Between the two galleries only the joint sealant keeps unfiltered oil out of the filtered oil. About 0.09 ml a minute is calculated to pass through a gap of 0.01 mm, and 11 ml a minute through 0.05 mm, of about 7 litres a minute.
5. Crank: the rod bearings' oil hole does not replace all the oil that the film loses at its sides (calculated, D-66). The edges where the oil drillings meet inside the crank are drawn sharp and need smoothing. Each journal-to-pin drilling passes 2.34 mm from the groove round the crankpin (calculated).
6. Breathers: the separator, the valve's petal and the vents to the side chests are calculated from an assumed blow-by and are not tested ([Breathers](#breathers-issue-260)). The hoses are not drawn. The gearbox union stands 4.75 mm behind the case's rear face; the frame scan comes no nearer than about 59 mm to the seat's centre (calculated from the scan match in reference data section 6). The swingarm, shock and hoses are not in that scan. The room round the two crankcase unions is unchecked.
7. The clamp of the case joint screws (D-55) and of the cylinder studs (D-53) is calculated and not tested. Most other screw torques are not set, joint sealing between the screws is not calculated, and spot faces are not drawn. The head gasket has to be thicker at two places round the bore, and no maker has been asked.
8. Two joint screws stand 23.5 mm and 25.6 mm from the swingarm pivot centre (calculated from the screw table), and the sprocket guard's rear wall about 13 mm (reported by the safety review; not re-measured). The swingarm is not drawn, so that room is unchecked.
9. Gear selector: the places of its drum and fork shafts are scaled from photographs, not measured, and its springs, lock plate and new plate are not worked out (decision D-61). The seals that are not drawn are listed [above](#gear-selector-and-seals-issue-261).
10. Piston: the gap targets (2.0 mm inlet, 2.5 mm exhaust) and the 3 mm of metal over the top ring groove are rules of thumb (assumed). Crown heat and ring land strength are not worked out.
11. Head: 2.5 mm of metal between the inlet ports and the chamber at the thinnest. The build tool reported that the septum rounding "may not be built the way that was meant". The drawn exhaust ports have a thin lip of aluminium on top of each valve seat ring at the inside of the bend, 45 to 50 degrees at its edge, and ledges of up to 0.3 mm where the branches meet the fork ([measured](checks/results-1798177608-8e28/portedges.txt)). A build step has them blended by hand, to a radius of 1 mm at the lip (issue #309). The inside of the bend itself has a radius of only 2 to 3 mm (calculated), and the step does not change that.
12. Exhaust roller: its ring has to be made to order, and no maker has been asked (issue #233). Its rating of 2,970 N is calculated, for 0.01 mm of radial clearance. Oil reaches it only as spray, the staked ends of its pin are not drawn, and its wear when it slips is not calculated. The model gears the valve to the rocker at a fixed ratio.
13. The front exhaust valves stand 0.29 mm further into the chamber than the rear at firing top dead centre. Not re-checked at this version, where both chambers measure the same volume.
14. Crank balance plugs: the press fit of 0.020 to 0.035 mm rests on assumed strengths, an assumed crank temperature and a recalled stiffness of the tungsten alloy (`results-1798138598-88ef/crank_plug_fit.txt`, decision D-50). No plug has been pressed in and pushed out.
15. Crank: the fatigue estimate rests on assumed strengths. The rotor's joint has 1.13 times the friction it needs, and 1.49 times with retaining compound (calculated with assumed friction and damping, decision D-52). No sample joint has been twisted. The alternator's output is calculated in [`tools/alternator`](../tools/alternator/results.md) and has not been measured (decision D-74).
16. `build_it.tab.txt` has no generator now, so a change to the build order has to be made in the tab by hand.
17. Exhaust rocker: its fatigue factor of about 1.7 rests on an assumed strength for the cast steel, and nothing has been tested.
18. Cylinder head: the metal between the exhaust valves should yield each time the engine is warmed fully (calculated). How long it lasts depends on how few pores the casting has there, and no foundry has been asked (decision D-48).
19. Crank position sensor: Bosch gives its data for a wheel of 60 teeth less two, about 160 mm across. How well the sensor reads eleven teeth beside the rotor's magnets has to be tested, at cranking speed above all (estimated signal in decision D-74). The stator's wires are held only by adhesive, and their grommet by its own squeeze (decision D-52).
20. Cam chain tensioner: none is chosen yet. The one that is chosen needs a rounded tip of 12 mm radius. Vibration of the chain and wear of the nylon face are not calculated (decision D-65).
21. Left case half: the gearbox's end wall, round both of its bearings, is thickened by pads and has radii at their feet (decision D-63). With warm bearings that can only push on their seats, its lowest fatigue factor is calculated at 1.51 in second gear at 47.5 N m, against a target of 1.5, at the lower screw hole of the bearings' retaining plate. That comes from a solve of the whole case on elements of 1.2 and 0.6 mm; a model of the gearbox part alone gives 1.76. The wall has not been tested. In the right case half, the ring under the output shaft's bearing is thicker since version `1798177608-8e28`, because its seat had 0.87 in first gear. It now has 1.50 on elements of 2 mm and 1.52 on 1.5 mm in first gear at the same torque ([record](checks/results-207/right_bearing_seat.txt)). An independent model gives 1.49 on 2 mm and 1.60 on 0.5 mm. The margin is small: it rests on the 1 mm radius in the seat's corner and on the assumed fatigue strength. These figures come from models of the gearbox part alone. The whole case has not been solved with this shape.
22. Case halves: the lower rear mounts are too weak for a hard landing that repeats. A hard landing is taken as a rear wheel force of 6.5 kN (assumed). A groove along the roof of the recess for the frame's lug raises the factor at 6.5 kN from about 1.1 to 1.32 on the left and from 1.25 to 1.40 on the right, against a target of 1.5 (calculated, [record](checks/results-14/rear_mounts.txt)). The left mount reaches the target at 5.7 kN and the right one at 6.1 kN. The stress there is compression, which the calculation treats as cautiously as tension. No shape tried within the present space reached 1.5, so more needs a change to the mount, which is Robert's decision ([issue #14](https://github.com/rjbarbour/aprilia-450/issues/14)). The groove is drawn since version `1798252062-0074`. The left upper lug reaches the target at 5.4 kN. A thin ridge at the top of the left main bearing's wall had a factor of 1.0 with the engine firing in version `1798177608-8e28`. The corner beside the oil tube is now filled, and the lowest factor there is 1.53 (calculated, [record](checks/results-14/left_wall_ridge.txt)). The pocket floors and the left bearing wall were solved in detail for the firing loads and have 1.56 or more ([record](checks/results-14/chest_pockets.txt)). The whole case has not been solved with those loads on exactly this shape. So this version is not shown to meet the target everywhere.

Item 1 belongs to issue #14, item 2 to #12, items 3 to 6 to #13, item 7 to #14, item 8 to #2, item 9 to #14 and #15, item 10 to #57, item 11 to #14, items 12 and 13 to #11, items 14 and 15 to #12, item 16 to #33, item 17 to #248, item 18 to #249, item 19 to #241, item 20 to #279, items 21 and 22 to #14 and #207.
