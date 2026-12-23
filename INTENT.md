# aprilia-450 intent

Statements marked (owner) were made by the owner. Those dated 2026-12-22 are his answers recorded on [issue #28](https://github.com/rjbarbour/aprilia-450/issues/28#issuecomment-7967507369). A target marked (owner) is a requirement he set, not a measurement; a figure he reported from experience is marked recalled. Statements marked (inferred) are the drafting agent's reading and stand only until the owner confirms or corrects them.

## 1. Objective

Establish whether the attractive characteristics of the Aprilia RXV 450 engine can be kept without its reliability, maintenance and ownership drawbacks, and produce a design that does so. (owner) The owner's RXV 450 has repeatedly been out of use, including after a full engine rebuild. (owner)

The central question: were the engine's shortcomings intrinsic to combining low mass, compactness, high specific output and V-twin character, or were they consequences of particular implementation choices? (owner) The answer bears on whether to rework the original engine or replace it. (inferred) Work on a modified original engine and on a custom engine runs side by side. (owner, 2026-12-23)

## 2. Desired outcomes

- The engine bolts into the standard frame in place of the original and connects to the original intake, exhaust, cooling, oil and final-drive positions. (owner)
- Use: green lanes, reached by road. It holds 70 mph on a dual carriageway for tens of minutes with acceleration in reserve, and is well behaved at low speed and at idle once on the lanes. (owner, 2026-12-22)
- It starts and runs dependably. (owner)
- Service intervals about halfway between the RXV's and a Honda CRF300L's. (owner, 2026-12-22) The owner reports oil changes on the RXV every 7 to 15 hours, at most every two to four rides. (recalled by the owner; Aprilia's schedule not yet read from a source) Honda's schedule for the CRF300L is oil every 12,800 km and valve clearance every 25,600 km (documented, secondary source: maintenanceschedule.com; Honda's own manual not yet read). Aprilia's schedule for the RXV has not been read from a source, and no figure is set for rebuild life.
- It may be heavier than the original, but not by much. No figure is set. (owner, 2026-12-22)
- Peak power may fall by 5 to 10 hp, about 15%, in exchange for longer life; other tuning that recovers it is welcome. (owner, 2026-12-22)
- Good power-to-weight ratio and quick response to the throttle, within the two limits above. (owner)
- Somewhat better efficiency at cruising speed than the original. (owner)
- Bought parts are used wherever they exist: bearings, seals, starter and similar. (owner)
- The gearbox is carried over from the original; only its interface is designed. (owner)
- The design is realistic to manufacture with specialist casting, machining, treatment and test services. (owner)

## 3. Health metrics

- Fit: the three frame mounts, the output shaft and the port faces stay at their measured positions. (inferred)
- Mass and envelope do not grow beyond the original without a recorded decision. (inferred)
- Evidence discipline: every figure carries its status (measured, documented, calculated, recalled, assumed). (owner asked for evidence-led analysis; the five labels are inferred)
- No document states or implies that the design is safe, checked or ready to build. (inferred)

## 4. Strategic context

A personal project. Others may fork the repository and propose changes by pull request, under [`CONTRIBUTING.md`](CONTRIBUTING.md). (owner, 2026-12-22) The owner is not an engine designer by profession and works through AI assistants, with his own standards for writing and project control: the AXON standard and the Notion procedures routed from [`CONTEXT.md`](CONTEXT.md). The work proceeds in passes; each pass is a draft that improves on the last, and the owner expects dead ends and iteration. (owner)

## 5. Constraints

### 5.1 Steering constraints

- Prefer incremental improvement over completeness in any one pass. (owner)
- Derive the design from targets and evidence in engine-design order, and compare the original engine under the same headings. (owner)
- Work on the modified original engine and the custom engine side by side, accepting slower progress on each. (owner, 2026-12-23; decision D-12) Neither is committed to as the final design. (inferred)
- Treat crank inertia, reciprocating mass, balance and firing characteristics as design variables from the start. (owner)

### 5.2 Hard constraints

- Third-party manuals, catalogues and scans are not committed to this repository. (owner confirmed 2026-12-22; first inferred from copyright and the scan's sharing terms)
- Nothing is described as safe or ready to build. A qualified engine designer must check the design before anything is made or run. (inferred)
- One work tracker, GitHub Issues. No parallel plan, roadmap or handwritten backlog. (owner)

## 6. Decision autonomy

The owner confirmed this split on 2026-12-22.

- **May decide:** draft-level design choices within a pass, provided each is recorded with what would reverse it; document structure; which sources to read next.
- **Must escalate:** the choice between reworked original, new internals in the original cases, and clean-sheet replacement; any change to the interface; a change of CAD toolchain; anything published or sent outside the owner's accounts; any spend.

## 7. Stop rules

- **Halt:** evidence that the interface data is wrong for the RXV 450; a required source is unavailable for a claim that a decision depends on.
- **Escalate:** a design choice that trades one desired outcome against another beyond draft level; a hazard that cannot be designed out within the current pass.
- **Complete:** the finished product is a design study and a CAD model. Drawings for quotation and a running prototype are outside this project unless the owner extends it. (owner, 2026-12-22)

Keep live tasks, plans, milestones and status in the work tracker.
