"""Preload of the connecting rod bolts, by hand formulas.

    python3 model/checks/rod_bolts.py

The bolt has to keep the cap closed at the rev limit and 10% over it, after the joint has settled and warmed. Sizes come from the
model and the rod's motion from tools/cranktrain. A rod maker's figures must replace this before anything is ordered.
"""
import json
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "model"))
import paths

PRELOAD = 28e3                   # N on each bolt, decision D-60
SCATTER = 0.10                   # share either way when a bolt is set by its stretch, documented: NASA-STD-5020B, table 3, which gives 0.10 or what tests show, whichever is more
NASA = "https://standards.nasa.gov/system/files/tmp/2025%20-01-05%20NASA-STD-5020B%20Final%20-Revalidated.pdf"
TENSILE, FATIGUE = 1965, 50      # MPa. Tensile: 285 ksi, documented (docs/reference/rod-bolts.md). Fatigue: recalled, the stress swing either side of the mean that a rolled M8 thread takes
MAKER = (0.127, 0.152)           # mm of stretch that CP-Carrillo's sheet gives for this bolt in its steel rods, documented (same page)
SETTLE = 0.006                   # mm lost as the faces bed in, recalled: usual guide figure for a machined joint
WARM, BOLT, TITANIUM = 100, 12.8, 8.6     # K; millionths for each K, recalled
MODULUS, MODULUS_TI = 233000, 113800      # MPa, recalled; titanium as in rod.part
CRUSH = 5000                     # N on each bolt to press the bearing shells into their bore, assumed
PRY = 1.3                        # load on the bolt over half the pull, because the cap bends; assumed
TI_YIELD = 830                   # MPa, rod.part


def number(part, pattern):
    return float(re.search(pattern, (paths.PROJECT / f"{part}.part.txt").read_text(encoding="utf-8")).group(1))


pitch, d = 1.0, 8.0                                                       # M8 x 1
clear = number("rod", r"bolt_clear_a = hole\(bolt_a, at: \[0, 0\], d: ([\d.]+)")
under = number("rod", r"bolt_clear_a = hole\(bolt_a, at: \[0, 0\], d: [\d.]+, depth: (\d+)")
seat_top = under + 14                                                     # the shoulder's top: rod.part taps 14 mm
length, neck, start = (number("rod_bolt", rf"let {k} = ([\d.]+)") for k in ("under", "neck_r", "thread_from"))
hold = min(length, seat_top) - max(start, under)                          # thread engaged
head = number("rod_bolt", r"param head_d: length = ([\d.]+)")
ear = number("rod", r"param width: length = ([\d.]+)") * 12 - math.pi / 4 * clear ** 2     # mm2 squeezed: the ear is about 12 mm wide
shank, necked, core = math.pi / 4 * d ** 2, math.pi * neck ** 2, math.pi / 4 * (d - 0.9382 * pitch) ** 2
grip = max(start, under)                                                  # head to first engaged thread
limit = number("crank", r"param rev_limit: ratio = (\d+)")

inputs = json.loads((ROOT / "tools/cranktrain/inputs.json").read_text())
masses = {k: v["value"] for k, v in inputs["masses"].items() if isinstance(v, dict)}
half = next(p for p in masses["rod_parts"] if p[0] == "rod half")
bush = next(p for p in masses["rod_parts"] if p[0] == "small-end bush")
stroke, rod = number("crank", r"param stroke: length = ([\d.]+)"), number("rod", r"param length: length = ([\d.]+)")
crank, ratio = stroke / 2e3, stroke / 2 / rod


def pull(rpm):
    """Force that tries to open the joint at top dead centre with no gas load, N: everything above the joint, stopped by the cap."""
    w2 = (rpm * math.pi / 30) ** 2
    share = half[2] / rod
    return w2 * crank * ((masses["piston_group"] + bush[1]) * (1 + ratio) + half[1] * (1 + ratio * share)) / 1000


give = (4 / shank + (start - 4) / necked + (grip - start + hold / 3) / core) / MODULUS     # mm for each N; the flare under the head counts as 4 mm of full shank, and a third of the engaged thread stretches too
seat = under / (MODULUS_TI * ear)
share = seat / (seat + give)                                             # part of the working load that the bolt feels
settled = SETTLE / (give + seat)
warmed = (BOLT - TITANIUM) * 1e-6 * WARM * grip / (give + seat)
strip = math.pi * d * hold * 0.6 * 0.577 * TI_YIELD
print(f"Rod bolt M{d:g} x {pitch:g}, necked to {2 * neck:g} mm, {hold:g} mm of thread engaged in titanium. By hand; most strengths recalled.")
print(f"  Preload {PRELOAD / 1e3:.1f} kN (D-60), set by a stretch of {PRELOAD * give * 1000:.0f} micrometres. The force may be {SCATTER:.0%} either side ({NASA}, table 3)")
print(f"  The maker's stretch, {MAKER[0] * 1000:.0f} to {MAKER[1] * 1000:.0f} micrometres, would give {MAKER[0] / give / 1e3:.0f} to {MAKER[1] / give / 1e3:.0f} kN if the neck is as drawn")
print(f"  Lost as the joint beds in ({SETTLE * 1000:.0f} micrometres) {settled / 1e3:.1f} kN; lost when {WARM} K warmer {warmed / 1e3:.1f} kN")
print(f"  Load that would strip the titanium thread about {strip / 1e3:.0f} kN; yield of the titanium under the head {TI_YIELD} MPa")
for name, preload in (("Lowest", PRELOAD * (1 - SCATTER)), ("Chosen", PRELOAD), ("Highest", PRELOAD * (1 + SCATTER))):
    left = preload - settled - warmed
    print(f"{name} force, {preload / 1e3:.1f} kN: {left / 1e3:.1f} kN left when bedded in and warm; {preload / necked:.0f} MPa in the neck, {preload / necked / TENSILE:.0%} of its tensile strength; "
          f"{preload / (math.pi / 4 * (head ** 2 - clear ** 2)):.0f} MPa under the head; {strip / preload:.1f} times the preload would strip the thread")
    for rpm in (limit, 1.1 * limit):
        load = pull(rpm) / 2 * PRY
        swing = share * load / 2 / core
        print(f"  {rpm:,.0f} rpm: pull on the joint {pull(rpm) / 1e3:.1f} kN, on each bolt with bending {load / 1e3:.1f} kN. Factor against the joint opening "
              f"{(left - CRUSH) / ((1 - share) * load):.1f}; stress in the bolt swings {swing:.0f} MPa either side of its mean, factor {FATIGUE / swing:.1f}")
