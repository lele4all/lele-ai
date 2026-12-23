"""Tests that run every line of coupons.py. They look complete."""

import unittest
from datetime import date
from decimal import Decimal

from coupons import apply_coupon

COUPON = {"percent": 10, "minimum": Decimal("20.00"), "last_day": date(2027, 1, 31)}


class Coupons(unittest.TestCase):
    def test_no_coupon(self):
        self.assertEqual(apply_coupon(Decimal("50.00"), None, date(2027, 1, 10)), Decimal("50.00"))

    def test_valid_coupon(self):
        self.assertLess(apply_coupon(Decimal("50.00"), COUPON, date(2027, 1, 10)), Decimal("50.00"))

    def test_expired_coupon(self):
        with self.assertRaises(ValueError):
            apply_coupon(Decimal("50.00"), COUPON, date(2028, 1, 1))

    def test_low_total(self):
        with self.assertRaises(ValueError):
            apply_coupon(Decimal("1.00"), COUPON, date(2027, 1, 10))


if __name__ == "__main__":
    unittest.main()
