# Moving the lobe centres apart

Written by `lobe_centres.py`; do not edit by hand. Every figure is calculated with the cylinder model, which has not been set against any measurement and leaves out pipe waves. Nothing has been built or tested.

Before: both lobe centres 48 cam degrees from top dead centre, 11.60:1 with the deeper piston pockets that this needed. Now: as drawn, inlet 50.5 and exhaust 51.5 cam degrees, 11.32:1. Both columns use the lobe shapes drawn now. Both valves are off their seats together for 142 crank degrees before and 130 now.

| Case | rpm | Torque before, Nm | Now, Nm | Change | Peak pressure before, MPa | Now, MPa | Leftover exhaust gas before | Now |
|---|---|---|---|---|---|---|---|---|
| Full throttle | 1,500 | 30.5 | 30.2 | -0.9% | 5.71 | 5.58 | 5.7% | 5.2% |
| Full throttle | 2,000 | 31.6 | 31.4 | -0.7% | 5.76 | 5.64 | 6.5% | 6.0% |
| Full throttle | 3,000 | 31.8 | 32.2 | +1.3% | 5.74 | 5.68 | 8.0% | 6.8% |
| Full throttle | 5,000 | 31.8 | 32.5 | +2.4% | 5.82 | 5.79 | 8.0% | 6.9% |
| Full throttle | 7,600 | 29.9 | 31.0 | +3.4% | 5.84 | 5.83 | 8.1% | 6.9% |
| Full throttle | 9,000 | 28.4 | 29.5 | +4.0% | 5.81 | 5.82 | 8.1% | 6.9% |
| Full throttle, raised inlet | 3,000 | 56.0 | 54.2 | -3.2% | 8.92 | 8.55 | 0.2% | 0.4% |
| Full throttle, raised inlet | 5,000 | 56.7 | 55.1 | -2.8% | 9.05 | 8.69 | 0.6% | 0.9% |
| Full throttle, raised inlet | 7,600 | 53.9 | 52.7 | -2.3% | 9.01 | 8.67 | 1.1% | 1.4% |
| Full throttle, raised inlet | 9,000 | 51.4 | 50.4 | -1.9% | 8.93 | 8.61 | 1.4% | 1.7% |
| A tenth of the throttle area | 1,500 | 25.7 | 26.2 | +1.9% | 5.17 | 5.14 | 10.0% | 8.6% |
| A tenth of the throttle area | 3,000 | 25.5 | 26.0 | +2.0% | 4.94 | 4.93 | 9.5% | 8.4% |
| A tenth of the throttle area | 5,000 | 18.8 | 19.4 | +2.8% | 3.97 | 3.97 | 10.7% | 9.5% |
| Nearly shut, 0.8% of the throttle area | 1,800 | 8.1 | 8.4 | +3.6% | 2.25 | 2.23 | 20.9% | 18.3% |
| Nearly shut, 0.8% of the throttle area | 3,000 | 5.3 | 5.3 | +0.5% | 1.86 | 1.81 | 26.2% | 24.3% |

The raised inlet, 1.3 times the outside air pressure, stands for pipe tuning. It blows fresh charge through while both valves are open, so it flatters overlap, and real pipes would give it only over part of the rev range (recalled). Leftover exhaust gas is the burned share of the charge when the inlet valve closes.
