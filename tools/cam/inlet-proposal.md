# Proposed inlet lobe

Written by `tools/cam/inlet_proposal.py`; do not edit by hand. **This is a proposal. The model, `candidate-lift.csv` and the cylinder model still use the present lobe.**

The proposal keeps the present lobe's lift (7.5 mm), base circle (14 mm), open period (114 cam degrees at 1 mm lift) and ramps. Only the shape between the ramp and the nose changes: the deceleration builds up over a longer angle, so that it is lower where the lift is lower. The shares are in `proposal.json`.

Every figure is calculated. The inputs' evidence status is in `inputs.json` and `proposal.json`; the moving mass and spring margin are assumed. The valve gear is taken as rigid. Nothing has been built or tested.

| | Present lobe | Proposal | Change |
|---|---|---|---|
| Least radius of curvature, mm | 3.19 | 5.23 | +64% |
| Radius at the nose, mm | 8.02 | 7.40 | -8% |
| Contact point's travel from the bucket centre, mm (bucket radius 12.98) | 11.98 | 10.82 | -10% |
| Peak opening acceleration, µm/deg² | 16.38 | 15.85 | -3% |
| Peak deceleration, µm/deg² | 4.11 | 4.30 | +5% |
| Peak jerk, µm/deg³ | 4.79 | 4.62 | -3% |
| Spring force at the nose at 9,000 rpm, N | 214 | 224 | +5% |
| Nose contact stress at idle with that spring, MPa | 285 | 304 | +7% |
| Open period at 4 mm lift, cam degrees | 82.6 | 80.8 | -2% |
| Area under the lift curve, mm × cam degrees | 616 | 608 | -1% |

The greatest difference in lift is 0.16 mm.

Contact stress along the lobe, and the spring each lobe needs, are in `tools/valvetrain/results.md`. The spring force above uses the assumed moving mass; that file weighs the drawn parts, which are heavier. The effect on breathing is recorded on issue #98.
