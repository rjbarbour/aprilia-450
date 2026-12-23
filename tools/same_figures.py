#!/usr/bin/env python3
"""Compare two CSV files, allowing the last printed digit to differ. Exit code 1 if anything else does.

    python3 tools/same_figures.py EXPECTED.csv FOUND.csv
A long march in time ends a hair differently on another processor, so a figure that sits on a rounding boundary can print one digit up or down.
"""
import csv
import sys
from decimal import Decimal, InvalidOperation


def same(a, b):
    if a == b:
        return True
    try:
        x, y = Decimal(a), Decimal(b)
    except InvalidOperation:
        return False
    if not (x.is_finite() and y.is_finite()):
        return False
    last = Decimal(1).scaleb(min(x.as_tuple().exponent, y.as_tuple().exponent))        # Python drops trailing zeros, so take the finer of the two
    return abs(x - y) <= last


def differences(expected, found):
    if len(expected) != len(found):
        return [f"{len(expected)} rows expected, {len(found)} found"]
    out = []
    for n, (a, b) in enumerate(zip(expected, found), 1):
        if len(a) != len(b) or not all(map(same, a, b)):
            out.append(f"line {n}:\n  expected {','.join(a)}\n  found    {','.join(b)}")
    return out


def main():
    rows = [list(csv.reader(open(p, newline=""))) for p in sys.argv[1:3]]
    out = differences(*rows)
    print("\n".join(out[:20]) or "the same, to one in the last digit")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
