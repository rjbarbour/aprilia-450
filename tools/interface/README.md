# Interface check

This script reports where the engine model differs from the interface the frame and bike need: three frame mounts, the output shaft, the shifter shaft and the four port faces.

```sh
python3 tools/interface/check_interface.py
python3 -m unittest discover tools/interface
```

It needs Python 3.9 or later and nothing else. It does not need the 3D Builds tool or the scans.

Run it after any change to `model/source/` or `model/generators/`, and before a snapshot is committed. A deliberate change to an interface goes in [`docs/decisions.md`](../../docs/decisions.md) first, then in section 6 of the [reference data](../../docs/reference/engine-reference-data.md), then in the model.

## What it compares

The agreed figures are read from the table of features in section 6 of the reference data, and the model's from `model/source/`. Neither is typed into the script. It compares:

1. **Position**, measured from the swingarm pivot. For the ports it follows the model from the case deck through the barrel and gasket to the head.
2. **Hole sizes and the width across each mount.**
3. **Copies.** The mount and shaft positions, deck height and cylinder angles are repeated in several files. Each copy must equal the one in the left case half.

It accepts 0.5 mm on a position and 0.2 mm on a hole. Both limits are assumed: the reference data gives no accuracy for the scan. On the snapshot of 2026-12-23 the mounts and shafts differ by nothing, and the port faces by up to 0.5 mm (calculated by this script). The front inlet face is at the limit, because both cylinders use the same head at the same sideways offset and the scan's two inlets are not quite symmetrical.

## Frame clearances

The script cannot work out whether the engine touches the frame. That needs the 3D Builds tool and the frame scan, which is not in this repository. It can read a finding recorded on the frame-fit review (#60) and judge it:

```sh
gh api repos/rjbarbour/aprilia-450/issues/comments/7995344104 -q .body |
  python3 tools/interface/check_interface.py --frame -
```

A gap larger than the finding's own line-up error is `clear` or `OVERLAP`. Anything smaller is `UNSETTLED`. `clear` means only that the parts do not touch; no minimum clearance has been set. The script also says when the finding was measured on a version of the model other than the snapshot here. A new finding needs the same three things as that comment: the engine version, the line-up error and the `Where | Gap` table.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Everything compared agrees |
| 1 | The model differs from the agreed interface, copies disagree, or a file cannot be read |
| 2 | The interface agrees, but the frame finding has an overlap, an unsettled gap or another version of the model |

## Limits

- Agreement means the model matches a scan of an SXV 550. Whether the RXV 450 matches that scan is unconfirmed until the tape checks on issue #2 are done.
- It reads how each feature is drawn, not the finished solid. A later feature that fills a bore or cuts away a mount would not be noticed.
- It does not compare port angles, the chain line (a placeholder in `output_sprocket.part`), the 10 mm hole in the end of the output shaft (not drawn), or the front lower boss (not a mount, decision D-04). Loads, heat and flows across the interface are not covered.
- It reads only the forms of Partdown these features use now. If one is redrawn another way, the script stops and names the file rather than passing it.
