# Cam lift curves: results

Written by `tools/cam/cam_lift.py` from `tools/cam/inputs.json`. Angles are cam degrees; crank degrees are twice these. Every figure is calculated from the inputs, whose evidence status is in the inputs file. Kinematics only: the valve gear is taken as rigid. Nothing has been built or tested.

## Shape

| | Three-arc lobe (superseded) | Candidate (now in the model) |
|---|---|---|
| Lift | 7.50 mm | 7.50 mm, of which the ramp is 0.18 mm |
| Open period at 1 mm lift | 106.0° | 114.0° |
| Valve open, seat to seat (lift above the 0.1 mm clearance) | 129.3° | 153.9° |
| Cam off its base circle | 139.7° | 176.0°, ramps included |
| Contact point's travel from the bucket centre | 11.88 mm | 10.82 mm |
| Bucket radius | 12.98 mm | 12.98 mm |
| Contact point stays on the bucket | yes | yes |
| Lobe's least radius of curvature | 2.50 mm | 5.23 mm |
| Acceleration, peak opening | 6.97 µm/deg² | 15.85 µm/deg² |
| Acceleration, peak over the nose | -5.79 µm/deg² | -4.30 µm/deg² |

## Derivatives

Peak magnitude of each, per cam degree. On the three-arc lobe the acceleration steps at four points (where the base circle meets each flank and each flank meets the nose), so jerk and every higher derivative are unbounded there; the figures given for it are the peaks between those points.

| Derivative | Unit | Three-arc lobe | Candidate |
|---|---|---|---|
| Lift | mm | 7.5 | 7.5 |
| Velocity | mm/deg | 0.207 | 0.189 |
| Acceleration | mm/deg^2 | 0.00697 | 0.0158 |
| Jerk | mm/deg^3 | 6.32e-05 between steps; unbounded at them | 0.00462 |
| Snap | mm/deg^4 | 2.12e-06 between steps; unbounded at them | 0.00209 |
| Crackle | mm/deg^5 | 1.92e-08 between steps; unbounded at them | 0.00208 |
| Pop | mm/deg^6 | 6.46e-10 between steps; unbounded at them | 0.00195 |

## At speed

Speeds: 9,000 rpm (the model's ceiling, read from `model/source/crank.part.txt`); 10,500 rpm (assumed: a limit under discussion on issue #8); 11,500 rpm (documented: the standard RXV 450 limiter).

Moving mass 82 g is calculated from the drawn parts and spring margin 1.30 is assumed. The spring force is what holds the bucket on the cam over the nose at that speed: mass times the peak deceleration, times the margin. Contact stress is for a steel lobe 12 mm wide on a steel bucket, on the nose's radius of curvature. At speed the contact force over the nose is the spring force less the inertia force, so it is small; at idle there is no inertia relief and the whole spring force bears on the nose, which is the worse case for a spring sized for that speed.

| Crank rpm | Curve | Peak opening acceleration | Peak deceleration | Spring force at the nose | Seating velocity | Nose contact stress at that speed | Nose contact stress at idle, same spring |
|---|---|---|---|---|---|---|---|
| 9,000 | Three-arc lobe (superseded) | 5,078 m/s² | 4,219 m/s² | 450 N | 1.01 m/s | 356 MPa | 741 MPa |
| 9,000 | Candidate (now in the model) | 11,553 m/s² | 3,132 m/s² | 334 N | 0.32 m/s | 178 MPa | 371 MPa |
| 10,500 | Three-arc lobe (superseded) | 6,912 m/s² | 5,743 m/s² | 612 N | 1.18 m/s | 415 MPa | 864 MPa |
| 10,500 | Candidate (now in the model) | 15,724 m/s² | 4,262 m/s² | 454 N | 0.38 m/s | 208 MPa | 433 MPa |
| 11,500 | Three-arc lobe (superseded) | 8,291 m/s² | 6,889 m/s² | 734 N | 1.29 m/s | 455 MPa | 947 MPa |
| 11,500 | Candidate (now in the model) | 18,862 m/s² | 5,113 m/s² | 545 N | 0.41 m/s | 228 MPa | 474 MPa |

Seating velocity is the bucket's velocity at the lift where the valve clearance of 0.1 mm is taken up. On the three-arc lobe that point is on the flank; on the candidate it is on the ramp.

| Crank rpm | Curve | Inertia force on the cam at peak opening acceleration |
|---|---|---|
| 9,000 | Three-arc lobe (superseded) | 416 N |
| 9,000 | Candidate (now in the model) | 947 N |
| 10,500 | Three-arc lobe (superseded) | 567 N |
| 10,500 | Candidate (now in the model) | 1,289 N |
| 11,500 | Three-arc lobe (superseded) | 680 N |
| 11,500 | Candidate (now in the model) | 1,547 N |

The spring's own force adds to that on the opening flank. A draft spring, and the contact stress along the lobe with it, are in `tools/valvetrain/results.md`.

## Candidate's construction

A constant-velocity ramp of 0.012 mm/deg, blended in over 10° and held for 10°, then one positive acceleration pulse and a deceleration that builds up to a constant value over the nose. The pulse rises over 12% of the main half-period, holds for 0% and falls over 20%. The deceleration builds over 50%. Each change of acceleration follows a ninth-order smooth step, which has four zero derivatives at each end; the ramp's velocity follows an eleventh-order one. So the acceleration's first four derivatives (jerk, snap, crackle, pop) are continuous everywhere. The two amplitudes are solved so that velocity is zero and lift is 7.50 mm at the nose; the main half-period (70.28°) is solved so that the period at 1 mm lift is 114°. The closing side mirrors the opening side.
