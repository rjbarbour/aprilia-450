"""The engine's sizes for these scripts, read from the model, so that no script holds a copy of its own. Lengths in mm.

SIZE is model/shared.json. parameter("crank", "plug_y") is a parameter of model/source/crank.part.txt.
"""
import json
import math
import re
from pathlib import Path

MODEL = Path(__file__).resolve().parents[2] / "model"
SIZE = {k: float(v["value"]) for k, v in json.loads((MODEL / "shared.json").read_text())["dimensions"].items()}


def parameter(part, name):
    text = (MODEL / f"source/{part}.part.txt").read_text()
    return float(re.search(rf"^\s*(?:param|let) {name}(?:: \w+)? = (-?[\d.]+)", text, re.M).group(1))


def bore(part, name):
    """The diameter of a straight hole in a part: a line such as  name = cut(along: ..., d: 17.2)."""
    text = (MODEL / f"source/{part}.part.txt").read_text()
    return float(re.search(rf"^\s*{name} = cut\(along: .*, d: ([\d.]+)\)", text, re.M).group(1))


def rod_thread():
    """The rod's tapped hole for a bolt, in rod.part: the thread's diameter and pitch, the clearance hole's diameter, and the heights above the joint where the thread begins and ends."""
    text = (MODEL / "source/rod.part.txt").read_text()
    clear, deep = map(float, re.search(r"^\s*bolt_clear_a = hole\(.*, d: ([\d.]+), depth: ([\d.]+)\)", text, re.M).groups())
    size, pitch, tapped = map(float, re.search(r'^\s*bolt_tap_a = hole\(.*, thread: "M([\d.]+)x([\d.]+)".*, thread_depth: ([\d.]+)\)', text, re.M).groups())
    shoulder = float(re.search(r"\[ear, ([\d.]+)\]", text).group(1))
    seat = parameter("rod", "seat_z")
    return size, pitch, clear, seat + deep, min(shoulder, seat + tapped)


def _mouths():
    """The ends of the crank's oil holes. pin: where they leave the crankpin on its leading side, -y; inside: where they meet the drillings in it; far and
    near: the two ends of the hole across each main journal, away from the crankpin and toward it; wall: the thin metal between each drilling and the groove round the crankpin."""
    offset, rise, feed, journal = SIZE["offset"], parameter("crank", "feed_rise"), parameter("crank", "feed_x"), SIZE["journal"]/2
    throw, lead = parameter("crank", "stroke")/2, math.radians(parameter("crank", "pin_lead"))
    out, high = -SIZE["crankpin"]/2*math.sin(lead), throw + SIZE["crankpin"]/2*math.cos(lead)
    return {name: [(x*s, y, z) for x, y, z in places for s in (1, -1)] for name, places in {
        "pin": [(offset, out, high)], "inside": [(offset, 0, throw + rise)], "far": [(feed, 0, -journal)], "near": [(feed, 0, journal)], "wall": [(23.5, 0, 11)]}.items()}


MOUTHS = _mouths()
