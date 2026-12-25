# Oil filter and oil analysis of the modified original engine: sums

Written by `oilplan.py`; do not edit by hand. Every figure is calculated from the inputs in `service-inputs.json`, `inputs.json` and `tools/budgets/inputs.json`, whose evidence status is given there. Nothing has been built or measured. The plan that uses these figures is [`docs/oil-plan.md`](../../docs/oil-plan.md).

## Filter element

The element is 44 mm outside, 19 mm inside and 47.4 mm long. The number of folds is not known, so three spacings are compared.

| Space between folds, mm | Paper, cm² | Hot oil at the rev limit, l/min for each cm² (range) | Pressure lost near 0 °C at 1.6 l/min, clean, kPa |
| --- | --- | --- | --- |
| 2 | 315 | 0.039 (0.025 to 0.048) | 69 |
| 3 | 206 | 0.060 (0.039 to 0.073) | 106 |
| 4 | 152 | 0.081 (0.053 to 0.099) | 144 |

Usual car filters pass 0.06 to 0.1 l/min for each cm² (recalled). Usual bypass valves open at 55 to 103 kPa (documented). The flow near 0 °C is the custom engine's with its bypass open, and the oil's thickness there is assumed.

**Spring behind the element.** If the element is meant to lift off its seat and let oil past when it is blocked, the spring sets the pressure at which that happens. The force depends on which area the pressure acts on, which has not been measured:

| Area that the pressure acts on | Spring force for 55 kPa, N | Spring force for 103 kPa, N |
| --- | --- | --- |
| The 19 mm hole | 16 | 29 |
| The whole 44 mm end | 84 | 157 |

## Added mass

| Item | Mass, kg |
| --- | --- |
| 0.85 litres more oil | 0.72 |
| Aluminium box for it, with ports, brackets and hose | 0.45 to 0.60 |
| Together | 1.2 to 1.3 |

The box is a plain shape chosen for the sum. The space on the motorcycle has not been measured.

## Readings that support a longer interval

The highest reading that would still be inside the limit at the longer interval, if the metal in the oil went on rising at the same rate, rounded down to a whole number. Kilometres are turned into hours at 40 km/h (assumed), so 2,500 km is 62.5 hours and 5,000 km is 125 hours. All figures are parts per million.

| Metal | Limit | Reading at 12 hours, for 25 hours | Reading at 25 hours, for 2,500 km | Reading at 2,500 km, for 5,000 km | One Honda CRF450L at 1,000 miles | Honda average at about 580 miles |
| --- | --- | --- | --- | --- | --- | --- |
| Iron | 100 | 48 | 40 | 50 | 29 | 12 |
| Copper | 20 | 9 | 8 | 10 | 6 | 24 |
| Lead | 25 | 12 | 10 | 12 | 0 | 6 |
| Tin | 10 | 4 | 4 | 5 | 4 | 1 |
| Aluminium | 20 | 9 | 8 | 10 | 20 | 6 |
| Chromium | 10 | 4 | 4 | 5 | 1 | 0 |
| Silicon | 20 | 9 | 8 | 10 | 11 | 7 |

The same wear gives a reading 1.68 times as high in the original's 1.25 litres as in 2.1 litres, so readings from the two cannot be compared directly.

## Correction for oil added between changes

Oil lost takes metal with it, and new oil thins what is left. If oil is lost and replaced evenly, the reading should be multiplied by:

| Oil added since the change, litres | Multiply the reading by |
| --- | --- |
| 0.25 | 1.06 |
| 0.5 | 1.12 |
| 1 | 1.24 |

Three samples cost about £107 at £35.75 each.
