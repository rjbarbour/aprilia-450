# Natural frequencies of the engine on its mounts

These scripts work out how the custom engine's cases, barrels, heads and covers vibrate, and compare the frequencies with the firing and shaking forces up to 9,000 rpm (issue #184). The crank's own twisting is in [`tools/cranktrain/twist.md`](../cranktrain/twist.md) and is not repeated here. [`results.md`](results.md) holds the figures, and the [design basis](../../docs/design-basis.md) quotes them in section 9.

Every result is calculated from a draft model and assumed inputs. Nothing has been built or tested.

## Run

`engine.py` and `cover.py` need the 3D Builds command, which is not in this repository ([how to set it up](../../model/README.md#set-up-the-build-tool)). For that reason `tools/checks.sh` does not run this folder. Run it again by hand when the cases, barrels, heads or covers change.

```
pip install numpy scipy meshio gmsh pypardiso cadquery-ocp       # gmsh also needs the system library libGLU
export ENGINE_CAD=/path/to/the/command
python3 tools/resonance/engine.py /tmp/resonance                 # about 8 minutes and 15 GB of memory; run nothing else beside it
python3 tools/resonance/cover.py /tmp/resonance
python3 tools/resonance/check.py /tmp/resonance
python3 tools/resonance/engine.py /tmp/resonance --screws        # about 6 minutes
python3 tools/resonance/report.py /tmp/resonance                 # writes results.md
```

Give a new, empty folder each time the model or `inputs.json` changes. The scripts compare a fingerprint of the model with the one the folder was filled from, and stop if they differ.

`report.py` alone, with no folder, needs only NumPy, SciPy and Matplotlib. It rebuilds every table except the stresses and the cover from the committed `engine-modes.npz`. Use it when the cylinder pressures or the counterweight change.

| File | Contents |
|---|---|
| `inputs.json` | Assumed inputs, each with its status |
| `fem.py` | Ten-node tetrahedra: stiffness, mass and the ties between parts |
| `engine.py` | Meshes the parts, joins them and finds the lowest shapes |
| `cover.py` | The alternator cover alone, as drawn and with three changes |
| `report.py` | Frequencies on the mounts, forces on the lugs and stresses |
| `check.py` | The first three checks below |
| `engine-modes.npz`, `engine-modes-screws.npz` | The small models that `engine.py` writes |
| `stress.csv`, `covers.csv` | Results that `report.py` puts in `results.md` |

## Method

1. The two case halves, barrels, heads, covers, valve covers and the upper mount spacer are meshed. These carry about 16 of the engine's 40.4 kg.
2. Every other body in the model is a mass. A shaft and what is on it share their mass between that shaft's two bearings. Other bodies hang on the nearest metal. The stator is held at the three pads inside the alternator cover's end wall where its screws go. The oil cooler, its guard, shield, elbows and hoses, 1.2 kg together, stand on rubber mounts and are left out. Fixed to the nearest metal as a mass, they gave two shapes near 480 and 665 Hz that were only the cooler's boss bending, and lowered the first frequency on the mounts by about 9% ([`cooler-fixed.txt`](cooler-fixed.txt), calculated). The cooler's own frequency on its rubber has not been worked out.
3. Each joint face moves with the face it sits on. A second run holds the case joint and the covers only within 14 mm of a screw.
4. Each frame lug sits on a spring that has the same stiffness in every direction. The frame's stiffness is not known, so a range is used. The frame's own mass is left out.
5. The forces are the gas force on each head, the pistons' side thrust and the main bearing loads from `tools/cranktrain`, at full throttle with the raised inlet. They add up to the shaking force that `tools/cranktrain` gives, to within rounding.

## Checks

- **A plain bar.** The first three bending frequencies are within 2% of the formula.
- **One rigid body on six springs.** With soft mounts the engine should move almost as one body. `check.py` prints both sets of six frequencies.
- **Repeated stress.** This is half the largest change of stress between any two moments of the cycle, as a von Mises stress. It agrees with trying every pair of moments on 40 made-up stress histories. Forces and stresses are read at 240 moments in each cycle. At 480 moments, the stresses tried change by 0.1 MPa or less and the lug forces by less than 0.01 kN.
- **Mesh.** On the alternator cover alone, elements of 14, 8 and 5 mm give 578, 546 and 539 Hz. The 8 mm mesh is used. The case halves are meshed with elements of 8 to 20 mm and the heads with 9 to 20 mm. A finer mesh of the present shape did not fit in 16 GB, so their higher frequencies may read a few per cent high. Until version 1798085895-1e16 the smallest elements were 4 and 7 mm.

## Limits

- Damping is assumed at 2%, with 1% and 4% tried. At a resonance the force is almost in inverse proportion to it.
- Bolted joints slip a little, oil and coolant add mass, and the shafts bend. None of these is in the model. The first adds damping and the other two lower the frequencies slightly.
- The stresses come from a mesh too coarse for sharp corners. Use them to see what vibration adds, not as the strength of the part. The strength of the bearing walls and lugs is on issue #14.
- The chain pull, the gear forces and the road's shocks are left out.
