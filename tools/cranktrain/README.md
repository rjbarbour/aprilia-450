# Bearing loads and balance

`bearing_loads.py` works out the load on each rod bearing and each main bearing at every crank degree of the 720° cycle, the shaking force the engine puts on its mounts, and the counterweight that would make that force smallest. It was written for issue #12. It covers the custom engine as drawn and the original 45.2 where its dimensions are documented.

Every result is calculated. The pressures come from the uncalibrated cylinder model in `tools/cylinder`.

## Run

```
pip install numpy matplotlib
python3 tools/cranktrain/bearing_loads.py
```

It takes a few seconds. `--check` runs the numerical checks only. The script stops if an input is missing or has no evidence status, and writes nothing if a check fails.

## Files

| File | What it is |
|---|---|
| `inputs.json` | Masses measured in the model, positions, and assumptions, each with its evidence status. Dimensions, cylinder angles, bearing positions and the oil feed angle are read from `model/source/` |
| `results.md` | Written by the script: checks, balance, bearing loads, oil feed position, flywheel |
| `cases.csv` | Written by the script: every case, one line each |
| `load-histories.npz` | Written only with `--histories`, about 6 MB and not committed: load in newtons every crank degree. Names are engine, build, rpm and case, separated by bars. Six rows: front rod, rear rod, left main, right main, front and rear piston thrust. Complex numbers: real part rearward, imaginary part up |
| `bearing-loads.png` | Written by the script |

| `twist.py`, `twist.md` | The twisting vibration of the custom crank with its rotor, primary gears and clutch basket, and its results. Run `python3 tools/cranktrain/twist.py`; it takes about a second. Its inputs are under `twist` in `inputs.json`, and the nut and taper friction come from `tools/modified/inputs.json` |

## Method

- Pistons and rods are rigid bodies. The crank turns at a steady speed.
- Each rod's load is shared between the main bearings by its place along the shaft, as if the shaft were a stiff beam on two supports.
- The masses in `inputs.json` were measured from the model at design version 1798065286-629b, with titanium rods and wider counterweights. They must be measured again if the crank, rod or piston changes.
- The burn is run at a middle, fast and slow rate, and fast with early timing as a high-pressure bound, as in `tools/cylinder`.
- Raising the pressure by 1.2 for the strongest single cycles follows `tools/cylinder`.

## The original engine

Bore, stroke, V angle, firing intervals and journal sizes are documented. Its rod length, piston and rod masses and counterweight are not held. The script uses the custom model's rod length, runs its loads with stand-in masses and with three quarters of them, and gives it the best possible counterweight. The stand-ins are the custom model's masses from when it had steel rods (`original_masses` in `inputs.json`), so a change to the custom rods does not move the original's figures. Its figures are a range to compare against, not a statement about the real engine.

## What it leaves out

Gear, chain and alternator forces, bending of the shaft, oil film behaviour, friction, weight, and changes of speed within the cycle.

## What would improve it

The weight of an original piston, pin and rod, and the original crank's unbalance measured on two level edges.
