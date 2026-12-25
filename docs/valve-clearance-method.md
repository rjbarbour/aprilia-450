# How to measure valve-to-piston clearance on the modified original engine

Draft of 2026-12-25 for issue [#73](https://github.com/rjbarbour/aprilia-450/issues/73), written by Claude. The owner has not reviewed it. It has been tried on the 3D model's sizes only, not on an engine.

**At every crank angle, measure how far each valve can open before it touches the piston, and subtract how far its cam opens it. The smallest result is the clearance. Accept at least 1.5 mm at each inlet valve and 2.0 mm at each exhaust valve, with the engine cold.** If a valve meets the piston when the engine runs, both are likely to be ruined.

This work is needed only if new pistons are fitted, or if the camshaft, the valves, the head gasket thickness or a machined surface changes. The heads have to be off. Do it first with the original pistons and send the figures to the piston maker, then repeat it with the new pistons before the engine is closed.

## 1. What to accept

All distances are along the valve's own stem, with the engine cold and the normal valve clearance taken up to nothing.

| | Inlet | Exhaust | Basis |
|---|---|---|---|
| Target, at least | 1.5 mm | 2.0 mm | Chosen: for each valve, the larger of two camshaft makers' figures for motorcycles, rounded |
| Floor: refuse the piston below this | 1.3 mm | 1.8 mm | Chosen: the first maker's lowest figures, rounded up |
| Round the edge of the valve head | 1.3 mm | 1.3 mm | Chosen, from a race engine builder's 0.050 in |

- The first maker, [Megacycle](https://www.megacyclecams.com/catalog/catalog.pdf), asks for 0.060 in (1.52 mm) at both valves. It allows 0.050 in (1.27 mm) at the inlet, and calls 0.070 in (1.78 mm) safest at the exhaust (documented).
- The second, [Web Cam](https://www.webcamshafts.com/pages_vehicles/motorcycle/ktm_install_data/tc_001581_061542.html), asks for 0.050 in (1.27 mm) at the inlet and 0.080 in (2.03 mm) at the exhaust of a KTM 450 SX-F (documented).
- The edge figure is from [Reher-Morrison](https://rehermorrison.com/tech-talk-41-security-clearance-measuring-piston-to-valve-clearance-the-right-way/) (documented, for large car engines).

**Between the floor and the target,** accept a new piston only if the original piston, measured in the same way, left no more, and the camshaft and valve springs are the original parts and within limits. The original ran to 11,500 rpm with its own clearance, and the modified engine stops at 10,000 (D-15).

**What the target has to cover.** The gap closes when the engine runs. Timing that is 2 crank degrees out, play in the bearings, stretch of the rod, uneven expansion and the error of the measurement add up to about 0.6 mm (calculated from mostly assumed parts, [`valve-clearance.md`](../tools/modified/valve-clearance.md)). The rest is meant to cover a valve that does not follow its cam at high speed. That amount cannot be worked out until a valve spring has been measured.

## 2. What is needed

- A dial gauge that reads to 0.01 mm and has at least 10 mm of travel, with a stand
- A 360° disc on the crank, and a stop that screws into the spark plug hole
- One pair of weak springs, just strong enough to close a valve
- Shims for the valves, and a head gasket of known thickness, already crushed
- Modelling clay and light oil for the second check

The figures for the tools and the steps of angle here and in sections 4 and 5 are chosen, not taken from a maker. Their reasons are:

- **Gauge reading, 0.01 mm:** it is a tenth of the 0.1 mm allowed for the error of the measurement in section 1 (assumed).
- **Gauge travel, 10 mm:** the longest free travel in the model within 25° of top dead centre is 7.1 mm (calculated, [`valve-clearance.md`](../tools/modified/valve-clearance.md)), and a real pocket may be deeper.
- **Range, 25° either side:** in the model the gap there is already more than 1 mm larger than at its smallest (calculated).
- **Steps of 2° near top dead centre:** the smallest gaps in the model fall 8° to 8.5° from it, and between 5° and 10° the gap changes by no more than 0.06 mm (calculated). Steps of 5° are enough further out, where the gap is large.

## 3. Before measuring

1. Fit the piston on its rod without rings, and the barrel and head with their dowels. Tighten the head to its normal torque on the crushed gasket.
2. Write down the thickness of that gasket. If the final gasket has a different crushed thickness, add the difference to every result, or take it away if the final one is thinner.
3. Fit the weak springs to one inlet and one exhaust valve, then move them to the next pair. **Never push hard.** The valves are titanium (documented, technical course 2003) and bend or lose their coating easily (recalled).
4. Find top dead centre with the stop in the plug hole. Turn the crank gently against it each way and read the disc. Top dead centre is half way between the two readings. Aprilia's crank locking tool, 9100844, should agree (documented, service manual pp. 3-95 and 3-96).
5. Do the front cylinder first. The rear cylinder reaches top dead centre after the crank has turned a further 283° clockwise, turned by the primary shaft nut (documented, p. 3-96).

## 4. First measurement: free travel less lift

This is the result to use. It shows where the gap is smallest, and it separates the piston's part from the camshaft's.

1. **Free travel.** Leave the camshaft out. Set the crank 25° before top dead centre. Rest the gauge on the valve stem or bucket, in line with the stem, and set it to zero with the valve shut. Open the valve slowly by hand until it just touches the piston, and write down the travel. Open one valve at a time, because an inlet and an exhaust valve may touch each other.
2. Repeat every 5° to 25° after top dead centre, and every 2° between 14° before and 14° after. Turn the crank in one direction only. Let the valve shut before each move.
3. **Lift.** Fit the camshaft, and time it by the manual with its locking pins. Choose shims that take the valve clearance to nothing. Measure how far the cam opens each valve at the same crank angles, on the stroke that ends the exhaust and begins the inlet.
4. **Subtract** the lift from the free travel at each angle. The smallest figure for each valve is its clearance.
5. Do this for all eight valves.
6. **Allow for a worn chain.** Work the sums again with the lift moved 2 crank degrees later, then 2 degrees earlier. A later camshaft takes clearance from the exhaust valves, and an earlier one takes it from the inlet valves. Both must stay above the floor.

Also check the decompressor. It holds the exhaust valves slightly open while the engine cranks. Measure that opening, and check that it is smaller than the free travel at top dead centre by at least the floor.

## 5. Second check: modelling clay

1. Oil the valve heads lightly and press clay about 5 mm thick into the four pockets, out to the edge of the piston.
2. Build the engine up with the camshaft timed and the clearance taken up. Turn it by hand through two full turns. **If it stops, turn back and find out why.**
3. Take the head off, cut the clay through the middle of each print with a wet blade, and measure the thinnest place. Then measure from the edge of the print to the wall of the pocket.
4. The thinnest place should agree with section 4 to within 0.2 mm (chosen). If it does not, find the reason before going on. One race engine builder regards clay alone as unreliable ([documented](https://rehermorrison.com/tech-talk-41-security-clearance-measuring-piston-to-valve-clearance-the-right-way/)), which is why it is the second check here.

## 6. After the engine is closed

Turn the engine by hand through two full turns before the starter is used. A timing chain one tooth out moves the camshaft by 32.7 crank degrees (calculated). In the model that brings the valves of one side into the piston: the exhaust valves if the camshaft is late, or the inlet valves if it is early.

## 7. The method tried on the model

The sizes of the [3D model](../model/original/README.md) give a clearance of 1.50 mm at the inlet valves, 8.5° after top dead centre, and 1.49 mm at the exhaust valves, 8° before it (calculated). The model's own measurement gives 1.48 mm, so the sums agree with it.

**These figures say nothing about a real engine.** The valve lift in the model is assumed, and its pockets were drawn to leave about 1.5 mm. The trial does show three things (calculated):

1. The smallest gaps fall close to 10° either side of top dead centre, the angles that engine builders usually check. Checking only there would have missed 0.02 mm.
2. Each 2 crank degrees of camshaft timing changes the smallest gap by about 0.15 mm.
3. The drawn exhaust pockets are below the floor. They would have to be 0.51 mm deeper to meet the target. That would lower the compression from 12:1 to no less than 11.7:1, unless the crown is raised elsewhere. The piston maker therefore has to set the pockets and the crown together.

## 8. What to send the piston maker

1. The free travel and lift of all eight valves at each crank angle, with the original piston.
2. The target, the floor and the edge figure from section 1.
3. The angle and position of each valve print, from the clay.
4. The crushed gasket thickness, and the height of the piston crown against the barrel at top dead centre.
5. The compression ratio wanted, 12:1 (D-15).

**What would change the criterion:** a figure from Aprilia or the piston maker, a measured valve spring that shows how closely the valves follow the cams at 11,000 rpm, or an original engine that leaves less than the floor with no sign of contact.
