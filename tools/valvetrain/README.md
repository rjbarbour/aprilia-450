# Draft valve springs

`valve_springs.py` works out a draft spring for each inlet and exhaust valve of the custom engine, and the contact stress along the cam lobes with those springs. It weighs the moving parts from their drawings in `model/source/`, so a lighter bucket or valve shows up in the result.

    python3 tools/valvetrain/valve_springs.py

It needs what `tools/cam/requirements.txt` lists, and writes [`results.md`](results.md). Targets and their sources are in [`inputs.json`](inputs.json).

## How a spring is chosen

The script tries wire sizes, coil diameters and coil counts that fit round the valve guide and inside the bucket. It keeps those that hold the valve gear on the cam with the set margin at every point of the lift curve, leave a gap between the coils, and meet the fatigue and vibration targets. Of these it takes the one with the least force at full lift, because force wears the cam.

## What is left out

- The valve gear is taken as rigid, and the spring as following its static rate. Its vibration is judged only by a rule of thumb.
- Cylinder pressure on the opening exhaust valve, when a spring is chosen. It is included in the sums for the roller, because it adds to the load there.
- Slip of the roller on the base circle, and the bending of its outer ring.
- Oil films and the wear limits of the coatings. The stress limit quoted is from a teaching source.
- The back of the valve head is taken as straight lines between the points in the drawing. The drawn curve gives a valve 1 to 2 g lighter (calculated).

Nothing here has been built or tested. A spring maker would have to confirm any spring before it is ordered.
