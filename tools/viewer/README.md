# Viewer page

A page of its own for looking at the engine model (issue #18). It reads meshes exported from the 3D Builds design and does not write to the design.

## What it does

1. **Takes the engine apart**, whole or one sub-assembly at a time, one move after another in the reverse of the Build it tab's assembly order.
2. **Cuts sections** on named planes (bore centre, across the bore, valve planes, cam lobes, crank centre, the three global planes) or across the current view. The position slides and either side can be kept.
3. **Turns the crank** slowly by default. Drag the dial to scrub through 720°. The crank is held at 0° while anything is taken apart, because the ways out were checked there.
4. **Picks parts.** A click selects and flashes a part; a second click on the same spot goes to the part behind it.
5. **Lays parts out** in a tray by where the custom engine's part comes from (`data/parts.csv`) or by assembly step.

## Build

Needs Node 22, Python 3.11 or later with `numpy`, `scipy`, `python-fcl`, `trimesh` and `rtree`, and the 3D Builds command, which the design supplies (see [`model/README.md`](../../model/README.md), "What does not work from a fresh clone").

```sh
tools/viewer/build.sh path/to/artifact-type/cli.mjs model/source 1798066010-f93a
```

The result is `tools/viewer/out/site/`: publish its four files together. `out/` is not committed.

## Check

```sh
python3 -m unittest discover tools/viewer
node tools/viewer/check_page.mjs tools/viewer/out/site /tmp/pictures   # needs puppeteer and three@0.170.0
```

## How the paths are checked, and what that does not show

`disassembly.py` moves each part along a straight line and tests it against every part still in place, every 1.5 mm. A part counts as passing through another where a point of one lies more than 0.4 mm inside the other. A first, quick test with the moving mesh shrunk by 0.6 mm picks out the places worth measuring; faces within 0.3 mm of each other count as meeting. All four figures are **assumed** checking allowances, chosen to suit these meshes rather than measured or taken from a source (`SWEEP`, `DEPTH`, `SHRINK` and `NEAR` in `disassembly.py`). Where the stated way is blocked it tries other straight lines, and waits for more parts to come off. It then checks each move against the parts already set down, and sets one of those further out if the move would pass through it.

A part that Build it adds to a loose sub-assembly leaves the engine with that sub-assembly and is taken off it later.

It does not show that the engine can be taken apart in a workshop:

1. Pairs that already overlap by more than 0.4 mm as drawn (threads, fits, and some places where the meshes are coarse) are left out of the test. `data.json` lists them under `plans.*.fits`.
2. Walls and washers under 0.8 mm thick can be passed through unnoticed, because no point can lie 0.4 mm inside them (0.8 mm is **calculated**: twice `DEPTH` in `disassembly.py`, which is itself assumed).
3. Parts that Build it marks as flexible (chains, rings, clips, gaskets, shells and springs) are not tested.
4. Only straight moves are tried. There is no rotating, tilting or compressing.
5. A part with no clear straight line is still moved, and the page says what it meets. The same applies where a move still passes through a part already set down.
