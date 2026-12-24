"""The engine's sizes for these scripts, read from the model, so that no script holds a copy of its own. Lengths in mm.

SIZE is model/shared.json. parameter("crank", "plug_y") is a parameter of model/source/crank.part.txt.
"""
import json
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
