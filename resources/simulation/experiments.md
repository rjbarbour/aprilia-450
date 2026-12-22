# Five tests for comparing engine simulation tools

[Capability index](README.md) · [Source inspection](tools.md) · [AI study](ai.md)

These are reproducible numerical tests, all run on Linux CPUs. They exercise interfaces and assumptions. They do not establish agreement with an actual engine. Inputs are synthetic unless explicitly identified as a bundled software example.

## 1–2. Does a finer step fix compression pressure?

Start with 250 cm³ at 100 kPa absolute and 300 K. Compress the closed gas adiabatically to one tenth of its starting volume. There are two distinct reference answers.

| Calculation | Final absolute pressure | What the result tests |
|---|---:|---|
| Fixed heat capacity ratio 1.4, analytical | 2.51189 MPa | Exact result for this gas assumption |
| Engine Simulator gas class, 4° steps | 2.40546 MPa | −4.237% relative to its own reference |
| Same class, 0.125° steps | 2.50833 MPa | −0.142% relative to its own reference |
| Cantera 3.2.0, frozen 79% nitrogen and 21% oxygen by mole | 2.42414 MPa | Moving-wall reactor matches an independent constant-entropy state calculation using the same properties |

The coarse fixed-property result happens to be nearer the Cantera value. Refining its integration removes numerical error and **increases** the difference between models. The gas assumptions alone account for a 3.49% difference relative to the fixed-ratio limit. Do not calibrate a heat-transfer coefficient against that difference.

[Engine Simulator probe](examples/tool-tests/) compiles just the original gas class with a documented GCC compatibility edit. [Cantera script](examples/compression.py) uses the [moving-wall reactor API](https://cantera.org/stable/reference/reactors/interactions.html), with reactions disabled. Its [captured output](examples/compression.txt) records 177 adaptive internal steps at every output resolution. Increasing the number of pressure sampling intervals from 45 to 720 reduced the work versus internal-energy residual from 0.166% to 0.00065%. Changing the recording rate improved the work integral without changing the internal integration steps.

## 3. Can a gas-network solver supply reproducible cylinder traces?

[aeolus1d 0.7.0](https://pypi.org/project/aeolus1d/0.7.0/) exported identical pressure and volume samples on two runs of an unfired twin. A changed initial angle moved the second cylinder's volume trace. At 1,800 rpm the supplied 40 ms duration covers 432° rather than the 720° stated in its comment. The modified case covered a nominal cycle but its last saved timestamp was short of the boundary. See [full conditions and limitations](tools.md) and [script, CSVs and log](examples/tool-tests/).

Before accepting cycle work, integrate through several cycles, interpolate the boundary at matching unwrapped angle and check net mass, work and state repeatability. A pressure sensor cannot determine which TDC is compression from volume alone. Use valve events or a cam reference.

## 4. Can a torque curve supply a bearing model?

[Source](examples/load_path.py) · [Calculated sweep](examples/load_path.csv)

The test uses one synthetic four-stroke cylinder, 86 mm bore and stroke, 145 mm rod, 10:1 compression, 4,000 rpm and a 9 bar indicated mean effective pressure target. Equivalent reciprocating and rotating masses are assumed to be 450 and 180 g. A symmetric polytropic compression and expansion (exponent 1.3) has zero cycle work. Add a Gaussian differential pressure increment with a 24° standard deviation. Adjust its amplitude separately for each centre to hold work constant. This is a controlled mathematical counterexample. It does not simulate heat release.

| Increment centre after TDC | Mean indicated torque | Maximum gauge pressure | Peak big-end reaction | Smallest steady film estimate |
|---|---:|---:|---:|---:|
| 15° | 35.78 N·m | 74.76 bar | 37.92 kN | 2.62 µm |
| 35° | 35.78 N·m | 35.52 bar | 16.22 kN | 3.92 µm |

The same indicated torque permits a **2.34-fold range in peak force** between just these two assumed pulses. Refining the angular step from 4° to 0.0625° changed both peak loads by less than 0.02% in this smooth test. The choice of pressure history dominates the step size.

The script resolves gas force minus reciprocating inertia along the rod, adds rotating inertia vectorially and checks the work of the resultant at the crankpin against that of the piston. Rod angular velocity changes journal sliding speed. The assumed journal is 50 mm in diameter and 20 mm wide, with 30 µm radial clearance and 10 mPa·s oil. The [short-bearing force equations](https://ross.readthedocs.io/en/v1.1.0/discussions/fluid_flow_short_bearing.html) give the equilibrium eccentricity by bisection. The code checks zero applied pulse work, sensitivity to viscosity, refined load consistency and the independent pressure–volume integral.

This approximation discards squeeze history, starvation, heating, deformation and roughness. In [SAE 930694](https://doi.org/10.4271/930694), actual connecting-rod minimum films were below calculated values in every comparison reported. The illustrative film values above are unsuitable as limits. Obtain measured crank-angle pressure or quantify a family of admissible traces before spending time on more detailed contact physics.

## 5. Does machine learning beat a direct mechanical calculation?

A 128-element variable-section bar, 225 training cases and 2,000 tests exercise four approaches. The fitted radial basis function achieved 0.96% error at the 95th percentile for peak section stress inside its training range. This rose to 28.04% on previously unseen steeper tapers. Direct force balance agreed with the finite-element result and ran faster than that fitted surrogate on this particular problem. See [data, timings, hardware, caveats and break-even](ai.md). This example compares interpolation with an exact reduction, not all neural solvers with all FEA.

## Reproduction

Run from this directory. The probes for Engine Simulator and aeolus1d have [separate instructions](examples/tool-tests/README.md). Use an empty working directory for the latter. The script creates input and output files.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install numpy==2.3.5 scipy==1.17.0 cantera==3.2.0
.venv/bin/python examples/compression.py
.venv/bin/python examples/load_path.py
.venv/bin/python examples/ai_benchmark.py
```

The captured Cantera run used NumPy 2.5.5 in a separate environment. The NumPy/SciPy tests used 2.3.5 and 1.17.0. Compare numeric values within tolerance across builds. Timings, solver step counts and memory depend on the runtime. Use the scripts with assertions enabled.

## Cost and verification

| Workload | Observation or planning basis | Hardware decision |
|---|---|---|
| Load screen | Measured 0.84 s for 100 warm calls with centres 15° to 34.8° in 0.2° steps, 0.25° sampling. About 26 MiB process peak RSS. | A laptop CPU is adequate. No benefit from renting for this implementation. |
| Twin gas network | Measured 15–22 s for a short fresh invocation, peak child RSS about 220 MiB. | Parallelise independent runs first. Under identical assumptions, 100 calls cost 25–37 serial minutes. Long converged runs require their own timing. |
| Structural surrogate test | Measured 66.8 MiB peak RSS and tens of microseconds per single direct or fitted evaluation. | Benchmark batches too. Solver setup and data preparation can dominate. |
| 3D flow or structural solve | Not run. [AATE](https://github.com/OpenFOAM/ICengines) warns that its meshes can exceed 1.5 million cells. A planning example with 1.5 million cells and 100 resident doubles per cell needs 1.2 GB for those values alone. | Add geometry, connectivity, linear solver, preconditioner, buffers and any mesh copies. Measure peak memory on a coarse and intermediate mesh before sizing a full run. Sparse direct structural solves may scale very differently. |

A 16 GB laptop has ample capacity for the measured small examples. Package and compiler support on Apple Silicon need a separate build check. A 16-core server with 64–128 GB is a candidate for simultaneous sweeps. Measure throughput at 1, 4, 8 and 16 workers with nested threading controlled. Cap workers by peak combined memory. Do not assume 16-fold scaling of a single transient run. A [32 GB RTX 5090](https://www.nvidia.com/en-gb/geforce/graphics-cards/50-series/rtx-5090/) helps only where the expensive kernels support it. Host RAM and GPU memory are separate constraints.

For a rental comparison, [Lambda's listed single H100 SXM](https://lambda.com/instances) was $4.89/h for 80 GB when checked 22 December 2026. At an **assumed** £0.80/$ this is £3.91/h before extras. Suppose a GPU-native job takes 6 minutes per attempt and 90% pass. A batch of 100 accepted results plus 30 minutes setup costs about £45.42, or £0.45 each. An assumed £0.80/h CPU server running one case at a time with the same pass rate would break even around 31 minutes per attempt, ignoring CPU setup. Compare accepted throughput across all workers. Neither runtime is a hardware benchmark.

For a low-cost prototype, budget one analyst day to establish the input and output contract, 1–3 developer days for trace extraction and checks, and 3–10 for a first prescribed-pressure gas model. These are planning allowances. At an illustrative £500/day the total is £2,500–£7,000 before measurement and calibration. Stop at the first stage if measured response maps already answer the question.

Keep numerical convergence, physical validation and extrapolation separate. Refine time, space and coupling interval independently. Compare the target quantity on at least three resolutions and check periodic settling. A 5% change criterion needs a scale, an absolute floor near zero and an uncertainty budget. Validate on a held-out operating point and a physically different geometry. If an expensive solver cannot distinguish the options more reliably than the cheaper one, retain the cheaper one.
