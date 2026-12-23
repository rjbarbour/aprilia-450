# Contributing

This is a personal design study owned by Rob Barbour. You are welcome to fork it, change the design, and propose your change by pull request. The owner decides what is merged.

Using Claude or another AI tool to make a change is fine; much of this repository was drafted that way. What matters is that you have checked what you submit. A pull request is your statement that you have read every line of it, run what can be run, and can answer for it.

## How to propose a change

1. Fork the repository.
2. Open an issue that says what you want to change and why, or pick an open one. One issue, one branch, one pull request.
3. Make the change on a branch named `{you}/{issue-number}-{short-goal}`.
4. Open the pull request against `main` and fill in the four points below.

To work on the CAD model, start from [`model/README.md`](model/README.md). The source in `model/source/` is written for Claude's 3D Builds. In Claude, you should be able to ask for a new 3D Builds design made from those files and work on your own copy. The generators and check scripts do not yet run from a fresh clone; `model/README.md` says why.

## What a pull request must say

1. **What changed and why**, in the first two sentences.
2. **Where each figure comes from.** Mark every number as measured, documented, calculated, recalled or assumed, and give the source: a manual section, a file and line, or a command and its output. A number you remember but have not looked up is "recalled".
3. **What you checked, with the output.** Give the command and what it printed. Say plainly what you did not check.
4. **What it leaves wrong.** If your change exposes or leaves a fault, list it.

For a change to the model, the checks are at least these: no overlaps at rest and through two turns of the crank; every clearance your change could affect, measured again; Build it and Try it still open and run. Update the figures and the fault list in `model/README.md`, and add a results file under `model/checks/` like the existing ones.

## What will be declined

- **Unchecked machine output.** Text, code or geometry pasted from an AI tool that you have not read, run and verified. The usual signs are figures with no source, confident claims with no check behind them, and prose that restates what is already here.
- **Padding.** Summaries of existing documents, generated commentary, restyling, reformatting, and documentation that adds no fact.
- **Several changes in one pull request**, or a rewrite of a file where an edit would do.
- **Claims about performance, strength or safety.** Nothing here has been built. Write what a feature is meant to do, not that it does it, and never that the design is safe or ready.
- **Third-party material.** No Aprilia manuals, catalogue pages, drawings or photographs, and no scan data.
- **A moved mount, output shaft or port face** without an entry in [`docs/decisions.md`](docs/decisions.md). Those positions are what make the engine fit the frame.
- **Plan, roadmap or backlog files.** Work is tracked in the issues and nowhere else.

A small pull request that changes one thing and shows its check will be read. A large one that cannot be verified will be closed with a request to split it.

## Review

Every pull request runs `bash tools/checks.sh` on GitHub: the tests, the checks on generated files, and a rebuild of each tool's results, which must match what is committed apart from rounding in the last digits. It does not run the model's generators or check scripts.

An automatic Codex review runs on every pull request against the rules in [`AGENTS.md`](AGENTS.md). Resolve each finding or say why it does not apply. A commit pushed after the review needs a new one. The owner then decides. This is a spare-time project, so there is no promise of a quick reply.

## Writing

British English. Plain sentences, the conclusion first. Say what you know, how you know it and what you do not know.

## Licence

No licence has been chosen yet (issue #46). Until one is, the owner cannot say under what terms a merged contribution will be shared. If that matters to you, wait for the licence before contributing.
