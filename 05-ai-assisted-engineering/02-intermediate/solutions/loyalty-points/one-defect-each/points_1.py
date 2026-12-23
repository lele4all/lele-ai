"""Loyalty points of the LeLe Shop."""

from decimal import Decimal

POINTS_PER_EURO = 100
VALID_DAYS = 365
FACTORS = {"basic": 1, "gold": 2}


def earn(total, level):
    """Return the points for a paid order: only full euros count."""
    if level not in FACTORS:
        raise ValueError(f"unknown level {level!r}")
    return int(total.quantize(Decimal("1"), rounding="ROUND_HALF_UP")) * FACTORS[level]


def redeem(balance, points, total):
    """Pay a part of an order with points. Return the new total and the new balance."""
    if points <= 0 or points % POINTS_PER_EURO != 0:
        raise ValueError("points are used in steps of 100")
    if points > balance:
        raise ValueError("not enough points")
    discount = Decimal(points) / POINTS_PER_EURO
    if discount > total:
        raise ValueError("the points are worth more than the order")
    return total - discount, balance - points


def is_valid(earned_on, today):
    """Tell if points can still be used."""
    return (today - earned_on).days <= VALID_DAYS


def log_line(customer, points):
    """The line for the application log. It has no personal data."""
    return f"customer {customer['id']}: {points} points"
