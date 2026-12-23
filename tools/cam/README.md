# Cam lift curve tool

`cam_lift.py` works out the lift of a cam on a flat bucket and its first six derivatives against cam angle: velocity, acceleration, jerk, snap, crackle and pop. It does this for the three-arc inlet lobe the model first held and for the candidate curve with clearance ramps that replaced it, and compares them. The inlet lobes in the model are generated from this tool's `candidate-lift.csv` by `model/generators/camlobes.py`.

The cam maths is in the library [camshaft-profile-designer](https://github.com/rjbarbour/camshaft-profile-designer), which has its own repository and holds nothing particular to this engine. `requirements.txt` pins the version used here. This folder holds the engine's inputs, the comparison and the report.

It is kinematics only. The valve gear is taken as rigid, so it says nothing about spring surge or valve bounce. Nothing here has been built or tested, and the candidate is a draft for discussion, not a profile to grind.

## Run

```
pip install -r tools/cam/requirements.txt matplotlib
python3 tools/cam/cam_lift.py
```

From the repository root.

## Files

| File | What it is |
|---|---|
| `requirements.txt` | The cam library, pinned to one commit |
| `inputs.json` | The candidate's design choices and the assumed figures, each with its evidence status |
| `results.md` | Written by the script: shape, derivative peaks, and accelerations, spring force and contact stress at three speeds |
| `cam-lift-derivatives.png` | Written by the script: the seven curves for both lobes |
| `inlet_proposal.py`, `proposal.json` | A proposed inlet lobe with a gentler shape, and its assumed shares. Not used by the model |
| [`inlet-proposal.md`](inlet-proposal.md), `proposed-lift.csv` | Written by `inlet_proposal.py`: the proposal against the present lobe, and its lift every 0.5 cam degrees |
| `candidate-lift.csv` | Written by the script: the candidate's lift every 0.5 cam degrees |

The lift and base circle are defined in `inputs.json`, because the model's lobe is generated from this tool. The lobe's width, the bucket radius and the rev ceiling are read from `model/source/`. The superseded three-arc lobe's radii are kept in `inputs.json` with their source.

## What it checks

1. Continuity. The superseded three-arc lobe's acceleration steps at four points, so its jerk and every higher derivative are unbounded there. The candidate's acceleration is built from smooth steps with four zero derivatives at each end, so everything through pop is continuous.
2. The flat-follower limits: the contact point must stay on the bucket (its travel from the centre equals the velocity per radian), and the lobe's radius of curvature must stay positive.
3. What the curve asks of the spring: mass times peak deceleration over the nose, at each speed.
4. Seating velocity: the bucket's velocity where the valve clearance is taken up.

## What it leaves out

Spring choice and surge, bucket tilt and rotation, oil film, the exhaust rocker's geometry (the exhaust lobe runs on a curved pad, not a flat bucket), and the chain drive's effect on cam speed.

## Existing software

Found by searches on 2026-12-23 and recorded on [issue #55](https://github.com/rjbarbour/aprilia-450/issues/55). `mechanism` was run at the lift and base circle set in [`inputs.json`](inputs.json) (both assumed design choices); the others were read about, or their code was read, and not run.

| Tool | Kind | What it covers |
|---|---|---|
| [CraftLab](https://github.com/kaivyy/CraftLab) | Web app, MIT licence | Camshaft design with several motion laws and lobe outlines. No clearance ramp stage was found in its code |
| [CamForge](https://github.com/EkaEva/CamForge) | Desktop app with a separate Rust library, MIT licence | General cams with roller and flat followers. Not specific to engine valves, and no clearance ramps were found |
| [Redline](https://github.com/Ashtonantony28/redline-engine) | Python engine design code, no licence found | Designs a valve lift curve with ramps from a specification and checks the flat follower's limits. Without a licence its code cannot be reused |
| [`mechanism`](https://pypi.org/project/mechanism/) | Python package, MIT licence | General cam and linkage kinematics. No ramps, and no duration at a reference lift |
| 4stHEAD (Prof. Blair & Associates) | Commercial | Valve lift design, cam design for manufacture and valve train dynamics; produces cam grinding data |
| Lotus Concept Valve Train | Commercial (Lotus Engineering Software) | Valve train kinematics with interactive profile design; flags values outside accepted practice |
| [GT-SUITE valvetrain](https://www.gtisoft.com/gt-suite-applications/multi-body-mechanics/valvetrain-design-analysis/) | Commercial | Multi-polynomial and spline lift synthesis, kinematic and dynamic analysis, contact stress, spring fatigue |

An earlier version of this page said that no open tool takes a valve lift specification and reports the flat-follower limits. Redline does. No tool with an open licence was found that does both and includes clearance ramps. A firm that grinds cams will have one of the commercial tools; the candidate curve here is a starting point for that conversation, not a replacement.
