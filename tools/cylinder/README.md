# Cylinder model

`cylinder.py` works out pressure, temperature, wall heat and air flow in one cylinder against crank angle over the full 720° cycle. It is the level 2 model of [decision D-09](../../docs/decisions.md), written for issue #57. It covers the custom engine as drawn and the original 45.2 with RXV and SXV cam timing.

Every result is calculated from assumed inputs. No cylinder pressure has been measured on either engine.

## Run

```
pip install numpy numba cantera matplotlib
python3 tools/cylinder/cylinder.py
```

It takes about 20 seconds. `--check` runs the numerical checks only. The script stops if an input is missing or has no evidence status, and writes nothing if a numerical check fails.

## Files

| File | What it is |
|---|---|
| `inputs.json` | Assumed and documented inputs, each with its evidence status. Dimensions drawn in the model are read from `model/source/` |
| `results.md` | Written by the script: checks and full-throttle tables for each engine |
| `cases.csv` | Written by the script: every case, one line each, part throttle included |
| `pressure-histories.npz` | Written by the script: pressure (Pa) every crank degree for every case. Names are engine, rpm, throttle area, inlet ratio, burn length and burn centre, separated by bars |
| `cylinder-results.png` | Written by the script: power against speed, and pressure against crank angle |

## Method

- One zone of gas per cylinder, fed from a port behind a throttle. Iso-octane and air burn to their equilibrium products (Cantera's property data).
- A prescribed burn curve, for a fast, a middle and a slow burn, plus a fast burn timed too early.
- Wall heat from Woschni's correlation and friction from a Chen-Flynn formula, both with recalled constants.
- The custom engine's valve lift is the curve `model/generators/camlobes.py` wrote in `camlobes.json`, less the valve clearance. The script compares the outline in `camshaft.part.txt` with it and stops if they differ.
- The original's cam lift curves are not held. The model's lobe is stretched to the documented opening and closing angles, which are taken at 1 mm lift.

## The inlet pressure set

Without pipe tuning the original comes out at about 41 hp at 11,000 rpm, against a claimed 55 hp for the RXV and 60 hp for the SXV. A second set of runs raises the inlet pressure until each claim is met. This is one adjustment to one claimed figure, not a validation. It is applied at every speed and so should overstate loads away from peak power. Real pressures are expected to lie between the two sets.

## What it leaves out

Pipe waves, knock, differences between the front and rear cylinder, blow-by, heat to the exhaust ports, and cycle-to-cycle variation, for which only a multiplier is given. It should not be used to choose a compression ratio or ignition timing.

## What would improve it

A measured cylinder pressure trace, a dyno curve, a flow-bench test of the head, the original's cam lift, and the inlet and exhaust pipe dimensions, in that order.

## Lobe centres

`lobe_centres.py` compares the custom engine's lobe centres as drawn with where they stood before they were moved apart (@DEC@ in [`docs/decisions.md`](../../docs/decisions.md)), and writes [`lobe-centres.md`](lobe-centres.md).
