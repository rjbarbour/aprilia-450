# Parts file

`parts.csv` lists the parts of both engine options: the modified original and the custom engine. [`bom.md`](bom.md) is the bill of materials. A script writes it from `parts.csv` and [`model/source/`](../model/source/), so do not edit it by hand.

```sh
python3 tools/bom/bom.py            # write data/bom.md
python3 tools/bom/bom.py --check    # fail if data/bom.md is out of date
python3 -m unittest discover tools/bom
```

The script needs Python 3.9 or later and nothing else.

## What each file holds

The model holds the quantity, material, process and size of every part it draws. Do not type them into `parts.csv`; the script rejects a quantity on a drawn part. `parts.csv` holds what the model cannot: where a part comes from, its maker's number, and what a supplier's page said.

The model is of the custom engine only. The modified original has no model, so its quantities are in `parts.csv`. Its list has only the parts that are expected to be changed, renewed or measured.

## Columns

| Column | Meaning |
|---|---|
| `id`, `option` | Together they name one line. `option` is `modified` or `custom` |
| `name`, `group` | What the part is and where it belongs |
| `action` | Modified original only: `keep`, `renew` (same part, new), `replace` (different part) or `add` |
| `source` | `xv` (standard XV part), `aprilia-bin` (Aprilia parts bin), `global-bin` (global parts bin), `off-the-shelf` or `custom` |
| `maker_number` | The number to order by. Blank where none has been chosen or read |
| `supplier`, `price`, `currency`, `availability` | What the supplier's page said |
| `checked`, `reference` | The date it was read, and the page |
| `model_file` | The part file in `model/source/`, without `.txt` |
| `model_size` | Picks out one size where a part file is used at several, such as `bore=25`. Parameter names are the part file's own |
| `quantity`, `quantity_status` | Parts that are not drawn. Status is measured, documented, calculated, recalled or assumed |
| `note` | Limits, alternatives and unchecked points |

Every drawn part must match exactly one line. The script stops if a part has none, has two, or if a line names a part the model no longer uses.

## Limits

- Every `source` is a proposal, not a choice. Most come from the [comparison of the two options](https://claude.ai/artifact/VBtHLsTUQm6XvUyZ4Knj2T). A global parts bin line names a kind of part to look for; no donor part has been checked for fit. A note says "unconfirmed" where no source gives a matching size or number.
- No line uses the Aprilia parts bin. A search on 2026-12-23 found that the hard-to-buy parts are shared only within this engine family (RXV, SXV and MXV), not with other Aprilia engines. It covered dealer fit lists and web searches, not Aprilia's full catalogue.
- Part numbers, prices and availability are documented: read on 2026-12-23, mostly from one dealer's pages for the 2008 bikes. Quantities marked documented on the modified engine come from those pages or the parts catalogues in [`MANIFEST.md`](../MANIFEST.md). "The catalogue" in a note means the 2009-2011 catalogues, which mark many parts as 450 or 550. The dealer's pages often do not. Check a number against the parts catalogue and the engine before ordering.
- The dealer's pages for the starter, alternator, oil tank, gear selector and cooling system have not been read.
- Mass per part is not included. It needs a build in 3D Builds.
