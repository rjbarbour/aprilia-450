# Rod bolts and coatings for the custom engine's titanium rods

Sources for the rod bolt, its socket and the coating of the rods' side faces (issue [#259](https://github.com/rjbarbour/aprilia-450/issues/259)). Read 2026-12-24 and 2026-12-25. Nothing has been bought, and no maker has been asked. Decision D-60 in [`docs/decisions.md`](../decisions.md) uses these figures.

## 1. The bolt drawn

CP-Carrillo part BLT-CARR8M-1, with SM81 marked on the head. It is the shorter of the maker's two M8 x 1 bolts of this type.

| Item | Figure | Status |
|---|---|---|
| Thread | M8 x 1 | Documented, Carrillo's [2022 price list](https://customspeed.at/wp-content/Carrillo-2022.pdf) |
| Length under the head | 1.300 in, 33.0 mm | Documented, the same list and a seller, [Euro Racing](https://www.euro-racing.it) |
| Height of the head | 0.265 in, 6.73 mm | Documented by Euro Racing |
| Diameter of the flange under the head | about 12 mm; the case groove allows for 13 | Assumed, scaled from a seller's photograph. No page gives it |
| Neck, and length of the thread | 6.6 mm across; 12 mm of thread | Assumed, scaled from the same photograph |
| Metal | Multiphase alloy MP35N | Documented by two sellers for this type of bolt, [JSD Machineworks](https://jsdmachineworks.com/carrillo-connecting-rod-rod-bolt-information/) and [LN Engineering](https://lnengineering.com) |
| Tensile strength | 285 ksi, 1,965 MPa | Documented by the same two sellers |
| Yield strength | 275 ksi, 1,896 MPa | Documented for MP35N bolts of that strength, [Extreme Bolt](https://www.extreme-bolt.com/images/Datasheets/Datasheet_-_MP35N.pdf) |
| Modulus, density and expansion | 233 GPa, 8.43 g/cm³, 12.8 millionths for each K | Recalled |
| Price | EUR 81.13 or USD 49.50 for one | Documented by two sellers on the day read |

The maker's [instruction sheet](https://www.cp-carrillo.com/files/21-STEEL-BOLT-INSTRUCTION-SHEET.pdf) asks for 0.127 to 0.152 mm of stretch, or 24 Nm and then 52° ± 2°, with a final torque of 54 to 75 Nm (documented). The sheet is for steel rods. In this titanium rod that stretch would give 44 to 53 kN, which would press on the seat under the head at about 750 to 900 MPa, against a yield strength of 830 MPa (calculated, with the assumed neck and head). It must not be used here.

**Before the rods are made,** buy one bolt and measure its head, neck, thread and length.

### Heads of other bolts

| Bolt | Height of the head | Status |
|---|---|---|
| ARP M8 with a 12-point head | 7.4 mm, on a 15 mm collar, for a 10 mm wrench | Documented, [ARP catalogue 2019](https://race-shop.sk/my-pdf/ARP_2019.pdf) |
| Original Aprilia rod bolt | 6.25 mm | Documented as an owner's figure in ApriliaForum thread [t-370077](https://www.apriliaforum.com/forums/archive/index.php/t-370077.html), not a maker's; see the [reference data](engine-reference-data.md), "Rod bolts" |
| The bolt drawn before this change | 5.0 mm | Assumed in drafting: `rod_bolt.part` of model version [`1798161279-c80a`](https://github.com/rjbarbour/aprilia-450/blob/3672e3d/model/source/rod_bolt.part.txt) (commit 3672e3d). No bolt on sale was found with a head this low |

The ARP bolt needs a deeper groove and a wider pocket than the engine has.

## 2. The socket

Hoffmann's deep 12-point socket 637300, size 10, is 14.3 mm across ([product page](https://www.hoffmann-group.com/BG/en/soltec/p/637300-10), documented). The pocket in the cap is 16 mm across. The bolts are tightened on the bench, before the crank goes into the cases. A repair that opens a rod therefore needs the cases apart.

That this bolt's head takes a 10 mm socket is assumed from its size.

## 3. Coating for the side faces

Titanium wears badly against steel (recalled). Two coatings are in use on titanium rods.

| Coating | Where it is used | Status |
|---|---|---|
| Molybdenum, flame sprayed | On the big end's side face of CP-Carrillo's titanium motorcycle rods | Documented, the maker's [announcement](https://motorsportsnewswire.com/2020/04/30/cp-carrillo-introduces-titanium-connecting-rods-for-powersport-applications/) |
| Chromium nitride, by arc ion plating | On both ends of a Yamaha production motorcycle rod in a titanium, aluminium and iron alloy. The paper names sprayed molybdenum as the usual coating of the big end's side faces | Documented, [SAE 2015-32-0830](https://friction.co.jp/wp-content/uploads/2017/12/SAE2015-32-0830.pdf) |

No figure was found for the wear life of either coating at this engine's load and speed.
