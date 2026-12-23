"""Loyalty points of the LeLe Shop."""

from decimal import ROUND_HALF_UP, Decimal

POINTS_PER_EURO = 100
VALID_DAYS = 365


def earn(total, level):
    """Return the points for a paid order."""
    points = int(total.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return points if level == "basic" else points * 2


def redeem(balance, points, total):
    """Pay a part of an order with points. Return the new total and the new balance."""
    if points % POINTS_PER_EURO != 0:
        raise ValueError("points are used in steps of 100")
    if points > balance:
        raise ValueError("not enough points")
    discount = Decimal(points) / POINTS_PER_EURO
    return total - discount, balance - points


def is_valid(earned_on, today):
    """Tell if points can still be used."""
    return (today - earned_on).days < VALID_DAYS


def log_line(customer, points):
    """The line for the application log."""
    return f"customer {customer['id']} ({customer['email']}): {points} points"
