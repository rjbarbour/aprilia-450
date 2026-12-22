# From intake and exhaust geometry to sound

**Start by predicting how much one resonator shifts an audible peak at fixed speed and load.** A linear acoustic network is the cheapest credible test. If the question is how a header changes torque, the same geometry needs a gas-exchange model that can change the cylinder filling. An audio filter cannot answer that question.

Evidence checked 22 December 2026. This is an implementation and validation plan based on published examples. No physical recordings, CFD results or listening tests were generated for this assessment.

## Open tools and the work between them

| Task | Reusable implementation | Work still needed |
|---|---|---|
| Linear 1D networks | [pyva, MIT](https://github.com/minipief/pyva). Its [worked examples](https://www.pyva.eu/acoustic_network.html) include an expansion chamber, reference tube, radiating end and Helmholtz side branch. | Define a source at each inlet and specify gas properties and loss models. The example assumes a flanged radiator. A free exhaust tip may require a different termination. |
| Recover travelling waves | [acdecom, MIT](https://github.com/ssackMWL/acdecom). Its [decomposition routine](https://acdecom.readthedocs.io/en/latest/_autosummary/WaveGuide/acdecom.WaveGuide.decompose.html) accepts complex in-duct pressures, temperature and Mach number. | Choose independent sensor locations, check conditioning and fit source impedance. External recordings alone cannot supply the in-duct array data. |
| Resolve one chamber in 3D | [Gmsh, GPL-2.0-or-later with linking exception](https://gmsh.info/) for meshing and [DOLFINx, LGPL-3.0-or-later](https://github.com/FEniCS/dolfinx) for the [Helmholtz problem](https://github.com/FEniCS/dolfinx/blob/main/python/demo/demo_helmholtz.py). | Implement acoustic ports, wall impedances and complex frequency sweeps. The demo tests an equation. It supplies no calibrated silencer model. |
| Render audio | [SciPy, BSD-3-Clause](https://github.com/scipy/scipy/blob/main/LICENSE.txt), including [WAV export](https://docs.scipy.org/doc/scipy/reference/generated/scipy.io.wavfile.write.html). | Preserve phase, propagation delay and level across configurations. Save microphone geometry and gain alongside each file. |

## One practical experiment

1. Define the source plane at the collector for downstream exhaust experiments. For induction, choose a plane between the runners and airbox if the layout permits. Model separate branches wherever the modification crosses that plane. An X-pipe needs both banks' relative phase and coupling.
2. At each frequency solve for complex pressure in Pa and volume flow in m³/s. Join pipes through continuity of pressure and conservation of volume flow at ideal compact junctions. Include losses at real discontinuities. Compare a straight tube, expansion chamber and side resonator. With a fixed neck and temperature, doubling cavity volume should shift an isolated lumped Helmholtz resonance to about 71% of its original frequency. The connected system can shift the observed notch further.
3. Use crank-synchronised pulses for the integration test. For predictive work, fit an equivalent source pressure and impedance at fixed rpm and load from several known, acoustically distinct downstream loads. Keep a fourth geometry for blind prediction. [Jang and Ih](https://pubmed.ncbi.nlm.nih.gov/10875366/) demonstrated multi-load identification and predicted a running engine’s radiated exhaust spectrum. A single tailpipe microphone loses information near attenuation nulls and cannot uniquely separate individual valve pulses. Reject a fitted source if the test loads substantially alter its operating point.
4. Convert mouth volume flow to radiated pressure at a specified microphone position. Preserve complex phase through inverse Fourier synthesis. Export synchronised 48 kHz intake and exhaust WAVs with one common gain. Keep calibrated pressure traces separately. A silencer transmission-loss curve alone lacks the phase, source loading and radiation needed for this operation.
5. Compare the predicted and measured changes in peak frequency, harmonic levels, phase and broadband energy against repeat-run variation. Hold back a speed and a geometry. A useful model should rank modifications correctly outside calibration. A pleasing sound alone supplies little evidence.

## When to raise fidelity

If errors follow **load or pulse amplitude**, test a transient nonlinear 1D flow model with temperature-dependent properties, valve area and reflected waves. Hot jets, throttles and perforations generate noise that passive acoustics misses. [Yasuda and colleagues](https://doi.org/10.1016/j.apacoust.2010.03.001) reported good second-order agreement during an acceleration test. That result does not establish broadband accuracy.

If errors follow **chamber width or port offset**, test transverse modes with a 3D acoustic solve. Excite each port independently, extract the complex scattering matrix and return it to the network. Check passivity for passive no-flow cases and causality before time-domain reuse. Reserve costly transient 3D flow modelling for a residual linked to flow-generated noise.

[GT-POWER and GEM3D](https://global.gtisoft.com/solution/intake-and-exhaust-acoustic/) provide a commercial comparator for integrated intake and exhaust radiation, complex geometry and transmission loss. Require the same withheld-geometry test and exportable signals before buying. A faster geometry workflow may justify licensing even if acoustic errors are similar.
