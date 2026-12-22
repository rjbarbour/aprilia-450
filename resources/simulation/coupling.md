# How to combine engine models without losing the physics of interest

[Capability index](README.md) · [Tool and licence notes](tools.md) · [Experiments](experiments.md)

A model can resolve time without resolving space. A 0D cylinder can solve detailed chemistry while a 3D port calculation uses steady, cold air. Choose spatial resolution, temporal resolution, physical assumptions and parameter uncertainty separately. This is a proposed arrangement, not a claim that all of the named packages interoperate out of the box.

```mermaid
flowchart TD
    D["Engine definition and operating points"] --> C["0D cylinders"]
    D --> M["Kinematics and load"]
    P["Port CFD or flow bench"] --> V["Valve flow map"]
    V --> C
    G["1D intake and exhaust"] <--> C
    C --> M
    M --> S["Shaft speed and controls"]
    S --> C
    G --> A["Acoustics and audio"]
    M --> B["Bearings and contact"]
    B <--> T["Oil and thermal network"]
    C --> T
    B --> F["Structural response and fatigue"]
    M --> F
```

## One description with alternative models

Keep engine configuration separate from the scenario and the choice of numerical method. For a four-stroke engine store compression TDC over 720° for each cylinder, rotation direction, bank axis, crankpin angle and axial station. Derive geometric TDC from the mechanism and require agreement modulo 360°. Store intake and exhaust lift against the appropriate cam or crank coordinate. Spark advance is a separate offset. A bank angle alone does not determine the firing order. A two-stroke requires a different cycle and scavenging description. Do not infer support from the ability to draw a cylinder.

Represent intake and exhaust as graphs of volumes, ducts and junctions, including port orientation, area profile, roughness, wall condition and temperature. Distinguish engine layout from the geometry used for structural analysis. Preserve actual dimensions, materials, measured curves, bounds and alternate parameter sets. Tag each input as measured, documented, estimated, assumed or fitted, with source and revision. Reject missing critical inputs instead of silently accepting a sample engine's defaults.

### Interface contract

| Boundary | Data to exchange | Timing and consistency check |
|---|---|---|
| Mechanism to cylinder | Time in seconds, unwrapped angle in rad, speed in rad/s, cylinder ID, volume in m³, derivative and lift in m | Reconcile swept volume, compression ratio and event order. Interpolate sensor data on its real timestamps. |
| Cylinder to gas path | Area and discharge map, direction, pressures in Pa absolute, temperature in K, mass, species and energy fluxes | Exchange at resolved valve or wave steps. Reconcile opposite port fluxes and reverse flow. Do not impose both pressure and flow independently at the same boundary. |
| Cylinder to mechanism | Cylinder and crankcase absolute pressure, signed piston speed and force, cycle ID | Check integrated pressure–volume work against indicated torque over the same cycle. Subtract losses once when comparing brake torque. |
| Shaft, vehicle and controls | Torque in N·m, inertia, gear, clutch state, actuator delays, load history, sensor and controller sample times | Imposed speed for a steady dyno point. Close the torque–speed loop for a free acceleration. |
| Rod to journal | Two force components in a named frame, pin and shell velocities, clearance, feed pressure and oil temperature | Transform forces back to check equilibrium. Retain time order for squeeze and starvation. |
| Thermal and structural models | Heat flux in W/m², film coefficient and reference temperature, pressure footprints, preload, stress tensors in Pa | Check total flux, resultant and moment after mapping meshes. Iterate if deformation changes the load path. |
| Durability and audio | Signed local stress histories or complex acoustic spectra with time reference, probe position and calibration | Retain reversals, phase and extremes. A cycle average cannot recreate an impact or a noise spectrum. |

Start with configuration files and HDF5 time series. Transfer isolated 3D results as maps of lift, pressure ratio, flow direction and temperature. Retain the validity range and interpolation error. A pressure trace can drive a structural calculation offline when deformation has negligible feedback. Changes to valve motion, ring sealing or journal clearance may require iteration.

For live coupling, [FMI](https://fmi-standard.org/) defines the model exchange and co-simulation interfaces. [FMPy](https://github.com/CATIA-Systems/FMPy) is a BSD-2-Clause Python host. Check that the exported FMU contains binaries for the target platform and supports the stepping or rollback needed. [preCICE](https://precice.org/configuration-coupling) supports coupling separate solvers, including iteration across time windows. Its [core](https://github.com/precice/precice) uses LGPL-3.0. Adapters, mapping, units and state rollback still require implementation. First compare against the same problem in one process, then halve the communication interval independently of internal solver steps.

## Which components should be built, and which already exist?

### Cranktrain, controls and configuration

The [Modelica Standard Library EngineV6 example](https://build.openmodelica.org/Documentation/Modelica.Mechanics.MultiBody.Examples.Loops.EngineV6.html) demonstrates a constrained mechanism. Use it to check phase, inertia and shaft coupling. The [library](https://github.com/modelica/ModelicaStandardLibrary) uses BSD-3-Clause and [OpenModelica](https://github.com/OpenModelica/OpenModelica) has separate OSMC licence terms. [rusEFI's Windows virtual simulator](https://github.com/rusefi/rusefi/wiki/Virtual-simulator) exercises actual firmware logic without physical hardware. Supply an engine model separately for closed-loop response. [ICEsim](https://github.com/Agent00PED/ice-simulator/tree/3e063b42828e75492aad1ce35a5997409b3aa900) is a browser alternative with parameter files for radically different engine layouts, audio and Node tests. Its README declares MIT. Confirm the grant and dependencies before distribution. These examples were inspected, not executed.

For an interactive load model use engine torque minus reflected road load and losses to accelerate the effective inertia. For a locked drivetrain wheel torque equals brake torque times total reduction times efficiency. Model road load with mass, grade, rolling resistance, air density, drag area, tyre radius and wheel inertia. A quasi-static sweep does not capture clutch slip, shift interruptions, transient filling or turbo lag. Validate steady curves before acceleration and step tests.

### Flow, combustion and heat

A mean-value model is sufficient for many controller and vehicle questions. Crank-resolved cylinder filling needs a valve model and mass and energy conservation. Fit a burn law to independent pressure traces before adding chemistry. Check speed, throttle, mixture, ignition timing and trapped residuals. A chemical mechanism does not by itself specify turbulent flame speed or knock onset. Include exhaust and intake wave propagation for reflected pulses. For boost, obtain corrected flow, speed, pressure ratio and efficiency maps. Do not extrapolate through surge or choke without a model of those regimes.

[Dynomation 6](https://www.motionsoftware.com/) offers an engine-builder route to pressure-wave comparisons. Require a demonstration of the actual topology, permitted export and automation before buying it for a research pipeline. For 3D gas dynamics [AATE](https://github.com/OpenFOAM/ICengines/tree/8bba57f7e004c57d3a36b6df0f972bcc7c4c82a1) provides OpenFOAM 14 build scripts, Imperial College and TCC-III tutorials and a Python reader for output. The [valve motion source](https://github.com/OpenFOAM/ICengines/blob/8bba57f7e004c57d3a36b6df0f972bcc7c4c82a1/src/preProcessing/geometryMotion/valveMotion/valveMotion.C) bears GPL-3.0-or-later terms. Check separate geometry and data rights. The project links to the [Michigan optical engine data](https://deepblue.lib.umich.edu/handle/2027.42/108382). Match operating conditions and measured quantities before treating a tutorial as a validation case. Run coarse and fine motored meshes before adding combustion. These are examples of moving-mesh CFD, not a parametric whole-engine application.

A useful integration precedent is OpenEngine-1C. Its [calibration routine](https://github.com/atvrager/openengine-1c/blob/3aa9b817e390aed6661ee95476809906844c7605/src/openengine/cfd/closed_loop.py#L110-L165) can use default burn parameters, discharge coefficient and liner temperature when files are absent. It selects the last flow point when present. Its [combustion mesh](https://github.com/atvrager/openengine-1c/blob/3aa9b817e390aed6661ee95476809906844c7605/src/openengine/cfd/combustion.py#L136-L156) starts from a cylinder. Its [rod deck](https://github.com/atvrager/openengine-1c/blob/3aa9b817e390aed6661ee95476809906844c7605/src/openengine/fea/connecting_rod.py#L148-L180) fixes the big end for static axial load. These are useful examples of automation. Require provenance flags for every fallback and check fixture stiffness before interpreting peak stress.

For cooling, start with a heat capacity and measured heat rejection per node. Use the MIT libraries [fluids](https://github.com/CalebBell/fluids) and [ht](https://github.com/CalebBell/ht) for correlations within their stated ranges. Fit warm-up, flow versus pressure and radiator conductance versus airflow. Validate shutdown soak separately. Resolve branch flows before using 3D CFD to investigate a local hot spot. For oil circuits add pump curves, relief operation, aeration and leakage. Pressure at a single gallery does not determine local film thickness.

### Valves, bearings, surface damage and durability

For initial valve separation, compute the normal reaction required for prescribed lift using equivalent mass, gas load, spring preload, stiffness and damping. Differentiate a smooth physical cam profile. Measurement noise is amplified twice in acceleration. Once the reaction would have to pull across a unilateral contact, prescribed motion is invalid. Solve the free flight and recontact in a transient multibody model. Compare actual lift, seating velocity and bounce over repeated cycles. Check nearby speeds before bisecting a threshold because spring resonance can give isolated bands. [A flexible camshaft study](https://doi.org/10.4271/2000-01-0909) illustrates when shaft and spring dynamics warrant more detail.

For journal bearings, distinguish a steady flooded screening calculation from a transient Reynolds solution with cavitation, changing force direction, journal orbit and squeeze. Verify feed conditions and viscosity versus temperature before adding shell deformation. For cam and ring contacts identify material pair, surface roughness, hardness, lubricant chemistry and temperature. A coefficient fitted in mild sliding is insufficient for scuffing or pitting. [DLC and lubricant tests](https://doi.org/10.1016/j.wear.2021.203869) illustrate coating–additive dependence. Ring dynamics, inter-ring gas flow and oil transport can be inseparable. See [Tian on ring flutter and collapse](https://doi.org/10.1243/135065002760199961). Use measured blow-by, oil consumption and bore form alongside any simulation.

For thermal or mechanical stress, start with section forces and temperatures. Axisymmetric analysis can resolve radial gradients in a symmetric part. It loses bolt patterns and asymmetric port heating. For 3D loads model bolt preload, bearing support, contact and temperature-dependent properties. Review strain and displacement before relying on local stress. At a mathematically sharp corner stress may increase indefinitely with mesh refinement. Model the real radius or use a defined structural stress measure.

Fatigue analysis needs local stress histories, material curves for the actual process and surface, mean stress treatment and representative duty. Establish which type of damage an inspection measured. Separate a predicted change in stress from a demonstrated change in life. The [lifelines library](https://github.com/CamDavidsonPilon/lifelines) provides survival methods for observations including right-censored parts. A part removed preventively is not a failure. If removal depends on observed degradation, simple non-informative censoring assumptions may fail. No generic solver can derive defensible maintenance intervals from a material name and rated power.

### Parameter studies

Use a paired baseline at identical operating conditions and a second comparison at equal delivered power or wheel demand. Changing speed at a fixed throttle confounds load and speed. Evaluate performance, energy, temperature, noise and damage indicators separately. Report which options improve one outcome only by sacrificing another. [SALib](https://github.com/SALib/SALib) provides sensitivity methods and [OpenMDAO](https://openmdao.org/what-is-openmdao/) supports multidisciplinary optimisation. Use them only after defining physically attainable combinations, measurement scatter and defensible bounds. Spend the next measurement on the uncertain input most likely to reverse the decision.
