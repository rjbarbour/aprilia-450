#!/usr/bin/env python3
"""Compare two CSV files, allowing a figure to differ by one in its last printed digit or by 0.1%, whichever is more. Exit code 1 if anything else does.

    python3 tools/same_figures.py EXPECTED.csv FOUND.csv
A long march in time ends slightly differently on another processor. The most seen so far is 0.04%, in the fuel burned in one case.
"""
import csv
import sys
from decimal import Decimal, InvalidOperation

SHARE = Decimal("0.001")


def number(text):
    try:
        x = Decimal(text)
    except InvalidOperation:
        return None
    return x if x.is_finite() else None


def places(rows, column):
    """Decimal places the column is written to. Python drops trailing zeros, so a single value can look coarser than it is."""
    found = [number(r[column]) for r in rows if column < len(r)]
    return max((-x.as_tuple().exponent for x in found if x is not None), default=0)


def same(a, b, decimals):
    if a == b:
        return True
    x, y = number(a), number(b)
    if x is None or y is None:
        return False
    return abs(x - y) <= max(Decimal(1).scaleb(-decimals), SHARE * abs(x))


def differences(expected, found):
    if len(expected) != len(found):
        return [f"{len(expected)} rows expected, {len(found)} found"]
    decimals = [places(expected + found, c) for c in range(max(map(len, expected), default=0))]
    out = []
    for n, (a, b) in enumerate(zip(expected, found), 1):
        if len(a) != len(b) or not all(map(same, a, b, decimals)):
            out.append(f"line {n}:\n  expected {','.join(a)}\n  found    {','.join(b)}")
    return out


def main():
    rows = [list(csv.reader(open(p, newline=""))) for p in sys.argv[1:3]]
    out = differences(*rows)
    print("\n".join(out[:20]) or "the same, within the allowance")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
