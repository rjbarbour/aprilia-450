export const meta = {
  name: 'deliver-issue',
  description: 'Take one ready issue to a pull request that is ready for review: check it can start, claim it, make the change on its own branch, run the checks, open the pull request. Stops before merge.',
  phases: [{ title: 'Can it start' }, { title: 'Claim' }, { title: 'Build' }, { title: 'Checks' }, { title: 'Hand over' }],
}

// Orient, shape, execute: Adaptive Agentic Software Delivery, stages 1 to 3;
// Tracked Work and Git Change Integration, stages GT-01 to GT-06.
// Usage: /deliver-issue 35

const input = typeof args === 'object' && args !== null && !Array.isArray(args) ? args : { issue: Array.isArray(args) ? args[0] : args }
const issue = Number(input.issue)
if (!Number.isInteger(issue) || issue <= 0) {
  return { outcome: 'stopped', reason: 'Give the issue number, for example: /deliver-issue 35' }
}

const MAX_ROUNDS = 3
const EXECUTOR = 'claude'

const quote = text => `'${String(text).replace(/[^\w ,.:;#()/-]/g, ' ')}'`
const slug = title => String(title).toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim().split(' ').filter(Boolean).slice(0, 4).join('-') || 'work'

const runStep = command => `You are one mechanical step of a saved workflow. Run this from the repository root, once, exactly as written:

${command}

GitHub access: where \`gh\` already has access to this repository, as in a Claude cloud session, run it as written. On the owner's computer, AGENTS.md (section "GitHub credentials") applies: run the same command inside the identity-gated batch that runbook gives, so that the command receives the token as GH_TOKEN, and change nothing else about it.

The last command prints one JSON object. Answer with values copied exactly from that object. Do not fix anything, do not run anything else, and do not try again if it reports a failure: a failed rule or check is a valid answer. If a command cannot be run at all, set "error" to what happened.`

const VERDICT = {
  type: 'object',
  required: ['passed', 'failed'],
  properties: {
    passed: { type: 'boolean' },
    failed: { type: 'array', items: { type: 'string' } },
    details: { type: 'array', items: { type: 'string' }, description: 'For each failed rule or check, its name and detail' },
    title: { type: 'string' },
    status: { type: 'string' },
    error: { type: 'string' },
  },
}
const DONE = { type: 'object', required: ['ok'], properties: { ok: { type: 'boolean', description: 'The value of "set" in the JSON' }, error: { type: 'string' } } }

phase('Can it start')
const start = await agent(runStep(`python3 tools/delivery/issue_waves.py --issue ${issue} --json`), { label: 'start rules', phase: 'Can it start', model: 'sonnet', schema: VERDICT })
if (!start || start.error) {
  return { outcome: 'stopped', at: 'can it start', reason: start ? start.error : 'The step did not finish.' }
}
if (!start.passed) {
  return { outcome: 'stopped', at: 'can it start', issue, failed: start.failed, details: start.details || [], next: 'An issue is admitted as ready by the owner or the coordinator, not by this workflow.' }
}

const shape = await agent(`You are deciding whether issue #${issue} of this repository can be carried out now by an agent working only in a clone of the repository. Decide; do not start the work and change nothing.

Read the issue (gh api repos/{owner}/{repo}/issues/${issue}) and its comments, AGENTS.md, CONTEXT.md, and the files the work would touch. For GitHub access on the owner's computer, follow AGENTS.md, section "GitHub credentials".

- clear_enough: the outcome and acceptance criteria say what to produce and how it will be checked, without relying on a conversation.
- needs_owner_first: it cannot be finished without a measurement on the bike, a decision or a file that only the owner can give, and that has not been given.
- changes_live_model: it needs a change to the CAD model. The working copy of the model is a claude.ai 3D Builds design; it cannot be built or saved from here, and model/ is only a snapshot. Work on tools, documents, data and checks does not count.
- changes_interface: it moves a frame mount, the output shaft or a port face. If so, interface_decision_recorded says whether docs/decisions.md already holds the decision.
- plan: the steps you would take, each one checkable, at most eight.
- why: two sentences that the owner can read without the issue open.`, {
  label: 'is it workable',
  phase: 'Can it start',
  schema: {
    type: 'object',
    required: ['clear_enough', 'needs_owner_first', 'changes_live_model', 'changes_interface', 'why', 'plan'],
    properties: {
      clear_enough: { type: 'boolean' },
      needs_owner_first: { type: 'boolean' },
      changes_live_model: { type: 'boolean' },
      changes_interface: { type: 'boolean' },
      interface_decision_recorded: { type: 'boolean' },
      why: { type: 'string' },
      plan: { type: 'array', items: { type: 'string' } },
    },
  },
})
if (!shape) return { outcome: 'stopped', at: 'can it start', issue, reason: 'The step that judges the issue did not finish.' }
const stops = []
if (!shape.clear_enough) stops.push('the issue does not yet say clearly what to produce or how it will be checked')
if (shape.needs_owner_first) stops.push('it needs something from the owner first')
if (shape.changes_live_model) stops.push('it changes the live 3D model, which cannot be saved from Claude Code')
if (shape.changes_interface && !shape.interface_decision_recorded) stops.push('it changes the interface and docs/decisions.md has no entry for it')
if (stops.length > 0) return { outcome: 'stopped', at: 'can it start', issue, stops, why: shape.why }

const branch = `${EXECUTOR}/${issue}-${slug(start.title || '')}`

phase('Claim')
const claim = await agent(runStep(`python3 tools/delivery/issue_status.py ${issue} "in progress" --branch ${branch} --blocker none --next ${quote('make the change and open the pull request')} --json`), { label: 'claim', phase: 'Claim', model: 'sonnet', schema: DONE })
if (!claim || !claim.ok) return { outcome: 'stopped', at: 'claim', issue, reason: claim ? claim.error || 'GitHub did not confirm the status.' : 'The step did not finish.' }

phase('Build')
const build = await agent(`Carry out issue #${issue} of this repository on the branch ${branch}.

Read AGENTS.md first and follow it, including its section "GitHub credentials" for every command that reaches GitHub, then the issue (gh api repos/{owner}/{repo}/issues/${issue}) and its comments. Before the first edit run:
  git fetch origin
  git checkout ${branch} 2>/dev/null || git checkout -b ${branch} origin/main
If the branch already exists on origin, carry on from it.

The plan agreed for this run:
${shape.plan.map((step, i) => `${i + 1}. ${step}`).join('\n')}

Rules for this step:
- Do what the issue's scope and acceptance criteria ask and nothing else. Work you discover that is outside them goes in "not_done", not in the branch.
- Mark every figure you write as measured, documented, calculated, recalled or assumed, with its source.
- Do not touch the live 3D model, and do not move a mount, the output shaft or a port face.
- Run the checks that bear on your change as you go (bash tools/checks.sh runs them all). Do not change a test to make it pass unless the issue asks for that.
- Commit in coherent steps with messages that start "#${issue}: ", then push the branch to origin: git push -u origin ${branch} where git already has access, or the push that AGENTS.md (section "GitHub credentials") requires on the owner's computer.
- Do not open a pull request and do not change the issue. Later steps do both.`, {
  label: 'make the change',
  phase: 'Build',
  isolation: 'worktree',
  schema: {
    type: 'object',
    required: ['pushed', 'summary', 'not_done'],
    properties: {
      pushed: { type: 'boolean', description: 'True only if git push succeeded and origin has the commits' },
      summary: { type: 'string', description: 'What changed and why, in two or three sentences' },
      checked: { type: 'array', items: { type: 'string' }, description: 'Each command run and what it printed, briefly' },
      not_done: { type: 'array', items: { type: 'string' }, description: 'Acceptance criteria not met, faults left, and work found outside the scope' },
    },
  },
})
if (!build || !build.pushed) {
  const reason = build ? 'the change was not pushed' : 'the step that makes the change did not finish'
  await agent(runStep(`python3 tools/delivery/issue_status.py ${issue} "in progress" --branch ${branch} --blocker ${quote(reason)} --next ${quote('read the branch, then run the workflow again')} --json`), { label: 'record the blocker', phase: 'Build', model: 'sonnet', schema: DONE })
  return { outcome: 'stopped', at: 'build', issue, branch, reason, summary: build ? build.summary : '' }
}

phase('Checks')
// The checks script fetches the branch itself and stops, without running a check, if it cannot.
const checksCommand = `python3 tools/delivery/run_checks.py --ref ${branch} --json`
let checks = null
let before = null
let rounds = 0
while (rounds < MAX_ROUNDS) {
  rounds += 1
  checks = await agent(runStep(checksCommand), { label: `checks, round ${rounds}`, phase: 'Checks', model: 'sonnet', isolation: 'worktree', schema: VERDICT })
  if (!checks || checks.error || checks.passed) break
  const now = [...checks.failed].sort().join('|')
  if (now === before || rounds === MAX_ROUNDS) break // no progress, or out of rounds
  before = now
  const fix = await agent(`The checks fail on branch ${branch}, which carries issue #${issue}. Put the branch right.

Run:
  git fetch origin ${branch}
  git checkout ${branch} 2>/dev/null || git checkout -b ${branch} origin/${branch}
  git pull --ff-only origin ${branch}
  bash tools/checks.sh

Failing now: ${checks.failed.join(', ')}
${(checks.details || []).join('\n')}

Find the cause in what this branch changed and correct it there. Do not weaken, skip or delete a check to make it pass. If a generated result is out of date, run the tool that writes it and commit what it writes, leaving out *.png and *.npz files when nothing else changed. A check that fails only because a package is not installed needs the packages in .github/requirements-ci.txt, not a code change: say so in "note" and change nothing for it. Commit with a message that starts "#${issue}: " and push to origin ${branch}. For GitHub access on the owner's computer, follow AGENTS.md, section "GitHub credentials".`, {
    label: `fix, round ${rounds}`,
    phase: 'Checks',
    isolation: 'worktree',
    schema: { type: 'object', required: ['pushed'], properties: { pushed: { type: 'boolean' }, note: { type: 'string' } } },
  })
  if (!fix || !fix.pushed) break
}
if (!checks || checks.error || !checks.passed) {
  const reason = !checks ? 'the checks step did not finish' : checks.error || `checks fail after ${rounds} rounds: ${checks.failed.join(', ')}`
  await agent(runStep(`python3 tools/delivery/issue_status.py ${issue} "in progress" --branch ${branch} --blocker ${quote(reason)} --next ${quote('put the checks right on the branch')} --json`), { label: 'record the blocker', phase: 'Checks', model: 'sonnet', schema: DONE })
  return { outcome: 'stopped', at: 'checks', issue, branch, rounds, failed: checks ? checks.failed : [], details: checks ? checks.details || [] : [], reason }
}

phase('Hand over')
const handover = await agent(`Open the pull request for branch ${branch}, which carries issue #${issue}, unless one is already open for it.

1. Look first: gh api "repos/{owner}/{repo}/pulls?state=open&head={owner}:${branch}". If one is open, use it and skip to step 4.
2. Read the issue, the branch's commits and its diff against origin/main (git fetch origin; git diff origin/main...origin/${branch}).
3. Write the description as CONTRIBUTING.md requires, in plain British English: what changed and why in the first two sentences, and that this is #${issue}; where each figure comes from; what was checked, with the command and what it printed; what it leaves wrong. Use only what the diff and these notes support.
   Notes from the step that made the change: ${JSON.stringify({ summary: build.summary, checked: build.checked || [], not_done: build.not_done })}
   The repository's checks all passed on the branch head (bash tools/checks.sh).
   Create it, not as a draft, with title "#${issue}: <the issue's title>", base main, head ${branch}:
   gh api -X POST repos/{owner}/{repo}/pulls -f title=... -f head=${branch} -f base=main -F body=@FILE
4. Then run: python3 tools/delivery/issue_status.py ${issue} review --pr <number> --next "review, then merge" --json

For GitHub access on the owner's computer, follow AGENTS.md, section "GitHub credentials". Do not merge and do not ask for a review; the Codex review starts by itself.`, {
  label: 'open the pull request',
  phase: 'Hand over',
  schema: {
    type: 'object',
    required: ['pull_request', 'status_set'],
    properties: { pull_request: { type: 'integer' }, url: { type: 'string' }, status_set: { type: 'boolean', description: 'The value of "set" printed by issue_status.py' } },
  },
})
if (!handover) return { outcome: 'stopped', at: 'hand over', issue, branch, reason: 'The branch is pushed and its checks pass, but the step that opens the pull request did not finish.' }

return {
  outcome: handover.status_set ? 'pull request ready for review' : 'pull request open; issue status not set',
  issue,
  branch,
  pull_request: handover.pull_request,
  url: handover.url || '',
  check_rounds: rounds,
  summary: build.summary,
  not_done: build.not_done,
  next: [`/review-pr ${handover.pull_request}`, `/integrate-pr ${handover.pull_request}`],
}
