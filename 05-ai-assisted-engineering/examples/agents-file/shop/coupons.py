"""Discount coupons of the LeLe Shop."""

from decimal import ROUND_HALF_UP, Decimal


def apply_coupon(total, coupon, today):
    if coupon is None:
        return total
    if today > coupon["last_day"]:
        raise ValueError("the coupon has expired")
    if total < coupon["minimum"]:
        raise ValueError("the total is below the minimum of the coupon")
    discount = total * coupon["percent"] / 100
    return (total - discount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
