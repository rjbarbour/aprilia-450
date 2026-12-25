# Modified original engine: sums

`modified.py` works out the figures behind the draft specification of the modified original engine: rev limit, piston, valve springs, final drive, flywheel and oil (issues #73 to #77, decision D-15 in [`docs/decisions.md`](../../docs/decisions.md)).

`loads.py` sets four loads on that engine against their limits: the torque through the crank taper with a flywheel weight, the loads on the gearbox bearings beside the sprocket and at the clutch with 15/44 sprockets, and the oil temperature with no cooler (issue #178). Its proposals are in decision D-30.

`oilplan.py` works out the filter, the added mass and the readings that support a longer oil interval (issue #76). `valve_clearance.py` tries the method for measuring valve-to-piston clearance on the model of the original engine (issue #73). The documents that use them are [`docs/oil-plan.md`](../../docs/oil-plan.md) and [`docs/valve-clearance-method.md`](../../docs/valve-clearance-method.md).

`gearbox.py` compares ways to lengthen the life of that engine's gearbox bearings (issue #263).

Every result is calculated from inputs that are mostly assumed. The original's piston, rod, crank, rotor, springs and crank taper have not been measured. Nothing has been built or tested.

## Run

```
pip install numpy
python3 tools/modified/modified.py
python3 tools/modified/loads.py
python3 tools/modified/oilplan.py
python3 tools/modified/valve_clearance.py
python3 tools/modified/gearbox.py
```

`--pressures` first runs `tools/cylinder` again, and then needs what that tool needs. `loads.py` and `gearbox.py` always need it.

## Files

| File | What it is |
|---|---|
| `inputs.json` | Choices, documented figures and assumptions, each with its evidence status |
| `results.md` | Written by the script |
| `original.py` | Reads the original engine's flywheel, crank shaft, taper and gearbox positions from [`model/original`](../../model/original/README.md) |
| `loads-inputs.json`, `loads.md` | The limits and assumptions of `loads.py`, and its results |
| `service-inputs.json`, `oilplan.md`, `valve-clearance.md` | The inputs of `oilplan.py` and `valve_clearance.py`, and their results |
| `gearbox-inputs.json`, `gearbox.md` | The other bearings, sprockets, rides and limits that `gearbox.py` compares, and its results |
| `pressures.npz`, `performance.csv` | Written by `--pressures` |

## What it leaves out

Knock, valve bounce and spring surge, oil film thickness (in `tools/rodfilm`), blow-by and clutch loads. `modified.py` also leaves out oil temperature, chain load and the twisting vibration of the crank, which `loads.py` covers. The clutch basket turns with the crank and is left out of the inertia, as in `tools/cranktrain`. The oil interval sums scale Aprilia's own figures by volume. They are not a wear or oil-ageing model.

## What would improve it

The measurements listed on issues #73 to #77. The first five are the crank taper, a piston and pin with their crown height, the valve springs' force at fitted and full-lift lengths, the rotor, and the space round the oil tank.
