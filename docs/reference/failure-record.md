# Failure record of the original RXV and SXV engine

Research note for issue #5, 2026-12-23, corrected the same day after the evidence review (#29, #131). It bears on the choice between a modified original engine and a custom one (#7), which is the owner's.

## 1. Findings

1. **Most of the evidence is about the 550, and the owner has an RXV 450.** Where a post names the model, the piston and rod screw failures are all 550s, and so are nearly all the case joint ones. Two RXV 450s are reported with coolant or water in the oil, one RXV 450 engine failed at 740 miles with no cause given, and one SXV 450 broke a timing gear. Against that, one owner's 450 with the early orange sealant has passed 20,000 km without a rebuild first, the longest run found on a 450 [35]. That may mean the 450 is better, that fewer were sold, or that fewer owners posted. No source says which, so nothing below should be read as a failure rate for the 450.
2. **Most of the damaging failures reported start at a sealed joint, a fastener or a wearing surface.** The commonest account is of the sealant between the two case halves failing where coolant and oil passages run side by side between the cylinders. Coolant then reaches the oil and damages the bearings, cams and inlet buckets.
3. **No source shows that a light, compact, high-revving V-twin has to fail this way, but these cases are built so that the two commonest failures can recur.** The case is split along the engine's centre plane, and that joint runs up under the head gaskets (section 3). A rebuild can reseal it and check it; it cannot design it out. The answer to the central question in [`INTENT.md`](../../INTENT.md) is therefore "implementation" for the layout as an idea, and "architecture" for this set of cases (inferred). Two other costs come with the engine as Aprilia drew it: a small engine oil fill of about 1.3 litres at a change, or 1.4 litres after an overhaul (documented, service manual; [`engine-reference-data.md`](engine-reference-data.md), section 2), and separate barrels whose height above the case has to be right.
4. **The reports scatter too widely to give an engine life.** Some engines seized or lost bearings within about 230 miles, and others failed at about 15, 50 and 105 hours; others again are reported at 200, 312 and about 600 hours on major original parts. That pattern fits variable build quality better than a fixed wear-out life (inferred), and the sample is self-selected.
5. **Of the five faults that the owners' wiki calls unsubstantiated, three now have support.** Weak early pistons are reported by several owners. So is harsh vibration, mainly on the 450, though others call theirs smooth. High oil pressure has been measured by owners, but whether it does harm is disputed. Gearbox oil running dry and closing valve clearances stay unsettled (section 4).
6. **Rebuilding has a mixed record** (section 6). At least two resealed, repaired or replaced engines failed again, and few long runs after a rebuild are reported.
7. **Neither engine option is ruled out.** A modified original inherits the case joint and the barrel seating, so it depends on how well the cases are resealed and measured. The custom engine can design both out, but it already has oil galleries that cross its case joint with sealant alone.

## 2. How the faults are rated

| Rating | Meaning |
|---|---|
| Documented | Aprilia recorded it in a technical note, bulletin, manual or catalogue |
| Reported, several | At least two people describe it independently on their own or a customer's engine |
| Reported, one | One first-hand account |
| Unsubstantiated | Repeated without a first-hand account, or the accounts disagree on whether it happens |

Figures from owners' posts carry one of two of the project's labels: "measured" where the poster took the reading, and otherwise "recalled". Hours and distances in this note are recalled by the poster unless marked. None has been checked here.

A rating says how well the fault is attested. It says nothing about how common it is: no source gives a count of engines, and owners post about failures more than about engines that run.

## 3. Failures and the design decision behind each

"Kind" separates a consequence of the layout from a detail that could have been done differently on the same layout, and from build quality. The kind, and the last column, are inferred. The model column covers the posts that name one; many do not. Sources are the numbered threads in section 8.

| # | Failure | Model, where given | Rating | Design decision it traces to | Kind | Consequence for each engine |
|---|---|---|---|---|---|---|
| 1 | Coolant gets into the oil through the case joint between the cylinders; bearings, cams and buckets follow | Nearly all 550 [1, 3, 4, 5, 35]. RXV 450: one of 2007 showed coolant in the engine on its first ride and had the engine replaced under warranty (the owner describes orange sealant, without saying on which engine); one of 2006 with black sealant had oil and water mixing, and a rebuilder suspected its head gasket instead [35]. [2] names no model | Reported, several [1, 2, 3, 4, 5]. Aprilia's own bulletin was not found | Coolant and oil passages side by side across a sealant-only joint. Early engines had an orange sealant, later ones black; one owner had heard that the cases were also redesigned with a wider sealing face [1] | Implementation in the sealant; architecture in where the case is split (below) | Modified: identify the sealant, pressure-test, and reseal or groove the joint for sealant or an O-ring, as two owners were doing [1]. Custom: coolant enters each barrel from outside and no coolant passage was found in the cases (checked in `model/`); keep it so |
| 2 | Head gasket fails, often again soon after repair (150 to 1,000 km) | 550 where given [7, 8, 35]; one SXV 450 with a leaking head O-ring [9] | Reported, several [6, 7, 8]; mostly the 550 | Separate barrels seated in the case, so gasket load depends on barrel height above the deck. The gasket also crosses the joint between the case halves (below). One rebuilder found every failure had the barrel too low or not parallel [7]. Others blame lean running, heat or the gasket | Architecture of these cases, sensitive to build | Modified: measure barrel height on both sides before closing. Owners quote 0.03 to 0.15 mm above the deck (recalled by forum members [7]; no measured basis or Aprilia figure found), so this is not a figure to build to. Custom: set the height as a toleranced dimension and check clamp load |
| 3 | Chrome on the inlet buckets flakes and takes the cam lobes with it | 550 [3, 9]; not given [10] | Reported, several [3, 9, 10] | Plated bucket under a sliding cam, with small oil jets to each head that a rebuilder often finds blocked [10] | Implementation | Modified: DLC-coated buckets, new cams if lobes are marked, jets cleaned. Custom: the buckets are already specified DLC-coated |
| 4 | Oil pump shaft seal leaks engine oil into the gearbox and air box. One owner blames it for a seizure [35] | SXV 550 and RXV 550 where given [11, 35]; one SXV 450 with oil in the air box, cause not found [35]; an RXV 450 in a magazine test lost oil through its breather, cause unclear [36] | Documented (2006-Q04); reported, several [11, 12] | One pump shaft passes from the engine oil to the gearbox space, sealed by one lip seal | Implementation | Modified: replace the seal and check the shaft. Oil in the air box alone does not prove this fault: after a fall it also arrives through the engine breather (documented [34]). Custom: put two seals with a drain between them, or keep the shaft on one side |
| 5 | Piston breaks across the pin | 550 [13]; not given [14] | Reported, several [13, 14]: once at about 15 hours and 5,500 rpm; another owner blames an old flat-top piston for his failure, and a third says that type cracks | Early piston cut away heavily round the pin. A tuner says pistons sold from September 2006 are stiffer there [13] | Implementation | Modified: do not reuse early pistons. The new 12:1 piston (D-15) needs a pin-boss check. Custom: same check |
| 6 | Rod screws loosen or let go | 550 [16] | Reported, several [16]: about 50 hours on an engine never opened, seen by a rebuilder; once within about 15 minutes of running after a rebuild | M8 × 1 screws (documented, service manual) tightened to a low torque plus an angle; owners used 15 Nm and 50° (recalled [16]; the manual's angle is 48 to 50°, documented), so the lubricant used changes the clamp load. The advice given conflicts | Build quality, on a joint with little tolerance for error (inferred) | Both: set the tightening by bolt stretch, with the bolt maker's lubricant, and use new screws |
| 7 | Stator or flywheel screws work loose; debris destroys the engine | SXV 550, and an RXV of unstated size [17] | Documented for the flywheel nut (007-2006); reported, several for the screws [17] | Small countersunk screws relying on thread lock, which was missing on some engines | Build quality | Modified: check all six and the nut. Custom: positive locking |
| 8 | Starter and its gears or one-way clutch fail | Both sizes: SXV 450s [35], 550s [4, 5] | Documented (027-2006); reported, several [4, 5, 18] | A small starter near its limit, made worse by sticking decompressors [12] and early maps | Implementation | Modified: later gears, decompressors free, 6-second limit. Custom: size the starter for a cold engine without the decompressor |
| 9 | Primary pinion or 40-tooth timing gear breaks | SXV 450 of 2007 for the timing gear [20]; SXV 550 for the pinion [19] | Reported, one for each [19, 20]; a rebuilder also says early pinions were prone to break [9] | Gears held by key and nut; a replier judged from a photograph that the broken pinion was a lightened one [19]. Causes were not confirmed | Not established | Both: check the nuts, keys and the gears for cracks |
| 10 | Water pump leaks into the gearbox | Not given [21] | Reported, several [9, 20, 21]; Aprilia changed the seals (catalogue) | Pump shaft shares a wall with the gearbox; seals run directly on a shaft that wears | Implementation | Modified: later seals, shaft measured. Custom: the original already has two seals, one for coolant and one for oil (documented [34]), so add a drain to the outside between them |
| 11 | Big-end and main shells worn | 550 [3, 22]; not given for several early failures [35] | Reported, several: after coolant in the oil [3]; at 312 hours [22]. Two members call them near-universal and rare respectively [23] | Small oil volume, long drain intervals for that volume, and contamination. The original's oil film has not been calculated | Not established | Modified: shells are hard to buy, so avoid the causes. Custom: see the film figures on issue #13 |
| 12 | Gear wear: 3rd and 5th | RXV 450 [22] | Reported, one, at 180 to 190 hours [22] | Narrow gears for low mass (inferred) | Not established | Both carry the gearbox over: inspect these two pairs first |

**Why failures 1 and 2 carry both labels.** Aprilia's course tells the mechanic to put Loctite 510 under the head gasket "at the couplings of the two casings" (documented [34], p. 31). The gasket therefore seals across the end of the case joint, where the two halves can sit at slightly different heights or move apart (inferred). The course's section drawing (p. 13) also shows the water jacket in the case, as read on issue #17. A light V-twin does not need that split. The custom engine as drawn has one-piece barrels that carry their own water jacket, so its head gasket crosses no case joint.

**Early seizures and bearing failures.** The "Common problems" thread [35] adds several that fit no single row. Distances are recalled by the posters.

| Engine | Distance | What happened |
|---|---|---|
| SXV 550, 2007 | About 220 miles | Seized about 20 miles after oil passed into the air box; engine replaced |
| Model not given | 228 miles | Locked up after 7 laps; cause not given |
| SXV 550 | 525 miles | Seized after one track session; the dealer found nothing wrong with the oil or coolant |
| Model not given | 1,500 km | Big-end bearings failed; cause not given |
| Model not given | Not given | Seized after losing about 1.5 quarts (1.4 litres) of oil in 10 minutes. The owner put it down to the seal in Aprilia's bulletin |

Two of the five followed a loss of oil. Only one owner names the pump seal, and neither account says that a stripped engine confirmed it. So oil loss can destroy one of these engines, and failure 4 is one suspected cause.

## 4. The five "unsubstantiated" faults

**Harsh vibration: reported by several, and mainly on the 450; the cause is not known.** The accounts disagree, so this is not shown to be a fault of every 450.

| Engine | Account |
|---|---|
| SXV 450 | Shook badly above about 6,000 rpm before it had covered 300 miles. Every external fastener was checked, a dealer stripped it, and Aprilia is said to have sent a new crank and stator [24] |
| SXV 450, second owner | "My 450 vibrates much more than my friends 550"; a bar-end insert cut it by about 80%, by the owner's estimate [24] |
| SXV 450, test ride reported by a third poster | So rough that the rider could barely hold on, and bought a 550 instead [24] |
| RXV 450, magazine test of 2006 | "Spürbare Vibrationen" (noticeable vibration) in the middle of the rev range [36] |
| RXV 450, owner | "Super smooth" [24] |
| RXV 450, magazine first ride of 2005 | Praised as smooth, with surprise that it has no balance shaft [37] |

One poster's dealer also has more complaints about 450s than 550s [24]. A single bad engine would not explain all of these, but neither would a fault in the design (inferred). If the cause is crank balance, only a new or rebalanced crank would cure it. The original's reciprocating masses and crank balance are unknown, so that cannot be calculated yet.

**Valve clearances closing: unsubstantiated, and the wiki's explanation does not fit.** The wiki links closing clearance to a worn bucket. Wear on a bucket face or cam lobe opens the clearance. Closing means the valve has moved up into its seat, or has stretched (inferred from the geometry). Owners describe both directions, and one with regular checks finds the inlets close and the exhausts open [9]. Tight exhausts of 0.06 and 0.10 mm against a minimum of 0.17 mm (documented, service manual) were measured on one engine, with no hours given [25]. A record of every clearance against hours on one engine would settle it.

**Weakened pistons: reported by several.** See failure 5. The fault belongs to the early flat-top piston. One engine that failed at 105 hours did not have flat-top pistons, by its owner's account [14]; its cause was not found.

**Oil pressure too high or too low: the high reading is reported; the harm is not shown.**

| Condition | Pressure (measured by owners) |
|---|---|
| Warming up, revved | About 100 psi (6.9 bar) [26] |
| Idle, before the oil was fully hot (inferred) | 70 to 80 psi (4.8 to 5.5 bar) [26] |
| Hot, idle | 40 to 50 psi (2.8 to 3.4 bar) [26] |
| Hot, revved | 70 to 80 psi (4.8 to 5.5 bar) [26] |
| Another engine, all speeds | 75 psi (5.2 bar) [27] |

One owner holds that high pressure and flow starve the bearings and has fitted a bypass that brings hot pressure down to about 20 psi [23]. Others in the thread disagree, and no one shows bearing wear before and after. It is not a basis for changing either design. Low-pressure warnings were traced to a faulty switch in one case [15] and left unexplained after a rebuild in another [28].

**Gearbox oil running dry: the damage is real, the loss is unproven.** Two gearboxes ran without oil and melted gears. One had never been refilled after a change [29]; the other gives no reason [3]. One more lost oil through its breather when very hot [30]. The documented seal fault moves oil the other way, from the engine into the gearbox. Checking the level between oil changes as well as at them should help to find a loss early on the original. It would not catch a sudden loss during a ride.

## 5. Hours reached

| Engine | Hours or distance | State | Source |
|---|---|---|---|
| SXV 550, spare race bike | About 15 h | Piston broke at the pin | [13] |
| RXV 4.5, 2006 engine | 740 miles | Failed, cause not given | [31] |
| RXV 550 | 50 h | Rod screw loose; never opened before | [16] |
| Model not given, raced | 105 h | Locked at full throttle, 60 hours after being resealed and given DLC buckets; cause not found | [14] |
| SXV, 2007 | Stripped at about 3,400 km; 88 h at the time of writing | Bores, pistons, rings and cams good when stripped | [5] |
| RXV 450, 2009 | 180 to 190 h, about 8,000 km | Wear only in 3rd and 5th gears and the buckets | [22] |
| RXV 550, 2007 | Over 200 h, 6,300 km | Two coolant or oil seal repairs | [4] |
| RXV 550, 2008 | 312 h | Crank and rod bearings and rings visibly worn; pistons reused | [22] |
| 450 with orange sealant, RXV or SXV not stated | Over 20,000 km | Running, not resealed first. Repairs named: a spark plug boot, the shifter return spring and the sprag clutch | [35] |
| Model not given | 10,000 km | Bearings found like new; the post does not say whether the engine had been rebuilt | [23] |
| SXV 550 | About 600 h on the original rods, 40,000 km | Small ends due for new bushes. The same owner reports 20,000 km between engine refreshes, probably on this engine (inferred), and one head gasket failure | [15, 23] |

All are recalled by the posters. The two RXV 450s are the engines nearest to the owner's: one failed at 740 miles, and the other is one of the better results. A rebuilder rates resealed or black-sealant 450s as the most reliable of the family and finds the 550 inconsistent [32]. The black-sealant RXV 450 in section 3, with oil and water mixed, counts against treating them as cured, and the orange-sealant 450 above shows that the early sealant does not always fail.

## 6. Engines that had already been rebuilt

A rebuild is the core of the modified original, so its record matters more than any single fault. Few accounts say what became of an engine afterwards.

| Engine | Work done | Afterwards |
|---|---|---|
| Model not given, raced [14] | Resealed and given DLC buckets at 45 h | Locked up at 105 h. A replier blamed a rod screw; the owner suspected a valve roller or a piston. Not settled |
| SXV 550, 2006 [35] | Engine replaced under warranty at about 2,000 km, for the orange sealant | Oil and coolant mixed again just under 10,000 km later |
| SXV 550 [28] | Kawasaki main shells, Aprilia rod shells, new oil pump | Low-pressure light at idle after about 25 km, glitter in the oil |
| SXV 550 [16] | New rod screws, tightened with Molykote | All four backed out within about 15 minutes of running |
| Several, by one rebuilder [35] | Resealed | Said to have run over 15,000 km without oil and coolant mixing. No engine is identified |
| The owner's RXV 450 | A full rebuild | Out of use again afterwards (recalled by the owner, [`INTENT.md`](../../INTENT.md)). What failed, and whether it was resealed, is not recorded |

All are recalled by the posters. Two of the fixes proposed below, resealing and DLC buckets, had been done on the first engine. They address failures 1 and 3 and could not be expected to prevent the others (inferred). On the other side, the SXV 550 at the end of the table in section 5 is reported to run 20,000 km between refreshes.

## 7. What follows

These are proposals.

1. **For the owner's engine:** find out the sealant colour at the case joint. For the SXV 550 a rebuilder gives orange up to engine number 4519, black from 4520 (April 2007), and new cases from 6837 [33]. He gives no numbers for the RXV 450, and Aprilia's notes count each model separately, so these cannot be applied to it.
2. **For the modified original:** treat resealing the cases, measuring barrel height, DLC buckets and new rod screws as the core of the rebuild. Piston and rev limit changes do not address failures 1 to 4. Section 6 is a reason to inspect everything else too, and to run the engine in with early oil samples, rather than to rely on these four jobs.
3. **For the custom engine:** seal each oil gallery at the case joint with an O-ring or hollow dowel (known fault 12 in [`model/README.md`](../../model/README.md)), and design the pump shaft seals so that a leak goes outside.
4. **For the comparison (#7):** the evidence does not support rejecting the V-twin layout. It does count against the original cases, because their split stays whatever else is done, and it asks whether a given pair can still be sealed. How far 550 experience applies to the 450 is unknown.

**Open questions that could change the option decision:** whether some cases cannot be resealed (owners report corrosion under the sealant [1] and casting blow holes [23], but none describes a pair that could not be saved); whether the original's bearings have enough oil film when the oil is clean; how common each fault was, on the 450 in particular; and what failed on the owner's engine, before and after its rebuild.

## 8. Sources and limits

The threads were read on 2026-12-23 through a tool that returns a summary of each page, not its full text, so wording and tone may be lost. Figures were taken from those summaries. ThumperTalk, ADVrider, Supermoto Junkie, PNWriders and aprilia-sxv.de ask automated readers to stay out, and were not read (checked again later the same day). The German forum apriliasxv.forumprofi.de did not answer. The models in section 3 were taken from a second reading of most of the threads; [7] was not read again, and the model for [19] comes from the evidence review.

| No. | Source |
|---|---|
| 1 | ApriliaForum, crankcase sealant, [t-125828](https://www.apriliaforum.com/forums/archive/index.php/t-125828.html) |
| 2 | FSAE.com, SXV and RXV engines, [t-6136](http://www.fsae.com/forums/archive/index.php/t-6136.html) |
| 3 | GTAMotorcycle, SXV 550 rebuild, [winter project](https://www.gtamotorcycle.com/xf/threads/aprilia-sxv550-winter-project.178588/) |
| 4 | Offroadforen (German), long-term experience, [63817](https://www.offroadforen.de/forum/thread/63817-aprilia-rxv-svx-langzeit-erfahrungen/) |
| 5 | Kiwi Biker, [97219](https://www.kiwibiker.co.nz/forums/showthread.php/97219-Aprilia-SXV-550), first page of three |
| 6 | ApriliaForum, repeated head gaskets, [t-385881](https://www.apriliaforum.com/forums/archive/index.php/t-385881.html) |
| 7 | ApriliaForum, 550 head gaskets, [t-194645](https://www.apriliaforum.com/forums/archive/index.php/t-194645.html) |
| 8 | ApriliaForum, head gasket practice, [t-316992](https://www.apriliaforum.com/forums/archive/index.php/t-316992.html) |
| 9 | ApriliaForum, engine on a table, [t-315923](https://www.apriliaforum.com/forums/archive/index.php/t-315923.html) |
| 10 | ApriliaForum, head oil passage and buckets, [t-246374](https://www.apriliaforum.com/forums/archive/index.php/t-246374.html) |
| 11 | ApriliaForum, oil dumping, [t-100386](https://www.apriliaforum.com/forums/archive/index.php/t-100386.html) |
| 12 | XV Asylum, [known issues](https://xvasylum.wikidot.com/bike-issue:known) and [unresolved issues](https://xvasylum.wikidot.com/bike-issue:unresolved) |
| 13 | ApriliaForum, broken piston, [t-109904](https://www.apriliaforum.com/forums/archive/index.php/t-109904.html) |
| 14 | ApriliaForum, engine locked in 4th gear, [t-343609](https://www.apriliaforum.com/forums/archive/index.php/t-343609.html) |
| 15 | ApriliaForum, "What did you do today", [page 9](https://www.apriliaforum.com/forums/archive/index.php/t-265180-p-9.html) |
| 16 | ApriliaForum, con-rod screws, [t-225366](https://www.apriliaforum.com/forums/archive/index.php/t-225366.html) |
| 17 | ApriliaForum, loose stator bolts, [t-102665](https://www.apriliaforum.com/forums/archive/index.php/t-102665.html). Posters use "stator" and "flywheel" for the same screws |
| 18 | ApriliaForum, starter clutch, [t-281490](https://www.apriliaforum.com/forums/archive/index.php/t-281490.html) |
| 19 | ApriliaForum, broken pinion, [t-212033](https://www.apriliaforum.com/forums/archive/index.php/t-212033.html) |
| 20 | ApriliaForum, 40-tooth timing gear, [t-375692](https://www.apriliaforum.com/forums/archive/index.php/t-375692.html) and [t-375703](https://www.apriliaforum.com/forums/archive/index.php/t-375703.html), the same engine |
| 21 | ApriliaForum, water in the gear oil, [t-128575](https://www.apriliaforum.com/forums/archive/index.php/t-128575.html) |
| 22 | ApriliaForum, RXV 450 opened at 180 to 190 hours, [t-244905](https://www.apriliaforum.com/forums/archive/index.php/t-244905.html) |
| 23 | ApriliaForum, "Can the XV engine be made bulletproof?", [t-374063](https://www.apriliaforum.com/forums/archive/index.php/t-374063.html) |
| 24 | ApriliaForum, SXV 450 vibration, [t-109980](https://www.apriliaforum.com/forums/archive/index.php/t-109980.html) |
| 25 | ApriliaForum, tight valve clearance, [t-284317](https://www.apriliaforum.com/forums/archive/index.php/t-284317.html) |
| 26 | ApriliaForum, oil pressure test, [t-377342](https://www.apriliaforum.com/forums/archive/index.php/t-377342.html) |
| 27 | ApriliaForum, SXV oil pressure, [t-131698](https://www.apriliaforum.com/forums/archive/index.php/t-131698.html) |
| 28 | ApriliaForum, glittery oil after a rebuild, [t-381795](https://www.apriliaforum.com/forums/archive/index.php/t-381795.html) |
| 29 | ApriliaForum, "gears need oil too", [t-175489](https://www.apriliaforum.com/forums/archive/index.php/t-175489.html) |
| 30 | ApriliaForum, pressurised gearbox, [t-175400](https://www.apriliaforum.com/forums/archive/index.php/t-175400.html) |
| 31 | ApriliaForum, AF1 shop thread, [page 16](https://www.apriliaforum.com/forums/archive/index.php/t-87119-p-16.html) |
| 32 | ApriliaForum, engine numbers and problems, [t-285095](https://www.apriliaforum.com/forums/archive/index.php/t-285095.html) |
| 33 | ApriliaForum, what to look for on a 2007 SXV 550, [t-298347](https://www.apriliaforum.com/forums/archive/index.php/t-298347.html) |
| 34 | Aprilia, 2003 technical course for the SXV and RXV 450 and 550, pages 13, 20, 22 and 31. It is not in this repository |
| 35 | ApriliaForum, "Common problems/issues", [t-118816](https://www.apriliaforum.com/forums/archive/index.php/t-118816.html) and [its second page](https://www.apriliaforum.com/forums/archive/index.php/t-118816-p-2.html) |
| 36 | MOTORRAD, [comparison test](https://www.motorradonline.de/enduro/vergleichstest-sportenduros-the-higher-the-top/), May 2006 (German) |
| 37 | MOTORRAD, [first ride of the RXV 4.5](https://www.motorradonline.de/enduro/fahrbericht-aprilia-rxv-4-5-auf-neuen-wegen/), November 2005 (German) |

Aprilia's technical notes and bulletin are listed in [`engine-reference-data.md`](engine-reference-data.md), section 1.
