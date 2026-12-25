# Rod bearing oil film

`rodfilm.py` works out the least oil film in the rod bearings of the custom engine and the modified original over the whole 720° cycle (issue #196). It covers full throttle from 2,000 rpm to each limiter, in the average and the strongest cycles, and a steady 70 mph in the sport and adventure tunings. The [design basis](../../docs/design-basis.md) quotes it in section 6.

Every result is calculated, most of it from assumed inputs and an uncalibrated cylinder model. Nothing has been built or tested.

## Run

```
pip install numpy numba cantera
python3 tools/rodfilm/rodfilm.py
```

It takes about three minutes, most of it on the bending rod. `--check` runs the comparison with published figures only. The script stops, and writes nothing, if that comparison fails or an input has no evidence status.

## Files

| File | What it is |
|---|---|
| `film.py` | The method: mobility of a plain bearing, and the shaft's path through its clearance |
| `shaped.py` | The film in a bore that bends under the film's pressure and the rod's mass |
| `bore-shape.json` | How far the custom rod's big-end bore bends for each load. Written by `tools/strength/crank/rod.py --bore`; run that again when the rod's shape changes |
| `rodfilm.py` | The comparison with published figures, the engines' cases and the report |
| `inputs.json` | Oil data, film limits, clearances to compare, and the published figures. Everything else is read from the tools and model files that hold it |
| `hydra-loads.csv` | Load on the front main bearing of a Ricardo Hydra engine, N and direction in degrees, at 3,000 and 5,500 rpm. Copied from tables A4.4 and A4.9 of G. A. Clayton, *Engine Bearing Analysis and Design*, PhD thesis, University of Leeds, 1990 ([source](https://etheses.whiterose.ac.uk/id/eprint/4396)) |
| `results.md` | Written by the script |

## Method

- The mobility method (J. F. Booker, 1965). The crankpin moves through the oil at a speed set by the load and by the mobility, and is carried round at the mean of the crank's speed and the rod's swing. The code was written here from published theory.
- The mobility comes from Reynolds' equation for the bearing's real width. Oil pressure is ambient at both edges, and negative pressures are set to zero.
- The oil's temperature in the film comes from a heat balance. All the bearing's friction heat goes into the oil that `tools/budgets` calculates to flow through it. Because some heat leaves through the metal, the temperature is an upper estimate for that flow.
- The custom engine's warm clearance comes from `tools/budgets`. The titanium rod grows less than the steel crankpin, so its bearing tightens as it warms.
- **Bending.** For the custom engine, five cases are worked out again with a rod that bends. The finite element sum of the rod gives the shape of its bore under each wave of pressure round it and under each load from the rod's own mass. At each moment the shaft and the bore move at the speeds that make the oil's pressure carry the load and fit the bore's shape. With the rod made 1,000 times as stiff, this sum gives the same film as the mobility method. It was not compared with a published case of a bending rod.

- **Oil hole.** For the custom engine, the report gives the oil that a hole in the crankpin passes into the film of the bent bore. At each degree the oil spreads from the hole's mouth through the gap found there to both open edges, driven by the difference between the pressure in the drilling and the pressure in the film. The oil that the film loses at its sides comes from the film's own pressure, taken as a parabola across the width.

## What it leaves out

Bending of the shell and the crankpin, the preload and mass of the rod's bolts, bending of the modified original's rod, tilt of the crankpin, roughness, thickening of the oil under pressure, changes of crank speed within the cycle, and the film lost where an oil hole passes over the thin part. The report shows when an oil hole does so. The film is taken as always full of oil. The report shows that the oil hole does not replace all the oil lost, so the real film is thinner than these figures.

The oil's pressure at the crankpin after the 3 mm drilling is taken from `tools/budgets`, which leaves out the small loss in the drilling. That pressure affects the oil's temperature here, not the load the film carries.

## What would improve it

The least film that a shell maker accepts for the chosen shell, the oil temperature of a running original, and the weight of an original piston and rod.
