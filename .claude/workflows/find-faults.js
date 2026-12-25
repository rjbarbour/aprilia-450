export const meta = {
  name: 'find-faults',
  description: 'Trial, read-only: pin one pull request commit, list possible faults, keep only those a second agent cannot disprove',
}

// A trial of saved workflows (issue #124). Four agents at most, nothing changed.
//
//   /find-faults 111
//   /find-faults {"pr": 111, "commit": "24daf45e87aacf41750c8d0cc76f2a9761d55e81", "dir": "/path/to/the/clone"}
//
// Inputs, all but pr optional:
//   commit     read the pull request as it stood at this commit; without it, its newest commit
//   dir        the clone's folder, when the session's working folder is not the clone
//   checks     true to run tools/checks.sh at that commit in a temporary worktree; without it no check is run
//   pin_model  a model name for step 1, which only runs one command, for example "haiku"
//
// Steps: 1 pin the commit; 2 one reviewer lists possible faults while another agent lists every figure the
// change adds to a document with the status it is marked with; 3 a second reviewer must show each fault
// from the text. The script, not an agent, decides which figures lack one of the five statuses and which
// faults were shown.

const HEX40 = /^[0-9a-f]{40}$/
const MAX_FAULTS = 12
const MAX_FIGURES = 80
const STATUSES = ['measured', 'documented', 'calculated', 'recalled', 'assumed']

const input = typeof args === 'object' && args !== null ? args : { pr: args }
const pr = Number(input.pr)
const want = input.commit === undefined ? '' : String(input.commit)
const dir = input.dir === undefined ? '' : String(input.dir)
const runChecks = input.checks === true
const pinModel = input.pin_model === undefined ? '' : String(input.pin_model)
if (!Number.isInteger(pr) || pr < 1) return stopped('input', 'give a pull request number, for example /find-faults 111')
if (want && !HEX40.test(want)) return stopped('input', 'the commit must be all 40 characters of its hash')
if (dir && !/^\/[A-Za-z0-9_.\/-]+$/.test(dir)) return stopped('input', 'dir must be a full path made of letters, digits, dot, dash, underscore and slash')
if (pinModel && !/^[a-z0-9.-]+$/.test(pinModel)) return stopped('input', 'pin_model must be a model name in small letters')
const git = dir ? `git -C ${dir}` : 'git'

function stopped(at, why) {
  log(`Stopped at ${at}: ${why}`)
  return { outcome: 'stopped', at, why, pr }
}

// ---------------------------------------------------------------- step 1: pin the commit, run its checks

const CHECKS = `dir=$(mktemp -d)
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
${runChecks ? CHECKS : 'echo "STATE=not asked"'}`

phase('Pin')
const pinned = await agent(
  `This step only runs one command and copies what it prints. Do not review anything, do not fix anything, and do not run any other command.

Run this${dir ? '' : ' from the top folder of the repository'}, exactly as written, as one bash command:

\`\`\`bash
${PIN}
\`\`\`

${runChecks ? 'It reads from Git, adds a temporary worktree to run the checks in, and removes it.' : 'It only reads from Git.'} It fetches from GitHub only if the commit is not already in this clone. If it does fetch and this is the owner's computer, the section "GitHub credentials" in AGENTS.md applies to the fetch.

Copy its output into the answer: "state" from the STATE line, "why" from the WHY line if there is one, "commit" from COMMIT, "base" from BASE, "files" from every FILE line in order, "failed" from every FAILED line in order. If the command could not be run at all, answer state "not run" and say why.`,
  {
    label: 'pin',
    ...(pinModel ? { model: pinModel } : {}),
    schema: {
      type: 'object',
      required: ['state'],
      properties: {
        state: { type: 'string', enum: ['passed', 'failed', 'no check list', 'not asked', 'not run'] },
        why: { type: 'string' },
        commit: { type: 'string' },
        base: { type: 'string' },
        files: { type: 'array', items: { type: 'string' } },
        failed: { type: 'array', items: { type: 'string' } },
      },
    },
  },
)

if (!pinned) return stopped('pin', 'the step gave no answer')
if (pinned.state === 'not run') return stopped('pin', pinned.why || 'the command did not run')
if (!HEX40.test(pinned.commit || '') || !HEX40.test(pinned.base || '')) return stopped('pin', 'the step did not name the commit and its base')
if (want && pinned.commit !== want) return stopped('pin', `the step pinned ${pinned.commit}, not the commit asked for`)
const files = pinned.files || []
if (!files.length) return stopped('pin', 'the commit changes no file')

const commit = pinned.commit
const base = pinned.base
const checks = { state: pinned.state, failed: pinned.failed || [] }

const READING = `Pull request ${pr} of this repository, as it stood at commit ${commit}. It changes these files:

${files.map(f => `- ${f}`).join('\n')}

Read the change with \`${git} diff ${base} ${commit}\`, and a whole file as it stood with \`${git} show ${commit}:PATH\`. Read the rules with \`${git} show ${commit}:AGENTS.md\`.

Read only through Git commands that name this commit (diff, show, grep and ls-tree are enough). The files in the working folder may be a later version in which faults are already put right, so do not read them. Do not open the pull request on GitHub, its comments or its reviews, and do not look at any later commit. Change nothing: no edits, no commits, no comments.`

// ---------------------------------------------------------------- step 2: faults and figures, side by side

const FIND = `Review one change and list its possible faults.

${READING}

Go through the eight numbered rules under "Code Review Rules" in AGENTS.md one at a time, in order, and check the whole change against each before moving to the next. Then look for plain mistakes: a wrong figure, a calculation that does not do what it says, a statement that another line of the repository or the cited source contradicts.

List at most ${MAX_FAULTS} faults, the most serious first. A fault must be in a line this change adds or alters. Leave out anything that is only a matter of taste in the wording. For each one give the file, the line number in the file at this commit, the rule's number (0 for a plain mistake), one sentence saying what is wrong, and the exact text of the part of the line that shows it, copied from that one line. If you find none, answer with an empty list.`

const FIGURES = `List the figures that one change adds to documents, with the evidence status each is marked with. Do not judge them; only record what the text says.

${READING}

A document here is a file of prose: a file ending .md, or a text file of instructions. Leave out result files (anything under a folder named results-..., and files named results.md), data files and code.

A figure is a quantity the text states: a number with a unit, a count of parts, a ratio, a factor or a percentage. Leave out dates, version numbers, issue and decision numbers, section numbers, part numbers, file names and the names of sizes such as M8.

Take every figure in a line this change adds or alters, in the order they appear, up to ${MAX_FIGURES}. If one line states several figures of the same kind under one status, give them as one entry. For each entry give:
- the file and the line number in the file at this commit;
- "figure": the figure as written, with its unit;
- "status": the word the text itself uses to say what kind of evidence the figure is, copied as written, for example measured, documented, calculated, recalled, assumed, reported, estimated, claimed. Use the word that applies to this figure, whether it is beside the figure or in a sentence, heading or table column that plainly covers it. If the text gives none, answer with an empty string;
- "status_line": the line number where that word is, or 0;
- "source": what the text cites for the figure, copied as written (a file, a link, a numbered reference), or an empty string if it cites nothing.`

function findSchema() {
  return {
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
  }
}

function figuresSchema() {
  return {
    type: 'object',
    required: ['figures'],
    properties: {
      figures: {
        type: 'array',
        items: {
          type: 'object',
          required: ['file', 'line', 'figure', 'status', 'source'],
          properties: {
            file: { type: 'string' },
            line: { type: 'integer' },
            figure: { type: 'string' },
            status: { type: 'string' },
            status_line: { type: 'integer' },
            source: { type: 'string' },
          },
        },
      },
    },
  }
}

phase('Find')
const [review, listed] = await pipeline(['find', 'figures'], kind =>
  kind === 'find'
    ? agent(FIND, { label: 'find', schema: findSchema() })
    : agent(FIGURES, { label: 'figures', schema: figuresSchema() }),
)

if (!review) return stopped('find', 'the reviewer gave no answer')
const proposed = (review.faults || []).slice(0, MAX_FAULTS).map((f, i) => ({ id: i + 1, ...f }))

// The script decides which figures lack a status: the word must be one of the five in AGENTS.md.
function statusOf(word) {
  const w = String(word || '').toLowerCase()
  return STATUSES.find(s => new RegExp(`\\b${s}\\b`).test(w)) || ''
}
const figures = listed ? (listed.figures || []).slice(0, MAX_FIGURES) : []
const figuresFlagged = figures
  .map(f => {
    const why = []
    if (!String(f.status || '').trim()) why.push('no status')
    else if (!statusOf(f.status)) why.push(`status "${f.status}" is not one of the five`)
    if (!String(f.source || '').trim()) why.push('no source')
    return { ...f, why }
  })
  .filter(f => f.why.length)

// ---------------------------------------------------------------- step 3: a second reviewer must show each fault

let verdicts = []
if (proposed.length) {
  phase('Show')
  const second = await agent(
    `Another reviewer says the change below has these faults. Treat each as unproven. It counts only if you can show it from the text of the repository at this commit.

${READING}

The claimed faults:

${JSON.stringify(proposed, null, 2)}

For each fault:
1. Find the line that holds the quoted text. Give its number as "line" and copy the whole line, exactly, as "line_text". If the quoted text is nowhere in that file at this commit, the verdict is "disproved".
2. Decide the verdict:
   - "shown": the fault is real, and you can point to what proves it. Either a numbered rule in AGENTS.md that the line breaks as the rule is written (proof_kind "rule", proof_ref the rule's number), or another line of the repository at this commit that the line contradicts (proof_kind "other line", proof_ref FILE:LINE, proof_quote the exact text of that other line or part of it).
   - "opinion": the point is about wording, emphasis or what would be better, and no rule or other line settles it.
   - "disproved": the claim is wrong: the line was not added or altered by this change, the rule does not say what the claim needs, or the file already does what the claim says is missing.
   - "cannot tell": you could not check it.
3. Give one sentence of reason.

Answer with one entry for every id.`,
    {
      label: 'show',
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
                line: { type: 'integer' },
                line_text: { type: 'string' },
                verdict: { type: 'string', enum: ['shown', 'opinion', 'disproved', 'cannot tell'] },
                proof_kind: { type: 'string', enum: ['rule', 'other line', 'none'] },
                proof_ref: { type: 'string' },
                proof_quote: { type: 'string' },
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

// The same text whatever the spacing or Markdown marks round it.
function plain(text) {
  return String(text || '').replace(/[*_`]/g, '').replace(/\s+/g, ' ').trim()
}

const judged = proposed.map(f => {
  const v = verdicts.find(x => x.id === f.id)
  if (!v) return { ...f, verdict: 'not checked', reason: 'the second reviewer gave no verdict' }
  const out = { ...f, line: v.line || f.line, verdict: v.verdict, reason: v.reason, proof_kind: v.proof_kind || 'none', proof_ref: v.proof_ref || '', proof_quote: v.proof_quote || '' }
  if (v.verdict !== 'shown') return out
  // A fault stands only if the script can see the quote in the line the second reviewer copied, and a proof is named.
  if (!plain(f.quote) || !plain(v.line_text).includes(plain(f.quote))) return { ...out, verdict: 'not checked', reason: 'the quoted text is not in the line the second reviewer copied' }
  if (out.proof_kind === 'rule' && /[1-8]/.test(out.proof_ref)) return out
  if (out.proof_kind === 'other line' && plain(out.proof_ref) && plain(out.proof_quote)) return out
  return { ...out, verdict: 'not checked', reason: 'the second reviewer named no rule and no other line as proof' }
})
const group = name => judged.filter(f => f.verdict === name)
const survived = group('shown')
const opinion = group('opinion')
const disproved = group('disproved')
const notChecked = judged.filter(f => !['shown', 'opinion', 'disproved'].includes(f.verdict))

log(`Pull request ${pr} at ${commit.slice(0, 8)}: ${proposed.length} faults proposed, ${survived.length} shown, ${opinion.length} opinion, ${disproved.length} disproved, ${notChecked.length} not checked; ${figures.length} figures listed, ${figuresFlagged.length} flagged.`)

return {
  outcome: 'done',
  pr,
  commit,
  base,
  files,
  checks,
  steps: proposed.length ? ['pin', 'find', 'figures', 'show'] : ['pin', 'find', 'figures'],
  counts: {
    proposed: proposed.length,
    shown: survived.length,
    opinion: opinion.length,
    disproved: disproved.length,
    not_checked: notChecked.length,
    figures_listed: listed ? figures.length : null,
    figures_flagged: listed ? figuresFlagged.length : null,
  },
  survived,
  opinion,
  disproved,
  not_checked: notChecked,
  figures_flagged: figuresFlagged,
}
