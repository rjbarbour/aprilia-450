# Reference ride

`duty.py` turns an assumed ride (dual carriageway, overtaking, lanes, idle) into engine speed, power, throttle, heat and gearbox bearing life for the original, the modified original and the custom engine. The [design basis](../../docs/design-basis.md) quotes it (issue #8).

Every result is calculated, most of it from assumed inputs and an uncalibrated cylinder model. Nothing has been built or tested.

## Run

```
pip install numpy numba cantera
python3 tools/duty/duty.py
```

It takes about 15 seconds. It stops if an input has no evidence status or a check fails.

## Files

| File | What it is |
|---|---|
| `inputs.json` | The ride, road load, heat split, coolant and gearbox figures, each with its evidence status. The positions along the gearbox shafts and the custom engine's rev ceiling are read from `model/source/`. Engines come from `tools/cylinder/inputs.json`; teeth, tyre, limiters and the modified engine's compression ratio from `tools/modified/inputs.json` |
| `results.md` | Written by the script |

## Method

- Each state is steady. Drag, rolling resistance and climb give the crank power, and the script finds the throttle opening that makes it.
- Below full throttle the mixture is chemically correct and the inlet has no pipe tuning. At full throttle the inlet pressure is raised until the original matches its claimed power.
- The heat split is that of issue #13.
- Bearing life is the ISO 281 basic rating life, added up over the states by share of damage. Gear and chain forces are combined as vectors, from shaft positions on issue #17.

## What it leaves out

Gear changes, engine braking, wind, landings (except through one shock factor), oil churning, bearing preload and dirt, and warm-up. The burn takes the same number of crank degrees at every load, which flatters light-load efficiency.

## What would improve it

A log of rpm and road speed from real rides, a coast-down test, and coolant and oil temperatures from the original engine.
