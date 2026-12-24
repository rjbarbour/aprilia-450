# Scan scripts

These read the engine scan and the frame scan, which are third-party material and not in this repository ([`MANIFEST.md`](../../MANIFEST.md) says where to get them). `sources/` is ignored by git.

## Inputs

| File | What it is | Read by |
|---|---|---|
| `sources/engine-scan/Points2.igs` | The engine scan's feature circles | `an.py` (through `parse.py`) |
| `sources/engine-scan/Engine.igs` | The engine scan's point cloud | `cloud.py` |
| `sources/frame-scan/SXV Frame.stl` | The frame scan, binary STL | `cloud.py` |

## Run

From the repository root, with Python 3, numpy and matplotlib:

```sh
python3 tools/scan/an.py      # needs the engine scan
python3 tools/scan/cloud.py   # uses whichever scans are present
python3 tools/scan/plot.py    # plots whatever cloud.py wrote
python3 tools/scan/output_shaft.py   # needs the engine scan, after an.py and cloud.py
python3 tools/scan/port_faces.py     # needs the engine scan, after an.py and cloud.py
```

Outputs go to `sources/scan-output/`, because they are derived from the scans and must not be committed. `cloud.py` and `plot.py` use every output already there, so empty that folder after changing or removing a scan.

## Expected output

| Script | Prints | Writes |
|---|---|---|
| `an.py` | The lateral, fore-aft and up axes, then one line per circle: position from the middle of the CIR3 and CIR4 pair, diameter and normal | `basis.npy` |
| `cloud.py` | For the engine, the point count and extents before and after the change of axes: 183,325 points, spanning 295.2 × 446.9 × 387.0 mm after it. For the frame, `tris 375660 18783084 18783084` and extents of (-172.05, -330.71, -318.16) to (160.01, 493.01, 239.90) | `cloud.npy`, `frame.npy` |
| `plot.py` | Nothing | `engine_side.png`, `frame_views.png` |
| `output_shaft.py` | Collar diameter 31.9, collar outer face at 98.9, splines about 25.1, shaft end at 115.4 and case face round the seal at 81.1, in mm (measured, 2026-12-24) | Nothing |
| `port_faces.py` | Inlet lugs at (±27.9, ±16.25) from the port centre, radius 8.5; exhaust socket about 38 across and 6.4 deep; exhaust lugs at (17.7, −17.3) and (−17.7, 17.3), radius 8.5, 11.0 above the port face, in mm (measured, 2026-12-24) | Nothing |

The figures above were measured by running the scripts on the two GrabCAD scans: the frame scan ("SXV 450 Frame scan") on 2026-12-23 and the engine scan on 2026-12-24. On the engine scan, the positions and diameters `an.py` prints agree with the table in section 6 of the [engine reference data](../../docs/reference/engine-reference-data.md) to its rounding (measured).
