# Reproducing the numerical tests

Run from [the resource directory](../README.md) using [these instructions](../experiments.md#reproduction). The inputs deliberately avoid specific production engines. Use separate environments for gas-network and reactor dependencies.

| Example | Output supplied | Main check |
|---|---|---|
| [Engine Simulator and aeolus1d](tool-tests/) | [Compression](tool-tests/probe.csv), [stock twin example](tool-tests/twin0.csv), [asymmetric variant](tool-tests/twin2.csv) | Integration error, repeatability and event timing |
| [Cantera moving wall](compression.py) | [State and energy checks](compression.txt) | Independent entropy–volume endpoint and work balance |
| [Pressure to crankpin load](load_path.py) | [Angle refinement](load_path.csv) | Non-unique pressure at fixed torque, work balance and steady oil-film estimate |
| [Bar stress and reduced models](ai_benchmark.py) | [Timings and errors](ai_benchmark.json) | Compare banded FEA, exact elimination, interpolation and a fitted radial basis function |

The CSV and JSON files are captured results. Physics beyond the stated assumptions remains untested. The numerical checks use Python assertions, so run without optimisation flags. No scripts require access to a motorcycle, controller, CAD application or cloud account.
