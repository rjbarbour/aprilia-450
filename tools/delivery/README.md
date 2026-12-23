# Delivery steps as commands and workflows

The steps that repeat on every piece of work here, written so that they run the same way each time: check that an issue can start, claim it, run the checks, review the pull request, merge it only when the rules pass, close the issue.

The rules themselves are in [`AGENTS.md`](../../AGENTS.md). Nothing here changes them. The split follows the owner's AXON framework: the model for judgement, a procedure for the order of steps, and code for a rule that must hold.

| Layer | Where | What decides the next step |
|---|---|---|
| Rules that must hold | The Python scripts in this folder | The script. No model is involved |
| Order of steps and where to stop | The workflow scripts in [`.claude/workflows/`](../../.claude/workflows/) | The workflow script |
| Judgement: is this issue clear, is this change right | The agents a workflow starts | A model, inside one step |

## Commands

They need Python 3.9 or later and the `gh` command, signed in, run from inside a clone. They use only GitHub's REST routes, so they work in a Claude cloud session as well as on a computer.

```sh
bash tools/checks.sh                                 # every check in the repository; GitHub runs the same on each pull request
python3 tools/delivery/run_checks.py --json          # the same checks, answered as pass or fail with the names that failed
python3 tools/delivery/issue_waves.py                # open issues in the order their "blocked by" links allow
python3 tools/delivery/issue_waves.py --issue 35     # can this issue start?
python3 tools/delivery/issue_status.py 35 "in progress" --branch claude/35-refactor
python3 tools/delivery/pr_gate.py 97                 # is this pull request ready to merge?
python3 tools/delivery/pr_gate.py 97 --merge         # merge it, only if every rule passes
python3 tools/delivery/pr_gate.py 97 --delete-branch # delete the branch, only once merged
python3 -m unittest discover tools/delivery
node --test tools/delivery/test_workflows.mjs
```

Each prints a line for each rule, or one JSON object with `--json`. Exit code 0 means every rule passed, 1 that one did not, and 2 that GitHub could not be read or written.

### What the merge gate checks

`pr_gate.py` passes a pull request only if all of these hold:

1. It is open, not a draft, and goes into `main`.
2. Its branch is named `{executor}/{issue-number}-{short-goal}`, and that issue is open with the one label `status: review`.
3. GitHub reports no conflict with `main`.
4. Codex's own review summary shows a completed review of the pull request's present head commit. A review of an earlier commit fails. A summary posted by any other account is ignored.
5. That summary reports no unresolved finding.
6. No check run on the head commit has failed or is unfinished.
7. No changed file is third-party material (`sources/`, `*.pdf`, `*.igs`, `*.stl`), and none is a plan, roadmap or backlog file.

`--merge` runs the same rules again and then asks GitHub to squash-merge that exact commit. If the head has moved since the rules were read, GitHub refuses.

It cannot tell whether a finding that Codex marks as resolved was put right or only answered. Reading the review is still a person's or a reviewer's job. `/review-pr` is the independent review.

### What `run_checks.py` does

The list of checks is in [`tools/checks.sh`](../checks.sh) and nowhere else. `run_checks.py` runs that file and reports whether it passed, which checks failed and which commit was checked, in a form a workflow step can copy.

```sh
python3 tools/delivery/run_checks.py --ref pull/97/head --expect COMMIT --json   # check that pull request, and only if its head is COMMIT
python3 tools/delivery/run_checks.py --ref main --contains COMMIT --json         # check main, and only if it holds COMMIT
```

With `--ref` it fetches that branch and checks it out before it runs anything. If the fetch or the checkout fails, if the tree has uncommitted changes, or if the commit is not the one asked for, it runs no check and answers that the checks did not pass, with the reason. It never falls back to the files that happen to be checked out. The workflows rely on this: a step cannot report a pass for a commit it did not check. `--ref` leaves the clone on that commit with no branch, so use it in a spare worktree.

The checks need the packages in `.github/requirements-ci.txt` and Node 18 or later. They do not run the model's own checks in `model/checks/`. Those need an open 3D Builds design ([`model/README.md`](../../model/README.md)).

## Workflows

These are Claude Code dynamic workflows ([documented](https://code.claude.com/docs/en/workflows), read 2026-12-23). Each is one JavaScript file. Claude Code runs the file; the file starts agents for the steps and decides what happens next from what they return. A step that only runs one of the commands above is told to copy that command's answer and do nothing else.

| Command | What it does | Changes |
|---|---|---|
| `/ready-issues` | Takes the issues with no open blocker and judges each against the ready rules: clear outcome, scope, checkable acceptance, small enough, nothing undecided | Nothing |
| `/deliver-issue 35` | Checks the issue can start; decides whether an agent in a clone can do it; claims it; makes the change on its own branch; runs the checks and fixes failures, for at most three rounds; opens the pull request; sets the issue to review. Stops before merge | The issue, one branch, one pull request |
| `/review-pr 97` | Runs the merge gate, then the checks on the pull request's head commit; five reviewers each check out that commit in their own worktree and read the change for one group of the Code Review Rules; every finding is tested by a second agent, which tries to refute it. A reviewer or a check that reports another commit does not count | Nothing, unless asked to post: `/review-pr {"pr": 97, "post": true}` |
| `/integrate-pr 97` | Runs the merge gate; merges through `pr_gate.py --merge`; runs the checks on `main` once it holds the merge commit; closes the issue; deletes the branch. If the checks fail on `main`, or could not be run on it, it leaves the issue open and records why | Merges, closes, deletes the branch |

`/deliver-issue` stops, without claiming the issue, when the issue is not labelled `status: ready` or `status: in progress`, when another open issue blocks it, when it needs something from the owner first, when it needs a change to the live 3D model, or when it changes the interface and `docs/decisions.md` has no entry. Admitting an issue as ready stays with the owner or the coordinator.

### Where they run

| Place | Workflows | Commands |
|---|---|---|
| Claude Code on a computer: terminal, desktop app, editor extension | Yes | Yes |
| A Claude Code cloud session (claude.ai/code) | The documentation says yes; not tried here | Yes |
| A thread in a claude.ai project | No. On 2026-12-23 a project thread had no tool to start a workflow, and Claude Code inside its container was not signed in | Yes |

On the owner's computer, [`AGENTS.md`](../../AGENTS.md) requires every command that reaches GitHub to follow the GH-01 runbook, so each such step runs its command inside that runbook's batch. The commands suit this: they pass GitHub access to `gh` only through the environment and never read or print a token. It makes each step slower, and it has not been tried. A Claude Code cloud session has its own GitHub access and runs the steps as written.

On Pro, dynamic workflows are switched on in `/config`. Claude Code asks before each run unless the workflow has been allowed for this project. In auto mode, text that a workflow passes to an agent does not count as the user's request, so a step that merges or pushes may be held for approval.

A run uses more of the plan's allowance than doing the same work in conversation: `/review-pr` starts seven agents and one more for each finding, `/deliver-issue` between six and ten, `/ready-issues` one for each issue it judges (twenty at most unless told otherwise), and `/integrate-pr` five. Steps that only run a command use Sonnet; the reviewers and the step that makes the change use the session's model.

### Changing a workflow

Keep `export const meta` first and made only of literal values, with `phases` listing exactly the titles passed to `phase()`. A workflow cannot import a module, read the clock or use random numbers. After an edit, run the tests, then `/reload-skills` in Claude Code.

## Tests

`test_delivery.py` builds the data for each rule and judges it; it never calls GitHub. `test_workflows.mjs` runs each workflow with stand-ins for the agents and checks the order of steps, the commands each step is given and every stop. Neither runs a model, so neither shows that an agent does its step well.

## Not here

- A step that reloads the live 3D Builds design before a save. The design is edited in claude.ai, where these workflows do not run.
- The owner's other projects. The workflows could be packaged as a Claude Code plugin; nothing here does that.
