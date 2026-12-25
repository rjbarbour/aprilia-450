#!/usr/bin/env python3
"""Compare rebuilt results with a copy taken before the rebuild.

    python3 tools/compare_results.py BEFORE AFTER

BEFORE and AFTER are folders. All text must match exactly and both must hold the same files. A number
may differ by rounding: by no more than 0.05% of its size, or, for a number with decimals, by one in
its last place if that is within 1%. These limits are assumed, from the differences seen between
machines (issue #134). In an array file (.npz) the same arrays must be there, and a number may differ
by 0.05% of the largest in its array. Plots are not compared.
"""
import pathlib
import re
import sys

import numpy as np

SKIP = {".png"}
RELATIVE = 5e-4          # assumed: the largest difference seen between machines was 0.04% (50.42 and 50.44)
LAST_PLACE_CAP = 0.01
PLAIN = r"-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?"
GROUPED = r"-?\d{1,3}(?:,\d{3})+(?!\d)(?:\.\d+)?"     # 14,254 in prose; in a .csv a comma separates columns


def close(old, new):
    a, b = (float(x.replace(",", "")) for x in (old, new))
    size, gap = max(abs(a), abs(b)), abs(a - b)
    if gap <= RELATIVE * size:
        return True
    places = [len(x.partition(".")[2]) for x in (old, new) if "." in x and "e" not in x.lower()]
    return bool(places) and gap <= 1.001 * 10.0 ** -min(places) and gap <= LAST_PLACE_CAP * size


def difference(old, new, csv=False):
    """None if the two texts match within rounding, otherwise the first line that does not."""
    number = re.compile(f"({PLAIN})" if csv else f"({GROUPED}|{PLAIN})")
    before, after = old.splitlines(), new.splitlines()
    if len(before) != len(after):
        return f"{len(before)} lines before, {len(after)} after"
    for n, (x, y) in enumerate(zip(before, after), 1):
        if x == y:
            continue
        p, q = number.split(x), number.split(y)      # text at even places, numbers at odd ones
        if len(p) != len(q) or p[::2] != q[::2] or not all(map(close, p[1::2], q[1::2])):
            return f"line {n}\n  - {x}\n  + {y}"
    return None


def arrays(old, new):
    """None if two array files match within rounding, otherwise the first array that does not."""
    with np.load(old) as before, np.load(new) as after:
        if set(before.files) != set(after.files):
            return f"arrays only in one of the two: {', '.join(sorted(set(before.files) ^ set(after.files)))}"
        for name in before.files:
            a, b = before[name], after[name]
            if a.shape != b.shape or a.dtype.kind != b.dtype.kind:
                return f"{name}: {a.dtype} {a.shape} before, {b.dtype} {b.shape} after"
            if a.dtype.kind != "f":
                same = np.array_equal(a, b)
            else:
                same = np.allclose(a, b, rtol=0, atol=RELATIVE * np.nanmax(np.abs(a), initial=0), equal_nan=True)
            if not same:
                return f"{name}: values differ"
    return None


def files(folder):
    return {p.relative_to(folder) for p in folder.rglob("*") if p.is_file() and p.suffix not in SKIP}


def compare(before, after):
    """(failures, files that differ only by rounding)"""
    old, new = files(before), files(after)
    failures = [f"{p}: deleted" for p in sorted(old - new)] + [f"{p}: new file" for p in sorted(new - old)]
    rounding = []
    for p in sorted(old & new):
        a, b = (before / p).read_bytes(), (after / p).read_bytes()
        if a == b:
            continue
        if p.suffix == ".npz":
            found = arrays(before / p, after / p)
        else:
            found = difference(a.decode("utf-8", "replace"), b.decode("utf-8", "replace"), p.suffix == ".csv")
        if found:
            failures.append(f"{p}: {found}")
        else:
            rounding.append(str(p))
    return failures, rounding


def main():
    failures, rounding = compare(*map(pathlib.Path, sys.argv[1:3]))
    for name in rounding:
        print(f"{name}: differs only by rounding")
    for failure in failures:
        print(failure)
    if not failures:
        print("no difference beyond rounding")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
