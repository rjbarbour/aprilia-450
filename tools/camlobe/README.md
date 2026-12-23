# camlobe

A Python library and command line that designs a cam lobe from a short specification and checks that its follower can use it. It gives:

- the lift curve and its first six derivatives against cam angle;
- the lobe's outline, as DXF and CSV;
- where the follower touches the lobe, the pressure angle, and the sharpest and most hollow parts of the lobe;
- first sums on spring force, seating velocity and contact stress.

It is a draft. The name is a working name, and no licence has been chosen, so it cannot yet be reused elsewhere. No lobe from it has been made or run, and it has not been compared with a published cam. It takes the valve gear as rigid, so it says nothing about spring surge, valve bounce or bending. Have a cam grinder check any lobe before it is cut.

## Run

It needs Python 3.10 or later and NumPy.

```sh
pip install ./tools/camlobe
camlobe example > lobe.json
camlobe design lobe.json --out result
```

`design` prints a summary and writes `report.json`, `lift.csv`, `outline.csv` and `outline.dxf` to the folder. Add `--json` to print the report as JSON, or give `-` as the file to read the specification from standard input. The exit code is 0 if the lobe passes its checks, 1 if it breaks a limit and 2 if there is no result because the specification or a file is wrong.

From Python:

```python
from camlobe import design

lobe = design(spec)          # spec is a dictionary with the fields below
lobe.ok                      # whether it passed
lobe.report                  # the same as report.json
lobe.curve.theta, lobe.curve.f   # cam angle, and seven rows from lift to pop, in radians
lobe.outline                 # closed loop of x, y points
```

An app or a program in another language can run the command with `--json`, or take the specification and report as they are and call the library. The library does no printing, plotting or file writing. `export.py` returns file contents as text.

## Specification

Lengths are millimetres and angles are degrees of cam rotation, which on a four-stroke is half the crank's. [`examples/`](examples/) has one for a flat follower and one for a roller. Every figure in them is assumed, for illustration. Names that begin with `_` are ignored, so they can hold notes.

| Field | Meaning |
|---|---|
| `lift_mm` | Greatest lift at the follower |
| `base_radius_mm` | Radius of the base circle |
| `reference_lift_mm`, `duration_deg` | The lobe is open for this angle, measured at this lift |
| `opening` | Shape of the opening side, below |
| `closing` | Shape of the closing side. Leave it out for a symmetrical lobe |
| `follower` | `{"type": "flat", "radius_mm": …}` or `{"type": "roller", "radius_mm": …, "max_pressure_angle_deg": …}`. A flat follower's radius and a roller's angle limit are optional; without them that check is not made |
| `rotation` | `clockwise` or `anticlockwise`: the way the cam turns, seen in the outline's x, y view. Clockwise if left out. It matters only when the sides differ |
| `running` | Optional: `cam_rpm` (a list), `moving_mass_kg`, `spring_margin`, `clearance_mm`, `lobe_width_mm`, and `e_star_gpa` for the pair of materials (steel on steel if left out) |

Each side has:

| Field | Meaning |
|---|---|
| `ramp_blend_deg` | Angle over which the clearance ramp's velocity builds from rest |
| `ramp_hold_deg` | Angle at constant ramp velocity |
| `ramp_velocity_mm_per_deg` | That velocity |
| `rise_share`, `hold_share`, `fall_share` | Shares of the side's main angle over which the opening acceleration builds, holds and falls away. They must add up to less than 1; the rest is the constant deceleration over the nose |

In the outline the cam's centre is at 0, 0 and the nose is on the x axis. DXF release 12 has no field for units, so tell the program that opens the file that it is in millimetres.

## How it works

Each side is a ramp at constant velocity, one pulse of positive acceleration and a constant deceleration over the nose. Every change follows a polynomial step whose first four derivatives are zero at both ends, so the acceleration and its first four derivatives have no jumps. The heights of the pulse and the deceleration are solved so that the follower reaches full lift at rest. The main angle is solved so that the duration is the one asked for, to within 0.05°.

When the two sides differ, the tool chooses how the duration is split between them. Only one split gives both sides the same deceleration at the nose, and any other would leave a step in acceleration there.

A flat follower needs a lobe that is convex everywhere. Its contact point moves across the face by the velocity per radian. A roller can run on a hollow flank, and the report gives the hollow's radius, because a grinding wheel larger than that cannot reach into it.

## Limits

- The follower must move in a straight line through the cam's centre. An offset follower or a swinging rocker needs other geometry. A curved pad counts as a roller of the same radius if its arc is centred on the line of travel.
- There is one family of lift curve. It cannot yet read a measured or published lift table.
- Contact stress is given only for slow running, when no inertia relieves the spring.
- Spring force is the least that holds the follower down over the nose, times the margin given. It is not a spring design.

## Tests

```sh
cd tools/camlobe
python3 -m unittest discover -s tests
```

They check each derivative against the slope of the one before, that nothing jumps, and that the outline gives back the lift when a follower is run round it. Two lobes with known answers are also checked: a circle turning about a point off its centre, for both followers, and a lobe made of three arcs.
