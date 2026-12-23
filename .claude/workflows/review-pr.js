export const meta = {
  name: 'review-pr',
  description: 'Review one pull request against the rules in AGENTS.md, test each finding a second time, and report. Changes nothing unless asked to post the report.',
  phases: [{ title: 'Gate and checks' }, { title: 'Review' }, { title: 'Second look' }, { title: 'Post' }],
}

// Independent evaluation: Adaptive Agentic Software Delivery, stage 4.
// Usage: /review-pr 97   or   /review-pr {"pr": 97, "post": true}

const input = typeof args === 'object' && args !== null && !Array.isArray(args) ? args : { pr: Array.isArray(args) ? args[0] : args }
const pr = Number(input.pr)
if (!Number.isInteger(pr) || pr <= 0) {
  return { outcome: 'stopped', reason: 'Give the pull request number, for example: /review-pr 97' }
}

const MAX_FINDINGS = 30

const runStep = command => `You are one mechanical step of a saved workflow. Run this from the repository root, once, exactly as written:

${command}

GitHub access: where \`gh\` already has access to this repository, as in a Claude cloud session, run it as written. On the owner's computer, AGENTS.md (section "GitHub credentials") applies: run the same command inside the identity-gated batch that runbook gives, so that the command receives the token as GH_TOKEN, and change nothing else about it.

The last command prints one JSON object. Answer with values copied exactly from that object. Do not fix anything, do not run anything else, and do not try again if it reports a failure: a failed rule or check is a valid answer. If a command cannot be run at all, set "error" to what happened and leave the lists empty.`

const VERDICT = {
  type: 'object',
  required: ['passed', 'failed'],
  properties: {
    passed: { type: 'boolean' },
    failed: { type: 'array', items: { type: 'string' } },
    details: { type: 'array', items: { type: 'string' }, description: 'For each failed rule or check, its name and detail' },
    head: { type: 'string', description: 'From the merge gate: the full commit hash in "head"' },
    commit: { type: 'string', description: 'From the checks: the full commit hash in "commit"' },
    error: { type: 'string' },
  },
}

const FINDINGS = {
  type: 'object',
  required: ['reviewed_commit', 'findings'],
  properties: {
    reviewed_commit: { type: 'string', description: 'What "git rev-parse HEAD" printed after the checkout' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        required: ['file', 'rule', 'problem', 'evidence', 'severity'],
        properties: {
          file: { type: 'string' },
          line: { type: 'integer' },
          rule: { type: 'string', description: 'The rule broken, for example "Code Review Rule 2"' },
          problem: { type: 'string' },
          evidence: { type: 'string', description: 'The words or code that show it, quoted' },
          severity: { type: 'string', enum: ['must fix', 'should fix'] },
        },
      },
    },
  },
}

const LENSES = [
  {
    key: 'evidence',
    brief: 'Code Review Rule 2 (every figure in a document is marked measured, documented, calculated, recalled or assumed, and cites a source) and the four points CONTRIBUTING.md requires of a pull request description: what changed and why, where each figure comes from, what was checked with its output, and what it leaves wrong.',
  },
  {
    key: 'wording and material',
    brief: 'Code Review Rules 1, 3 and 8: third-party material (Aprilia manuals, catalogues, scans, drawings); any statement that the design is safe, ready or proven, or that a feature prevents harm ("is meant to" and "should" are accepted); and any new backlog, plan or roadmap file. Also British English in documents.',
  },
  {
    key: 'interface and single definition',
    brief: 'Code Review Rules 4 and 5: a change to a frame mount, the output shaft position or a port face with no entry in docs/decisions.md; and an interface dimension or engine parameter (bore, stroke, V angle, deck height) that this change defines in a second place.',
  },
  {
    key: 'generated files and rebuild',
    brief: 'Code Review Rules 6 and 7: a hand edit to a file that model/README.md lists as generated, or a generator change with no matching change to its output; a new absolute path; a script that cannot run from a fresh clone unless model/README.md records it.',
  },
  {
    key: 'correctness and scope',
    brief: 'Correctness of the change itself, and scope. Read the issue the branch names. Does the change do what the issue\'s acceptance criteria ask, and nothing outside its scope? Look for wrong logic, wrong arithmetic, a test that cannot fail, and a claim in the description that the diff does not support. One issue, one branch, one pull request.',
  },
]

const reviewPrompt = lens => `You are an independent reviewer of pull request #${pr} in this repository. You did not write it. Review it for one thing only:

${lens.brief}

First put the pull request's files in front of you. Run this, and stop with an empty list if any part of it fails:
  git fetch origin pull/${pr}/head && git checkout --detach ${head} && git rev-parse HEAD
"reviewed_commit" is the hash the last command prints. Every file you open is then the pull request's version.

Read AGENTS.md (section "Code Review Rules") and CONTRIBUTING.md. Read the pull request with:
  gh api repos/{owner}/{repo}/pulls/${pr}
  gh api repos/{owner}/{repo}/pulls/${pr} -H "Accept: application/vnd.github.diff"
Open the files in the repository where the diff alone does not settle a point. For GitHub access on the owner's computer, follow AGENTS.md, section "GitHub credentials".

Report only what you have checked in the files and can quote. No more than eight findings, the most serious first. "must fix" means a rule is broken or the change is wrong; "should fix" is anything less. If you find nothing, return an empty list: that is a good answer. Change nothing, on disk or on GitHub.`

const secondLookPrompt = f => `A reviewer reported this about pull request #${pr}. Your job is to test whether it is true, by reading the files yourself. Try to show it is wrong.

File: ${f.file}${f.line ? ` line ${f.line}` : ''}
Rule: ${f.rule}
Problem: ${f.problem}
Evidence given: ${f.evidence}

First run this, and answer "stands": true with the reason "could not check out the pull request" if any part of it fails:
  git fetch origin pull/${pr}/head && git checkout --detach ${head} && git rev-parse HEAD
"checked_commit" is the hash the last command prints. Then read the pull request's diff (gh api repos/{owner}/{repo}/pulls/${pr} -H "Accept: application/vnd.github.diff") and the file; for GitHub access on the owner's computer, follow AGENTS.md, section "GitHub credentials". "stands" is true only if the quoted evidence is really there and the rule is really broken by this pull request, not by something that was there before it. Change nothing.`

phase('Gate and checks')
const gate = await agent(runStep(`python3 tools/delivery/pr_gate.py ${pr} --json`), { label: 'merge gate', phase: 'Gate and checks', model: 'sonnet', schema: VERDICT })
if (!gate || gate.error) {
  return { outcome: 'stopped', at: 'gate', reason: gate ? gate.error : 'The merge gate step did not finish.' }
}
// Everything after this reads the commit the gate judged, and says which commit it read.
const head = String(gate.head || '')
if (!/^[0-9a-f]{40}$/.test(head)) {
  return { outcome: 'stopped', at: 'gate', reason: 'The merge gate did not give the head commit of the pull request.' }
}

phase('Review')
const [checks, ...reviews] = await parallel([
  () => agent(runStep(`python3 tools/delivery/run_checks.py --ref pull/${pr}/head --expect ${head} --json`), { label: 'checks', phase: 'Gate and checks', model: 'sonnet', isolation: 'worktree', schema: VERDICT }),
  ...LENSES.map(lens => () => agent(reviewPrompt(lens), { label: lens.key, phase: 'Review', isolation: 'worktree', schema: FINDINGS })),
])
const read = reviews.map(r => (r && r.reviewed_commit === head ? r : null))
const notReviewed = LENSES.filter((lens, i) => !read[i]).map(lens => lens.key)
const reported = read.flatMap((r, i) => (r ? r.findings.map(f => ({ ...f, lens: LENSES[i].key })) : []))
const considered = reported.slice(0, MAX_FINDINGS)
log(`${reported.length} findings reported; ${notReviewed.length} of ${LENSES.length} reviews did not finish on ${head.slice(0, 8)}`)

phase('Second look')
const looks = await pipeline(considered, f => agent(secondLookPrompt(f), {
  label: `${f.file}: ${f.rule}`,
  phase: 'Second look',
  isolation: 'worktree',
  schema: { type: 'object', required: ['checked_commit', 'stands', 'reason'], properties: { checked_commit: { type: 'string' }, stands: { type: 'boolean' }, reason: { type: 'string' } } },
}))
const findings = considered
  .map((f, i) => {
    const look = looks[i] && looks[i].checked_commit === head ? looks[i] : null
    return { ...f, second_look: look ? (look.stands ? 'confirmed' : 'refuted') : 'not checked', second_look_reason: look ? look.reason : '' }
  })
  .filter(f => f.second_look !== 'refuted')
const mustFix = findings.filter(f => f.severity === 'must fix')
const checksPassed = Boolean(checks && !checks.error && checks.passed && checks.commit === head)

let outcome
if (mustFix.length > 0 || (checks && !checks.error && !checks.passed)) outcome = 'changes needed'
else if (notReviewed.length > 0 || !checksPassed) outcome = 'review incomplete'
else if (gate.passed) outcome = 'clear to merge'
else outcome = 'review clear; merge gate not yet passed'

const result = {
  outcome,
  pull_request: pr,
  head,
  merge_gate: { passed: gate.passed, failed: gate.failed, details: gate.details || [] },
  checks: checks ? { passed: checksPassed, commit: checks.commit || '', failed: checks.failed, details: checks.details || [], error: checks.error } : { passed: false, failed: [], error: 'The checks step did not finish.' },
  findings,
  refuted: considered.length - findings.length,
  dropped_over_limit: reported.length - considered.length,
  not_reviewed: notReviewed,
  posted: false,
}

if (input.post === true) {
  phase('Post')
  const posted = await agent(`Post one comment on pull request #${pr} that reports this review. Write plain British English, the outcome first, then a table of the findings (file, rule, problem, must fix or should fix), then the checks and merge-gate rules that failed. Say what was not reviewed. Do not soften or add to it. End the comment with a line "---" and then the line "_Generated by [Claude Code](https://claude.ai/code)_".

For GitHub access on the owner's computer, follow AGENTS.md, section "GitHub credentials". Post it with: gh api -X POST repos/{owner}/{repo}/issues/${pr}/comments -F body=@FILE

The review, as JSON:
${JSON.stringify(result)}`, { label: 'post the report', phase: 'Post', model: 'sonnet', schema: { type: 'object', required: ['posted'], properties: { posted: { type: 'boolean' }, url: { type: 'string' } } } })
  result.posted = Boolean(posted && posted.posted)
}

return result
