"""The price of standard shipping, from the policies of the LeLe Shop."""

from decimal import Decimal


def standard_shipping(order_total):
    """Standard shipping costs 4.90, and is free for orders of 50.00 or more."""
    if order_total >= Decimal("50.00"):
        return Decimal("0.00")
    return Decimal("4.90")
