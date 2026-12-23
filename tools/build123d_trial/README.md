# build123d trial on the left case half (issue #22)

Trial only, run on 2026-12-23. The model's source is still `model/source/`, and decision D-07 stands. Nothing was saved to the live 3D Builds design. Nothing here has been built.

## Recommendation

Stay on the 3D Builds design language (D-07). build123d can draw this part, but moving the case to it through STEP would cost editable dimensions and part of Build it, and it showed no gain that the model needs today. D-07's reasons to reverse it were a shape the design language cannot express, or a wish to own the source in a separate toolchain. This trial found no such shape in the left case half. The second reason is the owner's to judge.

## What was done

1. Built the model snapshot in `model/source/` with the 3D Builds command line tool, on a private copy. It gave 171 bodies and 36.355 kg, as `model/README.md` records (measured).
2. Ported `case_left.part.txt` by hand to [`case_left.py`](case_left.py), and exported STEP.
3. Compared that with the STEP that 3D Builds exports for the same part, using [`compare.py`](compare.py).
4. Replaced the part in the copy with an imported STEP plus the joint frames copied from the source, then ran the build, a quick overlap check, Try it, Build it and one stress test. The same was done with the 3D Builds STEP where that helped to tell the two causes apart.

## Evidence

The figures below are measured on the files with the tool named, except the stress factors, which are calculated by the 3D Builds solver, and the inertia and power figures, which Try it calculates from the model's assumed values. The retained output is in [`results/`](results/):

| File | What it holds |
|---|---|
| `port.txt` | the port's own report: fillets, volume, faces |
| `compare.txt` | the two STEP files compared |
| `native-part.txt`, `3dbuilds-step.txt`, `build123d-step.txt` | build, stress test, overlap check and Try it, with each kind of left half in the design |
| `case.test.txt` | the stress test's set-up. Copy it into a copy of the design's files and run the command line tool with `--test case` |

## Shape

Measured with OpenCASCADE in build123d 0.15.0.

| | 3D Builds | build123d |
|---|---|---|
| Volume | 1,636,228 mm³ | 1,635,374 mm³ (0.05% less) |
| Faces | 664 | 668 |
| Kernel's validity check | passes | passes |
| Self-intersection check on the STEP file | passes | fails |
| STEP file size | 0.9 MB | 2.9 MB |
| Time to build this part | not timed alone | about 18 s |

The only difference in volume over 20 mm³ is one rounding, the 4 mm fillet `gap_corner`. build123d's kernel call failed at 4, 3.9, 3 and 2 mm and worked at 1.9 mm, so the port uses 1.9 mm. 3D Builds builds it at 4 mm and notes that it cuts through the far edge of a face.

The self-intersection is where the end of one 6 mm oil drilling (`dirty_gallery`) only touches the side of another (`filter_inlet`). The shape passes the check in memory and fails after the STEP round trip. Lengthening the drilling by 0.02 mm and changing the order of the two cuts did not clear it. 3D Builds' own STEP of the same geometry passes.

## In the design, with the STEP part in place

The native part, for comparison, builds with 171 bodies and 36.355 kg.

| Check | 3D Builds STEP | build123d STEP |
|---|---|---|
| Joints | 171 bodies; no overlap in the quick motion check | the same |
| Mass | 36.355 kg | 36.353 kg |
| Try it | same power and inertia figures as the native part | the same |
| Build it | the step "Drill the oilways and tap the threads" loses its animation | the same |
| Stress test, factor | 0.856 | 0.856, marked ROUGH: "the solver doubts the shape" |
| Part notes | none about the shape | "faces cross or overlap", "may have been read wrongly" |

The native part also gives 0.856. **That figure says nothing about the case.** The test is a comparison load made up for this trial (20 kN on the left main bearing, the three frame mounts held rigidly); the model has no stress test of its own for the case. It only shows that a test gives the same answer on both kinds of part.

The exact collision check over all motion was not run.

## What a switch would cost

1. **Editable dimensions.** An imported part has a fixed shape. `deck` and the six mount coordinates can still be declared as parameters, and the joint frames still follow them, but the metal does not. Changing one would move the joints away from the part.
2. **Named faces.** Stress tests and fillets refer to faces and features by name. An imported part's faces are all `body`.
3. **Threads.** Neither STEP gave Build it its tapped holes back.
4. **Joint frames.** 50 frame lines have to be kept in a wrapper part file beside the STEP, in step with the Python.
5. **Two tools.** The assembly, Try it, Build it and the tests stay in 3D Builds, so the source would be split.

## What build123d did well, and badly

- Lists and functions remove repetition. The source writes out its list of screw islands many times; the port writes it once. The port is 17 kB against 29 kB, though it also drops most of the source's `why` comments.
- It is ordinary Python: it can be tested, reviewed and run from a fresh clone, with no design open.
- 2D offset needed a workaround of about 40 lines. `offset()` raised an error where an offset split a face, and the first direct kernel call silently lost holes.
- A circle placed with `.moved()` and then offset by a direct kernel call came out in the wrong place. The port builds circles in place.
- Both of those faults gave a solid that the validity check passed. Only comparison with the 3D Builds STEP found them. A part written in build123d alone would need its own checks.

## Running it

```sh
pip install build123d==0.15.0
python tools/build123d_trial/case_left.py /tmp/case_left.step
python tools/build123d_trial/compare.py REFERENCE.step /tmp/case_left.step
```

`REFERENCE.step` comes from 3D Builds (`--step FILE --body case_left`, or Share, Export in the page). STEP files are not committed. `case_left.py` reads the dimensions it shares with the model from the source file; feature outlines are copied, so it goes out of date when the case changes.
