#!/usr/bin/env python3
"""Set an issue's status the way AGENTS.md requires: the label, GitHub's own status, and the coordination lines.

    python3 tools/delivery/issue_status.py 35 "in progress" --branch claude/35-refactor
    python3 tools/delivery/issue_status.py 35 review --pr 104 --next "review, then merge"
    python3 tools/delivery/issue_status.py 35 done --next "none; merged"

A status is one of: shaping, ready, "in progress", review, done. "done" closes
the issue and leaves its last label, as closed issues here have. The label is
the authority; GitHub's own status is set to match so the Project views agree.

Exit codes: 0 set; 1 refused; 2 GitHub could not be read or written.
"""
import argparse
import json
import re
import sys

import ghapi

# AGENTS.md, Delivery authority.
GITHUB_STATUS = {"shaping": "Backlog", "ready": "Todo", "in progress": "In progress", "review": "In review"}
LINES = {"branch": "Branch", "pr": "Pull request", "next": "Next action", "blocker": "Blocker"}


ANCHOR = re.compile(r"^(?:#{1,6}\s+Coordination\s*|\*\*Coordination\*\*.*)$", re.M)
NEXT_SECTION = re.compile(r"^(?:#{1,6}\s|\*\*[A-Za-z]|---\s*$)", re.M)


def with_line(body, name, value):
    """Replace one line of the Coordination list, or add it to the end of that section.

    The section starts at a "Coordination" heading or a bold "**Coordination**" lead,
    and runs to the next section or the footer rule. Without one, a section is added
    before the footer.
    """
    line = f"- {name}: {value}"
    pattern = re.compile(rf"^- {re.escape(name)}:.*$", re.M)
    if pattern.search(body):
        return pattern.sub(lambda _: line, body, count=1)
    anchor = ANCHOR.search(body)
    if anchor:
        stop = NEXT_SECTION.search(body, anchor.end())
        cut = stop.start() if stop else len(body)
        gap = "\n" if body[anchor.end():cut].strip().startswith("- ") else "\n\n"
        tail = "\n" + body[cut:] if stop else ""
        return body[:cut].rstrip("\n") + f"{gap}{line}\n" + tail
    footer = re.search(r"^---\s*$", body, re.M)
    cut = footer.start() if footer else len(body)
    tail = "\n" + body[cut:] if footer else ""
    return body[:cut].rstrip("\n") + f"\n\n## Coordination\n\n{line}\n" + tail


def new_labels(labels, status):
    kept = [l for l in labels if not l.startswith("status: ")]
    return sorted(kept + [f"status: {status}"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("number", type=int)
    parser.add_argument("status", choices=[*GITHUB_STATUS, "done"])
    parser.add_argument("--branch", help="branch name, for the Coordination list")
    parser.add_argument("--pr", type=int, help="pull request number, for the Coordination list")
    parser.add_argument("--next", help="next action, for the Coordination list")
    parser.add_argument("--blocker", help="blocker, for the Coordination list")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    repo = "repos/{owner}/{repo}"
    try:
        issue = ghapi.call(f"{repo}/issues/{args.number}")
        if "pull_request" in issue:
            raise ValueError(f"#{args.number} is a pull request, not an issue")
        body = issue.get("body") or ""
        if args.branch:
            body = with_line(body, LINES["branch"], f"`{args.branch}`")
        if args.pr:
            body = with_line(body, LINES["pr"], f"#{args.pr}")
        if args.blocker:
            body = with_line(body, LINES["blocker"], args.blocker)
        if args.next:
            body = with_line(body, LINES["next"], args.next)
        fields = {}
        if body != (issue.get("body") or ""):
            fields["body"] = body
        if args.status == "done":
            fields["state"] = "closed"
        else:
            if issue["state"] != "open":
                raise ValueError(f"#{args.number} is closed; reopen it before giving it a status")
            fields["labels"] = new_labels([l["name"] for l in issue.get("labels", [])], args.status)
            fields["status"] = GITHUB_STATUS[args.status]
        ghapi.call(f"{repo}/issues/{args.number}", "PATCH", fields)
        after = ghapi.call(f"{repo}/issues/{args.number}")
        labels = sorted(l["name"] for l in after.get("labels", []) if l["name"].startswith("status: "))
        ok = after["state"] == "closed" if args.status == "done" else labels == [f"status: {args.status}"]
        result = {"issue": args.number, "status": args.status, "set": ok, "state": after["state"], "labels": labels}
    except ValueError as error:
        print(json.dumps({"issue": args.number, "set": False, "error": str(error)}) if args.json else f"Refused: {error}")
        return 1
    except ghapi.GhError as error:
        print(json.dumps({"issue": args.number, "set": False, "error": str(error)}) if args.json
              else f"Could not finish: {error}", file=sys.stdout if args.json else sys.stderr)
        return 2
    print(json.dumps(result) if args.json else
          f"#{args.number}: {'closed' if args.status == 'done' else 'status: ' + args.status}"
          + ("" if ok else " NOT confirmed by GitHub"))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
