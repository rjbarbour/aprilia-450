# Pictures

Renders of the second-pass draft model at 3D Builds design version `1797969883-526f`, made on 2026-12-22 from the source in [`model/source/`](../../model/source/). They go out of date at the model's next change. Nothing shown has been built.

| File | View | Made with |
|---|---|---|
| `moving-parts-three-quarter.png` | Three-quarter view; cases, barrels, heads, covers, throttle bodies, studs, starter, stator, water pump, filter and unions hidden | `--view iso --hide <list>` |
| `moving-parts-right.png` | The same bodies from the right | `--view right --hide <list>` |
| `section-through-both-cylinders.png` | From the right, cut on the plane x = 0 | `--view right --section x=0` |
| `engine-outside.png` | Three-quarter view, nothing hidden | `--view iso` |
| `right-case-half.png` | The right case half alone, from above and from below | `--only case_right.part --view iso,under` |

Each was cropped to its content. The commands are options of the 3D Builds build tool, which is supplied by the design and is not in this repository.
