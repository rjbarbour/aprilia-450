# Modified original engine: sums

`modified.py` works out the figures behind the draft specification of the modified original engine: rev limit, piston, valve springs, final drive, flywheel and oil (issues #73 to #77, decision D-15 in [`docs/decisions.md`](../../docs/decisions.md)).

Every result is calculated from inputs that are mostly assumed. The original's piston, rod, crank, rotor, springs and crank taper have not been measured. Nothing has been built or tested.

## Run

```
pip install numpy
python3 tools/modified/modified.py
```

`--pressures` first runs `tools/cylinder` again, and then needs what that tool needs.

The committed `pressures.npz` and `performance.csv` were made with `model/source/camshaft.part.txt` as it was before pull request #68. The cylinder model takes its lift curve from that file, and on 2026-12-23 it could not read the file's newer outline. At 13:1 the results match those in `tools/cylinder/results.md`. Run `--pressures` again once the cylinder model reads the newer lobe.

## Files

| File | What it is |
|---|---|
| `inputs.json` | Choices, documented figures and assumptions, each with its evidence status |
| `results.md` | Written by the script |
| `pressures.npz`, `performance.csv` | Written by `--pressures` |

## What it leaves out

Knock, valve bounce and spring surge, oil film thickness, oil temperature, blow-by, torsional vibration, and clutch and chain loads. The clutch basket turns with the crank and is left out of the inertia, as in `tools/cranktrain`. The oil interval sums scale Aprilia's own figures by volume. They are not a wear or oil-ageing model.

## What would improve it

The measurements listed on issues #73 to #77. The first five are the crank taper, a piston and pin with their crown height, the valve springs' force at fitted and full-lift lengths, the rotor, and the space round the oil tank.
