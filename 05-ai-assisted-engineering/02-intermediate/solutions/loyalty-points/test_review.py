import unittest
from datetime import date
from decimal import Decimal

from points import earn, is_valid, log_line, redeem


class Review(unittest.TestCase):
    def test_only_full_euros_count(self):
        self.assertEqual(earn(Decimal("30.99"), "basic"), 30)
        self.assertEqual(earn(Decimal("30.99"), "gold"), 60)

    def test_an_unknown_level_is_refused(self):
        with self.assertRaises(ValueError):
            earn(Decimal("30.00"), "platinum")

    def test_points_must_be_positive(self):
        for points in (0, -100):
            with self.subTest(points), self.assertRaises(ValueError):
                redeem(500, points, Decimal("30.00"))

    def test_points_can_pay_the_complete_order_and_not_more(self):
        self.assertEqual(redeem(500, 300, Decimal("3.00")), (Decimal("0.00"), 200))
        with self.assertRaises(ValueError):
            redeem(500, 400, Decimal("3.00"))

    def test_the_last_day_is_day_365(self):
        self.assertTrue(is_valid(date(2027, 1, 1), date(2028, 1, 1)))
        self.assertFalse(is_valid(date(2027, 1, 1), date(2028, 1, 2)))

    def test_the_log_has_no_email(self):
        self.assertNotIn("ana@example.com", log_line({"id": 7, "email": "ana@example.com"}, 50))


if __name__ == "__main__":
    unittest.main()
