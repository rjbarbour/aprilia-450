# Load cases

`loadcases.py` works out the load cases that the [design basis](../../docs/design-basis.md) uses (issue #146):

- a full-throttle curve for each engine, with the torque held at or below 42 N m, the highest consistent figure published for the RXV 450
- the rod bearing loads on that curve, the custom engine's main bearing loads, and the shell rating that follows
- the same loads on the upper end of the torque range that `tools/airflow` calculates (issue #226), beside the 42 N m case, with the gearbox bearing lives and clutch torque for both
- the gas force on the custom engine's cylinder head
- the custom engine's speed swing within a cycle at idle and on the lanes
- the unbalanced force from heavier pistons in the modified engine

Every result is calculated, most of it from assumed inputs and an uncalibrated cylinder model. Nothing has been built or tested.

## Run

```
pip install numpy numba cantera
python3 tools/loadcases/loadcases.py
```

It takes about 30 seconds. It stops if an input has no evidence status.

## Files

| File | What it is |
|---|---|
| `inputs.json` | The torque cap, the modified engine's shell width, the shell margin and the speeds. It also names the engines of `tools/airflow` whose torque range is used. Everything else is read from `tools/airflow`, `tools/cylinder`, `tools/cranktrain`, `tools/modified`, `tools/duty` and `model/source` |
| `results.md` | Written by the script |

## Method

`tools/cylinder` stands in for pipe tuning with one raised inlet pressure at all speeds. Here that pressure is lowered at each speed until the torque is no more than the cap. The bearing loads come from `tools/cranktrain` on the pressures that remain. For the second case the same pressure is set, above the raised one where necessary, so that the torque reaches the upper estimate.

## What it leaves out

Knock, pipe waves in the pressures (they enter only through the torque of the second case), a lean or rich mixture at low speed, and any speed below 2,000 rpm at full throttle. Oil films and stresses are not worked out here.
