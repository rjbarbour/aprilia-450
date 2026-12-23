# Crank and titanium rod checks: criteria, assumed figures and results

Design version 1798065286-629b, 2026-12-23. Nothing has been built. Every result is calculated and is an estimate on assumed strengths. Someone qualified must check the crank and rods before anything is made.

## Criteria

1. Fatigue factor of 1.5 or more on the worst plane, Goodman rule, over the whole 720° cycle, at the average cycle with the raised inlet (assumed target, the same as the bearing wall's).
2. The strongest single cycles, taken as 1.2 times the average, are reported but not judged: they are rare.
3. The five rod and cap tests keep the criteria of [`results-1797979430-1568/criteria.md`](../results-1797979430-1568/criteria.md): 0.33 of yield for a repeated pull, 0.5 for the firing load, and a factor of 1.5 on that. These shares were chosen for steel; that they suit titanium is assumed.

## Strengths

| Material | Tensile, MPa | Yield, MPa | Fatigue strength used, MPa | Status |
|---|---|---|---|---|
| 32CrMoV13 crank, nitrided | 1,300 | not used | 780 | tensile: [documented](https://www.smithmetal.com/pdf/steel/32-cdv-13.pdf) as an upper figure for the core; the maker's table lists 1,080 and 1,280 after tempering. Fatigue: assumed, 0.5 x 1,300 x 0.8 for surface and size x 1.5 for nitriding |
| 4340 crank, not nitrided, for comparison | 1,100 | not used | 440 | assumed, 0.5 x 1,100 x 0.8 |
| Titanium 6Al-4V rods | 900 | 830 | 357 | yield: documented ([voestalpine, Titanium Grade 5 data sheet](https://www.voestalpine.com/specialtymetals/eu/app/uploads/sites/251/2026/03/Titanium-Grade-5-Ti6Al4V.pdf)); tensile: assumed; fatigue: assumed, 0.7 of the 510 MPa documented for smooth bars ([Aerospace Metals, Ti-6Al-4V Grade 5 annealed data sheet](https://www.aerospacemetals.com/wp-content/uploads/2023/07/Titanium-Ti-6Al-4V-Grade-5-Annealed.pdf)) |

The 1.5 for nitriding rests on one paper ([Guagliano and others, Politecnico di Milano, "Nitriding duration reduction without sacrificing mechanical characteristics and fatigue behavior"](https://re.public.polimi.it/retrieve/e0c31c0d-9431-4599-e053-1705fe0aef77/Nitriding%20duration%20reduction%20without%20sacrificing%20mechanical%20characteristics%20and%20fatigue%20behavior_11311-968456_Guagliano.pdf), on a steel equivalent to 4340 at 1,010 MPa tensile): the rotating-bending limit rose 51%, from 491 to about 743 MPa (documented). It has not been shown for this steel, this depth of case or a groove of this radius. With nitrided 4340 at 1,100 MPa the lowest factor would be about 1.3 (calculated).

## Crank, lowest fatigue factor

Loads come from `tools/cranktrain`. Second-order tetrahedra, 172,000 nodes, one mesh; convergence has not been shown. Lowest at the groove round the crankpin.

| Case | Before (4340, steel rods, 1.5 mm grooves added for the check) | As drawn now |
|---|---|---|
| 3,000 rpm, raised inlet, average cycle | 0.90 | 1.55 |
| 3,000 rpm, raised inlet, strongest cycles | 0.74 | 1.29 |
| 3,000 rpm, untuned | not run | 2.13 |
| 9,000 rpm, raised inlet | 1.02 | 1.83 |
| 9,000 rpm, no gas load | 1.76 | 4.91 |
| 10,500 rpm, no gas load | 1.29 | 3.61 |

The crank drawn before had sharp corners, which would read lower than the grooves used for the comparison. Left out: torsional vibration, the oil drillings' edges, residual stress, wear, and the pull of the gears and chains.

## Rods

| Test | Load | Factor | Needed | Result | With steel rods |
|---|---|---|---|---|---|
| Rod pull, 9,000 rpm | 12.8 kN | 1.86 | 1.5 | estimated pass | 1.77 |
| Cap pull, 9,000 rpm | 12.8 kN | 1.95 | 1.5 | estimated pass | 1.84 |
| Rod firing load, 8 MPa | 36.3 kN | 1.59 | 1.5 | estimated pass | 1.63 |
| Rod pull, 10,500 rpm | 17.4 kN | 1.36 | 1.5 | FAIL | 1.30 |
| Cap pull, 10,500 rpm | 17.4 kN | 1.43 | 1.5 | FAIL | 1.35 |

Rod and cap joined, over the whole cycle (`rod_whole_cycle.txt`): 2.07 at 3,000 rpm with the raised inlet, 1.72 on the strongest cycles, 2.37 at 9,000 rpm, 2.15 at 10,500 rpm with no gas load.

Left out: bolt preload, threads in titanium, wear of the side faces and small end, heat. The firing test shrank to 1.35 with the steel rod's shank, so the shank was widened from 17 to 21 mm at the small end.

## Clearances (`clearances.txt`)

Webs to case 1.50 mm at the least; webs to piston 6.75 mm at bottom dead centre; 1.34 mm of metal between each journal-to-pin oil drilling and the pin groove, which is thin and is not judged by the fatigue check.
