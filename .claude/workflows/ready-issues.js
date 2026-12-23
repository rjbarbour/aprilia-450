export const meta = {
  name: 'ready-issues',
  description: 'Work out which open issues can start now from their "blocked by" links, and judge each of those against the ready rules. Reads only; changes no issue.',
  phases: [{ title: 'Order' }, { title: 'Ready check' }],
}

// Ready admission: Standard, Definition of Ready; Adaptive Agentic Software Delivery, sections 7 and 12.
// Usage: /ready-issues   or   /ready-issues {"limit": 10}

const input = typeof args === 'object' && args !== null && !Array.isArray(args) ? args : {}
const LIMIT = Number.isInteger(input.limit) && input.limit > 0 ? input.limit : 20

phase('Order')
const order = await agent(`You are one mechanical step of a saved workflow. Run this from the repository root, once, exactly as written:

python3 tools/delivery/issue_waves.py --numbers

GitHub access: where \`gh\` already has access to this repository, as in a Claude cloud session, run it as written. On the owner's computer, AGENTS.md (section "GitHub credentials") applies: run the same command inside the identity-gated batch that runbook gives, so that the command receives the token as GH_TOKEN, and change nothing else about it.

It prints one JSON object. Answer with values copied exactly from that object. Do not run anything else. If the command cannot be run, set "error" to what happened and leave the lists empty.`, {
  label: 'issue order',
  phase: 'Order',
  model: 'sonnet',
  schema: {
    type: 'object',
    required: ['first_wave', 'later_waves', 'ring', 'underway', 'one_at_a_time'],
    properties: {
      first_wave: { type: 'array', items: { type: 'integer' } },
      later_waves: { type: 'array', items: { type: 'array', items: { type: 'integer' } } },
      ring: { type: 'array', items: { type: 'integer' } },
      underway: { type: 'array', items: { type: 'integer' } },
      one_at_a_time: { type: 'array', items: { type: 'integer' } },
      error: { type: 'string' },
    },
  },
})
if (!order || order.error) return { outcome: 'stopped', at: 'order', reason: order ? order.error : 'The step did not finish.' }

const underway = new Set(order.underway)
const exclusive = new Set(order.one_at_a_time)
const waiting = order.first_wave.filter(n => !underway.has(n)).sort((a, b) => a - b)
const toJudge = waiting.slice(0, LIMIT)
log(`${order.first_wave.length} issues have no open blocker; ${toJudge.length} to judge, ${order.first_wave.length - waiting.length} already under way`)

phase('Ready check')
const judged = await pipeline(toJudge, n => agent(`Judge whether issue #${n} of this repository is ready to be worked on. Read it (gh api repos/{owner}/{repo}/issues/${n}) with its comments, and AGENTS.md. For GitHub access on the owner's computer, follow AGENTS.md, section "GitHub credentials". Change nothing.

Ready means all of these:
- the outcome is specific and someone could tell when it has been reached;
- scope and exclusions are stated;
- the acceptance criteria can each be checked;
- it is small enough for one branch and one pull request;
- nothing it depends on is undecided.

"missing" lists what is absent, in a few words each. "needs_owner_first" is true if it cannot be finished without a measurement, a decision or a file that only the owner can give. "changes_live_model" is true if it needs a change to the CAD model, which is edited in claude.ai and not from a clone. "why" is one or two sentences the owner can read without the issue open.`, {
  label: `#${n}`,
  phase: 'Ready check',
  model: 'sonnet',
  schema: {
    type: 'object',
    required: ['title', 'ready', 'missing', 'needs_owner_first', 'changes_live_model', 'why'],
    properties: {
      title: { type: 'string' },
      ready: { type: 'boolean' },
      missing: { type: 'array', items: { type: 'string' } },
      needs_owner_first: { type: 'boolean' },
      changes_live_model: { type: 'boolean' },
      why: { type: 'string' },
    },
  },
}))

const rows = toJudge.map((n, i) => (judged[i] ? { issue: n, ...judged[i], one_at_a_time: exclusive.has(n) || judged[i].changes_live_model } : { issue: n, not_judged: true }))
const done = rows.filter(r => !r.not_judged)

return {
  outcome: 'read only; no issue changed',
  can_start_now: done.filter(r => r.ready && !r.needs_owner_first && !r.one_at_a_time),
  can_start_one_at_a_time: done.filter(r => r.ready && !r.needs_owner_first && r.one_at_a_time),
  needs_shaping: done.filter(r => !r.ready && !r.needs_owner_first),
  needs_owner_first: done.filter(r => r.needs_owner_first),
  not_judged: rows.filter(r => r.not_judged).map(r => r.issue).concat(waiting.slice(LIMIT)),
  already_under_way: order.first_wave.filter(n => underway.has(n)),
  later_waves: order.later_waves,
  ring: order.ring,
  note: 'Moving an issue to "status: ready" is the owner\'s or the coordinator\'s step: python3 tools/delivery/issue_status.py N ready',
}
