// Tests for the workflow scripts in .claude/workflows/.
//
// A workflow script is run by Claude Code, which supplies agent(), parallel(),
// pipeline(), phase(), log() and args. These tests supply stand-ins instead, so
// they check the part that is fixed: the order of steps, the commands each step
// is given, and where the script stops. They do not run a model.
//
//   node --test tools/delivery/test_workflows.mjs

import assert from 'node:assert/strict'
import { readdirSync, readFileSync } from 'node:fs'
import { test } from 'node:test'

const DIR = new URL('../../.claude/workflows/', import.meta.url)
const NAMES = readdirSync(DIR).filter(f => f.endsWith('.js')).map(f => f.slice(0, -3)).sort()
const AsyncFunction = (async () => {}).constructor
const source = name => readFileSync(new URL(`${name}.js`, DIR), 'utf8')

// The object literal that follows "export const meta =", found by counting braces outside strings.
function metaLiteral(text) {
  const start = text.indexOf('{')
  let depth = 0
  let inString = null
  for (let i = start; i < text.length; i += 1) {
    const c = text[i]
    if (inString) {
      if (c === '\\') i += 1
      else if (c === inString) inString = null
    } else if (c === "'" || c === '"') inString = c
    else if (c === '{') depth += 1
    else if (c === '}' && (depth -= 1) === 0) return text.slice(start, i + 1)
  }
  throw new Error('meta is not closed')
}

// Run one workflow with stand-in agents. `answers` maps an agent's label to its
// answer, or to a function of (prompt, opts, timesCalled). A label that starts
// with a key and a comma also matches, so "checks" answers "checks, round 2".
async function run(name, args, answers) {
  const calls = []
  const seen = {}
  const agent = async (prompt, opts = {}) => {
    const key = Object.keys(answers).find(k => opts.label === k || String(opts.label).startsWith(`${k},`) || (k.endsWith('*') && String(opts.label).startsWith(k.slice(0, -1))))
    assert.ok(key !== undefined, `${name}: no answer prepared for the step "${opts.label}"`)
    seen[key] = (seen[key] || 0) + 1
    calls.push({ label: opts.label, phase: opts.phase, prompt, opts })
    const answer = answers[key]
    return typeof answer === 'function' ? answer(prompt, opts, seen[key]) : answer
  }
  const parallel = thunks => Promise.all(thunks.map(thunk => thunk().catch(() => null)))
  const pipeline = (items, stage) => Promise.all(items.map(item => stage(item)))
  const phases = []
  const noClock = { now() { throw new Error('Date.now() is not allowed in a workflow') } }
  const noDice = new Proxy(Math, { get: (m, k) => (k === 'random' ? () => { throw new Error('Math.random() is not allowed in a workflow') } : m[k]) })
  const body = source(name).replace('export const meta', 'const meta')
  const script = new AsyncFunction('agent', 'parallel', 'pipeline', 'phase', 'log', 'args', 'Date', 'Math', body)
  const result = await script(agent, parallel, pipeline, title => phases.push(title), () => {}, args, noClock, noDice)
  return { result, calls, labels: calls.map(c => c.label), phases, prompts: calls.map(c => c.prompt).join('\n') }
}

test('the four workflows are present', () => {
  assert.deepEqual(NAMES, ['deliver-issue', 'integrate-pr', 'ready-issues', 'review-pr'])
})

for (const name of NAMES) {
  test(`${name}: loads under the rules in the Claude Code documentation`, () => {
    const text = source(name)
    assert.ok(text.startsWith('export const meta = {'), 'meta must be the first statement')
    const literal = metaLiteral(text)
    const outsideStrings = literal.replace(/'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"/g, "''")
    assert.ok(!/[(`]|\.\.\./.test(outsideStrings), 'meta must hold only literal values')
    const meta = new Function(`return (${literal})`)()
    assert.equal(meta.name, name, 'meta.name must match the file name')
    assert.ok(meta.description.length > 20)
    const used = [...text.matchAll(/\bphase\('([^']+)'\)/g)].map(m => m[1])
    const listed = meta.phases.map(p => p.title)
    assert.deepEqual([...new Set(used)].sort(), [...listed].sort(), 'meta.phases must list exactly the titles passed to phase()')
    for (const m of text.matchAll(/phase: '([^']+)'/g)) assert.ok(listed.includes(m[1]), `agent phase "${m[1]}" is not listed`)
    assert.ok(!/\bimport\s*\(|^\s*import\s|\brequire\s*\(/m.test(text), 'a workflow cannot load modules')
    assert.ok(!/Date\.now\s*\(|Math\.random\s*\(|new Date\s*\(\s*\)/.test(text), 'no clock and no random numbers')
  })
}

test('every step that reaches GitHub is told where its access comes from', async () => {
  const runs = [
    await run('review-pr', { pr: 97, post: true }, { ...cleanReviewLater(), 'post the report': { posted: true } }),
    await run('integrate-pr', 97, { 'merge gate': { passed: true, failed: [], issue: 96 }, merge: { passed: true, failed: [], issue: 96, merged: true, merge_commit: 'c'.repeat(40) }, 'checks on main': { passed: true, failed: [], commit: 'c'.repeat(40) }, 'close the issue': { ok: true }, 'delete the branch': { ok: true } }),
    await run('ready-issues', undefined, { 'issue order': { first_wave: [2], later_waves: [], ring: [], underway: [], one_at_a_time: [] }, '#2': null }),
  ]
  for (const { calls } of runs) {
    for (const call of calls) {
      if (/\bgh api\b|tools\/delivery\/(pr_gate|issue_waves|issue_status)\.py|git (fetch|push)/.test(call.prompt)) {
        assert.match(call.prompt, /AGENTS\.md[^.]*"GitHub credentials"/, `step "${call.label}"`)
      }
    }
  }
})

// ---------------------------------------------------------------- review-pr

const HEAD = 'a'.repeat(40)
const OTHER = 'b'.repeat(40)
const MERGE = 'c'.repeat(40)
const PASS = { passed: true, failed: [], commit: HEAD }
const GATE_PASS = { passed: true, failed: [], head: HEAD }
const NONE = { reviewed_commit: HEAD, findings: [] }
const STANDS = { checked_commit: HEAD, stands: true, reason: 'the figure is unmarked' }
const LENSES = ['evidence', 'wording and material', 'interface and single definition', 'generated files and rebuild', 'correctness and scope']
const cleanReview = () => ({ 'merge gate': GATE_PASS, checks: PASS, ...Object.fromEntries(LENSES.map(l => [l, NONE])) })
function cleanReviewLater() { return cleanReview() }
const finding = (severity = 'must fix') => ({ file: 'docs/x.md', line: 4, rule: 'Code Review Rule 2', problem: 'figure with no status', evidence: '"12 mm"', severity })

test('review-pr: stops without a number and runs nothing', async () => {
  const { result, calls } = await run('review-pr', undefined, {})
  assert.equal(result.outcome, 'stopped')
  assert.equal(calls.length, 0)
})

test('review-pr: a clean pull request is clear to merge, and nothing is changed', async () => {
  const { result, labels, prompts } = await run('review-pr', 97, cleanReview())
  assert.equal(result.outcome, 'clear to merge')
  assert.deepEqual(labels.slice().sort(), ['merge gate', 'checks', ...LENSES].sort())
  assert.match(prompts, /python3 tools\/delivery\/pr_gate\.py 97 --json/)
  assert.ok(prompts.includes(`python3 tools/delivery/run_checks.py --ref pull/97/head --expect ${HEAD} --json`))
  assert.ok(prompts.includes(`git fetch origin pull/97/head && git checkout --detach ${HEAD} && git rev-parse HEAD`))
  assert.ok(!/--merge|issue_status|-X (POST|PUT|PATCH|DELETE)|git push/.test(prompts), 'a review must not change anything')
  assert.equal(result.posted, false)
})

test('review-pr: the number can come as text or in an object', async () => {
  for (const args of ['97', { pr: 97 }, [97]]) {
    const { prompts } = await run('review-pr', args, cleanReview())
    assert.match(prompts, /pr_gate\.py 97 --json/)
  }
})

test('review-pr: a confirmed must-fix finding means changes are needed', async () => {
  const answers = { ...cleanReview(), evidence: { reviewed_commit: HEAD, findings: [finding()] }, 'docs/x.md*': STANDS }
  const { result } = await run('review-pr', 97, answers)
  assert.equal(result.outcome, 'changes needed')
  assert.equal(result.findings[0].second_look, 'confirmed')
  assert.equal(result.findings[0].lens, 'evidence')
})

test('review-pr: a refuted finding is dropped', async () => {
  const answers = { ...cleanReview(), evidence: { reviewed_commit: HEAD, findings: [finding()] }, 'docs/x.md*': { ...STANDS, stands: false, reason: 'it was there before' } }
  const { result } = await run('review-pr', 97, answers)
  assert.equal(result.outcome, 'clear to merge')
  assert.deepEqual([result.findings.length, result.refuted], [0, 1])
})

test('review-pr: a finding whose second look did not finish is kept', async () => {
  const answers = { ...cleanReview(), evidence: { reviewed_commit: HEAD, findings: [finding()] }, 'docs/x.md*': null }
  const { result } = await run('review-pr', 97, answers)
  assert.equal(result.outcome, 'changes needed')
  assert.equal(result.findings[0].second_look, 'not checked')
})

test('review-pr: a should-fix finding alone does not block', async () => {
  const answers = { ...cleanReview(), evidence: { reviewed_commit: HEAD, findings: [finding('should fix')] }, 'docs/x.md*': STANDS }
  const { result } = await run('review-pr', 97, answers)
  assert.equal(result.outcome, 'clear to merge')
  assert.equal(result.findings.length, 1)
})

test('review-pr: a review that did not finish is never reported as clear', async () => {
  const { result } = await run('review-pr', 97, { ...cleanReview(), 'correctness and scope': null })
  assert.equal(result.outcome, 'review incomplete')
  assert.deepEqual(result.not_reviewed, ['correctness and scope'])
  const noChecks = await run('review-pr', 97, { ...cleanReview(), checks: null })
  assert.equal(noChecks.result.outcome, 'review incomplete')
})

test('review-pr: failing checks or a failed gate are reported as such', async () => {
  const failing = await run('review-pr', 97, { ...cleanReview(), checks: { passed: false, failed: ['interface check'], commit: HEAD } })
  assert.equal(failing.result.outcome, 'changes needed')
  const gate = await run('review-pr', 97, { ...cleanReview(), 'merge gate': { passed: false, failed: ['Codex review of this commit'], head: HEAD } })
  assert.equal(gate.result.outcome, 'review clear; merge gate not yet passed')
  const unread = await run('review-pr', 97, { 'merge gate': { passed: false, failed: [], error: 'HTTP 404' }, checks: PASS })
  assert.deepEqual([unread.result.outcome, unread.result.at], ['stopped', 'gate'])
})

test('review-pr: a reviewer, a second look or the checks that read another commit do not count', async () => {
  const stale = await run('review-pr', 97, { ...cleanReview(), evidence: { reviewed_commit: OTHER, findings: [finding()] } })
  assert.equal(stale.result.outcome, 'review incomplete')
  assert.deepEqual([stale.result.not_reviewed, stale.result.findings.length], [['evidence'], 0])
  const look = await run('review-pr', 97, { ...cleanReview(), evidence: { reviewed_commit: HEAD, findings: [finding()] }, 'docs/x.md*': { checked_commit: OTHER, stands: false, reason: 'not there' } })
  assert.equal(look.result.findings[0].second_look, 'not checked')
  assert.equal(look.result.outcome, 'changes needed')
  const checks = await run('review-pr', 97, { ...cleanReview(), checks: { passed: true, failed: [], commit: OTHER } })
  assert.equal(checks.result.outcome, 'review incomplete')
  const notRun = await run('review-pr', 97, { ...cleanReview(), checks: { passed: false, failed: [], error: 'git fetch origin pull/97/head: no route' } })
  assert.equal(notRun.result.outcome, 'review incomplete')
})

test('review-pr: stops if the gate does not name the head commit', async () => {
  const { result, labels } = await run('review-pr', 97, { 'merge gate': { passed: true, failed: [], head: 'main; rm -rf x' } })
  assert.deepEqual([result.outcome, result.at], ['stopped', 'gate'])
  assert.deepEqual(labels, ['merge gate'])
})

test('review-pr: reviewers and second looks work in their own checkout of the pull request', async () => {
  const { calls } = await run('review-pr', 97, { ...cleanReview(), evidence: { reviewed_commit: HEAD, findings: [finding()] }, 'docs/x.md*': STANDS })
  for (const call of calls.filter(c => c.label !== 'merge gate')) assert.equal(call.opts.isolation, 'worktree', call.label)
})

test('review-pr: posts the report only when asked', async () => {
  const { result, labels } = await run('review-pr', { pr: 97, post: true }, { ...cleanReview(), 'post the report': { posted: true } })
  assert.equal(labels.at(-1), 'post the report')
  assert.equal(result.posted, true)
})

// -------------------------------------------------------------- integrate-pr

const GATE_OK = { passed: true, failed: [], issue: 96, branch: 'claude/96-ease-deceleration', head: 'abc' }
const MERGED = { ...GATE_OK, merged: true, merge_commit: MERGE }

test('integrate-pr: a failed gate stops before any merge', async () => {
  const { result, labels, prompts } = await run('integrate-pr', 97, { 'merge gate': { passed: false, failed: ['no open Codex finding'] } })
  assert.deepEqual([result.outcome, result.at], ['not merged', 'gate'])
  assert.deepEqual(labels, ['merge gate'])
  assert.ok(!prompts.includes('--merge'))
})

test('integrate-pr: merges, checks main, closes the issue, deletes the branch, in that order', async () => {
  const { result, labels, calls } = await run('integrate-pr', 97, {
    'merge gate': GATE_OK, merge: MERGED, 'checks on main': PASS, 'close the issue': { ok: true }, 'delete the branch': { ok: true, detail: 'deleted' },
  })
  assert.deepEqual(labels, ['merge gate', 'merge', 'checks on main', 'close the issue', 'delete the branch'])
  assert.match(calls[1].prompt, /python3 tools\/delivery\/pr_gate\.py 97 --merge --json/)
  assert.ok(calls[2].prompt.includes(`python3 tools/delivery/run_checks.py --ref main --contains ${MERGE} --json`))
  assert.match(calls[3].prompt, /python3 tools\/delivery\/issue_status\.py 96 done --pr 97/)
  assert.match(calls[4].prompt, /python3 tools\/delivery\/pr_gate\.py 97 --delete-branch --json/)
  assert.equal(result.outcome, 'merged and closed')
  assert.equal(result.merge_commit, MERGE)
})

test('integrate-pr: if the merge is refused or does not finish, nothing follows', async () => {
  for (const merge of [{ ...GATE_OK, passed: false, failed: ['Codex review of this commit'], merged: false }, null, { passed: true, failed: [], error: 'HTTP 409' }]) {
    const { result, labels } = await run('integrate-pr', 97, { 'merge gate': GATE_OK, merge })
    assert.deepEqual([result.outcome, result.at], ['not merged', 'merge'])
    assert.deepEqual(labels, ['merge gate', 'merge'])
  }
})

test('integrate-pr: failing checks on main leave the issue open and the branch in place', async () => {
  const { result, labels, calls } = await run('integrate-pr', 97, {
    'merge gate': GATE_OK, merge: MERGED, 'checks on main': { passed: false, failed: ['interface check'], commit: MERGE }, 'record the blocker': { ok: true },
  })
  assert.deepEqual(labels, ['merge gate', 'merge', 'checks on main', 'record the blocker'])
  assert.match(calls[3].prompt, /issue_status\.py 96 review --pr 97 --blocker 'merged as c{40}, but checks fail on main: interface check'/)
  assert.equal(result.outcome, 'merged; issue left open')
})

test('integrate-pr: checks that did not run on the merged main never close the issue', async () => {
  const cases = [
    { passed: false, failed: [], error: 'git fetch origin main: no route' },
    { passed: true, failed: [] }, // no commit named
    null,
  ]
  for (const main of cases) {
    const { result, labels } = await run('integrate-pr', 97, { 'merge gate': GATE_OK, merge: MERGED, 'checks on main': main, 'record the blocker': { ok: true } })
    assert.equal(result.outcome, 'merged; issue left open')
    assert.ok(!labels.includes('close the issue') && !labels.includes('delete the branch'))
  }
  const noCommit = await run('integrate-pr', 97, { 'merge gate': GATE_OK, merge: { ...MERGED, merge_commit: '' }, 'record the blocker': { ok: true } })
  assert.equal(noCommit.result.outcome, 'merged; issue left open')
  assert.deepEqual(noCommit.labels, ['merge gate', 'merge', 'record the blocker'])
})

// ------------------------------------------------------------- deliver-issue

const START_OK = { passed: true, failed: [], title: 'Refactor the model source from the review findings', status: 'ready' }
const SHAPE_OK = { clear_enough: true, needs_owner_first: false, changes_live_model: false, changes_interface: false, why: 'Tools only.', plan: ['Move the paths', 'Run the checks'] }
const BUILT = { pushed: true, summary: 'Moved the paths.', checked: ['unittest: OK'], not_done: [] }
const HANDED = { pull_request: 110, url: 'https://example.invalid/110', status_set: true }
const BRANCH = 'claude/35-refactor-the-model-source'
const deliver = extra => ({ 'start rules': START_OK, 'is it workable': SHAPE_OK, claim: { ok: true }, 'make the change': BUILT, checks: PASS, 'open the pull request': HANDED, ...extra })

test('deliver-issue: the whole run, in order, on a branch named from the issue', async () => {
  const { result, labels, calls, prompts } = await run('deliver-issue', 35, deliver())
  assert.deepEqual(labels, ['start rules', 'is it workable', 'claim', 'make the change', 'checks, round 1', 'open the pull request'])
  assert.match(calls[0].prompt, /python3 tools\/delivery\/issue_waves\.py --issue 35 --json/)
  assert.match(calls[2].prompt, new RegExp(`issue_status\\.py 35 "in progress" --branch ${BRANCH} `))
  assert.ok(calls[3].prompt.includes(`git checkout -b ${BRANCH} origin/main`))
  assert.ok(calls[4].prompt.includes(`python3 tools/delivery/run_checks.py --ref ${BRANCH} --json`))
  assert.equal(calls[3].opts.isolation, 'worktree')
  assert.deepEqual([result.outcome, result.branch, result.pull_request, result.check_rounds], ['pull request ready for review', BRANCH, 110, 1])
  assert.deepEqual(result.next, ['/review-pr 110', '/integrate-pr 110'])
  assert.ok(!/--merge|pulls\/\d+\/merge/.test(prompts), 'delivery stops before merge')
  for (const call of calls) assert.match(call.prompt, /AGENTS\.md[^.]*"GitHub credentials"/, `step "${call.label}"`)
})

test('deliver-issue: an issue that fails a start rule is not claimed', async () => {
  const { result, labels } = await run('deliver-issue', 35, { 'start rules': { passed: false, failed: ['admitted as ready'] } })
  assert.deepEqual([result.outcome, result.at], ['stopped', 'can it start'])
  assert.deepEqual(labels, ['start rules'])
})

test('deliver-issue: stops, unclaimed, when the work is not for an agent in a clone', async () => {
  const cases = [
    [{ clear_enough: false }, /does not yet say clearly/],
    [{ needs_owner_first: true }, /from the owner first/],
    [{ changes_live_model: true }, /live 3D model/],
    [{ changes_interface: true, interface_decision_recorded: false }, /docs\/decisions\.md/],
  ]
  for (const [change, why] of cases) {
    const { result, labels } = await run('deliver-issue', 35, { 'start rules': START_OK, 'is it workable': { ...SHAPE_OK, ...change } })
    assert.equal(result.outcome, 'stopped')
    assert.match(result.stops.join(' '), why)
    assert.deepEqual(labels, ['start rules', 'is it workable'])
  }
  const decided = await run('deliver-issue', 35, deliver({ 'is it workable': { ...SHAPE_OK, changes_interface: true, interface_decision_recorded: true } }))
  assert.equal(decided.result.outcome, 'pull request ready for review')
})

test('deliver-issue: a change that was not pushed is recorded as the blocker', async () => {
  const { result, labels, calls } = await run('deliver-issue', 35, deliver({ 'make the change': { ...BUILT, pushed: false }, 'record the blocker': { ok: true } }))
  assert.deepEqual([result.outcome, result.at], ['stopped', 'build'])
  assert.equal(labels.at(-1), 'record the blocker')
  assert.match(calls.at(-1).prompt, /--blocker 'the change was not pushed'/)
})

test('deliver-issue: failing checks are fixed and run again', async () => {
  const checks = (p, o, time) => (time === 1 ? { passed: false, failed: ['interface check'], details: ['interface check: port face 0.7 mm out'] } : PASS)
  const { result, labels, calls } = await run('deliver-issue', 35, deliver({ checks, fix: { pushed: true } }))
  assert.deepEqual(labels.slice(4), ['checks, round 1', 'fix, round 1', 'checks, round 2', 'open the pull request'])
  assert.ok(calls[5].prompt.includes('port face 0.7 mm out'))
  assert.ok(calls[5].prompt.includes('Do not weaken, skip or delete a check'))
  assert.equal(result.check_rounds, 2)
})

test('deliver-issue: stops when a fix makes no progress, and opens no pull request', async () => {
  const same = { passed: false, failed: ['interface check'] }
  const { result, labels } = await run('deliver-issue', 35, deliver({ checks: same, fix: { pushed: true }, 'record the blocker': { ok: true } }))
  assert.deepEqual(labels.slice(4), ['checks, round 1', 'fix, round 1', 'checks, round 2', 'record the blocker'])
  assert.deepEqual([result.outcome, result.at, result.rounds], ['stopped', 'checks', 2])
})

test('deliver-issue: never runs the checks more than three times', async () => {
  const different = (p, o, time) => ({ passed: false, failed: [`check ${time}`] })
  const { result, labels } = await run('deliver-issue', 35, deliver({ checks: different, fix: { pushed: true }, 'record the blocker': { ok: true } }))
  assert.equal(labels.filter(l => l.startsWith('checks')).length, 3)
  assert.equal(labels.filter(l => l.startsWith('fix')).length, 2)
  assert.ok(!labels.includes('open the pull request'))
  assert.equal(result.rounds, 3)
})

test('deliver-issue: a fix that was not pushed ends the loop', async () => {
  const { labels } = await run('deliver-issue', 35, deliver({ checks: { passed: false, failed: ['x'] }, fix: { pushed: false }, 'record the blocker': { ok: true } }))
  assert.deepEqual(labels.slice(4), ['checks, round 1', 'fix, round 1', 'record the blocker'])
})

// -------------------------------------------------------------- ready-issues

const ORDER = { first_wave: [2, 5, 13, 18, 21, 46], later_waves: [[35], [7]], ring: [], underway: [5], one_at_a_time: [13] }
const judge = (ready, owner = false, model = false) => ({ title: 't', ready, missing: ready ? [] : ['acceptance'], needs_owner_first: owner, changes_live_model: model, why: 'w' })

test('ready-issues: sorts the first wave into what can start, and changes nothing', async () => {
  const { result, labels, prompts } = await run('ready-issues', undefined, {
    'issue order': ORDER, '#2': judge(false, true), '#13': judge(true), '#18': judge(true), '#21': judge(false), '#46': null,
  })
  assert.deepEqual(labels, ['issue order', '#2', '#13', '#18', '#21', '#46'])
  assert.deepEqual(result.can_start_now.map(r => r.issue), [18])
  assert.deepEqual(result.can_start_one_at_a_time.map(r => r.issue), [13])
  assert.deepEqual(result.needs_shaping.map(r => r.issue), [21])
  assert.deepEqual(result.needs_owner_first.map(r => r.issue), [2])
  assert.deepEqual(result.not_judged, [46])
  assert.deepEqual(result.already_under_way, [5])
  assert.deepEqual(result.later_waves, [[35], [7]])
  assert.match(prompts, /python3 tools\/delivery\/issue_waves\.py --numbers/)
  assert.ok(!/issue_status|-X (POST|PUT|PATCH|DELETE)|git push/.test(prompts), 'ready-issues must not change anything')
})

test('ready-issues: keeps to the limit and says what it left out', async () => {
  const { result, labels } = await run('ready-issues', { limit: 2 }, { 'issue order': ORDER, '#2': judge(true), '#13': judge(true) })
  assert.deepEqual(labels, ['issue order', '#2', '#13'])
  assert.deepEqual(result.not_judged, [18, 21, 46])
})

test('ready-issues: stops if the order could not be read', async () => {
  const { result, labels } = await run('ready-issues', undefined, { 'issue order': { first_wave: [], later_waves: [], ring: [], underway: [], one_at_a_time: [], error: 'gh: not found' } })
  assert.deepEqual([result.outcome, result.at], ['stopped', 'order'])
  assert.deepEqual(labels, ['issue order'])
})
