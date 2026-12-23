#!/usr/bin/env python3
"""Run the repository's checks and report the result as one JSON object, for a workflow step.

    python3 tools/delivery/run_checks.py --json
    python3 tools/delivery/run_checks.py --ref pull/113/head --expect COMMIT --json
    python3 tools/delivery/run_checks.py --ref main --contains COMMIT --json

The checks themselves are listed in tools/checks.sh and nowhere else; this runs
that file. With --ref it first fetches that ref from origin and checks it out
detached, and stops without running anything if the fetch or the checkout
fails, if the tree has uncommitted changes, or if the commit is not the one
expected. The answer names the commit that was checked.

Exit codes: 0 every check passed; 1 a check failed; 2 the checks were not run.
"""
import argparse
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
CHECKS = "tools/checks.sh"


class NotRun(RuntimeError):
    """The checks could not be started on the commit asked for."""


def git(*words):
    done = subprocess.run(["git", *words], cwd=ROOT, capture_output=True, text=True)
    if done.returncode != 0:
        raise NotRun(f"git {' '.join(words)}: {(done.stderr or done.stdout).strip()[-300:]}")
    return done.stdout.strip()


def prepare(ref, expect=None, contains=None, git=git):
    """Check out the commit to be checked and return its hash. Raises NotRun; never falls back to what is there."""
    if ref:
        if git("status", "--porcelain", "--untracked-files=no"):
            raise NotRun("the working tree has uncommitted changes; commit or discard them first")
        git("fetch", "origin", ref)
        git("checkout", "--detach", "FETCH_HEAD")
    commit = git("rev-parse", "HEAD")
    if expect and commit != expect:
        raise NotRun(f"{ref or 'HEAD'} is at {commit[:8]}, not the expected {expect[:8]}")
    if contains:
        try:
            git("merge-base", "--is-ancestor", contains, "HEAD")
        except NotRun as error:
            raise NotRun(f"{ref or 'HEAD'} ({commit[:8]}) does not contain {contains[:8]}") from error
    return commit


def failed_checks(output):
    """The lines tools/checks.sh prints under "FAILED:"."""
    lines = output.splitlines()
    if "FAILED:" not in lines:
        return []
    return [line.strip() for line in lines[lines.index("FAILED:") + 1:] if line.startswith("  ") and line.strip()]


def run(timeout):
    try:
        done = subprocess.run(["bash", CHECKS], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as error:
        raise NotRun(f"{CHECKS} gave no result in {timeout} s") from error
    output = done.stdout + "\n" + done.stderr
    failed = failed_checks(output)
    if done.returncode != 0 and not failed:
        failed = [f"{CHECKS} ended with exit code {done.returncode}: " + " | ".join(output.strip().splitlines()[-3:])[-300:]]
    return done.returncode == 0, failed, output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--ref", help="fetch this ref from origin and check it out first, for example pull/113/head or main")
    parser.add_argument("--expect", metavar="COMMIT", help="stop unless the commit checked is exactly this one")
    parser.add_argument("--contains", metavar="COMMIT", help="stop unless the commit checked includes this one")
    parser.add_argument("--json", action="store_true", help="print one JSON object")
    parser.add_argument("--timeout", type=int, default=1800, help="seconds allowed for the checks")
    args = parser.parse_args(argv)
    try:
        commit = prepare(args.ref, args.expect, args.contains)
        passed, failed, output = run(args.timeout)
        if args.ref:
            git("checkout", "--", ".")  # the tree was clean before; put back what the checks rewrote
    except NotRun as error:
        print(json.dumps({"passed": False, "failed": [], "error": str(error)}) if args.json else f"Not run: {error}",
              file=sys.stdout if args.json else sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"commit": commit, "passed": passed, "failed": failed}))
    else:
        print(output.strip())
        print(f"\nChecked commit {commit[:8]}: " + ("every check passed." if passed else "FAILED: " + "; ".join(failed)))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
