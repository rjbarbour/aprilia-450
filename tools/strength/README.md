# Stress and fatigue of the custom engine's main parts

These scripts work out the stress in the custom engine's main bearing walls, crank, rods, pistons, cylinder head and its studs, exhaust rocker, primary gears and upper mount lugs by finite elements, and compare it with the fatigue strength of the metal (issues #14, #170, #250 and #251). The [design basis](../../docs/design-basis.md) quotes the results. Smaller parts are in [`model/checks`](../../model/checks): the timing gears and the rod bolts.

Every result is calculated, most of it from assumed strengths and an uncalibrated cylinder model. Nothing has been built or tested. A result above the target does not show that a part is safe.

The scripts take from under a minute to about 45 minutes each, and the case needs 11 GB of memory, so `tools/checks.sh` does not run them. Run one at a time. The results are saved by hand in `model/checks/results-<version>/`.

## Run

```
pip install numpy scipy numba meshio gmsh pypardiso cantera matplotlib
export ENGINE_CAD=...          # the 3D Builds command, see model/README.md, "Set up the build tool"
S=tools/strength; M=model/source; W=model/scratch
python3 $S/pressures.py $W/pressures.npz 2000 3000 4000 5000 6000 7000 8000 9000
```

**Bearing walls**

```
sh $ENGINE_CAD $M --only case_left.part --step $W/left.step
sh $ENGINE_CAD $M --only case_right.part --step $W/right.step
python3 $S/case/mesh.py $W/left.step $W/right.step $W/case.msh --per-turn 10 --finest 0.8
python3 $S/case/unit_loads.py $W/case.msh $W/unit.npz
python3 $S/case/walls.py $W/unit.npz $W/pressures.npz --spots 8
python3 $S/case/wall_detail.py $W/left.step left $W/unit.npz $W/pressures.npz
python3 $S/case/wall_detail.py $W/right.step right $W/unit.npz $W/pressures.npz
python3 $S/case/gearbox_wall.py $W/right.step right      # and left: the gearbox walls, with the primary gears' torque peaks
python3 $S/case/joint.py $W/case.msh $W/unit.npz $W/pressures.npz $W/mounts.npz     # mounts.npz comes from the next block
```

**Mounts, swingarm pivot and wall thickness**, on the same mesh and STEP files

```
python3 $S/case/unit_loads.py $W/case.msh $W/mounts.npz --mounts
python3 $S/case/mounts.py $W/mounts.npz
python3 $S/case/mounts_detail.py $W/left.step left $W/mounts.npz
python3 $S/case/mounts_detail.py $W/right.step right $W/mounts.npz
python3 $S/case/wall_thickness.py $W/left.step
```

**Every place in the case halves at once**, for metal taken out or added anywhere (about 35 minutes, 8 GB)

```
python3 $S/case/mesh.py $W/left.step $W/right.step $W/whole.msh --size 9 --fine 3.5 --per-turn 7 --finest 1.4
python3 $S/case/whole_case.py $W/whole.msh $W/whole.npz
python3 $S/case/everywhere.py $W/whole.npz $W/pressures.npz --split $W        # also writes unit.npz and mounts.npz for the scripts above
python3 $S/case/place_detail.py $W/left.step $W/whole.npz $W/pressures.npz 53,4,57      # one place that everywhere.py lists, on finer meshes; a file with no landing loads also works
```

**Crank and rod**

```
sh $ENGINE_CAD $M --only crank.part --step $W/crank.step
python3 $S/crank/crank_mesh.py $W/crank.step $W/crank.msh
python3 $S/crank/crank.py $W/crank.msh $W/pressures.npz
python3 $S/crank/crank_mesh.py $W/crank.step $W/plugs.msh 0.5 1.2          # fine round the balance plugs, 4 GB
python3 $S/crank/crank.py $W/plugs.msh $W/pressures.npz --press 0.020 0.035
sh $ENGINE_CAD $M --only rod.part --body crank_train.front_rod --step $W/rod.step
sh $ENGINE_CAD $M --only rod.part --body crank_train.front_cap --step $W/cap.step
python3 $S/crank/rod_mesh.py $W/rod.msh 4 0.7 16 $W/rod.step $W/cap.step
python3 $S/crank/rod.py $W/rod.msh $W/pressures.npz
python3 $S/crank/rod.py $W/rod.msh $W/pressures.npz --strongest 1.2 --bore tools/rodfilm/bore-shape.json    # also writes how the big-end bore bends, for tools/rodfilm
python3 $S/crank/rod_joint_mesh.py $W/rod.step $W/cap.step $W/joint.msh      # rod and cap as two parts, fine at the bolt pockets
python3 $S/crank/rod_joint.py $W/joint.msh $W/pressures.npz
python3 $S/crank/rod_thread.py                                            # the bolt's thread in the rod, a few seconds
```

**Cylinder head**

```
python3 $S/head/gas.py
sh $ENGINE_CAD $M --only head.part --body front.head --step $W/head.step
F="--size 5 --fine=-30.2,-21.5,0,5,.8 --fine=30.1,-21.6,0,5,.8 --fine=24.7,0,6.6,5,.8 --fine=-24.7,-1.5,6.6,5,.8"
# the coolant space, the gasket face and the exhaust outlet; the last box is the cam box floor; repeat with 1.0, 1.4, 1.3 and 2.2 and compare
python3 $S/head/stress.py $W/head.step $W/head.npz $F --edges=-53.5,-28.5,32,50.5,40.5,41.5,0.7 --edges=-60,-62,-.5,60,60,.5,1.0 --edges=-20,54,-8.5,50,82,40,0.9 --edges=-59,-62,45,59,56,75,3
python3 $S/head/stress.py $W/head.step $W/upper.npz $F --edges=-90,-108,41.6,90,82,99,1.6        # everything above the coolant space
python3 $S/head/fatigue.py $W/head.npz               # with the stud forces and gasket shares in its table CLAMP
python3 $S/head/fatigue.py $W/head.npz --even        # with an even load round the bore's edge
python3 $S/head/fatigue.py $W/head.npz --tension
python3 $S/head/warmups.py $W/head.npz
```

`head/wall_film.npz` holds the coolant's film from one flow simulation, so that a change to the head does not need a new one. To run the simulation again, make `water.stl` with `head/water.py`, copy `head/flow` to a scratch folder with it, run `run.sh` there with OpenFOAM installed, and read the result with `head/wall_film.py`.

**Cylinder studs and head gasket**

```
sh $ENGINE_CAD $M --only barrel.part --body front.barrel --step $W/barrel.step
python3 $S/stud/joint.py $W/head.step $W/barrel.step $W/joint.npz          # about 4 minutes, 6 GB
python3 $S/stud/clamp.py $W/joint.npz                                      # --clamp and --share try others
python3 $S/stud/seat.py front $W/left.step $W/right.step $W/barrel.step $W/whole.npz $W/joint.npz $W/pressures.npz      # then rear; about 5 minutes
```

**Upper mount lugs**

```
python3 $S/lug/lug.py $W/left.step left 1.6
python3 $S/lug/lug.py $W/right.step right 1.6
```

**Exhaust rocker**

```
sh $ENGINE_CAD $M --only rocker.part --step $W/rocker.step
python3 $S/rocker/rocker.py $W/rocker.step
```

`--finest 0.65` gives a finer mesh, and `--pin held` holds the bore still, as the build tool's own stress test does.

**Piston and gudgeon pin**

```
for P in piston wrist_pin small_end_bush; do sh $ENGINE_CAD $M --only $P.part --step $W/$P.step; done
sh $ENGINE_CAD $M --only rod.part --body crank_train.front_rod --step $W/rod.step
python3 $S/piston/piston.py $W/piston.step $W/wrist_pin.step $W/rod.step $W/small_end_bush.step $W/pressures.npz $W/piston.npz --size 3.2 --fine 0.75
python3 $S/piston/fatigue.py $W/piston.npz
```

`--ball X,Y,Z,RADIUS,SIZE` meshes one place more finely. The ring grooves need it, because their root radius is 0.5 mm: the recorded runs put a place of 0.9 mm radius at every 3° of the top groove, from 58° to 91° from the pin's axis on both sides. `--film 0.7` gives a hotter piston, `--film 1.4` a cooler one. `--jet=2470,0,40` adds oil jets that cool the crown's underside between the bosses with 2,470 W/(m² K) inside a circle of 40 mm radius, which is the whole strip. `--jet=2130,-300,300 --jet=2330,300,300` gives the inlet half of the strip one cooling and the exhaust half another, as in the recorded runs. `--jet 1750` cools the whole inside of the piston alike. `--heat upper_7000` heats the crown as at 7,000 rpm and the upper torque estimate instead of at 9,000 rpm and 42 N m; `gas.json` lists the choices.

**Primary gears**

```
python3 $S/gears/primary.py
```

## Method and limits

- **Fatigue.** Goodman's line on the worst plane at each point, with no credit for mean compression. The target factor is 1.5 (assumed). The strengths are at the head of each script with their evidence status.
- **Pressures.** Average cycles on the 42 N m curve and on the upper torque estimate, both from `tools/loadcases`. `--strongest 1.2` scales them for the strongest single cycles of the crank and rod.
- **Bearing walls.** The two halves are one solid body: the joint and its screws are left out. The case is not held by its mounts, so each load is balanced by the case's own mass. The main shells are pressed in by 0.070 mm (assumed). The mesh of the whole case is too coarse at a sharp inside corner: it once gave 1.21 at a corner where a finer mesh gave 0.78. `wall_detail.py` therefore meshes the block round each wall again, more finely, and its result is the one to quote.
- **Gearbox walls.** `gearbox_wall.py` judges three cycles: loading and unloading, the swing of the primary gears' torque at each firing, and opening the throttle at the speed where that swing is largest. The third is reported and not held to the target, because the fatigue strength is the one for 10 million cycles or more and the throttle is opened far less often there (inferred). The largest swing assumes 1% damping. The latest result is in [`gearbox_walls.txt`](../../model/checks/results-322/gearbox_walls.txt).
- **Landing.** No measured landing load was found for this kind of motorcycle. `mounts.py` therefore gives the rear wheel force at which each place reaches its limit. The case takes the whole load of the pivot shaft in the sum, although the frame holds the same shaft.
- **Crank's mesh.** Until issue #299 the oil drillings and the grooves round the main journals had elements larger than themselves. The lowest factor then came out about 0.2 too high. The script now stops if the elements' volume is more than 0.1% off the part's.
- **Rod's joint.** `rod.py` takes the rod and cap as one piece. `rod_joint.py` lets the joint open and holds it with the bolts' preload, so it shows the seat under each bolt head. It first works out how hard to pull each bolt, so that the chosen force is left in it at rest. It does not judge the bolt's thread in the titanium, because a plain hole stands in for it. `rod_thread.py` does that: it solves the bolt and the rod round it as rings with the real thread's outline, and gives the change in stress intensity for cracks at each turn's root.
- **Joint screws.** `joint.py` reads the stress on the plane between the halves and shares it among the nearest screws. The clamp comes from the torque at the head of the script. The friction is assumed.
- **Whole case.** `whole_case.py` solves 23 loads, with the chain's pull shared between the bearings by simple beams. The barrel is taken to press evenly on the deck within 22 mm of each stud (assumed). `everywhere.py` counts a gear's load as a steady stress while the engine fires, and as a load that comes and goes on its own.
- **Balance plugs.** `crank.py --press` works out the pressure between each plug and its hole from how much both give, without friction. The stiffness of the tungsten alloy is recalled. The fatigue strength at the holes is taken as half of the crank's (assumed).
- **Head.** The simulated coolant space is the one before decision D-42 reshaped it. The simulation began with 200 steps of a first-order scheme and then changed to the second-order one for the velocity that `head/flow` holds. The stud forces, the share of the clamp at the bore's edge and how unevenly it lies round the bore come from the work on the studs (issue #252) and rest on an assumed gasket. The uneven load is a simple pattern, 36% above the mean near the inlet and exhaust sides and 36% below it at the two sides between. Valves, seats and guides are left out.
- **Head's mesh.** A coarse mesh hides sharp edges: the head's lowest factor once read 1.55 and then 1.56, while sharp edges elsewhere gave less than 1.0 on a finer mesh. `--edges` therefore meshes every edge inside a box finely. Run it for each part of the head, and quote a factor only when two meshes agree. The mesher makes a few hundred nearly flat elements where two surfaces meet at a very small angle. They are made softer, and the points beside them are left out of the search.
- **Head's warm-ups.** `warmups.py` compares the strain between the exhaust valves with published tests that heat and strain a specimen together. The tests are on A356 and not on the head's own alloy.
- **Head's coolant flow.** 19.5 l/min for one head: 17.55 through the two slots and 1.95 through the three vents (assumed split).
- **Studs.** `joint.py` solves the head, and the barrel on a plain block of case metal, for one unit of each load. `clamp.py` then joins them through the gasket and the studs. Each patch of the gasket can press but not pull. The gasket's stiffness and the share of the clamp at the bore's edge are assumed, and `clamp.py` prints the result for other values. The thread follows VDI 2230.
- **Barrel seats.** `whole_case.py` gives too much stress close to a barrel's seat, because it presses the seat evenly. At the mouth of the front oil drilling that push gives a factor of 0.82, and the drawn barrel gives 1.92 with the same stud forces. Check a low factor within about 25 mm of a cylinder stud with `stud/seat.py`. It leaves out the spigot, the O-rings and the growth of a barrel that is hotter than the case.
- **Rocker.** The bore bears on the pin only where the two touch, without friction. The pin bends as a beam that the cam cap holds rigidly. The stress close to the roller's pin and the valves is left out, because it depends on how the load is spread. The allowance is 0.33 of an assumed yield strength of 650 MPa, as in decision D-41.
- **Primary gears.** The drawn teeth have sharp roots, so the script draws them again as a standard hob cuts them. It solves the section of each gear, not the whole gear. One pair of teeth carries the whole load at the worst point of the turn; with tooth errors so large that the tip carries it alone, the stress would be 39% higher. The share for uneven load assumes 20 µm of misalignment. The formulas for pitting life and uneven load are those of ISO 6336, recalled.
- **Piston and pin.** One half is solved. The pin presses on the bosses and on the small-end bush only where they touch, without friction, and it bends freely. The oil film between them is left out, so the pressure at the ends of the bores is higher than it should be in a running engine. The heat at each face is taken from two published piston models, named at the head of the script, and was not adjusted. The crown and the metal round the pin bores come out inside the range measured in car engines. The cooling by an oil jet is assumed. The side force on the skirt is left out. The full cylinder pressure is put in the top ring's groove, which is more than reaches it.
- **Lugs.** The highest stress is at corners and still changes with the mesh, so use the range from several element sizes.
- **Mesh.** The solvers were not compared with a second program. Each script was run again in this form on 24 December 2026 and gave the result that it had given before (the crank 1.75 at 2,000 rpm on the 42 N m curve, the head 1.23, the left lug 3.0 kN and the right 2.1 kN up and down). The force left over on each balanced part is printed, and it should be small beside the loads. `head/gas.py` then had its clearance volume corrected, which lowers the gas film from 575 to 571 W/m²K; the head's lowest factors stay at 1.23 and 1.31.

## Files

| File | What it is |
|---|---|
| `fem.py` | The solver for the crank and the rod, and the fatigue calculation |
| `sizes.py` | Reads the engine's sizes from the model, so that no script holds a copy |
| `pressures.py` | Cylinder pressures for the wall, crank and rod scripts |
| `case/` | Mesh, stress for a unit of each load, fatigue of the two main bearing walls on the whole-case mesh and on a finer one, and the load on each screw of the joint between the halves |
| `crank/` | Mesh and fatigue of the crank, and of the rod with its cap |
| `head/` | Gas film, coolant flow, temperature, stress and fatigue of the head, and how many full warm-ups the metal between its exhaust valves lasts |
| `stud/` | Forces in the cylinder studs, cold and hot, the load left on the head gasket, the strength of the stud's thread in the case, and the stress at the oil drilling's mouth under each barrel |
| `rocker/` | Stress and fatigue factor of the exhaust rocker on a loose pin |
| `piston/` | Temperature, contact pressure, stress and fatigue factors of the piston, its pin bores and its gudgeon pin |
| `gears/` | Root stress, contact stress and factors of the primary gears |
| `lug/` | Load that each upper mount lug carries at the target factor |
| `head/gas.json` | Written by `head/gas.py` |
| `head/wall_film.npz` | Written by `head/wall_film.py` |
