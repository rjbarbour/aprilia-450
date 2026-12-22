# SXV 550 engine interface points (2026-12-22)
Covers: mount, port, output-shaft and shifter centres measured from the Hexagon Metrology / Cardiff Racing scan (GrabCAD "Aprilia SXV550 Engine scan", June 2008). Scan data in /home/claude/in/engine, working files in /home/claude/scan (cloud.npy is the point cloud in these axes).

Axes (mm): origin = midpoint of the rear d17 bore pair (A). lat = across the engine, + toward the output-sprocket side. aft = along the scan's fore-aft, negative is forward. up = scan vertical (engine attitude in the bike NOT yet confirmed; V bisector leans 11.4 deg forward of 'up' in these axes).

| Feature | lat | aft | up | hole dia | span across |
|---|---|---|---|---|---|
| A rear bore pair (taken as swingarm pivot) | +/-54.6 | 0 | 0 | 17.2 | 109.2 |
| B rear lower mount | +/-31.5 | -26.1 | -114.2 | 10.6 | 63.0 |
| C front mount | +30.5 / -29.4 | -340.9 | -19.3 | 10.6 (right side read 4.6: unclear) | 59.9 |
| D upper mount (in the V) | +78.9 / -78.3 | -243.8 | +138.3 | 10.6 | 157.2 |
| Output shaft end (d10 centre) | +115.4 | -61.3 | -4.7 | 10.0 | - |
| Shifter shaft (taken) | +75.7 | -21.2 | -68.9 | 12.5 | - |
| Inlet front | -9.7 | -322.9 | +177.9 | 36.0 | axis (lat,aft,up) = (0, +0.106, +0.994) |
| Inlet rear | +10.6 | -192.2 | +204.3 | 36.0 | axis = (0, -0.483, +0.875) |
| Exhaust front | -25.4 | -387.0 | +31.8 | 30.2 | axis = (-0.496, -0.664, -0.561) |
| Exhaust rear | +26.0 | -76.5 | +94.7 | 30.3 | axis = (+0.491, +0.833, -0.253) |

Envelope of scanned engine: 295 wide x 447 long x 387 tall. Crank centre not measured; roughly (aft -215, up -35) from the alternator cover, to be fitted from the cloud.
Feature labels are my reading of size, direction and position; the scan's own points are unlabelled. Frame scan (/home/claude/in/frame/SXV Frame.stl, mm, 332 x 824 x 558) not yet registered to these points.
