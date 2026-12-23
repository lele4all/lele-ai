"""The same number of lines of code are tested, with the exact result and both sides of each limit."""

import unittest
from datetime import date
from decimal import Decimal

from coupons import apply_coupon

COUPON = {"percent": 10, "minimum": Decimal("20.00"), "last_day": date(2027, 1, 31)}


class Coupons(unittest.TestCase):
    def test_no_coupon(self):
        self.assertEqual(apply_coupon(Decimal("50.00"), None, date(2027, 1, 10)), Decimal("50.00"))

    def test_the_discount_is_exact(self):
        self.assertEqual(apply_coupon(Decimal("50.00"), COUPON, date(2027, 1, 10)), Decimal("45.00"))

    def test_the_last_day_is_valid_and_the_next_is_not(self):
        self.assertEqual(apply_coupon(Decimal("50.00"), COUPON, date(2027, 1, 31)), Decimal("45.00"))
        with self.assertRaisesRegex(ValueError, "expired"):
            apply_coupon(Decimal("50.00"), COUPON, date(2027, 2, 1))

    def test_the_minimum_is_enough_and_one_cent_less_is_not(self):
        self.assertEqual(apply_coupon(Decimal("20.00"), COUPON, date(2027, 1, 10)), Decimal("18.00"))
        with self.assertRaisesRegex(ValueError, "minimum"):
            apply_coupon(Decimal("19.99"), COUPON, date(2027, 1, 10))

    def test_half_a_cent_is_rounded_up(self):
        self.assertEqual(apply_coupon(Decimal("20.05"), COUPON, date(2027, 1, 10)), Decimal("18.05"))


if __name__ == "__main__":
    unittest.main()
