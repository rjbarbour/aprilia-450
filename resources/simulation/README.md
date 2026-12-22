# Engine simulation tools by capability

Independent reference for engineers building an internal-combustion engine simulator or extending [Engine Simulator](https://github.com/ange-yaghi/engine-sim). Research and tests dated 22 December 2026. All examples use illustrative inputs or public software examples. No particular engine design is assumed.

**Choose the observable before the solver.** A torque map is enough to replay a dyno pull. Predicting the effect of a different intake runner needs a model of gas exchange. Estimating the resulting rod load requires the pressure history inside each cylinder. In the [worked example](experiments.md), two pressure curves give the same 35.78 N·m mean indicated torque and peak big-end reactions of 16.22 and 37.92 kN. No amount of refinement of that torque map can recover the missing information.

**For an interactive application**, keep Engine Simulator for controls, mechanics and sound if those are already useful. Inspect EngineLab first if editable exhaust networks and batch pressure probes matter. **For engineering comparisons**, use a separate, scriptable calculation with explicit units, raw output and a test case per component. Start with NumPy/SciPy, add Cantera for gas properties or chemistry and test aeolus1d for unsteady ducts. Feed selected loads to specialist solvers. A complete 3D model is an expensive way to obtain a flow coefficient that a bench can measure.

## Where to look

| Resource | Contents |
|---|---|
| [Simulator and solver comparison](tools.md) | Original C++ source path, forks, alternatives, headless operation, platform support, licences, limitations and commissioning effort |
| [Coupling and physical limits](coupling.md) | Shared engine description, how to connect the solvers, data needed for each calculation, what higher fidelity buys |
| [Numerical experiments and costs](experiments.md) | Five generic tests, reproducible inputs, observed results, hardware and break-even calculations |
| [AI for CFD, FEA and reduced-order modelling](ai.md) | Separate review of evidence, tools, weights, accuracy, failure cases, training costs and when to prefer an analytical reduction |
| [Intake and exhaust acoustics](acoustics.md) | Source identification, wave networks, complex silencers, validation and WAV rendering |
| [Examples](examples/) | Small runnable scripts, captured outputs and reproduction instructions |

## Capability index

Read each row independently. The right-hand column gives the evidence needed before using a prediction. The entries are candidates, not endorsements of experimental accuracy. See [tested versus inspected implementations](tools.md) and [specialist examples](coupling.md).

| Capability | First useful model and tools | Escalate when needed | Check against |
|---|---|---|---|
| Layout, crank phasing, odd firing, CAD animation | Analytic slider-crank, Engine Simulator, OpenModelica | Chrono or MBDyn for constrained joints, inertia and reaction forces | TDC sequence, firing intervals, volume, interference, balance and joint reactions |
| Dyno, gearing, vehicle load, throttle response | Measured brake torque and fuel maps, inertia and road-load equations in SciPy or Modelica | Add manifold filling, boost, clutch slip, controls and traction for transients | Steady torque, coastdown, step response, gear-change trace |
| Control logic, triggering, cut-outs | Recorded sensor playback and rusEFI virtual firmware where applicable | Closed-loop plant and controller, then hardware in the loop | Known trigger traces, missed teeth, sensor faults, commanded versus actual events |
| Combustion, pressure, knock tendency, emissions | Crank-angle 0D energy balance and prescribed burn rate, Cantera reactors | Multi-zone chemistry or local 3D reacting flow for spatially sensitive questions | Indicated work, peak pressure and angle, heat release, measured knock or species |
| Valve and port flow, manifold tuning, scavenging | Lift-dependent flow maps with 0D volumes and 1D pipes in aeolus1d, OpenWAM, WAVE or GT-POWER | Local OpenFOAM port or junction calculation when maps fail | Flow bench, wave arrival, volumetric efficiency, pumping work, residuals |
| Turbocharging and intercooling | Corrected compressor and turbine maps, shaft inertia, cooler effectiveness | Pulsating turbine inlet and wastegate dynamics in a 1D network | Corrected operating points, boost transient, shaft speed and temperatures |
| Intake and exhaust sound | Pulse source and pyva network, acdecom for duct measurements | Nonlinear 1D gas flow, 3D acoustic components or flow noise | Complex pressure, insertion loss, harmonic phase, blind geometry change |
| Valve float, spring surge, impact | Cam derivatives and equivalent mass, spring and contact in SciPy | Chrono or MBDyn with flexible modes and unilateral contact | Measured lift, separation, seating velocity, rebound and spring modes |
| Cranktrain loads, vibration and torsion | Force and moment balance, torsional inertia chain, Modelica | Flexible multibody model, modal FEA | Signed reactions, measured torsional orders and resonances |
| Oil delivery and cooling | Lumped networks in Modelica, OpenHydraulics, fluids and ht | Two-phase supply, local heat transfer, conjugate CFD | Hot pressure, flow split, warm-up, thermal soak and local metal temperatures |
| Journal bearings | Short-bearing model or ROSS with measured clearance and viscosity | Transient Reynolds solution, then elastic and thermal coupling in specialist tools | Film minima and phase, shaft orbit, feed conditions and shell wear |
| Rings, liners, friction, surfaces | Empirical friction map, contact calculation and Slippy | RINGPAK or GT-SUITE for coupled ring dynamics, blow-by and lubrication | Oil consumption, blow-by, bore form, surface and groove measurements |
| Structural and thermal stress | Beam and section calculations, axisymmetric thermal model | Gmsh with CalculiX or Code_Aster for loaded joints, fillets and distortion | Strain, bore distortion, preload, displacement and mesh convergence |
| Fatigue, wear and maintenance | pyLife for stress spectra, calibrated wear laws, lifelines for censored records | Contact, fracture or degradation models fitted to independent histories | Damage location, dimensional loss and repeat failures per exposure |
| Optimisation and fast emulation | SciPy sweeps, SALib sensitivity, tables and modal reduction | OpenMDAO, pyMOR, learned surrogates or neural operators | Withheld geometry, speed, load, total cost and ranking of the best designs |

## Build, extend or buy?

- **Extend** when the output is already close to a state in the code. Adding a pressure recorder is a plausible small extension. Generating a trustworthy physical pressure signal is a separate calibration problem.
- **Compose** when one subsystem can be replaced behind a measured boundary. A valve-flow table, shaft torque map, acoustic scattering matrix or time history of bearing loads can cross a file boundary. Start with [the exchange rules](coupling.md).
- **Buy or commission** when the problem needs integrated ring dynamics, calibrated friction or flexible lubricated contacts and the cost of developing and validating a solver dominates. Request an exportable reference case, not just a demonstration.
- **Reduce or learn** only after timing the conventional solution at the required error. A fast surrogate trained on the wrong load history is still wrong. [The AI study](ai.md) includes a case where direct force balance was both faster and more accurate.

## What the evidence covers

The investigation used public repositories, package releases, vendor documentation, example cases and published experiments. The tests exercise isolated computations on a shared Linux CPU. They do not validate any complete engine, establish a safe operating envelope or compare every solver under identical conditions. Source links identify the precise code where possible. Availability, rights to redistribute and suitability for a particular engineering claim are separate questions.
