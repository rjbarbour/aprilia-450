# Alternator

`alternator.py` works out the custom engine's alternator (issue #286, decision D-74): what it can give at each crank speed, the heat in its winding and core, the loads on the magnets and their glue, and how far the magnets disturb the crank position sensor. `tools/budgets` compares the output with the electrical loads.

Every result is calculated. Nothing has been built or tested.

## Run

```
python3 tools/alternator/alternator.py
```

It takes about 90 seconds on four processor cores (measured).

## Files

| File | What it is |
|---|---|
| `field.py` | The magnetic field in one plane across the crank, by finite elements, with steel that saturates |
| `circuit.py` | The winding, six diodes and the battery, followed against time until they repeat |
| `alternator.py` | The cases and the report |
| `inputs.json` | Inputs with their evidence status. Sizes that the model holds are read from it |
| `test_alternator.py` | Checks against cases that can be worked out by hand |
| `results.md`, `output.json` | Written by `alternator.py`. `tools/budgets` reads `output.json` |

## Method

1. The field is solved with the rotor at 24 places over two poles. The second pole repeats the first the other way round, so 12 places are solved. That gives the flux through each phase as the rotor turns.
2. The field is solved again at the same places with current in the coils, which gives the inductance. The part of each coil that lies outside the core is added from an assumed factor.
3. The circuit model turns these into charge at 14 V for each crank speed. The low, middle and high cases differ in the magnets' strength and temperature, the rotor's steel, the copper's temperature, the end turns and the voltage lost in the regulator.
4. For the sensor, a steel pin with a small magnet behind it stands opposite the rotor's teeth. The script compares how fast the flux in the pin changes with and without the rotor's magnets.

## What it leaves out

- The field at the two ends of the core, and the 5 mm by which each magnet reaches past it.
- The rotor steel's own loss, and the loss that current ripple causes in the magnets.
- The change of the inductance with current: one figure is used, taken at 25 A.
- The heat that the core passes to the alternator cover.
- The missing tooth as drawn. The model repeats every 60 degrees, so it has either all the teeth or none.

## What would improve it

A measured charge at idle, and the winding's temperature, on a running engine. A published magnetisation curve for hardened 34CrNiMo6.
