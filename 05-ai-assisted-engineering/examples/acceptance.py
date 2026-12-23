"""The acceptance criteria of the coupon task, as code. It reads a candidate from standard input and prints one line for each check.

    python acceptance.py < coupons/coupons.py

Never run a candidate that you have not read like this. sandbox.py runs it in a container.
"""

import json
import sys
from datetime import date
from decimal import Decimal

LAST_DAY = date(2027, 1, 31)
COUPON = {"percent": 10, "minimum": Decimal("20.00"), "last_day": LAST_DAY}

# What we check, the arguments, and the result. ValueError means that the coupon must be refused.
CASES = [
    ("a valid coupon", ("50.00", COUPON, date(2027, 1, 10)), "45.00"),
    ("no coupon", ("50.00", None, date(2027, 1, 10)), "50.00"),
    ("valid on the last day", ("50.00", COUPON, LAST_DAY), "45.00"),
    ("refused after the last day", ("50.00", COUPON, date(2027, 2, 1)), ValueError),
    ("a total equal to the minimum", ("20.00", COUPON, date(2027, 1, 10)), "18.00"),
    ("refused below the minimum", ("19.99", COUPON, date(2027, 1, 10)), ValueError),
    ("half a cent is rounded up", ("20.05", COUPON, date(2027, 1, 10)), "18.05"),
]


def check(function):
    """Return the problem of each case, or None when it is right."""
    problems = {}
    for name, (total, coupon, today), expected in CASES:
        try:
            result = function(Decimal(total), coupon and dict(coupon), today)
        except Exception as error:  # noqa: BLE001 - a candidate can fail in any way
            result = error
        if expected is ValueError:
            good = type(result) is ValueError
        else:
            good = isinstance(result, Decimal) and result == Decimal(expected)
        wanted = "a ValueError" if expected is ValueError else f"Decimal('{expected}')"
        problems[name] = None if good else f"expected {wanted}, got {result!r}"[:200]
    return problems


def main():
    space = {"__name__": "candidate"}
    try:
        exec(compile(sys.stdin.read(), "candidate.py", "exec"), space)
        problems = check(space["apply_coupon"])
    except Exception as error:  # noqa: BLE001
        problems = {name: f"the code does not load: {error!r}"[:200] for name, _, _ in CASES}
    print(json.dumps(problems))


if __name__ == "__main__":
    main()
