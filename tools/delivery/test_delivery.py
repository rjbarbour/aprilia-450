"""Tests for the delivery scripts. None of them calls GitHub: each rule is judged on data built here."""
import copy
import unittest

import issue_status
import issue_waves
import pr_gate
import run_checks

HEAD = "23140da19cd9f9c2af75f2eab1dd05b5612fde16"
OLDER = "1dc0e14aac0000000000000000000000000000aa"


def state_comment(sha=HEAD, status="completed", unresolved=False, login=pr_gate.CODEX, kind="Bot"):
    unresolved_json = {True: "true", False: "false", None: "null"}[unresolved]
    return {
        "user": {"login": login, "type": kind},
        "body": "<!-- codex-pull-request-review-summary -->\n"
                '<!-- codex-review-state:v1 {"code_review":{"commit_sha":"%s","has_any_findings":false,'
                '"has_unresolved_findings":%s,"status":"%s"},"security_review":{"commit_sha":null,'
                '"has_any_findings":null,"has_unresolved_findings":null,"status":null}} -->\n\n<details>...'
                % (sha, unresolved_json, status),
    }


def good():
    """A pull request shaped like #97 was just before it was merged."""
    return {
        "pr": {"state": "open", "merged": False, "draft": False, "mergeable": True, "mergeable_state": "clean",
               "base": {"ref": "main"}, "head": {"ref": "claude/96-ease-deceleration", "sha": HEAD}},
        "issue": {"number": 96, "state": "open", "labels": [{"name": "status: review"}, {"name": "area: tooling"}]},
        "comments": [{"user": {"login": "rjbarbour", "type": "User"}, "body": "@codex review"}, state_comment()],
        "check_runs": [{"name": "Socket Security: Pull Request Alerts", "status": "completed", "conclusion": "success"}],
        "files": [{"filename": "tools/camlobe/src/camlobe/lift.py", "status": "modified"}],
    }


def failed(data):
    return [r["name"] for r in pr_gate.judge(data) if not r["ok"]]


class GateTest(unittest.TestCase):
    def test_a_reviewed_pull_request_passes_every_rule(self):
        self.assertEqual(failed(good()), [])

    def change(self, **edits):
        data = good()
        for path, value in edits.items():
            target = data
            keys = path.split("__")
            for key in keys[:-1]:
                target = target[key]
            target[keys[-1]] = value
        return data

    def test_review_of_an_older_commit_fails(self):
        data = self.change(comments=[state_comment(sha=OLDER)])
        self.assertEqual(failed(data), ["Codex review of this commit"])

    def test_newest_codex_state_wins(self):
        data = self.change(comments=[state_comment(sha=OLDER), state_comment()])
        self.assertEqual(failed(data), [])
        data = self.change(comments=[state_comment(), state_comment(status="in_progress")])
        self.assertEqual(failed(data), ["Codex review of this commit"])

    def test_no_review_fails_both_codex_rules(self):
        data = self.change(comments=[])
        self.assertEqual(failed(data), ["Codex review of this commit", "no open Codex finding"])

    def test_a_state_posted_by_someone_else_is_ignored(self):
        for login, kind in (("rjbarbour", "User"), (pr_gate.CODEX, "User"), ("other[bot]", "Bot")):
            data = self.change(comments=[state_comment(login=login, kind=kind)])
            self.assertIn("Codex review of this commit", failed(data), login)

    def test_unresolved_or_unknown_findings_fail(self):
        for value in (True, None):
            data = self.change(comments=[state_comment(unresolved=value)])
            self.assertEqual(failed(data), ["no open Codex finding"], value)

    def test_state_rules(self):
        self.assertEqual(failed(self.change(pr__draft=True)), ["not a draft"])
        self.assertEqual(failed(self.change(pr__state="closed", pr__merged=True)), ["open"])
        self.assertEqual(failed(self.change(pr__base={"ref": "release"})), ["into main"])
        self.assertEqual(failed(self.change(pr__mergeable=None)), ["no conflict with main"])
        self.assertEqual(failed(self.change(pr__mergeable=False, pr__mergeable_state="dirty")), ["no conflict with main"])

    def test_branch_must_name_one_issue(self):
        data = self.change(pr__head={"ref": "fix-things", "sha": HEAD})
        self.assertEqual(failed(data), ["branch names one issue", "issue in review"])

    def test_issue_must_be_open_and_in_review(self):
        for issue in ({"number": 96, "state": "open", "labels": [{"name": "status: in progress"}]},
                      {"number": 96, "state": "closed", "labels": [{"name": "status: review"}]},
                      {"number": 96, "state": "open", "labels": [{"name": "status: review"}, {"name": "status: ready"}]},
                      {"number": 96, "state": "open", "labels": [{"name": "status: review"}], "pull_request": {}},
                      None):
            self.assertEqual(failed(self.change(issue=issue)), ["issue in review"], issue)

    def test_checks_must_be_finished_and_not_failing(self):
        for run in ({"name": "tests", "status": "in_progress", "conclusion": None},
                    {"name": "tests", "status": "completed", "conclusion": "failure"},
                    {"name": "tests", "status": "completed", "conclusion": "cancelled"}):
            self.assertEqual(failed(self.change(check_runs=[run])), ["checks on this commit"], run)
        self.assertEqual(failed(self.change(check_runs=[])), [])

    def test_third_party_and_tracker_files(self):
        for name in ("sources/manual.txt", "docs/RXV-manual.pdf", "scan/Engine.igs", "frame.stl"):
            data = self.change(files=[{"filename": name, "status": "added"}])
            self.assertEqual(failed(data), ["no third-party material"], name)
        for name in ("PLAN.md", "docs/ROADMAP.md", "Backlog.md", "ITEM-BACKLOG.md", "PROJECT.md"):
            data = self.change(files=[{"filename": name, "status": "added"}])
            self.assertEqual(failed(data), ["no plan or backlog file"], name)
        data = self.change(files=[{"filename": "old.pdf", "status": "removed"}, {"filename": "docs/plan-of-tests.md", "status": "added"}])
        self.assertEqual(failed(data), [])

    def test_report_names_the_judged_commit_and_issue(self):
        data = good()
        result = pr_gate.report(97, data, pr_gate.judge(data))
        self.assertEqual((result["passed"], result["head"], result["issue"], result["failed"]), (True, HEAD, 96, []))

    def test_merge_is_not_tried_when_a_rule_fails(self):
        data = self.change(pr__draft=True)
        calls = []
        original = (pr_gate.read, pr_gate.merge)
        pr_gate.read = lambda number: data
        pr_gate.merge = lambda result: calls.append(result) or "abc"
        try:
            import contextlib, io
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(pr_gate.main(["97", "--merge", "--json"]), 1)
                self.assertEqual(calls, [])
                pr_gate.read = lambda number: good()
                self.assertEqual(pr_gate.main(["97", "--merge", "--json"]), 0)
            self.assertEqual([c["head"] for c in calls], [HEAD])
        finally:
            pr_gate.read, pr_gate.merge = original


class WavesTest(unittest.TestCase):
    def test_layers(self):
        layers, ring = issue_waves.waves({1: set(), 2: {1}, 3: {1, 2}, 4: set(), 5: {3}})
        self.assertEqual((layers, ring), ([[1, 4], [2], [3], [5]], []))

    def test_closed_or_unknown_blockers_do_not_hold_an_issue(self):
        self.assertEqual(issue_waves.waves({7: {99}, 8: {7}}), ([[7], [8]], []))

    def test_ring_is_reported_not_looped_on(self):
        layers, ring = issue_waves.waves({1: set(), 2: {3}, 3: {2}, 4: {2}})
        self.assertEqual((layers, ring), ([[1]], [2, 3, 4]))

    def test_an_issue_blocking_itself_is_ignored(self):
        self.assertEqual(issue_waves.waves({1: {1}}), ([[1]], []))

    def test_both_issue_formats_are_read(self):
        headed = "## Outcome\n\nx\n\n## Scope\n\ny\n\n## Acceptance\n\n- [ ] z\n\n## Coordination\n\n- Branch: none\n"
        bold = "**Outcome**: x\n\n**Scope**: y\n\n**Acceptance criteria**\n- z\n\n**Coordination**: branch none yet.\n"
        self.assertEqual(issue_waves.sections_missing(headed), [])
        self.assertEqual(issue_waves.sections_missing(bold), [])
        self.assertEqual(issue_waves.sections_missing("Apply the findings. No change to geometry."),
                         ["Outcome", "Scope", "Acceptance", "Coordination"])

    def issue(self, status="ready", state="open", body="## Outcome\n## Scope\n## Acceptance\n## Coordination\n"):
        return {"state": state, "body": body, "labels": [{"name": f"status: {status}"}, {"name": "area: tooling"}]}

    def failed(self, issue, blockers=()):
        return [r["name"] for r in issue_waves.can_start(issue, set(blockers)) if not r["ok"]]

    def test_can_start(self):
        self.assertEqual(self.failed(self.issue()), [])
        self.assertEqual(self.failed(self.issue("in progress")), [])
        self.assertEqual(self.failed(self.issue("shaping")), ["admitted as ready"])
        self.assertEqual(self.failed(self.issue("review")), ["admitted as ready"])
        self.assertEqual(self.failed(self.issue(), [33, 34]), ["nothing open blocks it"])
        self.assertEqual(self.failed(self.issue(state="closed")), ["open issue"])
        self.assertEqual(self.failed(self.issue(body="Do the thing.")), ["outcome, scope, acceptance, coordination"])

    def test_numbers(self):
        result = {"waves": [[1, 2], [3]], "ring": [], "issues": {
            "1": {"status": "in progress", "one_at_a_time": False}, "2": {"status": "shaping", "one_at_a_time": True},
            "3": {"status": "review", "one_at_a_time": False}}}
        self.assertEqual(issue_waves.numbers(result), {"first_wave": [1, 2], "later_waves": [[3]], "ring": [],
                                                       "underway": [1, 3], "one_at_a_time": [2]})


class StatusTest(unittest.TestCase):
    BODY = "## Outcome\n\nx\n\n## Coordination\n\n- Branch: none\n- Blocker: none\n\n\n---\n_Generated by Claude Code_\n"

    def test_replaces_a_line_and_adds_a_missing_one(self):
        body = issue_status.with_line(self.BODY, "Branch", "`claude/1-x`")
        body = issue_status.with_line(body, "Pull request", "#9")
        self.assertIn("- Branch: `claude/1-x`\n- Blocker: none\n- Pull request: #9\n\n---\n", body)
        self.assertEqual(body.count("- Branch:"), 1)
        self.assertTrue(body.endswith("---\n_Generated by Claude Code_\n"))

    def test_bold_coordination_keeps_its_sentence(self):
        body = "**Outcome**: a\n\n**Coordination**: branch none yet. Blocker: x.\n\n---\n_G_\n"
        out = issue_status.with_line(body, "Branch", "`c/1-x`")
        self.assertIn("**Coordination**: branch none yet. Blocker: x.\n\n- Branch: `c/1-x`\n\n---\n_G_\n", out)

    def test_adds_the_section_before_the_footer(self):
        out = issue_status.with_line("Plain text.\n\n---\n_G_\n", "Branch", "`c/1-x`")
        self.assertEqual(out, "Plain text.\n\n## Coordination\n\n- Branch: `c/1-x`\n\n---\n_G_\n")

    def test_a_value_with_a_backslash_is_kept_as_written(self):
        out = issue_status.with_line(self.BODY, "Blocker", r"path\1 and \g<0>")
        self.assertIn(r"- Blocker: path\1 and \g<0>", out)

    def test_exactly_one_status_label_is_left(self):
        labels = ["area: tooling", "status: shaping", "status: ready", "engine: custom"]
        self.assertEqual(issue_status.new_labels(labels, "in progress"),
                         ["area: tooling", "engine: custom", "status: in progress"])

    def test_github_status_names_match_agents_md(self):
        self.assertEqual(issue_status.GITHUB_STATUS, {"shaping": "Backlog", "ready": "Todo",
                                                      "in progress": "In progress", "review": "In review"})


class ChecksTest(unittest.TestCase):
    def test_every_check_names_a_file_or_folder_that_exists(self):
        for name, command, folder, _, _ in run_checks.CHECKS:
            self.assertTrue((run_checks.ROOT / folder).is_dir(), name)
            paths = [part for part in command[1:] if "/" in part or part == "tests"]
            self.assertTrue(paths, name)
            for part in paths:
                self.assertTrue((run_checks.ROOT / folder / part).exists(), f"{name}: {part}")

    def test_a_missing_tool_is_not_a_pass(self):
        result = run_checks.run_one("x", [run_checks.PY, "-c", "pass"], ".", ["no_such_module_here"], ["no-such-program-here"], 5)
        self.assertEqual(result["state"], "not run")
        self.assertIn("no_such_module_here", result["detail"])
        self.assertIn("no-such-program-here", result["detail"])

    def test_pass_and_fail_follow_the_exit_code(self):
        ok = run_checks.run_one("x", [run_checks.PY, "-c", "print('fine')"], ".", [], [], 30)
        bad = run_checks.run_one("x", [run_checks.PY, "-c", "import sys; print('broke'); sys.exit(3)"], ".", [], [], 30)
        self.assertEqual((ok["state"], bad["state"], bad["detail"]), ("passed", "failed", "broke"))


if __name__ == "__main__":
    unittest.main()
