# Sport and adventure tunings

`tunings.py` compares two draft tunings of either engine: the sport tuning that the other tools already use, and an adventure tuning for long trips with luggage and hours on the motorway (issue #166). The [design basis](../../docs/design-basis.md) quotes it.

The adventure tuning is a proposal that the owner has not confirmed. Every result is calculated, most of it from assumed inputs and an uncalibrated cylinder model. Nothing has been built or tested. The adventure tuning is worked out twice: with its working torque limit of 42 N m, and with 36 N m for comparison.

## Run

```
pip install numpy numba cantera
python3 tools/tunings/tunings.py
```

It takes about 45 seconds. It stops if an input has no evidence status or if the shares of a ride do not add up to one.

## Files

| File | What it is |
|---|---|
| `inputs.json` | The adventure tuning's limiter, torque limit, sprockets, ride, luggage and life, each with its evidence status. The sport tuning is read from the tools that hold it |
| `results.md` | Written by the script |

## Method

- The ride, the gearbox bearing lives and the first-gear pull are worked out by `tools/duty`, and the bearing loads by `tools/loadcases`, with the adventure tuning's figures in place of the sport ones.
- Full throttle is held to each tuning's torque limit at every speed. `tools/duty` uses the higher raised inlet instead, so its gearbox bearing lives for the sport ride are shorter than the ones here.
- The bearing walls' fatigue factors are read from the stress calculation of the present case halves (decision D-47, [`case_strength.txt`](../../model/checks/results-1798137135-009c/case_strength.txt)), on its 42 N m curve and up to each tuning's limiter. The tuning with the lower torque limit has not been solved, so its factors are given as higher than those at 42 N m.
- The heat left for an oil cooler uses the case and tank areas of `tools/budgets`.

## What it leaves out

Piston, ring, valve and cam wear, which have no life calculation here. Knock, fuel quality, altitude, headwinds and hills on the motorway. How the engine is held to the torque limit.
