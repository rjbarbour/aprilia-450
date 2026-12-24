#!/usr/bin/env python3
"""Join data/parts.csv to the model source and write data/bom.md.

    python3 tools/bom/bom.py           write data/bom.md
    python3 tools/bom/bom.py --check   write nothing; fail if data/bom.md is out of date

Standard library only. Quantity, material and process of a drawn part come from
model/source/. Everything else comes from data/parts.csv. See data/README.md.
"""
import argparse
import collections
import csv
import datetime
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
COLUMNS = ["id", "option", "name", "group", "action", "source", "maker_number", "supplier",
           "price", "currency", "checked", "availability", "reference", "model_file",
           "model_size", "quantity", "quantity_status", "note"]
OPTIONS = {"modified": "Modified original", "custom": "Custom engine"}
SOURCES = {"xv": "Standard XV part", "aprilia-bin": "Aprilia parts bin",
           "global-bin": "Global parts bin", "off-the-shelf": "Off the shelf", "custom": "Custom"}
ACTIONS = {"keep", "renew", "replace", "add"}
STATUSES = {"measured", "documented", "calculated", "recalled", "assumed"}

USE = re.compile(r'^\s*use (\w+) = (part|assembly)\("([^"]+)"(.*)\)\s*$')
OPTION = re.compile(r'(\w+): (-?[\d.]+)(?: deg)?(?=\s*(?:,|$))')
PARAM = re.compile(r'^\s*param (\w+): \w+ = (-?[\d.]+)', re.M)
LET = re.compile(r'^\s*let (\w+) = (.+?)\s*(?://.*)?$', re.M)


class Problem(Exception):
    """The inputs do not agree, or the script cannot read them."""


def number(text):
    return f"{float(text):g}"


def read_part(source, name):
    """What a part file says about itself, or None for a helper with no shape."""
    path = source / f"{name}.txt"
    if not path.exists():
        raise Problem(f"{name} is used by the model but {path.name} does not exist")
    text = path.read_text(encoding="utf-8")

    def first(pattern):
        found = re.search(pattern, text, re.M)
        return found[1].strip() if found else ""

    made = first(r"^\s*(made by .+)$")
    bought = bool(re.search(r"^\s*bought\s*$", text, re.M))
    if not made and not bought:
        if first(r'^\s*(material ".+)$'):
            raise Problem(f"{name} has a material but is marked neither bought nor made")
        return None
    return {"material": first(r'^\s*material "([^"]+)"'),
            "process": "bought" if bought else re.sub(r'^made by | as ".*$|"', "", made),
            "designation": first(r'^\s*designation "([^"]*)"'),
            "params": {k: number(v) for k, v in PARAM.findall(text)},
            "lets": LET.findall(text)}


def describe(name, fact, sizes):
    """The part's designation with its sizes filled in, including those the part file works out from others."""
    known = dict(sizes)
    for size, sum_ in fact["lets"]:
        filled = re.sub(r"[A-Za-z_]\w*", lambda m: known.get(m[0], m[0]), sum_)
        if re.fullmatch(r"[\d.\s()+*/-]+", filled):          # plain arithmetic only; any other sum is left out
            known[size] = f"{round(eval(filled, {'__builtins__': {}}), 3):g}"
    missing = [size for size in re.findall(r"\{(\w+)\}", fact["designation"]) if size not in known]
    if missing:
        raise Problem(f"{name}: the designation names {', '.join(missing)}, which the script cannot work out")
    return re.sub(r"\{(\w+)\}", lambda m: known[m[1]], fact["designation"])


def read_model(source):
    """Count the drawn parts: {(part file, its sizes): quantity}, and the facts of each file."""
    facts, count = {}, collections.Counter()

    def walk(assembly, times):
        path = source / f"{assembly}.txt"
        text = path.read_text(encoding="utf-8")
        own = dict(PARAM.findall(text))
        for line in text.splitlines():
            if not re.match(r"\s*use ", line):
                continue
            found = USE.match(re.sub(r"\s*//.*$", "", line))
            if not found:
                raise Problem(f"{path.name}: cannot read {line.strip()!r}")
            _, kind, name, rest = found.groups()
            # An assembly may hand one of its own sizes on to a part; the drawn state has that size's default
            rest = re.sub(r"(?<=: )(\w+)\b", lambda m: own.get(m[1], m[1]), rest)
            given = dict(OPTION.findall(rest))
            copies = int(given.pop("copies", 1))
            left = OPTION.sub("", rest).replace(",", "").strip()
            if left or (kind == "assembly" and given):
                raise Problem(f"{path.name}: cannot read the options in {line.strip()!r}")
            if kind == "assembly":
                walk(name, times * copies)
                continue
            if name not in facts:
                facts[name] = read_part(source, name)
            if facts[name] is None:
                continue
            sizes = {**facts[name]["params"], **{k: number(v) for k, v in given.items()}}
            count[name, tuple(sorted(sizes.items()))] += times * copies

    walk("main.asm", 1)
    unused = sorted({p.stem for p in source.glob("*.part.txt")} - set(facts))
    if unused:
        raise Problem(f"part files the model does not use: {', '.join(unused)}")
    return facts, count


def read_parts(path):
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        if reader.fieldnames != COLUMNS:
            raise Problem(f"{path.name}: the columns should be {', '.join(COLUMNS)}")
        rows = list(reader)
    faults, seen = [], set()
    for line, row in enumerate(rows, 2):
        def fault(text):
            faults.append(f"{path.name}, record {line - 1} ({row['id']}): {text}")

        if None in row or None in row.values():
            faults.append(f"{path.name}, record {line - 1}: wrong number of columns")
            continue
        if not row["id"] or not row["name"] or not row["group"]:
            fault("id, name and group are needed")
        if (row["id"], row["option"]) in seen:
            fault(f"a second line for the option {row['option']}")
        seen.add((row["id"], row["option"]))
        if row["option"] not in OPTIONS:
            fault(f"option {row['option']!r}")
        if row["source"] not in SOURCES:
            fault(f"source {row['source']!r}")
        if (row["option"] == "modified") != (row["action"] in ACTIONS):
            fault("a modified line needs an action, and a custom line has none")
        if row["model_file"]:
            if row["option"] != "custom":
                fault("the model is of the custom engine, so only its lines name a model file")
            if row["quantity"] or row["quantity_status"]:
                fault("quantity comes from the model, so leave it blank")
        elif row["model_size"]:
            fault("model_size needs a model_file")
        elif row["quantity"]:
            if not re.fullmatch(r"[1-9]\d*", row["quantity"]):
                fault(f"quantity {row['quantity']!r}")
            if row["quantity_status"] not in STATUSES:
                fault(f"quantity_status should be one of {', '.join(sorted(STATUSES))}")
        elif row["quantity_status"]:
            fault("quantity_status without a quantity")
        if row["price"]:
            if not re.fullmatch(r"\d+(\.\d\d)?", row["price"]):
                fault(f"price {row['price']!r}")
            if not row["currency"]:
                fault("a price needs its currency")
        if (row["price"] or row["supplier"] or row["availability"]) and not (
                row["checked"] and row["reference"].startswith("https://")):
            fault("a supplier, price or availability needs the date and the page it was read on")
        if row["checked"]:
            try:
                datetime.date.fromisoformat(row["checked"])
            except ValueError:
                fault(f"date {row['checked']!r}")
    if faults:
        raise Problem("\n".join(faults))
    return rows


def wanted_sizes(row):
    if not row["model_size"]:
        return {}
    try:
        return {k: number(v) for k, v in (pair.split("=") for pair in row["model_size"].split())}
    except ValueError:
        raise Problem(f"{row['id']}: model_size {row['model_size']!r} should read like 'bore=25'")


def join(rows, facts, count):
    """Give each drawn part its one line in the parts file. Returns {id: [(text, quantity)]}."""
    faults, lines = [], collections.defaultdict(collections.Counter)
    drawn = [row for row in rows if row["model_file"]]
    for (name, sizes), quantity in sorted(count.items()):
        sizes = dict(sizes)
        fits = [row for row in drawn if row["model_file"] == name
                and wanted_sizes(row).items() <= sizes.items()]
        if len(fits) != 1:
            shown = " ".join(f"{k}={v}" for k, v in sizes.items())
            faults.append(f"{name} ({shown}) matches {len(fits)} lines of the parts file, not 1")
            continue
        text = describe(name, facts[name], sizes)
        lines[fits[0]["id"]][text] += quantity
    for row in drawn:
        if row["id"] not in lines and not faults:
            faults.append(f"{row['id']}: the model does not use {row['model_file']} {row['model_size']}".strip())
    if faults:
        raise Problem("\n".join(faults))
    return lines


def cell(text):
    return str(text).replace("|", "\\|")


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)] + [
        "| " + " | ".join(cell(c) for c in row) + " |" for row in rows]


def supply(row):
    price = f"{row['currency']} {row['price']}" if row["price"] else ""
    where = f"[{row['supplier']}]({row['reference']})" if row["supplier"] else ""
    said = ", ".join(t for t in (row["availability"], price) if t)
    return ": ".join(t for t in (where, said) if t)


def note(row):
    """The note, with its page where no supplier link already carries it."""
    if row["reference"] and not row["supplier"]:
        return f"{row['note']}. [Referenced page]({row['reference']}), read {row['checked']}"
    return row["note"]


def write(rows, facts, count, lines):
    custom = [r for r in rows if r["option"] == "custom"]
    modified = [r for r in rows if r["option"] == "modified"]
    drawn = [r for r in custom if r["model_file"]]
    undrawn = [r for r in custom if not r["model_file"]]
    out = ["# Bill of materials", "",
           "Written by `python3 tools/bom/bom.py` from `data/parts.csv` and `model/source/`. "
           "Do not edit it by hand; [`README.md`](README.md) says how to change it.", "",
           "This is a draft for a design study. Sources are proposals, not choices. "
           "Prices and availability are documented: they are what the linked page said on the date in the parts file, "
           "and they will change. Whether they include VAT was not recorded.", "",
           "## Summary", ""]
    out += table(["", *OPTIONS.values()], [
        ["Lines", len(modified), len(custom)],
        ["Bodies counted in the model", "no model", sum(count.values())],
        *[[label, sum(r["source"] == key for r in modified), sum(r["source"] == key for r in custom)]
          for key, label in SOURCES.items()]])
    out += ["", "The rows from \"Standard XV part\" down count lines, not pieces.", "",
            "## Custom engine: drawn parts", "",
            "Quantity is calculated: the script counts the bodies in the model. "
            "Material, process and every size in a description are assumed: they are draft values in the model, "
            "not checked against a supplier or a maker's drawing."]
    for group in dict.fromkeys(r["group"] for r in drawn):
        body = []
        for row in (r for r in drawn if r["group"] == group):
            fact = facts[row["model_file"]]
            for text, quantity in sorted(lines[row["id"]].items()):
                body.append([row["name"], quantity, text, fact["material"], fact["process"],
                             SOURCES[row["source"]], row["maker_number"], note(row)])
        out += ["", f"### {group}", ""] + table(
            ["Part", "Qty", "Description to order by", "Material", "Process in the model", "Source",
             "Maker's number", "Note"], body)
    out += ["", "## Custom engine: parts not drawn", ""] + table(
        ["Part", "Group", "Qty", "Quantity is", "Source", "Maker's number", "Note"],
        [[r["name"], r["group"], r["quantity"] or "?", r["quantity_status"], SOURCES[r["source"]],
          r["maker_number"], note(r)] for r in undrawn])
    out += ["", "## Modified original", "",
            "Only parts that are expected to be changed, renewed or measured are listed."]
    for group in dict.fromkeys(r["group"] for r in modified):
        out += ["", f"### {group}", ""] + table(
            ["Part", "Qty", "Quantity is", "Action", "Source", "Maker's number", "Supply", "Note"],
            [[r["name"], r["quantity"] or "?", r["quantity_status"], r["action"], SOURCES[r["source"]],
              r["maker_number"], supply(r), note(r)] for r in modified if r["group"] == group])

    def names(chosen):
        return "; ".join(r["name"] for r in chosen) or "none"

    gaps = []
    for option, chosen in (("modified", modified), ("custom", custom)):
        gaps += [
            [OPTIONS[option], "Bought part with no maker's number",
             names(r for r in chosen if r["source"] != "custom" and not r["maker_number"])],
            [OPTIONS[option], "Quantity not known",
             names(r for r in chosen if not r["model_file"] and not r["quantity"])]]
    gaps += [
        [OPTIONS["modified"], "Needs renewing or adding, but listed as no longer available",
         names(r for r in modified if r["action"] != "keep" and r["availability"] == "no longer available")],
        [OPTIONS["custom"], "Model says made, source says bought",
         names(r for r in drawn if facts[r["model_file"]]["process"] != "bought" and r["source"] != "custom")],
        [OPTIONS["custom"], "Model says bought, source says custom",
         names(r for r in drawn if facts[r["model_file"]]["process"] == "bought" and r["source"] == "custom")]]
    out += ["", "## Gaps", ""] + table(["Option", "Gap", "Parts"], gaps)
    return "\n".join(out) + "\n"


def build(root=ROOT):
    facts, count = read_model(root / "model" / "source")
    rows = read_parts(root / "data" / "parts.csv")
    return write(rows, facts, count, join(rows, facts, count)), count


def main():
    options = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    options.add_argument("--check", action="store_true", help="fail if data/bom.md is out of date")
    check = options.parse_args().check
    target = ROOT / "data" / "bom.md"
    try:
        text, count = build()
    except Problem as problem:
        sys.exit(str(problem))
    if check:
        if not target.exists() or target.read_text(encoding="utf-8") != text:
            sys.exit("data/bom.md is out of date: run python3 tools/bom/bom.py")
        print("data/bom.md is up to date")
    else:
        target.write_text(text, encoding="utf-8")
        print("wrote data/bom.md")
    print(f"{sum(count.values())} bodies from {len({name for name, _ in count})} part files")


if __name__ == "__main__":
    main()
