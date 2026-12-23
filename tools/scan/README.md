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
```

Outputs go to `sources/scan-output/`, because they are derived from the scans and must not be committed. `cloud.py` and `plot.py` use every output already there, so empty that folder after changing or removing a scan.

## Expected output

| Script | Prints | Writes |
|---|---|---|
| `an.py` | The lateral, fore-aft and up axes, then one line per circle: position from the middle of the CIR3 and CIR4 pair, diameter and normal | `basis.npy` |
| `cloud.py` | For the engine, the point count and extents before and after the change of axes. For the frame, `tris 375660 18783084 18783084` and extents of (-172.05, -330.71, -318.16) to (160.01, 493.01, 239.90) | `cloud.npy`, `frame.npy` |
| `plot.py` | Nothing | `engine_side.png`, `frame_views.png` |

The frame figures were measured on 2026-12-23 by running `cloud.py` on the GrabCAD "SXV 450 Frame scan". The engine scan paths have been run only on made-up input, not on the scan itself. On the real scan, `an.py` is expected to give the positions in section 6 of the [engine reference data](../../docs/reference/engine-reference-data.md) (assumed until run).
