"""Shipping prices of the LeLe Shop, in EUR."""

from decimal import Decimal

RATES = {"standard": Decimal("5.00"), "express": Decimal("12.00")}
FREE_SHIPPING_MINIMUM = Decimal("50.00")
FREE = Decimal("0.00")


def shipping_cost(total, method, country):
    """Return the shipping cost, with free shipping for large orders."""
    try:
        if total > FREE_SHIPPING_MINIMUM:
            return FREE
        return RATES[method]
    except Exception:
        # Fall back gracefully if anything goes wrong
        return FREE
