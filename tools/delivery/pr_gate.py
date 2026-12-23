#!/usr/bin/env python3
"""Merge gate for one pull request, and the merge itself.

Checks every merge rule in AGENTS.md that a program can check. With --merge it
merges only if every rule passes, and only the commit it judged.

    python3 tools/delivery/pr_gate.py 97
    python3 tools/delivery/pr_gate.py 97 --json
    python3 tools/delivery/pr_gate.py 97 --merge
    python3 tools/delivery/pr_gate.py 97 --delete-branch

Exit codes: 0 every rule passes (and the merge, if asked for, was made);
1 a rule fails; 2 the pull request could not be read or the merge failed.
"""
import argparse
import fnmatch
import json
import re
import sys

import ghapi

CODEX = "chatgpt-codex-connector[bot]"
STATE = re.compile(r"<!-- codex-review-state:v1 (\{.*?\}) -->", re.S)
BRANCH = re.compile(r"^[a-z0-9][a-z0-9-]*/(\d+)-[a-z0-9][a-z0-9-]*$")
# AGENTS.md, Code Review Rules 1 and 8.
THIRD_PARTY = ("sources/*", "*.pdf", "*.igs", "*.stl")
TRACKER_FILES = {"project.md", "plan.md", "roadmap.md", "item-backlog.md", "backlog.md"}
GOOD_CHECK = {"success", "neutral", "skipped"}
INTEGRATION_BRANCH = "main"


def codex_state(comments):
    """The newest review state Codex itself has posted, or None. A copy posted by anyone else is ignored."""
    for comment in reversed(comments):
        user = comment.get("user") or {}
        if user.get("login") != CODEX or user.get("type") != "Bot":
            continue
        found = STATE.search(comment.get("body") or "")
        if not found:
            continue
        try:
            return json.loads(found.group(1)).get("code_review") or {}
        except json.JSONDecodeError:
            return None
    return None


def judge(data):
    """Apply the rules to what was read from GitHub. Returns a list of {name, ok, detail}."""
    pr, issue = data["pr"], data.get("issue")
    head = pr["head"]["sha"]
    rules = []

    def rule(name, ok, detail):
        rules.append({"name": name, "ok": bool(ok), "detail": detail})

    rule("open", pr["state"] == "open" and not pr.get("merged"),
         "open" if pr["state"] == "open" else "already merged" if pr.get("merged") else "closed")
    rule("not a draft", not pr.get("draft"), "draft" if pr.get("draft") else "ready for review")
    base = pr["base"]["ref"]
    rule("into main", base == INTEGRATION_BRANCH, f"base is {base}")

    branch = pr["head"]["ref"]
    form = BRANCH.match(branch)
    rule("branch names one issue", form, branch if form else f"{branch} is not executor/number-goal")

    if not form:
        rule("issue in review", False, "no issue number in the branch name")
    elif issue is None:
        rule("issue in review", False, f"issue #{form.group(1)} could not be read")
    else:
        labels = sorted(l["name"] for l in issue.get("labels", []) if l["name"].startswith("status:"))
        ok = issue["state"] == "open" and "pull_request" not in issue and labels == ["status: review"]
        rule("issue in review", ok, f"#{issue['number']} is {issue['state']}, labelled {', '.join(labels) or 'no status'}")

    mergeable = pr.get("mergeable")
    state = pr.get("mergeable_state") or "unknown"
    if mergeable is None:
        rule("no conflict with main", False, "GitHub has not worked this out yet; run the gate again")
    else:
        rule("no conflict with main", mergeable and state != "dirty", f"mergeable state: {state}")

    review = codex_state(data["comments"])
    if not review:
        rule("Codex review of this commit", False, "no Codex review summary on the pull request")
        rule("no open Codex finding", False, "no Codex review summary on the pull request")
    else:
        seen = review.get("commit_sha") or ""
        done = review.get("status") == "completed"
        if not done:
            detail = f"review is {review.get('status') or 'not started'}"
        elif seen != head:
            detail = f"review was of {seen[:8]}, the head is {head[:8]}; ask for a new one with a comment '@codex review'"
        else:
            detail = f"completed on {head[:8]}"
        rule("Codex review of this commit", done and seen == head, detail)
        unresolved = review.get("has_unresolved_findings")
        rule("no open Codex finding", unresolved is False,
             "none" if unresolved is False else "Codex reports a finding not yet resolved")

    bad = [f"{run['name']}: {run.get('conclusion') or run.get('status')}" for run in data["check_runs"]
           if run.get("status") != "completed" or run.get("conclusion") not in GOOD_CHECK]
    rule("checks on this commit", not bad,
         "; ".join(bad) if bad else f"{len(data['check_runs'])} check runs, none failing or unfinished")

    names = [f["filename"] for f in data["files"] if f.get("status") != "removed"]
    third = [n for n in names if any(fnmatch.fnmatch(n, p) for p in THIRD_PARTY)]
    rule("no third-party material", not third, ", ".join(third) if third else "none among the changed files")
    tracker = [n for n in names if n.rsplit("/", 1)[-1].lower() in TRACKER_FILES]
    rule("no plan or backlog file", not tracker, ", ".join(tracker) if tracker else "none among the changed files")
    return rules


def read(number):
    """Read everything the rules need. One pull request, its issue, comments, check runs and files."""
    repo = "repos/{owner}/{repo}"
    pr = ghapi.call(f"{repo}/pulls/{number}")
    form = BRANCH.match(pr["head"]["ref"])
    issue = None
    if form:
        try:
            issue = ghapi.call(f"{repo}/issues/{form.group(1)}")
        except ghapi.GhError:
            issue = None
    return {
        "pr": pr,
        "issue": issue,
        "comments": ghapi.pages(f"{repo}/issues/{number}/comments"),
        "check_runs": ghapi.pages(f"{repo}/commits/{pr['head']['sha']}/check-runs"),
        "files": ghapi.pages(f"{repo}/pulls/{number}/files"),
    }


def report(number, data, rules):
    form = BRANCH.match(data["pr"]["head"]["ref"])
    return {
        "pull_request": number,
        "head": data["pr"]["head"]["sha"],
        "branch": data["pr"]["head"]["ref"],
        "issue": int(form.group(1)) if form else None,
        "passed": all(r["ok"] for r in rules),
        "failed": [r["name"] for r in rules if not r["ok"]],
        "rules": rules,
    }


def merge(result):
    """Squash-merge the judged commit. GitHub refuses if the head has moved since the gate read it."""
    repo = "repos/{owner}/{repo}"
    number = result["pull_request"]
    ghapi.call(f"{repo}/pulls/{number}/merge", "PUT", {"merge_method": "squash", "sha": result["head"]})
    after = ghapi.call(f"{repo}/pulls/{number}")
    if not after.get("merged"):
        raise ghapi.GhError(f"pull request #{number} does not show as merged")
    return after.get("merge_commit_sha")


def delete_branch(number):
    """Delete the branch of a merged pull request. Refuses if it is not merged or the branch has moved."""
    repo = "repos/{owner}/{repo}"
    pr = ghapi.call(f"{repo}/pulls/{number}")
    branch = pr["head"]["ref"]
    if not pr.get("merged"):
        return False, f"#{number} is not merged; {branch} kept"
    if pr["head"]["repo"]["full_name"] != pr["base"]["repo"]["full_name"]:
        return False, f"{branch} is on a fork; kept"
    try:
        now = ghapi.call(f"{repo}/git/ref/heads/{branch}")["object"]["sha"]
    except ghapi.GhError:
        return True, f"{branch} is already gone"
    if now != pr["head"]["sha"]:
        return False, f"{branch} has commits after the merge; kept"
    ghapi.call(f"{repo}/git/refs/heads/{branch}", "DELETE")
    return True, f"{branch} deleted"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("number", type=int, help="pull request number")
    parser.add_argument("--json", action="store_true", help="print one JSON object")
    parser.add_argument("--merge", action="store_true", help="squash-merge if every rule passes")
    parser.add_argument("--delete-branch", action="store_true", help="delete the branch of a merged pull request")
    args = parser.parse_args(argv)
    try:
        if args.delete_branch:
            ok, detail = delete_branch(args.number)
            print(json.dumps({"pull_request": args.number, "deleted": ok, "detail": detail}) if args.json else detail)
            return 0 if ok else 1
        data = read(args.number)
        result = report(args.number, data, judge(data))
        if args.merge and result["passed"]:
            result["merge_commit"] = merge(result)
            result["merged"] = True
        elif args.merge:
            result["merged"] = False
    except ghapi.GhError as error:
        print(json.dumps({"pull_request": args.number, "error": str(error)}) if args.json else f"Could not finish: {error}",
              file=sys.stdout if args.json else sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result))
    else:
        for r in result["rules"]:
            print(f"{'pass' if r['ok'] else 'FAIL'}  {r['name']}: {r['detail']}")
        print(f"\nPull request #{args.number}: " + ("every rule passes" if result["passed"]
              else "not ready to merge (" + ", ".join(result["failed"]) + ")"))
        if result.get("merged"):
            print(f"Merged as {result['merge_commit'][:8]}.")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
