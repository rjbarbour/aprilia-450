"""Where the scan scripts read and write. The scans are third-party material, so
both the inputs and everything derived from them stay under sources/, which git ignores."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = HERE.parents[1] / 'sources'
POINTS = SOURCES / 'engine-scan' / 'Points2.igs'
CLOUD = SOURCES / 'engine-scan' / 'Engine.igs'
FRAME = SOURCES / 'frame-scan' / 'SXV Frame.stl'
OUT = SOURCES / 'scan-output'


def need(path):
    """Return path, or stop with a message saying which file is missing."""
    if not path.is_file():
        sys.exit(f'missing {path}\nSee tools/scan/README.md.')
    return path


def out(name):
    OUT.mkdir(parents=True, exist_ok=True)
    return OUT / name
