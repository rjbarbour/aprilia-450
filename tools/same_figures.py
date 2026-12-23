#!/usr/bin/env python3
"""Compare two CSV files, allowing a figure to differ by one in its last printed digit or by 0.1%, whichever is more. Exit code 1 if anything else does.

    python3 tools/same_figures.py EXPECTED.csv FOUND.csv
A long march in time ends slightly differently on another processor. The most seen so far is 0.04%, in the fuel burned in one case.
"""
import csv
import sys
from decimal import Decimal, InvalidOperation

SHARE = Decimal("0.001")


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
    return abs(x - y) <= max(last, SHARE * abs(x))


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
    print("\n".join(out[:20]) or "the same, within the allowance")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
