# Whole-engine budgets

`budgets.py` adds up the custom engine's mass, the heat it hands to its coolant and oil, the oil its bearings and jets need, its fuel, its electrical loads and its chain pull, and compares each with what is there to carry it. It was written for issue #60. The review that uses these figures, and the list of failure modes, are on that issue.

Every result is calculated from assumed inputs. The cylinder pressures behind the heat and fuel figures are uncalibrated.

## Run

```
pip install -r .github/requirements-ci.txt
python3 tools/budgets/budgets.py
```

It takes a few seconds. It stops and writes nothing if an input has no evidence status, if a check of the cylinder model fails, or if the body masses no longer add up to the total in `model/README.md`.

## Files

| File | What it is |
|---|---|
| `inputs.json` | What is not held elsewhere: allowances for parts that are not drawn, the split of heat between coolant and oil, oil pressures and jet sizes, electrical loads. Each has its evidence status |
| `masses.csv` | The mass of every body, from a local build of `model/source/`. List them again when the model changes |
| `results.md` | Written by the script |

Gearing and cruise power are read from `tools/modified/inputs.json`. The engines, the gas model and the friction come from `tools/cylinder/`. The sizes of the bearings, their clearances, the groove, the stroke and the oil drillings' bores are read from `model/source/`. The lengths of the drillings are typed in `inputs.json`.

## What it leaves out

- How the oil pressure falls along the passages. The bearings are given an assumed pressure. The flow through each bearing is the slot flow out of its sides at a fixed offset of the shaft, plus an amount dragged out by the turning shaft, so it is an average and not a film calculation. The film is on issue #13.
- The needle and ball bearings, the timing gears, the chains and the clutch, which are taken to live on splash and on oil that has already been used.
- What the original radiators can carry. No figure for them has been found.
- Heat that leaves the engine's outside surfaces direct to the air is counted for the oil only, so the coolant figures should be a little high.
- The generator's output at each speed. Only its rated 350 W is documented.
