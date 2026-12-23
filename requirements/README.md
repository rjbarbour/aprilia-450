# Requirements and evidence

[`matrix.md`](matrix.md) shows, for each requirement and each engine, what test or calculation bears on it, whether it helps or counts against, and what is still missing. It answers "what have we shown so far?", not "is it finished?".

The records are kept with [Doorstop](https://github.com/doorstop-dev/doorstop), an open source requirements tool. It holds each record as a small text file in Git and checks the links between them.

```sh
pip install -r tools/requirements/requirements.txt
python3 tools/requirements/matrix.py            # write matrix.md
python3 tools/requirements/matrix.py --check    # fail if it is out of date
python3 -m unittest discover tools/requirements
```

It needs Python 3.10 or later.

## What each folder holds

| Folder | One file for each | Fields added to Doorstop's own |
|---|---|---|
| [`needs/`](needs/) | Requirement (`REQ`), quoted word for word from [`INTENT.md`](../INTENT.md) | `gap`: what evidence is still needed |
| [`evidence/`](evidence/) | Result (`EVD`), linked to every requirement it bears on | `engine`: `modified original` or `custom`. `result`: `supports`, `partial`, `against` or `unclear`. `status`: measured, documented, calculated, recalled or assumed. `source`: the files or issue comments that give the figures, one to a line, including the source of any figure it is compared with. `version`: the model version it was taken on, if any |

`INTENT.md` owns the requirements. Change one there first. The script then stops, because the quotation no longer matches, and names the record to update.

`measured` in a record includes figures measured on the model or a scan. Nothing has been measured on a built part.

## Adding a result

1. Record the finding on its issue or in its results file, as before. The record here is a summary and a link.
2. Add a file: `doorstop add EVD`, then `doorstop link EVD030 REQ008`, using the number it gives. Fill in the fields above.
3. Choose `result` for what was shown, not for what is hoped. Use `partial` when the result helps but leaves part of the requirement open, and `unclear` when there is no target to judge it against.
4. Run `doorstop review EVD030` and `doorstop clear EVD030`, then write the table. If either reports a change on a second run, run both once more; Doorstop tidies the file when it first saves it.

When a requirement's wording changes, Doorstop marks every result linked to it as suspect, and the script stops until each one has been read again and cleared. A result taken on another version of the model is labelled in the table.

## Limits

- The judgements in `result` are a reader's, made from the recorded finding. They have not been reviewed by an engine designer.
- The script does not notice when a results file changes after its record was written, unless the words the record quotes from it have gone. Quote the line that holds the figure, as the records for the cylinder model do.
- The proposals on issue #8 for a rev limit, idle speed and final drive are not requirements until the owner decides them, so they are not listed.
- The project's own rules, such as marking every figure's status, are in `AGENTS.md` and are not tracked here.
