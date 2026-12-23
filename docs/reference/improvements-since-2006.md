# What has improved since the original engine was designed

Research note for issue #6, 2026-12-23. It covers coatings, bearings and seals, castings and materials, and engine electronics, so far as each bears on the [failure record](failure-record.md) or the outcomes in [`INTENT.md`](../../INTENT.md).

## 1. Findings

1. **Better technology is not the main opportunity.** The remedies for the original's commonest failures were known by 2006: low-friction carbon coatings on bucket tappets were published in 1997 [1] and multi-layer steel head gaskets in 1989 [2]. A sound case joint, a measured barrel height and a double seal on a pump shaft need no new technology (inferred). This supports the failure record's reading that the original suffered from particular choices and build quality.
2. **What has changed most is what a small maker can order.** Sand cores printed straight from a CAD file, and castings inspected by CT scan, can now be bought in ones and tens. That helps the custom engine far more than the modified original.
3. **The electronics have moved further than the mechanics.** A small programmable engine computer now does closed-loop mixture and knock control. This helps both engines, and the modified original most, because mixture and starting faults are among its reported problems.
4. **Modern engines of the same kind do not have the service interval the owner wants.** A KTM 500 EXC-F from 2017 on still takes an oil change every 15 hours, according to a secondary source (section 3). A longer interval has to come from lower load and speed and more oil, as D-15 already proposes, not from newer parts.

## 2. What each improvement does for the failures

"New" means it became practical for a small order after about 2006. Failure numbers are those of the failure record. The judgements are inferred. Dates and figures are documented by the numbered source, unless the text says that a seller, retailer or other third party gave them; treat those as recalled.

| Improvement | New? | Failures it bears on | Modified original | Custom engine |
|---|---|---|---|---|
| DLC (diamond-like carbon) on inlet buckets | No, published 1997 [1]. A rebuilder reports that Aprilia changed to it in 2011 [3] | 3, bucket and cam wear | **Use.** The most useful single part change | Already specified |
| Polymer-coated bearing shells | Yes. A maker's paper of 2012 reports better wear and fatigue resistance than uncoated shells, without figures in its abstract [4] | 11, bearing wear, mainly at starting and with thin films | Only if shells of the right size can be had coated. None was found | **Consider.** The least oil film is 1.0 to 2.9 µm as drawn (calculated, issue #13), which is where such a coating is meant to help. It is no substitute for a thicker film |
| Flexible anaerobic flange sealant | Not established | 1, case joint | **Consider**, with the joint faces checked for corrosion. Loctite 5188 stretches 186% before breaking when fresh, but 60% after ageing at 150 °C; its maker rates it for oil, coolant and 150 °C (documented [5]) | Same, but not alone at the oil galleries |
| Multi-layer steel head gasket | No, published 1989 [2] | 2, head gasket | No gain until the barrel height is right | Use as normal practice |
| 3D-printed sand cores | Yes. The first commercial printer of one type in Europe was installed at a UK foundry in late 2012 [6] | 1 and 4, by letting passages be placed and joined freely; also core shapes for issue #14 | None: it keeps its cases | **Use.** Suits a prototype or short run |
| CT scanning of castings | Partly. A UK foundry had used it for ten years when its undated article was written [7] | 1, where owners blame porous castings | **Consider**, to look for porosity in a doubtful pair of cases | **Use** on the first castings |
| A20X high-strength casting alloy | Yes, presented for castings in 2012 as a modified form of the older alloy A201. Its maker's abstract claims properties comparable to wrought 2000 and 7000 series alloys, without figures [8] | None directly. Bears on the bearing wall, which misses its fatigue target at the raised inlet pressure (D-17) | None | **Ask a foundry.** No fatigue figure has been read, so no gain can be claimed yet |
| 3D-printed pistons | Yes, shown by Porsche and Mahle in 2020: 10% lighter than the forged piston (documented [9]) | 5, piston at the pin | No supplier for a one-off found | Not now. The project's piston can be forged |
| Programmable engine computer | Yes, in this size and price class (inferred) | 8, starting; also lean running, blamed for some of 2 | **Consider** if the original computer fails or cannot be mapped | **Use** |
| Lithium starter battery | Yes (inferred) | 8, only through weight | Saves 6 to 10 lb, about 3 to 4.5 kg (a seller's figures [10]). It loses cranking power faster in the cold, which is when this engine is hard to start | Same |

**Engine computer.** One current example, the Ecumaster EMU Black, weighs 390 g and has a built-in wideband mixture input, two knock channels and control of an electric throttle (documented [11]). Its maker lists odd firing intervals as "application dependent". The original fires at uneven intervals of 283° and 437° (documented, service manual; [`engine-reference-data.md`](engine-reference-data.md), section 4, item 8), so ask that before choosing it.

**Printed cores.** A published cost model puts the break-even against ordinary patterns at about 26 to 30 castings for its two example parts, and more for complex ones (calculated by its authors [12]). It did not measure strength or porosity. A UK foundry said in September 2026 that new equipment cuts core lead time from six to eight weeks to as little as 24 hours [13]; that is a claim about cores, not finished castings.

## 3. How long comparable engines last between services

Intervals given by a retailer or secondary source are recalled, not the maker's own.

| Engine | Oil | Valve clearances | Piston | Source |
|---|---|---|---|---|
| Aprilia SXV, 2008, unrestricted, hobby sport | 15 h (the reading is unsettled) | 90 h | 90 h | Documented, reference data section 8 |
| KTM 450 EXC, 2006, recreational | 15 h | 30 h | 60 h | A retailer's advice [14], not KTM's |
| KTM 500 EXC-F, 2017 on | 15 h or 750 km | 30 h | 135 h, with the big-end bearing | Secondary source [15] |
| Honda CRF450L, 2018 on, road use | 1,000 km | 3,000 km | 30,000 km | Secondary source [16] |
| Honda CRF300L | 12,800 km | 25,600 km | Not listed | Secondary source, quoted in `INTENT.md` |

Two things follow. On paper Aprilia's 90 hours was not short for its day, so the original's reputation comes from engines that failed early (inferred). And the step from a 450 enduro engine to the CRF300L's interval is more than tenfold in oil life (calculated from the distances in the table), across engines separated by specific output and oil volume much more than by year. The owner's halfway target (D-10) lies outside what any engine of the original's specific output in this table offers.

## 4. What follows

These are proposals; none changes the model or a decision.

1. **Modified original:** DLC buckets and a well-chosen case sealant. Nothing else in this survey is worth buying before the cases and barrel heights have been measured.
2. **Custom engine:** design the cases for printed cores (#14), and ask a foundry for a price with CT inspection and for the fatigue strength of its best alloy.
3. **Comparison (#7):** newer manufacturing lowers the cost of trying a custom casting. It does not make the original's faults harder to fix, so it is not by itself a reason to choose the custom engine.

## 5. Gaps

- Engine oils were not surveyed.
- No price was obtained for any item.
- No improvement was found, or ruled out, in ball bearings, lip seals or gear steels. Searches on lip seals gave only papers older than 2006.
- KTM's and Honda's own manuals for the intervals in section 3 were not read.

## 6. Sources

Read 2026-12-23, mostly as page summaries made by a reading tool. Entries marked † were seen only as a title or abstract.

| No. | Source |
|---|---|
| 1 | SAE 970004, [amorphous carbon coatings for bucket tappet valve trains](https://saemobilus.sae.org/papers/amorphous-carbon-coatings-low-friction-wear-bucket-tappet-valvetrains-970004), 1997 † |
| 2 | SAE 890270, [multi-layer steel gasket technology](https://saemobilus.sae.org/papers/multi-layer-steel-gasket-technology-engine-cylinder-head-manifold-applications-890270), 1989 † |
| 3 | GTAMotorcycle, [SXV 550 rebuild](https://www.gtamotorcycle.com/xf/threads/aprilia-sxv550-winter-project.178588/) |
| 4 | SAE 2012-01-1966, [polymeric engine bearings](https://saemobilus.sae.org/papers/polymeric-engine-bearings-hybrid-start-stop-applications-2012-01-1966), by Mahle † |
| 5 | Henkel, [Loctite 5188 product information sheet](https://dm.henkel-dam.com/is/content/henkel/LOCTITE-5188-Product-Information-Sheet), August 2025 |
| 6 | Machinery, [3D printing at Grainger & Worrall](https://www.machinery.co.uk/machinery-features/3d-printing-casting-grainger-worrall), January 2014 |
| 7 | Automotive Manufacturing Solutions, [CT scrutiny](https://automotivemanufacturingsolutions.com/technology/ct-scrutiny), undated |
| 8 | ASM AeroMat 2012, [A20X casting alloy](https://studio.m-anage.com/asm/aero12/webprogram/Paper31607.html) † |
| 9 | Porsche, [printed pistons](https://newsroom.porsche.com/en/2020/technology/porsche-cooperation-mahle-trumpf-pistons-3d-printer-power-efficiency-911-gt2-rs-21462.html), July 2020 |
| 10 | Battery Tender, [lithium and lead-acid compared](https://www.batterytender.com/blogs/battery-tender-blog/lithium-vs-lead-acid-motorcycle-batteries-complete-comparison) |
| 11 | Ecumaster, [EMU Black](https://www.ecumaster.com/products/emu-black/) |
| 12 | International Journal of Metalcasting, [3D sand printing cost study](https://link.springer.com/content/pdf/10.1007/s40962-016-0027-5.pdf) |
| 13 | 3D Printing Industry, [Sarginsons core printing](https://3dprintingindustry.com/news/sarginsons-first-uk-foundry-to-install-inorganic-3d-sand-core-printing-254335/), September 2026 |
| 14 | MotoSport, [2006 KTM 450 EXC intervals](https://www.motosport.com/blog/hourly-service-intervals-for-2006-ktm-450exc-dirt-bike) |
| 15 | maintenanceschedule.com, [KTM 500 EXC-F](https://maintenanceschedule.com/ktm-500-exc-f-six-days-maintenance/) |
| 16 | maintenanceschedule.com, [Honda CRF450L](https://maintenanceschedule.com/?p=7272) |
