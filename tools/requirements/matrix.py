#!/usr/bin/env python3
"""Write requirements/matrix.md: each requirement, its evidence for each engine, and the gaps.

    python3 tools/requirements/matrix.py           write the table
    python3 tools/requirements/matrix.py --check   write nothing; fail if the table is out of date

Doorstop reads the records and checks the links between them. This script adds the
summary. See requirements/README.md.
"""
import argparse
import logging
import os
import pathlib
import re
import sys

import doorstop

ROOT = pathlib.Path(__file__).resolve().parents[2]
ENGINES = ["modified original", "custom"]
RESULTS = {"supports": "supports it", "partial": "partly supports it", "against": "counts against it",
           "unclear": "cannot be judged yet"}
STATUSES = {"measured", "documented", "calculated", "recalled", "assumed"}
GAP = "no links from child document"   # a requirement with no evidence: reported in the table


class Problem(Exception):
    """The records are incomplete, or need a person to look at them again."""


def load(root):
    """The requirements and evidence, once Doorstop finds nothing wrong with them."""
    logging.disable(logging.CRITICAL)
    previous = os.getcwd()
    os.chdir(root)   # Doorstop looks for its documents and references below this folder
    try:
        tree = doorstop.build(root=str(root))
        faults = [str(issue) for issue in tree.issues
                  if GAP not in str(issue) and not isinstance(issue, doorstop.DoorstopInfo)]
        needs = sorted(tree.find_document("REQ"), key=lambda item: item.uid)
        evidence = sorted(tree.find_document("EVD"), key=lambda item: item.uid)
    except doorstop.DoorstopError as error:
        raise Problem(str(error)) from None
    finally:
        os.chdir(previous)
    for item in needs:
        if not text(item, "gap"):
            faults.append(f"{item.uid}: gap is empty")
    for item in evidence:
        for name, allowed in (("engine", ENGINES), ("result", RESULTS), ("status", STATUSES)):
            if text(item, name) not in allowed:
                faults.append(f"{item.uid}: {name} should be one of {', '.join(sorted(allowed))}")
        if not text(item, "source"):
            faults.append(f"{item.uid}: source is empty")
        if not item.links:
            faults.append(f"{item.uid}: linked to no requirement")
    if faults:
        raise Problem("\n  ".join(["the records need attention:", *faults]))
    return needs, evidence


def text(item, name):
    return str(item.get(name) or "").strip()


def verdict(found):
    """One phrase for a cell. Nothing here can say that a requirement is met."""
    results = {text(item, "result") for item in found}
    if not found:
        return "**No evidence**"
    if "against" in results:
        return "Evidence against" if results == {"against"} else "Mixed: some against"
    if "partial" in results:
        return "Partial"
    return "Unclear" if "unclear" in results else "Supported so far"


def cell(value):
    return " ".join(str(value).split()).replace("|", "\\|")


def link(source):
    if source.startswith("https://"):
        number = re.search(r"/(?:issues|pull)/(\d+)", source)
        return f"[#{number[1]}]({source})" if number else f"[source]({source})"
    return f"[`{source}`](../{source})"


def snapshot_version(root):
    found = re.search(r"design at version `([^`]+)`",
                      (root / "model/README.md").read_text(encoding="utf-8"))
    if not found:
        raise Problem("model/README.md does not give the snapshot's version")
    return found[1]


def render(needs, evidence, snapshot):
    linked = {(need.uid, engine): [item for item in evidence if need.uid in item.links
                                   and text(item, "engine") == engine]
              for need in needs for engine in ENGINES}
    lines = ["# Requirements and their evidence", "",
             "Written by `python3 tools/requirements/matrix.py` from the records beside it. Do not edit "
             "it by hand; [`README.md`](README.md) says how to change it.", "",
             "Nothing here has been built or tested. No entry means that a requirement is met: the best "
             "one says only that every result so far supports it.", "",
             "## Summary", "",
             "| | Requirement | Modified original | Custom engine |", "|---|---|---|---|"]
    for need in needs:
        lines.append("| " + " | ".join([str(need.uid), cell(need.header),
                                        *(verdict(linked[need.uid, e]) for e in ENGINES)]) + " |")
    lines += ["", "## No evidence yet", ""]
    for engine in ENGINES:
        missing = [cell(need.header) for need in needs if not linked[need.uid, engine]]
        lines.append(f"- **{engine.capitalize()}**, {len(missing)} of {len(needs)}: "
                     f"{'; '.join(missing) or 'none'}.")
    lines += ["", "## Each requirement"]
    for need in needs:
        lines += ["", f"### {need.uid} {cell(need.header)}", "",
                  f"> {cell(need.text)}", "",
                  "Quoted from [`INTENT.md`](../INTENT.md).", ""]
        found = [item for engine in ENGINES for item in linked[need.uid, engine]]
        if found:
            lines += ["| | Engine | Evidence | Result | Status | Source |", "|---|---|---|---|---|---|"]
        for item in found:
            version = text(item, "version")
            note = "" if version in ("", snapshot) else f" Taken on model version `{version}`."
            lines.append("| " + " | ".join([
                str(item.uid), text(item, "engine").capitalize(),
                f"**{cell(item.header)}.** {cell(item.text)}{note}",
                RESULTS[text(item, "result")].capitalize(), text(item, "status").capitalize(),
                ", ".join(map(link, text(item, "source").split()))]) + " |")
        if found:
            lines.append("")
        lines.append(f"**Still needed:** {cell(text(need, 'gap'))}")
    lines += ["", f"`model/README.md` gives the model as version `{snapshot}`, with any exceptions. Evidence "
              "taken on another version says so, and may not describe what is there now.", ""]
    return "\n".join(lines)


def main(arguments=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="fail if the table is out of date")
    options = parser.parse_args(arguments)
    target = root / "requirements/matrix.md"
    try:
        needs, evidence = load(root)
        table = render(needs, evidence, snapshot_version(root))
    except (Problem, OSError) as problem:
        print(f"Cannot write the table: {problem}", file=sys.stderr)
        return 1
    if options.check:
        if not target.exists() or target.read_text(encoding="utf-8") != table:
            print("requirements/matrix.md is out of date. Run python3 tools/requirements/matrix.py",
                  file=sys.stderr)
            return 1
        print("requirements/matrix.md is up to date")
    else:
        target.write_text(table, encoding="utf-8")
        print("wrote requirements/matrix.md")
    print(f"{len(needs)} requirements, {len(evidence)} pieces of evidence")
    return 0


if __name__ == "__main__":
    sys.exit(main())
