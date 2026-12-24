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
