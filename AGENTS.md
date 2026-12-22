# aprilia-450 agent routing

## Project entry points

- Governance/profile: Rob-owned personal project, Profile PF-02 (AXON-managed project) under the AXON Project Control-Plane Artefact Model v1.1. This declaration does not initiate bootstrap.
- Use [`README.md`](README.md), [`INTENT.md`](INTENT.md) and [`CONTEXT.md`](CONTEXT.md) when the requested work needs orientation, intent or authority. Reuse complete current context; ordinary questions do not require reading these files.

## Delivery authority

GitHub Issues on `rjbarbour/aprilia-450` is the sole live delivery work tracker, by the owner's decision of 2026-12-22 (decision D-08). This is an explicit exception to the Backlog.md CLI default. Work items are issues, identified as `#N`.

- Status: the labels `status: shaping`, `status: ready`, `status: in progress` and `status: review` hold the status of an open issue; exactly one applies. A closed issue is Done. Milestones A to D hold the horizons. The GitHub Project at https://github.com/users/rjbarbour/projects/2 is a view of these issues; it does not own status unless decision D-08 is revised.
- Each issue records outcome, scope and exclusions, acceptance criteria, and a coordination line: branch, blocker, next action.
- Repository pattern: Pattern RP-L1 — design repository (documents, model source and tools; no deployable artefact).
- Primary `main` checkout: read-only during ordinary work.
- Branch form: `{executor}/{issue-number}-{short-goal}`, for example `claude/1-control-plane-setup`. One issue, one branch, one pull request.
- Worktrees are mandatory when: two writers are active, or a task changes the model source while another task is open.
- Installation, deployment and release gates: not applicable. No artefact is released.

Set an issue to `status: in progress` and record its branch before branch work starts. Move it to `status: review` when the pull request is ready. Close it only after merge and any post-merge check. For anything beyond one bounded mechanical edit to an issue, fetch the current Tracked Work and Git Change Integration SOP and follow its route. Report each mutation batch precisely as local-only, pushed, pull-request ready, merged or fully synchronised.

Do not create or maintain `PROJECT.md`, `PLAN.md`, `ROADMAP.md`, `ITEM-BACKLOG.md`, a handwritten backlog file or a Backlog.md CLI project beside the issues.

Access from a Claude cloud session: the repository's REST API works for issues, labels, milestones, comments and pull requests. GraphQL and user-level routes are blocked, so such a session cannot create or edit a GitHub Project, set a project field or delete an issue.

## Explicit AXON entry

Use the installed `axon` skill when the user explicitly selects AXON. Session start, compaction, repository location and an AXON mention alone do not start bootstrap. Ordinary authorised work needs no separate AXON command.

## Project-specific constraints and triggers

- Do not commit third-party material: Aprilia manuals and catalogues, the engine scan, the frame scan. Reference them through [`MANIFEST.md`](MANIFEST.md). `.gitignore` excludes `sources/`, `*.pdf`, `*.igs` and `*.stl`.
- Mark every figure as measured, documented, calculated, recalled or assumed. A figure from model memory is "recalled" until checked against a source.
- Nothing here has been built. Write that a feature "is meant to" or "should" prevent harm, never that it does. Do not call the design safe or ready.
- A change to a frame mount, the output shaft position or a port face is a change to the interface. Record it in [`docs/decisions.md`](docs/decisions.md) before changing the model.
- When writing a durable document, apply the Writing Style Guide SOP; for a research note, also the Research Note Writing SOP. Routes are in [`CONTEXT.md`](CONTEXT.md).
- Use British English.

Keep detailed procedures, specifications, historical narrative and live task status in their canonical sources rather than copying them here.
