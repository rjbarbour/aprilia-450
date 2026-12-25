# Crankcase breather

`breather.py` works out the custom engine's crankcase breather (issue #260): the pressure in the crank chamber from idle to the limiter, the valve petal's frequency and stress, the drops that the oil separator catches, and the pressure in the two side chests. `model/checks/oilpockets.py` measures the oil that lies in pockets of the side chests, and its figures are in the same report.

Every result is calculated, most of it from assumed inputs. Nothing has been built or tested.

## Run

```
python3 tools/breather/breather.py
ENGINE_CAD=... python3 model/checks/oilpockets.py       # only after a change to the model
```

The first takes about 15 seconds and the second about 80 (both measured). `breather.py` stops, and writes nothing, if an input has no evidence status or if a shorter time step changes the result.

## Files

| File | What it is |
|---|---|
| `gas.py` | The gas in five spaces and the flow between them, against time, with the petal as one moving mass |
| `petal.py` | The petal as a flat spring of varying width: natural frequencies, stiffness and bending stress |
| `breather.py` | The cases and the report |
| `inputs.json` | Inputs with their evidence status. Sizes that the model holds are read from it |
| `pockets.json` | Written by `model/checks/oilpockets.py` |
| `results.md` | Written by `breather.py` |

## Method

1. The crank chamber's volume follows both pistons. Blow-by flows in, the scavenge pump draws gas and oil out, and the valve lets gas out through its passage.
2. The scavenge pump sends its gas to the oil tank. The tank's vent hose brings it back to the first room, ahead of the separator.
3. The passage and the petal both hold the flow back, one after the other, and the gas in the passage has mass.
4. The first room leads through the separator's holes to the second room, and through a vent to the clutch chest. The second room leads to the air box, and through a vent to the alternator chest.
5. The petal's mass, stiffness and pressure area come from the bending shape that the gas gives it. It loses most of its speed when it lands.

## What it leaves out

- The gas that the petal itself pushes aside as it moves.
- The oil in the gas, the oil film that holds a petal to its seat, and heat passed to the walls.
- The pressure waves in the hoses, and the pressure in the air box and the tank, which are taken as the outside pressure.
- The oil surface's movement while riding. The tilts are steady.

## What would improve it

A measured blow-by, and a pressure trace from the crank chamber of a running engine. The length and route of the outlet hose have to be measured on the motorcycle. The strip's maker could say how fast a petal of 0.15 mm may land.
