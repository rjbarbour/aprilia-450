---
id: RXV-01
title: Set up the project control plane
status: In Progress
assignee:
  - '@claude'
created_date: '2026-12-22T19:26:54Z'
labels: []
dependencies: []
priority: high
type: chore
ordinal: 1000
workflow_history:
  - at: '2026-12-22T19:26:54Z'
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Bring the repository to Profile PF-02 (AXON-managed project) under the AXON Project Control-Plane Artefact Model v1.1. The first commit (f03d520) added a handwritten docs/programme.md, which is a retired live artefact under that standard; its content moves into this tracker. Excludes: any change to the engine model, and any change to Notion pages or the Project Registry.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 README.md, AGENTS.md, INTENT.md and CONTEXT.md exist at the root and each holds only its sole role
- [ ] #2 CLAUDE.md is a thin adapter that imports AGENTS.md
- [ ] #3 MANIFEST.md lists each factual source collection with name, description, trigger and handle, and CONTEXT.md links to it
- [ ] #4 docs/programme.md is removed and every live item in it exists as a milestone, task or draft in this tracker
- [ ] #5 backlog task list and backlog milestone list show the migrated records
- [ ] #6 The owner has reviewed INTENT.md, which records his intent as stated and marks inferences
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Initialise the tracker on main and record this task (direct administration). 2. Branch claude/rxv-01-control-plane-setup. 3. Write the entry points from the agentic-eng templates. 4. Migrate docs/programme.md to milestones, tasks and drafts; delete the file. 5. Verify with the CLI and git diff --check. 6. Open one pull request and stop at Review for the owner.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Branch: claude/rxv-01-control-plane-setup. Blocker: none. Next action: write entry points. Deviation: branch prefix is claude/ where the SOP default is codex/, because the executor is Claude. GH-01 credential steps do not apply in this cloud session, which pushes through a session-scoped proxy.
<!-- SECTION:NOTES:END -->
