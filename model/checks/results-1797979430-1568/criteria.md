# Rod and cap stress tests: criteria, assumed figures and results

Design version 1797979430-1568, 2026-12-22. Nothing has been built. Each result is an estimate for one part under a steady load.

## Pass criteria, set before solving

1. Pull at top dead centre (inertia): the load repeats every revolution. Allowable peak stress 0.33 of yield; required factor 1.5 on that. The 0.33 is assumed: it is the general allowance for vibration in the 3D Builds stress-test guide (the build tool's `--help tests` text, "use strength 0.33 for vibration"), not a fatigue analysis of this steel, surface and section.
2. Firing load: repeats every second revolution with a compressive mean. Allowable peak 0.5 of yield; required factor 1.5. The 0.5 is assumed, from this working: over a cycle at 9,000 rpm the rod goes from 36.3 kN in compression to 12.4 kN in tension (both calculated, table below), so the load amplitude is 24.4 kN, 0.67 of the compressive peak (calculated); applying the 0.33 allowance to the amplitude gives 0.33 / 0.67 = 0.49 of yield at the peak, taken as 0.5. No credit is taken for the compressive mean.
3. Running clearance from rod, cap and bolt heads to the case: 1.5 mm or more (assumed; a common engine-building figure, recalled).
4. The cap test holds the cap by its joint faces, as if the bolts keep the joint closed. That reads lower than a trial of rod and cap as one ring, so the cap tests carry a further allowance of 0.59 (cap-test peak 105 MPa over the trial's 178 MPa at the joint, 9,000 rpm).

## Assumed figures

- 4340 steel, yield 1,000 MPa, modulus 205 GPa (assumed for about 36 HRC; the rod maker's heat treatment sets the real figure).
- Peak cylinder pressure 8 MPa (assumed; to be replaced by the crank-angle cylinder model, issue #12). Gas load 36,292 N on a 76 mm bore, with no inertia relief.
- Masses as drawn in the model: piston, pin, rings and circlips 283.84 g; rod half 338.7 g with its centre 53.2 mm from the big end, so 173.3 g is counted as reciprocating and 165.4 g as rotating; upper shell half 11.35 g. No part has been weighed.
- Stroke 49.5 mm, rod 104 mm between centres (documented stroke; the rod length is the model's).
- Bolt preload is assumed to keep the joint closed: about 28 kN a bolt against 8.2 kN a bolt of load at 9,000 rpm (calculated), which needs a bolt of about 1,100 MPa yield. Not tested; no test here judges the bolts or the threads.

## Loads (calculated, gen/rodloads.py, res12/loads.json)

| | 9,000 rpm | 10,500 rpm |
|---|---|---|
| Piston acceleration at top dead centre | 27,216 m/s2 | 37,045 m/s2 |
| Pull at the small end | 12,441 N | 16,933 N |
| Big-end mass above the joint | 3,886 N | 5,290 N |
| Load on the cap and its two bolts | 16,327 N | 22,223 N |

## Results (res12/tests_final.txt, res12/trial_whole_rod.txt)

| Test | Factor | Against | Result | Peak, where |
|---|---|---|---|---|
| Rod pull 9,000 rpm | 1.77 | 1.5 | estimated pass | 186 MPa at the rim of a thread clamp; 136 MPa at the flare and the small end |
| Rod pull 10,500 rpm | 1.30 | 1.5 | FAIL | 254 MPa, same place |
| Rod firing load | 1.63 | 1.5 | estimated pass | 305 MPa at the bottom of the small-end bore |
| Cap pull 9,000 rpm | 1.84 | 1.5 | estimated pass | 105 MPa at the joint face, with the 0.59 allowance |
| Cap pull 10,500 rpm | 1.35 | 1.5 | FAIL | 143 MPa, same place |
| Trial, rod and cap as one ring, 9,000 rpm (on a copy, not saved in the design) | 1.77 | 1.5 | estimated pass | 186 MPa at the sides of the small end; 179 MPa at the bore beside the joint; 171 MPa at the flare; 159 MPa beside a bolt-head pocket |
| Trial, 10,500 rpm | 1.30 | 1.5 | FAIL | 253 MPa at the sides of the small end |

Speed at which the factor falls to 1.5: about 9,800 rpm (calculated: loads go with speed squared, 9,000 x sqrt(1.77 / 1.5)).

Hand checks: small-end net-section stress 45 MPa at 9,000 rpm against the solver's 186 MPa peak, a concentration of 4.1, usual for a pin-loaded eye. Shank about 234 mm2 at its least, 155 MPa under the gas load. Euler buckling load in the plane of swing about 2,280 kN and squash load about 234 kN, against 36 kN, so buckling does not govern.

## Left out

Heat, bolt preload and thread stresses, contact between rod, cap and shells, bearing crush, sudden loads, the rear rod (same part, same loads). A missed down-change can drive the engine past its limiter: at 10,500 rpm the peak of 254 MPa is 0.25 of the assumed yield, so the estimate is no yielding, with fatigue margin below the criterion.
