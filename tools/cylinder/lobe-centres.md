# Moving the lobe centres apart

Written by `lobe_centres.py`; do not edit by hand. Every figure is calculated with the cylinder model, which has not been set against any measurement and leaves out pipe waves. Nothing has been built or tested.

Before: both lobe centres 48 cam degrees from top dead centre, 11.60:1 with the deeper piston pockets that this needed. Now: as drawn, inlet 50.5 and exhaust 51.5 cam degrees, 11.78:1. Both columns use the lobe shapes drawn now. Both valves are off their seats together for 142 crank degrees before and 130 now.

| Case | rpm | Torque before, Nm | Now, Nm | Change | Peak pressure before, MPa | Now, MPa | Leftover exhaust gas before | Now |
|---|---|---|---|---|---|---|---|---|
| Full throttle | 1,500 | 30.6 | 30.4 | -0.5% | 5.72 | 5.77 | 5.6% | 5.0% |
| Full throttle | 2,000 | 31.6 | 31.6 | -0.1% | 5.77 | 5.84 | 6.5% | 5.8% |
| Full throttle | 3,000 | 31.8 | 32.4 | +2.0% | 5.74 | 5.88 | 7.9% | 6.7% |
| Full throttle | 5,000 | 31.8 | 32.8 | +3.4% | 5.82 | 6.00 | 8.1% | 6.8% |
| Full throttle | 7,600 | 29.9 | 31.3 | +4.6% | 5.84 | 6.04 | 8.1% | 6.8% |
| Full throttle | 9,000 | 28.4 | 29.9 | +5.3% | 5.81 | 6.03 | 8.1% | 6.8% |
| Full throttle, raised inlet | 3,000 | 56.0 | 54.4 | -2.8% | 8.92 | 8.83 | 0.2% | 0.4% |
| Full throttle, raised inlet | 5,000 | 56.7 | 55.4 | -2.2% | 9.05 | 8.98 | 0.6% | 0.8% |
| Full throttle, raised inlet | 7,600 | 53.9 | 53.1 | -1.5% | 9.01 | 8.97 | 1.1% | 1.3% |
| Full throttle, raised inlet | 9,000 | 51.4 | 50.9 | -1.0% | 8.93 | 8.91 | 1.4% | 1.6% |
| A tenth of the throttle area | 1,500 | 25.7 | 26.3 | +2.4% | 5.17 | 5.32 | 10.0% | 8.5% |
| A tenth of the throttle area | 3,000 | 25.5 | 26.3 | +2.8% | 4.94 | 5.11 | 9.5% | 8.3% |
| A tenth of the throttle area | 5,000 | 18.8 | 19.6 | +4.0% | 3.97 | 4.11 | 10.7% | 9.3% |
| Nearly shut, 0.8% of the throttle area | 1,800 | 8.1 | 8.4 | +4.5% | 2.25 | 2.31 | 20.9% | 18.1% |
| Nearly shut, 0.8% of the throttle area | 3,000 | 5.3 | 5.4 | +1.7% | 1.86 | 1.88 | 26.2% | 24.1% |

The raised inlet, 1.3 times the outside air pressure, stands for pipe tuning. It blows fresh charge through while both valves are open, so it flatters overlap, and real pipes would give it only over part of the rev range (recalled). Leftover exhaust gas is the burned share of the charge when the inlet valve closes.
