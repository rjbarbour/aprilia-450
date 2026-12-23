"""Where the model's scripts find things, so that no script holds a path of its own.

    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    import paths

PROJECT   the design's files: model/source, or the folder named in ENGINE_PROJECT
SCRATCH   working files, not committed: model/scratch, or the folder named in ENGINE_SCRATCH
cad()     the 3D Builds command, named in ENGINE_CAD. model/README.md says how to make one
"""
import os
import pathlib
import subprocess
import tempfile

MODEL = pathlib.Path(__file__).resolve().parent
REPO = MODEL.parent
GENERATORS = MODEL / "generators"
PROJECT = pathlib.Path(os.environ.get("ENGINE_PROJECT") or MODEL / "source").resolve()
SCRATCH = pathlib.Path(os.environ.get("ENGINE_SCRATCH") or MODEL / "scratch").resolve()
SCRATCH.mkdir(parents=True, exist_ok=True)


def cad(*arguments):
    """Run the 3D Builds command. Returns what it printed, then its full list of bodies, of which it prints only the first 60.

    Each run has a temporary folder of its own: the command writes that list to a fixed name in it, so runs that
    share a folder can read each other's.
    """
    command = os.environ.get("ENGINE_CAD")
    if not command:
        raise SystemExit("Set ENGINE_CAD to the 3D Builds command: see 'Set up the build tool' in model/README.md")
    with tempfile.TemporaryDirectory() as folder:
        run = subprocess.run([command, *map(str, arguments)], capture_output=True, text=True, env={**os.environ, "TMPDIR": folder})
        listed = pathlib.Path(folder) / "bodies.txt"
        return run.stdout + run.stderr + (listed.read_text(encoding="utf-8") if listed.exists() else "")
