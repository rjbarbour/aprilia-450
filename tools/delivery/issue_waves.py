#!/usr/bin/env python3
"""Order the open issues by their "blocked by" links, or check one issue before work starts.

    python3 tools/delivery/issue_waves.py              # every open issue, in waves
    python3 tools/delivery/issue_waves.py --json
    python3 tools/delivery/issue_waves.py --numbers    # issue numbers only, for a workflow
    python3 tools/delivery/issue_waves.py --issue 35   # can this one start?

Wave 1 holds the issues with no open blocker. Wave 2 holds those that wait only
for wave 1, and so on. Issues that block each other in a ring are listed apart.
It reads GitHub and changes nothing.

Exit codes: 0 read (with --issue: the issue can start); 1 with --issue: it
cannot start yet; 2 GitHub could not be read.
"""
import argparse
import json
import re
import sys

import ghapi

STATUSES = ("shaping", "ready", "in progress", "review")
SECTIONS = ("Outcome", "Scope", "Acceptance", "Coordination")
# Only one writer can save to the live 3D model at a time (CONTEXT.md, model/README.md).
ONE_AT_A_TIME = "area: model"
# A section starts with a heading ("## Outcome") or a bold lead ("**Outcome**: ..."); issues here use both.
HEADING = re.compile(r"^(?:#{1,6}\s+|\*\*)([A-Za-z][A-Za-z ]*)", re.M)


def status_of(issue):
    found = [l["name"][8:] for l in issue.get("labels", []) if l["name"].startswith("status: ")]
    return found[0] if len(found) == 1 else None


def waves(blocked_by):
    """Layer the issues. `blocked_by` maps each open issue to the open issues it waits for.

    Returns (waves, ring): a list of sorted lists, and the sorted issues left in a ring.
    A blocker that is not itself a key is closed or outside the list, and is ignored.
    """
    waiting = {n: {b for b in bs if b in blocked_by and b != n} for n, bs in blocked_by.items()}
    layers = []
    while waiting:
        free = sorted(n for n, bs in waiting.items() if not bs)
        if not free:
            return layers, sorted(waiting)
        layers.append(free)
        for n in free:
            del waiting[n]
        for bs in waiting.values():
            bs.difference_update(free)
    return layers, []


def sections_missing(body):
    """Headings an issue must have before work starts (AGENTS.md: outcome, scope, acceptance, coordination)."""
    heads = {m.group(1).strip().lower() for m in HEADING.finditer(body or "")}
    return [s for s in SECTIONS if not any(h.startswith(s.lower()) for h in heads)]


def can_start(issue, open_blockers):
    """The rules a program can check before an issue is taken into work. Returns a list of {name, ok, detail}."""
    rules = []

    def rule(name, ok, detail):
        rules.append({"name": name, "ok": bool(ok), "detail": detail})

    rule("open issue", issue["state"] == "open" and "pull_request" not in issue, issue["state"])
    status = status_of(issue)
    rule("admitted as ready", status in ("ready", "in progress"),
         f"status: {status}" if status else "no single status label")
    rule("nothing open blocks it", not open_blockers,
         "none" if not open_blockers else "waits for " + ", ".join(f"#{n}" for n in sorted(open_blockers)))
    missing = sections_missing(issue.get("body"))
    rule("outcome, scope, acceptance, coordination", not missing,
         "all present" if not missing else "missing: " + ", ".join(missing))
    return rules


def read_all():
    repo = "repos/{owner}/{repo}"
    issues = [i for i in ghapi.pages(f"{repo}/issues?state=open") if "pull_request" not in i]
    blocked = {}
    for issue in issues:
        number = issue["number"]
        if (issue.get("issue_dependencies_summary") or {}).get("blocked_by", 1) == 0:
            blocked[number] = set()
            continue
        links = ghapi.pages(f"{repo}/issues/{number}/dependencies/blocked_by")
        blocked[number] = {l["number"] for l in links if l.get("state") == "open"}
    return issues, blocked


def summary(issues, blocked):
    layers, ring = waves(blocked)
    return {
        "waves": layers,
        "ring": ring,
        "issues": {
            str(i["number"]): {
                "title": i["title"],
                "status": status_of(i),
                "waits_for": sorted(b for b in blocked[i["number"]] if b in blocked),
                "one_at_a_time": any(l["name"] == ONE_AT_A_TIME for l in i.get("labels", [])),
            }
            for i in issues
        },
    }


def numbers(result):
    """The same answer as numbers only, short enough to be copied without error by a workflow step."""
    items = result["issues"]
    first = result["waves"][0] if result["waves"] else []
    return {
        "first_wave": first,
        "later_waves": result["waves"][1:],
        "ring": result["ring"],
        "underway": sorted(int(n) for n, i in items.items() if i["status"] in ("in progress", "review")),
        "one_at_a_time": sorted(int(n) for n, i in items.items() if i["one_at_a_time"]),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--issue", type=int, help="check whether this one issue can start")
    parser.add_argument("--json", action="store_true", help="print one JSON object")
    parser.add_argument("--numbers", action="store_true", help="print the waves as issue numbers only, as JSON")
    args = parser.parse_args(argv)
    try:
        if args.issue:
            repo = "repos/{owner}/{repo}"
            issue = ghapi.call(f"{repo}/issues/{args.issue}")
            links = ghapi.pages(f"{repo}/issues/{args.issue}/dependencies/blocked_by")
            rules = can_start(issue, {l["number"] for l in links if l.get("state") == "open"})
            result = {"issue": args.issue, "title": issue["title"], "status": status_of(issue),
                      "labels": [l["name"] for l in issue.get("labels", [])],
                      "passed": all(r["ok"] for r in rules),
                      "failed": [r["name"] for r in rules if not r["ok"]], "rules": rules}
        else:
            result = summary(*read_all())
    except ghapi.GhError as error:
        print(json.dumps({"error": str(error)}) if args.json or args.numbers else f"Could not finish: {error}",
              file=sys.stdout if args.json or args.numbers else sys.stderr)
        return 2
    if args.numbers and not args.issue:
        print(json.dumps(numbers(result)))
    elif args.json:
        print(json.dumps(result))
    elif args.issue:
        for r in result["rules"]:
            print(f"{'pass' if r['ok'] else 'FAIL'}  {r['name']}: {r['detail']}")
        print(f"\n#{args.issue} " + ("can start" if result["passed"] else "cannot start yet"))
    else:
        for index, layer in enumerate(result["waves"], 1):
            print(f"Wave {index}" + (" (nothing open blocks these)" if index == 1 else ""))
            for number in layer:
                item = result["issues"][str(number)]
                notes = [f"status: {item['status']}"]
                if item["waits_for"]:
                    notes.append("after " + ", ".join(f"#{n}" for n in item["waits_for"]))
                if item["one_at_a_time"]:
                    notes.append("changes the model: one at a time")
                print(f"  #{number} {item['title']} ({'; '.join(notes)})")
        if result["ring"]:
            print("Blocking each other in a ring: " + ", ".join(f"#{n}" for n in result["ring"]))
    return 0 if not args.issue or result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
