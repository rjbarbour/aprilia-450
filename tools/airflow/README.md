# Airflow, torque and power

This folder estimates how much air, torque and power the original RXV 450, the modified original and the custom engine make at full throttle, for issue #172. It also estimates the margin against knock, for issue #197. It supplies the torque curves for the simulated dyno pull in the 3D model.

Every result is calculated, mostly from assumed inputs. No engine, head or exhaust has been measured. The inlet and exhaust pipe dimensions of the motorcycle are not held, so the shape of each curve is less certain than its general level.

## Run

```
pip install numpy numba cantera matplotlib
python3 tools/airflow/airflow.py --check      # numerical checks and the comparison with a measured engine, under a minute
python3 tools/airflow/airflow.py --samples    # every engine with every set of inputs, about 10 minutes on four cores
python3 tools/airflow/airflow.py              # rewrites results.md, curves.csv and torque-power.png
```

The port flow needs OpenFOAM (Ubuntu package `openfoam`, version 1912) and `scikit-image`, and takes about one and a half hours on four cores:

```
python3 tools/airflow/cfd/port_flow.py FOLDER_OUTSIDE_THE_REPOSITORY
```

Run it again whenever a port, a valve or the chamber changes in the model source. It records the figures it was solved on in `cfd/solved-from.json`, and `test_stored.py` fails when the model source no longer matches them. Then run `airflow.py --samples`, `knock.py --engines`, `airflow.py`, `knock.py` and `model/generators/tryit.py`, in that order.

The script finds the Ubuntu package by itself. For another installation, set `WM_PROJECT_DIR` to the folder that holds its `etc/controlDict`.

## Files

| File | What it is |
|---|---|
| `inputs.json` | Sampled ranges, fixed inputs, engines and tunings, each with its evidence status |
| `ktm510.json` | The published engine that the model is compared with, and its sources |
| `wave.py` | The pipe and cylinder solver |
| `airflow.py` | The three engines, the sampling and the report |
| `checks.py` | The numerical checks and the comparison with the published engine |
| `cfd/` | Shapes, cases and results of the port flow, and the figures of the model it was solved on |
| `test_stored.py` | Checks that the stored results match the model source and a recalculated sample of rows. `tools/checks.sh` runs it |
| `knock.py`, `knock.json` | The knock calculation, its inputs and the published test-engine cases |
| `knock.csv`, `knock.md` | Written by `knock.py` |
| `samples.csv`, `inlet-length.csv` | Written by `airflow.py --samples` |
| `results.md`, `curves.csv`, `torque-power.png` | Written by `airflow.py` |

`curves.csv` has the columns that `model/generators/tryit.py --curves` reads.

## Method

1. **Port flow.** OpenFOAM solves steady, incompressible, turbulent flow through the custom head's ports at several valve lifts, with 28 inches of water across them, as on a flow bench. The gas space is rebuilt from the figures in the model source. `cfd/shapes.py` lists what differs from the model.
2. **Pipes and cylinders.** `wave.py` solves one-dimensional unsteady gas flow in the inlet and exhaust pipes, with friction and wall heat. The pipes join an airbox, both cylinders, the point where the exhausts meet and the silencer. The rear cylinder fires 283° after the front (documented, [reference data](../../docs/reference/engine-reference-data.md) section 4). The cylinder model is the one in [`tools/cylinder`](../cylinder/README.md).
3. **Inputs that are not known.** The inputs under `sampled` in `inputs.json` are drawn from ranges, 96 times. Each set of inputs is applied to every engine, so all of them are estimated on the same basis.
4. **Weighting.** A set of inputs counts for more when it brings the original close to MOTORRAD's published 42 N m at 8,500 rpm and 51.3 hp at 10,000 rpm (documented as a claim, reference data section 2). The same weights are then used for the other engines. The original is therefore matched to a claim and is not a prediction.
5. **Range.** The range given runs from 10 to 90% of the weighted sets. It is widened by the model's error against the measured KTM 510.

## The original's ports

The original's port shape is not held. Its valve flow is taken as that of the custom head with the valve pockets opened out, multiplied by 0.85 to 1.15 (assumed). At full lift the opened-out port has a flow area equal to 0.52 of the area of its valve heads (calculated). Published flow bench figures for stock four-valve heads work out at about 0.5 to 0.65 (calculated): Honda D16 heads ([The Bad Guys](https://www.the-bad-guys.com)) and a Mitsubishi 4G63 head (DSMtuners forum; its 34 mm valve size is recalled).

## Why these port cases were run

Each group of cases answers a question that could change a part of the custom engine.

| Question | Cases | Answer (calculated) |
|---|---|---|
| Does the drawn chamber let the valves flow? | Each port at each lift, with the valve pockets as drawn and opened out at 45° | Partly. At full lift the inlet flows 62 l/s as drawn and 76 l/s with the pockets opened out. The straight pocket sits close round the valve head and holds the air back |
| Does the 4 mm joint between the throttle body and the head matter to the flow? | The spacer as drawn, an open gap, and no gap | Hardly. The three flow 60.0, 59.5 and 59.0 l/s, which is within 2% of each other. The joint has to seal and to hold the throttle body, but its bore does not limit the air |
| How much does the butterfly cost at full throttle? | The spacer with and without the butterfly | About 4%: 60.0 l/s with it and 62.8 without |
| Is the mesh fine enough? | Full inlet lift with smaller cells | 62.2 l/s became 63.0, a change of 1.4% |

## What the results change

1. **The torque limit of 42 N m in the [design basis](../../docs/design-basis.md) fits the calculated peak but not the whole range.** The middle estimates peak at 43 to 44 N m between 6,000 and 7,000 rpm, and the 10 to 90% range reaches 48 to 50. At 2,000 rpm, where the design basis finds the highest bearing load, the middle estimate is only 34 to 35 N m, and the range reaches 38.
2. **The power figures that assume 42 N m up to the limiter are too high for the sport tunings.** The middle estimates are 52 hp (range 46 to 58) for the modified engine at 10,000 rpm and 47 hp (41 to 52) for the custom engine at 9,000, because torque falls at high speed. A constant 42 N m would give 59 and 53 hp at those speeds. In the adventure tuning, at 8,000 rpm, they are 47 hp (40 to 47) and 45 hp (40 to 47).
3. **Opening out the custom head's valve pockets is a trade, not a clear gain.** It adds about 3.6 N m at 9,000 rpm (range 1.6 to 4.8) and takes away 1 to 2 N m below 5,000 rpm, because it lowers the compression ratio from 11.3 to about 10.2. A higher piston crown could restore the ratio, which has not been studied.
4. **Inlet length can suit a tuning.** With 300 mm outside the head instead of 200, the custom engine gains about 3 to 4 N m at 5,000 to 6,000 rpm and loses about 1.5 at 8,000. That would suit the adventure tuning if the motorcycle has room, which has not been checked.

## How far to trust it

- **Against a measured engine.** The model was compared with a KTM 510 single, using published dimensions and no adjustment (`results.md`). Its mean torque is within 3%, and its error at a single speed is about 8% (root mean square) and up to 13%. It puts the highest torque at too low a speed. The comparison takes the KTM's valve flow from the opened-out custom port, because the KTM's own flow is not published.
- **Against other models.** Oxford Brookes measured a 75° V-twin at 33.3 and 35.1 N m at 3,000 and 3,500 rpm, where the commercial program GT-Power had given 40.1 and 41.3 (documented, [Stevens, 2020](https://radar.brookes.ac.uk/radar/file/1a3e7ddb-32c2-4c9f-b7ca-db4368a3edd5/1/Stevens2020V-TwinEngine.pdf)). A model of this kind can therefore read 15 to 18% high before it is matched to the engine.
- **Peaks and dips.** Do not rely on the speed of any one peak. It depends on pipe lengths that are assumed.
- **Differences between engines** are more reliable than the levels, because the engines share most errors.

A dyno curve of the original engine would improve this most. The next best are the lengths and bores of its inlet and exhaust pipes, and a flow bench test of its head.

## What it leaves out

Part throttle curves, cycle-to-cycle variation, the front cylinder's different exhaust path inside the join, heat picked up by the airbox, and any change of ignition with speed. The ends of the valve guides, which were drawn after these cases were run, are not in the port shapes either. The exhaust ports are solved with the same pressure drop as the inlet, although the real drop is far larger at first. The flow is treated as incompressible, which is less accurate at the narrowest point of the valve opening.

## Knock margin

`knock.py` estimates the octane number that each engine needs at full throttle and at a steady 70 mph (issue #197). It writes [`knock.md`](knock.md). **The result is not adjusted to any measurement of these engines, and no constant was changed to fit one.**

```
python3 tools/airflow/knock.py --engines   # every engine case, about 6 minutes on four cores
python3 tools/airflow/knock.py             # rewrites knock.md from knock.csv, in seconds
```

**Method.** The gas that has not burned yet is heated by the rising pressure. The time it takes to ignite by itself comes from Douaud and Eyzat's formula (SAE paper 780080; constants documented in the [Fluent theory guide](https://www.afs.enea.it/project/neptunius/docs/fluent/html/th/node203.htm), equation 12.2-2; the paper itself was not read). The share of that time used up is added over the cycle until 90% of the fuel has burned (assumed). The octane number at which the sum reaches one is the fuel that the cycle needs. Pressures and temperatures come from the pipe model, with the six sets of inputs that match the original's published figures best.

**What it says about the tunings.** The sport and adventure tunings have the same pistons and cams, so they need the same fuel up to the adventure tuning's 8,000 rpm limiter. The adventure tuning's 42 N m limit is above or close to the calculated torque, so it does not lower the need by a useful amount.

| Engine, 45 °C air, 95 RON | Where the margin is missing | Proposed change |
|---|---|---|
| Modified, 12:1 | 2,000 to 5,000 rpm. It needs 114, 104, 100 and 96 octane at 2,000, 3,000, 4,000 and 5,000 rpm with the earliest burn tried | Later ignition, so that half the fuel has burned at about 21°, 14°, 11° and 9° after top dead centre at those speeds instead of 8° |
| Custom as drawn, 11.3:1 | 2,000 to 4,000 rpm. It needs 110, 100 and 96 | The same, with half the fuel burned at about 18°, 12° and 9° |

These are proposals for issue #197. They cost up to about 2% of the torque at 2,000 rpm and 1% or less above it (calculated), so neither a lower compression ratio nor a torque limit is proposed. With 98 RON the burn can be about 2° earlier. At a steady 70 mph both engines have a margin of 24 octane numbers or more.

**Uncertainty.**

1. The six sets of inputs spread the result by about 2 to 6 octane numbers either way.
2. Against nine published test-engine results, the method asks for between 0.3 too little and 11.9 too much. For the eight cases on gasoline the largest excess is 4.7. It therefore tends to overstate knock.
3. Those tests ran at 600 and 900 rpm, on a slow engine with a different chamber. The method is unchecked at the speeds used here.
4. Hot spots, deposits, uneven mixture, differences between cycles and heat lost by the last of the unburned gas are left out. The strongest cycles knock first, so an average cycle with no margin to spare can still knock now and then.
5. The original at 13:1 needs 120 octane at 2,000 rpm in the same sum, unless it also burns later. That is consistent with an ignition map that is later at low speed, but its map is not held.

The modified engine's margin is smallest where the calculation is least certain, so ignition should be set on a dyno with knock detection, starting later than the angles above.
