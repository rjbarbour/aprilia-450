# aprilia-450 agent routing

## Project entry points

- Governance/profile: Rob-owned personal project, Profile PF-02 (AXON-managed project) under the AXON Project Control-Plane Artefact Model v1.1. This declaration does not initiate bootstrap.
- Use [`README.md`](README.md), [`INTENT.md`](INTENT.md) and [`CONTEXT.md`](CONTEXT.md) when the requested work needs orientation, intent or authority. Reuse complete current context; ordinary questions do not require reading these files.

## Delivery authority

GitHub Issues on `rjbarbour/aprilia-450` is the sole live delivery work tracker, by the owner's decision of 2026-12-22 (decision D-08). This is an explicit exception to the Backlog.md CLI default. Work items are issues, identified as `#N`.

- Status: the labels `status: shaping`, `status: ready`, `status: in progress` and `status: review` hold the status of an open issue; exactly one applies. A closed issue is Done. The [open milestones](https://github.com/rjbarbour/aprilia-450/milestones) hold the horizons: A to C for the evidence, the choice of engine and the design basis; D1, D2 and D3 for the unmodified, modified and custom engine models; E for build and test; T for tools and the viewer. Every open issue has one. An issue in E does not start until the owner extends the project (issue #187). The extra label `waiting: owner` marks an issue that cannot go further until the owner answers, measures or approves something. The GitHub Project at https://github.com/users/rjbarbour/projects/2 is a view of these issues; it does not own status unless decision D-08 is revised.
- Whenever you change a status label, set GitHub's own issue status to match, because the Project's views read it: shaping is `Backlog`, ready is `Todo`, in progress is `In progress`, review is `In review`. Closing an issue sets `Done`. For example: `gh api -X PATCH repos/rjbarbour/aprilia-450/issues/N -f status="In review"`. If the two disagree, the label is right.
- Two lists, one tracker. An issue that would still matter if the engine were a different one carries `area: tooling` ([open tooling issues](https://github.com/rjbarbour/aprilia-450/issues?q=is%3Aissue+is%3Aopen+label%3A%22area%3A+tooling%22)). Every other issue is engine work ([open engine issues](https://github.com/rjbarbour/aprilia-450/issues?q=is%3Aissue+is%3Aopen+-label%3A%22area%3A+tooling%22)) and carries `engine: modified original`, `engine: custom` or both. When engine work needs a new tool feature, give the feature its own tooling issue and link the two.
- Each issue records outcome, scope and exclusions, acceptance criteria, and a coordination line: branch, blocker, next action.
- Repository pattern: Pattern RP-L1 — design repository (documents, model source and tools; no deployable artefact).
- Primary `main` checkout: read-only during ordinary work.
- Branch form: `{executor}/{issue-number}-{short-goal}`, for example `claude/1-control-plane-setup`. One issue, one branch, one pull request.
- Worktrees are mandatory when: two writers are active, or a task changes the model source while another task is open.
- The cam library has its own repository, [rjbarbour/camshaft-profile-designer](https://github.com/rjbarbour/camshaft-profile-designer), and its own Claude project, which owns its code, issues and releases. This repository pins one commit of it in `tools/cam/requirements.txt`, and owns every choice about this engine's cams: lift, duration, ramps, springs. Report a fault or a missing feature as an issue there; do not copy the library back here.
- Installation, deployment and release gates: not applicable. No artefact is released.

Set an issue to `status: in progress` and record its branch before branch work starts. Move it to `status: review` when the pull request is ready. Close it only after merge and any post-merge check. Merge a pull request only after the Codex review summary shows completed on the pull request's final head commit, and each finding is resolved or recorded on the issue. A commit pushed after the review needs a new review (`@codex review`). For anything beyond one bounded mechanical edit to an issue, fetch the current Tracked Work and Git Change Integration SOP and follow its route. Report each mutation batch precisely as local-only, pushed, pull-request ready, merged or fully synchronised.

Do not create or maintain `PROJECT.md`, `PLAN.md`, `ROADMAP.md`, `ITEM-BACKLOG.md`, a handwritten backlog file or a Backlog.md CLI project beside the issues.

Access from a Claude cloud session: the repository's REST API works for issues, labels, milestones, comments and pull requests. GraphQL and user-level routes are blocked, so such a session cannot create or edit a GitHub Project, set a project field directly or delete an issue. It can set an issue's status, which reaches the Project's Status field while **Sync with issue status** is on in the Project's Workflows menu.

## GitHub credentials

GitHub credential identifier: `rjb-personal-github-pat`

On the owner's computer, read the GH-01 runbook (Notion page `3baa4c502b1781c4a645c975b0393dd5`) before the first authenticated GitHub or remote Git operation, and follow it. A Claude cloud session uses its own GitHub access and does not need it.

## Explicit AXON entry

Use the installed `axon` skill when the user explicitly selects AXON. Session start, compaction, repository location and an AXON mention alone do not start bootstrap. Ordinary authorised work needs no separate AXON command.

## Project-specific constraints and triggers

- Do not commit third-party material: Aprilia manuals and catalogues, the engine scan, the frame scan. Reference them through [`MANIFEST.md`](MANIFEST.md). `.gitignore` excludes `sources/`, `*.pdf`, `*.igs` and `*.stl`.
- Mark every figure as measured, documented, calculated, recalled or assumed. A figure from model memory is "recalled" until checked against a source.
- Nothing here has been built. Write that a feature "is meant to" or "should" prevent harm, never that it does. Do not call the design safe or ready.
- A change to a frame mount, the output shaft position or a port face is a change to the interface. Record it in [`docs/decisions.md`](docs/decisions.md) before changing the model.
- When writing a durable document, apply the Writing Style Guide SOP; for a research note, also the Research Note Writing SOP. Routes are in [`CONTEXT.md`](CONTEXT.md).
- Use British English.

## Code Review Rules

Apply these when reviewing a pull request, in addition to correctness.

1. Third-party material: flag any Aprilia manual, catalogue, scan or drawing content, and any file matching `sources/`, `*.pdf`, `*.igs` or `*.stl`.
2. Evidence status: flag a figure in a document that is not marked measured, documented, calculated, recalled or assumed, or that cites no source.
3. Safety wording: flag any statement that the design is safe, ready or proven, or that a feature prevents harm. Accept "is meant to" and "should".
4. Interface: flag a change to a frame mount, the output shaft position or a port face that has no entry in `docs/decisions.md`.
5. Single definition: flag an interface dimension or engine parameter (bore, stroke, V angle, deck height) that a change defines in a second place. `model/shared.json` is the definition of the dimensions it lists, and its `copies` are the places allowed to repeat them.
6. Generated files: flag a hand edit to a file that `model/README.md` lists as generated, and a generator change with no matching change to its output.
7. Rebuild: flag a new absolute path, and a script that cannot run from a fresh clone, unless `model/README.md` records it.
8. Tracker: flag a new backlog, plan or roadmap file beside the issues.

Keep detailed procedures, specifications, historical narrative and live task status in their canonical sources rather than copying them here.
