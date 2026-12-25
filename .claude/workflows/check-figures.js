export const meta = {
  name: 'check-figures',
  description: 'Trial, read-only: list the figures one pull request commit states in its documents and compare each with the committed result it comes from',
}

// A trial of saved workflows (issue #124). Three agents at most, nothing changed.
//
//   /check-figures 257
//   /check-figures {"pr": 257, "commit": "a676ffb05244e12a961fcd7e2c379b0afc3edd53", "dir": "/path/to/the/clone"}
//
// Inputs are the same as for /find-faults: pr, and optionally commit, dir, checks and pin_model.
//
// Steps: 1 pin the commit; 2 one agent lists each figure the change states in a document that should come
// from a result, a data file or the model source in the repository; 3 a second agent finds each figure in
// those files at the same commit and copies the line. The script, not an agent, compares the two numbers.

const HEX40 = /^[0-9a-f]{40}$/
const MAX_CLAIMS = 40

const input = typeof args === 'object' && args !== null ? args : { pr: args }
const pr = Number(input.pr)
const want = input.commit === undefined ? '' : String(input.commit)
const dir = input.dir === undefined ? '' : String(input.dir)
const runChecks = input.checks === true
const pinModel = input.pin_model === undefined ? '' : String(input.pin_model)
if (!Number.isInteger(pr) || pr < 1) return stopped('input', 'give a pull request number, for example /check-figures 257')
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

// ---------------------------------------------------------------- step 2: what the documents state

phase('State')
const stated = await agent(
  `List the figures that one change states in its documents and that should come from a file of the repository. Do not check them; only record what the text says.

${READING}

A document here is a file of prose: a file ending .md, or a text file of instructions. A source file is where a figure is produced or defined: a result file (anything under a folder named results-..., a file named results.md), a data file (.csv, .json, .yml) or the model source. Do not list figures that are stated only in a source file.

Take the lines this change adds or alters in documents, in order. List each figure that the text says is calculated, measured in the model or taken from a named file of the repository, or that it gives next to a link to such a file: a mass, a factor, a force, a stress, a temperature, a size, a count. Leave out figures from outside the repository (a manual, a paper, a web page), targets and assumptions that someone chose, dates, version numbers, issue and decision numbers, and part numbers. List at most ${MAX_CLAIMS}; if there are more, take the ones nearest to a link to a result file first.

For each figure give:
- "file" and "line": where the document states it, at this commit;
- "quote": the exact text of the part of that line that states it;
- "value": the number alone, exactly as written, for example 1.56 or 2,265 or 40.50. One entry for each number;
- "unit": the unit as written, or an empty string for a factor or a count;
- "what": a few words saying what the figure is, with enough detail to tell it from the others, for example "lowest fatigue factor of the head at 9,000 rpm and full throttle, finer mesh";
- "source": the source file the text names for it, as a path from the top of the repository, or an empty string if the text names none.`,
  {
    label: 'state',
    schema: {
      type: 'object',
      required: ['figures'],
      properties: {
        figures: {
          type: 'array',
          items: {
            type: 'object',
            required: ['file', 'line', 'quote', 'value', 'unit', 'what', 'source'],
            properties: {
              file: { type: 'string' },
              line: { type: 'integer' },
              quote: { type: 'string' },
              value: { type: 'string' },
              unit: { type: 'string' },
              what: { type: 'string' },
              source: { type: 'string' },
            },
          },
        },
      },
    },
  },
)

if (!stated) return stopped('state', 'the step gave no answer')
const claims = (stated.figures || []).slice(0, MAX_CLAIMS).map((f, i) => ({ id: i + 1, ...f }))

// ---------------------------------------------------------------- step 3: what the committed files hold

let lookups = []
if (claims.length) {
  phase('Look up')
  const found = await agent(
    `A change states the figures below in its documents. For each one, find the same figure in the source files of the repository at the same commit, and copy what the file holds. Do not decide whether the two agree; that is done afterwards.

${READING}

A source file is a result file (anything under a folder named results-..., a file named results.md), a data file (.csv, .json, .yml) or the model source. A document that repeats the figure is not a source.

The figures:

${JSON.stringify(claims.map(c => ({ id: c.id, stated_in: `${c.file}:${c.line}`, what: c.what, unit: c.unit, source: c.source })), null, 2)}

The stated numbers are left out on purpose. Work from "what" and "source": open the named source file at this commit, or search the source files if none is named, and find the line that gives this quantity. For each id answer:
- "found": "yes" if a source file gives this quantity, "no" if you searched and none does;
- "source_file" and "source_line": where it is;
- "source_text": that whole line, copied exactly;
- "value": the number that line gives for this quantity, exactly as written there;
- "unit": the unit it is in there;
- "value_in_stated_unit": the same number in the unit shown above for this id, if the two units differ (for example 2265 g is 2.265 kg); otherwise the same as "value";
- "note": one sentence if anything about the match is uncertain, for example several lines could be meant; otherwise an empty string.

Answer with one entry for every id.`,
    {
      label: 'look up',
      schema: {
        type: 'object',
        required: ['lookups'],
        properties: {
          lookups: {
            type: 'array',
            items: {
              type: 'object',
              required: ['id', 'found'],
              properties: {
                id: { type: 'integer' },
                found: { type: 'string', enum: ['yes', 'no'] },
                source_file: { type: 'string' },
                source_line: { type: 'integer' },
                source_text: { type: 'string' },
                value: { type: 'string' },
                unit: { type: 'string' },
                value_in_stated_unit: { type: 'string' },
                note: { type: 'string' },
              },
            },
          },
        },
      },
    },
  )
  lookups = (found && found.lookups) || []
}

// ---------------------------------------------------------------- the comparison, done by the script

// "2,265" and "40.50" as numbers, with the count of decimal places written.
function number(text) {
  const t = String(text === undefined || text === null ? '' : text).replace(/[,\s]/g, '').replace(/^\+/, '').replace(/\u2212/g, '-')
  if (!/^-?\d+(\.\d+)?$/.test(t)) return null
  return { n: Number(t), places: t.includes('.') ? t.split('.')[1].length : 0 }
}

// The stated figure agrees if the file's figure rounds to it at the precision the document wrote.
function compare(claim, look) {
  if (!look) return { result: 'not looked up', why: 'the second agent gave no answer for it' }
  if (look.found !== 'yes') return { result: 'not found', why: look.note || 'no source file gives it' }
  const said = number(claim.value)
  const held = number(look.value_in_stated_unit === undefined || look.value_in_stated_unit === '' ? look.value : look.value_in_stated_unit)
  const raw = number(look.value)
  if (!said) return { result: 'not compared', why: `the stated value "${claim.value}" is not a plain number` }
  if (!held) return { result: 'not compared', why: `the value found, "${look.value_in_stated_unit || look.value}", is not a plain number` }
  // The script checks that the number the agent read is in the line it copied.
  const digits = t => String(t || '').replace(/[,\s]/g, '')
  if (!raw || !digits(look.source_text).includes(digits(look.value))) return { result: 'not compared', why: 'the value is not in the line the second agent copied' }
  const converted = raw.n !== held.n
  const places = Math.min(said.places, held.places)
  const unit = Math.pow(10, -places)
  const agrees = Math.abs(held.n - said.n) <= unit / 2 + unit * 1e-9
  return { result: agrees ? 'agrees' : 'differs', converted, why: '' }
}

const compared = claims.map(c => {
  const look = lookups.find(x => x.id === c.id)
  const verdict = compare(c, look)
  return {
    id: c.id,
    stated_in: `${c.file}:${c.line}`,
    what: c.what,
    stated: `${c.value}${c.unit ? ' ' + c.unit : ''}`,
    quote: c.quote,
    found: look && look.found === 'yes' ? `${look.value}${look.unit ? ' ' + look.unit : ''}` : '',
    found_in: look && look.found === 'yes' ? `${look.source_file}:${look.source_line}` : '',
    source_text: (look && look.source_text) || '',
    note: (look && look.note) || '',
    ...verdict,
  }
})
const of = name => compared.filter(c => c.result === name)
const differs = of('differs')
const agrees = of('agrees')
const notFound = of('not found')
const notCompared = compared.filter(c => !['differs', 'agrees', 'not found'].includes(c.result))

log(`Pull request ${pr} at ${commit.slice(0, 8)}: ${claims.length} figures stated; ${agrees.length} agree, ${differs.length} differ, ${notFound.length} not found, ${notCompared.length} not compared.`)

return {
  outcome: 'done',
  pr,
  commit,
  base,
  files,
  checks,
  steps: claims.length ? ['pin', 'state', 'look up'] : ['pin', 'state'],
  counts: { stated: claims.length, agree: agrees.length, differ: differs.length, not_found: notFound.length, not_compared: notCompared.length },
  differs,
  not_found: notFound,
  not_compared: notCompared,
  agrees: agrees.map(c => ({ id: c.id, stated_in: c.stated_in, stated: c.stated, found: c.found, found_in: c.found_in, converted: c.converted })),
}
