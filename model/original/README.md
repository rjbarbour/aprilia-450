# Unmodified and modified RXV 450 engine models

This folder holds the source of two 3D models: the RXV 450 engine as Aprilia made it (issue #175), and the same engine with the changes of decisions D-15, D-18 and D-30 (issue #177). Both come from the same part templates, so a correction to an original part reaches both engines.

Nothing should be made from these models. The outside faces and the shaft positions follow measurements, but most internal shapes are scaled from pictures or assumed. Someone qualified must check any part before it is made or run.

- [Unmodified engine in 3D Builds](https://claude.ai/artifact/VGvzfbt4SAPFj24nrm6kY7) (private to the owner)
- [Modified engine in 3D Builds](https://claude.ai/artifact/99tH6KoMCTuw3SmbM281w2) (private to the owner)

Both are generated from the source here and saved after each change to it.

## Files

| File | Contents |
|---|---|
| `dimensions.csv` | Every dimension of the original engine that has a source or was worked out, with its status and source. It is the only place that defines them |
| `modified.csv` | The rows that the modified engine replaces |
| `parts.py` | The part templates. A bare number in a template is a drawing choice (assumed) |
| `geometry.py` | Gear meshing, chain planes and camshaft lobes |
| `generate.py` | Writes the part files, the assembly and the page's tabs for one engine |
| `test_original.py` | Tests that need no 3D Builds command |
| `measure.py` | Measures the compression ratio and the gaps between valves and pistons in a built model |
| `contacts.py`, `contacts/` | The contact check of `model/checks/contacts.py` for these two engines, its records and its listed exceptions |

The two case halves are not here. They are traced from photographs and from the engine scan, which are third-party material, so `generate.py` copies them from a folder that you name. The project's file store holds the script that writes them. Neither engine can therefore be built from a fresh clone alone. The tests and `contacts.py check` do run from one.

## How well each dimension is known

| Status | Meaning | Dimensions in `dimensions.csv` |
|---|---|---|
| Measured | Read from the scan of an SXV 550 engine | 35 |
| Documented | In the service manual, the parts catalogue or Aprilia's technical course | 57 |
| Calculated | Worked out from other dimensions, or inferred | 14 |
| Scaled | Read from a section drawing or from photographs, to about 1 to 3 mm | 52 |
| Assumed | No source. Chosen to fit the space and the other dimensions | 37 |

"Scaled" is a narrower label for a figure that the repository's rules call calculated: a length in a picture multiplied by a scale worked out from a known dimension in it. Issue #175 asks for the separate label, because these figures are less certain than the other calculated ones.

Each part file that `generate.py` writes lists its own dimensions with their status and source. The Accuracy tab of each 3D Builds page colours every part by what its shape mainly rests on. In the unmodified engine that is 11 parts measured, 93 with the main size from Aprilia, 25 scaled and 58 assumed.

The scan is of an SXV 550, and the engine modelled is an RXV 450. Decision D-31 gives the two corrections made for this: the heads stand 7.4 mm closer to the crank than in the scan, and the front sprocket stands 8 mm further in. The rest of the outside is taken to be the same (assumed).

## What the modified engine changes

| Change | In the model | Decision |
|---|---|---|
| Pistons for 12:1 in place of 13:1 | A shallow dish in the crown | D-15 |
| DLC-coated inlet buckets | Same shape, different finish | D-18, proposed by Claude and not yet accepted by the owner |
| Later starter gears, 9/55, 22 and 52 teeth, in place of 10/55, 21 and 53 | Three gears drawn with the later tooth counts | D-18, proposed by Claude and not yet accepted by the owner |
| No added flywheel weight on the first build | Same flywheel as the original | D-30, accepted by the owner on 2026-12-25 |
| Roller bearing NUP 205 ECP at the clutch end of the input shaft | Replaces the ball bearing of the same size | D-30, accepted by the owner on 2026-12-25 |
| Oil cooler | A stand-in. It is drawn beside the engine, because the front tyre would reach it ahead of the engine. Its size, shape and place are assumed; the thermostat and hoses are not drawn | D-30, accepted by the owner on 2026-12-25 |

To take out a proposal, or to draw the 250 g flywheel weight of D-15, change its row in `modified.csv`; the row says what to write. A test fails if any other part differs between the engines. The Changes tab also lists the changes that alter no drawn shape, such as the rev limit, the rear sprocket and the oil quantity.

The original already has a cylindrical roller bearing on the output shaft beside the sprocket (documented: photographs in the service manual, pp. 3-77 to 3-80), although the parts catalogue calls it a ball bearing. Both engines draw it. That bearing is therefore not a change in the modified engine, and the roller bearing of D-30 at the clutch end of the input shaft is the only bearing that differs.

## Results

Measured in both engines as generated from this source:

| Check | Unmodified | Modified |
|---|---|---|
| Overlaps at rest and in the turned positions checked | None | None |
| Parts that touch nothing | None | The oil cooler, which would hang on the frame |
| Compression ratio, both cylinders | 12.96:1 to 12.97:1 (13:1 documented) | 11.97:1 (12:1 chosen) |
| Least gap, inlet and exhaust valves to piston | 1.48 mm | 1.48 mm |
| Mass as drawn | 33.8 kg | 34.8 kg, of which the oil cooler stand-in is about 1 kg |

- The turned positions are every 60° of two crank turns for the unmodified engine and every 120° for the modified one, which differs in no part that the crank moves except the pistons and starter gears.
- The volume above the piston is counted on a 0.75 mm grid. The size of the combustion chamber was set so that the unmodified engine comes to 13:1, so this result does not confirm the chamber's shape.
- The valve gaps are measured every 10° near the top of the exhaust stroke. The piston's valve pockets are drawn to leave 1.5 mm with the assumed valve lift, so the gaps do not show what a real engine has.
- The port faces, the output shaft, the gear lever shaft and the frame mounts agree with section 6 of the [reference data](../../docs/reference/engine-reference-data.md), once the two corrections of D-31 are taken off (`test_original.py`). The mounts belong to the case halves, so that test runs only where they are present.

## Known limits

1. The decompressor, chain tensioner, gear selector forks, cover screws, wiring, and the oil and coolant passages in the heads and barrels are not drawn.
2. The valve lift and the lobe shapes are assumed. Only the timing is documented.
3. The manual gives a water pump ratio of 44/22, which does not match the 40-tooth gear that drives the pump here. This is not resolved.
4. The starter motor's 9 teeth are assumed. The modules of the starter and oil pump gears, and the 18-tooth gear that drives the oil pump, are inferred from tooth counts and photographed shaft positions.
5. The piston has no metal left at the outer edge of its crown where a valve pocket breaks out, and the rod is only 0.7 mm thick outside its screws (both measured in the model). The shapes there are assumed, so this says nothing about the real parts.
6. The clutch friction and steel plates have no tabs, and gears are fixed to their shafts without dogs, so the model does not show gear changes.
7. The contact check shows that parts touch in one position. It does not show that they are fastened.
8. These catalogued parts are not drawn: the fifteenth case screw, one M6x25 screw per head, the head bolt washers, the crank thrust washers, valve stem seals, lower spring cups, exhaust valve shims, piston pin clips, the flywheel washer and shaft keys, the oil pressure and non-return valves, the selector index lever, and the water pump flange and seals.
9. These sizes differ from the parts catalogue or the scan: the gear lever shaft is 13.9 mm where its seal is 15 mm inside; the oil pump idler pin is 10.4 mm where its needle cage is 11 mm inside; one needle bearing is drawn under the starter ring gear where the catalogue lists two; the primary gearbox shaft has a 21 mm core where its circlips are for 25 mm; the oil pump housing is 12 mm long, although its rotors are 19 and 8 mm wide; and the starter motor is 42 mm in diameter, although the scan gives about 48.7 mm, because the larger body runs into the case halves as they are drawn.
10. The position of the output shaft bearing beside the sprocket is inferred. It is drawn 68.6 mm from the centre plane, against the oil seal, because the service manual's photograph of the outside of the case (p. 3-80) shows the rollers directly behind the seal's seat. The figure is calculated from the scanned case face (81.1 mm, measured), the 5 mm seal and half the bearing. The RXV's 14 mm spacer gives 69.4 mm instead (calculated), so a gap of 0.8 mm is left there. The photographs of the inside (pp. 3-77 and 3-78) show the bearing only a few millimetres below the ring round it. The ring that fills the space from the gearbox floor to the bearing is drawn, with one plate and screw that hold it. The circlip is not drawn, because its place cannot be read. A measurement on a bare case half would settle the position.
11. The gearbox floor in the generator half stands 57 mm from the joint round the output shaft bearing and 50 mm round the input shaft bearing. Both are scaled from three photographs in the service manual (pp. 3-77 and 3-78), solved together. The ranges are 53 to 60 mm and 47 to 54 mm, and nobody has measured either on a case. Round the shift drum the floor stays at 45 mm (assumed), because the scan has the outside of the case at 51 to 53 mm there (measured). The input shaft bearing is drawn flush with the floor round it, so its middle stands at 56 mm. The same photographs put the drum bearing's face at 45 to 53 mm, where 42 mm is drawn. It has not been moved, because the scanned outside leaves no room for it more than about 3 mm deeper.
12. The 72.5 mm fork shaft stands at the front and carries the fork for fourth and fifth gear. The 93 mm shaft stands at the rear and carries the two identical forks (documented, parts catalogue p. 102 and service manual pp. 4-3 and 4-8). The front shaft is held at the clutch end by a tall boss, which the photographs on p. 3-80 show. The boss is drawn 19 mm from the joint (scaled, range 17 to 22 mm). The places of the two shafts are scaled from photographs on pp. 3-77, 3-78, 3-80 and 4-5, within about 3 mm. The rear shaft is also limited by first gear, whose teeth it clears by 0.8 mm as drawn (calculated). The depths of the holes that hold the shafts are assumed.
13. The cam chain needs about 79 links at the assumed 6.35 mm pitch (calculated). The number on an RXV 450 is not known.

## Build and check

`ENGINE_CAD` names the 3D Builds command; [`model/README.md`](../README.md) says how to make it. `CASE` holds `original_left.part.txt` and `original_right.part.txt`.

```
python3 model/original/generate.py unmodified OUT --case CASE     # or: modified
$ENGINE_CAD OUT                                                   # build; reports overlaps
python3 model/original/contacts.py record unmodified OUT          # after any change to the source here
python3 model/original/measure.py unmodified OUT                  # about 4 minutes
ORIGINAL_CASE=CASE python3 -m unittest discover -s model/original
```

`tools/checks.sh` runs the tests and `contacts.py check` on every pull request. The check fails if a source file here has changed since the contacts were recorded, and `record` refuses a folder that the present source did not write.
