export const meta = {
  name: 'find-faults',
  description: 'Trial, read-only: pin one pull request commit, list possible faults, keep only those a second agent cannot disprove',
}

// A trial of saved workflows (issue #124). Three fixed steps, three agents at most, nothing changed.
//
//   /find-faults 111
//   /find-faults {"pr": 111, "commit": "24daf45e87aacf41750c8d0cc76f2a9761d55e81"}
//
//   /find-faults {"pr": 111, "commit": "24daf45e87aacf41750c8d0cc76f2a9761d55e81", "dir": "/path/to/the/clone"}
//
// With no commit it reads the pull request's newest commit. Give a commit to read the pull request as it stood earlier.
// Give dir when the session's working folder is not the clone; every Git command then runs in that folder.
// It uses only what https://code.claude.com/docs/en/workflows showed on 2026-12-23:
// agent() with label and schema, phase(), log() and args.

const HEX40 = /^[0-9a-f]{40}$/
const MAX_FAULTS = 12

const input = typeof args === 'object' && args !== null ? args : { pr: args }
const pr = Number(input.pr)
const want = input.commit === undefined ? '' : String(input.commit)
if (!Number.isInteger(pr) || pr < 1) return stopped('input', 'give a pull request number, for example /find-faults 111')
const dir = input.dir === undefined ? '' : String(input.dir)
if (want && !HEX40.test(want)) return stopped('input', 'the commit must be all 40 characters of its hash')
if (dir && !/^\/[A-Za-z0-9_.\/-]+$/.test(dir)) return stopped('input', 'dir must be a full path made of letters, digits, dot, dash, underscore and slash')
const git = dir ? `git -C ${dir}` : 'git'

function stopped(at, why) {
  log(`Stopped at ${at}: ${why}`)
  return { outcome: 'stopped', at, why, pr }
}

// ---------------------------------------------------------------- step 1: pin the commit, run its checks

const PIN = `set -u
pr=${pr}
want='${want}'
stop() { echo "STATE=not run"; echo "WHY=$1"; exit 0; }
${dir ? `cd '${dir}' || stop "cannot enter ${dir}"
` : ''}git rev-parse --show-toplevel >/dev/null 2>&1 || stop "this folder is not a Git clone"
if [ -n "$want" ] && git cat-file -e "$want^{commit}" 2>/dev/null && git rev-parse -q --verify origin/main >/dev/null; then
  commit=$want
  main=$(git rev-parse origin/main)
else
  git fetch -q origin main || stop "git fetch origin main failed"
  main=$(git rev-parse FETCH_HEAD)
  git fetch -q origin "pull/$pr/head" || stop "git fetch origin pull/$pr/head failed"
  head=$(git rev-parse FETCH_HEAD)
  commit=\${want:-$head}
  git merge-base --is-ancestor "$commit" "$head" 2>/dev/null || stop "$commit is not a commit of pull request $pr"
fi
base=$(git merge-base "$commit" "$main") || stop "no common commit with main"
[ "$base" != "$commit" ] || stop "$commit is already part of main, so what it changed cannot be worked out"
echo "COMMIT=$commit"
echo "BASE=$base"
git diff --name-only "$base" "$commit" | sed 's/^/FILE=/'
dir=$(mktemp -d)
git worktree add -q --detach "$dir/tree" "$commit" || stop "git worktree add failed"
if [ -f "$dir/tree/tools/checks.sh" ]; then
  if (cd "$dir/tree" && bash tools/checks.sh) >"$dir/checks.log" 2>&1; then
    echo "STATE=passed"
  else
    echo "STATE=failed"
    sed -n '/^FAILED:/,$p' "$dir/checks.log" | sed '1d;s/^ *//;/^$/d;s/^/FAILED=/'
  fi
else
  echo "STATE=no check list"
fi
git worktree remove --force "$dir/tree"
rm -rf "$dir"`

phase('Checks')
const pinned = await agent(
  `This step only runs one command and copies what it prints. Do not review anything, do not fix anything, and do not run any other command.

Run this${dir ? '' : ' from the top folder of the repository'}, exactly as written, as one bash command:

\`\`\`bash
${PIN}
\`\`\`

It reads from Git and writes only to a temporary folder, which it removes. It fetches from GitHub only if the commit is not already in this clone. If it does fetch and this is the owner's computer, the section "GitHub credentials" in AGENTS.md applies to the fetch.

Copy its output into the answer: "state" from the STATE line, "why" from the WHY line if there is one, "commit" from COMMIT, "base" from BASE, "files" from every FILE line in order, "failed" from every FAILED line in order. If the command could not be run at all, answer state "not run" and say why.`,
  {
    label: 'pin and check',
    schema: {
      type: 'object',
      required: ['state'],
      properties: {
        state: { type: 'string', enum: ['passed', 'failed', 'no check list', 'not run'] },
        why: { type: 'string' },
        commit: { type: 'string' },
        base: { type: 'string' },
        files: { type: 'array', items: { type: 'string' } },
        failed: { type: 'array', items: { type: 'string' } },
      },
    },
  },
)

if (!pinned) return stopped('checks', 'the step gave no answer')
if (pinned.state === 'not run') return stopped('checks', pinned.why || 'the command did not run')
if (!HEX40.test(pinned.commit || '') || !HEX40.test(pinned.base || '')) return stopped('checks', 'the step did not name the commit and its base')
if (want && pinned.commit !== want) return stopped('checks', `the step pinned ${pinned.commit}, not the commit asked for`)
const files = pinned.files || []
if (!files.length) return stopped('checks', 'the commit changes no file')

const commit = pinned.commit
const base = pinned.base
const checks = { state: pinned.state, failed: pinned.failed || [] }

const READING = `Pull request ${pr} of this repository, as it stood at commit ${commit}. It changes these files:

${files.map(f => `- ${f}`).join('\n')}

Read the change with \`${git} diff ${base} ${commit}\`, and a whole file as it stood with \`${git} show ${commit}:PATH\`. Read the rules with \`${git} show ${commit}:AGENTS.md\`.

Read only through those Git commands. The files in the working folder may be a later version in which faults are already put right, so do not read them. Do not open the pull request on GitHub, its comments or its reviews, and do not look at any later commit. Change nothing: no edits, no commits, no comments.`

// ---------------------------------------------------------------- step 2: one reviewer lists possible faults

phase('Find')
const review = await agent(
  `Review one change and list its possible faults.

${READING}

Judge the change against the eight numbered rules under "Code Review Rules" in AGENTS.md, and for plain mistakes: a wrong figure, a calculation that does not do what it says, a statement the cited source does not support.

List at most ${MAX_FAULTS} faults, the most serious first. A fault must be in a line this change adds or alters. For each one give the file, the line number in the file at this commit, the rule's number (0 for a plain mistake), one sentence saying what is wrong, and the exact text of the line or part of the line that shows it. If you find none, answer with an empty list.`,
  {
    label: 'find',
    schema: {
      type: 'object',
      required: ['faults'],
      properties: {
        faults: {
          type: 'array',
          items: {
            type: 'object',
            required: ['file', 'line', 'rule', 'claim', 'quote'],
            properties: {
              file: { type: 'string' },
              line: { type: 'integer' },
              rule: { type: 'integer' },
              claim: { type: 'string' },
              quote: { type: 'string' },
            },
          },
        },
      },
    },
  },
)

if (!review) return stopped('find', 'the reviewer gave no answer')
const proposed = (review.faults || []).slice(0, MAX_FAULTS).map((f, i) => ({ id: i + 1, ...f }))

// ---------------------------------------------------------------- step 3: a second agent tries to disprove each one

let verdicts = []
if (proposed.length) {
  phase('Disprove')
  const second = await agent(
    `Another reviewer says the change below has these faults. Your job is to try to prove each one wrong.

${READING}

The claimed faults:

${JSON.stringify(proposed, null, 2)}

For each fault, find the line at this commit and test the claim against it and against the rule it names. A claim is disproved if the quoted text is not in the file at this commit, if the line was not added or altered by this change, if the rule does not say what the claim needs it to say, or if the file already does what the claim says is missing (for example the figure is marked and sourced nearby in a way the rule accepts). If you tried and could not disprove it, it stands. If you could not check it, say "cannot tell".

Answer with one verdict for every id, and one sentence of reason each.`,
    {
      label: 'disprove',
      schema: {
        type: 'object',
        required: ['verdicts'],
        properties: {
          verdicts: {
            type: 'array',
            items: {
              type: 'object',
              required: ['id', 'verdict', 'reason'],
              properties: {
                id: { type: 'integer' },
                verdict: { type: 'string', enum: ['stands', 'disproved', 'cannot tell'] },
                reason: { type: 'string' },
              },
            },
          },
        },
      },
    },
  )
  verdicts = (second && second.verdicts) || []
}

// ---------------------------------------------------------------- result

const judged = proposed.map(f => {
  const v = verdicts.find(x => x.id === f.id)
  return { ...f, verdict: v ? v.verdict : 'not checked', reason: v ? v.reason : 'the second agent gave no verdict' }
})
const survived = judged.filter(f => f.verdict === 'stands')
const disproved = judged.filter(f => f.verdict === 'disproved')
const notChecked = judged.filter(f => f.verdict !== 'stands' && f.verdict !== 'disproved')

log(`Pull request ${pr} at ${commit.slice(0, 8)}: checks ${checks.state}; ${proposed.length} proposed, ${survived.length} stand, ${disproved.length} disproved, ${notChecked.length} not checked.`)

return {
  outcome: 'done',
  pr,
  commit,
  base,
  files,
  checks,
  steps: proposed.length ? ['pin and check', 'find', 'disprove'] : ['pin and check', 'find'],
  counts: { proposed: proposed.length, stand: survived.length, disproved: disproved.length, not_checked: notChecked.length },
  survived,
  disproved,
  not_checked: notChecked,
}
