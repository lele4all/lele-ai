"""Shipping prices of the LeLe Shop, in EUR."""

from decimal import Decimal

COUNTRIES = {"BR", "PT"}
RATES = {"standard": Decimal("5.00"), "express": Decimal("12.00")}
FREE_STANDARD_FROM = Decimal("50.00")


def shipping_cost(total, method, country):
    if country not in COUNTRIES:
        raise ValueError(f"the shop does not ship to {country}")
    if method not in RATES:
        raise ValueError(f"unknown shipping method {method}")
    if method == "standard" and total >= FREE_STANDARD_FROM:
        return Decimal("0.00")
    return RATES[method]
