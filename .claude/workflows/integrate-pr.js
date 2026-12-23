export const meta = {
  name: 'integrate-pr',
  description: 'Merge one pull request if, and only if, every merge rule passes; then check main, close the issue and delete the branch.',
  phases: [{ title: 'Gate' }, { title: 'Merge' }, { title: 'Check main' }, { title: 'Close out' }],
}

// Integrate and close: Tracked Work and Git Change Integration, stage GT-07.
// Usage: /integrate-pr 97

const input = typeof args === 'object' && args !== null && !Array.isArray(args) ? args : { pr: Array.isArray(args) ? args[0] : args }
const pr = Number(input.pr)
if (!Number.isInteger(pr) || pr <= 0) {
  return { outcome: 'stopped', reason: 'Give the pull request number, for example: /integrate-pr 97' }
}

const runStep = command => `You are one mechanical step of a saved workflow. Run this from the repository root, once, exactly as written:

${command}

GitHub access: where \`gh\` already has access to this repository, as in a Claude cloud session, run it as written. On the owner's computer, AGENTS.md (section "GitHub credentials") applies: run the same command inside the identity-gated batch that runbook gives, so that the command receives the token as GH_TOKEN, and change nothing else about it.

The last command prints one JSON object. Answer with values copied exactly from that object. Do not fix anything, do not run anything else, and do not try again if it reports a failure: a failed rule or check is a valid answer. If a command cannot be run at all, set "error" to what happened.`

// One shell word, for text that goes on a command line.
const quote = text => `'${String(text).replace(/[^\w ,.:;#()/-]/g, ' ')}'`

const GATE = {
  type: 'object',
  required: ['passed', 'failed'],
  properties: {
    passed: { type: 'boolean' },
    failed: { type: 'array', items: { type: 'string' } },
    details: { type: 'array', items: { type: 'string' }, description: 'For each failed rule, its name and detail' },
    issue: { type: 'integer' },
    branch: { type: 'string' },
    head: { type: 'string' },
    merged: { type: 'boolean' },
    merge_commit: { type: 'string' },
    error: { type: 'string' },
  },
}
const CHECKS = {
  type: 'object',
  required: ['passed', 'failed'],
  properties: {
    commit: { type: 'string', description: 'The full commit hash in "commit"' },
    passed: { type: 'boolean' },
    failed: { type: 'array', items: { type: 'string' } },
    details: { type: 'array', items: { type: 'string' } },
    error: { type: 'string' },
  },
}
const DONE = { type: 'object', required: ['ok'], properties: { ok: { type: 'boolean', description: 'The value of "set" or "deleted" in the JSON' }, detail: { type: 'string' }, error: { type: 'string' } } }

phase('Gate')
const gate = await agent(runStep(`python3 tools/delivery/pr_gate.py ${pr} --json`), { label: 'merge gate', phase: 'Gate', model: 'sonnet', schema: GATE })
if (!gate || gate.error) {
  return { outcome: 'not merged', at: 'gate', reason: gate ? gate.error : 'The merge gate step did not finish.' }
}
if (!gate.passed) {
  return { outcome: 'not merged', at: 'gate', failed: gate.failed, details: gate.details || [], next: 'Put right what failed, then run /integrate-pr again. A commit pushed after the Codex review needs a new review.' }
}

// The script applies the gate again itself and merges only the commit it judged,
// so this step cannot merge a pull request that fails a rule.
phase('Merge')
const merge = await agent(runStep(`python3 tools/delivery/pr_gate.py ${pr} --merge --json`), { label: 'merge', phase: 'Merge', model: 'sonnet', schema: GATE })
if (!merge || merge.error || merge.merged !== true) {
  return { outcome: 'not merged', at: 'merge', failed: merge ? merge.failed : [], reason: merge ? merge.error || 'The gate did not pass when the merge was tried.' : 'The merge step did not finish. Read the pull request before trying again.' }
}

phase('Check main')
// The checks script fetches main itself and stops, without running a check, unless main holds the merge.
const mergeCommit = String(merge.merge_commit || '')
const main = /^[0-9a-f]{40}$/.test(mergeCommit)
  ? await agent(runStep(`python3 tools/delivery/run_checks.py --ref main --contains ${mergeCommit} --json`), { label: 'checks on main', phase: 'Check main', model: 'sonnet', isolation: 'worktree', schema: CHECKS })
  : { passed: false, failed: [], error: 'the merge step did not give the merge commit, so main could not be checked against it' }
const mainPassed = Boolean(main && !main.error && main.passed && main.commit)
const issue = merge.issue || gate.issue

phase('Close out')
if (!mainPassed) {
  const why = main ? (main.error || `checks fail on main: ${main.failed.join(', ')}`) : 'the checks on main did not finish'
  const note = issue
    ? await agent(runStep(`python3 tools/delivery/issue_status.py ${issue} review --pr ${pr} --blocker ${quote(`merged as ${merge.merge_commit || 'unknown'}, but ${why}`)} --next "put main right, then close" --json`), { label: 'record the blocker', phase: 'Close out', model: 'sonnet', schema: DONE })
    : null
  return { outcome: 'merged; issue left open', pull_request: pr, issue, merge_commit: merge.merge_commit, checks_on_main: main || null, blocker_recorded: Boolean(note && note.ok), reason: why }
}

const closed = issue
  ? await agent(runStep(`python3 tools/delivery/issue_status.py ${issue} done --pr ${pr} --next "none; merged" --json`), { label: 'close the issue', phase: 'Close out', model: 'sonnet', schema: DONE })
  : null
const branch = await agent(runStep(`python3 tools/delivery/pr_gate.py ${pr} --delete-branch --json`), { label: 'delete the branch', phase: 'Close out', model: 'sonnet', schema: DONE })

return {
  outcome: closed && closed.ok ? 'merged and closed' : 'merged; issue not closed',
  pull_request: pr,
  issue,
  merge_commit: merge.merge_commit,
  checks_on_main: 'passed',
  issue_closed: Boolean(closed && closed.ok),
  branch_deleted: Boolean(branch && branch.ok),
  branch_detail: branch ? branch.detail || branch.error || '' : 'The step did not finish.',
}
