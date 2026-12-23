#!/usr/bin/env python3
"""Run every check this repository has, as one command.

    python3 tools/delivery/run_checks.py
    python3 tools/delivery/run_checks.py --json
    python3 tools/delivery/run_checks.py --list

A check whose tool is not installed is reported as "not run" and counts as a
failure: a check that did not run has shown nothing.

Exit codes: 0 every check ran and passed; 1 otherwise.
"""
import argparse
import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PY = sys.executable

# name, command, folder to run in, Python modules it needs, programs it needs
CHECKS = [
    ("interface tests", [PY, "-m", "unittest", "discover", "tools/interface"], ".", [], []),
    ("interface check", [PY, "tools/interface/check_interface.py"], ".", [], []),
    ("parts list tests", [PY, "-m", "unittest", "discover", "tools/bom"], ".", [], []),
    ("requirements tests", [PY, "-m", "unittest", "discover", "tools/requirements"], ".", ["doorstop"], []),
    ("requirements table up to date", [PY, "tools/requirements/matrix.py", "--check"], ".", ["doorstop"], []),
    ("cam library tests", [PY, "-m", "unittest", "discover", "-s", "tests"], "tools/camlobe", ["numpy"], []),
    ("delivery script tests", [PY, "-m", "unittest", "discover", "tools/delivery"], ".", [], []),
    ("workflow tests", ["node", "--test", "tools/delivery/test_workflows.mjs"], ".", [], ["node"]),
]


def run_one(name, command, folder, modules, programs, timeout):
    lacking = [m for m in modules if importlib.util.find_spec(m) is None]
    lacking += [p for p in programs if shutil.which(p) is None]
    shown = " ".join("python3" if part == PY else part for part in command)
    if folder != ".":
        shown = f"(cd {folder} && {shown})"
    if lacking:
        return {"name": name, "command": shown, "state": "not run", "detail": "not installed: " + ", ".join(lacking)}
    try:
        done = subprocess.run(command, cwd=ROOT / folder, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"name": name, "command": shown, "state": "failed", "detail": f"no result after {timeout} s"}
    lines = [l for l in (done.stdout + done.stderr).strip().splitlines() if l.strip()]
    return {"name": name, "command": shown, "state": "passed" if done.returncode == 0 else "failed",
            "detail": " | ".join(lines[-3:])[-400:]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--json", action="store_true", help="print one JSON object")
    parser.add_argument("--list", action="store_true", help="list the checks and stop")
    parser.add_argument("--timeout", type=int, default=600, help="seconds allowed for each check")
    args = parser.parse_args(argv)
    if args.list:
        for name, command, folder, _, _ in CHECKS:
            print(f"{name}: {' '.join('python3' if p == PY else p for p in command)}" + ("" if folder == "." else f"  (in {folder})"))
        return 0
    results = [run_one(*check, args.timeout) for check in CHECKS]
    failed = [r["name"] for r in results if r["state"] != "passed"]
    if args.json:
        print(json.dumps({"passed": not failed, "failed": failed, "checks": results}))
    else:
        for r in results:
            print(f"{r['state']:8}  {r['name']}: {r['detail']}")
        print("\n" + ("Every check passed." if not failed else f"{len(failed)} of {len(results)} did not pass: " + ", ".join(failed)))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
