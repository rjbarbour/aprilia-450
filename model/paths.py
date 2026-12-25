"""Where the model's scripts find things, so that no script holds a path of its own.

    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    import paths

PROJECT   the design's files: model/source, or the folder named in ENGINE_PROJECT
SCRATCH   working files, not committed: model/scratch, or the folder named in ENGINE_SCRATCH
cad()     the 3D Builds command, named in ENGINE_CAD. model/README.md says how to make one
probe()   the same command, asked for distances. Both stop the script when the command fails
"""
import os
import pathlib
import re
import subprocess
import tempfile

MODEL = pathlib.Path(__file__).resolve().parent
REPO = MODEL.parent
GENERATORS = MODEL / "generators"
PROJECT = pathlib.Path(os.environ.get("ENGINE_PROJECT") or MODEL / "source").resolve()
SCRATCH = pathlib.Path(os.environ.get("ENGINE_SCRATCH") or MODEL / "scratch").resolve()
SCRATCH.mkdir(parents=True, exist_ok=True)


def scratch(name):
    """The path of a working file, as text."""
    return str(SCRATCH / name)


def with_unit(before, argument):
    """The command asks for a unit on every pose. Our scripts give joint angles as bare numbers, so those get deg, and a lift gets mm."""
    if before == "--pose" and re.fullmatch(r"[^=]+=-?[\d.]+(e-?\d+)?", argument):
        return argument + ("mm" if argument.split("=")[0].endswith("lift") else "deg")
    return argument


def cad(*arguments):
    """Run the 3D Builds command. Returns what it printed, then its full list of bodies, of which it prints only the first 60.

    Each run has a temporary folder of its own: the command writes that list to a fixed name in it, so runs that
    share a folder can read each other's. Parts that overlap make the command fail but are still measured, so they
    are returned. Any other failure stops the script.
    """
    command = os.environ.get("ENGINE_CAD")
    if not command:
        raise SystemExit("Set ENGINE_CAD to the 3D Builds command: see 'Set up the build tool' in model/README.md")
    words = [str(a) for a in arguments]
    words = [with_unit(before, word) for before, word in zip(["", *words], words)]
    with tempfile.TemporaryDirectory() as folder:
        run = subprocess.run([command, *words], capture_output=True, text=True, env={**os.environ, "TMPDIR": folder})
        listed = pathlib.Path(folder) / "bodies.txt"
        printed = run.stdout + run.stderr + (listed.read_text(encoding="utf-8") if listed.exists() else "")
    if run.returncode and not re.search(r"^OVERLAP ", printed, re.M) or re.search(r"^ERROR ", printed, re.M):
        raise SystemExit(f"the 3D Builds command failed (exit {run.returncode}): {(run.stdout + run.stderr)[-1500:]}")
    return printed


def probe(points, *arguments, of=None):
    """Have the command measure the distance from each point (or along each ray) in the file points to the nearest metal,
    of the bodies named in of or of everything built. Returns the path of the distances.

    A run that fails would leave the last run's distances in place, so the old file goes first and the script stops if
    no new one appears.
    """
    distances = pathlib.Path(f"{points}.out")
    distances.unlink(missing_ok=True)
    printed = cad(*arguments, "--probe", f"{of}:{points}" if of else points)
    if not distances.exists():
        raise SystemExit(f"the 3D Builds command wrote no distances: {printed[-1500:]}")
    return str(distances)
